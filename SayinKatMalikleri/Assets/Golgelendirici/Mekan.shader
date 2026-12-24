// Sabit mekan: Blender Cycles'ta pisirilmis 4 kanalli isik haritasi (R lamba, G gun, B ev, A tv)
Shader "SKM/Mekan"
{
    Properties { _BaseMap("Renk", 2D) = "white" {} [Normal]_BumpMap("Normal", 2D) = "bump" {} _MaskMap("Maske (G parlaklik)", 2D) = "gray" {} _IsikMap("Isik kanallari", 2D) = "black" {} _Kapi("Kapi kanadi", Float) = 0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "SKM_Ortak.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap); TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap); TEXTURE2D(_IsikMap); SAMPLER(sampler_IsikMap);
            CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST; half _Kapi; CBUFFER_END
            half _SkmKapiAcik;
            struct A { float4 p : POSITION; half3 n : NORMAL; half4 t : TANGENT; float2 uv : TEXCOORD0; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; half3 n : TEXCOORD2; half4 t : TEXCOORD3; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.t = half4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); return o; }
            half4 frag(V i) : SV_Target
            {
                half3 alb = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; half pur = 1 - SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, i.uv).g; half3 N0 = normalize(i.n);
                half3 n = SkmNormal(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv), N0, i.t, 1); half4 L = SAMPLE_TEXTURE2D(_IsikMap, sampler_IsikMap, i.uv); L = L * L * 4;
                half3 v = GetWorldSpaceNormalizeViewDir(i.w); half sh = lerp(1, MainLightRealtimeShadow(TransformWorldToShadowCoord(i.w)), _SkmGolge);
                half3 ll = normalize(_SkmLambaYer.xyz - i.w), le = normalize(_SkmEvYer.xyz - i.w), lt = normalize(_SkmTvYer.xyz - i.w), lg = _SkmGunYon.xyz;
                // pismis isigi normal haritasiyla canlandir
                half4 det = half4(saturate(dot(n, ll)) / max(saturate(dot(N0, ll)), .25h), saturate(dot(n, lg) * .5 + .5) / max(dot(N0, lg) * .5 + .5, .25h), saturate(dot(n, le) * .5 + .5) / max(dot(N0, le) * .5 + .5, .25h), 1); det = lerp(1, clamp(det, .35h, 1.7h), .85h);
                if (_Kapi > .5) { half ic = saturate(-N0.z * 2 + _SkmKapiAcik * abs(N0.x)); L.b += .16h * _SkmKapiAcik * ic; L.a += .05h * _SkmKapiAcik * ic; L.rg *= lerp(1, .55h + .45h * saturate(N0.z), _SkmKapiAcik * .7h); }
                L *= det; L.r *= sh; half3 E = L.r * _SkmLamba.rgb + L.g * _SkmGun.rgb + L.b * _SkmEv.rgb + L.a * _SkmTv.rgb + _SkmOrtam.rgb;
                half fr = .04h + .96h * pow(1 - saturate(dot(n, v)), 5) * (1 - pur) ; half3 sp = SkmGgx(n, v, ll, pur) * L.r * _SkmLamba.rgb + SkmGgx(n, v, le, pur) * L.b * _SkmEv.rgb + SkmGgx(n, v, lt, pur) * L.a * 2 * _SkmTv.rgb + SkmGgx(n, v, lg, pur) * L.g * _SkmGun.rgb;
                half3 c = alb * E + sp * .045h * 3.14h * .5h + fr * E * .30h * (1 - pur); if (_SkmFener.w > .01) c += alb * SkmFener(i.w, n); return half4(c, 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST; half _Kapi; CBUFFER_END
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); } half frag() : SV_Target { return 0; }
            ENDHLSL }
    }
}
