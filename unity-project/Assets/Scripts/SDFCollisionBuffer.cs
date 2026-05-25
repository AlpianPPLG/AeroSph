using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// SDF Collision Buffer Manager
/// Week 3 - Day 2: Manages GPU buffer for signed distance field collision detection
/// Integrates with SPHSystem for particle collision handling
/// </summary>
public class SDFCollisionBuffer : MonoBehaviour
{
    [System.Serializable]
    public class CollisionParameters
    {
        [Range(0f, 1f)] public float elasticity = 0.3f;
        [Range(0f, 1f)] public float friction = 0.2f;
        [Range(0f, 0.3f)] public float damping = 0.1f;
        public float particleRadius = 0.01f;
    }

    [System.Serializable]
    public class SDFGridParameters
    {
        public uint resolution = 64;
        public float voxelSize = 0.1f;
        public Vector3 boundsMin = new Vector3(-2, -2, -2);
        public Vector3 boundsMax = new Vector3(2, 2, 2);
    }

    // Inspector settings
    [Header("SDF Grid")]
    public SDFGridParameters gridParams = new SDFGridParameters();

    [Header("Collision")]
    public CollisionParameters collisionParams = new CollisionParameters();

    [Header("References")]
    public ComputeShader sdfCollisionShader;
    public SPHSystem sphSystem;

    // GPU buffers
    private ComputeBuffer sdfGridBuffer;
    private ComputeBuffer particleBuffer;

    // Kernel IDs
    private int kernelCollideWithSDF;
    private int kernelCorrectPositions;

    // SDF grid data (CPU side)
    private float[] sdfGridData;
    private bool sdfGridDirty = true;

    // Diagnostics
    private float lastCollisionTime = 0f;
    private int collisionsDetected = 0;

    void OnEnable()
    {
        if (sdfCollisionShader == null)
        {
            Debug.LogError("SDFCollisionBuffer: SDFCollision.compute not assigned!");
            return;
        }

        // Get kernel IDs
        kernelCollideWithSDF = sdfCollisionShader.FindKernel("CollideWithSDF");
        kernelCorrectPositions = sdfCollisionShader.FindKernel("CorrectPositions");

        // Initialize buffers
        InitializeSDFBuffer();
        InitializeCollisionParameters();

        Debug.Log($"SDFCollisionBuffer initialized: {gridParams.resolution}³ grid at {gridParams.voxelSize}m/voxel");
    }

    void OnDisable()
    {
        ReleaseSGFBuffer();
    }

    /// <summary>
    /// Initialize SDF grid buffer on GPU
    /// Creates empty float buffer of size resolution³
    /// </summary>
    private void InitializeSDFBuffer()
    {
        // Calculate buffer size
        int gridSize = (int)(gridParams.resolution * gridParams.resolution * gridParams.resolution);
        sdfGridData = new float[gridSize];

        // Create GPU buffer
        if (sdfGridBuffer != null)
            sdfGridBuffer.Release();

        sdfGridBuffer = new ComputeBuffer(gridSize, sizeof(float), ComputeBufferType.Default);
        
        // Initialize with zeros
        System.Array.Clear(sdfGridData, 0, gridSize);
        sdfGridBuffer.SetData(sdfGridData);

        Debug.Log($"Created SDF buffer: {gridSize:N0} floats ({gridSize * 4 / (1024 * 1024)}MB)");
    }

    /// <summary>
    /// Initialize collision parameters in compute shader
    /// </summary>
    private void InitializeCollisionParameters()
    {
        Vector4 boundsMin = new Vector4(gridParams.boundsMin.x, gridParams.boundsMin.y, gridParams.boundsMin.z, 0);
        Vector4 boundsMax = new Vector4(gridParams.boundsMax.x, gridParams.boundsMax.y, gridParams.boundsMax.z, 0);

        sdfCollisionShader.SetInt("_SDFResolution", (int)gridParams.resolution);
        sdfCollisionShader.SetFloat("_SDFVoxelSize", gridParams.voxelSize);
        sdfCollisionShader.SetVector("_SDFBoundsMin", gridParams.boundsMin);
        sdfCollisionShader.SetVector("_SDFBoundsMax", gridParams.boundsMax);

        sdfCollisionShader.SetFloat("_CollisionElasticity", collisionParams.elasticity);
        sdfCollisionShader.SetFloat("_CollisionFriction", collisionParams.friction);
        sdfCollisionShader.SetFloat("_CollisionDamping", collisionParams.damping);
        sdfCollisionShader.SetFloat("_ParticleRadius", collisionParams.particleRadius);
    }

