using UnityEngine;
#if UNITY_IOS && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif
namespace SKM
{
    /// Ayarlar ve ilerleme. Cihazda kalır, hiçbir yere gönderilmez.
    public static class Kayit
    {
        static float F(string k, float v) => PlayerPrefs.GetFloat(k, v); static int N(string k, int v) => PlayerPrefs.GetInt(k, v);
        static void Y(string k, float v) => PlayerPrefs.SetFloat(k, v); static void Y(string k, int v) { PlayerPrefs.SetInt(k, v); }
        public static float Muzik { get => F("muzik", .8f); set { Y("muzik", value); Ses.Muzik = value; } }
        public static float Efekt { get => F("efekt", .9f); set { Y("efekt", value); Ses.Efekt = value; } }
        public static float Komsu { get => F("komsu", .9f); set { Y("komsu", value); Ses.Komsu = value; } }
        public static bool Titresim { get => N("titresim", 1) == 1; set => Y("titresim", value ? 1 : 0); }
        public static bool Sarsinti { get => N("sarsinti", 1) == 1; set => Y("sarsinti", value ? 1 : 0); }
        public static bool Yavas { get => N("yavas", 0) == 1; set => Y("yavas", value ? 1 : 0); }
        public static int Gun { get => N("gun", 0); set => Y("gun", value); }
        public static int Para { get => N("para", 0); set => Y("para", value); }
        public static int Hatir { get => N("hatir", 3); set => Y("hatir", value); }
        public static int Ton(int i) => N("ton" + i, 0); public static void TonEkle(int i) => Y("ton" + i, Ton(i) + 1);
        public static bool Bitti { get => N("bitti", 0) == 1; set => Y("bitti", value ? 1 : 0); }
        public static int Rekor { get => N("rekor", 0); set => Y("rekor", value); }
        public static int Dedikodu { get => N("dedikodu", 0); set => Y("dedikodu", value); }
        public static bool Ogrendi { get => N("ogrendi", 0) == 1; set => Y("ogrendi", value ? 1 : 0); }
        public static void Uygula() { Ses.Muzik = Muzik; Ses.Efekt = Efekt; Ses.Komsu = Komsu; }
        public static void Yaz() => PlayerPrefs.Save();
        public static void YeniOyun() { Gun = 0; Para = 0; Hatir = 3; Cevat = false; for (int i = 0; i < 3; i++) Y("ton" + i, 0); foreach (var k in Komsular.Sira) Y("gonul_" + k, 2); Yaz(); }
        public static void HerSeyiSil() { YeniOyun(); foreach (var k in new[] { "bitti", "rekor", "dedikodu", "ogrendi", "kanit", "tanidik", "alet", "bahsis", "gunlukTarih", "gunlukSeri", "gorulen" }) PlayerPrefs.DeleteKey(k); Yaz(); }
        public static int Surum { get => N("surum", 0); set => Y("surum", value); }
        public static bool Cevat { get => N("cevat", 0) == 1; set => Y("cevat", value ? 1 : 0); }
        // gönül: her komşunun sana kaç bardak çay koyacağı (0-5); toplantıdaki oyu belirler
        public static int Gonul(string k) => N("gonul_" + k, 2); public static void GonulEkle(string k, int d, bool gecici) { if (!gecici && d != 0) Y("gonul_" + k, Mathf.Clamp(Gonul(k) + d, 0, 5)); }
        // kümeler: virgülle ayrılmış
        static bool Var(string k, string x) => ("," + PlayerPrefs.GetString(k, "") + ",").Contains("," + x + ","); static bool Kat(string k, string x) { if (Var(k, x)) return false; var s = PlayerPrefs.GetString(k, ""); PlayerPrefs.SetString(k, s == "" ? x : s + "," + x); return true; } static int Say(string k) { var s = PlayerPrefs.GetString(k, ""); return s == "" ? 0 : s.Split(',').Length; }
        public static bool KanitEkle(string x) => Kat("kanit", x); public static bool KanitVar(string x) => Var("kanit", x); public static int KanitSay => Say("kanit"); public static int KanitToplam { get { int t = 0; foreach (var k in Komsular.Hepsi.Values) t += k.ipucu.Count; return t; } }
        public static bool Tanit(string x) => Kat("tanidik", x); public static bool Tanidi(string x) => Var("tanidik", x);
        public static bool Alet(string x) => Var("alet", x); public static void AletAl(string x) => Kat("alet", x); public static int AletSay => Say("alet");
        public static int Bahsis { get => N("bahsis", 0); set => Y("bahsis", value); }
        public static int GorulenKanit { get => N("gorulen", 0); set => Y("gorulen", value); }
        public static int GunlukTarih { get => N("gunlukTarih", 0); set => Y("gunlukTarih", value); } public static int GunlukSeri { get => N("gunlukSeri", 0); set => Y("gunlukSeri", value); }
        public static int Bugun { get { var d = System.DateTime.Now; return d.Year * 10000 + d.Month * 100 + d.Day; } } public static int Dun { get { var d = System.DateTime.Now.AddDays(-1); return d.Year * 10000 + d.Month * 100 + d.Day; } }
    }
    public static class Titresim
    {
#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void SkmTitret(int tur);
#else
        static void SkmTitret(int tur) { }
#endif
        static void T(int t) { if (Kayit.Titresim) SkmTitret(t); }
        public static void Hafif() => T(0); public static void Orta() => T(1); public static void Agir() => T(2); public static void Basari() => T(3); public static void Hata() => T(4);
    }
}
