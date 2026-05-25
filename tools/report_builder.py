"""
Report Builder Module - LaTeX PDF Report Generation
Uses Jinja2 template engine to inject benchmark data into LaTeX templates,
then compiles to PDF using pdflatex.
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import tempfile
from jinja2 import Environment, FileSystemLoader, TemplateNotFound


class LaTeXReportBuilder:
    """Build PDF reports from benchmark data using LaTeX templates"""
    
    def __init__(self, template_path: Optional[str] = None):
        """
        Initialize report builder.
        
        Args:
            template_path: Path to custom LaTeX template (uses default if None)
        """
        if template_path is None:
            # Use default template
            template_path = Path(__file__).parent.parent / 'templates' / 'report_template.tex'
        
        self.template_path = Path(template_path)
        self.template_dir = self.template_path.parent
        self.template_name = self.template_path.name
    
    def load_benchmark_data(self, data_path: str) -> Dict[str, Any]:
        """Load benchmark data from JSON file"""
        with open(data_path, 'r') as f:
            data = json.load(f)
        return data
    
    def render_template(self, benchmark_data: Dict[str, Any]) -> str:
        """
        Render LaTeX template with benchmark data using Jinja2.
        
        Args:
            benchmark_data: Dictionary containing benchmark statistics
        
        Returns:
            Rendered LaTeX document content
        """
        # Create Jinja2 environment
        env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            variable_start_string='((',
            variable_end_string='))',
            comment_start_string='((#',
            comment_end_string='#))',
            line_comment_prefix='((##'
        )
        
        try:
            template = env.get_template(self.template_name)
        except TemplateNotFound:
            raise FileNotFoundError(f"LaTeX template not found: {self.template_path}")
        
        # Extract benchmark values
        benchmark_info = benchmark_data.get('benchmark', {})
        
        render_vars = {
            'particle_count': benchmark_info.get('particle_count', 'N/A'),
            'total_frames': benchmark_info.get('total_frames', 'N/A'),
            'avg_fps': f"{benchmark_info.get('avg_fps', 0):.2f}",
            'min_fps': f"{benchmark_info.get('min_fps', 0):.2f}",
            'max_fps': f"{benchmark_info.get('max_fps', 0):.2f}",
            'std_fps': f"{benchmark_info.get('std_fps', 0):.2f}",
            'avg_gpu_latency': f"{benchmark_info.get('avg_gpu_latency_ms', 0):.2f}",
            'min_gpu_latency': f"{benchmark_info.get('min_gpu_latency_ms', 0):.2f}",
            'max_gpu_latency': f"{benchmark_info.get('max_gpu_latency_ms', 0):.2f}",
            'avg_vram_mb': f"{benchmark_info.get('avg_vram_mb', 0):.2f}",
            'peak_vram_mb': f"{benchmark_info.get('peak_vram_mb', 0):.2f}",
            'simulation_time': f"{benchmark_info.get('simulation_time_seconds', 0):.2f}",
            'parameters': benchmark_info.get('parameters', {})
        }
        
        return template.render(**render_vars)
    
    def compile_latex_to_pdf(self, tex_content: str, output_path: str) -> bool:
        """
        Compile LaTeX content to PDF using pdflatex.
        
        Args:
            tex_content: LaTeX document content
            output_path: Path to output PDF file
        
        Returns:
            True if successful, False otherwise
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create temporary directory for LaTeX compilation
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            tex_file = tmpdir / 'report.tex'
            
            # Write LaTeX content
            with open(tex_file, 'w', encoding='utf-8') as f:
                f.write(tex_content)
            
            # Try to compile with pdflatex
            try:
                result = subprocess.run(
                    ['pdflatex', '-interaction=nonstopmode', '-output-directory', str(tmpdir), str(tex_file)],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    # Copy PDF to output location
                    pdf_file = tmpdir / 'report.pdf'
                    if pdf_file.exists():
                        with open(pdf_file, 'rb') as src:
                            with open(output_path, 'wb') as dst:
                                dst.write(src.read())
                        return True
                    else:
                        return False
                else:
                    # Print compilation log
                    print("pdflatex compilation errors:")
                    print(result.stdout)
                    return False
            
            except FileNotFoundError:
                # pdflatex not found
                print("Warning: pdflatex not found on system. PDF compilation skipped.")
                print("Please install LaTeX distribution (MiKTeX, TeX Live, or MacTeX)")
                return False
            
            except subprocess.TimeoutExpired:
                print("Error: LaTeX compilation timed out (> 30 seconds)")
                return False
            
            except Exception as e:
                print(f"Error during LaTeX compilation: {e}")
                return False


def build_latex_report(
    benchmark_data_path: str,
    output_pdf_path: str,
    template_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Build complete PDF report from benchmark data.
    
    Args:
        benchmark_data_path: Path to benchmark JSON file
        output_pdf_path: Path to output PDF file
        template_path: Optional path to custom LaTeX template
    
    Returns:
        Dictionary with build result and statistics
    """
    
    # Load data
    data_path = Path(benchmark_data_path)
    if not data_path.exists():
        raise FileNotFoundError(f"Benchmark data not found: {benchmark_data_path}")
    
    builder = LaTeXReportBuilder(template_path)
    benchmark_data = builder.load_benchmark_data(str(data_path))
    
    # Render template
    tex_content = builder.render_template(benchmark_data)
    
    # Compile to PDF
    success = builder.compile_latex_to_pdf(tex_content, output_pdf_path)
    
    if success:
        output_path = Path(output_pdf_path)
        return {
            'success': True,
            'message': 'PDF report compiled successfully',
            'output_file': str(output_path),
            'file_size_mb': output_path.stat().st_size / (1024 * 1024) if output_path.exists() else 0
        }
    else:
        # Fallback: save LaTeX content as text file
        fallback_path = Path(output_pdf_path).with_suffix('.tex')
        with open(fallback_path, 'w', encoding='utf-8') as f:
            f.write(tex_content)
        
        return {
            'success': False,
            'message': 'PDF compilation failed. LaTeX source saved instead.',
            'output_file': str(fallback_path),
            'warning': 'pdflatex compiler may not be installed. Install LaTeX distribution to generate PDF.'
        }
