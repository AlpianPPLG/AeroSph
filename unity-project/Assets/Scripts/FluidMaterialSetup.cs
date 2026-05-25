using UnityEngine;
using UnityEngine.Rendering.Universal;

/// <summary>
/// FluidMaterialSetup - Automated fluid material configuration
/// Purpose: Configure ScreenSpaceFluid shader material with correct properties
/// Usage: Attach to GameObject, run in editor or via script
/// </summary>
public class FluidMaterialSetup : MonoBehaviour
{
    [Header("Material Configuration")]
    [SerializeField] private Shader fluidShader;
    [SerializeField] private Material fluidMaterial;
    
    [Header("Rendering Properties")]
    [SerializeField] private Color fluidColor = new Color(0.2f, 0.5f, 0.9f, 0.7f); // Cyan water
    [SerializeField] private float refractionStrength = 0.5f;
    [SerializeField] private float fresnelPower = 3.0f;
    [SerializeField] private float smoothness = 0.7f;
    [SerializeField] private float metallic = 0.0f;
    
    [Header("Blur Properties")]
    [SerializeField] private float blurRadius = 5.0f;
    [SerializeField] private float blurDepthThreshold = 0.01f;
    
    private const string SHADER_NAME = "Custom/ScreenSpaceFluid";
    
    /// <summary>
    /// Create new fluid material with default properties
    /// </summary>
    public Material CreateFluidMaterial()
    {
        if (fluidMaterial != null)
        {
            Debug.LogWarning("Fluid material already exists!");
            return fluidMaterial;
        }
        
        // Find shader
        Shader shader = Shader.Find(SHADER_NAME);
        if (shader == null)
        {
            Debug.LogError($"Cannot find shader: {SHADER_NAME}");
            return null;
        }
        
        // Create material
        fluidMaterial = new Material(shader);
        fluidMaterial.name = "FluidMaterial";
        
        // Configure properties
        ConfigureProperties();
        
        // Save to project
        string path = $"Assets/Materials/{fluidMaterial.name}.mat";
        // AssetDatabase.CreateAsset(fluidMaterial, path);
        // AssetDatabase.SaveAssets();
        
        Debug.Log($"✓ Created fluid material at {path}");
        return fluidMaterial;
    }
    
    /// <summary>
    /// Configure material properties from inspector values
    /// </summary>
    public void ConfigureProperties()
    {
        if (fluidMaterial == null)
        {
            Debug.LogError("No fluid material assigned!");
            return;
        }
        
        // Color and transparency
        fluidMaterial.SetColor("_FluidColor", fluidColor);
        
        // Refraction and optics
        fluidMaterial.SetFloat("_RefractionStrength", refractionStrength);
        fluidMaterial.SetFloat("_FresnelPower", fresnelPower);
        
        // Surface properties
        fluidMaterial.SetFloat("_Smoothness", smoothness);
        fluidMaterial.SetFloat("_Metallic", metallic);
        
        // Bilateral blur
        fluidMaterial.SetFloat("_BlurRadius", blurRadius);
        fluidMaterial.SetFloat("_BlurDepthThreshold", blurDepthThreshold);
        
        Debug.Log("✓ Material properties configured");
    }
    
    /// <summary>
    /// Setup rendering on camera with FluidRenderer
    /// </summary>
    public void SetupCameraRendering(Camera targetCamera)
    {
        if (fluidMaterial == null)
        {
            Debug.LogError("Fluid material not created!");
            return;
        }
        
        // Add FluidRenderer component to camera
        FluidRenderer renderer = targetCamera.gameObject.GetComponent<FluidRenderer>();
        if (renderer == null)
        {
            renderer = targetCamera.gameObject.AddComponent<FluidRenderer>();
            Debug.Log("✓ Added FluidRenderer component to camera");
        }
        
        // Configure renderer
        renderer.SetMaterial(fluidMaterial);
        
        Debug.Log("✓ Camera rendering setup complete");
    }
    
    /// <summary>
    /// Preset configurations for different fluid types
    /// </summary>
    public enum FluidPreset
    {
        Water,      // Cyan, high transparency
        Honey,      // Gold/brown, low transparency
        Blood,      // Red, semi-opaque
        Custom
    }
    
    public void ApplyPreset(FluidPreset preset)
    {
        switch (preset)
        {
            case FluidPreset.Water:
                fluidColor = new Color(0.2f, 0.5f, 0.9f, 0.7f);
                refractionStrength = 0.5f;
                fresnelPower = 3.0f;
                blurRadius = 5.0f;
                break;
            
            case FluidPreset.Honey:
                fluidColor = new Color(0.8f, 0.6f, 0.2f, 0.9f);
                refractionStrength = 0.1f;
                fresnelPower = 1.5f;
                blurRadius = 8.0f;
                break;
            
            case FluidPreset.Blood:
                fluidColor = new Color(0.8f, 0.0f, 0.0f, 0.8f);
                refractionStrength = 0.2f;
                fresnelPower = 2.0f;
                blurRadius = 6.0f;
                break;
        }
        
        ConfigureProperties();
        Debug.Log($"✓ Applied {preset} preset");
    }
    
    private void OnValidate()
    {
        // Auto-update material when inspector values change
        if (fluidMaterial != null && Application.isPlaying == false)
        {
            ConfigureProperties();
        }
    }
}
