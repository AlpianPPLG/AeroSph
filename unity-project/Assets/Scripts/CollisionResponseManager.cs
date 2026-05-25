using UnityEngine;

/// <summary>
/// Collision Response Parameters with Material Presets
/// Week 3 - Day 3: Configurable collision physics and material properties
/// </summary>
[System.Serializable]
public class CollisionMaterial
{
    [Header("Material Properties")]
    public string materialName = "Default";
    
    [Header("Elastic Response")]
    [Range(0f, 1f)] public float restitution = 0.5f;  // Energy recovery (bounce)
    
    [Header("Friction")]
    [Range(0f, 1f)] public float staticFriction = 0.4f;
    [Range(0f, 1f)] public float dynamicFriction = 0.3f;
    
    [Header("Damping")]
    [Range(0f, 0.5f)] public float velocityDamping = 0.1f;  // Normal impact damping
    [Range(0f, 0.5f)] public float surfaceDamping = 0.05f;  // Sliding damping
    
    [Header("Contact Properties")]
    [Range(0.001f, 0.1f)] public float contactThreshold = 0.01f;
    [Range(0.001f, 0.1f)] public float penetrationBias = 0.005f;
    
    [Header("Advanced")]
    [Range(0f, 10f)] public float contactStiffness = 1.0f;  // Contact force multiplier
    [Range(0f, 0.5f)] public float cohesion = 0f;  // Adhesive force (future)
}

/// <summary>
/// Enhanced Collision Response Manager
/// Implements constraint-based and impulse-based collision handling
/// </summary>
public class CollisionResponseManager : MonoBehaviour
{
    // Material presets
    public enum MaterialPreset
    {
        Default,
        Water,
        Honey,
        Oil,
        Metal,
        Rubber,
        Glass,
        Sand
    }

    [SerializeField] private CollisionMaterial[] materialPresets;
    [SerializeField] private CollisionMaterial currentMaterial;

    // Collision statistics
    private struct CollisionStats
    {
        public uint totalCollisions;
        public uint penetratingParticles;
        public float maxPenetration;
        public float avgContactImpulse;
    }

    private CollisionStats stats;

    void Awake()
    {
        InitializeMaterialPresets();
        SelectMaterial(MaterialPreset.Water);
    }

    /// <summary>
    /// Initialize all material presets
    /// </summary>
    private void InitializeMaterialPresets()
    {
        materialPresets = new CollisionMaterial[8];

        // Water: Low friction, moderate bounce
        materialPresets[(int)MaterialPreset.Water] = new CollisionMaterial
        {
            materialName = "Water",
            restitution = 0.2f,
            staticFriction = 0.1f,
            dynamicFriction = 0.08f,
            velocityDamping = 0.15f,
            surfaceDamping = 0.05f,
            contactThreshold = 0.01f,
            contactStiffness = 1.0f
        };

        // Honey: High friction, low bounce
        materialPresets[(int)MaterialPreset.Honey] = new CollisionMaterial
        {
            materialName = "Honey",
            restitution = 0.1f,
            staticFriction = 0.7f,
            dynamicFriction = 0.6f,
            velocityDamping = 0.4f,
            surfaceDamping = 0.3f,
            contactThreshold = 0.015f,
            contactStiffness = 0.7f
        };

        // Oil: Low friction, bouncy
        materialPresets[(int)MaterialPreset.Oil] = new CollisionMaterial
        {
            materialName = "Oil",
            restitution = 0.4f,
            staticFriction = 0.05f,
            dynamicFriction = 0.03f,
            velocityDamping = 0.08f,
            surfaceDamping = 0.02f,
            contactThreshold = 0.008f,
            contactStiffness = 1.2f
        };

        // Metal: Bouncy, low damping
        materialPresets[(int)MaterialPreset.Metal] = new CollisionMaterial
        {
            materialName = "Metal",
            restitution = 0.7f,
            staticFriction = 0.3f,
            dynamicFriction = 0.2f,
            velocityDamping = 0.05f,
            surfaceDamping = 0.02f,
            contactThreshold = 0.005f,
            contactStiffness = 1.5f
        };

        // Rubber: Very bouncy, high friction
        materialPresets[(int)MaterialPreset.Rubber] = new CollisionMaterial
        {
            materialName = "Rubber",
            restitution = 0.9f,
            staticFriction = 0.8f,
            dynamicFriction = 0.7f,
            velocityDamping = 0.3f,
            surfaceDamping = 0.2f,
            contactThreshold = 0.02f,
            contactStiffness = 1.3f
        };

        // Glass: Fragile (very bouncy initially)
        materialPresets[(int)MaterialPreset.Glass] = new CollisionMaterial
        {
            materialName = "Glass",
            restitution = 0.95f,
            staticFriction = 0.4f,
            dynamicFriction = 0.3f,
            velocityDamping = 0.02f,
            surfaceDamping = 0.01f,
            contactThreshold = 0.003f,
            contactStiffness = 2.0f
        };

        // Sand: Minimal bounce, high friction
        materialPresets[(int)MaterialPreset.Sand] = new CollisionMaterial
        {
            materialName = "Sand",
            restitution = 0.05f,
            staticFriction = 0.9f,
            dynamicFriction = 0.8f,
            velocityDamping = 0.5f,
            surfaceDamping = 0.4f,
            contactThreshold = 0.025f,
            contactStiffness = 0.5f
        };

        currentMaterial = materialPresets[(int)MaterialPreset.Water];
    }

