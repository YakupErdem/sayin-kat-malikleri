using System.Collections.Generic;
namespace SKM
{
    public enum Olay { Yok, Elektrik, Zincir, Derbi, Matkap, Kedi, CiftYalan, Firtina, Parfum, Telefon, Parola, Teftis, Parti, Kalorifer, Final }
    public enum Huy { Utangac, Inatci, Kurnaz }
    public class Tur { public string kim = "nurten", ipucu; public string[] yem = new string[0]; public Olay olay; public float sure; public int borc; public string konu; public Huy huy; public string ikinci; public int bahane; }
    public struct Mesaj { public string kim, ne; public bool ben; public Mesaj(string k, string n, bool b = false) { kim = k; ne = n; ben = b; } }
    public class Gun { public string ad, alt, not; public int isik; public Tur[] tur; public Mesaj[] once; }

    /// Yedi gün, bir kayıp kasa, bir bodrum.
    public static class Senaryo
    {
        static Tur T(string kim, string ip, string yem, float sure, int borc, string konu, Huy h, Olay o = Olay.Yok, int bahane = 0, string ikinci = null) => new() { kim = kim, ipucu = ip, yem = yem == "" ? new string[0] : yem.Split(','), sure = sure, borc = borc, konu = konu, huy = h, olay = o, bahane = bahane, ikinci = ikinci };
        static Mesaj M(string k, string n) => new(k, n); static Mesaj Ben(string n) => new("", n, true);
        const string R = "Kapıcı Rıza", N = "Necla, 3 numara", A = "Albay Şükrü", K = "Kaan, 8 numara", U = "Nurten Teyze, 5";
        public static readonly Gun[] Gunler =
        {
            new() { ad = "1. GÜN  SALI", alt = "Hedef: ay sonuna kasada ", not = "Dolabın anahtarı Rıza'da. Uğra bir ara.", isik = 0, once = new[] { M(R, "Eski yönetici Cevat Bey gitti. Kasa da gitti."), M(N, "Maldivler'deymiş. Kaynağım sağlam."), M(A, "Yeni yönetici lazım. En son kim çevrimiçi oldu?"), Ben("Ben sadece saate bakmıştım"), M(R, "Hayırlı olsun yöneticim. Anahtarlar asansörde.") }, tur = new[] {
                T("nurten", "ayakkabi", "", 20, 300, "TEMMUZ AİDATI", Huy.Utangac), T("nurten", "tv_kutusu", "kedi", 16, 350, "AĞUSTOS AİDATI", Huy.Inatci), T("necla", "alisveris", "kek", 16, 400, "NECLA'NIN BORCU", Huy.Utangac), T("nurten", "borek", "ayakkabi,kargo", 15, 450, "ASANSÖR PARASI", Huy.Kurnaz) } },
            new() { ad = "2. GÜN  DERBİ GECESİ", alt = "Televizyonlar açık, parfümler sıkılmış.", not = "Albay seni deftere yazdı. İyi mi kötü mü, belli değil.", isik = 1, once = new[] { M(N, "Albay seni sordu. Sebebini söylemedi."), M(A, "Yönetici bu akşam teftişe gelecek. Parola hazırlansın."), M(K, "Abi derbi var, sizde de ekran donuyor mu?"), Ben("Akşam herkese uğrayacağım") }, tur = new[] {
                T("sukru", "tren", "cuce", 16, 450, "ÇATI TAMİRİ", Huy.Inatci, Olay.Parola), T("necla", "kek", "alisveris,dinleme", 17, 450, "EYLÜL AİDATI", Huy.Utangac, Olay.Parfum), T("nurten", "tv", "ayakkabi,matkap", 13, 500, "ANTEN PARASI", Huy.Inatci, Olay.Derbi), T("sukru", "cuce", "orgu,durbun", 14, 500, "BAHÇE GİDERİ", Huy.Utangac), T("nurten", "kargo", "kedi", 14, 500, "ELEKTRİK FARKI", Huy.Utangac, Olay.Elektrik) } },
            new() { ad = "3. GÜN  TEFTİŞ", alt = "Biri seni dürbünle izliyor.", not = "Kaan'ların kapısından bas sesi geliyordu. Hâlâ geliyor.", isik = 0, once = new[] { M(A, "Saat 23:00'te sifon çekildi. Kim olduğunu biliyoruz."), M(K, "Abi ben çektim, özür dilerim"), M(N, "Bodrumda gece ışık yanıyormuş, duydunuz mu?"), M(R, "Ampul onu yöneticim. Kendi yanıyor.") }, tur = new[] {
                T("kaan", "pizza", "koni", 15, 500, "DEPOZİTO", Huy.Utangac), T("sukru", "mendil", "tren,cuce", 17, 550, "SU PARASI", Huy.Kurnaz, Olay.Teftis), T("necla", "papagan", "kuafor,kek", 14, 550, "BOYA PARASI", Huy.Kurnaz, Olay.Telefon), T("nurten", "kedi", "bavul", 13, 550, "TEMİZLİK PARASI", Huy.Kurnaz, Olay.Zincir), T("kaan", "firca", "market,pizza", 13, 600, "SU PARASI, ALTI KİŞİ", Huy.Kurnaz) } },
            new() { ad = "4. GÜN  PARTİ", alt = "Sekizinci katta 'ders çalışılıyor'.", not = "Kulağın hâlâ çınlıyor. Rıza bodruma çağırdı.", isik = 2, once = new[] { M(K, "Abi bu akşam ders çalışacağız, on beş kişi"), M(A, "Ses 22:00'de kesilecek. Saat tuttum."), M(U, "Gençlere börek götürdüm, ders notu istedim."), M(N, "Rıza iki kişilik ekmek almaya başlamış. Yazdım bunu.") }, tur = new[] {
                T("kaan", "disko", "gitar,koni", 16, 650, "GÜRÜLTÜ CEZASI", Huy.Kurnaz, Olay.Parti), T("sukru", "mangal", "tren,cuce", 13, 650, "YANGIN TÜPÜ", Huy.Inatci, Olay.Elektrik), T("necla", "dinleme", "papagan,kek", 14, 650, "DUVAR ONARIMI", Huy.Inatci, Olay.Parfum), T("nurten", "matkap", "kargo", 12, 650, "EKİM AİDATI", Huy.Inatci, Olay.Matkap), T("kaan", "koni", "pizza,market", 12, 700, "BELEDİYE CEZASI", Huy.Utangac, Olay.Zincir) } },
            new() { ad = "5. GÜN  KAZAN DAİRESİ", alt = "Rıza ilk kez kapıyı kendi kapatıyor.", not = "İki tabak, iki çay... Rıza yalnız yaşamıyor muydu?", isik = 1, once = new[] { M(N, "Peteklerim buz gibi. Kremim dondu."), M(R, "Beş dakikaya geliyorum."), M(A, "Bu mesajın üstünden kırk dakika geçti."), Ben("Ben iniyorum bodruma") }, tur = new[] {
                T("riza", "okey", "yedek", 15, 700, "KÖMÜR HESABI", Huy.Utangac), T("sukru", "durbun", "orgu,mangal", 16, 700, "CAM PARASI", Huy.Kurnaz, Olay.Teftis), T("riza", "yedek", "okey,sezlong", 17, 750, "ASANSÖR YAĞI", Huy.Inatci, Olay.Kalorifer), T("nurten", "misafir", "matkap,kedi", 12, 700, "GÜN PARASI", Huy.Kurnaz), T("riza", "tabak", "sezlong,okey", 13, 800, "MUTFAK TÜPÜ", Huy.Utangac, Olay.Elektrik) } },
            new() { ad = "6. GÜN  İZLER", alt = "Kürek, can yeleği, iki kişilik yumurta.", not = "Kürekler Cevat Bey'in. Kendisi de çok uzakta olamaz.", isik = 0, once = new[] { M(U, "Bodrumdan kolonya kokusu geliyor evladım. Erkek kolonyası."), M(N, "Cevat Bey'in kolonyası. Burnum yanılmaz."), M(A, "Bütün çıkışları tuttum. Cüce de nöbette."), M(R, "O benim kolonyam. Yeni aldım. Eski yani.") }, tur = new[] {
                T("necla", "kuafor", "papagan", 17, 950, "İKİ AYLIK BORÇ", Huy.Kurnaz, Olay.CiftYalan, 1, "kek"), T("kaan", "gitar", "disko,firca", 15, 800, "CAM TAMİRİ", Huy.Inatci, Olay.Parti), T("sukru", "orgu", "mendil,cuce", 13, 800, "KASIM AİDATI", Huy.Utangac, Olay.Parola), T("nurten", "bavul", "misafir,kedi", 11, 850, "MERDİVEN BOYASI", Huy.Kurnaz, Olay.Zincir), T("riza", "kurek", "yedek,sezlong", 15, 900, "KAZAN BAKIMI", Huy.Kurnaz, Olay.Kalorifer) } },
            new() { ad = "7. GÜN  AY SONU", alt = "Toplantı akşam. Önce son kapılar.", not = "Kasa bulundu mu, bulunmadı mı... Toplantıda görüşürüz.", isik = 2, once = new[] { M(N, "Toplantı bu akşam. Gündem: SENSİN."), M(U, "Börek açtım toplantıya. Oyum belli olmaz ama."), M(K, "Abi bodrumdan bavul sesi geliyor??"), M(A, "Harekât başlasın."), Ben("Son bir kapı kaldı") }, tur = new[] {
                T("sukru", "tv", "tren,orgu", 14, 1100, "BÜTÜN BORÇ", Huy.Kurnaz, Olay.CiftYalan, 0, "cuce"), T("kaan", "market", "koni,firca", 11, 950, "BÜTÜN BORÇ", Huy.Utangac, Olay.Elektrik), T("nurten", "altin", "kedi,borek", 18, 1200, "BÜTÜN BORÇ", Huy.Inatci, Olay.Firtina, 0, "misafir"), T("cevat", "plaj", "sezlong", 14, 4000, "KAYIP KASA", Huy.Kurnaz, Olay.Final) } },
        };
        public static int GunSay => Gunler.Length; public const int Hedef = 16000;
        public static readonly Mesaj[] Ara =
        {
            M(N, "5 numaradan börek kokusu geliyor. Yazdım bunu."), M(R, "Asansör çalışıyor ama binmeyin."), M(A, "Saat 23:00'te sifon çekildi. Kim olduğunu biliyoruz."), M(K, "Wifi şifresini değiştiren abi, neden?"), M(N, "Yöneticim, Nurten'e selam söyleme."), M(R, "Beş dakikaya geliyorum."), M(A, "Merdivende bir adet çorap bulundu. Sahibi teslim olsun."), M(K, "Aidatı makarna olarak versek?"),
            M(N, "Dün gece 5 numarada halay sesi vardı."), M(R, "Kedi yine asansörle 4'e çıktı."), M(A, "Toplantıya geç kalan çay koyar."), M(K, "Matkap sesine şarkı yaptık, dinler misiniz?"), M(U, "Balkondan aşağı baktım, sen miydin o?"), M(U, "Tuzum bitti. Yöneticiler tuz da getirir."), M(A, "Asansörde ıslık çalınmayacaktır."), M(K, "Abi koni kaçtı, gören var mı?"),
            M(N, "Kim kiminle kavga etti, açıklıyorum. Az sonra."), M(R, "Merdiveni sildim, basmayın. Üç gün."), M(U, "Rıza'ya börek yolladım, iki tabak geri geldi."), M(A, "Balkondan halı silken tespit edilmiştir."),
        };
        public static readonly string[] HuyIpucu = { "Mahcup oldu, gözünü kaçırıyor.", "Elleri belinde, geri adım atmıyor.", "Kaşını kaldırdı, bir hesap yapıyor." };
        public static readonly string[] TonAd = { "NAZİK", "İMALI", "SERT" };
        public static readonly string[] AyniNumara = { "Yine mi aynı ağız? Ezberledim seni.", "Bunu dün de dedin, yemezler." };
        public static readonly string[] Dedikodu =
        {
            "Rıza asansöre 'bozuk' yazıp kendi biniyormuş.", "Albay Şükrü geceleri pembe dizi izliyor, sesini kısıp ağlıyormuş.", "Öğrenci evi tek çatalı dönüşümlü kullanıyormuş.", "Necla'nın o meşhur kekinin tarifi paketin arkasındaymış.",
            "Çatıdaki çamaşır ipi üç yıldır davalıkmış.", "Eski yönetici aidatla kürek takımı almış.", "Turuncu kedinin dört dairede dört adı varmış.", "Üçüncü katın mangalı, dördüncünün çamaşırıyla nişanlıymış.",
            "Kalorifer dairesinde gizli bir okey masası varmış.", "Albayın dürbünü kuş gözlemi için değilmiş.", "Apartmanın adı Esen ama camlar 1987'den beri açılmıyormuş.", "Rıza'nın 'beş dakikaya geliyorum'u kırk dakikaymış, ölçmüşler.",
            "Necla'nın papağanı üç dil biliyormuş, üçünde de küfür.", "Kaan'ların buzdolabında bir limonun doğum günü kutlanmış.", "Nurten Teyze'nin böreğinin sırrı soda, sodanın sırrı Necla'da.", "Albay bahçe cücesine her sabah yoklama yapıyormuş.",
            "Asansörün aynası eski yöneticinin salonundaymış.", "Rıza on yıldır aynı ampulü üç kere değiştirmiş.", "Altıncı kat yok sanılıyormuş; tabela düşmüş.", "Kaan'ların konisi belediyeye dilekçe yazmış.",
            "Necla kendi hakkındaki dedikoduyu da kendi başlatmış.", "Nurten Teyze'nin 'bey'i üç aydır balkonda sigara içiyormuş.", "Albay'ın atkıları kapı kapı dağıtılmış, gönderen yazmıyormuş.", "Kazan dairesinden gece ıslık geliyormuş, tatil şarkısı.",
            "Paspaslar gece yer değiştiriyormuş.", "Cevat Bey'in bronzluğu kazandanmış.", "Apartmanın terası varmış, anahtarı kedideymiş.", "Rıza'nın bıyığı bina yönetmeliğinde demirbaşmış.", "İlk toplantı tutanağı bir börek tarifiymiş.", "Bu apartmanda herkes birbirini çok seviyormuş. Kimse söylemezmiş.",
        };
        public struct Oy { public string kim, id, evet, hayir; }
        public static readonly Oy[] Oylar =
        {
            new() { id = "riza", kim = "KAPICI RIZA", evet = "Kasa dolu. Maaşımı görünce tanıyamadım.", hayir = "Kasa boş. Benim maaş da boş." }, new() { id = "necla", kim = "NECLA, 3 NUMARA", evet = "Sır tutuyor. Yazık, ama oyum evet.", hayir = "Gönlümü kırdı. Yazdım, yayınladım." },
            new() { id = "sukru", kim = "ALBAY ŞÜKRÜ", evet = "Hazır ol'da bekledi. Olumlu.", hayir = "Disiplin zayıf. Bizde böyle olmazdı." }, new() { id = "kaan", kim = "KAAN, 8 NUMARA", evet = "Abi adamsın. Altı oyumuz var, biri geçerli.", hayir = "Abi bizi hiç anlamadın ya." }, new() { id = "nurten", kim = "NURTEN TEYZE", evet = "Ayağını kapıma koydu ama iyi çocuk.", hayir = "Kapım ona kapalı!" },
        };
        public const int GonulEsik = 3;
        // sonlar: kaybetti, kazandı, tam kazandı
        public static readonly Mesaj[][] Sonlar =
        {
            new[] { M(N, "Yeni yönetici seçiyoruz."), M(A, "En son kim çevrimiçi oldu?"), Ben("Yine mi ben") },
            new[] { M(R, "Tebrikler yöneticim. Asansör yine bozuldu."), M(U, "Hayırlı olsun evladım. Bu ay da biraz sıkışığım."), Ben("...") },
            new[] { M(A, "Oy birliği. Bu binada ilk defa."), M(K, "Abi heykelini yapıyoruz, koniden"), M(N, "Ömür boyu yönetici diyorlar. Ben yaydım."), M(U, "Börek hazır. Aidatı sonra konuşuruz."), Ben("Hangi aidat?") },
        };
    }
}
