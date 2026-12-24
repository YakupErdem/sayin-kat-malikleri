using UnityEngine;
namespace SKM
{
    /// Kapının önünde duran yöneticinin gözü: nefes, küçük eğilmeler, yakalama yakınlaşması.
    public class KameraRig : MonoBehaviour
    {
        public static KameraRig I; public Camera cam; Vector3 yer, hedefYer, bak, hedefBak; float fov, hedefFov, hiz = 5, sars; Vector3 hizY, hizB; float hizF;
        public static readonly Vector3 Taban = new(0, 1.30f, 3.75f), TabanBak = new(0, 1.13f, 0); public const float TabanFov = 62; public Vector2 egim;
        void Awake() { I = this; cam = GetComponent<Camera>(); Oyun_(true); }
        public void Oyun_(bool aninda = false) { hedefYer = Taban; hedefBak = TabanBak; hedefFov = TabanFov; hiz = 4; if (aninda) { yer = hedefYer; bak = hedefBak; fov = hedefFov; } }
        public void Menu(bool aninda = false) { hedefYer = new Vector3(.10f, 1.42f, 3.72f); hedefBak = new Vector3(.02f, .92f, 0); hedefFov = 64; hiz = 2.6f; if (aninda) { yer = hedefYer; bak = hedefBak; fov = hedefFov; } }
        public void Odak(Vector3 p, float yakin = .5f, float f = 40, float h = 13) { hedefBak = Vector3.Lerp(TabanBak, p, .94f); hedefYer = Vector3.Lerp(Taban, p + new Vector3(0, .12f, 1.2f), yakin); hedefFov = f; hiz = h; }
        public void Gerilim(float g) { if (hiz > 9) return; hedefYer = Taban + new Vector3(.05f * g, -.02f * g, -.55f * g); hedefFov = TabanFov - 3 * g; hedefBak = TabanBak + new Vector3(.10f * g, .02f * g, 0); }
        public void Sars(float s) { if (Kayit.Sarsinti) sars = Mathf.Max(sars, s); }
        void LateUpdate()
        {
            float d = Mathf.Min(Time.unscaledDeltaTime, .05f); if (Time.timeScale == 0) return; float s = 1.6f / hiz; yer = Vector3.SmoothDamp(yer, hedefYer, ref hizY, s, 99, d); bak = Vector3.SmoothDamp(bak, hedefBak, ref hizB, s, 99, d); fov = Mathf.SmoothDamp(fov, hedefFov, ref hizF, s, 999, d); float t = Time.time;
            Vector3 nef = new(Mathf.Sin(t * .55f) * .012f, Mathf.Sin(t * 1.1f) * .006f, 0); sars = Mathf.MoveTowards(sars, 0, d * 1.6f); float q = sars * sars; Vector3 sr = new((Mathf.PerlinNoise(t * 34, 0) - .5f) * q, (Mathf.PerlinNoise(0, t * 34) - .5f) * q, 0);
            transform.position = yer + nef + sr * .16f; transform.rotation = Quaternion.LookRotation(bak + nef * .3f - transform.position) * Quaternion.Euler(0, 0, sr.x * 5 + Mathf.Sin(t * .4f) * .15f); cam.fieldOfView = Mathf.Min(fov, 2 * Mathf.Rad2Deg * Mathf.Atan(1.60f / (Mathf.Max(.5f, transform.position.z) * cam.aspect)));   // tablette duvarın bittiği yer görünmesin
        }
    }
}
