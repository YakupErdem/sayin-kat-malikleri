# Sayın Kat Malikleri

Dikey ekranda, tek elle oynanan bir apartman komedisi. Esen Apartmanı'nın yöneticisisin: kapıları çal, bahaneleri dinle, eşikteki kanıtı bul, aidatı topla.

![Oyundan kareler](Sanat/onizleme/tam_oyun.png)

## Oyunda neler var

- 6 komşu, 5 kat, 7 günlük hikâye (33 kapı), 3 son
- "Kapı Kapı" sonsuz kipi ve her gün değişen "Günün Kapısı"
- 36 parçalık kanıt vitrini, alet dolabı, dedikodu defteri

## Açmak için

1. Unity Hub'dan **Unity 6000.7.1f1** sürümünü iOS desteğiyle kur.
2. Hub'da **Add project from disk** ile `SayinKatMalikleri` klasörünü seç. İlk açılışta görseller içe aktarıldığı için biraz bekletir.
3. `Assets/Sahne` içindeki sahneyi aç, Game penceresini dikey bir çözünürlüğe al (ör. 1179x2556) ve Play'e bas.

## Klasörler

| Klasör | İçinde ne var |
|---|---|
| `SayinKatMalikleri/Assets/Kod` | Oyun kodu; `Editor` altında sahne kurulumu ve deneme robotu |
| `SayinKatMalikleri/Assets/Golgelendirici` | URP gölgelendiricileri |
| `Sanat/*.blend` | Blender 5.2 kaynak modelleri (yüksek, düşük, iskeletli) |
| `Sanat/blender` | Modelleri, dokuları, yazı tipini ve sesleri üreten betikler |

## Durum

Unity editöründe ve iPhone simülatöründe denendi. Gerçek telefonda henüz denenmedi.