    /// <summary>
    /// Upload SDF voxel data to GPU
    /// Call this after generating or modifying SDF grid
    /// </summary>
    public void UploadSDFData(float[] sdfData)
    {
        if (sdfData.Length != sdfGridData.Length)
        {
            Debug.LogError($"SDF data size mismatch! Expected {sdfGridData.Length}, got {sdfData.Length}");
            return;
        }

        System.Array.Copy(sdfData, sdfGridData, sdfData.Length);
        sdfGridBuffer.SetData(sdfGridData);
        sdfGridDirty = false;

        Debug.Log($"Uploaded SDF data: {sdfData.Length:N0} voxels");
    }

    /// <summary>
    /// Execute collision detection kernel
    /// Should be called each physics update after SPH forces
    /// </summary>
    public void ComputeCollisions(ComputeBuffer particleBuffer, uint particleCount)
    {
        if (sdfGridBuffer == null)
        {
            Debug.LogWarning("SDFCollisionBuffer: GPU buffer not initialized!");
            return;
        }

        float startTime = Time.realtimeSinceStartup;

        // Bind buffers
        sdfCollisionShader.SetBuffer(kernelCollideWithSDF, "_Particles", particleBuffer);
        sdfCollisionShader.SetBuffer(kernelCollideWithSDF, "_SDFGrid", sdfGridBuffer);
        sdfCollisionShader.SetInt("_ParticleCount", (int)particleCount);

        // Dispatch kernel
        int threadGroupCount = (int)((particleCount + 255) / 256);
        sdfCollisionShader.Dispatch(kernelCollideWithSDF, threadGroupCount, 1, 1);

        // Measure kernel time
        lastCollisionTime = (Time.realtimeSinceStartup - startTime) * 1000f;
    }

    /// <summary>
    /// Optional: Correct positions for additional stability
    /// Useful when particles are still penetrating surfaces
    /// </summary>
    public void CorrectPenetrations(ComputeBuffer particleBuffer, uint particleCount)
    {
        if (sdfGridBuffer == null)
            return;

        sdfCollisionShader.SetBuffer(kernelCorrectPositions, "_Particles", particleBuffer);
        sdfCollisionShader.SetBuffer(kernelCorrectPositions, "_SDFGrid", sdfGridBuffer);
        sdfCollisionShader.SetInt("_ParticleCount", (int)particleCount);

        int threadGroupCount = (int)((particleCount + 255) / 256);
        sdfCollisionShader.Dispatch(kernelCorrectPositions, threadGroupCount, 1, 1);
    }

    /// <summary>
    /// Update collision parameters at runtime
    /// Useful for tweaking physics without recompilation
    /// </summary>
    public void UpdateCollisionParameters()
    {
        InitializeCollisionParameters();
    }

    /// <summary>
    /// Get diagnostic information
    /// </summary>
    public void PrintDiagnostics()
    {
        Debug.Log("╔════════════════════════════════════════════╗");
        Debug.Log("║   SDF Collision Buffer Diagnostics         ║");
        Debug.Log("╚════════════════════════════════════════════╝");
        Debug.Log($"Grid Resolution: {gridParams.resolution}³");
        Debug.Log($"Voxel Size: {gridParams.voxelSize}m");
        Debug.Log($"Bounds: {gridParams.boundsMin} → {gridParams.boundsMax}");
        Debug.Log($"Grid Size: {gridParams.resolution * gridParams.resolution * gridParams.resolution:N0} voxels");
        Debug.Log($"Memory: {(gridParams.resolution * gridParams.resolution * gridParams.resolution * 4) / (1024 * 1024)}MB");
        Debug.Log($"Last Collision Time: {lastCollisionTime:F3}ms");
        Debug.Log($"Collision Elasticity: {collisionParams.elasticity}");
        Debug.Log($"Collision Friction: {collisionParams.friction}");
        Debug.Log($"Damping: {collisionParams.damping}");
        Debug.Log($"Particle Radius: {collisionParams.particleRadius}");
    }

    /// <summary>
    /// Release GPU buffer resources
    /// </summary>
    private void ReleaseSGFBuffer()
    {
        if (sdfGridBuffer != null)
        {
            sdfGridBuffer.Release();
            sdfGridBuffer = null;
        }
    }

    // Validation and monitoring
    void OnValidate()
    {
        if (gridParams.resolution < 8)
            gridParams.resolution = 8;
        if (gridParams.resolution > 256)
            gridParams.resolution = 256;

        if (gridParams.voxelSize < 0.001f)
            gridParams.voxelSize = 0.001f;

        if (collisionParams.particleRadius < 0.001f)
            collisionParams.particleRadius = 0.001f;
    }

    void Update()
    {
        // Monitor grid state
        if (sdfGridDirty && Time.frameCount % 30 == 0)
        {
            Debug.LogWarning("SDFCollisionBuffer: SDF grid marked dirty but not uploaded!");
        }
    }
}
