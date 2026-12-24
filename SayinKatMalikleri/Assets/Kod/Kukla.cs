using System.Collections.Generic;
using UnityEngine;
namespace SKM
{
    public enum Agiz { kapali, gulus, kucuk, a, o, e, kahkaha, gergin }
    /// Stop-motion kukla: pozlar karakter ekseninde yazılır, 12 kare/sn basamaklı oynar. Ağızlar gerçek stop-motion gibi parça değişimidir.
    public class Kukla : MonoBehaviour
    {
        public const float KareSure = 1f / 12f; public string ad_ = "nurten";
        class Kemik { public Transform t; public Quaternion q0, Q; public Vector3 p0; }
        readonly Dictionary<string, Kemik> k = new(); readonly Dictionary<Agiz, GameObject> agizlar = new();
        public struct Yuz { public float kapak, kapakFark, kasYuk, kasAci, kasFark; public Agiz agiz; public Yuz(float kp, float ky, float ka, Agiz a, float kf = 0, float kpf = 0) { kapak = kp; kasYuk = ky; kasAci = ka; agiz = a; kasFark = kf; kapakFark = kpf; } }
        public class Poz { public Dictionary<string, Vector3> a = new(); public Yuz yuz; public Vector3 kok; public Poz K(string b, float x, float y, float z) { a[b] = new Vector3(x, y, z); return this; } public Poz Y(Yuz v) { yuz = v; return this; } public Poz P(float x, float y, float z) { kok = new Vector3(x, y, z); return this; } }
        static readonly Dictionary<string, Dictionary<string, Poz>> hepsi = new(); Dictionary<string, Poz> Pozlar; [System.NonSerialized] public float gozX = .066f, gozY = .27f, gozZ = .145f;
        /// kemiğin dinlenme duruşuna göre dünyadaki dönüşü: elde tutulan eşya bunu izler
        public Quaternion KemikDonus(string b) => k.TryGetValue(b, out var q) ? q.t.rotation * Quaternion.Inverse(q.Q) : transform.rotation;
        Poz su, once; float gec, sure = .3f, asim; string ad = "bekle"; Agiz? konusma; float konusBit; public Vector2 bakis; Vector2 bakisYum; float kirpma, kirpSonra = 2, kareBirik; public Vector3 yer; public float don; Vector3 yerYum; float donYum; float titrek; int kare; public float sars;
        Transform ucL, ucR; Vector3 ucHiz, uc; Vector3 sonKafa;
        public string PozAd => ad;
        void Awake() => Kur();
        public void Kur()
        {
            if (k.Count > 0) return; var kokQ = Quaternion.Inverse(transform.rotation);
            foreach (var t in GetComponentsInChildren<Transform>(true))
            {
                if (t.name.StartsWith("Agiz_")) { if (System.Enum.TryParse<Agiz>(t.name[5..], out var a)) agizlar[a] = t.gameObject; continue; }
                if (t.GetComponent<Renderer>() || t == transform) continue; k[t.name] = new Kemik { t = t, q0 = t.localRotation, Q = kokQ * t.rotation, p0 = t.localPosition };
            }
            if (!hepsi.TryGetValue(ad_, out Pozlar)) hepsi[ad_] = Pozlar = Yap(ad_); if (k.TryGetValue("goz_L", out var gl) && k.TryGetValue("kafa", out var kf0)) { Vector3 g = kokQ * (gl.t.position - kf0.t.position); gozX = Mathf.Abs(g.x); gozY = g.y; gozZ = g.z; }
            su = once = Pozlar["bekle"]; gec = 1; AgizKoy(Agiz.kapali); yerYum = yer; foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>(true)) { r.updateWhenOffscreen = true; }
        }
        /// karakter ekseninde (x sağa eğ... Unity ekseni: +z yüzün baktığı yön) döndürme
        void Dondur(string b, Vector3 e) { if (!k.TryGetValue(b, out var q)) return; q.t.localRotation = q.q0 * (Quaternion.Inverse(q.Q) * Quaternion.Euler(e) * q.Q); }
        public void PozGec(string yeni, float s = .30f, float as_ = .16f) { if (!Pozlar.ContainsKey(yeni) || k.Count == 0) return; once = Karma(); su = Pozlar[yeni]; ad = yeni; gec = 0; sure = Mathf.Max(.01f, s); asim = as_; }
        Poz Karma() { var p = new Poz(); float u = Egri(gec); foreach (var b in su.a.Keys) p.a[b] = Acik(once, su, b, u); foreach (var b in once.a.Keys) if (!p.a.ContainsKey(b)) p.a[b] = Acik(once, su, b, u); p.yuz = gec < .5f ? once.yuz : su.yuz; p.yuz.kapak = Mathf.Lerp(once.yuz.kapak, su.yuz.kapak, u); p.kok = Vector3.LerpUnclamped(once.kok, su.kok, u); return p; }
        static Vector3 Acik(Poz a, Poz b, string n, float u) { a.a.TryGetValue(n, out var x); b.a.TryGetValue(n, out var y); return Quaternion.SlerpUnclamped(Quaternion.Euler(x), Quaternion.Euler(y), u).eulerAngles; }
        float Egri(float t) { t = Mathf.Clamp01(t); float s = 1.4f + asim * 6; float o = 1 + (s + 1) * Mathf.Pow(t - 1, 3) + s * Mathf.Pow(t - 1, 2); return asim <= 0 ? 1 - Mathf.Pow(1 - t, 3) : o; }
        public void Hece(Agiz a, float s) { konusma = a; konusBit = Time.time + s; }
        public void Sus() { konusma = null; }
        void AgizKoy(Agiz a) { foreach (var x in agizlar) if (x.Value.activeSelf != (x.Key == a)) x.Value.SetActive(x.Key == a); }
        void Update()
        {
            float d = Time.deltaTime; gec += d / sure; kareBirik += d; if (kareBirik < KareSure) return; float g = kareBirik; kareBirik %= KareSure; kare++; Uygula(g);
        }
        public void Uygula(float d)
        {
            if (k.Count == 0) Kur(); float t = Application.isPlaying ? Time.time : 0; float u = Egri(gec); var y = gec < .35f ? once.yuz : su.yuz;
            float nef = Mathf.Sin(t * 2.1f), nef2 = Mathf.Sin(t * 2.1f - .7f); titrek = Mathf.PerlinNoise(kare * .37f, 4) - .5f;
            foreach (var b in k.Keys)
            {
                if (b.StartsWith("goz_") || b.StartsWith("kapak_") || b.StartsWith("kas_") || b.StartsWith("ucu_")) continue; var e = Quaternion.Euler(Acik(once, su, b, u)); Vector3 ek = Vector3.zero;
                switch (b) { case "govde": ek = new Vector3(nef * .8f, 0, titrek * .5f); break; case "gogus": ek = new Vector3(-nef * 1.3f, 0, 0); break; case "kafa": ek = new Vector3(bakisYum.y * -9 + nef2 * .9f, bakisYum.x * 20, -bakisYum.x * 3 + titrek * .8f); break; case "kol_L": ek = new Vector3(0, 0, nef2 * 1.4f); break; case "kol_R": ek = new Vector3(0, 0, -nef2 * 1.4f); break; case "etek": ek = new Vector3(nef * .4f, 0, -(yer.x - yerYum.x) * 40); break; }
                if (sars > 0) ek += Random.insideUnitSphere * sars * 3; var q = k[b]; q.t.localRotation = q.q0 * (Quaternion.Inverse(q.Q) * (e * Quaternion.Euler(ek)) * q.Q);
            }
            // bakış, göz kırpma, kaş
            bakisYum = Vector2.Lerp(bakisYum, bakis, .42f); kirpSonra -= d; if (kirpSonra <= 0) { kirpma = 1; kirpSonra = Random.Range(1.6f, 4.8f); } else kirpma = Mathf.MoveTowards(kirpma, 0, d * 6);
            for (int i = 0; i < 2; i++)
            {
                string s = i == 0 ? "L" : "R"; float yn = i == 0 ? 1 : -1; Dondur("goz_" + s, new Vector3(-bakis.y * 16, bakis.x * 26, 0)); float kp = Mathf.Lerp(once.yuz.kapak, y.kapak, u) + (i == 0 ? -y.kapakFark : y.kapakFark) + bakis.y * -7; kp = Mathf.Lerp(kp, 74, Mathf.Clamp01(kirpma * 1.5f)); Dondur("kapak_" + s, new Vector3(kp, 0, 0));
                if (k.TryGetValue("kas_" + s, out var ks)) { float yk = y.kasYuk + (i == 0 ? y.kasFark : -y.kasFark); Dondur("kas_" + s, new Vector3(0, 0, y.kasAci * yn)); ks.t.position = ks.t.parent.TransformPoint(ks.p0) + transform.up * yk; }
            }
            AgizKoy(konusma.HasValue && Time.time < konusBit ? konusma.Value : y.agiz);
            // kök yeri ve yemeni ucu yayı
            Vector3 eski = yerYum; yerYum = Vector3.Lerp(yerYum, yer, .38f); donYum = Mathf.LerpAngle(donYum, don, .38f); transform.localPosition = yerYum + Vector3.LerpUnclamped(once.kok, su.kok, u) + Vector3.up * Mathf.Abs((yer - yerYum).x + (yer - yerYum).z) * .10f * (kare % 2); transform.localRotation = Quaternion.Euler(0, donYum, 0);
            if (k.TryGetValue("kafa", out var kf)) { Vector3 v = (kf.t.position - sonKafa) + kf.t.forward * .0f; sonKafa = kf.t.position; ucHiz += (-uc * .55f - transform.InverseTransformVector(v) * 220) * 1; ucHiz *= .62f; uc += ucHiz; uc = Vector3.ClampMagnitude(uc, 26); Dondur("ucu_L", new Vector3(-uc.z, 0, uc.x)); Dondur("ucu_R", new Vector3(-uc.z, 0, uc.x)); }
        }
        static Dictionary<string, Poz> Yap(string kim)
        {
            // Unity karakter ekseni: +x karakterin SAĞI, +y yukarı, +z ön. x- = öne doğru kol kaldırma (kollar için), z ile yana açılma. L = karakterin solu.
            var n = new Dictionary<string, Poz>(); Yuz normal = new(-14, 0, 0, Agiz.kapali), sevimli = new(-10, .006f, 8, Agiz.gulus), supheli = new(10, -.004f, -8, Agiz.kapali, .008f, 7), saskin = new(-34, .022f, 6, Agiz.o), kizgin = new(6, -.010f, -20, Agiz.gergin), uzgun = new(8, .008f, 20, Agiz.kucuk), zafer = new(4, .012f, 6, Agiz.kahkaha), panik = new(-36, .018f, 18, Agiz.gergin), gizli = new(14, -.002f, -4, Agiz.gulus, .010f, 5);
            n["bekle"] = new Poz().Y(normal).K("kol_L", 4, 0, 26).K("kol_R", 4, 0, -26).K("onkol_L", -22, 0, 12).K("onkol_R", -22, 0, -12).K("parmak_L", -14, 0, 0).K("parmak_R", -14, 0, 0);
            n["selam"] = new Poz().Y(sevimli).K("govde", 2, 0, -3).K("kafa", 0, 0, -9).K("kol_L", 4, 0, 26).K("onkol_L", -22, 0, 12).K("kol_R", -30, 0, 38).K("onkol_R", -52, 0, 34).K("el_R", 0, 0, 10);
            n["kavusuk"] = new Poz().Y(normal).K("govde", -2, 0, 0).K("kol_L", -20, 77, -49).K("onkol_L", -18, -3, 54).K("el_L", -5, 4, 20).K("parmak_L", -8, 0, 0).K("kol_R", -82, -8, -20).K("onkol_R", 24, -43, -62).K("el_R", 3, -4, -12).K("parmak_R", -8, 0, 0);
            n["bel"] = new Poz().Y(kizgin).K("govde", -3, 6, 3).K("kafa", 4, -4, -4).K("kol_L", 26, 0, -10).K("onkol_L", 10, 60, 74).K("kol_R", 26, 0, 10).K("onkol_R", 10, -60, -74).K("parmak_L", -50, 0, 0).K("parmak_R", -50, 0, 0);
            n["anlat"] = new Poz().Y(new Yuz(-12, .010f, 10, Agiz.gulus)).K("govde", 3, -5, -2).K("kafa", 0, 5, 5).K("kol_L", -28, 0, 8).K("onkol_L", -62, -14, 4).K("el_L", 0, 0, -20).K("kol_R", 0, 0, -20).K("onkol_R", -26, 0, -10).K("parmak_L", -6, 0, 0);
            n["yemin"] = new Poz().Y(new Yuz(-22, .016f, 16, Agiz.kucuk)).K("govde", 4, 0, 0).K("kafa", 2, -6, 6).K("kol_R", -38, 0, 30).K("onkol_R", -60, 0, 22).K("parmak_R", -70, 0, 0).K("bas_R", -20, 0, 0).K("kol_L", 9, 49, -47).K("onkol_L", -118, 109, -59).K("el_L", 0, -2, 7).K("parmak_L", -4, 0, 0);
            n["hasta"] = new Poz().Y(uzgun).K("govde", 12, 0, 5).K("gogus", 8, 0, 3).K("kafa", 10, 8, 14).K("kol_R", -52, -26, -2).K("onkol_R", -96, -30, 0).K("parmak_R", -20, 0, 0).K("kol_L", -20, 77, -49).K("onkol_L", -18, -3, 54).K("el_L", -5, 4, 20).K("parmak_L", -8, 0, 0);
            n["omuz"] = new Poz().Y(new Yuz(-20, .018f, 14, Agiz.gergin)).K("gogus", -3, 0, 0).K("kafa", 0, 0, -12).K("kol_L", -14, 0, 12).K("onkol_L", -72, -40, 0).K("el_L", 0, 0, -30).K("kol_R", -14, 0, -12).K("onkol_R", -72, 40, 0).K("el_R", 0, 0, 30);
            n["supheli"] = new Poz().Y(supheli).K("govde", 6, 8, 0).K("kafa", 4, 10, 8).K("kol_L", -20, 77, -49).K("onkol_L", -18, -3, 54).K("el_L", -5, 4, 20).K("parmak_L", -8, 0, 0).K("kol_R", -40, -44, 23).K("onkol_R", -140, -121, 59).K("el_R", -4, 5, -3).K("parmak_R", -22, 0, 0);
            n["isaret"] = new Poz().Y(kizgin).K("govde", 8, -8, 0).K("kafa", 2, 6, 4).K("kol_R", -52, 0, -8).K("onkol_R", -34, 0, 6).K("parmak_R", -88, 0, 0).K("bas_R", -30, 0, 0).K("kol_L", 26, 0, -10).K("onkol_L", 10, 60, 74).K("parmak_L", -50, 0, 0);
            n["yakalandi"] = new Poz().Y(saskin).P(0, .012f, -.02f).K("govde", -10, 0, 0).K("gogus", -6, 0, 0).K("kafa", -8, 0, 5).K("kol_L", -36, 0, 6).K("onkol_L", -98, -8, 10).K("kol_R", -36, 0, -6).K("onkol_R", -98, 8, -10).K("parmak_L", 14, 0, 0).K("parmak_R", 14, 0, 0);
            n["utan"] = new Poz().Y(new Yuz(22, .010f, 22, Agiz.gulus)).K("govde", 10, 6, 0).K("kafa", 14, 14, 10).K("kol_L", -13, 66, -40).K("onkol_L", -23, -4, 51).K("el_L", -1, 6, 13).K("parmak_L", -8, 0, 0).K("kol_R", -13, -66, 40).K("onkol_R", -23, 4, -51).K("el_R", -1, -6, -13).K("parmak_R", -8, 0, 0);
            n["gul"] = new Poz().Y(zafer).K("govde", -9, 0, 0).K("gogus", -6, 0, 0).K("kafa", -12, 0, -6).K("kol_L", -23, 38, -33).K("onkol_L", -43, 11, 53).K("el_L", 1, 1, 8).K("parmak_L", -8, 0, 0).K("kol_R", -23, -38, 33).K("onkol_R", -43, -11, -53).K("el_R", 1, -1, -8).K("parmak_R", -8, 0, 0);
            n["uzat"] = new Poz().Y(gizli).K("govde", 8, 0, 0).K("kafa", 2, 0, 7).K("kol_R", -56, 0, -12).K("onkol_R", -28, 6, 0).K("parmak_R", -34, 0, 0).K("kol_L", 4, 0, 26).K("onkol_L", -22, 0, 12);
            n["panik"] = new Poz().Y(panik).K("govde", 4, -10, 0).K("kafa", 0, -16, 0).K("kol_L", -20, 0, 0).K("onkol_L", -80, 0, 0).K("kol_R", -20, 0, 0).K("onkol_R", -80, 0, 0).K("el_L", 0, 0, -16).K("el_R", 0, 0, 16);
            n["gozet"] = new Poz().Y(new Yuz(2, .006f, -6, Agiz.kapali, .008f, 6)).K("govde", 8, 0, -8).K("kafa", 2, 0, -12).K("kol_L", 4, 0, 26).K("onkol_L", -22, 0, 12).K("kol_R", 4, 0, -26).K("onkol_R", -22, 0, -12);
            // ortak yeni pozlar
            n["elsalla"] = new Poz().Y(sevimli).K("govde", 0, 0, -4).K("kafa", 0, 0, -8).K("kol_L", 4, 0, 26).K("onkol_L", -22, 0, 12).K("kol_R", -58, 0, 46).K("onkol_R", -46, 0, 22).K("el_R", 0, 0, 16).K("parmak_R", 6, 0, 0);
            n["asker"] = new Poz().Y(new Yuz(-6, .004f, -8, Agiz.kapali)).K("govde", -6, 0, 0).K("gogus", -4, 0, 0).K("kafa", -2, 0, 0).K("kol_L", 0, 0, 34).K("onkol_L", -6, 0, 14).K("kol_R", -58, 0, 46).K("onkol_R", -100, 0, 20);
            n["durbun"] = new Poz().Y(new Yuz(-30, .010f, -4, Agiz.kucuk)).K("govde", 6, 0, 0).K("kol_L", -100, 0, 20).K("onkol_L", -40, 0, 10).K("kol_R", -100, 0, -20).K("onkol_R", -40, 0, -10);
            n["ahize"] = new Poz().Y(new Yuz(-16, .012f, 10, Agiz.gulus)).K("govde", 0, 0, 4).K("kafa", 0, 0, -10).K("kol_L", 26, 0, -10).K("onkol_L", 10, 60, 74).K("parmak_L", -50, 0, 0).K("kol_R", -118, 0, -20).K("onkol_R", -60, 0, 0);
            n["parfum"] = new Poz().Y(gizli).K("govde", 6, 0, 0).K("kafa", 2, 0, 9).K("kol_R", -76, 0, -4).K("onkol_R", -34, 0, 4).K("parmak_R", -58, 0, 0).K("bas_R", -24, 0, 0).K("kol_L", 26, 0, -10).K("onkol_L", 10, 60, 74).K("parmak_L", -50, 0, 0);
            n["dans"] = new Poz().Y(zafer).P(0, .025f, 0).K("kalca", 0, 0, 7).K("govde", 0, 14, -8).K("gogus", 0, 0, -6).K("kafa", 0, 0, 14).K("kol_L", -110, 0, 6).K("onkol_L", -52, 0, 10).K("kol_R", 10, 0, -30).K("onkol_R", -70, 0, -10).K("parmak_L", -60, 0, 0).K("parmak_R", -60, 0, 0);
            n["dans2"] = new Poz().Y(zafer).K("kalca", 0, 0, -7).K("govde", 0, -14, 8).K("gogus", 0, 0, 6).K("kafa", 0, 0, -14).K("kol_R", -110, 0, -6).K("onkol_R", -52, 0, -10).K("kol_L", 10, 0, 30).K("onkol_L", -70, 0, 10).K("parmak_L", -60, 0, 0).K("parmak_R", -60, 0, 0);
            n["teslim"] = new Poz().Y(new Yuz(-24, .014f, 20, Agiz.gergin)).K("govde", -5, 0, 0).K("kafa", 6, 0, 6).K("kol_L", -62, 0, 40).K("onkol_L", -58, 0, 26).K("kol_R", -62, 0, -40).K("onkol_R", -58, 0, -26).K("parmak_L", 10, 0, 0).K("parmak_R", 10, 0, 0);
            if (!PozKomsu.Temas.TryGetValue(kim, out var tm)) return n;
            // temaslı kollar: her komşunun kendi karnına, beline, çenesine göre çözülmüş açılar
            void T(string poz, bool sol, string ne, float parmak = -8) { int[] a = tm[ne]; float m = sol ? 1 : -1; string e = sol ? "_L" : "_R"; var p = n[poz]; p.K("kol" + e, a[0], m * a[1], m * a[2]).K("onkol" + e, a[3], m * a[4], m * a[5]).K("el" + e, a[6], m * a[7], m * a[8]).K("parmak" + e, parmak, 0, 0); }
            T("kavusuk", true, "karin"); T("kavusuk", false, "karin"); T("bel", true, "bel", -14); T("bel", false, "bel", -14); T("yemin", true, "kalp", -4); T("hasta", true, "karin"); T("supheli", true, "karin"); T("supheli", false, "cene", -22); T("isaret", true, "bel", -14); T("utan", true, "karin"); T("utan", false, "karin"); T("gul", true, "karin"); T("gul", false, "karin");
            T("asker", false, "selam", 0); T("ahize", false, "ahize", -52); T("ahize", true, "bel", -14); T("durbun", true, "durbun", -46); T("durbun", false, "durbun", -46); T("parfum", true, "bel", -14);
            // karakterin kendi duruşu
            if (kim == "sukru") { n["bekle"].K("govde", -5, 0, 0).K("gogus", -3, 0, 0).K("kol_L", 0, 0, 30).K("kol_R", 0, 0, -30).K("onkol_L", -8, 0, 12).K("onkol_R", -8, 0, -12); n["kavusuk"].K("govde", -7, 0, 0); }
            else if (kim == "kaan") { n["bekle"].K("govde", 7, 0, 3).K("kafa", 4, 0, -6); n["omuz"].K("kafa", 4, 0, -15); }
            else if (kim == "necla") { n["bekle"].K("govde", 0, 5, 4).K("kafa", 0, -5, -6); n["selam"].K("kafa", 2, 0, -13); }
            else if (kim == "cevat") { n["bekle"].K("govde", 5, 0, 0).K("kafa", -4, 0, 0); }
            return n;
        }
    }
}
