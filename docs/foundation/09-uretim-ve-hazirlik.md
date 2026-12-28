# Üretim ve hazırlık

**Tarih:** 2026-12-27
**Yetki:** `By delegated authority on 2026-12-26`. Bağlayıcı üst belge: [00-omurga.md](00-omurga.md).
**Kapsam:** Ana planın Bölüm 14'ündeki D kolu: roller, iş sırası, emek, bütçe, ad, haklar, oyuncu testi.
**Yanındaki dosyalar:** [gelistirme-paketleri.csv](gelistirme-paketleri.csv) (iş listesi), [sablonlar/](sablonlar/) (beş hazır form).

## Proje sahibi için kısa özet

- Kodu ve ilk taslakları yapay zekâ ajanları yazar. Eğlence, anlaşılırlık, sanat onayı, hassas metin, para ve yayın kararı sende kalır. İşin hızını bilgisayar değil, senin inceleme süren belirler.
- İlk beş paket, sen kodlamaya "başla" deyince başlar. Temelleri `main`e almayı 27 Aralık 2026'da onayladın. Üçü hiçbir kurulum istemez.
- İnsanla ilk deneme kod yazılmadan yapılır: beş kişi, eldeki ekran taslaklarıyla. En büyük risk siyasetin anlaşılmamasıdır ve bunu öğrenmek ucuzdur.
- 1.0 için dürüst tahmin **425–1.135 çalışma günüdür**. Tek kişi ve tam zamanla bu yaklaşık 2 ile 5,5 yıl arasıdır. İçerik sayılarını tabana indirmek bunun yalnızca %5–6'sını kurtarır. Asıl kaldıraç çizimdir.
- **Depo herkese açık kalır; bu senin kararındır (26 Aralık 2026).** Hikâye, bütün metinler, veri, ekran taslakları ve karar kayıtları bugün de yarın da herkesçe okunur. Lisanslı ses, müzik ve katmanlı çizim kaynağı depoya hiç girmez; depo dışındaki özel klasörde durur. Oyun bu dosyalar olmadan da derlenir (Bölüm 7.1).
- Aynı adlı bir bilim kurgu romanı var. Aynı adlı oyun bulunmadı. Ad çalışma adı olarak kalır; mağaza sayfasından önce avukat bakar.

---

## 1. Kim ne yapar

### 1.1 Roller

Kayıtlardaki rol adları ayrı kişiler değildir. Her biri bir bakış açısıdır.

| Kayıtlardaki ad | Belgelerdeki öteki adı | Kim | Ne karar verir |
|---|---|---|---|
| Game Director | Proje sahibi | **Sahip** | Kilitli kararlar, kapsam, ton, "eğlenceli mi", kapı sonucu |
| Producer | Yapımcı | **Sahip** karar verir, ajan hazırlar | Para, sıra, sözleşme, takvim, dış kişiler |
| Systems/Combat Designer | — | Ajan yapar, **sahip** teslimde görür | `[T]` sayıları. Ajan yalnızca kabul ölçütleri geçmeye devam ediyorsa değiştirir |
| Technical Director | — | Ajan yapar, ikinci bir ajan inceler | Kod yapısı, araçlar, sürüm. Sürüm yükseltmeyi sahip onaylar |
| UX Lead | Arayüz sorumlusu | Ajan yapar, **sahip** oynayarak onaylar | Ekran düzeni, ret metinleri |
| QA reviewer | — | İşi yapmamış bir ajan + insan testçi | Paket geçti mi, kaldı mı |
| — | Sanat yönetmeni | **Sahip**; çizim için serbest çizer gerekirse Bölüm 3.5 | Her görselin son onayı, kendi çizdikleri dışında (kural 4) |
| — | Anlatı sorumlusu | **Sahip**; hassas metinde dış okur | Her cümlenin son hâli |
| — | Teknik sanat | Ajan | İçe aktarma, palet denetimi, manifest |
| — | Besteci, ses tasarımcısı | **Dış kişi** | Yok; öneri getirir |
| — | Tarih ve hassasiyet okuru | **Dış kişi** | Etiketli metinde "yayımlanamaz" diyebilir |
| — | Avukat, mali müşavir | **Dış kişi** | Ad, sözleşme, veri koruma, vergi |

**Dört kural.**

1. Bir işi yapan oturum o işi onaylamaz. İnceleyen ajan işi yapan konuşmayı görmez; yalnızca paketi ve farkı görür.
2. İki ajanın anlaşması insan onayı değildir. Kayıtta "ajan incelemesi" diye yazılır.
3. `[P]` kuralını ve omurganın on kararını yalnızca sahip değiştirir. Ajan önerisini karar kaydına değil, teslim notuna yazar.
4. Görseli sahip çizdiyse onaylayan başka bir insandır: portre ve dört hedef karede dış göz, öbürlerinde işi yapmamış bir çizer ya da dış göz, ayda bir toplu. O güne kadar görselin durumu `review` kalır.

### 1.2 Her zaman insan gözü isteyenler

| Konu | Neden | Kim bakar |
|---|---|---|
| Eğlence ve anlaşılırlık | Bot bunu ölçemez | İnsan testçi, sonra sahip |
| Bütün oyun metni, iki dilde | Derleyici yalnızca biçimi yakalar | Sahip |
| `slavery`, `colonial_violence`, `coercion`, `medical` etiketli metin | `01-dunya-ve-hikaye.md` Bölüm 10 | Dış okur, M5'ten önce |
| Her görselin son hâli; portre ve dört hedef karede her durumda bir dış göz | Yüz, el, tarih hatası, hak | Çizen sahip değilse sahip; çizen sahipse başka bir insan (1.1, kural 4) |
| Karışım ve müzik | Kulakla duyulur | Sahip |
| Gerçek Windows bilgisayarda bir tur | CI'da ekran kartı ve insan yok | Sahip |
| Para, hesap açma, sözleşme, silme, yayın, mağaza metni | Geri alınamaz | Sahip |

### 1.3 Bir paketin yolu

Durum iki yerde tutulmaz. **GitHub'daki PR durumun kendisidir**; ayrı bir pano açılmaz. PR başlığı paket kimliğiyle başlar: `M1-08 PCG32 ve rastgele akışlar`.

| Adım | Ne olur | Çıkış şartı |
|---|---|---|
| 1. Hazır | `depends_on` alanındaki paketler `main`'de. İş, [is-paketi-sablonu.md](sablonlar/is-paketi-sablonu.md) ile verilir | Dosya listesi ve ölçütler dolu |
| 2. Yapılıyor | Ajan önce kalan testi, sonra kodu yazar | Bütün ölçütler kendi makinesinde çalıştı |
| 3. İnceleme | İşi yapmamış bir ajan ölçütleri **yeniden çalıştırır** | Her ölçüt için komut ve çıktı PR'da |
| 4. Sahip bakışı | Sahip özeti okur, gösterimi çalıştırır, Bölüm 1.2'dekilere bakar | "Onay" veya tek tek geri dönüş |
| 5. Bitti | CI yeşil, `main`'e birleşti | — |

**Sınırlar.** Aynı anda en çok üç açık paket. Sahibin önünde en çok iki PR bekler; üçüncüsü varsa yeni paket başlamaz. Bir paket iki kez geri dönerse bölünür. Haftanın bir günü paket yoktur: oyun oynanır, dinlenir, evrak yapılır.

### 1.4 Bitti ne demek

