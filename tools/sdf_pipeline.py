#!/usr/bin/env python3
"""
SDF Generation Pipeline CLI Tool
Week 3 - Day 4: Batch mesh processing, SDF generation, and validation
"""

import click
import json
from pathlib import Path
from typing import List, Tuple
import time
import sys
from tqdm import tqdm

# Import SDF tools from tools directory
sys.path.insert(0, str(Path(__file__).parent / "tools"))

try:
    from sdf_generator_enhanced import EnhancedSDFGenerator, MeshAnalysis, SDFStatistics
    from sdf_tester import SDFValidator
except ImportError as e:
    print(f"Warning: Could not import SDF tools: {e}")
    print("Make sure sdf_generator_enhanced.py and sdf_tester.py are in the tools directory")


@click.group()
def cli():
    """AeroSPH SDF Pipeline - Mesh to SDF Conversion Utility"""
    pass


@cli.command()
@click.argument('mesh_path', type=click.Path(exists=True))
@click.option('--resolution', '-r', default=64, type=int, help='SDF grid resolution (8-256)')
@click.option('--output', '-o', default=None, help='Output directory')
@click.option('--validate', '-v', is_flag=True, help='Validate generated SDF')
def generate(mesh_path: str, resolution: int, output: str, validate: bool):
    """
    Generate SDF from a single mesh file
    
    Example:
        python sdf_pipeline.py generate mesh.obj -r 64 -o ./sdfs/
    """
    mesh_path = Path(mesh_path)
    output_dir = Path(output) if output else mesh_path.parent / "sdfs"
    
    click.echo(f"🚀 Generating SDF from {mesh_path.name}")
    click.echo(f"   Resolution: {resolution}³")
    click.echo(f"   Output: {output_dir}")
    
    try:
        # Validate inputs
        if resolution < 8 or resolution > 256:
            click.secho("✗ Resolution must be between 8 and 256", fg='red')
            return
        
        # Generate SDF
        output_dir.mkdir(parents=True, exist_ok=True)
        
        generator = EnhancedSDFGenerator(project_path=mesh_path.parent)
        
        click.echo(f"📖 Loading mesh...")
        mesh_analysis = generator.load_mesh(mesh_path)
        
        click.echo(f"   Vertices: {mesh_analysis.vertex_count}")
        click.echo(f"   Triangles: {mesh_analysis.triangle_count}")
        click.echo(f"   Surface Area: {mesh_analysis.surface_area:.2f}")
        
        click.echo(f"🔄 Generating {resolution}³ SDF...")
        sdf_grid, stats = generator.generate_sdf(resolution=resolution)
        
        # Save outputs
        click.echo(f"💾 Saving SDF data...")
        mesh_name = mesh_path.stem
        
        binary_path = generator.save_sdf_binary(sdf_grid, stats, output_dir / f"sdf_{resolution}.bin")
        click.secho(f"   ✓ {binary_path}", fg='green')
        
        meta_path = generator.save_sdf_json(stats, output_dir / f"sdf_metadata_{resolution}.json")
        click.secho(f"   ✓ {meta_path}", fg='green')
        
        # Display statistics
        click.echo(f"\n📊 SDF Statistics:")
        click.echo(f"   Resolution: {stats.resolution}³")
        click.echo(f"   Voxel Size: {stats.voxel_size}m")
        click.echo(f"   Distance Range: [{stats.min_distance:.4f}, {stats.max_distance:.4f}]")
        click.echo(f"   Mean Distance: {stats.mean_distance:.4f} ± {stats.std_distance:.4f}")
        click.echo(f"   Voxel Classification:")
        click.echo(f"      Surface: {stats.surface_voxels:,}")
        click.echo(f"      Interior: {stats.interior_voxels:,}")
        click.echo(f"      Exterior: {stats.exterior_voxels:,}")
        
        # Optional validation
        if validate:
            click.echo(f"\n🧪 Validating SDF...")
            validator = SDFValidator(sdf_grid, stats.voxel_size)
            
            interp_test = validator.test_trilinear_interpolation(100)
            click.echo(f"   Interpolation: {interp_test.status} (error: {interp_test.mean_error:.6f})")
            
            perf = validator.benchmark_interpolation(1000)
            click.echo(f"   Performance: {perf['operations_per_second']:.0f} ops/sec")
        
        click.secho(f"✅ SDF generation complete!", fg='green')
        
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red')
        raise


