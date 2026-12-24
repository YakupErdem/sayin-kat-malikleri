// Lamba cami, otomat, televizyon ekrani, temas golgesi
Shader "SKM/Isiyan"
{
    Properties { [HDR]_Renk("Renk", Color) = (1,1,1,1) _Kis("Kisik renk", Color) = (.3,.28,.24,1) _Guc("Guc", Range(0,4)) = 1 [Toggle]_Tv("Televizyon", Float) = 0 _Mac("Mac yayini", Range(0,1)) = 1 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Renk, _Kis; half _Guc, _Tv, _Mac; CBUFFER_END
            struct V { float4 p : SV_POSITION; half3 n : TEXCOORD0; float3 w : TEXCOORD1; float2 uv : TEXCOORD2; };
            V vert(float4 p : POSITION, half3 n : NORMAL, float2 uv : TEXCOORD0) { V o; o.w = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(n); o.uv = uv; return o; }
            float hash(float2 p) { return frac(sin(dot(p, float2(41.3, 289.1))) * 4375.5); }
            half4 frag(V i) : SV_Target
            {
                half nv = saturate(dot(normalize(i.n), GetWorldSpaceNormalizeViewDir(i.w)));
                if (_Tv > 1.5)
                {   // Pembe Yali: gun batimi, bogaz, iki kisi; arada yuz yuze yakin cekim
                    float2 u = i.uv; float2 c = u - .5; u += c * dot(c, c) * .18; float t = _Time.y; float sah = step(.5, frac(t * .11)); half3 s = lerp(half3(1, .52, .46), half3(.42, .26, .52), u.y); s = lerp(s, half3(1, .86, .55), smoothstep(.11, .10, length((u - float2(.68, .52)) * float2(1, .75))));
                    float dl = u.y < .40 ? 1 : 0; s = lerp(s, lerp(half3(.62, .32, .44), half3(1, .66, .52), saturate(sin(u.y * 190 + sin(u.x * 26 + t) * 2.2) * .5 + .2)), dl); s = lerp(s, half3(.86, .72, .76), step(u.x, .30) * step(.36, u.y) * step(u.y, .66 + .10 * step(frac(u.x * 7), .5))); s = lerp(s, half3(1, .82, .45), step(u.x, .28) * step(.36, u.y) * step(u.y, .62) * step(.3, frac(u.x * 14)) * step(frac(u.x * 14), .7) * step(.45, frac(u.y * 9)));
                    float b = lerp(1, 2.1, sah); float2 v = (u - float2(.5, .30)) / b; float ya = .012 * sin(t * 1.3); for (int k = 0; k < 2; k++) { float y = k ? 1 : -1; float2 o = v - float2(y * (.105 - ya), 0); float bas = length((o - float2(0, .20)) * float2(1, .78)) - .058; float gv = max(abs(o.x) - .085 + .05 * saturate(o.y * 4), o.y - .10); float sac = length((o - float2(y * .022, .225)) * float2(1, .72)) - (k ? .066 : .078); half3 r = k ? half3(.20, .14, .26) : half3(.92, .40, .56); s = lerp(s, k ? half3(.14, .08, .10) : half3(.50, .22, .14), smoothstep(.006, 0, sac)); s = lerp(s, half3(.96, .72, .58), smoothstep(.006, 0, bas)); s = lerp(s, r, smoothstep(.006, 0, gv)); }
                    s *= step(.09, u.y) * step(u.y, .91); s = lerp(s, .92, step(abs(u.y - .13), .012) * step(abs(u.x - .5), .22 + .1 * sin(floor(t * .5) * 2.1)) * step(.25, frac(u.x * 16))); s *= .84 + .16 * sin(u.y * 520); s *= 1 - dot(c, c) * 1.1; return half4(lerp(_Kis.rgb * .3, s * _Renk.rgb, saturate(_Guc)) * max(_Guc, .3), 1);
                }
                if (_Tv > .5)
                {
                    float2 u = i.uv; float2 c = u - .5; u += c * dot(c, c) * .18; float t = _Time.y; float cam = sin(t * .5) * .5 + sin(t * 1.3) * .18; float serit = step(.5, frac((u.x + cam * .4) * 3.2 - u.y * .25)); half3 cim = lerp(half3(.10, .34, .10), half3(.13, .42, .13), serit);
                    half3 s = cim; s = lerp(s, half3(.85, .9, .85), smoothstep(.012, .004, abs(u.x - .5 + cam * .3 + (u.y - .5) * .12)) * step(u.y, .74)); s = lerp(s, half3(.32, .27, .30) * (.6 + .6 * hash(floor(u * float2(70, 44)) + floor(t * 5))), step(.74, u.y));
                    for (int k = 0; k < 7; k++) { float2 q = float2(.5 + .42 * sin(t * (.42 + k * .07) + k * 2.1) - cam * .22, .38 + .24 * cos(t * (.36 + k * .05) + k * 1.3)); float2 d = (u - q) * float2(1, .55); half3 fk = k % 2 ? half3(.95, .75, .1) : half3(.75, .1, .14); s = lerp(s, fk, smoothstep(.022, .015, length(d))); }
                    float2 tp = float2(.5 + .4 * sin(t * .9) - cam * .22, .38 + .2 * sin(t * 1.7)); s = lerp(s, 1, smoothstep(.011, .006, length((u - tp) * float2(1, .75)))); s = lerp(s, half3(.08, .1, .2), step(.86, u.y) * step(u.x, .36) * step(.04, u.x) * step(u.y, .95));
                    s = lerp(hash(floor(u * 90) + floor(t * 24)).xxx * .8, s, _Mac); s *= .82 + .18 * sin(u.y * 520); s *= 1 - dot(c, c) * 1.1; return half4(lerp(_Kis.rgb * .3, s * _Renk.rgb, saturate(_Guc)) * max(_Guc, .3), 1);
                }
                half3 a = _Renk.rgb * _Guc * (.62h + .38h * nv) + _Kis.rgb * (.35h + .65h * nv) * saturate(1 - _Guc); return half4(a, 1);
            }
            ENDHLSL
        }
    }
}
