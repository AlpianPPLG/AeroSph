#!/usr/bin/env python3
"""
Scene Setup Utility for AeroSPH Week 2 Physics Testing
Generates Unity scene configuration and test parameters
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass, asdict


@dataclass
class PhysicsParameters:
    """SPH Physics configuration parameters"""
    particle_count: int = 102400
    particle_mass: float = 0.02
    smoothing_radius: float = 0.1
    rest_density: float = 1000.0
    viscosity: float = 0.05
    gas_stiffness: float = 1.0
    gravity: List[float] = None
    container_min: List[float] = None
    container_max: List[float] = None
    boundary_damping: float = 0.5
    time_step: float = 0.004
    
    def __post_init__(self):
        if self.gravity is None:
            self.gravity = [0.0, -9.81, 0.0]
        if self.container_min is None:
            self.container_min = [-5.0, -5.0, -5.0]
        if self.container_max is None:
            self.container_max = [5.0, 5.0, 5.0]


@dataclass
class RenderingParameters:
    """Fluid rendering configuration"""
    fluid_color: List[float] = None  # RGBA
    refraction_strength: float = 0.5
    fresnel_power: float = 3.0
    blur_radius: float = 5.0
    blur_depth_threshold: float = 0.01
    
    def __post_init__(self):
        if self.fluid_color is None:
            self.fluid_color = [0.2, 0.5, 0.9, 0.7]  # Cyan blue


class SceneConfigGenerator:
    """Generates Unity scene configuration for physics testing"""
    
    def __init__(self, project_path: Path):
        self.project_path = Path(project_path)
        self.scenes_dir = self.project_path / "Assets" / "Scenes"
        self.resources_dir = self.project_path / "Assets" / "Resources"
    
    def create_physics_config(self, 
                             params: PhysicsParameters = None,
                             output_name: str = "physics_config.json") -> Path:
        """Generate physics configuration JSON"""
        if params is None:
            params = PhysicsParameters()
        
        config = {
            "physics": asdict(params),
            "metadata": {
                "generator": "SceneConfigGenerator",
                "version": "2.0",
                "date": "2026-05-26"
            }
        }
        
        output_path = self.resources_dir / output_name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        return output_path
    
    def create_rendering_config(self,
                               params: RenderingParameters = None,
                               output_name: str = "rendering_config.json") -> Path:
        """Generate rendering configuration JSON"""
        if params is None:
            params = RenderingParameters()
        
        config = {
            "rendering": asdict(params),
            "metadata": {
                "generator": "SceneConfigGenerator",
                "version": "2.0",
                "date": "2026-05-26"
            }
        }
        
        output_path = self.resources_dir / output_name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        return output_path
    
    def create_test_scene_config(self) -> Dict[str, Any]:
        """Create complete test scene configuration"""
        physics_params = PhysicsParameters()
        rendering_params = RenderingParameters()
        
        config = {
            "scene": {
                "name": "SPHTest",
                "description": "Physics testing scene for Week 2",
            },
            "gameObjects": [
                {
                    "name": "SPHManager",
                    "position": [0, 0, 0],
                    "rotation": [0, 0, 0],
                    "components": [
                        {
                            "type": "SPHSystem",
                            "script": "Assets/Scripts/SPHSystem.cs",
                            "properties": asdict(physics_params)
                        }
                    ]
                },
                {
                    "name": "Main Camera",
                    "position": [0, 5, -15],
                    "rotation": [20, 0, 0],
                    "components": [
                        {
                            "type": "FluidRenderer",
                            "script": "Assets/Scripts/FluidRenderer.cs",
                            "properties": asdict(rendering_params)
                        }
                    ]
                }
            ],
            "materials": [
                {
                    "name": "FluidMaterial",
                    "shader": "Custom/ScreenSpaceFluid",
                    "properties": asdict(rendering_params)
                }
            ]
        }
        
        return config
    
    def save_scene_config(self, output_name: str = "test_scene_config.json") -> Path:
        """Save complete scene configuration"""
        config = self.create_test_scene_config()
        
        output_path = self.resources_dir / output_name
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        return output_path
    
    def verify_project_structure(self) -> bool:
        """Verify all required files are in place"""
        required_files = [
            "Assets/Scripts/SPHSystem.cs",
            "Assets/Scripts/FluidRenderer.cs",
            "Assets/Shaders/SPHSimulation.compute",
            "Assets/Shaders/ScreenSpaceFluid.shader",
        ]
        
        missing = []
        for file_path in required_files:
            full_path = self.project_path / file_path
            if not full_path.exists():
                missing.append(file_path)
        
        return len(missing) == 0, missing
    
    def generate_verification_report(self) -> Dict[str, Any]:
        """Generate verification report for project"""
        is_valid, missing = self.verify_project_structure()
        
        scripts = list((self.project_path / "Assets" / "Scripts").glob("*.cs"))
        shaders = list((self.project_path / "Assets" / "Shaders").glob("*.*"))
        
        return {
            "project_valid": is_valid,
            "missing_files": missing,
            "scripts_found": len(scripts),
            "shaders_found": len(shaders),
            "script_files": [f.name for f in scripts],
            "shader_files": [f.name for f in shaders]
        }


def main():
    """Main entry point for scene setup utility"""
    import sys
    
    if len(sys.argv) < 2:
        project_path = "d:\\Development\\AeroSPH\\unity-project"
    else:
        project_path = sys.argv[1]
    
    project_path = Path(project_path)
    
    if not project_path.exists():
        print(f"❌ Project path not found: {project_path}")
        return
    
    generator = SceneConfigGenerator(project_path)
    
    # Verify project structure
    print("🔍 Verifying project structure...")
    report = generator.generate_verification_report()
    
    if report["project_valid"]:
        print("✅ All required files found!")
    else:
        print(f"❌ Missing files: {report['missing_files']}")
        return
    
    # Generate configurations
    print("\n📝 Generating configuration files...")
    
    physics_path = generator.create_physics_config()
    print(f"✓ Created: {physics_path.name}")
    
    rendering_path = generator.create_rendering_config()
    print(f"✓ Created: {rendering_path.name}")
    
    scene_path = generator.save_scene_config()
    print(f"✓ Created: {scene_path.name}")
    
    print(f"\n✅ Scene setup complete!")
    print(f"📁 Config files saved to: {generator.resources_dir}")
    print("\n📋 Next steps:")
    print("   1. Open unity-project in Unity Editor")
    print("   2. Create new scene: File → New Scene")
    print("   3. Add SPHManager and Camera as per test_scene_config.json")
    print("   4. Assign compute shader and materials")
    print("   5. Press Play to test first frame")


if __name__ == "__main__":
    main()
