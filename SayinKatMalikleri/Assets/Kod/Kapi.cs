using UnityEngine;
namespace SKM
{
    /// Kapı hem sahne hem süre göstergesidir: Nurten Teyze lafı uzattıkça kapanır.
    public class Kapi : MonoBehaviour
    {
        public static Kapi I; public Transform kanat; public float enAcik = 84; [Range(0, 1)] public float acik; float hedef, hiz = 3, ivme, gor; int kare; float birik; static readonly int A = Shader.PropertyToID("_SkmKapiAcik");
        void OnEnable() { I = this; }
        public void Hedef(float h, float hizi = 3) { elle = false; hedef = Mathf.Clamp01(h); hiz = hizi; }
        public bool elle; public void Zorla(float h) { elle = true; acik = hedef = Mathf.Clamp01(h); ivme = 0; }
        public void Aninda(float h) { acik = hedef = gor = h; ivme = 0; Yaz(); }
        void Update()
        {
            float d = Mathf.Min(Time.deltaTime, .04f); if (!elle) { float f = (hedef - acik) * hiz * hiz * 1.6f - ivme * hiz * 2.0f; ivme += f * d; acik = Mathf.Clamp01(acik + ivme * d); } birik += d; if (birik >= Kukla.KareSure) { birik %= Kukla.KareSure; gor = acik; } Yaz();
        }
        void Yaz() { if (!kanat) return; kanat.localRotation = Quaternion.Euler(0, enAcik * gor, 0); Shader.SetGlobalFloat(A, Mathf.Sin(gor * Mathf.PI * .5f)); }
    }
}
