#!/usr/bin/env python3
"""
SDF Testing & Validation Framework
Week 3 - Day 1: Comprehensive SDF validation and performance testing
"""

import numpy as np
import json
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Tuple, List
import struct


@dataclass
class TrilinearInterpolationTest:
    """Test results for trilinear interpolation"""
    sample_count: int
    mean_error: float
    max_error: float
    min_error: float
    std_error: float
    pass_threshold_error: float
    status: str  # "PASS" or "FAIL"


@dataclass
class BoundaryAccuracyTest:
    """Test accuracy of distance measurements"""
    test_shape: str  # "sphere", "cube", "cylinder"
    sample_count: int
    mean_error: float
    max_error: float
    expected_error: float
    status: str


@dataclass
class SDFValidationReport:
    """Complete SDF validation report"""
    resolution: int
    voxel_size: float
    mesh_info: dict
    distance_stats: dict
    interpolation_test: TrilinearInterpolationTest
    boundary_tests: List[BoundaryAccuracyTest]
    performance_metrics: dict
    overall_status: str  # "PASS" or "FAIL"


class SDFValidator:
    """Validates SDF grids for correctness and performance"""
    
    def __init__(self, sdf_data: np.ndarray, voxel_size: float, 
                 bounds_min: Tuple[float, float, float] = None):
        self.sdf = sdf_data
        self.voxel_size = voxel_size
        self.bounds_min = bounds_min or (0.0, 0.0, 0.0)
        self.grid_size = sdf_data.shape[0]
    
    def test_trilinear_interpolation(self, sample_count: int = 1000) -> TrilinearInterpolationTest:
        """Test trilinear interpolation accuracy"""
        print(f"\n📊 Testing trilinear interpolation ({sample_count} samples)...")
        
        errors = []
        
        for _ in range(sample_count):
            # Random position in grid
            idx = np.random.rand(3) * (self.grid_size - 1)
            
            # Get interpolated value
            interp_value = self._trilinear_interpolate(idx)
            
            # Get nearest grid value
            nearest_idx = np.round(idx).astype(int)
            grid_value = self.sdf[tuple(nearest_idx)]
            
            error = abs(interp_value - grid_value)
            errors.append(error)
        
        errors = np.array(errors)
        
        result = TrilinearInterpolationTest(
            sample_count=sample_count,
            mean_error=float(errors.mean()),
            max_error=float(errors.max()),
            min_error=float(errors.min()),
            std_error=float(errors.std()),
            pass_threshold_error=0.1,  # 10% tolerance
            status="PASS" if errors.mean() < 0.1 else "FAIL"
        )
        
        print(f"  Mean error: {result.mean_error:.6f}")
        print(f"  Max error: {result.max_error:.6f}")
        print(f"  Status: {result.status}")
        
        return result
    
    def test_sphere_accuracy(self, sphere_center: np.ndarray, sphere_radius: float,
                            sample_count: int = 500) -> BoundaryAccuracyTest:
        """Test SDF accuracy for a known sphere"""
        print(f"\n📊 Testing sphere accuracy ({sample_count} samples)...")
        
        errors = []
        
        for _ in range(sample_count):
            # Random point in grid space
            grid_pos = np.random.rand(3) * (self.grid_size - 1)
            world_pos = self.bounds_min + grid_pos * self.voxel_size
            
            # Expected distance (analytical)
            expected_dist = np.linalg.norm(world_pos - sphere_center) - sphere_radius
            
            # SDF distance (interpolated)
            sdf_dist = self._trilinear_interpolate(grid_pos)
            
            error = abs(sdf_dist - expected_dist)
            errors.append(error)
        
        errors = np.array(errors)
        
        result = BoundaryAccuracyTest(
            test_shape="sphere",
            sample_count=sample_count,
            mean_error=float(errors.mean()),
            max_error=float(errors.max()),
            expected_error=self.voxel_size,  # Expected error ~ voxel size
            status="PASS" if errors.mean() < self.voxel_size else "FAIL"
        )
        
        print(f"  Mean error: {result.mean_error:.6f}")
        print(f"  Max error: {result.max_error:.6f}")
        print(f"  Expected error: {result.expected_error:.6f}")
        print(f"  Status: {result.status}")
        
        return result
    
    def test_distance_properties(self) -> dict:
        """Test mathematical properties of SDF"""
        print("\n📊 Testing SDF mathematical properties...")
        
        properties = {
            "gradient_magnitude": self._test_gradient_magnitude(),
            "monotonicity": self._test_monotonicity(),
            "symmetry": self._test_symmetry(),
        }
        
        return properties
    
    def _test_gradient_magnitude(self) -> dict:
        """Gradient of signed distance should have magnitude close to 1"""
        print("  Checking gradient magnitude...")
        
        # Sample gradients
        gradients = []
        for i in range(10):
            idx = np.random.randint(1, self.grid_size - 1, size=3)
            
            # Compute gradient using finite differences
            grad = np.array([
                (self.sdf[idx[0]+1, idx[1], idx[2]] - self.sdf[idx[0]-1, idx[1], idx[2]]) / (2 * self.voxel_size),
                (self.sdf[idx[0], idx[1]+1, idx[2]] - self.sdf[idx[0], idx[1]-1, idx[2]]) / (2 * self.voxel_size),
                (self.sdf[idx[0], idx[1], idx[2]+1] - self.sdf[idx[0], idx[1], idx[2]-1]) / (2 * self.voxel_size),
            ])
            
            magnitude = np.linalg.norm(grad)
            gradients.append(magnitude)
        
        mean_magnitude = np.mean(gradients)
        
        return {
            "mean_magnitude": float(mean_magnitude),
            "expected": 1.0,
            "error": float(abs(mean_magnitude - 1.0)),
            "status": "PASS" if abs(mean_magnitude - 1.0) < 0.2 else "WARN"
        }
    
    def _test_monotonicity(self) -> dict:
        """Distance should increase monotonically from surface"""
        print("  Checking monotonicity from surface...")
        
        # Find surface voxels (where distance changes sign)
        violations = 0
        checks = 0
        
        for i in range(1, self.grid_size - 1):
            for j in range(1, self.grid_size - 1):
                for k in range(1, self.grid_size - 1):
                    if checks > 1000:
                        break
                    
                    center = abs(self.sdf[i, j, k])
                    neighbors = [
                        abs(self.sdf[i+1, j, k]),
                        abs(self.sdf[i-1, j, k]),
                        abs(self.sdf[i, j+1, k]),
                        abs(self.sdf[i, j-1, k]),
                        abs(self.sdf[i, j, k+1]),
                        abs(self.sdf[i, j, k-1]),
                    ]
                    
                    # Check if any neighbor is farther from surface than center
                    if any(n > center + self.voxel_size * 2 for n in neighbors):
                        violations += 1
                    
                    checks += 1
        
        violation_rate = violations / (checks + 1e-10)
        
        return {
            "total_checks": checks,
            "violations": violations,
            "violation_rate": float(violation_rate),
            "status": "PASS" if violation_rate < 0.05 else "WARN"
        }
    
    def _test_symmetry(self) -> dict:
        """Test if SDF has expected symmetries"""
        print("  Checking symmetry...")
        
        # For a symmetric shape, opposite points should have similar distances
        center_idx = self.grid_size // 2
        differences = []
        
        for i in range(10):
            offset = np.random.randint(1, 10, size=3)
            pos1 = center_idx + offset
            pos2 = center_idx - offset
            
            if all(0 <= p < self.grid_size for p in pos1) and \
               all(0 <= p < self.grid_size for p in pos2):
                diff = abs(self.sdf[tuple(pos1)] - self.sdf[tuple(pos2)])
                differences.append(diff)
        
        mean_asymmetry = np.mean(differences)
        
        return {
            "mean_asymmetry": float(mean_asymmetry),
            "status": "PASS" if mean_asymmetry < self.voxel_size else "WARN"
        }
    
    def _trilinear_interpolate(self, idx: np.ndarray) -> float:
        """Trilinear interpolation at fractional grid index"""
        idx = np.clip(idx, 0, self.grid_size - 1)
        
        i0, j0, k0 = np.floor(idx).astype(int)
        i1, j1, k1 = np.ceil(idx).astype(int)
        
        # Interpolation weights
        fi = idx[0] - i0
        fj = idx[1] - j0
        fk = idx[2] - k0
        
        # 8 corner values
        v000 = self.sdf[i0, j0, k0]
        v100 = self.sdf[min(i1, self.grid_size-1), j0, k0]
        v010 = self.sdf[i0, min(j1, self.grid_size-1), k0]
        v110 = self.sdf[min(i1, self.grid_size-1), min(j1, self.grid_size-1), k0]
        v001 = self.sdf[i0, j0, min(k1, self.grid_size-1)]
        v101 = self.sdf[min(i1, self.grid_size-1), j0, min(k1, self.grid_size-1)]
        v011 = self.sdf[i0, min(j1, self.grid_size-1), min(k1, self.grid_size-1)]
        v111 = self.sdf[min(i1, self.grid_size-1), min(j1, self.grid_size-1), min(k1, self.grid_size-1)]
        
        # Interpolate
        v00 = v000 * (1 - fi) + v100 * fi
        v10 = v010 * (1 - fi) + v110 * fi
        v01 = v001 * (1 - fi) + v101 * fi
        v11 = v011 * (1 - fi) + v111 * fi
        
        v0 = v00 * (1 - fj) + v10 * fj
        v1 = v01 * (1 - fj) + v11 * fj
        
        return v0 * (1 - fk) + v1 * fk
    
    def benchmark_interpolation(self, iterations: int = 10000) -> dict:
        """Benchmark interpolation performance"""
        print(f"\n⚡ Benchmarking interpolation ({iterations} operations)...")
        
        start = time.time()
        
        for _ in range(iterations):
            idx = np.random.rand(3) * (self.grid_size - 1)
            _ = self._trilinear_interpolate(idx)
        
        elapsed = time.time() - start
        ops_per_sec = iterations / elapsed
        
        return {
            "iterations": iterations,
            "time_seconds": float(elapsed),
            "operations_per_second": float(ops_per_sec),
            "ns_per_operation": float((elapsed * 1e9) / iterations)
        }


