using System; using System.Collections; using UnityEngine;
namespace SKM
{
    /// Küçük tween yardımcısı. Arayüz gerçek zamanda, dünya oyun zamanında akar.
    public static class Hareket
    {
        public static float Cik(float t) => 1 - Mathf.Pow(1 - t, 3); public static float Gir(float t) => t * t * t; public static float Yum(float t) => t * t * (3 - 2 * t);
        public static float Geri(float t) { const float s = 1.9f; return 1 + (s + 1) * Mathf.Pow(t - 1, 3) + s * Mathf.Pow(t - 1, 2); }
        public static IEnumerator Gez(float sure, Action<float> f, Func<float, float> e = null, bool gercek = true)
        { e ??= Cik; float t = 0; f(e(0)); while (t < 1) { yield return null; t = Mathf.Min(1, t + (gercek ? Mathf.Min(Time.unscaledDeltaTime, .05f) : Time.deltaTime) / sure); f(e(t)); } }
        public static IEnumerator Bekle(float s) { float t = 0; while (t < s) { t += Mathf.Min(Time.unscaledDeltaTime, .05f); yield return null; } }
    }
}