    /// <summary>
    /// Select material preset at runtime
    /// </summary>
    public void SelectMaterial(MaterialPreset preset)
    {
        currentMaterial = materialPresets[(int)preset];
        Debug.Log($"Material changed to: {currentMaterial.materialName}");
        ApplyMaterialToShader();
    }

    /// <summary>
    /// Apply material parameters to compute shader
    /// </summary>
    public void ApplyMaterialToShader()
    {
        // This would be called from SDFCollisionBuffer to update shader parameters
        // Example: Shader.SetGlobalFloat("_Restitution", currentMaterial.restitution);
    }

    /// <summary>
    /// Calculate contact impulse for constraint-based response
    /// Physics formula: impulse = -(1 + restitution) * relativeVelocity · normal / (1/m1 + 1/m2)
    /// For SPH particles of equal mass: impulse = -(1 + restitution) * vrel · n / 2
    /// </summary>
    public float CalculateContactImpulse(Vector3 relativeVelocity, Vector3 surfaceNormal)
    {
        float vrel = Vector3.Dot(relativeVelocity, surfaceNormal);
        
        if (vrel >= 0)
            return 0f;  // Separating, no impulse needed

        // Standard impulse calculation with restitution
        float impulse = -(1f + currentMaterial.restitution) * vrel;
        
        // Apply contact stiffness multiplier
        impulse *= currentMaterial.contactStiffness;

        return impulse;
    }

    /// <summary>
    /// Calculate friction impulse based on sliding direction
    /// Friction = min(staticFriction, dynamicFriction) * normalImpulse
    /// </summary>
    public float CalculateFrictionImpulse(Vector3 relativeVelocity, Vector3 surfaceNormal, float normalImpulse)
    {
        // Tangential component of relative velocity
        Vector3 tangentialVel = relativeVelocity - Vector3.Dot(relativeVelocity, surfaceNormal) * surfaceNormal;
        float tangentialSpeed = tangentialVel.magnitude;

        if (tangentialSpeed < 0.001f)
            return 0f;  // No sliding

        // Friction coefficient (lerp between static and dynamic based on speed)
        float friction = Mathf.Lerp(currentMaterial.staticFriction, currentMaterial.dynamicFriction, 
                                    Mathf.Min(tangentialSpeed, 1f));

        // Maximum friction impulse = friction * normal impulse
        return friction * normalImpulse;
    }

    /// <summary>
    /// Get material-specific collision response
    /// Returns damping and friction coefficients
    /// </summary>
    public (float velocityDamp, float frictionDamp) GetCollisionDamping()
    {
        return (currentMaterial.velocityDamping, currentMaterial.surfaceDamping);
    }

    /// <summary>
    /// Check if contact is valid (above penetration threshold)
    /// </summary>
    public bool IsValidContact(float penetrationDepth)
    {
        return penetrationDepth > currentMaterial.contactThreshold;
    }

    /// <summary>
    /// Record collision statistics
    /// </summary>
    public void RecordCollision(Vector3 normal, float impulse, float penetration)
    {
        stats.totalCollisions++;
        stats.maxPenetration = Mathf.Max(stats.maxPenetration, penetration);
        stats.avgContactImpulse = Mathf.Lerp(stats.avgContactImpulse, impulse, 0.1f);
    }

    /// <summary>
    /// Print collision statistics for diagnostics
    /// </summary>
    public void PrintCollisionStats()
    {
        Debug.Log("╔════════════════════════════════════════════╗");
        Debug.Log("║    Collision Statistics (This Frame)       ║");
        Debug.Log("╚════════════════════════════════════════════╝");
        Debug.Log($"Material: {currentMaterial.materialName}");
        Debug.Log($"Total Collisions: {stats.totalCollisions}");
        Debug.Log($"Penetrating Particles: {stats.penetratingParticles}");
        Debug.Log($"Max Penetration: {stats.maxPenetration:F6}");
        Debug.Log($"Avg Impulse: {stats.avgContactImpulse:F6}");
        Debug.Log($"Restitution: {currentMaterial.restitution}");
        Debug.Log($"Friction (static/dynamic): {currentMaterial.staticFriction}/{currentMaterial.dynamicFriction}");
        Debug.Log($"Damping (vel/surface): {currentMaterial.velocityDamping}/{currentMaterial.surfaceDamping}");
    }

    /// <summary>
    /// Reset collision statistics
    /// Call at frame start
    /// </summary>
    public void ResetCollisionStats()
    {
        stats.totalCollisions = 0;
        stats.penetratingParticles = 0;
        stats.maxPenetration = 0f;
        stats.avgContactImpulse = 0f;
    }
}
