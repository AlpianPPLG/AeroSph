Shader "AeroSPH/ScreenSpaceFluid"
{
    Properties
    {
        _FluidColor("Fluid Color", Color) = (0.2, 0.5, 0.9, 0.7)
        _MainTex("Depth Map", 2D) = "white" {}
        _NormalMap("Normal Map", 2D) = "bump" {}
        _RefractionStrength("Refraction Strength", Range(0.0, 1.0)) = 0.5
        _FresnelPower("Fresnel Power", Range(0.1, 10.0)) = 3.0
        _Smoothness("Smoothness", Range(0.0, 1.0)) = 0.7
        _Metallic("Metallic", Range(0.0, 1.0)) = 0.0
    }
    
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" }
        LOD 200
        
        // ===== PASS 0: Particle Billboard Rendering (Depth) =====
        Pass
        {
            Name "BillboardDepth"
            Tags { "LightMode" = "UniversalForward" }
            
            ColorMask R
            ZWrite On
            ZTest LEqual
            
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma target 4.5
            
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            
            struct Particle
            {
                float3 position;
                float3 velocity;
                float3 force;
                float density;
                float pressure;
                uint hashCellIndex;
            };
            
            StructuredBuffer<Particle> _Particles;
            float _ParticleScreenRadius;
            float _MaxDepthDifference;
            
            struct Attributes
            {
                uint vertexID : SV_VertexID;
                uint instanceID : SV_InstanceID;
            };
            
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float depth : TEXCOORD0;
                float2 uv : TEXCOORD1;
            };
            
            Varyings vert(Attributes input)
            {
                Varyings output;
                
                uint particleIndex = input.instanceID;
                Particle p = _Particles[particleIndex];
                
                // Billboard quad vertex positions
                float2 uv = float2(input.vertexID % 2, input.vertexID / 2) * 2.0 - 1.0;
                
                float4 worldPos = float4(p.position, 1.0);
                float4 viewPos = mul(UNITY_MATRIX_V, worldPos);
                
                // Expand billboard in screen space
                viewPos.xy += uv * _ParticleScreenRadius * 0.01;
                float4 positionCS = mul(UNITY_MATRIX_P, viewPos);
                
                output.positionCS = positionCS;
                output.depth = -viewPos.z;
                output.uv = uv;
                
                return output;
            }
            
            float frag(Varyings input) : SV_Target
            {
                // Render smooth sphere depth
                float dist = length(input.uv);
                if (dist > 1.0) discard;
                
                // Smooth circle falloff
                float alpha = 1.0 - dist * dist;
                
                return input.depth * alpha;
            }
            ENDHLSL
        }
        
        // ===== PASS 1: Bilateral Blur Horizontal =====
        Pass
        {
            Name "BlurHorizontal"
            Tags { "LightMode" = "UniversalForward" }
            
            HLSLPROGRAM
            #pragma vertex vert_full
            #pragma fragment frag_blur
            
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            
            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
            };
            
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
            };
            
            Varyings vert_full(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                return output;
            }
            
            sampler2D _DepthInput;
            float _BlurRadius;
            float _DepthThreshold;
            
            float4 frag_blur(Varyings input) : SV_Target
            {
                float centerDepth = tex2D(_DepthInput, input.uv).r;
                
                float blurSum = 0.0;
                float weightSum = 0.0;
                
                // Bilateral blur kernel
                for (int i = -5; i <= 5; i++)
                {
                    float2 offset = float2(i * _BlurRadius * 0.001, 0.0);
                    float sampleDepth = tex2D(_DepthInput, input.uv + offset).r;
                    
                    // Weight based on depth difference (edge preserving)
                    float depthDiff = abs(centerDepth - sampleDepth);
                    float weight = exp(-depthDiff * depthDiff / (_DepthThreshold * _DepthThreshold));
                    
                    blurSum += sampleDepth * weight;
                    weightSum += weight;
                }
                
                return float4(blurSum / max(weightSum, 0.001), 0, 0, 1);
            }
            ENDHLSL
        }
        
        // ===== PASS 2: Bilateral Blur Vertical =====
        Pass
        {
            Name "BlurVertical"
            Tags { "LightMode" = "UniversalForward" }
            
            HLSLPROGRAM
            #pragma vertex vert_full
            #pragma fragment frag_blur_v
            
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            
            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
            };
            
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
            };
            
            Varyings vert_full(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                return output;
            }
            
            sampler2D _DepthInput;
            float _BlurRadius;
            float _DepthThreshold;
            
            float4 frag_blur_v(Varyings input) : SV_Target
            {
                float centerDepth = tex2D(_DepthInput, input.uv).r;
                
                float blurSum = 0.0;
                float weightSum = 0.0;
                
                for (int i = -5; i <= 5; i++)
                {
                    float2 offset = float2(0.0, i * _BlurRadius * 0.001);
                    float sampleDepth = tex2D(_DepthInput, input.uv + offset).r;
                    
                    float depthDiff = abs(centerDepth - sampleDepth);
                    float weight = exp(-depthDiff * depthDiff / (_DepthThreshold * _DepthThreshold));
                    
                    blurSum += sampleDepth * weight;
                    weightSum += weight;
                }
                
                return float4(blurSum / max(weightSum, 0.001), 0, 0, 1);
            }
            ENDHLSL
        }
        
        // ===== PASS 3: Fluid Shading (Final Composite) =====
        Pass
        {
            Name "FluidShading"
            Tags { "LightMode" = "UniversalForward" }
            
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            
            HLSLPROGRAM
            #pragma vertex vert_full
            #pragma fragment frag_shade
            
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            
            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv : TEXCOORD0;
            };
            
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 worldPos : TEXCOORD1;
            };
            
            Varyings vert_full(Attributes input)
            {
                Varyings output;
                output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                output.uv = input.uv;
                output.worldPos = TransformObjectToWorld(input.positionOS.xyz);
                return output;
            }
            
            sampler2D _MainTex;      // Depth
            sampler2D _NormalMap;
            float4 _FluidColor;
            float _RefractionStrength;
            float _FresnelPower;
            float _Smoothness;
            float _Metallic;
            
            float4 frag_shade(Varyings input) : SV_Target
            {
                float depth = tex2D(_MainTex, input.uv).r;
                float3 normal = normalize(tex2D(_NormalMap, input.uv).rgb * 2.0 - 1.0);
                
                // Calculate view direction
                float3 viewDir = normalize(_WorldSpaceCameraPos - input.worldPos);
                
                // Fresnel effect (Schlick approximation)
                float fresnel = pow(1.0 - abs(dot(normal, viewDir)), _FresnelPower);
                
                // Specular reflection
                Light mainLight = GetMainLight();
                float3 reflectDir = reflect(-mainLight.direction, normal);
                float specular = pow(max(0.0, dot(viewDir, reflectDir)), _Smoothness * 128.0);
                
                // Base color with Fresnel blend
                float3 color = lerp(_FluidColor.rgb, float3(1, 1, 1), fresnel * 0.3);
                color += specular * mainLight.color * _Smoothness;
                
                // Alpha based on depth (soft edges)
                float alpha = _FluidColor.a * (1.0 - exp(-depth * 5.0));
                
                return float4(color, alpha);
            }
            ENDHLSL
        }
    }
    
    FallBack "Hidden/InternalErrorShader"
}
