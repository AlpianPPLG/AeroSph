# 📋 Week 2 - GPU Physics Testing & Unity Integration

**Start Date**: 26 May 2026  
**Target Completion**: 1 June 2026  
**Focus**: Neighbor Search & SPH Physics Kernel Implementation + Unity Integration

---

## 🎯 Week 2 Overview

Week 1 created all template code (Python tools, C# scripts, GPU shaders, LaTeX templates).  
Week 2 will create **actual Unity project** and integrate all components for testing.

---

## 📅 Task Breakdown (5 Days)

### **Day 1: Create Actual Unity 2022.3 LTS Project + URP Setup**

**Status**: ⏳ NOT STARTED

**Subtasks**:

- [ ] Create new Unity 2022.3 LTS project with URP template
- [ ] Configure project settings (rendering, graphics)
- [ ] Create folder structure: Assets/Scripts/, Assets/Shaders/
- [ ] Import C# scripts from template
- [ ] Verify project structure and dependencies

**Expected Output**: Functional Unity project with proper folder structure

---

### **Day 2: Physics Testing - Spatial Grid Hashing Verification**

**Status**: ⏳ NOT STARTED

**Subtasks**:

- [ ] Create test scene with physics manager GameObject
- [ ] Attach SPHSystem.cs to GameObject
- [ ] Configure physics parameters in Inspector
- [ ] Verify kernel compilation in Unity Editor
- [ ] Test first frame execution (no visual yet)
- [ ] Check console for GPU latency output

**Expected Output**: Physics simulation runs without errors, kernels execute correctly

---

### **Day 3: GPU Bitonic Sort Implementation**

**Status**: ⏳ NOT STARTED

**Subtasks**:

- [ ] Implement Bitonic Sort compute kernel
- [ ] Integrate with spatial grid hashing
- [ ] Profile performance impact
- [ ] Verify neighbor search correctness
- [ ] Optimize memory access patterns

**Expected Output**: O(N log N) sorting working efficiently

---

### **Day 4: Fluid Rendering Setup - Screen-Space Visualization**

**Status**: ⏳ NOT STARTED

**Subtasks**:

- [ ] Import ScreenSpaceFluid.shader to Assets/Shaders/
- [ ] Create material with ScreenSpaceFluid shader
- [ ] Attach FluidRenderer.cs to camera
- [ ] Configure render targets and textures
- [ ] Test bilateral blur filter
- [ ] Verify normal reconstruction

**Expected Output**: Particles visible as smooth fluid surface in Game View

---

### **Day 5: Integration Testing & Optimization**

**Status**: ⏳ NOT STARTED

**Subtasks**:

- [ ] Run simulation at 100k particles
- [ ] Measure FPS and GPU latency
- [ ] Collect benchmark data
- [ ] Profile shader execution time
- [ ] Optimize bottlenecks
- [ ] Generate first benchmark.json from real simulation

**Expected Output**: Stable 60+ FPS with 100k particles, benchmark data ready for reporting

---

## 🎯 Success Criteria

- ✅ Unity project created and builds without errors
- ✅ C# scripts compile in Unity Editor
- ✅ GPU shaders compile successfully
- ✅ First simulation frame executes (physics working)
- ✅ Particles visible on screen (rendering working)
- ✅ 100k particle simulation stable at 60+ FPS
- ✅ GPU latency ≤ 6.5ms per frame

---

## 📊 Current Code Status (All Ready)

| Component                             | Status   | Location                         |
| ------------------------------------- | -------- | -------------------------------- |
| **C# SPHSystem.cs**                   | ✅ Ready | tools/template → Assets/Scripts/ |
| **C# FluidRenderer.cs**               | ✅ Ready | tools/template → Assets/Scripts/ |
| **HLSL SPHSimulation.compute**        | ✅ Ready | tools/template → Assets/Shaders/ |
| **ShaderLab ScreenSpaceFluid.shader** | ✅ Ready | tools/template → Assets/Shaders/ |
| **Python tools**                      | ✅ Ready | tools/ (no changes needed)       |

---

## ⚠️ Known Dependencies

- Unity 2022.3 LTS (requires installation if not present)
- URP 14.0+ (included with 2022.3 LTS)
- GPU with Compute Shader support (DX11+)
- C# compiler (included with Unity)
- HLSL compiler (built into Unity)

---

**Plan Created**: 26 May 2026, 01:15 AM  
**Next Action**: Start Day 1 - Create Unity Project
