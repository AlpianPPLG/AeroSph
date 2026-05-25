using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// <summary>
/// FluidRenderer - Custom URP Render Feature for SPH Fluid Visualization
/// 
/// Handles screen-space fluid visualization using particle depth rendering
/// and post-processing effects (bilateral blur, normal reconstruction, shading).
/// 
/// Version: 1.1.0
/// Date: 26 May 2026
/// </summary>
public class FluidRenderer : MonoBehaviour
{
    [Header("Rendering Settings")]
    [SerializeField] private Material billboardMaterial;
    [SerializeField] private Material blurMaterial;
    [SerializeField] private Material shadingMaterial;
    [SerializeField] private ComputeShader smoothParticleShader;

    [Header("Particle Rendering")]
    [SerializeField] private float particleScreenRadius = 5.0f;
    [SerializeField] private float maxDepthDifference = 0.1f;

    [Header("Bilateral Blur")]
    [SerializeField] private float blurRadius = 5.0f;
    [SerializeField] private float blurDepthThreshold = 0.01f;
    [SerializeField] private int blurIterations = 2;

    [Header("Fluid Appearance")]
    [SerializeField] private Color fluidColor = new Color(0.2f, 0.5f, 0.9f, 0.7f);
    [SerializeField] private float refractionStrength = 0.5f;
    [SerializeField] private float fresnelPower = 3.0f;

    // Render targets for intermediate passes
    private RenderTexture depthTexture;
    private RenderTexture normalTexture;
    private RenderTexture blurredDepthTexture;
    private RenderTexture screenSpaceFluidTexture;

    private SPHSystem sphSystem;
    private int textureSize = 512;

    void OnEnable()
    {
        sphSystem = GetComponent<SPHSystem>();
        if (sphSystem == null)
        {
            Debug.LogError("[FluidRenderer] SPHSystem component not found!");
            enabled = false;
            return;
        }

        CreateRenderTargets();
    }

    void OnDisable()
    {
        ReleaseRenderTargets();
    }

    void CreateRenderTargets()
    {
        // Get render target size from camera
        Camera cam = GetComponent<Camera>();
        if (cam != null)
        {
            textureSize = (int)(Mathf.Max(cam.pixelWidth, cam.pixelHeight) * 0.5f);
        }

        // Particle depth texture
        depthTexture = new RenderTexture(textureSize, textureSize, 0, RenderTextureFormat.RFloat);
        depthTexture.filterMode = FilterMode.Bilinear;
        depthTexture.name = "SPH_Depth";

        // Blurred depth texture
        blurredDepthTexture = new RenderTexture(textureSize, textureSize, 0, RenderTextureFormat.RFloat);
        blurredDepthTexture.filterMode = FilterMode.Bilinear;
        blurredDepthTexture.name = "SPH_BlurredDepth";

        // Surface normal texture
        normalTexture = new RenderTexture(textureSize, textureSize, 0, RenderTextureFormat.ARGB32);
        normalTexture.filterMode = FilterMode.Bilinear;
        normalTexture.name = "SPH_Normals";

        // Final fluid render
        screenSpaceFluidTexture = new RenderTexture(textureSize, textureSize, 0, RenderTextureFormat.ARGB32);
        screenSpaceFluidTexture.filterMode = FilterMode.Bilinear;
        screenSpaceFluidTexture.name = "SPH_Fluid";

        Debug.Log($"[FluidRenderer] Created render targets ({textureSize}x{textureSize})");
    }

    void ReleaseRenderTargets()
    {
        if (depthTexture != null) RenderTexture.ReleaseTemporary(depthTexture);
        if (blurredDepthTexture != null) RenderTexture.ReleaseTemporary(blurredDepthTexture);
        if (normalTexture != null) RenderTexture.ReleaseTemporary(normalTexture);
        if (screenSpaceFluidTexture != null) RenderTexture.ReleaseTemporary(screenSpaceFluidTexture);
    }

