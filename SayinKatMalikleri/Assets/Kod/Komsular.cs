using System.Collections.Generic;
namespace SKM
{
    public class Ipucu { public string ad; public string[] bahane; public string soru, itiraf, yanlis, poz = "anlat"; public string[] dogru; }
    /// Bir komşu: nerede oturur, nasıl konuşur, neyi saklar, neye kanar.
    public class Komsu
    {
        public string id, ad, no, daire, kat, huy, muzik, imza; public string kimo = "Kim o?"; public Dictionary<string, Ipucu> ipucu = new(); public Dictionary<string, string> bos = new();
        public string[] kapaniyor, duvar, ayak, zarfIyi, zarfKotu; public string[][] ton, iyi, kotu; public Olay[] olaylar; public string[] vedalar;
    }
    public static class Komsular
    {
        static Ipucu I(string ad, string poz, string soru, string itiraf, string yanlis, string[] bahane, params string[] dogru) => new() { ad = ad, poz = poz, soru = soru, itiraf = itiraf, yanlis = yanlis, bahane = bahane, dogru = dogru };
        static string[] S(params string[] x) => x;
        public static readonly string[] Sira = { "nurten", "necla", "sukru", "kaan", "riza", "cevat" };
        static readonly string[] Para = { "tv_kutusu", "altin", "kargo", "bavul" };
        public static readonly Dictionary<string, Komsu> Hepsi = new()
        {
            ["nurten"] = new Komsu
            {
                id = "nurten", ad = "NURTEN TEYZE", no = "5", daire = "nurten", kat = "KAT 5", huy = "Börek açar, bahane açar, kapıyı az açar.", muzik = "muzik_kapi", imza = "selam", olaylar = new[] { Olay.Elektrik, Olay.Zincir, Olay.Derbi, Olay.Matkap },
                ipucu = new()
                {
                    ["ayakkabi"] = I("44 NUMARA", "anlat", "Bu 44 numara ayakkabı sizin mi?", "O... hırsız korksun diye koydum onu!", "Ayakkabıyla mı ödeyeyim, ne var onda?", S("Kocam evde yok yavrum. Para işlerine o bakar.", "Bey şehir dışında, kaç gündür yüzünü gören yok.", "Evde erkek yok evladım, kapıyı aralık tutamam."), "ayakkabi"),
                    ["tv_kutusu"] = I("65 İNÇ", "omuz", "65 inç televizyonun kutusu da mı boş?", "Küçüğü kalmamıştı, mecbur kaldım!", "Kutu o, kutu! Turşu koyacağım içine.", S("Param yok evladım, kuru ekmeğe talim ediyoruz.", "Bu ay çok kısıldık. Çayı ikinci suya demliyorum.", "Cüzdan bomboş, içinde bir tek vesikalık var."), Para),
                    ["borek"] = I("SICAK BÖREK", "hasta", "Arkanızdaki tepside tüten ne?", "Şifa niyetine açtım... Dört yufkacık!", "Böreğime göz dikme, sayılı o dilimler!", S("Çok hastayım, üç gündür yataktan kalkamadım.", "Belim tutuldu, mutfağa adım atamıyorum.", "Ağzıma lokma koymadım, konuşmaya halim yok."), "borek", "matkap"),
                    ["misafir"] = I("DÖRT ÇİFT", "anlat", "Kapıda dört çift ayakkabı var.", "Hepsi benim! Ruh halime göre giyiyorum!", "Misafirin ayakkabısı sayılmaz, ayıp.", S("Yapayalnızım, kapımı çalan bile yok.", "Evde tek başımayım, uyuyordum.", "Kimseyi kabul etmiyorum bu ara."), "misafir", "ayakkabi"),
                    ["tv"] = I("CANLI YAYIN", "anlat", "İçeride maç var, skor kaç kaç?", "İki bir öndeyiz! Yani... komşudan geliyor o.", "Maçı da mı yasaklıyorsun yöneticim?", S("Televizyonu sattık, karanlıkta oturuyoruz.", "Elektrik pahalı, hiçbir şeyi fişe takmıyorum.", "Ben maç falan bilmem, evde çıt çıkmaz."), "tv"),
                    ["altin"] = I("BEŞ BİLEZİK", "omuz", "Kolunuzdaki beş bilezik şıngırdıyor.", "Bunlar romatizma bileziği! Doktor verdi!", "Bileziğime bakma, elin yanar!", S("Elde avuçta ne varsa sattım, hiçbir şeyim kalmadı.", "Altınları bozdurduk, gitti gül gibi bilezikler.", "Kolumda tek bir teneke halka bile yok."), Para),
                    ["kedi"] = I("TURUNCU BEY", "yemin", "Şu turuncu beyefendi kim peki?", "Kiracı o! Aidatı ondan iste!", "Kediyi karıştırma, o benim avukatım.", S("Evde hayvan mı? Tövbe, alerjim var benim!", "Kedi yok bende. O tüyler halıdan.", "Gece miyavlayan benim, ses açıyorum."), "kedi"),
                    ["matkap"] = I("SUÇ ALETİ", "anlat", "Yerdeki matkapla mı örgü örüyorsunuz?", "Tığ yetişmedi, duvara dantel asacaktım!", "Matkap emanet, üst komşunun.", S("Gürültü mü? Bizden çıt çıkmıyor evladım.", "O ses üst kattan, ben örgü örüyordum.", "Ömrümde elime tornavida almadım."), "matkap"),
                    ["bavul"] = I("TATİL HAZIRLIĞI", "anlat", "Bavulun üstünde can simidi var.", "Banyo taştı! Can güvenliği için o!", "Bavulda yorgan var yorgan, açtırma şimdi.", S("Bir yere gidemiyorum, dört duvar arasındayım.", "Tatil ne demek unuttum, deniz rüyama giriyor.", "Bu yaz da balkonda oturacağız, nasip."), "bavul"),
                    ["kargo"] = I("ÜÇ KOLİ", "yemin", "Üç kolide de adınız yazıyor.", "İsim benzerliği! Nurten Şen çok bu semtte!", "Koliye dokunma, iade edeceğim onları.", S("İnternetten alışveriş mi? Telefonum düğmeli benim.", "Üç aydır çöp poşeti bile almadım.", "Harcama yapmıyorum, kuruş kuruş sayıyorum."), Para),
                },
                bos = new() { ["ust"] = "Dokunma nazarıma, gözün değecek!", ["mobilya"] = "O çiçek beni senden çok dinledi.", ["sayac"] = "Gazı da mı sen topluyorsun?", ["paspas"] = "Hoş geldiniz yazıyor, inanma.", ["ilan"] = "Bu ilanı kim astı, harfler yamuk!", ["komsu"] = "Yüzümde mi yazıyor, ne bakıyorsun?", ["otomat"] = "Işıkla oynama, elektrik müşterek!", ["zil"] = "Zili eskiteceksin, bir kere bas!", ["tv"] = "Maçı da mı yasaklıyorsun?" },
                kapaniyor = S("Hadi evladım, ocakta yemeğim var.", "Cereyan yapıyor, kapatıyorum.", "Sen yarın gel, yarın.", "Bak kapatıyorum ha!", "Ay başında uğra, hangi ay deme."),
                duvar = S("Kapı yüzüne kapandı. Nurten Teyze 1, yönetici 0.", "İçeriden kahkaha sesi geliyor.", "Paspas hâlâ 'hoş geldiniz' diyor.", "Bir dahaki sefere ayağını koy."),
                ayak = S("Ayağını çek, terliğim uçar!", "Ay kapı! Ay ayak!", "Bu ne cüret, muşamba yeni silindi!"),
                ton = new[] { S("Olur böyle şeyler. Beraber halledelim mi?", "Size kıyamam ama asansör de kıyamıyor.", "Elinizi öpeyim, aidatı da alayım."), S("Bunu gün grubuna yazmasam mı acaba?", "Necla Hanım duysa ne der?", "Duvarların kulağı var, bende de defter."), S("Tutanak tutuyorum. İmza şuraya.", "Yarın asansöre fotoğrafınız asılacak.", "Kapıcı Rıza kapıda, elinde makbuz.") },
                iyi = new[] { S("Ah evladım... Utandırdın beni. Al bakalım.", "Ağzın bal senin. Dur çantamı getireyim."), S("Şşş! Necla duymasın. Al, aramızda kalsın.", "Sen de az değilsin ha! Peki, peki."), S("Tamam tamam, bağırma! Komşu duyacak.", "Asansöre mi? Olmaz, o fotoğrafta gözüm kapalı!") },
                kotu = new[] { S("Aferin, terbiyeli çocuk. Şu bozukları al.", "Ne tatlı konuşuyor. Al, gerisi yarına."), S("Yaz yaz, grup zaten benim! Al şunu, yeter.", "Necla mı? O bana borçlu! Yarısını al."), S("Bana sesini yükseltme! Al yarısını, git!", "Annene söylerim seni! Bu kadar yeter.") },
                zarfIyi = S("Hayrını gör evladım.\nHelal olsun.", "Bozdurma,\nannene göster."), zarfKotu = S("Şimdilik bu kadar.\nDarılma.", "Gerisi börekten\nsonra."),
            },
            ["necla"] = new Komsu
            {
                id = "necla", ad = "NECLA HANIM", no = "3", daire = "necla", kat = "KAT 3", huy = "Apartmanın haber ajansı. Kaynak göstermez.", muzik = "muzik_necla", imza = "bel", kimo = "Kim geldi, kim?", olaylar = new[] { Olay.Parfum, Olay.Telefon, Olay.Elektrik, Olay.Zincir },
                ipucu = new()
                {
                    ["alisveris"] = I("YÜZDE YETMİŞ", "omuz", "Üç mağaza poşeti var, etiketi üstünde.", "İndirimdeydi! Almasam zarar ederdim!", "Poşete bakma, ben boş gezdiriyorum onu.", S("Cebimde kuruş yok hayatım, çok sıkışığım.", "Üstüme bir çöp almadım bu sene.", "Çarşının yolunu unuttum, vallahi."), "alisveris"),
                    ["kek"] = I("PAKETİN ARKASI", "gul", "Kekin yanında hazır karışım kutusu duruyor.", "Kabartma tozunu ben ekledim! Emek o!", "Keke parmağını sürme, fotoğrafı çekilmedi!", S("Bu keki kendi ellerimle, anneannemin tarifinden.", "Hazır kek mi? Benim mutfağıma giremez!", "Sabah beşte kalktım, un eledim, yumurta çırptım."), "kek"),
                    ["dinleme"] = I("CAM BARDAK", "yemin", "Duvar dibinde stetoskop ve cam bardak var.", "Duvarın tansiyonunu ölçüyordum, düşükmüş!", "O bardak susayınca lazım oluyor.", S("Kimseyi dinlemem ben, işim başımdan aşkın.", "Komşuda ne oluyor bilmem, merak da etmem.", "Kulağım ağır işitir benim canım."), "dinleme"),
                    ["papagan"] = I("GİZLİ TANIK", "yemin", "Papağan demin 'Albay ağlıyor' dedi.", "O kuş yalancı! Televizyondan öğrenmiş!", "Kuşa yem verme, konuştukça konuşuyor.", S("Kimseye tek kelime etmedim, mezar gibiyim.", "Benden laf çıkmaz, sorabilirsin.", "Sır bende durur, evden dışarı çıkmaz."), "papagan"),
                    ["kuafor"] = I("ÖZEL KUAFÖR", "omuz", "İçeride tam boy fön makinesi var.", "Çamaşır kurutuyorum onunla! Tek tek!", "Makineye dokunma, sıram kaçar!", S("Kuaföre gidecek param yok, saçım kendiliğinden böyle.", "Yataktan böyle kalktım, doğal dalga.", "Bakım makım yok, su sabun."), "kuafor", "alisveris"),
                },
                bos = new() { ["mobilya"] = "O çiçekler hayranımdan. Kim diye sorma.", ["sayac"] = "Sayacı bırak, asıl beşi oku sen!", ["paspas"] = "Tatlım yazıyor diye şımarma.", ["ilan"] = "Portrem o! Gençliğim. Geçen seneki.", ["komsu"] = "Ne bakıyorsun, rujum mu taşmış?", ["otomat"] = "Loş ışık bana yakışıyor, elleme.", ["zil"] = "Zil sesimi yeni değiştirdim, yıpratma!" },
                kapaniyor = S("Hayatım ocakta sütüm var, kapatıyorum.", "Ay çok lafa tuttun beni!", "Sen sekize git, asıl olay orada.", "Tatlım, makyajım akıyor, hadi.", "Bunu gruba yazarım bak!"),
                duvar = S("Kapı kapandı. İki dakika sonra bütün apartman duydu.", "Parfüm kokusu sende kaldı, para onda.", "Papağan arkandan güldü.", "Grupta fotoğrafın dolaşıyor."),
                ayak = S("Ayağını çek, halı beyaz!", "Ay ojeme değecektin!", "Bunu yazıyorum, saatiyle yazıyorum!"),
                ton = new[] { S("Size bu bina az bile, Necla Hanım.", "Saçınız çok yakışmış. Aidat da yakışır.", "Rica etsem, kırmazsınız beni."), S("Nurten Teyze ödedi bile, haberiniz yok mu?", "Bu ay listenin en sonunda bir isim var...", "Albay sizi sordu. Sebebini söylemedi."), S("Grubu sessize alırım, bir ay kimse yazamaz.", "Tutanakta hazır kek de geçecek.", "Borç listesini kırmızı kalemle asıyorum.") },
                iyi = new[] { S("Ay dur, yüzüm kızardı. Al canım, üstü kalsın.", "Zevk sahibi yönetici buldum sonunda."), S("Nurten mi ödedi? Ben ondan fazla veririm!", "Kim sordu, ne sordu? Al parayı, anlat!"), S("Grubu mu? Yok, yapma! Al, hepsi burada!", "Kek lafını sil, parayı al!") },
                kotu = new[] { S("Canım benim, ne kibar. Bozukluk var, olur mu?", "Güzel söz karın doyurmuyor. Yarısını al."), S("O haberi ben yaydım zaten hayatım. Al şunu.", "Eski haber! Yenisi gelince gel."), S("Bana bağıran mesaj da yazamaz! Yarısı bu!", "Aman ne sert! Kremim çatladı. Al, git.") },
                zarfIyi = S("Kimseye söyleme.\nBen söylerim.", "Öptüm.\nRuj izi hediye."), zarfKotu = S("Kalanı dedikodudan\nsayarsın.", "Bu kadar tatlım,\nindirim vardı."),
            },
            ["sukru"] = new Komsu
            {
                id = "sukru", ad = "ALBAY ŞÜKRÜ", no = "7", daire = "sukru", kat = "KAT 7", huy = "Emekli, ama paspası hâlâ görevde.", muzik = "muzik_sukru", imza = "asker", kimo = "Kim var orada!", olaylar = new[] { Olay.Parola, Olay.Teftis, Olay.Elektrik, Olay.Parola },
                ipucu = new()
                {
                    ["tren"] = I("ŞÜKRÜ EKSPRESİ", "kavusuk", "Paspasın önünden oyuncak tren geçiyor.", "İkmal hattı o! Stratejik bir hat!", "Rayların üstünden çekil, sefer var!", S("Oyuncak mı? Bu evde çocuk işi bulunmaz.", "Boş vaktim yoktur, vaktim çizelgelidir.", "Eğlence nedir bilmem, talim bilirim."), "tren"),
                    ["mendil"] = I("PEMBE YALI", "yemin", "Yerler mendil dolu, yanında Pembe Yalı seti.", "Nezle! Kahramanca bir nezle!", "Mendile dokunma, onlar kullanıldı!", S("Ben ağlamam. Ağlayanı da sıradan çıkarırım.", "Dizi izlemem, haritaya bakarım.", "Duygusallık bu eşikten içeri giremez."), "mendil", "tv"),
                    ["durbun"] = I("KEŞİF NOKTASI", "kavusuk", "Dürbün karşı daireye ayarlı, yanında defter.", "Kuş gözlemi! Kuşun adı Necla!", "Mercek ayarını bozarsan yandın!", S("Komşunun evine bakmam, terbiyem elvermez.", "Kimin ne yaptığı beni ilgilendirmez.", "Perdem kapalıdır, gözüm haritadadır."), "durbun"),
                    ["orgu"] = I("PEMBE ATKI", "anlat", "Sepette örgü var. Hem de pembe.", "Kamuflaj ağı bu! Pembe arazi için!", "Şişlere dikkat, onlar süngü yerine geçer.", S("Hobim yok, disiplinim var.", "Bu eller tetik tutar, başka şey bilmez.", "El işi mi? Hanımların işine karışmam."), "orgu", "mendil"),
                    ["mangal"] = I("MANGAL HAREKÂTI", "kavusuk", "Yasağı siz koydunuz, mangal sizin.", "Tatbikat ateşi o! Köfteler gönüllü!", "Maşayı yerine koy asker!", S("Mangal yasak! Kararı ben çıkarttım.", "Duman mı? Bu katta duman tütmez.", "Akşam yemeğim iki zeytin, bir kraker."), "mangal"),
                    ["cuce"] = I("ONBAŞI CÜCE", "yemin", "Nöbeti bahçe cücesi tutuyor, rütbeli.", "Onbaşı o! Üç yıldır izin istemedi!", "Onbaşıya elini sürme, selam ver!", S("Bu kapıda nöbeti bizzat ben tutarım.", "Süs eşyasına karşıyım, işe yaramaz.", "Yalnız yaşarım. Yanımda kimse yok."), "cuce"),
                    ["tv"] = I("SON BÖLÜM", "yemin", "İçeride biri 'Beni affet Kenan' diyor.", "Affetmeyecek! Yani... telsiz konuşması o.", "Sesini kısmam, tam yalı yanıyor!", S("Televizyonum yok, radyom var, o da kapalı.", "Şu an harekât planı çalışıyorum.", "Bu saatte uyurum. Uykuda konuşuyorum."), "tv", "mendil"),
                },
                bos = new() { ["ust"] = "Tabelayı oku! İki satır, ezberle!", ["mobilya"] = "Kaktüsler hizada. Sen değilsin.", ["sayac"] = "Gaz sayacı devriyeyi benden devralır.", ["paspas"] = "Sildin mi? Bir daha sil.", ["ilan"] = "Nöbet çizelgesi o. Cuma sende.", ["komsu"] = "Gözüme bak konuş! Yok, bakma!", ["otomat"] = "Işık disiplini var burada!", ["zil"] = "Üç kez vurulur, dört değil!", ["tv"] = "Ekrana bakma, gizli bilgi!" },
                kapaniyor = S("Görüşme süren doldu!", "Marş marş, kapıyı kapatıyorum!", "Üçe kadar sayarım. İki buçuk!", "Dilekçeyle gel, üç nüsha.", "Geri çekiliyorum! Taktik olarak!"),
                duvar = S("Kapı kapandı. Kilit üç kez döndü, nizami.", "İçeriden 'düşman püskürtüldü' sesi geldi.", "Cüce arkandan bakıyor.", "Albay raporuna 'zafer' yazdı."),
                ayak = S("Bot giymeden bu eşiğe basılmaz!", "Hat yarıldı! Sol kanat!", "Bu ayak kime ait, tekmil ver!"),
                ton = new[] { S("Emeğinize saygım sonsuz, komutanım.", "Sizin gibisi kalmadı. Aidat da kaldı.", "Müsaadenizle bir makbuz arz edeyim."), S("Apartman, Pembe Yalı'yı duysa üzülür mü?", "Necla Hanım dürbünü merak ediyor.", "Bu sırrı saklamak zor. Bir makbuz kolaylaştırır."), S("Albayım, hazır ol! Aidat, ödenecek!", "Yönetmelik madde dört! Derhal!", "Disiplin önce kapıdan başlar!") },
                iyi = new[] { S("Saygı görünce... gözüme toz kaçtı. Al evladım.", "Terbiyeli asker! Al, eksiksiz."), S("Pembe Yalı bu kapıdan çıkmayacak! Al, sus!", "Necla mı? Harekât iptal! Parayı al!"), S("Emredersiniz! ...Dur, emri ben verirdim. Al.", "Madde dördü bilen kalmamıştı. Helal.") },
                kotu = new[] { S("Yumuşaksın. Yarısını al, yarısını hak et.", "Yağ çekme, pas tutmam. Al şunu."), S("Şantaja boyun eğmem! ...Yarım eğerim.", "İstihbaratın eski. Yarısı bu."), S("Bana kim emir veriyor! Yarısı yeter!", "Sesin gür, rütben yok. Al şunu.") },
                zarfIyi = S("Teslim eden: Şükrü.\nTeslim alan: Sen.", "Tam sayılmıştır.\nİki kere."), zarfKotu = S("Kalanı ikinci\nharekâtta.", "Eksik değil,\ntaktik."),
            },
            ["kaan"] = new Komsu
            {
                id = "kaan", ad = "ÖĞRENCİ KAAN", no = "8", daire = "kaan", kat = "KAT 8", huy = "Altı kişiler, tek çatal var. Kira ortak, suç Kaan'da.", muzik = "muzik_kaan", imza = "elsalla", kimo = "Abi bi' saniye!", olaylar = new[] { Olay.Parti, Olay.Zincir, Olay.Elektrik, Olay.Parti },
                ipucu = new()
                {
                    ["pizza"] = I("ON KUTU PİZZA", "omuz", "On pizza kutusu üst üste, en üstteki sıcak.", "Abi kutuları mobilya diye kullanıyoruz!", "O dilimin sahibi var, adı üstünde.", S("Abi üç haftadır makarna yiyoruz, sade.", "Buzdolabında bir limon var, o da küs.", "Açlık sınırının altındayız, sınır görünmüyor."), "pizza"),
                    ["gitar"] = I("AMFİ ON BİRDE", "anlat", "Gitar amfiye takılı, ışığı yanıyor.", "Ninni çalıyoruz abi! Metal ninni!", "Akordu bozma abi, zaten bozuk.", S("Ses bizden gelmiyor abi, biz fısıldıyoruz.", "Müzik mi? Kulaklıkla nefes alıyoruz.", "O gürültü su borusundan, re minör."), "gitar", "disko"),
                    ["disko"] = I("PARTİ TOPU", "yemin", "Hoparlörün üstünde disko topu dönüyor.", "Abi o gece lambası! Uykuya yardımcı!", "Bas'ı kısma abi, komşu alıştı.", S("Parti yok abi, ders çalışıyoruz, grup hâlinde.", "On beş kişi değiliz, ev yankı yapıyor.", "Final haftası abi, çıt çıkmıyor."), "disko", "gitar"),
                    ["koni"] = I("BELEDİYE MALI", "omuz", "Kapıda trafik konisi ve dur levhası var.", "Abi yolda bulduk, üşümüştü!", "Koninin adı Hüseyin abi, tanış.", S("Eve sadece kendi eşyamızı alıyoruz abi.", "Dekorasyona para harcamıyoruz, minimalistiz.", "Gece dışarı çıkmayız, sokaklar tekin değil."), "koni"),
                    ["market"] = I("KAÇAK ARABA", "anlat", "Market arabası buraya kendi mi geldi?", "Emanet abi! Arabanın ehliyeti yok!", "Frenine basma abi, freni yok.", S("Markete bile gidemiyoruz abi, bir elma bakıyoruz.", "Eve taşıyacak bir şeyimiz yok ki abi.", "Alışveriş listemiz boş, kâğıt bile yok."), "market", "pizza"),
                    ["firca"] = I("ALTI FIRÇA", "yemin", "Bir bardakta altı diş fırçası var.", "Haftanın günleri abi! Pazar fırçalamıyorum!", "Yeşil benimki abi, ya da mavi.", S("Tek yaşıyorum abi, sözleşmede ne yazıyorsa o.", "Diğerleri misafirdi, geçen sene gittiler.", "Evde benden başka nefes alan yok abi."), "firca", "pizza"),
                },
                bos = new() { ["mobilya"] = "Abi o bitki değil, anı.", ["sayac"] = "Abi sayaç bizi görünce hızlanıyor.", ["paspas"] = "Mesaj at diyor abi, atmadın.", ["ilan"] = "O afişteki benim abi. Arkadan.", ["komsu"] = "Abi yeni uyandım, öyle bakma.", ["otomat"] = "Abi o düğme bizim ışık show.", ["zil"] = "Zil bozuk abi, karton da yazıyor." },
                kapaniyor = S("Abi hocam arıyor, kapatmam lazım.", "Abi internet gidiyor, hızlı söyle.", "Abi ayın otuz ikisinde veririz.", "Abi içeride süt taştı, makarna sütü.", "Kapı kendi kapanıyor abi, eğim var."),
                duvar = S("Kapı kapandı. Müzik iki tık arttı.", "İçeriden altı kişi birden 'oh' çekti.", "Koni sana üzgün bakıyor.", "Kapının altından bir dilim pizza kokusu geldi."),
                ayak = S("Abi terlikle mi geldin, saygı!", "Abi kapı zaten menteşesinden gidiyor!", "Yavaş abi, kapı kontrplak!"),
                ton = new[] { S("Ben de öğrenciydim, bilirim. Taksit yapalım.", "Kardeşim, aç mısınız? Konuşuruz.", "Sizi kimseye şikâyet etmem, gel anlaşalım."), S("Annenin numarası bende kayıtlı, biliyorsun.", "Wifi şifresini bir tek ben biliyorum.", "Ev sahibi altı fırçayı görse ne yapar?"), S("Hoparlör emanete alınıyor. Hemen.", "Bu akşam sigorta bende kalacak.", "Tutanak: altı isim, altı imza.") },
                iyi = new[] { S("Abi... Duygulandım. Bozuk para kavanozunu getiriyorum.", "Abi sen adamsın. Çocuklar, para çıkarın!"), S("Anneme mi? Abi dur, al, hepsi!", "Wifi'yi karıştırma abi! Al, tamamı!"), S("Tamam abi! Hoparlörü bırak, parayı al!", "Sigorta mı? Abi buzluk! Al, al!") },
                kotu = new[] { S("Eyvallah abi, taksitin ilki bu.", "Çok iyisin abi. İyisin diye az veriyorum."), S("Annem zaten biliyor abi. Yarısı bu.", "Şifreyi çözdük abi. Al şunu."), S("Abi sert yapma, kırılıyoruz. Yarısı.", "Tutanağı da çerçeveletiriz abi. Al.") },
                zarfIyi = S("Kavanoz boşaldı abi.\nHelal.", "Altı kişi topladık.\nAbi seviyoruz."), zarfKotu = S("Bu ilk taksit.\nSon da olabilir.", "Gerisi burs\nyatınca abi."),
            },
            ["riza"] = new Komsu
            {
                id = "riza", ad = "KAPICI RIZA", no = "KAZAN DAİRESİ", daire = "riza", kat = "BODRUM", huy = "Beş dakikaya gelir. Hangi beş dakika, bilinmez.", muzik = "muzik_riza", imza = "elsalla", kimo = "Beş dakikaya geliyorum!", olaylar = new[] { Olay.Kalorifer, Olay.Elektrik, Olay.Kalorifer, Olay.Matkap },
                ipucu = new()
                {
                    ["okey"] = I("DÖNEN MASA", "hasta", "Okey masası kurulu, çaylar sıcak.", "Taşları siliyordum yöneticim, tek tek!", "Istakaya bakma yöneticim, el bende!", S("Bütün gün çalıştım yöneticim, belim koptu.", "Sabahtan beri oturmadım, ayaklarım şişti.", "Merdiven sildim, dört kere, aşağı yukarı."), "okey", "sezlong"),
                    ["yedek"] = I("ASANSÖR PARÇASI", "omuz", "Sandıkta 'asansör yedek parça' yazıyor.", "Aa! Demek geldi! Ağ da bağlamış!", "Sandığı oynatma, örümcek yeni taşındı.", S("Asansör parçası gelmedi yöneticim, yolda.", "Usta Almanya'dan bekliyor, gümrükte kaldı.", "Ben kargoyu her gün soruyorum, yok diyorlar."), "yedek"),
                    ["sezlong"] = I("KAZAN PLAJI", "hasta", "Kazanın karşısında şezlong ve kokteyl var.", "Kazanı gözlüyorum! Yatarak daha iyi görünüyor!", "Şemsiyeyi eğme yöneticim, güneş alıyorum.", S("Oturmaya vaktim yok yöneticim, koşturuyorum.", "Dinlenmek mi? On senedir gözüm açık.", "Bir çay içmeye fırsat bulamadım bugün."), "sezlong", "okey"),
                    ["tabak"] = I("İKİ TABAK", "yemin", "Sofrada iki tabak, iki çay var.", "Biri açken, biri tokken!", "Yumurtanın sarısı bozulmasın yöneticim.", S("Yalnız yaşıyorum yöneticim, bir ben bir kazan.", "Burada benden başka kimse yok, yemin.", "Sofram bir kişilik, gönlüm geniş."), "tabak", "kurek"),
                    ["kurek"] = I("KAYIP KÜREKLER", "yemin", "Bunlar eski yöneticinin aldığı kürekler.", "Kömür küreği bunlar! Suda yüzen kömür!", "Can yeleğini giyme yöneticim, dar gelir.", S("Eski yöneticiden iz yok, eşyası da yok.", "Cevat Bey'i en son televizyonda gördüm.", "Aidatla alınan kürekleri hiç görmedim."), "kurek"),
                },
                bos = new() { ["mobilya"] = "Takım dolabı o, anahtarı da içinde kaldı.", ["sayac"] = "Vanaya elleme yöneticim, uyandırırsın!", ["paspas"] = "Orada yazıyor, beş dakika.", ["ilan"] = "Rıza daha sıcaktır, doğru yazmışım.", ["komsu"] = "Bıyığımda çay mı kaldı yöneticim?", ["otomat"] = "Sigorta atarsa ben bilmem.", ["zil"] = "Zil çalınca kazan alınıyor." },
                kapaniyor = S("Yöneticim kazan taşacak, kapatıyorum.", "Beş dakikaya ben sana gelirim.", "Yöneticim çay soğuyor, ayıp olur.", "Hele bir ay başı gelsin yöneticim.", "Kapı ağır yöneticim, kendi iniyor."),
                duvar = S("Kapı kapandı. İçeriden taş sesi geldi: 'Okey!'", "Rıza beş dakikaya gelecekmiş.", "Kazan bile sana güldü.", "Kapının arkasında iki kişi fısıldaştı."),
                ayak = S("Ayağını koyma, kapı çelik yöneticim!", "Eyvah, ayakkabın eriyecek!", "Yavaş yöneticim, menteşeyi yeni yağladım!"),
                ton = new[] { S("Sen bu binanın direğisin Rıza Abi.", "Yorulmuşsundur, bir çay da benden.", "Hakkını yemem abi, sen de yeme."), S("Bu ay maaş zarfı biraz... ince olabilir.", "Necla Hanım okey masasını sordu bana.", "Beş dakikaları topladım Rıza Abi: on bir gün."), S("Rıza Efendi! Anahtarları ver, defteri aç!", "Asansör yarın çalışacak, yoksa sen taşırsın!", "Tutanak: şezlong, bir adet.") },
                iyi = new[] { S("Direk mi? Ağlatma yöneticim... Al, zulamdan.", "Çayı ben ısmarlarım. Al şunu da."), S("On bir gün mü? Al yöneticim, saymayı bırak!", "Necla mı? Al, masayı toplarım!"), S("Tamam yöneticim! Al, defter temiz!", "Sekiz kat mı taşıyacağım? Al, al!") },
                kotu = new[] { S("Sağ ol yöneticim. Şimdilik bu kadar çıktı.", "Güzel konuştun, çay kokusu geldi. Yarısı bu."), S("İnce zarfa alışığım ben. Yarısını al.", "Saat bende durmuş yöneticim. Al şunu."), S("Bana efendi deme, abi de! Yarısı bu.", "Bağırınca kazan basınç yapıyor. Al, git.") },
                zarfIyi = S("Çay parasından.\nAfiyet olsun.", "Beş dakikada\nsaydım, tam."), zarfKotu = S("Kalanı beş\ndakikaya.", "Bozuk var mı\nyöneticim?"),
            },
            ["cevat"] = new Komsu
            {
                id = "cevat", ad = "CEVAT BEY", no = "ESKİ YÖNETİCİ", daire = "riza", kat = "BODRUM", huy = "Maldivler'de sanılıyordu. Kazanın arkasındaymış.", muzik = "muzik_cevat", imza = "teslim", kimo = "Kimse yok!", olaylar = new[] { Olay.Yok },
                ipucu = new()
                {
                    ["plaj"] = I("TEK YÖN BİLET", "anlat", "Plaj çantasında tek yön Maldivler bileti var.", "Orası... apartmanın yazlık şubesi olacaktı!", "Paletime basma, orijinal o!", S("Tatil mi? Ben burada nöbet tutuyordum yöneticim!", "Kaçmadım, hava değişimi aldım.", "Bir yere gidecek hâlim yok, bilet mi, ne bileti?"), "plaj"),
                    ["canta"] = I("KAYIP KASA", "yemin", "Çantada deste deste aidat duruyor.", "Emniyete almıştım! Kendimden bile sakladım!", "Çantaya bakma, içi çorap dolu!", S("Kasa boştu, namusum üzerine boştu!", "Para mı? Hepsi asansöre gitti.", "Tek kuruş almadım, cebim delik zaten."), "canta"),
                    ["kurek"] = I("KÜREK TAKIMI", "omuz", "Makbuzda 'asansör yağı' yazıyor, alınan kürek.", "Asansör bozulunca kürekle çıkarız demiştim!", "O kürek hatıra, denize bile girmedi!", S("Her harcamanın makbuzu var, hepsi apartman için!", "Asansör yağına gitti yöneticim, çok yağ içiyor.", "Kendime bir mandal bile almadım."), "kurek"),
                },
                bos = new() { ["mobilya"] = "O dolapta saklanmadım, denedim, sığmadım.", ["sayac"] = "Basınç sende değil, bende artıyor!", ["paspas"] = "Beş dakika dedi, üç ay kaldım.", ["ilan"] = "Sıcaktır, doğru. Üç aydır terliyorum.", ["komsu"] = "Yüzüme bakma, bronzum akıyor!", ["otomat"] = "Işığı kapat, tanınmayayım!", ["zil"] = "Zile basma, beni arıyorlar!" },
                kapaniyor = S("Yöneticim, uçağım kalkıyor!", "Ben hiç burada olmadım!", "Şemsiyem güneşte kaldı, kapatıyorum!"),
                duvar = S("Cevat kapıyı kapattı. Bavul tekerleği sesi geliyor.", "İçeriden bir palet düştü."), ayak = S("Mokasenim! İtalyan o!", "Bu ayakkabıyı da mı aidatla aldın?"),
                ton = new[] { S("Gel abi, bir çay iç, defteri beraber kapatalım.", "Hata insan için. Çanta da kasa için."), S("Kapının dışında altı kişi var, hepsi seni soruyor.", "Nurten Teyze oklavayla geliyor, ben söylemedim."), S("Cevat Bey, anahtarları ve çantayı bırakın.", "Toplantı on dakikaya. Gündem: siz.") },
                iyi = new[] { S("Üç aydır kimse bana çay koymadı... Al çantayı.", "Vicdanım terledi. Al, hepsi içinde."), S("Oklava mı? Al, al! Bana ön kapıyı göster!", "Altı kişi mi? Çanta senin, ben arka kapıdan!"), S("Teslim oluyorum! Mokasenim bende kalsın!", "Tamam! Gündemden adımı silin!") },
                kotu = new[] { S("Çay mı? Güzel. Ama biraz bozdurdum ben onu.", "İyi çocuksun. Biraz eksik çıkarsa kızma."), S("Blöf yapma, dördünü tanırım. Bir kısmı kumda.", "Nurten beni severdi. Al, kalanı harcandı."), S("Bağırma, turist gibi davran! Al, biraz eksik.", "Ne sert çocuk! Kürekler bana kalsın o zaman.") },
                zarfIyi = S("Kasa tamam.\nBen gidiyorum.", "Özür dilerim.\nBiraz."), zarfKotu = S("Bir kısmı güneş\nkremine gitti.", "Eksik olan\nkürektir."),
            },
        };
        static Komsular() { foreach (var k in Hepsi.Values) k.vedalar ??= k.duvar; }
    }
}
