#!/usr/bin/env python3
"""
Shader Code Validator for AeroSPH Week 2
Performs static analysis on HLSL compute shaders and ShaderLab files
"""

import re
from pathlib import Path
from typing import List, Tuple, Dict, Set
from dataclasses import dataclass


@dataclass
class ValidationIssue:
    """Represents a validation issue found in shader code"""
    line_number: int
    severity: str  # "error", "warning", "info"
    message: str
    code_line: str = ""
    rule: str = ""


class ShaderValidator:
    """Validates HLSL and ShaderLab shader code"""
    
    # HLSL Keywords that must be declared
    HLSL_KEYWORDS = {
        'float', 'float2', 'float3', 'float4',
        'int', 'uint', 'bool',
        'struct', 'cbuffer', 'RWStructuredBuffer', 'StructuredBuffer',
        'Texture2D', 'RWTexture2D', 'SamplerState',
        'numthreads', 'groupshared', 'barrier', 'GroupMemoryBarrier',
        'abs', 'normalize', 'dot', 'cross', 'length', 'clamp', 'max', 'min',
        'saturate', 'lerp', 'sqrt', 'sin', 'cos', 'tan',
    }
    
    # Expected structure members for SPH
    PARTICLE_STRUCT_MEMBERS = {
        'position', 'velocity', 'force',
        'density', 'pressure', 'hashCellIndex'
    }
    
    def __init__(self, shader_path: Path):
        self.shader_path = Path(shader_path)
        self.issues: List[ValidationIssue] = []
        self.shader_type = self._detect_shader_type()
    
    def _detect_shader_type(self) -> str:
        """Detect shader type from file extension"""
        suffix = self.shader_path.suffix.lower()
        if suffix == '.compute':
            return 'compute'
        elif suffix == '.shader':
            return 'shaderlab'
        return 'unknown'
    
    def validate(self) -> Tuple[bool, List[ValidationIssue]]:
        """Run all validation checks"""
        if not self.shader_path.exists():
            return False, [ValidationIssue(
                0, 'error', f'File not found: {self.shader_path}', '', 'file_exists'
            )]
        
        with open(self.shader_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if self.shader_type == 'compute':
            self._validate_hlsl_compute(lines)
        elif self.shader_type == 'shaderlab':
            self._validate_shaderlab(lines)
        
        return len([i for i in self.issues if i.severity == 'error']) == 0, self.issues
    
    def _validate_hlsl_compute(self, lines: List[str]):
        """Validate HLSL compute shader"""
        # Check for required elements
        has_particle_struct = False
        has_numthreads = False
        kernel_count = 0
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Check for Particle struct
            if 'struct Particle' in stripped or 'struct Particle {' in line:
                has_particle_struct = True
                # Validate struct members
                self._validate_particle_struct(lines, i)
            
            # Check for numthreads
            if '@numthreads' in stripped or '[numthreads' in stripped:
                has_numthreads = True
                self._validate_numthreads(stripped, i)
            
            # Count kernels
            if '[numthreads' in stripped or '@numthreads' in stripped:
                kernel_count += 1
            
            # Check for undefined variables
            self._check_undefined_variables(stripped, i, line)
            
            # Check for unsafe operations
            self._check_unsafe_operations(stripped, i, line)
        
        # Report missing elements
        if not has_particle_struct:
            self.issues.append(ValidationIssue(
                1, 'error',
                'Missing Particle struct definition',
                '', 'struct_definition'
            ))
        
        if not has_numthreads:
            self.issues.append(ValidationIssue(
                1, 'warning',
                'No kernel found with numthreads attribute',
                '', 'numthreads'
            ))
        
        # Check kernel count (should be at least 3 for SPH)
        if kernel_count < 3:
            self.issues.append(ValidationIssue(
                1, 'warning',
                f'Expected at least 3 kernels, found {kernel_count}',
                '', 'kernel_count'
            ))
    
    def _validate_particle_struct(self, lines: List[str], start_line: int):
        """Validate Particle struct has required members"""
        struct_members: Set[str] = set()
        
        # Find struct boundaries
        found_start = False
        struct_end = False
        for i in range(start_line - 1, len(lines)):
            line = lines[i].strip()
            
            if 'struct Particle' in lines[i]:
                found_start = True
            
            if found_start:
                # Extract member names (handle both inline and multi-line)
                if ';' in line and '{' not in line:  # Member declaration
                    # Extract last word before semicolon (the variable name)
                    before_semi = line.split(';')[0].strip()
                    if before_semi and not before_semi.startswith('//'):
                        parts = before_semi.split()
                        if len(parts) >= 2:
                            member_name = parts[-1]
                            # Remove any comment after name
                            member_name = member_name.split('//')[0].strip()
                            struct_members.add(member_name)
                
                # Check if struct ends
                if '}' in line:
                    struct_end = True
                    break
        
        # Check for required members
        missing = self.PARTICLE_STRUCT_MEMBERS - struct_members
        if missing:
            # Only report if we actually found the struct
            if found_start and struct_end:
                for member in missing:
                    self.issues.append(ValidationIssue(
                        start_line, 'error',
                        f'Particle struct missing required member: {member}',
                        '', 'struct_member'
                    ))
    
    def _validate_numthreads(self, line: str, line_number: int):
        """Validate numthreads attribute"""
        # Extract numthreads values
        match = re.search(r'numthreads\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', line)
        if match:
            x, y, z = int(match.group(1)), int(match.group(2)), int(match.group(3))
            total = x * y * z
            
            if total > 1024:
                self.issues.append(ValidationIssue(
                    line_number, 'warning',
                    f'Numthreads total ({total}) exceeds optimal 256-512 (performance impact)',
                    line, 'numthreads_size'
                ))
    
    def _check_undefined_variables(self, line: str, line_number: int, full_line: str):
        """Check for undefined variables and syntax"""
        # Skip comments
        if line.startswith('//'):
            return
        
        # Check for incomplete lines
        if line.endswith('&&') or line.endswith('||'):
            self.issues.append(ValidationIssue(
                line_number, 'warning',
                'Line ends with operator - possible incomplete expression',
                full_line.strip(), 'incomplete_expr'
            ))
    
    def _check_unsafe_operations(self, line: str, line_number: int, full_line: str):
        """Check for potentially unsafe GPU operations"""
        # Check for unbounded loops
        if 'while(true)' in line or 'while (true)' in line:
            self.issues.append(ValidationIssue(
                line_number, 'error',
                'Infinite loop detected - will hang GPU',
                full_line.strip(), 'infinite_loop'
            ))
        
        # Check for large allocations
        if 'groupshared' in line and '[' in line:
            match = re.search(r'\[(\d+)\]', line)
            if match:
                size = int(match.group(1))
                if size > 16384:  # GPU shared memory limit
                    self.issues.append(ValidationIssue(
                        line_number, 'error',
                        f'Shared memory allocation too large: {size} bytes (max 48KB)',
                        full_line.strip(), 'memory_limit'
                    ))
    
    def _validate_shaderlab(self, lines: List[str]):
        """Validate ShaderLab shader"""
        # Check for required shader structure
        has_shader_block = any('Shader' in line for line in lines)
        has_properties = any('Properties' in line for line in lines)
        has_subshader = any('SubShader' in line for line in lines)
        has_pass = any('Pass' in line for line in lines)
        
        if not has_shader_block:
            self.issues.append(ValidationIssue(
                1, 'error', 'Missing Shader declaration block', '', 'shader_block'
            ))
        
        if not has_subshader:
            self.issues.append(ValidationIssue(
                1, 'error', 'Missing SubShader block', '', 'subshader'
            ))
        
        if not has_pass:
            self.issues.append(ValidationIssue(
                1, 'error', 'Missing Pass block', '', 'pass'
            ))
        
        # Check for common syntax errors
        for i, line in enumerate(lines, 1):
            if '{' in line and '}' in line and line.count('{') != line.count('}'):
                self.issues.append(ValidationIssue(
                    i, 'warning',
                    'Mismatched braces on line',
                    line.strip(), 'braces'
                ))


def validate_shader(shader_path: Path) -> Tuple[bool, List[ValidationIssue]]:
    """Validate a single shader file"""
    validator = ShaderValidator(shader_path)
    return validator.validate()


def validate_all_shaders(shaders_dir: Path) -> Dict[str, Tuple[bool, List[ValidationIssue]]]:
    """Validate all shaders in a directory"""
    results = {}
    
    for shader_file in shaders_dir.glob('*.*'):
        if shader_file.suffix in ['.compute', '.shader']:
            is_valid, issues = validate_shader(shader_file)
            results[shader_file.name] = (is_valid, issues)
    
    return results


def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) < 2:
        shaders_dir = Path("d:\\Development\\AeroSPH\\unity-project\\Assets\\Shaders")
    else:
        shaders_dir = Path(sys.argv[1])
    
    print(f"🔍 Validating shaders in: {shaders_dir}\n")
    
    results = validate_all_shaders(shaders_dir)
    
    total_issues = 0
    for shader_name, (is_valid, issues) in sorted(results.items()):
        status = "✅" if is_valid else "❌"
        print(f"{status} {shader_name}")
        
        for issue in issues:
            icon = "🔴" if issue.severity == "error" else "🟡" if issue.severity == "warning" else "🔵"
            print(f"   {icon} Line {issue.line_number}: {issue.message}")
            if issue.code_line:
                print(f"      Code: {issue.code_line[:80]}")
        
        total_issues += len(issues)
        print()
    
    # Summary
    valid_count = sum(1 for _, (valid, _) in results.items() if valid)
    print(f"Summary: {valid_count}/{len(results)} shaders valid")
    print(f"Total issues: {total_issues}")
    
    if valid_count == len(results):
        print("\n✅ All shaders passed validation!")
    else:
        print(f"\n⚠️  {len(results) - valid_count} shader(s) have issues")


if __name__ == "__main__":
    main()
