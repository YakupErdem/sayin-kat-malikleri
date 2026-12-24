// Hareketli her sey (kukla, ipuclari): kil/kumas; ayni isik kanallarini analitik hesaplar
Shader "SKM/Kukla"
{
    Properties { _BaseMap("Renk", 2D) = "white" {} [Normal]_BumpMap("Normal", 2D) = "bump" {} _MaskMap("Maske (R ao, G parlaklik)", 2D) = "gray" {} _Normal("Normal gucu", Float) = 1 _Ten("Ten isiltisi", Range(0,1)) = .3 _Tuy("Kumas tuyu", Range(0,1)) = .35 _Duz("Sabit parlaklik (-1 kapali)", Float) = -1 [Toggle]_TepeRenk("Tepe rengi", Float) = 0 _Vurgu("Vurgu", Range(0,1)) = 0 _VurguRenk("Vurgu rengi", Color) = (1,.75,.3,1) }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        HLSLINCLUDE
        #include "SKM_Ortak.hlsl"
        CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST; half _Normal, _Ten, _Tuy, _Duz, _TepeRenk, _Vurgu; half4 _VurguRenk; CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_BumpMap); SAMPLER(sampler_BumpMap); TEXTURE2D(_MaskMap); SAMPLER(sampler_MaskMap);
            struct A { float4 p : POSITION; half3 n : NORMAL; half4 t : TANGENT; float2 uv : TEXCOORD0; half4 c : COLOR; };
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; half3 n : TEXCOORD2; half4 t : TEXCOORD3; half4 c : TEXCOORD4; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.uv = i.uv; o.n = TransformObjectToWorldNormal(i.n); o.t = half4(TransformObjectToWorldDir(i.t.xyz), i.t.w * GetOddNegativeScale()); o.c = i.c; return o; }
            half3 Sar(half nl, half w) { half3 k = half3(w, w * .55h, w * .40h); return saturate((nl + k) / (1 + k)); }      // kil: isik kirmiziya dogru sarar
            half4 frag(V i) : SV_Target
            {
                half3 alb = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; alb *= lerp(1, i.c.rgb, _TepeRenk); half4 m = SAMPLE_TEXTURE2D(_MaskMap, sampler_MaskMap, i.uv); half ao = m.r, pur = 1 - m.g; if (_Duz >= 0) { pur = 1 - _Duz; ao = 1; }
                half3 N0 = normalize(i.n); half3 n = _TepeRenk > .5 ? N0 : SkmNormal(SAMPLE_TEXTURE2D(_BumpMap, sampler_BumpMap, i.uv), N0, i.t, _Normal); half3 v = GetWorldSpaceNormalizeViewDir(i.w); half nv = saturate(dot(n, v));
                float3 dl = _SkmLambaYer.xyz - i.w, de = _SkmEvYer.xyz - i.w, dt = _SkmTvYer.xyz - i.w; half3 ll = normalize(dl), le = normalize(de), lt = normalize(dt), lg = _SkmGunYon.xyz;
                half esik = smoothstep(-.55h, .10h, i.w.z);                                                                          // sahanlik isigi kapidan icer sizar
                half al = _SkmLambaYer.w / (1 + dot(dl, dl) * .55h) * lerp(.38h, 1, esik), ag = _SkmGunYon.w * lerp(.24h, 1, esik), ae = _SkmEvYer.w / (1 + dot(de, de) * .6h) * lerp(1, .10h, smoothstep(-.12h, .22h, i.w.z)), at = _SkmTvYer.w / (1 + dot(dt, dt) * .25h) * lerp(1, .15h, esik);
                half sh = lerp(1, MainLightRealtimeShadow(TransformWorldToShadowCoord(i.w)), _SkmGolge * .85h); half w = lerp(.18h, .55h, _Ten);
                half3 E = Sar(dot(n, ll), w) * al * sh * _SkmLamba.rgb + Sar(dot(n, lg), w) * ag * _SkmGun.rgb + Sar(dot(n, le), w) * ae * _SkmEv.rgb + Sar(dot(n, lt), .3h) * at * _SkmTv.rgb;
                half3 up = lerp(half3(.62h, .50h, .40h), half3(1, 1, 1.02h), n.y * .5h + .5h); E += up * ((al * .20h + .02h) * _SkmLamba.rgb + ag * .32h * _SkmGun.rgb + ae * .16h * _SkmEv.rgb + _SkmOrtam.rgb); E *= lerp(1, ao, .85h) * lerp(half3(1, .93h, .90h), 1, ao);
                half3 sp = SkmGgx(n, v, ll, pur) * al * sh * _SkmLamba.rgb + SkmGgx(n, v, lg, pur) * ag * _SkmGun.rgb + SkmGgx(n, v, le, pur) * ae * _SkmEv.rgb + SkmGgx(n, v, lt, pur) * at * _SkmTv.rgb;
                half kenar = pow(1 - nv, 3.2h); half3 c = alb * E + sp * .055h * ao + kenar * _Tuy * (alb * .7h + .3h) * E * .55h; c += _Vurgu * _VurguRenk.rgb * (.10h + kenar * .9h); if (_SkmFener.w > .01) c += alb * SkmFener(i.w, n); return half4(c, 1);
            }
            ENDHLSL
        }
        Pass { Tags { "LightMode"="ShadowCaster" } ColorMask 0 Cull Off HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            float4 vert(float4 p : POSITION, float3 n : NORMAL) : SV_POSITION { float4 c = TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(p.xyz), TransformObjectToWorldNormal(n), _LightDirection)); return ApplyShadowClamping(c); } half4 frag() : SV_Target { return 0; }
            ENDHLSL }
        Pass { Tags { "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); } half frag() : SV_Target { return 0; }
            ENDHLSL }
    }
}
