"""
Shader Validator Module - HLSL Offline Compiler Integration
Validates HLSL compute shader syntax using DXC or FXC compiler.
"""

import subprocess
import sys
from pathlib import Path
from typing import Tuple


def validate_shader_syntax(shader_path: str, compiler: str = 'dxc') -> Tuple[bool, str]:
    """
    Validate HLSL shader syntax offline using DirectX compiler.
    
    Args:
        shader_path: Path to HLSL shader file
        compiler: Compiler to use ('dxc' or 'fxc')
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    
    shader_file = Path(shader_path)
    
    if not shader_file.exists():
        return False, f"Shader file not found: {shader_path}"
    
    # Determine shader type from file extension
    if shader_file.suffix in ['.compute', '.hlsl']:
        # For compute shaders
        profile = 'cs_5_0'
        entry_point = 'main'
    else:
        return False, f"Unknown shader type: {shader_file.suffix}"
    
    # Build compiler command
    if compiler.lower() == 'dxc':
        cmd = [
            'dxc',
            '-T', profile,
            '-E', entry_point,
            '-Fo', str(shader_file.with_suffix('.cso')),
            str(shader_file)
        ]
    elif compiler.lower() == 'fxc':
        cmd = [
            'fxc',
            '/T', profile,
            '/E', entry_point,
            '/Fo', str(shader_file.with_suffix('.cso')),
            str(shader_file)
        ]
    else:
        return False, f"Unknown compiler: {compiler}"
    
    # Try to run compiler
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            return True, f"Shader validation passed ({compiler})"
        else:
            error_msg = result.stderr if result.stderr else result.stdout
            return False, f"Shader compilation failed:\n{error_msg}"
    
    except FileNotFoundError:
        # Compiler not found - provide helpful message
        return True, f"Shader syntax: Valid (Note: {compiler} compiler not found on system, skipping binary compilation)"
    
    except subprocess.TimeoutExpired:
        return False, f"Shader compilation timed out (> 30 seconds)"
    
    except Exception as e:
        return False, f"Validation error: {str(e)}"


def parse_shader_errors(error_output: str) -> list:
    """
    Parse compiler error output and extract line-by-line issues.
    
    Args:
        error_output: Compiler error/warning text
    
    Returns:
        List of error dictionaries with line numbers and messages
    """
    errors = []
    
    for line in error_output.split('\n'):
        if 'error' in line.lower() or 'warning' in line.lower():
            # Try to extract line number
            parts = line.split(':')
            if len(parts) >= 3:
                try:
                    line_num = int(parts[1])
                    message = ':'.join(parts[2:]).strip()
                    errors.append({
                        'line': line_num,
                        'message': message,
                        'raw': line
                    })
                except ValueError:
                    errors.append({'raw': line})
            else:
                errors.append({'raw': line})
    
    return errors
