using System.Collections; using UnityEngine;
namespace SKM
{
    /// Bir kat: sahanlık, hol, kapı kanadı ve kendi ışık huyu. Resources/Daire altından tek tek yüklenir; aynı anda bellekte bir kat durur.
    public class Daire : MonoBehaviour
    {
        public string ad; public Transform kanat; public Material tvEkran; public Color tvRenk = Color.white, evRenk = Color.white; public bool tvSurekli; public float tvOyna = 1; public Vector3 tvYer; public Vector3 tvKutu;
        public static Daire I { get; private set; } public static Kukla Komsu { get; private set; } public static string KomsuAd { get; private set; }
        public static bool Hazir(string daire, string kukla) => I && I.ad == daire && KomsuAd == kukla;
        /// ekran kararıkken çağrılır
        public static IEnumerator Yukle(string daire, string kukla, Transform kok)
        {
            if (!I || I.ad != daire) { if (I) { Destroy(I.gameObject); I = null; yield return null; yield return Resources.UnloadUnusedAssets(); } var r = Resources.LoadAsync<GameObject>("Daire/Daire_" + daire); yield return r; if (!r.asset) { Debug.LogError("Daire yok: " + daire); yield break; } I = Instantiate((GameObject)r.asset, kok).GetComponent<Daire>(); Kapi.I.kanat = I.kanat; Isik.I.DaireKoy(I); }
            if (KomsuAd != kukla || !Komsu) { if (Komsu) Destroy(Komsu.gameObject); var r = Resources.LoadAsync<GameObject>("Daire/Kukla_" + kukla); yield return r; if (!r.asset) { Debug.LogError("Kukla yok: " + kukla); yield break; } var g = Instantiate((GameObject)r.asset, kok); KomsuAd = kukla; Komsu = g.GetComponent<Kukla>(); Komsu.Kur(); g.SetActive(false); }
        }
        public static void Sifirla() { I = null; Komsu = null; KomsuAd = null; }
    }
}
