using System; using System.Collections; using System.Collections.Generic; using System.Linq; using UnityEngine; using Random = UnityEngine.Random;
namespace SKM
{
    /// Kapı oyunları: her komşunun kendi numarası.
    public partial class Oyun
    {
        public Transform elDurbun, elParfum, elAhize; public ParticleSystem parfumSis, konfeti, kazanBuhar; float olayHiz = 1; bool pozKilit, teftis; float olaySure; int olayAsama, parolaVur; [NonSerialized] public int parolaK; public bool TeftisVar => teftis; float parolaAn; Coroutine olayAk;
        void EldeBagla() { void B(Transform t, string kemik, Vector3 yer, Vector3 aci) { if (!t) return; var k = nurten.GetComponentsInChildren<Transform>(true).FirstOrDefault(q => q.name == kemik); eldeAna[t] = (k, yer, aci); t.gameObject.SetActive(false); } B(elDurbun, "kafa", new Vector3(0, nurten.gozY, nurten.gozZ + .045f), Vector3.zero); B(elParfum, "el_R", new Vector3(0, -.075f, .03f), Vector3.zero); B(elAhize, "el_R", new Vector3(0, -.05f, .02f), Vector3.zero); }
        readonly Dictionary<Transform, (Transform k, Vector3 y, Vector3 a)> eldeAna = new();
        void Elde(Transform t, bool a) { if (!t) return; t.gameObject.SetActive(a); }
        /// elde tutulanlar kemiği izler; kukla değişince kaybolmasın diye çocuk yapılmaz
        void LateUpdate() { foreach (var (t, b) in eldeAna) if (t && t.gameObject.activeSelf && b.k) { var kq = nurten.KemikDonus(b.k.name); t.rotation = kq * Quaternion.Euler(b.a); t.position = b.k.position + kq * b.y; } }
        void OlayBasla(Olay o) { olayHiz = 1; olayAsama = 0; olaySure = 0; pozKilit = teftis = false; }
        public void OlayTemizle() { if (olayAk != null) { StopCoroutine(olayAk); olayAk = null; } olayHiz = 1; pozKilit = teftis = false; Elde(elDurbun, false); Elde(elParfum, false); Elde(elAhize, false); if (Bugu.I) Bugu.I.Kapat(); if (Vana.I) Vana.I.Kapat(); if (kazanBuhar) kazanBuhar.Stop(); if (nurten) nurten.don = 0; Isik.I.fener = 0; if (Isik.I.disko > 0) { Isik.I.disko = 0; Ses.I.MuzikCal(kim.muzik, .7f); } Ses.I.Dongu(null); }
        void OlayAdim(Olay o, float gecen, float d)
        {
            if (olayAsama == 0) { float ne = o switch { Olay.Parfum => .7f, Olay.Telefon => 2.2f, Olay.Teftis => 1.6f, Olay.Parti => .3f, Olay.Kalorifer => 1.1f, _ => 1e9f }; if (gecen > ne) { olayAsama = 1; olayAk = StartCoroutine(o switch { Olay.Parfum => Parfum(), Olay.Telefon => EvTelefonu(), Olay.Teftis => Teftis(), Olay.Parti => Parti(), _ => Kalorifer() }); } }
        }
        void LafKes() { if (laf != null) { StopCoroutine(laf); laf = null; } nurten.Sus(); Arayuz.I.BalonKapat(); }
        // ------------------------------------------------------------ Necla: parfüm perdesi
        IEnumerator Parfum()
        {
            pozKilit = true; LafKes(); nurten.PozGec("parfum", .2f); Elde(elParfum, true); yield return new WaitForSeconds(.32f); for (int i = 0; i < 2; i++) { Ses.Cal("parfum", .9f); if (parfumSis) parfumSis.Play(); Titresim.Orta(); nurten.PozGec("parfum", .1f, .5f); Bugu.I.Ac(new Color(1f, .74f, .82f), i == 0 ? .55f : .96f, .035f, true); yield return new WaitForSeconds(.42f); }
            Elde(elParfum, false); pozKilit = false; Laf("Pardon tatlım, elim kaydı!"); Arayuz.I.Ipucu("PARFÜM BULUTU! PARMAĞINLA SİL"); yield return new WaitForSeconds(3.2f); Arayuz.I.Ipucu(null); olayAk = null;
        }
        // ------------------------------------------------------------ Necla: telefon çalar, arkasını döner
        IEnumerator EvTelefonu()
        {
            LafKes(); Ses.Cal("ev_telefonu", .8f, .01f); yield return new WaitForSeconds(.6f); pozKilit = true; olayHiz = 0; nurten.PozGec("ahize", .25f); nurten.don = -128; yield return new WaitForSeconds(.28f); Elde(elAhize, true); Arayuz.I.Ipucu("ARKASI DÖNÜK! RAHAT RAHAT BAK"); string[] l = { "Alo? Ayol inanmazsın, yönetici kapıda!", "Dur dur, bunu Nurten'e de anlatayım." }; yield return Soyle(l[Random.Range(0, 2)], 1.1f); yield return new WaitForSeconds(.4f); Ses.Cal("ui_geri", .7f); Elde(elAhize, false); nurten.don = 0; Arayuz.I.BalonKapat(); Arayuz.I.Ipucu(null); nurten.PozGec("supheli", .2f); yield return new WaitForSeconds(.35f); pozKilit = false; olayHiz = 1.15f; olayAk = null;
        }
        // ------------------------------------------------------------ Albay: parola
        IEnumerator ParolaSor(Action<bool> sonuc)
        {
            bool ok = false; for (int de = 0; de < 2 && !ok; de++)
            {
                int k = parolaK = Random.Range(2, 5) + (sonsuz ? Mathf.Min(skor / 5, 2) : gun >= 5 ? 1 : 0); yield return Soyle(de == 0 ? "Dur! Parola!" : "Yanlış! Bir daha dinle!", .15f, de == 0 ? "kizgin" : null); Arayuz.I.Ipucu("DİNLE VE SAY"); yield return new WaitForSeconds(.45f); string tk = ""; for (int i = 0; i < k; i++) { tk += (i > 0 ? "  " : "") + "TAK"; Arayuz.I.Tak(tk, false); Ses.Rast("tiklat", 3, .95f, .02f); KameraRig.I.Sars(.32f); toz.Play(); Titresim.Hafif(); yield return new WaitForSeconds(Random.Range(.26f, .52f)); }
                yield return new WaitForSeconds(.35f); Arayuz.I.BalonKapat(); Arayuz.I.Tak(null, false); Arayuz.I.Ipucu("AYNI SAYIDA KAPIYA VUR"); parolaVur = 0; parolaAn = 0; durum = Durum.Parola; float bas = Time.time; int son = 0; while (true) { yield return null; if (parolaVur != son) { son = parolaVur; Arayuz.I.Tak(string.Join("  ", Enumerable.Repeat("TAK", son)), true); } if (son > 0 && Time.time - parolaAn > 1.15f) break; if (son == 0 && Time.time - bas > 6) break; if (son > k + 2) break; }
                durum = Durum.Bekle; ok = parolaVur == k; Arayuz.I.Tak(null, false); Arayuz.I.Ipucu(null); if (ok) { Ses.Cal("nazar_catla", .6f); Titresim.Basari(); Arayuz.I.Seri("PAROLA DOĞRU"); yield return Soyle("Parola doğru! Geç!", .3f, "selam"); } else { Ses.Cal("yanlis", .8f); Titresim.Hata(); if (de == 1) yield return Soyle("Şüpheli şahıs! Zincir kalacak!", .35f, "kizgin"); }
            }
            Arayuz.I.BalonKapat(); sonuc(ok);
        }
        // ------------------------------------------------------------ Albay: teftiş, dürbün gözdeyken kıpırdama
        IEnumerator Teftis()
        {
            while (true)
            {
                LafKes(); Ses.Cal("duduk", .75f, .02f); Titresim.Orta(); pozKilit = true; nurten.yer = kapi.acik > .84f ? On : Geri; nurten.PozGec("durbun", .22f); Arayuz.I.Ipucu("TEFTİŞ! KIPIRDAMA"); yield return new WaitForSeconds(.55f); teftis = true; olayHiz = 0; Elde(elDurbun, true); Arayuz.I.Teftis(true); for (int i = 0; i < 4; i++) { nurten.bakis = new Vector2(i % 2 == 0 ? .7f : -.7f, -.2f); yield return new WaitForSeconds(Random.Range(.38f, .55f)); }
                teftis = false; olayHiz = 1.1f; Elde(elDurbun, false); Arayuz.I.Teftis(false); nurten.bakis = Vector2.zero; Arayuz.I.Ipucu("ŞİMDİ ARA!"); Ses.Cal("ui_geri", .5f); nurten.PozGec("kavusuk", .25f); pozKilit = false; yield return new WaitForSeconds(1.1f); Arayuz.I.Ipucu(null); yield return new WaitForSeconds(Random.Range(1.9f, 2.9f));
            }
        }
        // ------------------------------------------------------------ Kaan: parti, eşyalar vuruşta yer değiştirir
        IEnumerator Parti()
        {
            LafKes(); Ses.I.MuzikCal("muzik_parti", 1.1f); Isik.I.disko = 1; pozKilit = true; nurten.PozGec("dans", .2f); Arayuz.I.Ipucu("PARTİ BAŞLADI! KANIT YER DEĞİŞTİRİYOR"); float bir = 0; int vur = 0;
            while (true)
            {
                yield return null; bir += Time.deltaTime; if (bir < .5f) continue; bir -= .5f; vur++; nurten.PozGec(vur % 2 == 0 ? "dans" : "dans2", .16f, .5f); nurten.yer = (kapi.acik > .84f ? On : Geri) + new Vector3(vur % 2 == 0 ? .05f : -.05f, 0, 0); KameraRig.I.Sars(.22f); foreach (var id in sahnede) if (Yerler.ContainsKey(id)) n[id].Zipla(); if (vur == 5) Arayuz.I.Ipucu(null);
                if (vur % 4 == 0) YerDegis();
            }
        }
        void YerDegis()
        {
            var l = sahnede.Where(id => Yerler.ContainsKey(id) && !n[id].kapiArkasi).ToList(); if (l.Count < 1) return; Ses.Rast("kagit", 3, .7f); var yr = new List<char> { 'L', 'R' }; foreach (var id in l) { var x = n[id]; char su = x.transform.localPosition.x > 0 ? 'L' : 'R'; char ye = l.Count == 1 ? (su == 'L' ? 'R' : 'L') : su == 'L' ? 'R' : 'L'; var y = Yerler[id].FirstOrDefault(q => q.s == ye); Vector3 p = y != null ? y.p : new Vector3(ye == 'L' ? .68f : -.62f, 0, .52f + .1f * l.IndexOf(id)); StartCoroutine(Atla(x, p, y?.a ?? 0, y?.o ?? x.transform.localScale.x)); }
        }
        IEnumerator Atla(Nesne x, Vector3 h, float a, float o) { Vector3 b = x.transform.localPosition; float t = 0; Quaternion q = x.transform.localRotation; while (t < 1) { t = Mathf.Min(1, t + Time.deltaTime / .34f); float k = Mathf.Floor(t * 5) / 5; if (t >= 1) k = 1; x.transform.localPosition = Vector3.Lerp(b, h, k) + Vector3.up * Mathf.Sin(k * Mathf.PI) * .55f; x.transform.localRotation = Quaternion.Slerp(q, Quaternion.Euler(0, a, 0), k) * Quaternion.Euler(0, 360 * k, 0); yield return null; } x.transform.localScale = Vector3.one * o; x.OlcekKoy(); x.Zipla(); }
        // ------------------------------------------------------------ Rıza: kalorifer patlar, vanayı çevir
        IEnumerator Kalorifer()
        {
            LafKes(); Ses.Cal("buhar_fis", 1); Titresim.Agir(); KameraRig.I.Sars(1); if (kazanBuhar) kazanBuhar.Play(); nurten.PozGec("panik", .15f); pozKilit = true; olayHiz = .5f; Bugu.I.Ac(new Color(.93f, .92f, .88f), .97f, .5f, false); Ses.I.Dongu("buhar", .5f); Arayuz.I.Ipucu(null); Laf("Kazan attı yöneticim! Vanayı çevir!"); bool ok = false; Vana.I.Ac(() => ok = true, x => Bugu.I.Tavan(Mathf.Lerp(.97f, .25f, x))); while (!ok) yield return null;
            Ses.I.Dongu(null); Ses.Cal("buhar_fis", .5f); if (kazanBuhar) kazanBuhar.Stop(); Bugu.I.Kapat(); pozKilit = false; olayHiz = 1; Titresim.Basari(); Laf("Usta eli yöneticim, usta eli!"); olayAk = null;
        }
        // ------------------------------------------------------------ final: Cevat Bey
        IEnumerator FinalOyna(Tur t)
        {
            var riza = Komsular.Hepsi["riza"]; bool bitti = false; yield return KatGec("riza", true); Isik.I.Hedef(.55f, .42f, 1.1f, 0, Palet.GeceGun); Ses.I.MuzikCal("muzik_cevat", .45f); Sahne(new[] { "tabak" }); KameraRig.I.Oyun_(); Arayuz.I.HudGoster(true); Arayuz.I.HudYenile();
            durum = Durum.Zil; basildi = false; Arayuz.I.Ipucu("İÇERİDEN BAVUL SESİ GELİYOR. KAPIYI ÇAL"); while (!basildi) yield return null; Arayuz.I.Ipucu(null); durum = Durum.Konusma; yield return new WaitForSeconds(.8f); nurten.gameObject.SetActive(true); nurten.PozGec("panik", .01f); nurten.yer = Geri; Ses.Cal("kilit", .8f); yield return new WaitForSeconds(.3f); Ses.Cal("gicirti", .7f); kapi.Hedef(1, 2.4f); yield return new WaitForSeconds(.8f); nurten.yer = On; yield return Soyle("Yöneticim! Burada kimse yok. Hele Cevat Bey hiç yok!", .7f); nurten.PozGec("yakalandi", .15f); Ses.Cal("matkap", .15f); yield return Soyle("...", .2f, "ay"); Ses.Cal("tiklat_2", .8f); nurten.PozGec("utan", .3f); yield return Soyle("Cevat Abi, çık. Çayın da soğudu zaten.", .8f); Arayuz.I.BalonKapat(); nurten.yer = new Vector3(-.5f, 0, -1.3f); yield return new WaitForSeconds(.5f);
            yield return Arayuz.I.Karart(true, .16f); yield return Daire.Yukle("riza", "cevat", apartman); kim = Komsular.Hepsi["cevat"]; KatBagla(); Kayit.Tanit("cevat"); Sahne(new[] { "plaj" }); nurten.gameObject.SetActive(true); nurten.yer = new Vector3(.30f, 0, -1.4f); nurten.PozGec("selam", .01f); Ses.I.MuzikSeviye(1); Isik.I.TvAc(false); Arayuz.I.StartCoroutine(Arayuz.I.Karart(false, .2f)); yield return new WaitForSeconds(.35f); nurten.yer = On; Ses.I.Tepki("selam"); yield return Arayuz.I.KomsuKart(kim, true, false);
            string[] asama = { "plaj", "kurek", "canta" }; float[] su = { t.sure, t.sure * .82f, t.sure * .72f }; string[] yem = { "sezlong", "okey", "tabak" }; int a = 0;
            while (a < 3)
            {
                string h = asama[a]; Sahne(new[] { h, yem[a] }); ayakKullanildi = false; var ip = kim.ipucu[h]; durum = Durum.Konusma; kapi.Hedef(1, 3); nurten.gameObject.SetActive(true); nurten.yer = On; nurten.PozGec(ip.poz, .25f); yield return Soyle(ip.bahane[a % 3]); Arayuz.I.Ipucu("YÜZLEŞME " + (a + 1) + "/3: KANITI GÖSTER"); bool ok = false; yield return Ara(new List<string> { h }, 1, su[a] * (Kayit.Yavas ? 1.7f : 1), a == 1 ? Olay.Kalorifer : a == 2 ? Olay.Parti : Olay.Yok, false, x => ok = x);
                if (ok) { a++; seri++; kapi.Hedef(1, 4); nurten.yer = On; Kayit.KanitEkle("cevat/" + h); Titresim.Agir(); Ses.Cal("yakaladin", 1, .01f); Arayuz.I.Flas(Color.white, .6f, .3f); n[h].Vurgula(0, 1); n[h].Zipla(); nurten.PozGec("yakalandi", .1f, .3f); Ses.I.Tepki("sasir"); KameraRig.I.Odak(n[h].Merkez, .4f, 42, 12); yield return Arayuz.I.Damga("muhur_yakala", 330, .5f, ip.ad); KameraRig.I.Oyun_(); Arayuz.I.Ipucu(ip.soru); nurten.PozGec(a == 3 ? "teslim" : "panik", .2f); yield return Soyle(ip.itiraf); yield return Oku(ip.itiraf); Arayuz.I.Ipucu(null); }
                else { hatir--; Arayuz.I.HudYenile(); kapi.Hedef(0, 9); Ses.Cal("kapi_carp", 1); KameraRig.I.Sars(1); toz.Play(); nurten.gameObject.SetActive(false); if (hatir <= 0) { bitti = true; yield return Arayuz.I.Damga("muhur_kacti", 200, 1.3f, Sec(kim.duvar)); break; } yield return new WaitForSeconds(.6f); Arayuz.I.Seri("BİR ÇAY DÖKTÜN"); yield return new WaitForSeconds(.9f); Ses.Cal("gicirti", .7f); }
            }
            sonuc_ = !bitti; if (bitti) { satirlar.Add(new Arayuz.Satir { ne = t.konu, tutar = 0, odendi = false }); Kayit.Cevat = false; yield break; }
            // son söz: ton hem parayı hem gönülleri belirler
            KameraRig.I.Odak(new Vector3(0, 1.0f, -.2f), .36f, 52, 5); int ton = 0; yield return Arayuz.I.TonSec("Mokasenlerine bakıyor. Son sözünü söyle.", Enumerable.Range(0, 3).Select(i => Sec(kim.ton[i])).ToArray(), s => ton = s); Kayit.TonEkle(ton); bool iyi = ton == (Kayit.Gonul("riza") >= Senaryo.GonulEsik ? 0 : 1); string cv = Sec((iyi ? kim.iyi : kim.kotu)[ton]); nurten.PozGec(iyi ? "utan" : "omuz", .25f); yield return Soyle(cv); yield return Oku(cv); Arayuz.I.BalonKapat(); int tutar = iyi ? t.borc : Mathf.RoundToInt(t.borc * .75f / 50) * 50; Ses.Cal("para_yagmuru", .9f, 0); if (konfeti) konfeti.Play(); nurten.PozGec("teslim", .25f); yield return new WaitForSeconds(.9f);
            Kayit.Cevat = true; yield return Arayuz.I.Zarf(tutar, iyi, null, "KAYIP KASA BULUNDU"); para += tutar; satirlar.Add(new Arayuz.Satir { ne = t.konu, tutar = tutar, odendi = true }); Arayuz.I.StartCoroutine(Arayuz.I.ParaSay()); KameraRig.I.Oyun_(); nurten.PozGec("elsalla", .25f); Ses.I.Tepki("selam"); yield return new WaitForSeconds(1.1f); kapi.Hedef(0, 3.2f); yield return new WaitForSeconds(.6f); Ses.Cal("kapi_carp", .5f); nurten.gameObject.SetActive(false); durum = Durum.Bekle;
        }
    }
}