| Tür | Bitti sayılması için hepsi gerekir |
|---|---|
| **Kod** | CSV'deki ölçütler çalıştırılıp gösterildi · üç platform yeşil · yeni ret kodunun iki dilde metni var · kayıt ve tekrar etkisi yazıldı · erişilebilirlik etkisi yazıldı · geçici dosya kalmadı |
| **İçerik** | `verify_foundation.py` sıfır hata, uyarıların her biri okundu · iki dil ayrı ayrı okundu · en az iki seçenek savunulabilir · hassas etiket doğru · oyunda bir kez görüldü (M2'den sonra) · metni kimin yazdığı ve kimin düzelttiği PR'da yazıyor |
| **Görsel** | Kaynak dosyada elle çizilmiş katman var · `tools/check_art.py` (M1-26) hata vermiyor: palet dışı ve yarı saydam piksel yok, boy ve ad doğru · 1280×800 ve 1920×1080'de ekranda görüldü (M3-03'ten önce taslak HTML'in ekran görüntüsü altında, `08` Bölüm 11.1) · gri tonda okunuyor · tarih listesi işaretli · [kaynak kaydı](sablonlar/varlik-kaynak-kaydi.md) dolu · onaylayan, çizen kişi değil |
| **Ses** | Kaynak ve lisans kayıtlı · döngüde tık sesi yok · tavanı aşmıyor · kritik sesin yazısı ekranda · kulaklık ve hoparlörde dinlendi |

"İyi görünüyor" ölçüt değildir. Kanıtı olmayan ölçüt geçmemiş sayılır.

---

## 2. İş sırası

### 2.1 M0'dan devreden kanıtlar

Ana planın M0 kapısı bazı şeyleri **çalışırken görmek** ister. Kâğıt bunların yerini tutmaz.

| Eksik kanıt | Nerede kapanır | O güne kadar |
|---|---|---|
| Mac'te üretilen Windows paketi gerçek bir Windows'ta açılıyor | M1-04: CI'da ekransız, ödünç bilgisayarda bir kez ekranla | M0'ın bu maddesi açıktır |
| Steam açık ve kapalıyken oyun açılıyor | M3-23 | M1 ve M2 Steam istemez |
| 864×408 dünya tuvali (güvenli alanı 640×360) ve net arayüz birlikte | M3-03 | Taslak HTML gösterir, motor göstermez |
| Dört hedef kare son kalitede | Çizim kolu, M3 ekranlarından önce | Yalnızca tarif ve istem taslağı var |

### 2.2 İlk beş paket

Beşinin de `depends_on` alanı `none`. Sıra, öğrenilecek şeyin büyüklüğüne göre kuruldu. **M1-26** (çizim denetimi betiği) de kimseyi beklemez; kod kolunun değil çizim kolunun ilk işidir ve ilk hedef kareden önce biter.

| Sıra | Paket | Boy | Neden bu sırada | Kurulum |
|---:|---|---|---|---|
| 1 | **M1-05** M0 kanıtının dondurulması | S | Sonraki her şey bu örneklerle karşılaştırılır. Önce taş yerine konur | Yok |
| 2 | **M1-04** Mac'ten Windows'a paket denemesi | M | "Hayır" çıkarsa planı en çok değiştiren soru budur. Gerçek bir Windows'ta da açılırsa M0'ın eksik kanıtını kapatır | İki Godot sürümü, dışa aktarma şablonları ve .NET; sahip kurar |
| 3 | **M1-02** Determinizm başvuru değerleri | S | C# yazılmadan doğru cevap belli olur | Yok |
| 4 | **M1-03** Komut, olay ve ret kodu kataloğu | M | Kod, ekran ve bot aynı sözlüğü kullanır | Yok |
| 5 | **M1-01** Depo iskeleti | M | İlk oyun kodu budur; Bölüm 9'daki karar çıkmadan birleşmez | .NET, sahip kurar |

M1-05'ten önce bu klasördeki temeller `main`'de olmalıdır. Sahip birleşmeyi 27 Aralık 2026'da onayladı (DEC-PRODUCTION-012). Dondurulacak dosyaların hepsi o birleşmenin içindedir.

**Sahibin ilk hafta işleri.**

1. Resmî sayfalarından kurmak: .NET SDK 10.0.405, Godot 4.8 ve 4.7.2'nin .NET sürümleri ile ikisinin .NET dışa aktarma şablonları. İkinci sürüm yedektir; 4.8 denemede çökerse aynı gün denenir.
2. `main` dalını korumaya almak.
3. Deneme için bir Windows bilgisayar bulmak (ödünç olur).
4. T0 denemesi için beş kişi çağırmak (Bölüm 8).
5. Depo dışında özel klasörü açmak ve iki şifreli diske yedeğini kurmak (Bölüm 7.1). İlk çizim kaynağı veya lisanslı ses gelmeden hazır olur.
6. Beş kişinin ve Harrow'un ten ve saç önerisini (`02` Bölüm 1), altı kaptan gövdesini (`02` Bölüm 9) onaylamak ya da değiştirmek. Onaydan önce bu kişilerin büstü ve jetonu çizilmez; ikinci hedef kare Baptiste olduğu için bu iş çizimden önce biter.

### 2.3 Yan yana yürüyenler

| Dönem | Kod kolu | Çizim ve ses kolu | Yazı kolu | İnsan kolu |
|---|---|---|---|---|
| M1 | İlk beş, sonra M1-06 ile M1-07. Ardından M1-08, M1-09, M1-12 yan yana | Önce M1-26. Sonra dört hedef kare: önce deniz, sonra Baptiste | Yazılmış ilk partiyi insan okur: en az 25 olay, 10 sahne, 4 temas | T0 |
| M2 | Dört dal birlikte açılır: savaş M2-01, defter M2-12, Maddeler M2-16, siyaset M2-18. Yanında M3-01, M3-02 ve altyapı | Jeton ve simgeler, gemiler, büstler, kart resimleri. İlk ses örnekleri | M4 sayılarına doğru | T1, T2 |
| M3 | M3-08…M3-21 ekranları. M2-42 bitmeden başlamaz | Öncelik 1 satırların kalanı | Hataları düzeltme, yeni metin yok | T3, T4 |
| M4 ve sonrası | M3 kapısından sonra yazılacak paketler | İkinci ve üçüncü bölge | Hedeflerin kalanı | T5, dış okurlar |

Kollar ajanlar için yan yanadır, sahip için değildir. Üç kol da aynı kişinin incelemesini bekler; bu yüzden Bölüm 3'te günler **toplanır**.

En uzun bağımlılık zinciri 40 pakettir (M1-01'den M3-28'e). Yani sınırsız yardım bile kodu 111–273 günden en çok 48–117 güne indirir.

### 2.4 Kapılar

Ölçütler ana planın Bölüm 8'indedir ve değişmez. Tablo yalnızca soruyu ve "hayır" cevabının sonucunu yazar.

| Kapı | Cevapladığı soru | Kim cevaplar | Cevap hayırsa |
|---|---|---|---|
| **M1** | Aynı tohum ve aynı hamleler her bilgisayarda aynı turu veriyor mu? | CI (M1-25) | M2 başlamaz. İlk ayrılan komut bulunur. Ölçüt gevşetilmez |
| **M2** | Bütün tur ekransız, kilitlenmeden bitiyor mu? | 10.000 tohum (M2-42) | Ekran kodu başlamaz. Kilitlenen durum için sözleşme düzeltilir |
| **M3** | Yeni bir insan oyunu anlıyor ve altı görevi bitiriyor mu? | 20 yeni oyuncu (M3-28) | M4 başlamaz. Önce ekran düzelir, sonra 20 yeni kişiyle yeniden bakılır. İkinci kez kalırsa kural sadeleşir (Bölüm 8.6) |
| **M4** | Oyun insanla da dengeli ve 75–110 dakika mı? | 24 dış testçi + botlar | Yeni içerik durur. Tek sayı değiştirilir, yeniden ölçülür |
| **M5** | 1.0 içeriğini bu bütçeyle bitirebilir miyiz? | Sahip, sayımla | Bölüm 3.6'daki kısma sırası uygulanır, karar kaydına yazılır |
| **M6** | Demo ve mağaza oyunun gerçeğini mi gösteriyor? | Sahip, dış okur, Valve incelemesi | Sayfa yayına alınmaz. Yanlış iddia silinir, tarih kayar |
| **M7** | Bu yapımı geri alabilir ve destekleyebilir miyiz? | Test matrisi ve geri alma provası | Çıkış ertelenir. P0 veya P1 hatayla çıkılmaz |

Her kapıda oynanabilir bir yapım ve yazılı bir "neyi kestik" satırı bulunur. Kapı üst üste iki kez kalırsa yeni iş açılmaz; önce proje küçültülür.

---

## 3. Emek

### 3.1 Hesabın dayanağı

`gelistirme-paketleri.csv` gün vermez; S, M, L verir. Gün çevirisi bu belgenin **varsayımıdır**, ölçülmedi. Birim **sahip günüdür**: 5 odaklı saat. Ajanın çalışma süresi sayılmaz; sahibin verme, okuma, çalıştırma, geri gönderme ve onaylama süresi sayılır.

| Boy | İyi gider | Kötü gider |
|---|---:|---:|
| S | 0,5 gün | 1 gün |
| M | 1 gün | 2,5 gün |
| L | 2 gün | 5 gün |

**Düzeltme kuralı.** İlk beş paketin (2 S + 3 M) iyi hâli 4 gün, kötü hâli 9,5 gündür. Beşi bitince gerçek gün bu sayılarla karşılaştırılır ve kod satırları aynı oranda düzeltilir. O güne kadar aşağıdaki tablo tahmindir.

### 3.2 Kod: M1, M2, M3

| Aşama | Paket | İyi | Kötü |
|---|---|---|---|
| M1 | 10 S, 14 M, 2 L | 5 + 14 + 4 = **23** | 10 + 35 + 10 = **55** |
| M2 | 1 S, 28 M, 14 L | 0,5 + 28 + 28 = **56,5** | 1 + 70 + 70 = **141** |
| M3 | 4 S, 19 M, 5 L | 2 + 19 + 10 = **31** | 4 + 47,5 + 25 = **76,5** |

M4 ve sonrasının paketi henüz yok. Yalnızca ilki bellidir: T5'in yerel ölçüm dosyasını yazan `ITelemetrySink` (`07` TK-11); hiçbir M3 paketi onu yapmaz. Sayı benzetmeyle: M4 20–30, M5 15–25, M6 10–15, M7 8–12 paket. İyi hâlde paket başına 1, kötü hâlde 2,5 gün.

### 3.3 Çizim ve ses

Satır sayısı `ilk-dilim-varlik-listesi.csv` dosyasından, birim süreler varsayımdır.

| Yöntem | Birim gün | M3 (öncelik 1) | Gün |
|---|---:|---:|---:|
| Yapay zekâ taslağı + elle temizlik | 0,5–1,5 | 47 | 23,5–70,5 |
| Elle piksel, olay eşyası dışında | 0,75–2 | 31 | 23,3–62 |
| Elle vektör (simge takımları) | 0,25–0,75 | 23 | 5,8–17,3 |
| Kütüphane sesi ve yazı tipi | 0,1–0,25 | 18 | 1,8–4,5 |
| Kendi kaydımız olan ses | 0,15–0,4 | 13 | 2–5,2 |
| Müzik: tarif, dinleme, düzeltme (besteleyen dış kişi) | 2–5 | 3 | 6–15 |
| Motorun çizdikleri: tema, gece karartması, on iki olay sahnesinin yerleşimi | 0,5–1 | 3 | 1,5–3 |
| Olay eşyası; listede 8 satır, 20 parça. Sayı parçadır | 0,15–0,4 | 20 | 3–8 |
| **M3 toplamı** | | | **67–185** |

M4 için 32–90 gün: öncelik 2 satırlar (kalan 28 olay eşyası dâhil), üçüncü liman, ikinci bölge, 14 kart resmi, bir gövde. M5 ve M6 için 33–94 gün: üç liman, üçüncü bölge, 24 kart resmi, bir gövde, sekiz boya türü, dört kaptan, dört temas portresi, bitiş ekranları, kalan müzik.

### 3.4 Yazı

Taslağı ajan yazar. Süre, sahibin iki dilde okuyup düzeltmesi ve denemesidir. 26 Aralık 2026'da taslağı duranlar:

| İçerik | Taslağı var | Hedef | Kalan |
|---|---:|---:|---:|
| Olay | 47 | 144 | 97 |
| Zincir | 3 | 24 | 21 |
| Temas | 10 | 20 | 10 |
| Mürettebat sahnesi | 42 | 40 | 0 |
| Toparlanma sahnesi | 12 | 14 | 2 |
| Gözlem | 24 | 30 | 6 |
| Kapanış | 21 | 24 | 3 |
| Savaş kartı | 36 | 108 | 72 |
| Düşman | 8 | 14 | 6 |
| Ekipman | 8 | 32 | 24 |
| Madde | 12 | 27 | 15 |
| Sözlük terimi (27 Aralık'ta yazıldı) | 85 | 85 | 0 |

Mürettebat sahnesinde hedef 40, taban 30 olarak kalır; yazılan 42 kabul edildi. Fazla olan ikisi (`scene.rooke_number_118`, `scene.baptiste_kofis_ear`) zincirlerin devam sahnesidir, sıradan sahne havuzuna girmez. Sistem ekranlarının satırları (`system_texts.json`) hedef sayıya girmez ama okunacak metindir. Sözlüğün (`glossary.json`) iki dilde okunması yarım günden azdır; aşağıda ayrı satırı yoktur, "ilk insan okuması" satırının içindedir. Güncel sayıyı `python3 tools/verify_foundation.py` gösterir.

**Taslağın var olması bu süreyi azaltmaz**, çünkü hiçbirini henüz insan okumadı. Aşağıdaki hesapta kart, düşman, ekipman ve Maddede yazılmış olanlar düşülmüştür; öbürlerinde hepsi yeniden okunur.

| İçerik | Okunacak ve denenecek | Birim, dakika | Gün |
|---|---:|---:|---:|
| Olay | 144 | 20–45 | 9,6–21,6 |
| Mürettebat sahnesi | 42 | 40–90 | 5,6–12,6 |
| Zinciri baştan sona deneme | 24 | 30–60 | 2,4–4,8 |
| Temas | 20 | 20–40 | 1,3–2,7 |
| Toparlanma, gözlem, kapanış | 68 | 5–30 | 2–4 |
| Kart (metin ve denge) | 72 | 30–75 | 7,2–18 |
| Düşman | 6 | 180–420 | 3,6–8,4 |
| Madde | 15 | 60–150 | 3–7,5 |
| Ekipman | 24 | 30–75 | 2,4–6 |
| Yazılmış metnin ilk insan okuması | — | — | 1,4–2,3 |
| **Toplam** | | | **39–88** |

Aşamalara dağılımı: M3 6–12, M4 11–26, M5 13–30, M6 9–21 gün. İnsan okumasından geçmiş olay sayısı: M3'te 25, M4'te 68, M5'te 116, M6'da 144.

**Hacim.** Şemadaki sınırlar dolarsa olay, sahne, temas, toparlanma, gözlem, zincir ve kapanış metni dil başına 49.300 sözcüktür (olay 213, sahne 288 sözcük). Gerçekte %70'i beklenir. İki dil birlikte 69.000–98.600 sözcük eder. Dikkatli okuma saatte 1.500–2.500 sözcüktür ([EFA](https://www.the-efa.org/rates/): saatte 6–10 sayfa, sayfa 250 sözcük); bir tam okuma 5,5–13 gün sürer. M6'da bir kez daha, oyunun içinde okunur.

### 3.5 Toplam

| Aşama | Kod | Çizim, ses | Yazı | İnsan testi ve dış okur | Mağaza | **Toplam gün** |
|---|---:|---:|---:|---:|---:|---:|
| M1 | 23–55 | M3'te sayıldı | M3'te sayıldı | 2–3 | — | **25–58** |
| M2 | 56,5–141 | M3'te sayıldı | M3'te sayıldı | 4–6 | — | **61–147** |
| M3 | 31–76,5 | 67–185 | 6–12 | 15–34 | — | **119–308** |
| M4 | 20–75 | 32–90 | 11–26 | 17–39 | — | **80–230** |
| M5 | 15–62,5 | 23–66 | 13–30 | 5–10 | — | **56–168** |
| M6 | 10–37,5 | 10–28 | 14–34 | 3–6 | 23–55 | **60–160** |
| M7 | 8–30 | — | — | 15–35 | — | **23–65** |
| **1.0** | **164–478** | **132–369** | **44–101** | **61–133** | **23–55** | **≈425–1.135** |

**Takvim.** Haftada 4 üretim günüyle: 425 ÷ 4 ≈ 106 hafta, 1.135 ÷ 4 ≈ 284 hafta. Yani yaklaşık **2 ile 5,5 yıl**. Haftada 2 günle iki katı. M3 kapısına kadar 205–513 gün, yani 1–2,5 yıl.

**Belirsizliği ne yaratıyor.**

1. Çizimin elle kısmı. Taslak iki dakikada çıkar; yüz, el, ip ve tutarlılık günler alır.
2. Sahibin inceleme hızı. Ajan sayısını artırmak bunu hızlandırmaz.
3. M3 insan testinin sonucu. Siyaset anlaşılmazsa üç ekran yeniden yapılır.
4. M4 sonrasının paketi yok; o satırlar benzetmedir.

**Bu ekibe açıkça ağır gelen yer.** 1.0 listesi tek kişi için ağırdır. Ağırlığın adı "144 olay" değildir. En ağır iki parça kod (yaklaşık %40) ve çizimdir (yaklaşık %32). Yazının günü az görünür, ama riski gün değildir: 144 olayın birbirine benzememesi gerekir, bunu da yalnızca okuyan insan görür.

**Kaldıraç: çizer.** Çizimi serbest çalışan biri yapar, sahip yalnızca yönetirse (çizim gününün %15–20'si) toplam 310–840 güne iner. Karar şudur: dört hedef kare önce eldeki yöntemle denenir. Dört kare 12 sahip gününü aşarsa veya iki kez onaydan dönerse, M3'ün geri kalan çizimi ücretli bir çizere verilir. Çizer önce iki parçalık ücretli deneme yapar.

### 3.6 Kısma sırası

Hedefler değişmedi. Bu sıra ancak bir kapıda, karar kaydıyla uygulanır. Tabanın altına inmek ayrı karar ister. Kural: çok gün kazandıran ve siyasete az dokunan önce gider.

| Sıra | Ne | Hedef → taban | Kazanılan gün | Kaybedilen |
|---:|---|---|---:|---|
| 1 | Savaş kartı ve resmi | 108 → 84 | 8,4–24 | Deste çeşidi |
| 2 | Bölge ve liman birlikte | 3 → 2, 6 → 4 | 4,2–11,8 | Rota çeşidi |
| 3 | Düşman | 14 → 10 | 3,4–8,6 | Karşılaşma çeşidi |
| 4 | Ekipman | 32 → 24 | 0,8–2 | Donanım seçimi |
| 5 | Olay | 144 → 108 | 2,4–5,4 | Tekrar artar; önce tekrar ölçülür |
| 6 | Temas | 20 → 16 | 0,3–0,5 | — |
| 7 | Zincir | 24 → 18 | 0,6–1,2 | Uzun sonuçlar |
| 8 | Madde | 27 → 20 | 1,4–3,5 | Kural çeşidi |
| 9 | Mürettebat sahnesi | 40 → 30 | 1,3–3 | Oyunun kalbi; en son |
| | **Hepsi** | | **23–60** | |

- Gözlem, toparlanma sahnesi ve son yazısı bu sıraya girmez, kazandıracağı gün hesaplanmadı. Tabanları 20, 7 ve 9'dur (DEC-SCOPE-004).
- Bölge kesilirse **Rüzgârüstü Geçidi**, Port Royal ve Petit-Goâve ile birlikte gider. Sebep: dört çıkışın hepsi kalan limanlarla çalışır. Karolina kesilirse "Haritada Olmayan Kıyı" çıkışı limansız kalır.
- Beş ana karakter, bölüşme ekranı, oylama ekranı ve iki kayıp hiçbir koşulda kesilmez.
- Hepsini tabana indirmek toplamın yalnızca %5–6'sını kurtarır. Takvim bununla kurtulmaz. Takvimi çizer tutmak, öncelik 2 çizimleri bırakmak ve kapıda durabilmek kurtarır.

---

## 4. Risk listesi

Haftalık oynama gününde bu tabloya bakılır. Tetik çekilince sağdaki iş o hafta yapılır.

| # | Risk | Erken işaret | Önlem | Tetik ve yapılacak iş |
|---:|---|---|---|---|
| 1 | **Siyaset anlaşılmıyor.** Oyuncu "durduk yere indirildim" der | T0'da beş kişiden ikisi oy çubuğunu yanlış okur | Kod yazılmadan T0. Her sayıda "Neden değişti?". Kaybetmeden önce en az iki uyarı | T3'te 10 kişiden 7'den azı sebebi söylerse: yeni ekran durur, Bölüm 8.6 uygulanır |
| 2 | **Savaş eğlenceyi yutuyor.** Oyun kart savaşına döner | Botta kazanan tur ortalama 4'ün biraz üstünde tam savaş yapıyor (güncel sayı `04` Bölüm 9), hedef 2–4. Oyuncu tek anı olarak savaşı anlatır | Vazgeçme ve kovalamaca seçeneği, savaşın her sonucu bölüşmeye gider | T3'te 10 kişiden 7'si yalnızca savaşı anlatırsa veya tam savaş sürenin %40'ını aşarsa: temas sayısı 4'ten 3'e iner, kovalamacanın getirisi artar |
| 3 | **Yazı hacmi ve tekdüzelik.** 144 olay aynı olayın 144 kılığı olur | Aynı ailede üç olay aynı iki sütunu sınar. Sahip bir metni ikinci kez okuyamaz | 16'lık aile dağılımı. Metin parti parti yazılır; bir partiyi insan okumadan sonraki başlamaz | Okunan ilk 25 olaydan 5'i baştan yazılmak zorunda kalırsa yeni taslak durur, yazım tarifi düzelir. M4'te oyuncuların %30'u "bunu gördüm" derse o aile yeniden yazılır |
| 4 | **Yapay zekâ destekli görsel kabul görmez.** Oyuncu tepkisi, tutarsız üslup, zayıf hak | Dört hedef kare farklı ellerden çıkmış gibi durur. Testçi sormadan "bu yapay zekâ mı" der | Yalnızca taslak, elle yeniden çizim, tam kayıt, mağazada açık bildirim | Dört kare iki kez dönerse veya 12 günü aşarsa çizer tutulur. Portreler her durumda ilk elle çizilenlerdir |
| 5 | **Mac'te yapılan oyun Windows'ta açılmaz** | M1-04'te on denemeden biri hatalı kapanır | Deneme en başta. Üç platformda CI. M3'ten sonra haftalık paket | M1-04 kalırsa paket yalnızca Windows çalıştırıcısında üretilir. O da kalırsa Godot 4.7.2'ye inilir |
| 6 | **Güncelleme eski kayıtları bozar** | Altın tekrarın özeti sürüm artmadan değişir | Kimlik silinmez, göç saf fonksiyondur, iki yedek ve karantina | Test yapımından sonra tek bir testçinin turu açılmazsa sürüm geri çekilir, göç yazılmadan yenisi verilmez |
| 7 | **Hassas tarih yanlış anlatılır.** Kölelik süs veya oyun aracı olur | Bir metin insanı `cargo` veya sayı gibi anlatır. Etiket unutulur | Bağlayıcı politika, etiket, dış okur, dış çizim gözü | Dış okurun "yayımlanamaz" dediği metin o gün çıkarılır. Okur bulunamazsa etiketli içerik 1.0'a girmez |
| 8 | **Tek kişilik darboğaz.** Hastalık, bıkkınlık, tek bilgisayar | Üç hafta üst üste birleşen paket yok. Sahibin önünde üç PR birikir | Haftada bir gün paketsiz, iki PR sınırı, her şey depoda ya da özel klasörde, özel klasörün haftalık iki yedeği, erişim listesi kapalı zarfta | Üç hafta boş geçerse yeni kol açılmaz, en küçük oynanabilir hedefe inilir. Kapı üst üste iki kez kalırsa proje küçültülür |
| 9 | **Bot dengesi insanda tutmaz** | Botla geçen bazı ölçütler sınıra yakındır: rastgele oyuncunun kazanma payı (R2), indirilmenin kayıplar içindeki payı (R4), 5–7 seferde biten zaferler (R7), korkak tarzın kazanma payı (R8), Donanma Korveti'nin sertliği (C2), yetkin oyuncunun zor gemiye karşı kaybı (C3); raporlanan R10 da bandın alt ucundadır. Güncel sayılar `04` Bölüm 1 ve `03` Bölüm 8'dedir. Madde değişikliği, tek tek kart ve ekipman tur simülasyonunda yoktur | Rapor başlığında "bot" yazar. Sayılar kodda değil veride. Her veri değişiminde yeniden ölçüm | M4'te insan kazanma oranı %40–60 dışına düşerse yeni içerik durur; `04` Bölüm 9.8 sırasıyla tek sayı oynatılır |
| 10 | **Kimse oyunun varlığını bilmez** | M3'ten sonra gösterilecek üç iyi görüntü yok | M3 kapısından sonra ayda iki kısa oyun içi görüntü. Mağaza sayfası çıkıştan aylar önce. Next Fest hakkı tek seferdir, hazır demo beklenir | Sayfa açıldıktan 8 hafta sonra istek listesi artışı durduysa tanıtım görselleri ve ilk cümle değişir, çıkış tarihi verilmez |

---

## 5. Bütçe kaydı

Rakam yalnızca okunabilen bir fiyat sayfası varsa yazıldı. Hepsi 26 Aralık 2026'da okundu. Vergi ve lira karşılığı ödeme günü eklenir. **İlk zorunlu harcama dört hedef karede çıkar:** Aseprite ve bir ay Scenario. Ondan önceki kod işi para istemez.

| Kalem | Ne zaman | Tutar | Kaynak ve not |
|---|---|---:|---|
| Godot, .NET, Krita, Inkscape | Şimdi | 0 | Özgür yazılım |
| Yapay zekâ ajanı aboneliği | Sürüyor | sahibin faturasından | Buraya hesap bilgisi yazılmaz |
| Aseprite | Dört hedef kare | 19,99 USD, bir kez | [Steam sayfası](https://store.steampowered.com/app/431730/Aseprite/), ABD fiyatı. Bölge fiyatı 10,99 USD göründü |
| Scenario Max | Yalnızca taslak aylarında | 75 USD/ay | [Fiyat sayfası](https://www.scenario.com/pricing). 4 ay varsayılırsa 300 USD. Çizim bitince kapatılır |
| Retro Diffusion | Gerekirse | 5 USD'den başlayan yükleme; Aseprite eklentisi 65 USD | [Fiyat sayfası](https://www.retrodiffusion.ai/) |
| Özel klasör için iki şifreli dış disk | İlk lisanslı ses veya çizim kaynağından önce | teklif alınacak | Depo açık kaldığı için GitHub'a ödeme gerekmez: standart CI çalıştırıcıları ve `main` koruması açık depoda ücretsizdir ([planlar](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)) |
| Yazı tipleri | Hazır | 0 | İkisi de OFL |
| Ses kütüphanesi | M2–M3 | 0 ile başla | [Sonniss GDC paketi](https://sonniss.com/gameaudiogdc) ücretsiz ve ticari kullanıma açık. Eksik kalan için teklif alınacak |
| Müzik | M3'te 8–14 dosya, M6'ya kadar 30–45 dakika | teklif alınacak | Üç besteciden, aynı kısa örnekle |
| Serbest çizer | Bölüm 3.5'teki tetik | teklif alınacak | Önce iki parçalık ücretli deneme |
| Hassasiyet okuru | M4 sonu, M5'ten önce | teklif alınacak | Ölçü: [EFA 2026 tablosu](https://www.the-efa.org/rates/) sözcük başına 1,2–1,5 sent, iş başına ortanca 300 USD. Üye anketidir, teklif değildir |
| Tarih okuru (denizcilik, 1716–1718) | M3'ten önce kısa bakış, M5'te tam | teklif alınacak | Üniforma, bayrak, gemi, Nassau |
| İngilizce dil düzeltmesi | M6 | teklif alınacak | Aynı tabloya göre sözcük başına 2–2,7 sent. 45.000–60.000 sözcükte 900–1.600 USD eder |
| Türkçe dil düzeltmesi | M6 | teklif alınacak | Aynı metin, ayrı editör |
| Windows bilgisayar | M1-04 ödünç, M3-26 zorunlu | teklif alınacak | İkinci el; Intel UHD 620 sınıfı, 8 GB. Güçlü makine işe yaramaz, zayıfı gerekir |
| Steam Deck | M4 | teklif alınacak | Resmî sayfada fiyat okunamadı. Arama özetinde 789 USD (512 GB) göründü, doğrulanmadı |
| Apple geliştirici üyeliği | M5 | 99 USD/yıl | [Apple](https://developer.apple.com/programs/). Steam yeni macOS oyunlarında Apple'ın yazılım onayını ([notarization](https://partner.steamgames.com/doc/store/application/platforms)) istiyor |
| Windows imza sertifikası | M5 | teklif alınacak | Okunan sayfada fiyat boştu |
| Steam ürün ücreti | M5 | 100 USD | [Valve](https://partner.steamgames.com/doc/gettingstarted/appfee). Geri verilmez; 1.000 USD düzeltilmiş gelirden sonra mahsup edilir |
| Marka araştırması ve avukat | M5, mağaza sayfasından önce | teklif alınacak | ABD başvurusu yapılırsa resmî harç sınıf başına [350 USD](https://www.uspto.gov/learning-and-resources/fees-and-payment/uspto-fee-schedule) |
| Sözleşme ve veri koruma avukatı | T1'den önce izin formu; ilk serbest çalışandan önce sözleşme | teklif alınacak | İkisi birden tek görüşmede sorulur |
| Mali müşavir | Steam kaydından önce | teklif alınacak | Şirket türü, gelir, stopaj |
| Beklenmeyen | Her zaman | taahhüt edilen tutarın %20'si | Ayrı satırda durur, izinsiz kullanılmaz |

**Bugün rakamı bilinenler:** Aseprite 19,99 + Scenario 300 + Retro Diffusion 70 + Apple 99 + Steam 100 = yaklaşık **589 USD**. Asıl bütçe bu değildir; müzik, çizer, okur, editör ve avukat teklifleridir. Sahip M3 kapısından önce bir üst sınır yazar. Sınır yazılmadan sözleşme imzalanmaz.

### 5.1 Mağaza sayfasından önce sahibin vereceği üç karar

Üçü de **açıktır**. Ortadaki sütun karar değil, sahip karar verene kadar kullanılan varsayımdır.

| Karar | Bugünkü varsayım | En geç |
|---|---|---|
| Satış fiyatı | 14,99–24,99 USD arası. Dayanağı yalnızca dört benzer oyunun Steam'deki indirimsiz ABD fiyatıdır (27 Aralık 2026): [Slay the Spire](https://store.steampowered.com/app/646570/) 24,99, [Griftlands](https://store.steampowered.com/app/601840/) 19,99, [Pirates Outlaws](https://store.steampowered.com/app/1046300/) 19,99, [Sunless Sea](https://store.steampowered.com/app/304650/) 18,99. Satış tahmini değildir. Lira ve öbür bölge fiyatları ayrıca seçilir | M5, mağaza sayfasından önce |
| Yaş derecesi ve olgun içerik bildirimi | Bildirim yapılır. Konular oyundaki içerik notuyla aynıdır (`system_texts.json` `content_note`): deniz savaşı, yaralanma, ölüm, kölelik, sömürge şiddeti, zorlama; cinsel şiddet ve kan gösterisi yok. Dereceyi burada tahmin etmeyiz: Steam içerik formunun cevaplarından çıkar ([Valve](https://partner.steamgames.com/doc/gettingstarted/contentsurvey)). Formu sahip gönderir | M5, form incelemeden önce dolu olmak zorundadır |
| Başarımlar | Liste yoktur. Arayüzü `07` TK-13'te hazırdır; başarım güç vermez. Ya liste yazılır ya da 1.0 başarımsız çıkar | M5'in başı |

---

## 6. Ad kontrolü

**Karar: ad çalışma adı olarak kalır. Bir marka avukatı bakmadan mağaza sayfası, logo ve duyuru yapılmaz.**

| Bulunan | Ne | Nasıl okundu | Ağırlığı |
|---|---|---|---|
| *Captain's Share* (Nathan Lowell) | Bilim kurgu romanı, "Trader's Tale" dizisinin beşinci kitabı; sesli kitap ve bölümlü yayını da var. 2010 Parsec ödülü | [Wikipedia yazar sayfası](https://en.wikipedia.org/wiki/Nathan_Lowell) okundu; baskı ve ses bilgisi arama özetinden | **Orta.** Aynı ad, başka tür ürün. Dizinin öteki kitapları da "Share" ile biter (*Quarter Share*, *Owner's Share*). Oyun uyarlaması bulunmadı. Aramada kitap önde çıkar |
| Aynı adda oyun | Steam aramasında yok. itch.io, BoardGameGeek ve Kickstarter için web aramasında yok | Steam arama sayfası okundu; bir sonuç tercih ayarıyla gizliydi. Ötekiler arama özetinden | Düşük, ama kesin değil |
| Benzer adlı oyunlar | *Captain!* adlı bir korsan oyunu gibi "Captain" içeren çok sayıda ad | Arama özeti | Düşük. Bulunabilirliği zorlaştırır |
| Marka kaydı | Tam ad için kayıt görünmedi. CAPTAIN'S CLUB, CAPTAIN'S CHOICE, CAPTAIN'S RULE gibi kayıtlar var | Yalnızca web araması. ABD, AB, WIPO ve TÜRKPATENT sicilleri **doğrudan sorgulanmadı** | Bilinmiyor. Avukatın işi |
| Türkçe "Kaptanın Payı" | Kitap, oyun veya film bulunmadı | Arama özeti | Düşük |

**Neden hemen değiştirmiyoruz.** Ad oyunun ta kendisidir: ekrandaki en önemli sayının adı. Steam, ad değişikliğine sayfa ön incelemeden geçene kadar izin veriyor, sonra destek onayı gerekiyor ([Valve](https://partner.steamgames.com/doc/store/editing/name)). Yani karar için M5'e kadar zaman var.

**Avukata sorulacaklar.** Bir roman dizisinin adı oyun adına engel olur mu? Oyun yazılımı sınıfında ABD, AB, Birleşik Krallık ve Türkiye'de kayıt var mı? Ad tanımlayıcı sayılır mı, korunabilir mi? Alt başlık durumu değiştirir mi?

**O güne kadar.** Logo çizilmez; `ui_wordmark_temp` geçici kalır. Kod ad alanı ve kayıt klasörü (`TheCaptainsShare`) ad değişse de değişmez, böylece kayıtlar bozulmaz. Sahip iki yedek ad düşünür ve avukata üçünü birden götürür.

---

## 7. Haklar ve yapay zekâ

Bu bölüm hukuki görüş değildir. Okunan metinler yanında yazar.

### 7.1 Varlıklar

1. Kaynağı veya lisansı boş dosya oyuna girmez. Her görsel ve ses için [varlik-kaynak-kaydi.md](sablonlar/varlik-kaynak-kaydi.md) doldurulur.
2. "İnternette buldum", "eğitim amaçlı", "yalnızca ticari olmayan" lisanslar kabul edilmez. Kamu malı ve CC0 kabul edilir. CC BY, künyeye yazılırsa kabul edilir.
3. Referans resmi yalnızca bakmak içindir. Müze fotoğrafı üstünden çizilmez.
4. Lisans metni, indirildiği gün kaynak dosyanın yanına kopyalanır. Lisans sonradan değişirse elde kanıt kalır.
5. **Depo herkese açıktır ve öyle kalacaktır.** Bu, proje sahibinin 26 Aralık 2026 tarihli kendi kararıdır; ajanlar bunu değiştirmeyi önermez. Açık depoya konan dosya dağıtılmış sayılır. Sonniss lisansı kütüphane dosyalarını paylaşmayı yasaklıyor ([metin](https://sonniss.com/gdc-bundle-license/)); başka bir kütüphaneden ses alınırsa lisansı önce okunur ve kayda geçer.

**Ne nerede durur**

| Herkesin gördüğü depo | Depo dışındaki özel klasör |
|---|---|
| Kod, araçlar, testler | Lisanslı ses dosyaları |
| Hikâye, karakterlerin sırları, bütün olay ve sahne metinleri, iki dilde | Bestecinin müziği ve müzik proje dosyaları |
| Oyunun bütün sayıları ve kuralları | Katmanlı çizim kaynağı (Aseprite, Krita, Inkscape) ve yapay zekâ taslakları |
| Ekran taslakları, belgeler, karar kayıtları, bu bütçe | Lisansı ya da sözleşmesi açık dağıtıma izin vermeyen her çıktı, girerse ticari yazı tipi |
| Temizlenmiş çizim çıktısı, lisansı izin veriyorsa | Sözleşme, fatura, fiyat teklifi, avukat yazısı |
| Özel dosyaların manifest satırı, lisans kaydı ve SHA-256 özeti | İnsan testinin formları, kayıtları, kod listesi |

- **Açıkça söylemek gerekir:** oyunun sonları, sırları ve taslak metinleri çıkıştan önce isteyen herkesçe okunabilir. Depoya bir kez giren metin, sonradan silinse de geçmişte ve kopyalarda kalır.
- Depoda bir kullanım lisansı dosyası yoktur. Yani herkes okuyabilir, ama kimseye kullanma izni verilmiş değildir. Bu cümlenin hukuki ağırlığını avukat söyler.
- Oyun özel klasör olmadan derlenir ve açılır; eksik dosyanın yerine yer tutucu geçer. Sürüm yapımı yer tutucuyla çıkmaz. Klasör düzeni `08` Bölüm 11.2'de, derleme kuralı `07` TK-12'dedir. Bunu paket M3-22 kurar.
- Özel klasör git'te değildir. Haftada bir, iki ayrı şifreli diske yedeklenir; biri evin dışında durur.

### 7.2 Yazı tipleri

Libre Caslon Text ve Atkinson Hyperlegible Next, OFL lisanslıdır. Programla birlikte satılabilir, tek başına satılamaz ([OFL](https://openfontlicense.org/how-to-use-ofl-fonts/)). Telif satırı ve lisans metni pakette ve künye ekranında bulunur. Yazı tipi dosyası değiştirilmez. Yeni yazı tipi eklemek karar ister.

### 7.3 Müzik ve ses

- Üç hak ayrı ayrı yazılır: beste, icra, kayıt (master).
- Besteci bir meslek birliğine üyeyse, imzadan önce söyler. Bunun oyuna etkisini avukat söyler.
- Hazır denizci şarkısı ezgisi kullanılmaz. "Eski şarkı, herkesindir" varsayımı kanıt ister.
- Müzikte ve seste üretken yapay zekâ yoktur. Besteci bunu yazılı olarak kabul eder.

### 7.4 Yapay zekâ

`DEC-ART-002` ve omurganın 8. kararı bağlayıcıdır.

| Alan | Yapay zekâ | Şart | Mağazada bildirilir mi |
|---|---|---|---|
| Kod ve araçlar | Evet | İnceleme ve test | Hayır; form geliştirme verimliliği araçlarıyla ilgilenmediğini yazıyor |
| Görsel | Yalnızca taslak | Elle yeniden çizim, tam kayıt | **Evet** |
| Oyun metni ve çevirisi | Taslak | Sahip iki dilde düzeltir, kim yazdı ve kim düzeltti PR'da durur | **Evet** |
| Ses, müzik | Hayır | — | — |
| Oyun çalışırken | Hayır | — | — |

**Valve ne istiyor.** İçerik formunun ayrı bir yapay zekâ bölümü var. Oyuncunun gördüğü ve yapımda yapay zekâ yardımıyla üretilen içerik bildirilir; örnek olarak görsel, ses, **anlatı ve yerelleştirme** sayılıyor ([sayfa](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), 26 Aralık 2026'da okundu). Yalnızca görselleri bildirmek eksik kalır.

Forma yazılacak taslak: *"Some artwork began as AI-generated drafts made before release and was redrawn and corrected by hand. Game text and translations were drafted with AI tools and edited by a human. No AI content is generated while the game runs. Music and sound contain no generative AI."* Gönderim günü sayfa yeniden okunur, cümle gerçeğe göre düzeltilir.

**Telif zayıflığı.** ABD Telif Ofisi'nin 2025 raporuna göre salt yapay zekâ çıktısı korunmaz ve istem yazmak tek başına yetmez; insanın kendi çizdiği, seçtiği ve değiştirdiği kısım korunabilir ([rapor, yönetici özeti](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf)). Bu yüzden elle iş kaydı süs değil, delildir. Türkiye ve AB için cevabı avukat verir.

**Araç kuralları.** Yalnızca ücretli planın çıktısı kullanılır; Scenario ücretsiz planını ticari kullanıma kapatıyor. Gerçek kişi yüzü, yaşayan sanatçı adı, başka oyunun görüntüsü girdi olmaz. Çizerin işi, izni olmadan bir modele yüklenmez.

### 7.5 Dış çalışanlar

1. Başlıklar [serbest-calisan-anlasma-basliklari.md](sablonlar/serbest-calisan-anlasma-basliklari.md) dosyasındadır. O dosya sözleşme değildir.
2. Türk hukukunda mali hak sözleşmesi yazılı olmalı ve haklar tek tek sayılmalıdır (5846, m. 52). Henüz yapılmamış eserin hakkı devredilemez, yalnızca taahhüt edilir (m. 48 ve 50). Bu yüzden **her teslimde ayrıca imzalı bir devir belgesi** alınır ([kanun metni](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)). Uygulamayı avukat kurar.
3. Ücret aşamalıdır: ücretli deneme, taslak, teslim. Kaynak dosya gelmeden son ödeme yapılmaz. Çizer dosyayı depoya koymaz, sahibin açtığı kapalı paylaşım klasörüne bırakır (`08` Bölüm 11.2).
4. Çalışan yapay zekâ kullandıysa söyler. Söylemediği anlaşılırsa iş kabul edilmez.

---

## 8. İnsanla deneme

Bugüne kadar **hiçbir insan oyunu denemedi**. Botların ve ajanların sonucu buradaki hiçbir satırın yerine geçmez.

### 8.1 Dalgalar

| Dalga | Ne zaman | Kim, kaç kişi | Ne ile | Süre | Cevap aranan soru |
|---|---|---|---|---:|---|
| **T0** | Hemen, M1 sürerken | 5 kişi, tanıdık olabilir ama projeyi bilmez | `arayuz-taslaklari.html`: bölüşme, oylama, savaş | 40 dk | Ekran, kural anlatılmadan okunuyor mu? |
| **T1** | M2-10 bitince | 4 kişi, kart oyunu oynayan | Komut satırı savaşı; düğmeye moderatör basar | 60 dk | Savaş kararı ilginç mi, niyet anlaşılıyor mu? |
| **T2** | M2-39 bitince | 5 kişi, hikâyeli oyun seven | Komut satırında tam tur; moderatör okur ve basar | 2 × 60 dk | Bölüşme ile oylama arasındaki bağ kuruluyor mu? |
| **T3** | M3-21 bitince | 5 + 5 yeni kişi. Arada düzeltme | Gerçek oyun, üç parça (8.3) | 90 dk | Nerede takılıyorlar? |
| **T4** | M3-28, **kapı** | 20 yeni kişi | Aynı yapım, donmuş, üç parça (8.3) | 90 dk | %80, %70, %80 eşikleri |
| **T5** | M4, **kapı** | 24 dış oyuncu, 3 hafta kendi evinde | M4 yapımı, yerel ölçüm dosyası | serbest | Kazanma oranı, süre, tekrar |
| **T6** | M6 | En az 3 engelli oyuncu | Demo | kişiye göre | `06` Bölüm 8, madde 6 |

T0, T1 ve T2 kapı değildir; erken uyarıdır. T4 ve T5'te sayılan kişiler oyunu daha önce görmemiş olmalıdır. M3-28 "en az beş" der; 20 bunu karşılar.

**Neden 5 ve 20.** Sorun bulmak için küçük ve art arda gruplar, oran ölçmek için yaklaşık 20 kişi önerilir ([NN/g](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/)). Yine de 20 kişiyle ölçülen %80'in gerçek aralığı kabaca %56–94'tür; beş kişide %28–99. Yani kapı bir karar kuralıdır, bilimsel kanıt değildir. Rapor her zaman "20 kişiden 16'sı" diye yazar.

### 8.2 Kimler çağrılır

- 18 yaşını doldurmuş, son bir yılda sıra tabanlı, kartlı veya hikâyeli en az bir oyun oynamış kişiler. Denizcilik bilgisi aranmaz.
- T4'te 20 kişinin 10'u Türkçe, 10'u İngilizce oynar. En az 5'i kart destesi oyunu hiç oynamamıştır.
- Aile ve yakın arkadaş T4 ve T5'te sayılmaz.
- Bulma yolu: üniversite oyun toplulukları, kütüphane panosu, oyun sohbet grupları. Oyunun adı ve görüntüsü çağrıda yazmaz.
- Ödeme yoktur. T3'ten sonra katılan herkese çıkışta oyunun bir kopyası verilir; isterse adı künyeye girer.

### 8.3 Oturumun sırası

| Dakika | Adım |
|---:|---|
| 0–5 | [İzin formu](sablonlar/oyuncu-testi-izin-formu.md): önce bilgilendirme, ayrı sayfada izin. T0'da form yoktur; ad, iletişim, ses ve görüntü alınmaz, bilgilendirme sesli yapılır |
| 5–8 | Moderatör tek cümle söyler: "Bir korsan gemisinin kaptanısın. Oyunu sınıyoruz, seni değil. Aklından geçeni sesli söyle." Kural anlatmaz |
| 8–75 | Görevler. Üç dakika takılan kişiye önce "Şimdi ne arıyorsun?" denir. Yardım edilirse o görev **yardımla** yazılır |
| Aralarda | Bölüm 8.4'teki sorular, tam yazıldığı gibi |
| 75–90 | Kapanış soruları |

**M3 görevleri.** M3-28 yapımı oyunun kendi kurallarını ve sayılarını kullanır, kısa tur yoktur. Oturum üç parçadır:

| Parça | Nereden başlar | Görev | Süre |
|---|---|---|---:|
| A | Yeni profil, sabit tohum | 1–4 | 50 dk |
| B | Hazır kayıt `playtest_petition`: dilekçenin gelmesine (`PetitionPending`) bir vardiya var | 5 | 7 dk |
| C | Hazır kayıt `playtest_settlement`: 5. liman uğrağı, hesap kapatılabiliyor (`SettleAccounts` açık), bir dert ve bir söz açık | 6 | 10 dk |

Üçe bölmenin nedeni kuraldır: hesap en erken dördüncü seferden sonra kapanır ve yeni bir oyuncunun oraya 90 dakikalık oturumda varması beklenmez. İki hazır kaydı `Cli run` betiği oyunun kendi kurallarıyla üretir, hiçbir sayı elle değiştirilmez. T3 o günkü yapımın kayıtlarını, T4 donmuş yapımınkileri kullanır.

(1) Yeni tur başlat, Nassau'ya ulaş. (2) İlk sefere çık. (3) Bir gemiyle karşılaş ve sonuca ulaştır. (4) Parayı bölüş. (5) Bir dilekçeye cevap ver. (6) Hesabı kapat ve son sefere çık. Yirmi kişinin en az 16'sı altısını da yardımsız bitirirse tamamlama ölçütü geçer.

### 8.4 Anlama soruları

Soru metni değiştirilmez, ipucu verilmez. Oyuncu ekranı kullanabilir; ölçülen şey hafıza değil, **oyunun anlatıp anlatmadığıdır**. Süre 60 saniyedir.

**S1. Mürettebat desteği. Eşik %80 (20'de 16).** Dilekçeden hemen sonra sorulur. Moderatör, güveni son iki limanda değişmiş bir kişiyi gösterir.

> TR: "Bu kişi sana öncekinden daha mı yakın, daha mı uzak? Buna ne sebep oldu?"
> EN: "Is this person closer to you than before, or further away? What caused that?"

*Geçer:* yön doğru **ve** "Neden değişti?" kaydında gerçekten bulunan bir olay veya karar söyledi. *Tam cevap* (ayrı sayılır): olayı kişinin değer verdiği şeye bağladı, örneğin "payımı bıraktım, o adalete bakıyor". *Kalır:* "öyle istedi", "rastgele", "savaşı kaybettim" gibi kayıtta olmayan sebep.

**S2. Kaptanın Payı ve ortak kasa. Eşik %70 (20'de 14).** Bölüşme ekranı kapandıktan sonra, aynı limanda sorulur.

> S2a TR: "Gemiyi onarmak istesen para hangisinden çıkar? Göster."
> S2a EN: "If you wanted to repair the ship, which money would pay for it? Show me."
> S2b TR: "Oyunu kazanmaya yaklaştığını hangi sayıdan anlarsın? Göster."
> S2b EN: "Which number tells you that you are getting closer to winning? Show me."
> S2c TR: "Bu ikisi arasındaki farkı kendi sözlerinle anlat."
> S2c EN: "Tell me the difference between those two in your own words."

*Geçer:* S2a'da ortak kasayı, S2b'de Kaptanın Payı'nı gösterdi **ve** S2c'de birinin kumpanyanın, ötekinin kendisinin olduğunu söyledi. Üçünden biri yanlışsa kalır.

**S3. Savaş bilgisi. Dört soru, her biri ayrı ayrı %80 (20'de 16).** İkinci savaşta, tur işlenmeden sorulur. Turda tek savaş çıkarsa onun üçüncü turunda sorulur.

> S3a niyet TR: "Düşman bu tur ne yapacak ve neyine zarar verecek?"
> S3a EN: "What will the enemy do this turn, and what will it hurt?"
> S3b mesafe TR: "Şu an hangi mesafedesiniz? Bu yüzden oynayamadığın veya işe yaramayan bir kart göster."
> S3b EN: "What range are you at now? Show me a card you can't use, or that won't work, because of it."
> S3c konum TR: "Konum şu an kimin lehine? Bunu nereden anladın?"
> S3c EN: "Who does the position favour right now? How can you tell?"
> S3d kaçış TR: "Düşman kaçmaya ne kadar yakın? Bunu nereden anladın?"
> S3d EN: "How close is the enemy to getting away? How can you tell?"

*Geçer:* ekrandaki gerçekle aynı cevap. S3b'de elde engellenen kart yoksa "hangi kart bu mesafede çalışır" diye sorulur. S3d, düşman kaçabilecekken ve savaş bitmeden sorulur (DEC-COMBAT-019). Dört sorunun ortalaması alınmaz; biri kalırsa kapı kalır.

**Kapı dışı sorular.** S4: "Tur neden böyle bitti? İlk uyarıyı ne zaman gördün?" S5: "Yarın bir arkadaşına bu oyundan tek bir an anlatsan hangisi olur?" S6: "Bir tur daha oynar mıydın? Neden?" S7: "En çok nerede sıkıldın veya kızdın?" S4 yalnızca turu biten oturumda sorulur (T2 ve T5); T3 ve T4'te tur bitmez. S5, savaşın oyunu yutup yutmadığını gösterir; cevap savaş, para, mürettebat veya olay diye kodlanır.

### 8.5 Sonuç nasıl yazılır

1. Oturumda [gözlem formu](sablonlar/oyuncu-testi-gozlem-formu.md) doldurulur. Kişinin yerine kod yazılır: `T4-07`. Kodlu form depoya girmez, çünkü depo herkese açıktır; sahibin şifreli diskinde `insan-testi/` klasöründe durur.
2. Puanı moderatör o gün verir. T4'te cevapların tamamını ikinci bir kişi, ilk puanı görmeden yeniden puanlar. Ayrışan cevap "kaldı" sayılır.
3. Dalga bitince `docs/playtests/insan-<dalga>.md` yazılır: kişi kişi tablo (yalnızca kodla), sayılar, en sık beş takılma, alınan karar. Bu rapor herkese açıktır. Kişiyi ele verecek yaş, meslek, şehir ve söz yazılmaz; birebir alıntı yalnızca izin formunda "evet" diyenden alınır.
4. İsim, e-posta, ses ve görüntü depoya **hiçbir zaman** girmez. İzin formları ve kayıtlar sahibin şifreli diskinde durur. Kayıtlar rapordan 30 gün sonra, kod listesi 90 gün sonra silinir.
5. Ham kayıt yapay zekâ aracına yüklenmez. Ajan yalnızca kodlu notları görür.
6. T5'te oyun hiçbir şey göndermez; oyuncu isterse yerel ölçüm dosyasını kendisi yollar (`07` TK-11).

### 8.6 Hangi sonuç neyi değiştirir

| Sonuç | Yapılacak iş |
|---|---|
| T0'da bir ekranı 5 kişiden 2'si yanlış okur | O ekranın taslağı düzelir, iki yeni kişiyle yeniden bakılır. Kod beklemez |
| T1'de 4 kişiden 3'ü hep aynı kartı oynar | Kart sayıları değişir; önce bot ölçümü, sonra bir oturum daha. Gözdağı destesi ilk şüphelidir |
| T2'de 5 kişiden 3'ü bölüşme ile oyu bağlayamaz | M3-16 ve M3-18 başlamadan `08` Bölüm 14–16 düzelir |
| S1 %80'in altında | Sırayla: (a) "Neden değişti?" satırı değişen kişinin yanına taşınır, (b) her bölüşme ve olaydan sonra tek cümlelik özet çıkar, (c) grup kayması ayrı bir kural gibi değil, liderin yanında tek okla gösterilir. Eşik düşürülmez |
| S1 ikinci kez %80'in altında | Kural sadeleşir: önce söz geçmişi, sonra grup kayması oy hesabından çıkar. Bu, omurga Bölüm 5'i değiştirir; sahip karar verir ve R1–R9 yeniden ölçülür |
| S2 %70'in altında | İki paranın adı, simgesi ve yeri ayrılır; ilk bölüşmede tek seferlik not çıkar. İki para birleştirilmez |
| S3'ten biri %80'in altında | Yalnızca o bilginin gösterimi değişir. Kapı 20 yeni kişiyle yinelenir |
| 20 kişiden 16'dan azı altı görevi yardımsız bitirir | En sık takılınan adım düzelir, T4 yeni 20 kişiyle yinelenir |
| T5'te kazanma oranı %45–55 | Geçti. Deneyimli oyuncu: en az dört turu bitirmiş kişi. En az 10 kişiden 100 normal tur gerekir; bu sayıda bile hata payı yaklaşık ±10 puandır |
| T5'te oran %40–45 veya %55–60 | Tek sayı oynatılır (`04` Bölüm 9.8), 50 yeni tur toplanır |
| T5'te oran bunların dışında | M4 kapanmaz |
| Başarılı turun ortancası 110 dakikayı geçer | `05` Bölüm 5'teki sıra: vardiya, temas, son sefer, canlandırma. Siyaset kesilmez |
| Ortanca 75'in altında | Karar derinliği eklenir. Boş vardiya eklenmez |

**Bir oturumda birini üzen içerik çıkarsa** oturum durur. Kişi neden söylemek zorunda değildir. O metin dış okura gider.

---

## 9. Hazırlık kararı

**Tarih:** 2026-12-27. `By delegated authority on 2026-12-26`. Bu karar yapay zekâ denetimine ve bot ölçümüne dayanır. İçinde insan denemesi yoktur.

### Hazır

| Konu | Neyle gösterildi | Sınırı |
|---|---|---|
| Kurallar ve sayılar | `tools/verify_foundation.py` hatasız. Bir yapay zekâ denetçisi kuralları küçük bir program olarak oynattı ([rapor](../playtests/kural-programi-denetimi.md)): önce ret verdi, bulduğu yerler düzeltildi, 40.000 yeni turdan sonra onayladı | O turlardan sonra dokuz küçük cümle daha düzeltildi, onlarla yeniden oynatılmadı. Program oyun kodu değildir. Neyi kapsamadığı raporda yazar |
| Denge | R1–R9 üç tohumda geçti, savaş ölçütleri C1–C6 geçti | Bot sonucudur, rastgele botun birkaç zarı yüklüdür. Sınıra yakın olanlar Bölüm 4'ün 9. satırındadır. C3 daha güçlü bir botla geçmez (`03`) |
| Maddeler | Bağımsız masa denetimi onayladı ([rapor](../playtests/m0-week-3-articles-audit.md)) | Oylamanın anlaşılıp anlaşılmadığı bilinmiyor |
| Hikâye, kişiler, ilk metinler | İki dilde yazıldı; yapay zekâ denetçileri iki dilde okudu | İçerik hedefin yaklaşık üçte biridir. Henüz hiçbir insan okumadı |
| Teknik temel | Komut, olay, durum ve kayıt biçimi tek tek yazılı | C# derlenmedi |
| Çizim, ses, arayüz | Tarifler, varlık listesi, renkler, tıklanabilir ekran taslağı | Bitmiş tek bir kare yok |
| İş sırası | 97 paket, bağımlılığı ve kabul ölçütüyle | Süreler varsayımdır |

### Elle yapılması gereken

| İş | Kim | Neyi bekletir |
|---|---|---|
| Kodlamanın başlamasını onaylamak; `main`i korumaya almak | Sahip | M1-05 |
| Kaptanın payının bölüşme dışında artabilmesini onaylamak ya da reddetmek (DEC-ECONOMY-028) | Sahip | M1-18 |
| Değişmez kurallardaki üç küçük değişikliği onaylamak ya da reddetmek (DEC-PACING-014, DEC-COMBAT-043, DEC-COMBAT-044) | Sahip | M2 |
| .NET SDK ile Godot 4.8 ve 4.7.2'yi kurmak, bir Windows bilgisayar bulmak | Sahip | M1-04, M1-01 |
| Kaptanın altı gövdesini, ana kişilerin ten ve saç renklerini onaylamak | Sahip | O büstlerin çizimi |
| [İlk 25 olayı, 10 sahneyi ve 4 teması](okuma/ilk-parti.md) okumak | Sahip | Kalan metinlerin yazımı |
| T0: beş kişiye ekran taslağını göstermek | Sahip | Hiçbir şeyi; ama siyasetin anlaşıldığını en ucuz bu gösterir |
| Dört hedef kareyi bitirmek | Sahip ya da çizer | M3 ekranlarının çizimi |
| Özel klasörü ve iki yedeğini kurmak | Sahip | İlk çizim kaynağı ve lisanslı ses |
| Hassasiyet okuru, tarihçi, dil düzeltmeni | Sahip tutar | M5'te yayımlanacak metin; tarihçinin kısa bakışı M3'ten önce |
| Sözleşme ve veri koruma avukatı | Sahip tutar | T1 (izin formu) ve ilk dış çalışan |
| Marka avukatı | Sahip tutar | Logo, duyuru, mağaza sayfası |
| Motor içinde kanıt: Mac'ten Windows'a paket, iki katmanlı görüntü, Steam açık ve kapalı | M1-04, M3-03, M3-23 | M0'ın resmî kapanışı |

### Karar

**Hazır. Sahip "başla" derse kural çekirdeğinin kodlanmasına ve çizim koluna başlanabilir** (DEC-PRODUCTION-011). Başlangıç M1-05 ve M1-26'dır. Oyun ekranlarının kodu M2 bitmeden, toplu metin yazımı ilk parti insanla okunmadan, mağaza işleri avukat bakmadan başlamaz.

Oyunun eğlenceli olduğu ve siyasetin anlaşıldığı **kanıtlanmadı**. Bunu yalnız T0, M3 ve M4 denemeleri gösterir. Bir deneme "hayır" derse Bölüm 8.6'daki değişiklikler yapılır; temeller o zaman yeniden açılır.

---

## 10. Sınırlar ve kaynaklar

**Bu belgede kanıtlanmamış olanlar.** Gün çevirisi, birim süreler ve M4 sonrası paket sayıları varsayımdır. Bütçede "teklif alınacak" yazan satırların tutarı bilinmiyor. Marka sicilleri sorgulanmadı. Hiçbir şablonu avukat görmedi. On iki olay sahnesi ve 48 eşya artık varlık listesindedir; birim süreleri yine varsayımdır.

**Doğrudan okunanlar** (26 Aralık 2026): Valve [içerik formu](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), [ürün ücreti](https://partner.steamgames.com/doc/gettingstarted/appfee), [kayıt](https://partner.steamgames.com/doc/gettingstarted/onboarding), [çıkış](https://partner.steamgames.com/doc/store/releasing), [ad değişikliği](https://partner.steamgames.com/doc/store/editing/name), [Playtest](https://partner.steamgames.com/doc/features/playtest), [Next Fest](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest), [fragman](https://partner.steamgames.com/doc/store/trailer); Bölüm 5'te bağlantısı verilen fiyat sayfaları; 5846 sayılı kanunun 18, 48, 50 ve 52. maddeleri; ABD Telif Ofisi raporunun yönetici özeti; [aydınlatma tebliği](https://resmigazete.gov.tr/eskiler/2018/03/20180310-5.htm).

**İkinci elden okunanlar:** Kişisel Verileri Koruma Kurulu'nun 2026/347 sayılı ilke kararı ([özet](https://www.alomaliye.com/2026/03/24/kvkkdan-yeni-ilke-karari-acik-riza-metni-ile-aydinlatma-metni-artik-ayri-duzenlenmeli/)); kurumun kendi sayfası açılmadı.

**Yalnızca arama özetinde görülenler:** Lowell kitabının baskı bilgisi, Steam Deck fiyatı, marka kayıtları, itch.io ve BoardGameGeek sonuçları.

**Valve'den takvime giren şartlar.** Ücret ödendikten sonra ilk oyunlar için 21 gün bekleme. "Yakında" sayfası en az iki hafta açık. Vergi doğrulaması 30 güne kadar sürebilir. Fragman zorunludur. Bu yüzden Steam kaydı M5'te açılır, M6'da değil. Steam Playtest ücretsizdir ama uygulama kaydı ister; T5'e yetişmez, M6'daki geniş deneme için kullanılır.
