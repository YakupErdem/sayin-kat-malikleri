#ifndef SKM_ORTAK
#define SKM_ORTAK
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
// Tek isik yonetmeni (Isik.cs) bu degerleri yazar; mekan ve kukla ayni isigi gorur.
half4 _SkmLamba, _SkmGun, _SkmEv, _SkmTv;          // rgb * siddet
float4 _SkmLambaYer, _SkmGunYon, _SkmEvYer, _SkmTvYer;
half4 _SkmOrtam;                                    // cok hafif dolgu
half _SkmGolge;
float4 _SkmFener;                                   // yoneticinin el feneri: baktigi nokta, guc
half3 SkmFener(float3 w, half3 n)
{
    float3 g = _WorldSpaceCameraPos + float3(.22, -.30, 0); float3 e = normalize(_SkmFener.xyz - g), d = w - g; half u = length(d); d /= u; half k = smoothstep(.965h, .994h, dot(d, e)) * .75h + smoothstep(.988h, .999h, dot(d, e)) * .55h; return half3(1, .90h, .68h) * (_SkmFener.w * k * (.25h + .75h * saturate(dot(n, -d))) * 9 / (1 + u * u * .35h));
}

half SkmGgx(half3 n, half3 v, half3 l, half r)
{
    half3 h = SafeNormalize(l + v); half nh = saturate(dot(n, h)), lh = saturate(dot(l, h)); half a = max(r * r, .008); half a2 = a * a;
    half d = nh * nh * (a2 - 1) + 1.00001h; return min(a2 / (d * d * max(.1h, lh * lh) * (r * 4 + 2)), 24) * saturate(dot(n, l) * 4);
}
half3 SkmNormal(half4 t, half3 n, half4 tan, half s) { half3 nt = UnpackNormalScale(t, s); half3 b = tan.w * cross(n, tan.xyz); return normalize(mul(nt, half3x3(tan.xyz, b, n))); }
#endif
