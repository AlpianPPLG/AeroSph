using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// ShaderPropertyBinder - Manages shader constant and buffer bindings
/// Purpose: Centralized management of shader properties for SPH simulation
/// Usage: Attach to GameObject with compute shader, configure in inspector
/// </summary>
public class ShaderPropertyBinder : MonoBehaviour
{
    [Header("Compute Shader References")]
    [SerializeField] private ComputeShader computeShader;
    [SerializeField] private Material fluidMaterial;
    
    [Header("Particle Buffers")]
    [SerializeField] private ComputeBuffer particleBuffer;
    [SerializeField] private ComputeBuffer sortedCellBuffer;
    [SerializeField] private ComputeBuffer cellStartEndBuffer;
    
    [Header("Physics Properties")]
    [SerializeField] private float timeStep = 0.004f;
    [SerializeField] private float smoothingRadius = 0.1f;
    [SerializeField] private float restDensity = 1000.0f;
    [SerializeField] private float viscosity = 0.05f;
    [SerializeField] private float gasStiffness = 1.0f;
    [SerializeField] private Vector3 gravity = new Vector3(0, -9.81f, 0);
    [SerializeField] private Vector3 containerMin = new Vector3(-5, -5, -5);
    [SerializeField] private Vector3 containerMax = new Vector3(5, 5, 5);
    
    private Dictionary<string, int> kernelIds = new Dictionary<string, int>();
    private Dictionary<string, int> propertyIds = new Dictionary<string, int>();
    
    private void OnEnable()
    {
        InitializePropertyIds();
        CacheKernelIds();
    }
    
    private void InitializePropertyIds()
    {
        // Cache property shader IDs for faster lookup
        propertyIds["_TimeStep"] = Shader.PropertyToID("_TimeStep");
        propertyIds["_SmoothingRadius"] = Shader.PropertyToID("_SmoothingRadius");
        propertyIds["_RestDensity"] = Shader.PropertyToID("_RestDensity");
        propertyIds["_Viscosity"] = Shader.PropertyToID("_Viscosity");
        propertyIds["_GasStiffness"] = Shader.PropertyToID("_GasStiffness");
        propertyIds["_Gravity"] = Shader.PropertyToID("_Gravity");
        propertyIds["_ContainerMin"] = Shader.PropertyToID("_ContainerMin");
        propertyIds["_ContainerMax"] = Shader.PropertyToID("_ContainerMax");
        propertyIds["_ParticleCount"] = Shader.PropertyToID("_ParticleCount");
        propertyIds["_Particles"] = Shader.PropertyToID("_Particles");
        propertyIds["_SortedCellParticles"] = Shader.PropertyToID("_SortedCellParticles");
        propertyIds["_CellStartEnd"] = Shader.PropertyToID("_CellStartEnd");
    }
    
    private void CacheKernelIds()
    {
        if (computeShader == null)
        {
            Debug.LogError("Compute shader not assigned!");
            return;
        }
        
        // Cache all kernel IDs
        kernelIds["Init"] = computeShader.FindKernel("Init");
        kernelIds["CalculateDensityPressure"] = computeShader.FindKernel("CalculateDensityPressure");
        kernelIds["CalculateForces"] = computeShader.FindKernel("CalculateForces");
        kernelIds["Integrate"] = computeShader.FindKernel("Integrate");
        kernelIds["HashSort"] = computeShader.FindKernel("HashSort");
        
        // Optional: Bitonic sort kernels
        if (HasKernel("BitonicSortInit"))
        {
            kernelIds["BitonicSortInit"] = computeShader.FindKernel("BitonicSortInit");
            kernelIds["BitonicSortPass"] = computeShader.FindKernel("BitonicSortPass");
            kernelIds["CellStartEnd"] = computeShader.FindKernel("CellStartEnd");
        }
        
        Debug.Log($"✓ Cached {kernelIds.Count} kernel IDs");
    }
    
