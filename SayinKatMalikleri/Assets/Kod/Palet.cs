using UnityEngine;
namespace SKM
{
    /// Tek renk kaynağı. Blender tarafındaki kit.py ile aynı değerler.
    public static class Palet
    {
        static Color H(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        public static readonly Color Krem = H("EADFC8"), Mint = H("86A48C"), Ceviz = H("4A2A1A"), Bordo = H("A23B3F"), Golge = H("2A2430"), Amber = H("F2A93B"), Murekkep = H("2B2422"), Lacivert = H("23508C"), Yesil = H("3F7A58"), Kagit = H("F4EAD2");
        public static readonly Color LambaSicak = new(1f, .80f, .52f), GunSerin = new(.62f, .78f, 1f), EvSicak = new(1f, .70f, .40f), TvMavi = new(.45f, .68f, 1f), OrtamDolgu = new(.030f, .034f, .046f), AksamGun = new(1f, .64f, .44f), GeceGun = new(.26f, .36f, .72f);
    }
}