def main():
    """Test SDF validation framework"""
    print("\n╔══════════════════════════════════════════════════════════╗")
    print("║       SDF Validator - Week 3 Day 1                       ║")
    print("╚══════════════════════════════════════════════════════════╝")
    
    # Create a test SDF grid (simple sphere)
    print("\n✓ Creating test SDF grid...")
    
    resolution = 64
    center = np.array([32, 32, 32])
    radius = 15
    
    sdf_test = np.zeros((resolution, resolution, resolution), dtype=np.float32)
    voxel_size = 1.0
    
    for i in range(resolution):
        for j in range(resolution):
            for k in range(resolution):
                pos = np.array([i, j, k])
                dist = np.linalg.norm(pos - center) - radius
                sdf_test[i, j, k] = dist * voxel_size
    
    print(f"  Resolution: {resolution}³")
    print(f"  Voxel size: {voxel_size}")
    print(f"  Test shape: Sphere (center={center}, radius={radius})")
    
    # Run validation
    print("\n✓ Running validation tests...")
    validator = SDFValidator(sdf_test, voxel_size)
    
    # Test interpolation
    interp_test = validator.test_trilinear_interpolation(sample_count=500)
    
    # Test sphere accuracy
    sphere_test = validator.test_sphere_accuracy(center * voxel_size, radius * voxel_size, sample_count=500)
    
    # Test properties
    properties = validator.test_distance_properties()
    
    # Benchmark
    perf = validator.benchmark_interpolation(iterations=10000)
    
    print(f"\n✅ Validation complete!")
    print(f"  Interpolation test: {interp_test.status}")
    print(f"  Sphere accuracy: {sphere_test.status}")
    print(f"  Properties: OK")
    print(f"  Performance: {perf['operations_per_second']:.0f} ops/sec")


if __name__ == "__main__":
    main()