@cli.command()
@click.argument('mesh_dir', type=click.Path(exists=True))
@click.option('--resolution', '-r', default=64, type=int, help='SDF grid resolution')
@click.option('--output', '-o', default=None, help='Output directory')
def batch(mesh_dir: str, resolution: int, output: str):
    """
    Batch process multiple mesh files
    
    Example:
        python sdf_pipeline.py batch ./meshes/ -r 64 -o ./sdfs/
    """
    mesh_dir = Path(mesh_dir)
    output_dir = Path(output) if output else mesh_dir / "sdfs"
    
    # Find all OBJ files
    mesh_files = list(mesh_dir.glob("*.obj")) + list(mesh_dir.glob("*.fbx"))
    
    if not mesh_files:
        click.secho(f"✗ No mesh files found in {mesh_dir}", fg='red')
        return
    
    click.echo(f"📋 Found {len(mesh_files)} mesh files")
    click.echo(f"📁 Processing directory: {mesh_dir}")
    click.echo(f"💾 Output directory: {output_dir}")
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = []
    
    for mesh_file in tqdm(mesh_files, desc="Processing meshes"):
        try:
            generator = EnhancedSDFGenerator()
            mesh_analysis = generator.load_mesh(mesh_file)
            sdf_grid, stats = generator.generate_sdf(resolution=resolution)
            
            # Save
            binary_path = generator.save_sdf_binary(sdf_grid, stats, 
                                                    output_dir / f"sdf_{mesh_file.stem}_{resolution}.bin")
            meta_path = generator.save_sdf_json(stats,
                                               output_dir / f"meta_{mesh_file.stem}_{resolution}.json")
            
            results.append({
                'mesh': mesh_file.name,
                'status': 'success',
                'resolution': resolution,
                'vertices': mesh_analysis.vertex_count,
                'triangles': mesh_analysis.triangle_count,
                'output_binary': str(binary_path),
                'output_meta': str(meta_path)
            })
            
        except Exception as e:
            results.append({
                'mesh': mesh_file.name,
                'status': 'failed',
                'error': str(e)
            })
    
    # Save batch report
    report_path = output_dir / "batch_report.json"
    with open(report_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    # Display summary
    success_count = sum(1 for r in results if r['status'] == 'success')
    click.echo(f"\n📊 Batch Processing Summary:")
    click.echo(f"   Processed: {success_count}/{len(results)}")
    click.echo(f"   Output: {report_path}")
    
    click.secho(f"✅ Batch processing complete!", fg='green')


@cli.command()
@click.argument('sdf_binary', type=click.Path(exists=True))
@click.option('--samples', '-s', default=1000, help='Number of validation samples')
def validate(sdf_binary: str, samples: int):
    """
    Validate an SDF file
    
    Example:
        python sdf_pipeline.py validate sdf_64.bin -s 500
    """
    click.echo(f"🧪 Validating SDF: {sdf_binary}")
    
    try:
        # Load binary SDF
        sdf_path = Path(sdf_binary)
        
        with open(sdf_path, 'rb') as f:
            import struct
            resolution = struct.unpack('I', f.read(4))[0]
            voxel_size = struct.unpack('f', f.read(4))[0]
            
            # Load voxel data
            import numpy as np
            sdf_data = np.frombuffer(f.read(), dtype=np.float32)
            sdf_grid = sdf_data.reshape((resolution, resolution, resolution))
        
        click.echo(f"   Resolution: {resolution}³")
        click.echo(f"   Voxel Size: {voxel_size}")
        click.echo(f"   Grid Size: {sdf_grid.nbytes / (1024*1024):.2f}MB")
        
        # Validate
        validator = SDFValidator(sdf_grid, voxel_size)
        
        interp_test = validator.test_trilinear_interpolation(samples)
        click.echo(f"\n📊 Validation Results:")
        click.echo(f"   Interpolation: {interp_test.status}")
        click.echo(f"   Mean Error: {interp_test.mean_error:.6f}")
        click.echo(f"   Max Error: {interp_test.max_error:.6f}")
        
        props = validator.test_distance_properties()
        click.echo(f"   Gradient Magnitude: {props['gradient_magnitude']['mean_magnitude']:.3f} (expected 1.0)")
        click.echo(f"   Monotonicity: {props['monotonicity']['status']}")
        click.echo(f"   Symmetry: {props['symmetry']['status']}")
        
        perf = validator.benchmark_interpolation(5000)
        click.echo(f"   Performance: {perf['operations_per_second']:.0f} ops/sec")
        
        click.secho(f"✅ Validation complete!", fg='green')
        
    except Exception as e:
        click.secho(f"✗ Validation failed: {e}", fg='red')
        raise


@cli.command()
def config():
    """Show pipeline configuration"""
    click.echo("""
╔════════════════════════════════════════════════════════════╗
║            SDF Pipeline Configuration                      ║
╚════════════════════════════════════════════════════════════╝

Supported Input Formats:
  • OBJ (.obj) - Standard 3D mesh format
  • FBX (.fbx) - Autodesk interchange format

Output Formats:
  • Binary (.bin) - Optimized GPU format
    Header: resolution (uint32) + voxel_size (float32)
    Data: float32 array (resolution³ elements)
  
  • JSON (.json) - Metadata and statistics
    Contains: mesh info, SDF stats, generation metadata

Resolution Guide:
  32³  =  32,768 voxels   (~128 KB)   - Quick preview
  64³  =  262,144 voxels  (~1 MB)    - Balanced (recommended)
  128³ =  2,097,152 voxels (~8 MB)   - High quality
  256³ = 16,777,216 voxels (~64 MB)  - Ultra high quality

Performance Scaling:
  Generation time scales approximately as O(resolution³)
  GPU memory usage scales linearly with resolution³
  
Examples:
  python sdf_pipeline.py generate mesh.obj -r 64
  python sdf_pipeline.py batch ./meshes/ -r 64 -o ./sdfs/
  python sdf_pipeline.py validate sdf_64.bin
""")


if __name__ == '__main__':
    cli()