    /// <summary>
    /// Bind all physics parameters to compute shader
    /// Call this every frame before kernel dispatch
    /// </summary>
    public void BindPhysicsParameters(int kernelId)
    {
        if (computeShader == null) return;
        
        // Float parameters
        computeShader.SetFloat(propertyIds["_TimeStep"], timeStep);
        computeShader.SetFloat(propertyIds["_SmoothingRadius"], smoothingRadius);
        computeShader.SetFloat(propertyIds["_RestDensity"], restDensity);
        computeShader.SetFloat(propertyIds["_Viscosity"], viscosity);
        computeShader.SetFloat(propertyIds["_GasStiffness"], gasStiffness);
        
        // Vector parameters
        computeShader.SetVector(propertyIds["_Gravity"], gravity);
        computeShader.SetVector(propertyIds["_ContainerMin"], containerMin);
        computeShader.SetVector(propertyIds["_ContainerMax"], containerMax);
        
        // Particle count
        computeShader.SetInt(propertyIds["_ParticleCount"], 
            particleBuffer?.count ?? 0);
    }
    
    /// <summary>
    /// Bind all particle buffers to kernel
    /// </summary>
    public void BindBuffers(int kernelId)
    {
        if (computeShader == null) return;
        
        if (particleBuffer != null)
            computeShader.SetBuffer(kernelId, propertyIds["_Particles"], particleBuffer);
        
        if (sortedCellBuffer != null)
            computeShader.SetBuffer(kernelId, propertyIds["_SortedCellParticles"], sortedCellBuffer);
        
        if (cellStartEndBuffer != null)
            computeShader.SetBuffer(kernelId, propertyIds["_CellStartEnd"], cellStartEndBuffer);
    }
    
    /// <summary>
    /// Bind parameters to material (for rendering)
    /// </summary>
    public void BindMaterialParameters()
    {
        if (fluidMaterial == null) return;
        
        // Material-specific shader properties
        fluidMaterial.SetVector("_FluidColor", Color.cyan);
        fluidMaterial.SetFloat("_RefractionStrength", 0.5f);
        fluidMaterial.SetFloat("_FresnelPower", 3.0f);
    }
    
    /// <summary>
    /// Get cached kernel ID by name
    /// </summary>
    public int GetKernelId(string kernelName)
    {
        if (kernelIds.TryGetValue(kernelName, out int id))
            return id;
        
        Debug.LogWarning($"Kernel '{kernelName}' not found!");
        return -1;
    }
    
    /// <summary>
    /// Check if kernel exists
    /// </summary>
    public bool HasKernel(string kernelName)
    {
        return kernelIds.ContainsKey(kernelName);
    }
    
    /// <summary>
    /// Update physics parameter from inspector
    /// </summary>
    public void UpdateParameter(string paramName, float value)
    {
        switch (paramName)
        {
            case "TimeStep": timeStep = value; break;
            case "SmoothingRadius": smoothingRadius = value; break;
            case "RestDensity": restDensity = value; break;
            case "Viscosity": viscosity = value; break;
            case "GasStiffness": gasStiffness = value; break;
        }
    }
    
    /// <summary>
    /// Batch bind all resources (physics + buffers + materials)
    /// </summary>
    public void BindAllResources(int kernelId)
    {
        BindPhysicsParameters(kernelId);
        BindBuffers(kernelId);
        BindMaterialParameters();
    }
    
    /// <summary>
    /// Diagnostic: Print all bound properties
    /// </summary>
    public void PrintBindingStatus()
    {
        Debug.Log("=== Shader Binding Status ===");
        Debug.Log($"Compute Shader: {(computeShader ? "✓" : "✗")}");
        Debug.Log($"Particle Buffer: {(particleBuffer != null ? "✓" : "✗")}");
        Debug.Log($"Sorted Cell Buffer: {(sortedCellBuffer != null ? "✓" : "✗")}");
        Debug.Log($"Cell StartEnd Buffer: {(cellStartEndBuffer != null ? "✓" : "✗")}");
        Debug.Log($"Fluid Material: {(fluidMaterial ? "✓" : "✗")}");
        Debug.Log($"Kernel IDs Cached: {kernelIds.Count}");
        Debug.Log("=============================");
    }
}
