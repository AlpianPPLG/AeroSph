#!/usr/bin/env python3
"""
AeroSPH Pipeline CLI - Main orchestrator for automation tasks
Version: 1.1.0
Date: 26 Mei 2026

Subcommands:
  - validate:       Validate HLSL shader syntax offline
  - generate-sdf:   Generate Signed Distance Field from mesh (.obj)
  - bake:           Run headless Unity simulation and export particle data
  - generate-report: Compile benchmark data to PDF report via LaTeX
"""

import click
import json
import sys
from pathlib import Path
from colorama import Fore, Style, init

# Initialize colorama for colored console output
init(autoreset=True)

from shader_validator import validate_shader_syntax
from sdf_generator import generate_sdf_from_mesh
from report_builder import build_latex_report


class Config:
    """Global configuration manager"""
    def __init__(self, config_path="config.json"):
        self.config_path = Path(config_path)
        self.data = {}
        self.load()

    def load(self):
        """Load configuration from JSON file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    self.data = json.load(f)
                click.echo(f"{Fore.GREEN}[INFO]{Style.RESET_ALL} Configuration loaded from {self.config_path}")
            except json.JSONDecodeError as e:
                click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Failed to parse config.json: {e}")
                sys.exit(1)
        else:
            click.echo(f"{Fore.YELLOW}[WARN]{Style.RESET_ALL} config.json not found. Using defaults.")

    def get(self, key, default=None):
        """Get configuration value with fallback"""
        return self.data.get(key, default)


# Global config object
config = Config()


@click.group()
@click.version_option(version="1.1.0")
def cli():
    """
    AeroSPH - GPU-Accelerated SPH Fluid Simulation Pipeline
    
    Automate shader validation, SDF generation, headless baking, and PDF report compilation.
    """
    pass


@cli.command()
@click.option('--shader', required=True, help='Path to HLSL compute shader (.compute or .hlsl)')
@click.option('--compiler', default='dxc', help='Shader compiler: dxc or fxc')
def validate(shader, compiler):
    """
    Validate HLSL shader syntax offline using DirectX compiler.
    
    Example:
        python pipeline.py validate --shader unity-project/Assets/Shaders/SPHSimulation.compute
    """
    click.echo(f"{Fore.CYAN}[VALIDATE]{Style.RESET_ALL} Validating shader: {shader}")
    
    shader_path = Path(shader)
    if not shader_path.exists():
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Shader file not found: {shader}")
        sys.exit(1)

    try:
        success, message = validate_shader_syntax(str(shader_path), compiler)
        if success:
            click.echo(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {message}")
        else:
            click.echo(f"{Fore.RED}[FAILURE]{Style.RESET_ALL} {message}")
            sys.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Validation error: {e}")
        sys.exit(1)


@cli.command()
@click.option('--input', required=True, help='Input mesh file (.obj)')
@click.option('--output', required=True, help='Output SDF file (.bin)')
@click.option('--resolution', default=64, help='Grid resolution per axis (default: 64)')
def generate_sdf(input, output, resolution):
    """
    Generate Signed Distance Field (SDF) from mesh model.
    
    Converts 3D mesh (.obj) to volumetric SDF grid for collision detection.
    
    Example:
        python pipeline.py generate-sdf --input model.obj --output model_sdf.bin --resolution 64
    """
    click.echo(f"{Fore.CYAN}[SDF_GEN]{Style.RESET_ALL} Generating SDF from mesh...")
    
    input_path = Path(input)
    output_path = Path(output)
    
    if not input_path.exists():
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Input mesh not found: {input}")
        sys.exit(1)

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        result = generate_sdf_from_mesh(str(input_path), str(output_path), resolution)
        click.echo(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {result['message']}")
        click.echo(f"{Fore.GREEN}[INFO]{Style.RESET_ALL} SDF written to: {output_path}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} SDF generation failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--unity-path', help='Path to Unity.exe (overrides config.json)')
@click.option('--project-path', help='Path to Unity project (overrides config.json)')
@click.option('--frames', default=300, help='Number of frames to simulate (default: 300)')
@click.option('--output', default='exports/frame_data.json', help='Output file path')
def bake(unity_path, project_path, frames, output):
    """
    Run headless Unity simulation and export particle frame data.
    
    Launches Unity in batch mode to simulate fluid and capture positions per frame.
    
    Example:
        python pipeline.py bake --frames 300 --output exports/frame_data.json
    """
    click.echo(f"{Fore.CYAN}[BAKE]{Style.RESET_ALL} Starting headless Unity simulation...")
    
    # Use provided paths or load from config
    u_path = unity_path or config.get('unity_path')
    p_path = project_path or config.get('project_path')
    
    if not u_path or not p_path:
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Unity path or project path not configured")
        sys.exit(1)

    unity_path_obj = Path(u_path)
    project_path_obj = Path(p_path)
    
    if not unity_path_obj.exists():
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Unity executable not found: {u_path}")
        sys.exit(1)

    if not project_path_obj.exists():
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Unity project not found: {p_path}")
        sys.exit(1)

    click.echo(f"{Fore.YELLOW}[INFO]{Style.RESET_ALL} Note: Bake feature requires Unity Editor and proper scene setup")
    click.echo(f"{Fore.YELLOW}[INFO]{Style.RESET_ALL} This is a placeholder. Full implementation requires Unity scripting integration.")


@cli.command()
@click.option('--data', required=True, help='Benchmark JSON file with simulation metrics')
@click.option('--output', default='reports/simulation_report.pdf', help='Output PDF file path')
@click.option('--template', help='Custom LaTeX template path (overrides default)')
def generate_report(data, output, template):
    """
    Compile benchmark data to scientific PDF report via LaTeX.
    
    Reads simulation metrics from JSON and generates formatted PDF report.
    
    Example:
        python pipeline.py generate-report --data exports/benchmark.json --output reports/report.pdf
    """
    click.echo(f"{Fore.CYAN}[REPORT]{Style.RESET_ALL} Generating PDF report from benchmark data...")
    
    data_path = Path(data)
    output_path = Path(output)
    
    if not data_path.exists():
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Data file not found: {data}")
        sys.exit(1)

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        result = build_latex_report(
            str(data_path),
            str(output_path),
            template_path=template
        )
        click.echo(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} {result['message']}")
        click.echo(f"{Fore.GREEN}[INFO]{Style.RESET_ALL} Report written to: {output_path}")
    except Exception as e:
        click.echo(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Report generation failed: {e}")
        sys.exit(1)


@cli.command()
def config_show():
    """Display current configuration"""
    click.echo(f"{Fore.CYAN}[CONFIG]{Style.RESET_ALL} Current configuration:")
    click.echo(json.dumps(config.data, indent=2))


if __name__ == '__main__':
    cli()
