using UnityEngine;
namespace SKM
{
    /// Çıkış sınırlayıcı: üst üste binen kapı, ses ve müzik telefonda çatlamasın. Tepeler -1.4 dB'yi geçmez.
    public class SesSinir : MonoBehaviour
    {
        const float Kazanc = .86f, Esik = .85f; float z = 1;
        void OnAudioFilterRead(float[] d, int c)
        {
            for (int i = 0; i < d.Length; i += c)
            {
                float t = 0; for (int k = 0; k < c; k++) { d[i + k] *= Kazanc; float a = Mathf.Abs(d[i + k]); if (a > t) t = a; }
                float h = t > Esik ? Esik / t : 1; z = h < z ? h : z + (h - z) * .0002f;
                for (int k = 0; k < c; k++) d[i + k] *= z;
            }
        }
    }
}