    void Update()
    {
        if (sphSystem == null) return;

        // Render passes in sequence
        RenderParticleDepth();
        BlurDepthBilateral();
        ReconstructNormals();
        RenderFluidShading();
    }

    void RenderParticleDepth()
    {
        if (billboardMaterial == null || depthTexture == null) return;

        RenderTexture.active = depthTexture;
        GL.Clear(true, true, Color.black);

        billboardMaterial.SetBuffer("_Particles", sphSystem.GetParticleBuffer());
        billboardMaterial.SetFloat("_ParticleScreenRadius", particleScreenRadius);
        billboardMaterial.SetFloat("_MaxDepthDifference", maxDepthDifference);

        // Draw particles as billboards
        Graphics.DrawProceduralIndirect(
            MeshTopology.Triangles,
            billboardMaterial,
            0,
            sphSystem.GetParticleCount() / 256
        );

        RenderTexture.active = null;
    }

    void BlurDepthBilateral()
    {
        if (blurMaterial == null || depthTexture == null || blurredDepthTexture == null) return;

        // Horizontal blur
        RenderTexture tempBlur = RenderTexture.GetTemporary(
            depthTexture.width,
            depthTexture.height,
            0,
            RenderTextureFormat.RFloat
        );

        blurMaterial.SetTexture("_DepthInput", depthTexture);
        blurMaterial.SetFloat("_BlurRadius", blurRadius);
        blurMaterial.SetFloat("_DepthThreshold", blurDepthThreshold);
        blurMaterial.SetVector("_BlurDirection", Vector2.right);

        Graphics.Blit(depthTexture, tempBlur, blurMaterial, 0);

        // Vertical blur
        blurMaterial.SetTexture("_DepthInput", tempBlur);
        blurMaterial.SetVector("_BlurDirection", Vector2.up);

        Graphics.Blit(tempBlur, blurredDepthTexture, blurMaterial, 0);
        RenderTexture.ReleaseTemporary(tempBlur);
    }

    void ReconstructNormals()
    {
        if (smoothParticleShader == null || blurredDepthTexture == null || normalTexture == null) return;

        int kernel = smoothParticleShader.FindKernel("ReconstructNormals");
        smoothParticleShader.SetTexture(kernel, "_DepthInput", blurredDepthTexture);
        smoothParticleShader.SetTexture(kernel, "_NormalOutput", normalTexture);
        smoothParticleShader.SetInt("_TextureWidth", normalTexture.width);
        smoothParticleShader.SetInt("_TextureHeight", normalTexture.height);

        int threadGroupX = Mathf.CeilToInt(normalTexture.width / 8f);
        int threadGroupY = Mathf.CeilToInt(normalTexture.height / 8f);
        smoothParticleShader.Dispatch(kernel, threadGroupX, threadGroupY, 1);
    }

    void RenderFluidShading()
    {
        if (shadingMaterial == null || screenSpaceFluidTexture == null) return;

        RenderTexture.active = screenSpaceFluidTexture;
        GL.Clear(true, true, Color.black);

        shadingMaterial.SetTexture("_DepthMap", blurredDepthTexture);
        shadingMaterial.SetTexture("_NormalMap", normalTexture);
        shadingMaterial.SetColor("_FluidColor", fluidColor);
        shadingMaterial.SetFloat("_RefractionStrength", refractionStrength);
        shadingMaterial.SetFloat("_FresnelPower", fresnelPower);

        Graphics.Blit(blurredDepthTexture, screenSpaceFluidTexture, shadingMaterial);
        RenderTexture.active = null;
    }

    // Get final fluid render texture for compositing
    public RenderTexture GetFluidTexture() => screenSpaceFluidTexture;

    // Debug visualization
    public void DebugDisplayDepth(Rect screenRect)
    {
        if (depthTexture == null) return;
        Graphics.DrawTexture(screenRect, depthTexture);
    }
}
