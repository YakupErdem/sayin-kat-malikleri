using System; using System.Collections; using System.Collections.Generic; using System.Linq; using UnityEngine; using Random = UnityEngine.Random;
namespace SKM
{
    /// Üç oyun biçimi: yedi günlük hikâye, bitmeyen "kapı kapı", her gün değişen "günün kapısı".
    public partial class Oyun
    {
        void GunIsigi(int g) { Isik.I.elektrikVar = true; if (g == 0) Isik.I.Hedef(.92f, 1.0f, .95f, 0, Palet.GunSerin); else if (g == 1) Isik.I.Hedef(1, .72f, 1, 0, Palet.AksamGun); else Isik.I.Hedef(1.02f, .42f, 1.1f, 0, Palet.GeceGun); }
        // ------------------------------------------------------------ kat değiştir: karart, yükle, asansör tabelası
        IEnumerator KatGec(string id, bool sessizce)
        {
            var k = Komsular.Hepsi[id]; if (Daire.Hazir(k.daire, id)) { kim = k; KatBagla(); yield break; }
            durum = Durum.Bekle; Arayuz.I.Ipucu(null); KapiKapat(); yield return Arayuz.I.Karart(true, .2f); bool yeni = (gunluk ? !Kayit.Tanidi(id) : Kayit.Tanit(id)) && !sessizce && id != "nurten"; Coroutine kart = null; if (!sessizce) { Ses.Cal(k.kat == "BODRUM" || Random.value < .3f ? "merdiven" : "asansor", .8f, .02f); kart = Arayuz.I.StartCoroutine(Arayuz.I.KomsuKart(k, yeni, true)); }
            Sahne(Array.Empty<string>()); float t0 = Time.unscaledTime; yield return Daire.Yukle(k.daire, id, apartman); kim = k; KatBagla(); kapi.Aninda(0); Ses.I.MuzikCal(k.muzik, .6f); Isik.I.TvAc(false); Isik.I.Aninda(); KameraRig.I.Oyun_(true); if (kart != null) yield return kart; else yield return Hareket.Bekle(Mathf.Max(0, .3f - (Time.unscaledTime - t0))); yield return null; Arayuz.I.StartCoroutine(Arayuz.I.Karart(false, .3f)); yield return new WaitForSeconds(.2f);
        }
#if UNITY_EDITOR
        /// yalnız editörde: bir katı istenen eşya, poz ve kapı açıklığıyla dondurup bakmak için
        public IEnumerator DenemeKat(string id, string[] ids, string poz, float ac, bool arayuzsuz) { Arayuz.I.GetComponent<Canvas>().enabled = !arayuzsuz; yield return KatGec(id, true); GunIsigi(0); Sahne(ids); Isik.I.Aninda(); nurten.gameObject.SetActive(ac > .05f); nurten.PozGec(poz, .05f, 0); nurten.yer = On; kapi.Aninda(ac); EldeGoster(poz); durum = Durum.Bekle; }
        void EldeGoster(string poz) { Elde(elDurbun, poz == "durbun"); Elde(elParfum, poz == "parfum"); Elde(elAhize, poz == "ahize"); }
#endif
        // ------------------------------------------------------------ hikâye
        IEnumerator Hikaye()
        {
            KapiKapat(); for (; gun < Senaryo.GunSay; gun++)
            {
                var g = Senaryo.Gunler[gun]; Ses.I.MuzikCal(Komsular.Hepsi[g.tur[0].kim].muzik, .5f); durum = Durum.Bekle; yield return new WaitForSeconds(.35f); yield return Arayuz.I.Telefon("ESEN APARTMANI", g.once, gun == 0 ? "PEKİ..." : "ÇIKIYORUM"); if (gun > 0) hatir = Mathf.Max(hatir, 2); if (Kayit.Alet("termos") && hatir < 5) { hatir++; }
                satirlar.Clear(); turNo = 0; turSay = g.tur.Length; GunIsigi(g.isik); KameraRig.I.Oyun_(); yield return Arayuz.I.GunKart(g.ad, gun == 0 ? g.alt + UI.Tl(Senaryo.Hedef) : g.alt); Arayuz.I.HudGoster(true);
                foreach (var t in g.tur) { GunIsigi(g.isik); if (t.olay == Olay.Final) yield return FinalOyna(t); else { yield return KatGec(t.kim, false); yield return TurOyna(t); } turNo++; if (turNo < turSay && turNo % 2 == 1 && g.tur[turNo].olay != Olay.Final) { Arayuz.I.Bildirim(Senaryo.Ara[Random.Range(0, Senaryo.Ara.Length)]); yield return new WaitForSeconds(1.0f); } }
                Arayuz.I.HudGoster(false); int od = satirlar.Count(s => s.odendi); string ek = od == satirlar.Count ? "Tek kapı bile yüzüne kapanmadı. " : od == 0 ? "Bugün sadece paspasla konuştun. " : ""; bool son = gun == Senaryo.GunSay - 1; if (od == satirlar.Count) { Kayit.Bahsis += 50; ek += "(+50 ₺ bahşiş) "; }
                yield return Arayuz.I.Defter("GÜN " + (gun + 1) + " HESABI", satirlar, "Kasada " + UI.Tl(para) + " / " + UI.Tl(Senaryo.Hedef), ek + g.not, son ? "TOPLANTIYA" : "TAMAM"); Kayit.Gun = gun + 1; Kayit.Para = para; Kayit.Hatir = hatir; Kayit.Yaz(); if (!son) yield return Arayuz.I.Dolap("ERTESİ GÜN");
            }
            // ay sonu
            bool[] oy = Senaryo.Oylar.Select(o => o.id == "riza" ? para >= Senaryo.Hedef : Kayit.Gonul(o.id) >= Senaryo.GonulEsik).ToArray(); int evet = oy.Count(x => x); bool k = false; yield return Arayuz.I.Toplanti(oy, x => k = x); int sonu = !k ? 0 : evet == oy.Length && Kayit.Cevat ? 2 : 1; Kayit.Bitti = true; Kayit.Gun = Senaryo.GunSay; Kayit.Yaz(); if (sonu == 2 && konfeti) konfeti.Play(); if (sonu > 0) Ses.Cal("alkis_0", .8f, 0);
            yield return Arayuz.I.Telefon("ESEN APARTMANI", Senaryo.Sonlar[sonu], "SON"); int[] tn = { Kayit.Ton(0), Kayit.Ton(1), Kayit.Ton(2) }; int bt = Array.IndexOf(tn, tn.Max()); string un = sonu == 0 ? "ESKİ YÖNETİCİ" : sonu == 2 ? "ÖMÜR BOYU YÖNETİCİ" : new[] { "TATLI DİLLİ YÖNETİCİ", "KULAĞI DELİK YÖNETİCİ", "TUTANAK CANAVARI" }[bt];
            yield return Arayuz.I.Unvan(un, new[] { ("KASADA", UI.Tl(para)), ("OYLAR", evet + " / " + oy.Length), ("KANITLAR", Kayit.KanitSay + " / " + Kayit.KanitToplam), ("CEVAT BEY", Kayit.Cevat ? "YAKALANDI" : "KAYIP") }, sonu); yield return MenuGec();
        }
        // ------------------------------------------------------------ rastgele tur: komşunun kendi yalanlarından
        Tur RastTur(Komsu k, float zor, System.Random r, string haric)
        {
            var hep = k.ipucu.Keys.Where(x => x != haric).ToList(); string h = hep[r.Next(hep.Count)]; var ip = k.ipucu[h]; bool icte = h is "borek" or "altin" or "kuafor"; var yem = k.ipucu.Keys.Where(x => x != h && x != "tv" && x != "altin" && !ip.dogru.Contains(x)).OrderBy(_ => r.Next()).Take(Mathf.Min(1 + (int)(zor / 2), 3)).ToArray();
            var ol = zor < 1.5f ? Olay.Yok : k.olaylar[r.Next(k.olaylar.Length)]; if (zor < 6 && r.NextDouble() < .28) ol = Olay.Yok; if (ol == Olay.Zincir && icte) ol = Olay.Yok; if (ol == Olay.Derbi && h != "tv") ol = Olay.Elektrik; if (h == "tv" && k.id == "nurten") ol = Olay.Derbi; string iki = null;
            if (zor > 6 && r.NextDouble() < .22) { iki = hep.Where(x => x != h && x != "altin" && Yerler.TryGetValue(x, out var a) && Yerler.TryGetValue(h, out var b) && a.Any(p => b.All(q => q.s != p.s) || a.Length > 1)).OrderBy(_ => r.Next()).FirstOrDefault(); if (iki != null && Yerler.ContainsKey(h)) { ol = Olay.CiftYalan; yem = yem.Where(x => x != iki).Take(1).ToArray(); } else iki = null; }
            return new Tur { kim = k.id, ipucu = h, yem = yem, olay = ol, ikinci = iki, bahane = r.Next(3), huy = (Huy)r.Next(3), sure = Mathf.Max(8.5f, 16 - zor * .5f) + (ol is Olay.Parfum or Olay.Kalorifer or Olay.Teftis or Olay.CiftYalan ? 2.5f : 0), borc = 300 + (int)zor * 50 };
        }
        // ------------------------------------------------------------ sonsuz: kapı kapı
        IEnumerator Sonsuz()
        {
            KapiKapat(); durum = Durum.Bekle; if (Kayit.Alet("termos")) hatir = 4; KameraRig.I.Oyun_(); yield return Arayuz.I.GunKart("KAPI KAPI", hatir + " çayın var. Her kapanan kapı birini soğutur."); Arayuz.I.HudGoster(true); var r = new System.Random(); string onceKim = null, onceIp = null; int kal = 0; var tanidik = Komsular.Sira.Where(x => x != "cevat" && (x is "nurten" or "necla" || Kayit.Tanidi(x))).ToArray();
            while (hatir > 0)
            {
                GunIsigi(skor / 3 % 3); if (kal-- <= 0) { string y; do y = tanidik[r.Next(tanidik.Length)]; while (y == onceKim); onceKim = y; kal = r.Next(1, 3); } yield return KatGec(onceKim, false); GunIsigi(skor / 3 % 3); var t = RastTur(kim, skor, r, onceIp); onceIp = t.ipucu; t.konu = "KAPI " + (skor + 1); yield return TurOyna(t); if (sonuc_) skor++; else hatir--; Arayuz.I.HudYenile();
                if (sonuc_ && skor % 5 == 0) { int b = 40 + skor * 4; Kayit.Bahsis += b; Ses.Cal("para_yagmuru", .8f, 0); if (konfeti) konfeti.Play(); Arayuz.I.Seri(skor + " KAPI!  +" + b + " ₺ BAHŞİŞ"); if (hatir < 5 && skor % 10 == 0) { hatir++; Arayuz.I.HudYenile(); } yield return new WaitForSeconds(1.3f); }
            }
            Arayuz.I.HudGoster(false); bool rek = skor > Kayit.Rekor; if (rek) Kayit.Rekor = skor; Kayit.Yaz(); Ses.I.MuzikSeviye(0); Ses.Cal(rek ? "jenerik_zafer" : "jenerik_kayip", .9f, 0); yield return Arayuz.I.Defter("KAPI KAPI", new List<Arayuz.Satir> { new() { ne = skor + " KAPI AÇILDI", tutar = para, odendi = skor > 0 } }, rek ? "YENİ REKOR!" : "Rekor " + Kayit.Rekor, tanidik.Length < 5 ? "Çaylar soğudu. Hikâyede tanıştığın her komşu buraya da gelir." : "Çaylar soğudu. Nurten Teyze yenisini demliyor.", "ANA MENÜ"); Ses.I.MuzikSeviye(1); yield return MenuGec();
        }
        // ------------------------------------------------------------ günün kapısı: herkese aynı üç kapı, tek hak
        public void GunlukBasla() { sonsuz = false; gunluk = true; para = 0; hatir = 1; seri = 0; skor = 0; sonTon = -1; gun = 0; Yeni(Gunluk()); }
        IEnumerator Gunluk()
        {
            int bugun = Kayit.Bugun; KapiKapat(); durum = Durum.Bekle; KameraRig.I.Oyun_(); Kayit.GunlukSeri = Kayit.GunlukTarih == Kayit.Dun ? Kayit.GunlukSeri : 0; Kayit.GunlukTarih = bugun; Kayit.Yaz(); yield return Arayuz.I.GunKart("GÜNÜN KAPISI", "Üç kapı, tek bardak çay. Bugün herkese aynı."); Arayuz.I.HudGoster(true); var r = new System.Random(bugun); var kl = Komsular.Sira.Where(x => x != "cevat").OrderBy(_ => r.Next()).Take(3).ToArray(); satirlar.Clear(); int isik = r.Next(3); bool ok = true;
            turSay = 3; for (int i = 0; i < 3 && ok; i++) { turNo = i; GunIsigi(isik); yield return KatGec(kl[i], false); GunIsigi(isik); var t = RastTur(kim, 3 + i * 2.5f, r, null); t.konu = (i + 1) + ". KAPI"; yield return TurOyna(t); ok = sonuc_; if (ok) skor++; }
            Arayuz.I.HudGoster(false); int od = 0; if (ok) { Kayit.GunlukSeri++; od = 80 + 20 * Mathf.Min(Kayit.GunlukSeri, 7); Kayit.Bahsis += od; if (konfeti) konfeti.Play(); } else Kayit.GunlukSeri = 0; Kayit.Yaz(); Ses.I.MuzikSeviye(0); Ses.Cal(ok ? "jenerik_zafer" : "jenerik_kayip", .9f, 0);
            yield return Arayuz.I.Defter("GÜNÜN KAPISI", satirlar, ok ? Kayit.GunlukSeri + ". GÜN ÜST ÜSTE!" : "Seri bozuldu", ok ? "+" + od + " ₺ bahşiş. Yarın yeni kapılar var." : "Yarın yeni kapılar, yeni bir bardak çay.", "ANA MENÜ"); Ses.I.MuzikSeviye(1); yield return MenuGec();
        }
    }
}
