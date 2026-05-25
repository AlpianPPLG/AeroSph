"""
Exporter Module - Particle Data Export Utilities
Handles conversion of particle simulation data to various formats (JSON, CSV, binary).
"""

import json
import struct
import numpy as np
from pathlib import Path
from typing import List, Dict, Any


class ParticleFrameData:
    """Container for particle data from a single simulation frame"""
    
    def __init__(self, frame_number: int, timestamp: float):
        self.frame_number = frame_number
        self.timestamp = timestamp
        self.positions = []  # List of [x, y, z] positions
        self.velocities = []  # List of [vx, vy, vz] velocities
        self.densities = []   # List of density values
        self.pressures = []   # List of pressure values
    
    def add_particle(self, pos: List[float], vel: List[float], density: float, pressure: float):
        """Add particle data for this frame"""
        self.positions.append(pos)
        self.velocities.append(vel)
        self.densities.append(density)
        self.pressures.append(pressure)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert frame data to dictionary"""
        return {
            'frame': self.frame_number,
            'timestamp': self.timestamp,
            'particle_count': len(self.positions),
            'positions': self.positions,
            'velocities': self.velocities,
            'densities': self.densities,
            'pressures': self.pressures
        }


class BenchmarkData:
    """Container for performance benchmark statistics"""
    
    def __init__(self, particle_count: int, simulation_time: float):
        self.particle_count = particle_count
        self.simulation_time = simulation_time
        self.total_frames = 0
        self.frame_times = []
        self.fps_values = []
        self.gpu_latencies = []
        self.vram_usage = []
        self.parameters = {}
    
    def add_frame_sample(self, frame_time: float, gpu_latency: float, vram_mb: float):
        """Add performance sample from a frame"""
        self.total_frames += 1
        self.frame_times.append(frame_time)
        self.gpu_latencies.append(gpu_latency)
        self.vram_usage.append(vram_mb)
        
        if frame_time > 0:
            fps = 1.0 / frame_time
            self.fps_values.append(fps)
    
    def get_statistics(self) -> Dict[str, float]:
        """Calculate benchmark statistics"""
        if not self.fps_values:
            return {}
        
        fps_array = np.array(self.fps_values)
        gpu_array = np.array(self.gpu_latencies)
        vram_array = np.array(self.vram_usage)
        
        return {
            'particle_count': self.particle_count,
            'total_frames': self.total_frames,
            'simulation_time_seconds': self.simulation_time,
            'avg_fps': float(np.mean(fps_array)),
            'min_fps': float(np.min(fps_array)),
            'max_fps': float(np.max(fps_array)),
            'std_fps': float(np.std(fps_array)),
            'avg_gpu_latency_ms': float(np.mean(gpu_array)),
            'min_gpu_latency_ms': float(np.min(gpu_array)),
            'max_gpu_latency_ms': float(np.max(gpu_array)),
            'avg_vram_mb': float(np.mean(vram_array)),
            'peak_vram_mb': float(np.max(vram_array))
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert benchmark data to dictionary"""
        stats = self.get_statistics()
        return {
            'benchmark': {
                **stats,
                'parameters': self.parameters
            }
        }


def export_particle_frames_json(frames: List[ParticleFrameData], output_path: str) -> Dict[str, Any]:
    """
    Export particle simulation frames to JSON format.
    
    Args:
        frames: List of ParticleFrameData objects
        output_path: Path to output JSON file
    
    Returns:
        Dictionary with export summary
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    
    data = {
        'metadata': {
            'total_frames': len(frames),
            'particles_per_frame': len(frames[0].positions) if frames else 0
        },
        'frames': [frame.to_dict() for frame in frames]
    }
    
    with open(output, 'w') as f:
        json.dump(data, f, indent=2)
    
    return {
        'success': True,
        'message': f'Exported {len(frames)} frames to JSON',
        'file_size_mb': output.stat().st_size / (1024 * 1024),
        'output_file': str(output)
    }


def export_benchmark_json(benchmark: BenchmarkData, output_path: str) -> Dict[str, Any]:
    """
    Export benchmark statistics to JSON format.
    
    Args:
        benchmark: BenchmarkData object
        output_path: Path to output JSON file
    
    Returns:
        Dictionary with export summary
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output, 'w') as f:
        json.dump(benchmark.to_dict(), f, indent=2)
    
    return {
        'success': True,
        'message': f'Exported benchmark data ({benchmark.particle_count} particles, {benchmark.total_frames} frames)',
        'file_size_kb': output.stat().st_size / 1024,
        'output_file': str(output),
        'statistics': benchmark.get_statistics()
    }


def export_particle_frames_binary(frames: List[ParticleFrameData], output_path: str) -> Dict[str, Any]:
    """
    Export particle frames to binary format (more compact than JSON).
    
    Binary format:
    - Header: num_frames (uint32), particles_per_frame (uint32)
    - Per-frame: frame_number (uint32), timestamp (float32), [positions, velocities, densities, pressures]
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output, 'wb') as f:
        # Write header
        f.write(struct.pack('II', len(frames), len(frames[0].positions) if frames else 0))
        
        # Write frame data
        for frame in frames:
            f.write(struct.pack('If', frame.frame_number, frame.timestamp))
            
            # Write particle data
            for i in range(len(frame.positions)):
                pos = frame.positions[i]
                vel = frame.velocities[i]
                f.write(struct.pack('ffffff', pos[0], pos[1], pos[2], vel[0], vel[1], vel[2]))
                f.write(struct.pack('ff', frame.densities[i], frame.pressures[i]))
    
    return {
        'success': True,
        'message': f'Exported {len(frames)} frames to binary format',
        'file_size_mb': output.stat().st_size / (1024 * 1024),
        'output_file': str(output)
    }
