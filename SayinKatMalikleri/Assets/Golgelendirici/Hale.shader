// Hale: dokunulacak yeri gösteren sıcak halka (_Vurgu ile açılır). Toz: tepe rengiyle yumuşak parçacık.
Shader "SKM/Hale"
{
    Properties { _Renk("Renk", Color) = (1,.72,.28,1) _Vurgu("Vurgu", Range(0,1)) = 0 [Toggle]_Toz("Parcacik", Float) = 0 }
    SubShader { Tags { "Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" } Pass { Blend One OneMinusSrcAlpha ZWrite Off Cull Off
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial) half4 _Renk; half _Vurgu, _Toz; CBUFFER_END
        struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
        V vert(float4 p : POSITION, float2 uv : TEXCOORD0, half4 c : COLOR) { V o; o.p = TransformObjectToHClip(p.xyz); o.uv = uv * 2 - 1; o.c = c; return o; }
        half4 frag(V i) : SV_Target { half r = length(i.uv); if (_Toz > .5) { half a = pow(saturate(1 - r * r), 1.5) * i.c.a; return half4(i.c.rgb * a, a); } half h = exp(-pow((r - .72) * 9, 2)) + .28 * saturate(1 - r); h *= _Vurgu * saturate((1 - r) * 8); return half4(_Renk.rgb * h * 1.3, h * .25); }
        ENDHLSL } }
}
