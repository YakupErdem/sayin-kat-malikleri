using UnityEngine;
namespace SKM
{
    /// Dokunulabilir şey. Çarpışması kendi görünür sınırından çıkar; ekranda parmakla vurulabilecek kadar büyütülür.
    public class Nesne : MonoBehaviour
    {
        public string kimlik; public bool kapiArkasi; public Vector3 kutu; Renderer[] rs; MaterialPropertyBlock pb; float vurgu, hedef; Vector3 olcek; float zip; static readonly int V = Shader.PropertyToID("_Vurgu");
        void Awake() { rs = System.Array.FindAll(GetComponentsInChildren<Renderer>(true), r => r is not ParticleSystemRenderer); pb = new MaterialPropertyBlock(); olcek = transform.localScale; }
        public Bounds Sinir() { if (kutu != Vector3.zero || rs == null || rs.Length == 0) return new Bounds(transform.position, kutu); var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds); return b; }
        public Vector3 Merkez => Sinir().center;
        public Rect Ekran(Camera c)
        {
            var b = Sinir(); Vector2 a = new(1e9f, 1e9f), z = new(-1e9f, -1e9f);
            for (int i = 0; i < 8; i++) { Vector3 p = c.WorldToScreenPoint(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2f - 1))); a = Vector2.Min(a, p); z = Vector2.Max(z, p); }
            float en = c.pixelWidth * .13f; if (z.x - a.x < en) { float m = (a.x + z.x) / 2; a.x = m - en / 2; z.x = m + en / 2; } if (z.y - a.y < en) { float m = (a.y + z.y) / 2; a.y = m - en / 2; z.y = m + en / 2; } return Rect.MinMaxRect(a.x, a.y, z.x, z.y);
        }
        public void Vurgula(float v, float anlik = -1) { hedef = v; if (anlik >= 0) vurgu = anlik; }
        public void OlcekKoy() { olcek = transform.localScale; zip = 0; }
        public void Zipla() { zip = 1; }
        void LateUpdate()
        {
            float d = Time.unscaledDeltaTime; if (Mathf.Abs(vurgu - hedef) > .002f || hedef > 0) { vurgu = Mathf.MoveTowards(vurgu, hedef, d * 3); float p = vurgu * (hedef > 0 ? .75f + .25f * Mathf.Sin(Time.unscaledTime * 7) : 1); foreach (var r in rs) { r.GetPropertyBlock(pb); pb.SetFloat(V, p); r.SetPropertyBlock(pb); } }
            if (zip > 0) { zip = Mathf.MoveTowards(zip, 0, d * 2.4f); float s = Mathf.Sin((1 - zip) * Mathf.PI * 3) * zip * .14f; transform.localScale = Vector3.Scale(olcek, new Vector3(1 - s * .6f, 1 + s, 1 - s * .6f)); if (zip == 0) transform.localScale = olcek; }
        }
    }
}
