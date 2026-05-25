using UnityEngine;
using System.Runtime.InteropServices;
using System.Collections.Generic;

/// <summary>
/// SPHSystem - GPU-Accelerated SPH Fluid Simulation Controller
/// 
/// Manages ComputeBuffer allocation, shader dispatch, and particle lifecycle.
/// Uses HLSL compute shaders to simulate Smoothed-Particle Hydrodynamics on GPU.
/// 
/// Version: 1.1.0
/// Date: 26 May 2026
/// </summary>
public class SPHSystem : MonoBehaviour
{
    // Particle data structure (must match HLSL struct exactly - 48 bytes)
    [System.Serializable]
    public struct GPUParticle
    {
        public Vector3 position;      // 12 bytes
        public Vector3 velocity;      // 12 bytes
        public Vector3 force;         // 12 bytes
        public float density;         // 4 bytes
        public float pressure;        // 4 bytes
        public uint hashCellIndex;    // 4 bytes
        // Total: 48 bytes (3 floats = 12 bytes, aligned)
    }

    [Header("Simulation Parameters")]
    [SerializeField] private int particleCount = 102400;
    [SerializeField] private ComputeShader sphComputeShader;
    [SerializeField] private Material fluidMaterial;

    [Header("Physics Parameters")]
    [SerializeField] private float particleMass = 0.02f;
    [SerializeField] private float smoothingRadius = 0.1f;
    [SerializeField] private float restDensity = 1000.0f;
    [SerializeField] private float viscosity = 0.05f;
    [SerializeField] private float gasStiffness = 1.0f;
    [SerializeField] private Vector3 gravity = new Vector3(0, -9.81f, 0);

    [Header("Boundary Conditions")]
    [SerializeField] private Vector3 containerMin = new Vector3(-5, -5, -5);
    [SerializeField] private Vector3 containerMax = new Vector3(5, 5, 5);
    [SerializeField] private float boundaryDamping = 0.5f;

    // GPU Resources
    private ComputeBuffer particleBuffer;
    private ComputeBuffer spatialGridBuffer;
    private ComputeBuffer sortedCellParticlesBuffer;
    private ComputeBuffer cellStartEndBuffer;

    // Kernel IDs (cached for performance)
    private int kernelInit;
    private int kernelCalculateDensityPressure;
    private int kernelCalculateForces;
    private int kernelIntegrate;
    private int kernelHashSort;

    // Debug info
    private float currentSimulationTime = 0f;
    private int frameCount = 0;
    private float gpuLatency = 0f;

    void OnEnable()
    {
        if (sphComputeShader == null)
        {
            Debug.LogError("[SPHSystem] Compute shader not assigned!");
            enabled = false;
            return;
        }

        InitializeBuffers();
        CacheKernelIDs();
    }

    void OnDisable()
    {
        ReleaseBuffers();
    }

