using System; using System.Collections; using System.Collections.Generic; using TMPro; using UnityEngine; using UnityEngine.EventSystems; using UnityEngine.UI;
namespace SKM
{
    /// Arayüz yapıtaşları. Bütün görseller Resources/Arayuz altındaki Blender render'ları.
    public static class UI
    {
        static readonly Dictionary<string, Sprite> s = new(); public static TMP_FontAsset Kalin, Ince;
        public static Sprite Resim(string n) { if (!s.TryGetValue(n, out var r)) { r = Resources.Load<Sprite>("Arayuz/" + n); if (!r) Debug.LogError("Arayüz görseli yok: " + n); s[n] = r; } return r; }
        public static RectTransform Kutu(Transform p, string ad, Vector2 capa, Vector2 yer, Vector2 boy, Vector2? pivot = null)
        { var g = new GameObject(ad, typeof(RectTransform)); var r = (RectTransform)g.transform; r.SetParent(p, false); r.anchorMin = r.anchorMax = capa; r.pivot = pivot ?? new Vector2(.5f, .5f); r.anchoredPosition = yer; r.sizeDelta = boy; return r; }
        public static RectTransform Dolu(Transform p, string ad) { var r = Kutu(p, ad, Vector2.zero, Vector2.zero, Vector2.zero); r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        public static Image Gorsel(Transform p, string sp, Vector2 capa, Vector2 yer, float olcek = 1, bool dokun = false) { var sr = Resim(sp); var r = Kutu(p, sp, capa, yer, sr.rect.size * olcek); var i = r.gameObject.AddComponent<Image>(); i.sprite = sr; i.raycastTarget = dokun; return i; }
        public static Image Renk(Transform p, string ad, Color c, bool dokun = false) { var i = Dolu(p, ad).gameObject.AddComponent<Image>(); i.color = c; i.raycastTarget = dokun; return i; }
        public static TextMeshProUGUI Yazi(Transform p, string m, float punto, Color c, Vector2 yer, Vector2 boy, bool kalin = true, TextAlignmentOptions hiza = TextAlignmentOptions.Center, bool sigdir = true)
        {
            var r = Kutu(p, "Yazi", new Vector2(.5f, .5f), yer, boy); var t = r.gameObject.AddComponent<TextMeshProUGUI>(); t.font = kalin ? Kalin : Ince; t.text = m; t.fontSize = punto; t.color = c; t.alignment = hiza; t.raycastTarget = false; t.textWrappingMode = TextWrappingModes.Normal; t.lineSpacing = 6;
            if (sigdir) { t.enableAutoSizing = true; t.fontSizeMax = punto; t.fontSizeMin = Mathf.Min(punto, 26); } return t;
        }
        public static Dugme Buton(Graphic g, Action a, string ses = "ui_tas") { g.raycastTarget = true; var d = g.gameObject.AddComponent<Dugme>(); d.is_ = a; d.ses = ses; return d; }
        public static CanvasGroup Grup(Component c) { var g = c.GetComponent<CanvasGroup>(); return g ? g : c.gameObject.AddComponent<CanvasGroup>(); }
        public static string Tl(int v) => v.ToString("N0", new System.Globalization.CultureInfo("tr-TR")) + " ₺";
    }
    /// Fiziksel düğme hissi: basınca çöker, bırakınca yaylanır; tuşun kendisi ses ve titreşim verir.
    public class Dugme : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerClickHandler, IPointerExitHandler
    {
        public Action is_; public string ses = "ui_tas"; public bool acik = true; public Sprite basik; Sprite normal; Image im; float b, h, v; bool kilit; RectTransform rt; Vector3 o;
        void Awake() { im = GetComponent<Image>(); if (im) normal = im.sprite; rt = (RectTransform)transform; o = rt.localScale; }
        public void OnPointerDown(PointerEventData e) { if (!acik) return; h = 1; if (basik) im.sprite = basik; Titresim.Hafif(); if (ses == "ui_tas") Ses.Rast("ui_tas", 3, .8f); else if (ses != null) Ses.Cal(ses, .8f); }
        public void OnPointerUp(PointerEventData e) => Birak(); public void OnPointerExit(PointerEventData e) => Birak(); void Birak() { h = 0; if (basik && im) im.sprite = normal; }
        public void OnPointerClick(PointerEventData e) { if (!acik || kilit) return; kilit = true; is_?.Invoke(); if (isActiveAndEnabled) StartCoroutine(Ac()); else kilit = false; }
        IEnumerator Ac() { yield return Hareket.Bekle(.18f); kilit = false; }
        void OnDisable() { kilit = false; h = b = v = 0; if (rt) rt.localScale = o; if (basik && im) im.sprite = normal; }
        void Update() { float d = Mathf.Min(Time.unscaledDeltaTime, .03f); v += ((h - b) * 900 - v * 34) * d; b += v * d; if (Mathf.Abs(b) + Mathf.Abs(v) > .0005f) rt.localScale = o * (1 - .07f * b); }
    }
    /// Sigorta kutusundaki sürgü
    public class Surgu : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public RectTransform kol; public Image dolu; public Action<float> degisti, birakti; public float v; float sonTik; RectTransform rt; const float Yari = 300;
        public void Koy(float x) { v = Mathf.Clamp01(x); kol.anchoredPosition = new Vector2(Mathf.Lerp(-Yari, Yari, v), kol.anchoredPosition.y); dolu.fillAmount = Mathf.Lerp(.05f, .95f, v); }
        void Tut(PointerEventData e) { rt ??= (RectTransform)transform; RectTransformUtility.ScreenPointToLocalPointInRectangle(rt, e.position, null, out var p); float x = Mathf.Round(Mathf.InverseLerp(-Yari, Yari, p.x) * 20) / 20; if (Mathf.Abs(x - v) < .001f) return; Koy(x); degisti?.Invoke(v); if (Time.unscaledTime - sonTik > .04f) { sonTik = Time.unscaledTime; Ses.Cal("ui_kaydir", .9f, .08f); Titresim.Hafif(); } }
        public void OnPointerDown(PointerEventData e) => Tut(e); public void OnDrag(PointerEventData e) => Tut(e); public void OnPointerUp(PointerEventData e) => birakti?.Invoke(v);
    }
    public class DunyaDokunus : MonoBehaviour, IPointerDownHandler, IDragHandler { public static Action<Vector2> Dokundu, Suruldu; public void OnPointerDown(PointerEventData e) { Suruldu?.Invoke(e.position); Dokundu?.Invoke(e.position); } public void OnDrag(PointerEventData e) => Suruldu?.Invoke(e.position); }
    /// Ekrana çöken bulut (parfüm, buhar): parmakla silinir, yavaş yavaş geri dolar.
    public class Bugu : MonoBehaviour
    {
        public static Bugu I; const int W = 72, H = 128; RawImage im; Texture2D tx; readonly float[] m = new float[W * H], gurultu = new float[W * H]; readonly Color32[] px = new Color32[W * H]; Color renk; float tavan, tavanH, dolus; bool silinir, acik; Vector2? son; float sesAn;
        public bool Acik => acik;
        public static Bugu Kur(Transform p) { var r = UI.Dolu(p, "Bugu"); var b = r.gameObject.AddComponent<Bugu>(); b.im = r.gameObject.AddComponent<RawImage>(); b.im.raycastTarget = false; b.tx = new Texture2D(W, H, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; b.im.texture = b.tx; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float a = Mathf.PerlinNoise(x * .055f + 3, y * .055f) * .6f + Mathf.PerlinNoise(x * .13f, y * .13f + 9) * .28f + Mathf.PerlinNoise(x * .31f + 5, y * .31f) * .12f; b.gurultu[y * W + x] = a; } b.im.enabled = false; I = b; DunyaDokunus.Suruldu = b.Sil; return b; }
        public void Ac(Color c, float guc, float dol, bool sil) { renk = c; tavanH = guc; dolus = dol; silinir = sil; acik = true; im.enabled = true; for (int i = 0; i < m.Length; i++) m[i] = Mathf.Max(m[i], guc * .9f); }
        public void Tavan(float t) => tavanH = t; public void Kapat() { acik = false; }
        /// parmak izi: bastığı yerden geçtiği yere kadar siler
        void Sil(Vector2 p) { if (!acik || !silinir) return; Vector2 q = new(p.x / Screen.width * W, p.y / Screen.height * H), a = son.HasValue && (son.Value - q).magnitude < 30 ? son.Value : q; int n = Mathf.Max(1, Mathf.CeilToInt((q - a).magnitude / 2)); for (int k = 0; k <= n; k++) { Vector2 c = Vector2.Lerp(a, q, k / (float)n); const float R = 11; for (int y = Mathf.Max(0, (int)(c.y - R)); y < Mathf.Min(H, c.y + R); y++) for (int x = Mathf.Max(0, (int)(c.x - R)); x < Mathf.Min(W, c.x + R); x++) { float u = new Vector2(x - c.x, y - c.y).magnitude / R; if (u < 1) m[y * W + x] = Mathf.Min(m[y * W + x], u * u * u); } } son = q; if (Time.unscaledTime - sesAn > .16f) { sesAn = Time.unscaledTime; Ses.Cal("bez", .5f, .12f); Titresim.Hafif(); } }
        public float Kalan() { float t = 0; foreach (var x in m) t += x; return t / m.Length; }
        void Update()
        {
            if (!im.enabled) return; float d = Time.deltaTime, t = Time.time; tavan = Mathf.MoveTowards(tavan, acik ? tavanH : 0, d * 3); float en = 0; if (UnityEngine.InputSystem.Pointer.current is { } pt && !pt.press.isPressed) son = null;
            for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { int i = y * W + x; m[i] = acik ? Mathf.MoveTowards(m[i], tavan, d * (m[i] > tavan ? 3 : dolus)) : Mathf.MoveTowards(m[i], 0, d * 2.2f); int j = ((y + (int)(t * 5)) % H) * W + (x + (int)(t * 2)) % W; float g = gurultu[j] * .5f + gurultu[i] * .5f; float a = Mathf.Clamp01(m[i] * (.72f + g * .55f)); en = Mathf.Max(en, a); float l = .84f + g * .26f; px[i] = new Color32((byte)(Mathf.Clamp01(renk.r * l) * 255), (byte)(Mathf.Clamp01(renk.g * l) * 255), (byte)(Mathf.Clamp01(renk.b * l) * 255), (byte)(a * 255)); }
            tx.SetPixels32(px); tx.Apply(false); if (!acik && en < .01f) im.enabled = false;
        }
    }
    /// Kazan vanası: parmakla daire çizerek çevrilir.
    public class Vana : MonoBehaviour, IPointerDownHandler, IDragHandler
    {
        public static Vana I; RectTransform kap, cark; const float Hedef = 900; float don, topla, sonAci, sesA; Action bitti; Action<float> ilerle; bool acik; int vs; public bool Acik => acik;
        public static Vana Kur(Transform p) { var k = UI.Kutu(p, "Vana", new Vector2(.5f, 0), new Vector2(0, -500), new Vector2(1080, 640)); UI.Gorsel(k, "vana_boru", new Vector2(.5f, .5f), Vector2.zero, 1.02f); var c = UI.Gorsel(k, "vana", new Vector2(.5f, .5f), Vector2.zero, .92f, true); var v = c.gameObject.AddComponent<Vana>(); v.kap = k; v.cark = c.rectTransform; I = v; k.gameObject.SetActive(false); return v; }
        public void Ac(Action b, Action<float> i) { bitti = b; ilerle = i; topla = 0; sesA = 0; acik = true; kap.gameObject.SetActive(true); Arayuz.I.StartCoroutine(Hareket.Gez(.35f, t => kap.anchoredPosition = new Vector2(0, Mathf.LerpUnclamped(-500, 670, t)), Hareket.Geri)); Ses.Cal("tiklat_1", .7f); }
        public void Kapat() { if (!kap.gameObject.activeSelf || !acik && bitti == null) return; acik = false; bitti = null; Arayuz.I.StartCoroutine(Hareket.Gez(.28f, t => { kap.anchoredPosition = new Vector2(0, Mathf.Lerp(670, -500, t)); if (t >= 1) kap.gameObject.SetActive(false); }, Hareket.Gir)); }
        float Aci(PointerEventData e) { RectTransformUtility.ScreenPointToLocalPointInRectangle(kap, e.position, null, out var p); return Mathf.Atan2(p.y, p.x) * Mathf.Rad2Deg; }
        public void OnPointerDown(PointerEventData e) => sonAci = Aci(e); public void OnDrag(PointerEventData e) { float a = Aci(e); Cevir(Mathf.DeltaAngle(sonAci, a)); sonAci = a; }
        public void Cevir(float d) { if (!acik) return; d = Mathf.Clamp(d, -40, 40); don += d; topla += Mathf.Abs(d); cark.localRotation = Quaternion.Euler(0, 0, don); if (topla - sesA > 55) { sesA = topla; Ses.Cal("vana_" + vs++ % 3, .8f, .06f); Titresim.Orta(); } ilerle?.Invoke(Mathf.Clamp01(topla / Hedef)); if (topla >= Hedef) { var b = bitti; Kapat(); b?.Invoke(); } }
    }
    public class GuvenliAlan : MonoBehaviour { Rect son; void Update() { var s = Screen.safeArea; if (s == son || Screen.width == 0) return; son = s; var r = (RectTransform)transform; r.anchorMin = new Vector2(s.xMin / Screen.width, Mathf.Max(0, s.yMin / Screen.height - .012f)); r.anchorMax = new Vector2(s.xMax / Screen.width, s.yMax / Screen.height); r.offsetMin = r.offsetMax = Vector2.zero; } }
}
