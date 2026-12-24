// Yumusak temas golgesi ve isik huzmesi (dokusuz)
Shader "SKM/Leke"
{
    Properties { _Renk("Renk", Color) = (0,0,0,.5) _Us("Yumusaklik", Float) = 1.6 }
    SubShader { Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" } Pass { Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Offset -1,-1
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Renk; half _Us; CBUFFER_END
        struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
        V vert(float4 p : POSITION, float2 uv : TEXCOORD0) { V o; o.p = TransformObjectToHClip(p.xyz); o.uv = uv * 2 - 1; return o; }
        half4 frag(V i) : SV_Target { half a = pow(saturate(1 - dot(i.uv, i.uv)), _Us); return half4(_Renk.rgb, _Renk.a * a); }
        ENDHLSL } }
}
