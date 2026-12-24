using System.Collections.Generic;
using UnityEngine;
namespace SKM
{
    /// Kazanç katmanı: müzik / efekt / komşu sesi ayrı ayarlanır. Her efekt hafif perde ve şiddet sapmasıyla çalar.
    public class Ses : MonoBehaviour
    {
        public static Ses I; public AudioClip[] klipler; readonly Dictionary<string, AudioClip> d = new(); readonly List<AudioSource> havuz = new(); int sira; AudioSource muzik, ortam, tv, vizilti, ozel; string muzikAd; float muzikHedef = 1, kis = 1, tvHedef, tvAcik; AudioLowPassFilter tvSuz; float heceSon; public string konusan = "nurten"; int sonHece = -1; AudioSource sesci;
        public static float Muzik = 1, Efekt = 1, Komsu = 1;
        void Awake()
        {
            I = this; foreach (var c in klipler) if (c) d[c.name] = c; for (int i = 0; i < 14; i++) havuz.Add(Kaynak(false)); muzik = Kaynak(true); ortam = Kaynak(true); vizilti = Kaynak(true); sesci = Kaynak(false); ozel = Kaynak(true);
            var g = new GameObject("TvSes"); g.transform.SetParent(transform); tv = g.AddComponent<AudioSource>(); tv.loop = true; tv.playOnAwake = false; tvSuz = g.AddComponent<AudioLowPassFilter>(); tv.clip = d["tv_mac"]; tv.volume = 0; tv.Play();
            ortam.clip = d["ortam_sahanlik"]; ortam.Play(); vizilti.clip = d["lamba_vizilti"]; vizilti.Play();
        }
        AudioSource Kaynak(bool l) { var s = gameObject.AddComponent<AudioSource>(); s.playOnAwake = false; s.loop = l; s.spatialBlend = 0; return s; }
        public static void Cal(string ad, float v = 1, float sapma = .05f, float pan = 0, float gecikme = 0) { if (I) I.C(ad, v, sapma, pan, gecikme); }
        void C(string ad, float v, float sapma, float pan, float gec) { if (!d.TryGetValue(ad, out var c)) { Debug.LogWarning("Ses yok: " + ad); return; } var s = havuz[sira = (sira + 1) % havuz.Count]; s.clip = c; s.pitch = 1 + Random.Range(-sapma, sapma); s.panStereo = pan; s.volume = v * Efekt * Random.Range(.92f, 1f); if (gec > 0) s.PlayDelayed(gec); else s.Play(); }
        public static void Rast(string kok, int adet, float v = 1, float sapma = .05f) => Cal(kok + "_" + Random.Range(0, adet), v, sapma);
        /// her komşu kendi çalgısıyla konuşur (Nurten klarnet, Necla kemençe, Albay fagot, Kaan mızıka, Rıza tuba, Cevat saksofon): cümledeki yere göre perde
        public float Hece(float perde) { int i; do i = Random.Range(0, 16); while (i == sonHece); sonHece = i; var c = d[konusan + "_hece_" + i.ToString("00")]; sesci.pitch = perde * Random.Range(.97f, 1.03f); sesci.PlayOneShot(c, .68f * Komsu); return c.length; }
        public void Tepki(string ad, float v = 1) { if (d.TryGetValue(konusan + "_" + ad, out var c)) { sesci.Stop(); sesci.pitch = Random.Range(.98f, 1.02f); sesci.PlayOneShot(c, v * .82f * Komsu); } }
        public void MuzikCal(string ad, float h = 1) { muzikHedef = h; if (muzikAd == ad) return; muzikAd = ad; if (ad == null) { muzik.Stop(); return; } muzik.clip = d[ad]; muzik.volume = 0; muzik.Play(); }
        public void MuzikSeviye(float h) => muzikHedef = h; public void Kis(float k) => kis = k; public void Tv(bool a) { tvAcik = a ? 1 : 0; if (!a) return; var c = d[konusan == "sukru" ? "muzik_necla" : "tv_mac"]; if (tv.clip != c) { tv.clip = c; tv.time = 0; tv.Play(); } }
        float ozelV; public void Dongu(string ad, float v = 0) { if (ad == null) { ozelV = 0; return; } ozel.clip = d[ad]; ozelV = v; ozel.volume = 0; ozel.Play(); }
        void Update()
        {
            float u = Time.unscaledDeltaTime; muzik.volume = Mathf.MoveTowards(muzik.volume, .50f * Muzik * muzikHedef * kis, u * .6f); ozel.volume = Mathf.MoveTowards(ozel.volume, ozelV * Efekt * kis, u * 2.5f); if (ozelV == 0 && ozel.volume <= 0 && ozel.isPlaying) ozel.Stop(); ortam.volume = Mathf.MoveTowards(ortam.volume, .55f * Efekt * kis, u); vizilti.volume = Isik.I ? .30f * Efekt * Mathf.Clamp01(Isik.I.lamba) * kis : 0;
            float ac = Kapi.I ? Kapi.I.acik : 0; bool el = !Isik.I || Isik.I.elektrikVar; tvHedef = tvAcik * (el ? 1 : 0) * Mathf.Lerp(.35f, .8f, ac) * Efekt * kis; tv.volume = Mathf.MoveTowards(tv.volume, tvHedef, u * 2); tvSuz.cutoffFrequency = Mathf.Lerp(420, 4200, ac * ac);
        }
        void OnApplicationPause(bool p) => AudioListener.pause = p;
    }
}
