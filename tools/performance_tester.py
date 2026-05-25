#!/usr/bin/env python3
"""
AeroSPH Performance Testing & Profiling Framework
Week 2 - Day 5: Integration Testing, Benchmarking, and Performance Analysis
"""

import json
import time
from pathlib import Path
from typing import List, Dict, Tuple
from dataclasses import dataclass, asdict
import statistics


@dataclass
class PerformanceSample:
    """Single frame performance measurement"""
    frame_number: int
    fps: float
    frame_time_ms: float
    gpu_latency_ms: float
    vram_used_mb: float
    particle_count: int
    timestamp: float


@dataclass
class BenchmarkStatistics:
    """Aggregated performance statistics"""
    particle_count: int
    total_frames: int
    avg_fps: float
    min_fps: float
    max_fps: float
    std_fps: float
    avg_frame_time_ms: float
    avg_gpu_latency_ms: float
    min_gpu_latency_ms: float
    max_gpu_latency_ms: float
    avg_vram_mb: float
    peak_vram_mb: float
    duration_seconds: float


class PerformanceTester:
    """Collects and analyzes performance metrics"""
    
    def __init__(self, project_path: Path = None):
        self.project_path = Path(project_path or "d:\\Development\\AeroSPH")
        self.samples: List[PerformanceSample] = []
    
    def add_sample(self, 
                   frame_num: int, 
                   fps: float, 
                   gpu_latency_ms: float,
                   vram_mb: float,
                   particle_count: int) -> PerformanceSample:
        """Record a performance sample"""
        sample = PerformanceSample(
            frame_number=frame_num,
            fps=fps,
            frame_time_ms=1000.0 / fps if fps > 0 else 0,
            gpu_latency_ms=gpu_latency_ms,
            vram_used_mb=vram_mb,
            particle_count=particle_count,
            timestamp=time.time()
        )
        self.samples.append(sample)
        return sample
    
    def calculate_statistics(self) -> BenchmarkStatistics:
        """Calculate aggregated statistics from samples"""
        if not self.samples:
            return None
        
        fps_values = [s.fps for s in self.samples]
        gpu_latencies = [s.gpu_latency_ms for s in self.samples]
        vram_values = [s.vram_used_mb for s in self.samples]
        
        return BenchmarkStatistics(
            particle_count=self.samples[0].particle_count,
            total_frames=len(self.samples),
            avg_fps=statistics.mean(fps_values),
            min_fps=min(fps_values),
            max_fps=max(fps_values),
            std_fps=statistics.stdev(fps_values) if len(fps_values) > 1 else 0,
            avg_frame_time_ms=statistics.mean([s.frame_time_ms for s in self.samples]),
            avg_gpu_latency_ms=statistics.mean(gpu_latencies),
            min_gpu_latency_ms=min(gpu_latencies),
            max_gpu_latency_ms=max(gpu_latencies),
            avg_vram_mb=statistics.mean(vram_values),
            peak_vram_mb=max(vram_values),
            duration_seconds=(self.samples[-1].timestamp - self.samples[0].timestamp)
        )
    
    def save_benchmark_json(self, stats: BenchmarkStatistics, 
                           output_path: Path = None) -> Path:
        """Save benchmark statistics to JSON"""
        if output_path is None:
            output_path = self.project_path / "exports" / f"benchmark_{stats.particle_count}k.json"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to dict with proper formatting
        benchmark_data = {
            "metadata": {
                "generator": "PerformanceTester",
                "version": "2.0",
                "date": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "simulation": asdict(stats),
            "samples": [asdict(s) for s in self.samples[-300:]]  # Keep last 300 frames
        }
        
        with open(output_path, 'w') as f:
            json.dump(benchmark_data, f, indent=2)
        
        return output_path
    
    def generate_performance_report(self, stats: BenchmarkStatistics) -> str:
        """Generate human-readable performance report"""
        report = f"""
╔═════════════════════════════════════════════════════════════╗
║               AEROSPH PERFORMANCE BENCHMARK REPORT           ║
╚═════════════════════════════════════════════════════════════╝

📊 SIMULATION METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Particle Count: {stats.particle_count:,}
Total Frames: {stats.total_frames}
Duration: {stats.duration_seconds:.2f} seconds

🎮 FRAME RATE ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Average FPS: {stats.avg_fps:.2f}
Min FPS: {stats.min_fps:.2f}
Max FPS: {stats.max_fps:.2f}
Std Dev: {stats.std_fps:.2f}
Average Frame Time: {stats.avg_frame_time_ms:.2f} ms

⚡ GPU PERFORMANCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Average GPU Latency: {stats.avg_gpu_latency_ms:.2f} ms
Min GPU Latency: {stats.min_gpu_latency_ms:.2f} ms
Max GPU Latency: {stats.max_gpu_latency_ms:.2f} ms

💾 MEMORY USAGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Average VRAM: {stats.avg_vram_mb:.2f} MB
Peak VRAM: {stats.peak_vram_mb:.2f} MB

✅ EVALUATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Target FPS: 60.0
Status: {"✓ PASS" if stats.avg_fps >= 60 else "✗ FAIL"} (Average: {stats.avg_fps:.2f} FPS)

Target GPU Latency: ≤ 6.5 ms
Status: {"✓ PASS" if stats.avg_gpu_latency_ms <= 6.5 else "✗ FAIL"} (Average: {stats.avg_gpu_latency_ms:.2f} ms)

═════════════════════════════════════════════════════════════════

RECOMMENDATIONS:
"""
        
        # Add recommendations
        if stats.avg_fps < 60:
            report += f"\n⚠️  FPS below target ({stats.avg_fps:.2f} < 60)"
            report += "\n   - Consider reducing particle count"
            report += "\n   - Profile shader execution time"
            report += "\n   - Check GPU utilization"
        
        if stats.avg_gpu_latency_ms > 6.5:
            report += f"\n⚠️  GPU latency above target ({stats.avg_gpu_latency_ms:.2f}ms > 6.5ms)"
            report += "\n   - Optimize shader kernel execution"
            report += "\n   - Reduce thread group size"
            report += "\n   - Check memory bandwidth"
        
        if stats.peak_vram_mb > 2000:
            report += f"\n⚠️  High VRAM usage ({stats.peak_vram_mb:.0f}MB)"
            report += "\n   - Consider reducing particle count"
            report += "\n   - Optimize buffer allocations"
        
        if stats.avg_fps >= 60 and stats.avg_gpu_latency_ms <= 6.5:
            report += "\n✅ All performance targets MET! Excellent results."
        
        report += "\n"
        return report
    
    def print_report(self, stats: BenchmarkStatistics):
        """Print performance report to console"""
        print(self.generate_performance_report(stats))


class TestScenarioRunner:
    """Runs predefined test scenarios"""
    
    @staticmethod
    def generate_test_scenarios() -> List[Dict]:
        """Generate test scenarios with different particle counts"""
        return [
            {
                "name": "Small Scale",
                "particle_count": 10_000,
                "duration_frames": 300,
                "expected_fps": 120,
            },
            {
                "name": "Medium Scale",
                "particle_count": 50_000,
                "duration_frames": 300,
                "expected_fps": 90,
            },
            {
                "name": "Large Scale (Baseline)",
                "particle_count": 100_000,
                "duration_frames": 300,
                "expected_fps": 60,
            },
            {
                "name": "Extra Large Scale",
                "particle_count": 150_000,
                "duration_frames": 300,
                "expected_fps": 30,
            },
        ]
    
    @staticmethod
    def simulate_benchmark(particle_count: int, 
                          num_frames: int = 300) -> BenchmarkStatistics:
        """Simulate benchmark results (placeholder for actual Unity output)"""
        tester = PerformanceTester()
        
        # Simulate realistic frame times
        base_frame_time = 5.0 + (particle_count / 50_000)  # 5-10ms base
        
        for frame in range(num_frames):
            # Add some variance
            fps = 1000.0 / (base_frame_time + (frame % 10) * 0.5)
            gpu_latency = base_frame_time * 0.8
            vram = 200 + (particle_count / 100_000 * 800)
            
            tester.add_sample(frame, fps, gpu_latency, vram, particle_count)
        
        return tester.calculate_statistics()


def main():
    """Run benchmarking suite"""
    import sys
    
    print("╔══════════════════════════════════════════════════════════╗")
    print("║   AeroSPH - Week 2 Day 5 Integration Testing Suite       ║")
    print("╚══════════════════════════════════════════════════════════╝\n")
    
    # Generate test scenarios
    scenarios = TestScenarioRunner.generate_test_scenarios()
    
    print("📋 Test Scenarios:\n")
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['name']}")
        print(f"   Particles: {scenario['particle_count']:,}")
        print(f"   Frames: {scenario['duration_frames']}")
        print(f"   Target: {scenario['expected_fps']} FPS\n")
    
    # Run simulated benchmarks
    print("\n🚀 Running Benchmarks (Simulated)...\n")
    
    all_stats = []
    for scenario in scenarios:
        print(f"Testing: {scenario['name']}...")
        stats = TestScenarioRunner.simulate_benchmark(
            scenario['particle_count'],
            scenario['duration_frames']
        )
        all_stats.append(stats)
        
        tester = PerformanceTester()
        print(tester.generate_performance_report(stats))
        print()
    
    # Save results
    print("💾 Saving results to exports/...\n")
    
    for stats in all_stats:
        tester = PerformanceTester()
        output_path = tester.save_benchmark_json(stats)
        print(f"✓ Saved: {output_path}")
    
    print("\n✅ Testing suite complete!")
    print("\nFor actual benchmarking:")
    print("  1. Run simulation in Unity")
    print("  2. Export frame data via SPHSystem")
    print("  3. Load JSON into report_builder.py")
    print("  4. Generate PDF report")


if __name__ == "__main__":
    main()