    void InitializeBuffers()
    {
        // Calculate stride (size of GPUParticle struct)
        int stride = System.Marshal.SizeOf(typeof(GPUParticle));
        Debug.Log($"[SPHSystem] Particle struct size: {stride} bytes");

        if (stride != 48)
        {
            Debug.LogWarning($"[SPHSystem] WARNING: Particle struct is {stride} bytes, expected 48 bytes!");
        }

        // Initialize particle data on CPU
        GPUParticle[] initialParticles = new GPUParticle[particleCount];
        for (int i = 0; i < particleCount; i++)
        {
            initialParticles[i].position = containerMin + Vector3.Scale(
                new Vector3(
                    Random.value * (containerMax.x - containerMin.x),
                    Random.value * (containerMax.y - containerMin.y),
                    Random.value * (containerMax.z - containerMin.z)
                ),
                Vector3.one
            );
            initialParticles[i].velocity = Vector3.zero;
            initialParticles[i].force = Vector3.zero;
            initialParticles[i].density = restDensity;
            initialParticles[i].pressure = 0f;
            initialParticles[i].hashCellIndex = 0;
        }

        // Create GPU buffers
        particleBuffer = new ComputeBuffer(particleCount, stride);
        particleBuffer.SetData(initialParticles);

        // Spatial grid structures
        int gridHashTableSize = Mathf.NextPowerOfTwo(particleCount * 2);
        spatialGridBuffer = new ComputeBuffer(particleCount, sizeof(uint) * 2); // hash + particle index pairs
        sortedCellParticlesBuffer = new ComputeBuffer(particleCount, sizeof(uint) * 2);
        cellStartEndBuffer = new ComputeBuffer(gridHashTableSize, sizeof(uint) * 2); // start/end indices

        Debug.Log($"[SPHSystem] Initialized buffers for {particleCount} particles");
        Debug.Log($"[SPHSystem] GPU Memory allocated: {(particleCount * stride + 
                  particleCount * sizeof(uint) * 2 + 
                  particleCount * sizeof(uint) * 2 + 
                  gridHashTableSize * sizeof(uint) * 2) / (1024f * 1024f):F2} MB");
    }

    void CacheKernelIDs()
    {
        kernelInit = sphComputeShader.FindKernel("Init");
        kernelCalculateDensityPressure = sphComputeShader.FindKernel("CalculateDensityPressure");
        kernelCalculateForces = sphComputeShader.FindKernel("CalculateForces");
        kernelIntegrate = sphComputeShader.FindKernel("Integrate");
        kernelHashSort = sphComputeShader.FindKernel("HashSort");

        Debug.Log("[SPHSystem] Kernel IDs cached successfully");
    }

    void Update()
    {
        if (!enabled || sphComputeShader == null || particleBuffer == null)
            return;

        SimulationStep(Time.deltaTime);
    }

    void SimulationStep(float deltaTime)
    {
        // Set common shader parameters
        sphComputeShader.SetFloat("_TimeStep", deltaTime);
        sphComputeShader.SetFloat("_ParticleMass", particleMass);
        sphComputeShader.SetFloat("_SmoothingRadius", smoothingRadius);
        sphComputeShader.SetFloat("_RestDensity", restDensity);
        sphComputeShader.SetFloat("_Viscosity", viscosity);
        sphComputeShader.SetFloat("_Stiffness", gasStiffness);
        sphComputeShader.SetVector("_Gravity", gravity);
        sphComputeShader.SetVector("_ContainerMin", containerMin);
        sphComputeShader.SetVector("_ContainerMax", containerMax);
        sphComputeShader.SetFloat("_BoundaryDamping", boundaryDamping);

        // Set buffers
        sphComputeShader.SetBuffer(kernelCalculateDensityPressure, "_Particles", particleBuffer);
        sphComputeShader.SetBuffer(kernelCalculateForces, "_Particles", particleBuffer);
        sphComputeShader.SetBuffer(kernelIntegrate, "_Particles", particleBuffer);

        // Calculate thread groups (256 threads per group)
        int threadGroups = Mathf.CeilToInt(particleCount / 256f);

        // ===== Density & Pressure Calculation =====
        System.Diagnostics.Stopwatch timer = System.Diagnostics.Stopwatch.StartNew();
        sphComputeShader.Dispatch(kernelCalculateDensityPressure, threadGroups, 1, 1);

        // ===== Force Accumulation =====
        sphComputeShader.Dispatch(kernelCalculateForces, threadGroups, 1, 1);

        // ===== Position Integration =====
        sphComputeShader.Dispatch(kernelIntegrate, threadGroups, 1, 1);
        timer.Stop();

        gpuLatency = (float)timer.ElapsedMilliseconds;
        currentSimulationTime += deltaTime;
        frameCount++;

        // Optional: Debug output every 60 frames
        if (frameCount % 60 == 0)
        {
            float fps = 1f / deltaTime;
            Debug.Log($"[SPHSystem] Frame {frameCount} - FPS: {fps:F1}, GPU Latency: {gpuLatency:F2}ms, SimTime: {currentSimulationTime:F2}s");
        }
    }

    void ReleaseBuffers()
    {
        if (particleBuffer != null)
        {
            particleBuffer.Release();
            particleBuffer = null;
        }

        if (spatialGridBuffer != null)
        {
            spatialGridBuffer.Release();
            spatialGridBuffer = null;
        }

        if (sortedCellParticlesBuffer != null)
        {
            sortedCellParticlesBuffer.Release();
            sortedCellParticlesBuffer = null;
        }

        if (cellStartEndBuffer != null)
        {
            cellStartEndBuffer.Release();
            cellStartEndBuffer = null;
        }

        Debug.Log("[SPHSystem] GPU buffers released");
    }

    // Public accessors
    public ComputeBuffer GetParticleBuffer() => particleBuffer;
    public int GetParticleCount() => particleCount;
    public float GetGPULatency() => gpuLatency;
    public float GetSimulationTime() => currentSimulationTime;
    public int GetFrameCount() => frameCount;

    // Gizmo debugging
    void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.cyan;
        Vector3 containerSize = containerMax - containerMin;
        Gizmos.DrawWireCube(containerMin + containerSize * 0.5f, containerSize);
    }
}
