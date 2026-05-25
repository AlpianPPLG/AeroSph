"""
SDF Generator Module - Signed Distance Field Voxelizer
Converts 3D mesh (.obj) to volumetric SDF grid format for GPU collision detection.
"""

import numpy as np
import struct
from pathlib import Path
from typing import Dict, Tuple
from tqdm import tqdm


class ObjMeshLoader:
    """Load and parse OBJ mesh files"""
    
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.vertices = []
        self.faces = []
        self.load()
    
    def load(self):
        """Parse OBJ file"""
        if not self.filepath.exists():
            raise FileNotFoundError(f"Mesh file not found: {self.filepath}")
        
        with open(self.filepath, 'r') as f:
            for line in f:
                line = line.strip()
                
                if line.startswith('v '):
                    # Vertex position
                    parts = line.split()
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    self.vertices.append([x, y, z])
                
                elif line.startswith('f '):
                    # Face (triangle)
                    parts = line.split()
                    # Handle different face formats (v, v/vt, v/vt/vn, v//vn)
                    face_indices = []
                    for i in range(1, len(parts)):
                        vertex_idx = int(parts[i].split('/')[0]) - 1  # OBJ uses 1-based indexing
                        face_indices.append(vertex_idx)
                    
                    # Convert polygons to triangles (fan triangulation)
                    for i in range(1, len(face_indices) - 1):
                        self.faces.append([face_indices[0], face_indices[i], face_indices[i+1]])
        
        self.vertices = np.array(self.vertices, dtype=np.float32)
        self.faces = np.array(self.faces, dtype=np.uint32)
    
    def get_bounds(self) -> Tuple[np.ndarray, np.ndarray]:
        """Get bounding box min/max"""
        if len(self.vertices) == 0:
            return np.array([0, 0, 0]), np.array([1, 1, 1])
        
        min_bounds = np.min(self.vertices, axis=0)
        max_bounds = np.max(self.vertices, axis=0)
        return min_bounds, max_bounds


def point_to_triangle_distance(point: np.ndarray, tri_v0: np.ndarray, tri_v1: np.ndarray, tri_v2: np.ndarray) -> float:
    """
    Calculate distance from point to triangle.
    Uses vector projection to find closest point on triangle surface.
    """
    # Edges of triangle
    edge0 = tri_v1 - tri_v0
    edge1 = tri_v2 - tri_v0
    edge2 = tri_v2 - tri_v1
    
    # Point relative to triangle vertex
    p0 = point - tri_v0
    
    # Project point onto triangle plane
    c0 = np.dot(edge0, p0)
    c1 = np.dot(edge1, p0)
    
    # Check if projection is inside triangle
    if c0 <= 0:
        # Closest to v0
        return np.linalg.norm(p0)
    
    dot00 = np.dot(edge0, edge0)
    dot01 = np.dot(edge0, edge1)
    dot11 = np.dot(edge1, edge1)
    
    inv_denom = 1 / (dot00 * dot11 - dot01 * dot01)
    u = (dot11 * c0 - dot01 * c1) * inv_denom
    v = (dot00 * c1 - dot01 * c0) * inv_denom
    
    # Check if projection is inside triangle
    if u < 0 or v < 0 or u + v > 1:
        # Closest to edge or vertex
        distances = [
            np.linalg.norm(p0),  # v0
            np.linalg.norm(point - tri_v1),  # v1
            np.linalg.norm(point - tri_v2)   # v2
        ]
        return min(distances)
    
    # Closest point is on triangle face
    closest = tri_v0 + u * edge0 + v * edge1
    return np.linalg.norm(point - closest)


def generate_sdf_from_mesh(input_path: str, output_path: str, resolution: int = 64) -> Dict:
    """
    Generate Signed Distance Field from 3D mesh.
    
    Args:
        input_path: Path to .obj mesh file
        output_path: Path to output .bin SDF file
        resolution: Grid resolution per axis (e.g., 64 = 64³ = 262,144 voxels)
    
    Returns:
        Dictionary with success message and statistics
    """
    
    # Load mesh
    mesh = ObjMeshLoader(input_path)
    min_bounds, max_bounds = mesh.get_bounds()
    
    # Normalize bounds to [0, 1]³ with some padding
    bounds_size = max_bounds - min_bounds
    max_size = np.max(bounds_size)
    center = (min_bounds + max_bounds) / 2
    min_bounds = center - max_size / 2 * 0.55
    max_bounds = center + max_size / 2 * 0.55
    
    # Create voxel grid
    voxel_size = max_size / resolution
    grid = np.zeros((resolution, resolution, resolution), dtype=np.float32)
    
    # Generate SDF values
    voxel_count = resolution ** 3
    with tqdm(total=voxel_count, desc="Generating SDF", unit=" voxels") as pbar:
        for x in range(resolution):
            for y in range(resolution):
                for z in range(resolution):
                    # World space position of voxel center
                    world_pos = min_bounds + np.array([x, y, z]) * voxel_size + voxel_size * 0.5
                    
                    # Find closest distance to any triangle
                    min_distance = float('inf')
                    
                    for face in mesh.faces:
                        v0 = mesh.vertices[face[0]]
                        v1 = mesh.vertices[face[1]]
                        v2 = mesh.vertices[face[2]]
                        
                        dist = point_to_triangle_distance(world_pos, v0, v1, v2)
                        min_distance = min(min_distance, dist)
                        
                        if min_distance < voxel_size * 2:
                            break  # Early exit if close enough
                    
                    grid[x, y, z] = min_distance
                    pbar.update(1)
    
    # Write binary SDF file
    with open(output_path, 'wb') as f:
        # Write header: resolution (uint32) + bounds (6 floats)
        f.write(struct.pack('I', resolution))
        f.write(struct.pack('fff', *min_bounds))
        f.write(struct.pack('fff', *max_bounds))
        
        # Write grid data as flat array of float32
        f.write(grid.astype(np.float32).tobytes())
    
    return {
        'success': True,
        'message': f'SDF generated: {resolution}³ grid ({voxel_count} voxels)',
        'output_file': output_path,
        'bounds': {
            'min': min_bounds.tolist(),
            'max': max_bounds.tolist()
        }
    }


def load_sdf_grid(sdf_path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Load SDF grid from binary file.
    
    Returns:
        Tuple of (grid: ndarray, min_bounds: ndarray, max_bounds: ndarray)
    """
    with open(sdf_path, 'rb') as f:
        # Read header
        resolution = struct.unpack('I', f.read(4))[0]
        min_bounds = np.array(struct.unpack('fff', f.read(12)))
        max_bounds = np.array(struct.unpack('fff', f.read(12)))
        
        # Read grid data
        grid_data = f.read(resolution ** 3 * 4)
        grid = np.frombuffer(grid_data, dtype=np.float32).reshape((resolution, resolution, resolution))
    
    return grid, min_bounds, max_bounds
