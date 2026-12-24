using UnityEngine;
namespace SKM
{
    /// Dört ışık kanalının tek yönetmeni. Pişmiş mekân ve hareketli kukla aynı değerleri okur.
    [ExecuteAlways]
    public class Isik : MonoBehaviour
    {
        public static Isik I;
        public Material lambaCam, avizeCam, tvEkran, neon;
        [Range(0, 2)] public float lamba = 1, gun = 1, ev = 1, tv = 0;
        public Color gunRenk = new(.62f, .78f, 1f);
        public float kukLamba = 2.6f, kukGun = .62f, kukEv = 2.4f, kukTv = 1.0f;
        public float mekLamba = 2.3f, mekGun = 2.5f, mekEv = 3.6f, mekTv = 4f;
        float hLamba = 1, hGun = 1, hEv = 1, hTv, titre, macAn; Color tvR = Palet.TvMavi, evR = Palet.EvSicak; float tvOyna = 1; bool tvSurekli; [System.NonSerialized] public float disko, fener; float fenerY; Vector3 fenerH = new(0, 1, 0); public Vector3 fenerNe = new(0, 1, 0);
        public void DaireKoy(Daire d) { tvEkran = d.tvEkran; tvR = d.tvRenk; evR = d.evRenk; tvOyna = d.tvOyna; tvSurekli = d.tvSurekli; tvYer = d.tvYer; hTv = tvSurekli ? 1 : 0; } Vector3 tvYer = new(.6f, .95f, -4.1f);
        public bool elektrikVar = true; public float golgeGuc = .78f;
        static readonly int L = Shader.PropertyToID("_SkmLamba"), G = Shader.PropertyToID("_SkmGun"), E = Shader.PropertyToID("_SkmEv"), T = Shader.PropertyToID("_SkmTv"), LY = Shader.PropertyToID("_SkmLambaYer"), GY = Shader.PropertyToID("_SkmGunYon"), EY = Shader.PropertyToID("_SkmEvYer"), TY = Shader.PropertyToID("_SkmTvYer"), O = Shader.PropertyToID("_SkmOrtam"), Go = Shader.PropertyToID("_SkmGolge"), Guc = Shader.PropertyToID("_Guc"), Mac = Shader.PropertyToID("_Mac"), F = Shader.PropertyToID("_SkmFener");
        void OnEnable() { I = this; hLamba = lamba; hGun = gun; hEv = ev; hTv = tv; Yaz(); }
        public void Hedef(float l, float g, float e, float t, Color? gr = null) { hLamba = l; hGun = g; hEv = e; hTv = tvSurekli ? 1 : t; if (gr.HasValue) gunRenk = gr.Value; }
        public void TvAc(bool a) => hTv = a || tvSurekli ? 1 : 0;
        public void Aninda() { lamba = hLamba; gun = hGun; ev = hEv; tv = hTv; Yaz(); }
        public void Titre(float s) => titre = s;
        public void MacSinyali() => macAn = 1;
        void Update()
        {
            if (Application.isPlaying)
            {
                float d = Time.deltaTime; float k = 1 - Mathf.Exp(-d * 9);
                float l = elektrikVar ? hLamba : 0, e = elektrikVar ? hEv : 0, t = elektrikVar ? hTv : 0;
                if (titre > 0) { titre -= d; if (Mathf.PerlinNoise(Time.time * 23, 3) < .46f) l *= .12f; }
                lamba = Mathf.Lerp(lamba, l, elektrikVar ? 1 - Mathf.Exp(-d * 26) : 1 - Mathf.Exp(-d * 40)); gun = Mathf.Lerp(gun, elektrikVar ? hGun : hGun * .42f, 1 - Mathf.Exp(-d * (elektrikVar ? 4 : 9))); ev = Mathf.Lerp(ev, e, k); tv = Mathf.Lerp(tv, t, k); macAn = Mathf.MoveTowards(macAn, 0, d * .8f);
            }
            Yaz();
        }
        void Yaz()
        {
            float tt = Application.isPlaying ? Time.time : 0; float oy = .72f + .34f * Mathf.PerlinNoise(tt * 3.1f, .3f) + .22f * Mathf.PerlinNoise(tt * 11f, 7); float tf = tv * (Mathf.Lerp(1, oy, tvOyna) + macAn * 1.2f); Color tvK = tvR, evK = evR; if (disko > 0) { int v = Mathf.FloorToInt(tt * 2); Color dk = Color.HSVToRGB(v * .381f % 1, .82f, 1); float vur = 1 - (tt * 2 % 1) * .55f; tvK = Color.Lerp(tvR, dk, disko); evK = Color.Lerp(evR, Color.HSVToRGB((v * .381f + .45f) % 1, .75f, 1), disko * .85f); tf = Mathf.Lerp(tf, 2.1f * vur, disko); }
            Shader.SetGlobalVector(L, Palet.LambaSicak.linear * (mekLamba * lamba)); Shader.SetGlobalVector(G, gunRenk.linear * (mekGun * gun)); Shader.SetGlobalVector(E, evK.linear * (mekEv * ev * (1 - disko * .45f))); Shader.SetGlobalVector(T, tvK.linear * (mekTv * tf));
            Shader.SetGlobalVector(LY, new Vector4(.25f, 2.55f, 1.05f, kukLamba / mekLamba)); Vector3 g = new Vector3(-1.9f, 1.7f, 3.2f).normalized; Shader.SetGlobalVector(GY, new Vector4(g.x, g.y, g.z, kukGun / mekGun)); Shader.SetGlobalVector(EY, new Vector4(.25f, 2.2f, -1.3f, kukEv / mekEv)); Shader.SetGlobalVector(TY, new Vector4(tvYer.x, tvYer.y, tvYer.z, kukTv / mekTv));
            if (Application.isPlaying) { fenerY = Mathf.MoveTowards(fenerY, fener, Time.deltaTime * 5); fenerH = Vector3.Lerp(fenerH, fenerNe + new Vector3(Mathf.Sin(tt * 1.7f) * .06f, Mathf.Sin(tt * 2.3f) * .04f, 0), 1 - Mathf.Exp(-Time.deltaTime * 7)); } Shader.SetGlobalVector(F, new Vector4(fenerH.x, fenerH.y, fenerH.z, fenerY)); Shader.SetGlobalVector(O, Palet.OrtamDolgu * 1.0f); Shader.SetGlobalFloat(Go, golgeGuc * Mathf.Clamp01(lamba));
            if (lambaCam) lambaCam.SetFloat(Guc, lamba * 1.35f); if (avizeCam) avizeCam.SetFloat(Guc, ev * 1.25f); if (tvEkran) tvEkran.SetFloat(Guc, disko > 0 ? tf * .6f : tv * 1.15f); if (neon) neon.SetFloat(Guc, elektrikVar ? .55f + .25f * Mathf.Sin(tt * 2.2f) + (1 - Mathf.Clamp01(lamba)) * .9f : .05f);
        }
    }
}
