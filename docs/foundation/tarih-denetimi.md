# Tarih denetimi

**Tarih:** 2026-12-26
**Bağlı olduğu yer:** [Omurga](00-omurga.md)
**Denetlenen dosyalar:** `01-dunya-ve-hikaye.md`, `02-karakterler.md`, `03-savas.md`, `08-gorsel-ses-arayuz.md` ve `prototypes/foundation/` altındaki `content/ports.json`, `content/origin.json`, `content/characters.json`, `combat/cards.json`, `combat/enemies.json`, `voyage.json`, `economy.json`, `progression.json`.

Bu belge bir tarihçinin onayı değildir. Bir yapay zekâ ajanı web'deki kaynakları okudu ve oyunla karşılaştırdı. `voyage.json` içinde denetlenecek bir tarih iddiası çıkmadı. Olay, sahne, temas ve zincir dosyaları (`events_*.json`, `scenes_*.json`, `contacts_*.json`, `chains_*.json`) bu denetimden sonra bitti; onlara yalnız göz atıldı, satır satır okunmadılar. Oyuncu sözlüğü (`glossary.json`) da sonra yazıldı. İçindeki tarih bilgileri (1715 filosu, 1717 ilanı, berat, İspanyol sikkesi) aşağıdaki tablolarda denetlenen konulardır, ama kendi cümleleri kaynakla karşılaştırılmadı. M5'ten önce tutulacak tarih okuru bunları da okur. Bölüm 5'teki işler hâlâ bir insan ister.

## 1. Sonuç

Çerçeve sağlam. Af ilanı, ödül, Nassau'daki sayılar, valinin gelişi ve oyla kaptan indirme dönemin kaynaklarında duruyor. Hikâyeyi bozan bir hata yok.

**Değişmesi gereken beş şey:**

1. **41. sayfanın günü.** Oyun 19 Nisan 1716 diyor. Geri çağırma ilanları 24 ve 25 Nisan 1716 tarihli. Mektup ilandan önce gelemez. Yeni gün **29 Nisan 1716**.
2. **Beratın süresi.** Bu beratlar altı aylıktı. Kasım 1716'da berat nasıl olsa bitmişti ve tayfa bunu bilirdi. Harrow'un "uzatıldı" demiş olması gerekir.
3. **Charles Town'ın duvarı.** Oyun en güçlü duvarın karaya baktığını söylüyor. Tersi doğru: suya bakan duvar tuğla, karaya bakan toprak.
4. **Baptiste'in gözlüğü.** Saplı gözlük 1716'da bilinmiyordu. Burna takılan gözlük çizilir.
5. **Latin Mizana.** Good Intent tek direklidir. Mizana ikinci bir direk ister. Parça "Uzun Cıvadra" olur.

Öteki düzeltmeler küçüktür: birkaç sözcük, bir sayı, bir bayrak. Hepsi bölüm 2'deki tabloların son sütunundadır.

**Okuma işaretleri.** Her satırda kaynağı nasıl gördüğümüz yazar.

- **M:** Kaynağın metnini ya da alıntıladığı belgeyi doğrudan okuduk.
- **Ö:** Yalnız arama sonucu ya da sayfa özeti gördük. Kesin sayılmaz.
- **G:** Genel bilgi. Kaynak açılmadı.

Günler eski takvimledir (Jülyen), çünkü İngiliz belgeleri onu kullanır. Tek istisna İspanyol filosunun tarihidir; İspanyol takvimi 11 gün ileridedir.

## 2. Denetim tablosu

### 2.1 Batıklar, berat ve Jamaika

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| İspanyol filosu Temmuz 1715 sonunda battı | 01 bölüm 2 | **doğru** | M: Filo 24 Temmuz'da Havana'dan çıktı, yedi gün sonra fırtınaya tutuldu. On gemi ve binden fazla insan kayboldu. [Wilson, doktora tezi, s. 39](https://stax.strath.ac.uk/downloads/ww72bb80d?locale=en) | Yok |
| Jamaikalı gemiler batıklara gitti | 01 bölüm 2 | **doğru** | M: İki şalopa Aralık 1715'te İspanyol kampını bastı ve 120.000 sekizlik aldı. Sonra en az 20 şalopa donatıldı. [Devlet kayıtları, Mayıs 1716, no. 158](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp76-101) | Yok |
| Vali 1715'te "korsan avlama" beratı verdi | 01 bölüm 2, Harrow | **kısmen** | M: İlk beratlar 21 Kasım 1715 tarihli ve **altı aylık**. Aralık 1715'ten sonra yenisi verilmedi. Berat yalnız korsan yakalamaya izin veriyordu. Aynı kayıt; Wilson s. 42–44 | Süre metne girer |
| Geri çağırma mektubu 19 Nisan 1716'da geldi | 01, 02, `characters.json`, `scenes_clashes_final.json` | **yanlış** | M: İki ilan var. 24 Nisan: beratlı gemiler dönsün. 25 Nisan: kimse batıkta çalışmasın. Wilson s. 58, not 172–173. Valinin kendi mektubu ilanı doğruluyor: [12 Haziran 1716, no. 203](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp107-128) | 29 Nisan 1716 |
| "Yedi aydır geçersiz. O günden beri ne aldıysak korsanlık." | `origin.json` | **kısmen** | M: Yedi ay hesabı tutuyor. Ama süre de Mayıs–Haziran'da doluyordu. | "Uzatılmadı da" eklenir |
| Eski vali 1716–17 kışında Londra'ya götürüldü | Takvim, 1. sefer | **doğru** | M: Tutuklandı, bir gün içinde gemiye bindirildi, Aralık 1716'da Londra'ya vardı. Wilson s. 56 | Yok |
| Florida kıyısında İspanyol atlıları göründü | `origin.json`, Kumda Kalanlar | **kanıt bulunamadı** | M: 1716–17'de kıyıda İspanyol varlığı arttı. Atlı birlik geçen bir kaynak görmedik. Wilson s. 70 | "İspanyol askerleri" |
| Will Tarrant 1711'de Port Royal'da zorla donanmaya alındı | Shaw, Mercer | **kısmen** | M: 1708 tarihli bir yasa Amerika ve Karayip'te zorla adam almayı yasaklıyordu. Wilson s. 75–76. Yasağın çiğnendiği bir olay kurguda olabilir. | "Yasak olmasına rağmen" eklenir. Shaw'un öfkesi güçlenir |
| Donanma maaşı yıllarca ödemez, kâğıt verirdi | Mercer | **doğru** | M: [Buying Seamen's Wages in Late Stuart England](https://www.cambridge.org/core/product/265ACA669903C5948D1727FFB1BE594A/core-reader) | Yok |

### 2.2 Nassau, af ve yeni vali

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Mart 1717'de bir kaptan beş kumpanya ve 360 kişi saydı | 01 bölüm 2, takvim 2 | **kısmen** | M: Sayılar tutuyor: 80, 100, 80, 30, 70. Ama kaptan kendisi saymadı, Nassau'dan kaçanlardan duydu. [5 Temmuz 1717, no. 635](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp336-344) | 01'deki "saydı" sözü. Oyun metni kalır |
| Kaledeki topların güllesi yok | Nassau varış | **kısmen** | M: Yeni vali kaleyi yıkıntı buldu; denize bakan bir burcu Ekim sonunda çöktü. Gülle konusunda kaynak yok. [31 Ekim 1718, no. 737](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol30/pp359-381) | Yok |
| Af ilanı 5 Eylül 1717 tarihli. 5 Ocak 1718'den önceki suçları kapsar. Son gün 5 Eylül 1718 | 01 bölüm 2, takvim 4 | **doğru** | M: İlanın alıntılanan metni. [Acts of Grace](https://en.wikipedia.org/wiki/1717%E2%80%931718_Acts_of_Grace) | Yok |
| Son gün sonradan uzatıldı; Eylül 1718'de bunun söylentisi dolaşır | Takvim 7, “Af Listesi” çıkışı | **doğru** (söylenti kurgu) | M: İkinci bir ilan 5 Eylül 1718'i 1 Temmuz 1719'a uzattı. Sayfa ikinci ilanın gününü vermiyor. [Acts of Grace](https://en.wikipedia.org/wiki/1717%E2%80%931718_Acts_of_Grace), ikincil kaynak. O güz Nassau'da bunun konuşulduğuna dair kaynak görmedik (G) | Takvim 7 metni. Tarihçi ikinci ilanın gününe bakar |
| Haber Nassau'ya 1717–18 kışında ulaştı | Takvim 4 | **doğru** | M: Bermuda valisi ilanı **19 Aralık 1717**'de bir şalopayla yolladı. Yaklaşık 300 kişi sevinçle karşıladı. [3 Şubat 1718, no. 345](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol30/pp168-186) | Yok |
| Kaptan için 100, kaptanını teslim edene 200 sterlin | Ödül aşaması | **doğru** | M: İlan metni. Ödül 6 Eylül 1718'de başlar ve mahkûmiyet ister. Topçu, porsun ve marangoz için 40 sterlin vardı. | Yok. Tarih şartı bilinçli serbestlik |
| Şubat 1718'de bir kraliyet gemisi 209 ad yazdı | Takvim 5 | **doğru** | M: Wilson s. 89–91 | Yok |
| "Yarısı ertesi hafta yine denizdeydi" | Takvim 5 | **yanlış** | M: Geminin kaptanı en az 20 kişinin döndüğünü yazdı. Wilson gerçek sayının çok daha yüksek olduğunu söylüyor. "Yarısı" ve "ertesi hafta" için kaynak yok. | "Bir kısmı gemi daha limandayken yine denize açıldı" |
| Vali Temmuz 1718 sonunda geldi, gün tartışmalı | 01 bölüm 2 | **kısmen** | M: Valinin kendi mektubu açık: 26 Temmuz'da limana vardı, 27 Temmuz'da karaya çıktı. No. 737 | 01'deki "kaynaklar anlaşamıyor" sözü |
| Yanında asker, tuğla ve defter getirdi | Takvim 6 | **kısmen** | M: Askerleri vardı ve kaleyi onların önünde teslim aldı. Tuğla geçmiyor; adada iyi taş, kireç ve kereste olduğunu yazıyor. No. 737 | "Asker, bir ferman ve bir defter" |
| Limanın iki ağzı var | Quao | **doğru** | G: Nassau limanının batı ve doğu çıkışı vardır. | Yok |

### 2.3 Öteki limanlar

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Harbour Adası'nda kırk ev | Varış metni | **doğru** | M: 1717'de yaklaşık 30 aile (no. 635), 1718'de yaklaşık 60 aile ve 80 kişilik milis (no. 737) | Yok |
| Köy çalıntı mal alır, saygındır | Coombe | **doğru** | M: Korsanlar buradan erzak alıyordu. 1717'de adada bir batarya ve 50 kişilik nöbet kurmuşlardı. [31 Mayıs 1717, no. 596](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp303-322) | Yok. Batarya ileride bir olay olabilir |
| Adada kilise var | Coombe, kilise kapısı | **kanıt bulunamadı** | Ö: Bilinen kilise 1768'den. 1716–1718 için kayıt görmedik. | Kalır. Bilinçli serbestlik |
| Port Royal'ın yarısı 1692'de suya gitti, "yirmi yıldan çok oldu" | Varış, Cole | **doğru** | M: [AHA özeti](https://aha.confex.com/aha/2010/webprogram/Paper3387.html) | Yok |
| Port Royal 1716'da hâlâ önemli bir ticaret ve tersane yeri | Penhallow Evi | **kısmen** | M: Kasaba Ocak 1703'te yandı. Tüccarlar Kingston'a zorlandı, yasak 1704'te kalktı. 1712 kasırgası bir daha vurdu. Aynı özet | Yok. Yazarlar yangını da kullanabilir |
| Amirallik mahkemesi Penhallow Evi'ne komşu | Sayle | **kanıt bulunamadı** | M: Bilinen korsan davası içerideki St. Jago de la Vega'da görüldü (1720). [Johnson, Rackam bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-7). Berat da orada imzalandı. | Kalır. Bilinçli serbestlik |
| Rıhtımda müfreze ve çavuş | Abluka aşaması | **doğru** | M: Jamaika'da iki yaya bölüğü vardı, biri Port Royal kalesindeydi. Öteki bölük altı yıldır elbise almamıştı. [3 Aralık 1716, no. 411](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp211-232) | Çizer için: üniforma eski ve yamalı |
| Petit-Goâve eskiden korsan limanı, "şimdi daire oldu" | Limanın havası | **kısmen** | Ö: Yüksek Kurul Mart 1713'te Léogâne'a taşındı, 1723'te döndü. Tek bir arama özeti; asıl belge büyük olasılıkla [Manioc arşivindeki](https://beta-omk.manioc.org/files/original/9986/NAN13046.pdf) taramadır | "Sonra daire de Léogâne'a taşındı" |
| Charles Town'ın en güçlü duvarı karaya bakar | Varış metni | **yanlış** | M: Suya bakan duvar tuğla. Kuzey, batı ve güney duvarları toprak. [Charleston Time Machine](https://www.ccpl.org/charleston-time-machine/demolition-by-neglect-in-the-1720s-forsaking-charlestons-earthen-fortifications) | Metin çevrilir. Savaş toprak taraftan gelir |
| Nüfusun çoğu köleleştirilmiş insanlar | 01 bölüm 2 | **doğru** | Ö: 1715'te yaklaşık yüzde altmış. Rakamın geçtiği sayfa açılıp doğrulanmadı. | Yok |
| "İskelede her hafta insan satılıyor" | Limanın tehlikesi | **kısmen** | M: Satış, iskeleye bağlı geminin güvertesinde yapılırdı. [Charleston Time Machine](https://www.ccpl.org/charleston-time-machine/sales-incoming-africans-wharves-colonial-charleston). Ö: 1706–1723 toplamı 4.504 kişi, yılda yaklaşık 250; bu, haftalık satışı desteklemez. | "Gemi geldikçe" |
| Good Intent 1710'da Port Royal'dan Charles Town'a 31 kişi taşıdı | Gemi geçmişi | **doğru** (olabilir) | Ö: Karayip'ten küçük gemilerle aktarma, doğrudan seferlerden önce olağandı. | Yok. Sayı kurgudur |

### 2.4 Donanma, gemiler ve toplar

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Donanma gemisi seni yavaş kovalar | Korvet | **doğru** | M: Donanma gemilerinin Karayip'te karina edilmesi yasaktı. İzin Temmuz 1717'de çıktı. Dibi yosunlu gemi yavaştır. Wilson s. 75, 88 | Yok |
| Donanma korveti bir seferde on top sürer, 50 kişilik | `enemies.json` | **kısmen** | M: Jamaika'daki HMS Swift 6 toplu ve 40 kişiydi (Wilson s. 77). On topluk borda 20 toplu gemi demektir; böyle bir gemi var ([RMG modeli, yaklaşık 1712](https://www.rmg.co.uk/collections/objects/rmgc-object-66361)) ama tayfası çok daha kalabalık olurdu (G). | Yok. Tayfa sayısı savaş ölçeğidir |
| Donanmanın kiralık şalopası | `enemy.hired_sloop` | **kısmen** | M: Kasım 1718'de Virginia valisi iki şalopa kiraladı ve parayı kendi cebinden ödedi (Wilson, 1718 seferi). Adamları donanma verdi; Ö: 60 kadar kişi. Bu iki şalopada **top yoktu**. [Johnson, Blackbeard bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-3). Aynı yıl Carolina'nın iki şalopası sekizer topluydu. [Johnson, Bonnet bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-4) | Açıklama: "Bir valinin kiraladığı…". Top taşıması kalır |
| Limanlar abluka altında | Abluka aşaması | **yanlış** | M: 1717'de Karayip istasyonlarına altı gemi verildi ve bunlar birlikte çalışmadı. Wilson s. 87–89 | Kalır. Bilinçli serbestlik |
| Korsan şalopası: her bordada 4 top, küpeştede 6 döner top, 46–48 kişi | 01 bölüm 6 | **doğru** | M: Nassau şalopaları 6–10 toplu ve 70–100 kişiydi (no. 635). Biri 6 top ve 8 döner top taşıyordu ([no. 240](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol29/pp139-159)). Good Intent kalabalık değildir. | Yok |
| Toplar dört librelik | 01 bölüm 6 | **doğru** (olabilir) | G | Yok. Tarihçi bakar |
| Küçük şalopada yeke, simit değil | 08 bölüm 1.3 | **doğru** | Ö: Falconer 1769: küçük teknede simit gereksizdir. [Falconer](https://mail.paulturnbull.org/project/southseas/refs/falc/0697.html) | 08'deki "genel bilgi" notu |
| Karronad yok | 08 bölüm 1.3 | **doğru** | G: 1770'lerin sonunda çıktı. | Yok |
| Irgatın çevresinde bölüşme | 01, sahneler | **kanıt bulunamadı** | M: 20 toplu gemide ırgat var (RMG modeli). Küçük şalopada çoğu zaman yatay bir ırgat beklenir (G). | Kalır. Bilinçli serbestlik |
| Üç kilitli ortak sandık | 01 bölüm 6 | **doğru** (olabilir) | M: Yaralı denizciler sandığının beş kilidi vardı. [RMG, Chatham Chest](https://www.rmg.co.uk/collections/objects/rmgc-object-3284) | Yok. Güzel bir dayanak |
| Latin Mizana, tek direkli gemiye | `progression.json` | **yanlış** | M: Mizana, üç ve daha çok direkli geminin arka direğidir. [TDK](https://sozluk.gov.tr) | "Uzun Cıvadra" |
| "Top güvertesi" / gun deck | Shaw'un iyi sonu | **yanlış** | G: Şalopanın topları açık ana güvertededir. Ayrı top güvertesi yoktur. | "Topların başında" |
| Snov, şalopa ve beratlı şalopa bu yılların gemileri | Düşmanlar | **doğru** | M: Aralık 1715'te Jamaika'dan beratlı bir snov bile çıktı. Wilson s. 41. 1716'da Güney Karolina da berat yeniledi (no. 267). | Yok |
| Fransız tüccarı beyaz bayrak çeker | `contacts_first.json` | **kısmen** | M: Beyaz, donanmanındı. 1661'de tüccara yasaklandı; tüccar mavi üstüne beyaz haç çekerdi. [French ensigns](https://en.wikipedia.org/wiki/French_ensigns), ikincil kaynak | "Mavi üstüne beyaz haçlı Fransız bayrağı" |
| Kayıtlı İspanyol gemisi | `enemies.json` | **doğru** | M: 1716'da "register ship" diye anılan bir gemi soyuldu. No. 158 | Yok |

### 2.5 Kumpanya: görev, oy, pay, yaralı parası

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Kaptan oyla seçilir ve oyla indirilir | Oyunun temeli | **doğru** | M: Kasım 1718'de bir kaptan güçlü bir gemiden kaçtı. **Ertesi gün** oylandı, korkak denip indirildi. Yanında oy verenler de gönderildi. [Johnson, Vane bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-6) | Yok. `deposed_by_vote` için en iyi dayanak |
| Kaptan yalnız dövüşte ve kovalamada tam yetkili | 01 bölüm 2 | **doğru** | M: Aynı sayfa | Yok |
| Serdümeni tayfa seçer, düzeni ve payı o tutar | Mercer | **doğru** | M: [Johnson, Roberts bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-11) | Sözlükte "dümenci değil" notu |
| "First mate" kullanılmaz | Dil kuralı | **kısmen** | M: 1720'lerin bir kumpanyasında "mate" payı var. [Johnson, Lowther bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-14). Korsanlarda ikinci adam serdümendir. | Yok. Oyuncunun eski işi doğru |
| Kaptanın payı 37 bloğun 4'ü | `economy.json` | **yanlış** | M: Yazılı Maddelerde kaptan **2 pay**, sıradan tayfa 1 pay alır. 46 kişilik gemide bu yaklaşık yüzde dörttür. Oyunda yüzde on bir. | Kalır. Bilinçli serbestlik |
| "Kırk altı kişi, kırk altı pay" | Mercer'ın sözü | **yanlış** | M: Görevliler fazla pay alır. Söz, oyunun kendi pay tablosuyla da çelişiyor. | "Herkesinki yazıldığı kadar" |
| Yaralıya para ödenir | Tazminat | **doğru** | M: Bir kumpanyada uzuv için 800 dolar, bir başkasında 150 sterlin. Johnson, Roberts ve Lowther | Yok. Oyundaki 30 ölçektir |
| Bunlar 1716–1718'in Maddeleri | Belge dili | **kısmen** | M: Elimizdeki yazılı Maddeler 1720'lerden. Tek ana kaynak 1724 tarihli bir kitap. 1716–1718'den tam bir Madde metni görmedik. | Yok. "Bu kumpanyanın Maddeleri" sözü doğru seçim |
| Bir adamı ıssız bir kumda bırakmak ceza olarak verilirdi | `event.candle_end`, `event.fifth_of_september`, “Ölçülü ceza” | **doğru** | Ö: 1720'lerin yazılı Maddelerinde kumpanyayı dolandıranın ve savaşta gemiyi bırakanın cezası budur. Adama su, barut ve silah bırakılırdı. [Johnson, Roberts bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-11) | Yok. Unutulan mum ya da af isteği için böyle bir ceza görmedik. Oyunda bu yüzden Madde değil, kaptanın kendi kararıdır |
| Çember imza | Mercer, dilekçe ekranı | **doğru** | M: 1627'de 76 denizci bir dilekçeyi çember biçiminde imzaladı ([İngiliz Ulusal Arşivi belgesini aktaran yazı](https://www.futilitycloset.com/2019/09/06/a-clever-solution)). 1720'lerin başında bir **korsan kumpanyası** krala giden af dilekçesini "round-robin" ile imzaladı. [Johnson, Anstis bölümü](https://standardebooks.org/ebooks/captain-charles-johnson/a-general-history-of-the-pirates/text/chapter-12) | 08'deki "doğrulanmadı" notu kalkar |
| Kara bayrak | Kart, rakip | **doğru** | M: 26 Temmuz 1718'de Nassau'dan kaçan şalopa kara bayrak çekmişti. No. 737 | Yok |
| Güvertede bağırıp gözdağı vermek (vapouring), aman sözü | Kartlar | **doğru** | M: İki söz de Johnson'da geçer. Bölüm 11 ve 14 | Yok |
| Teslim için beyaz bez çekilir | `ports.json`, batma sonu | **yanlış** | M: Johnson'da teslim olan gemi "struck their colours", yani bayrağını **indirir** (Roberts bölümü). Düz beyaz, o yıllarda Fransız donanmasının bayrağıdır. [French ensigns](https://en.wikipedia.org/wiki/French_ensigns). Ö: Beyaz bez görüşme ister. Oyunun kendi sözlüğü de "bayrak indirmek" der. | Metin "bayrağın ipi" olur |

### 2.6 Para

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Sekizlik bölgenin olağan parasıdır | Bütün oyun | **doğru** | M: Jamaika valisi 1716'da İspanyol gümüşünün oranın geçer parası olduğunu yazdı. No. 203 | Yok |
| Değeri yazılmamış | `economy.json` | **doğru** seçim | M: Darphane çizelgesi: 4 şilin 6 peni. Kolonide en çok 6 şilin. [Newton'ın çizelgesi](https://newtonandthemint.history.ox.ac.uk/transcriptions/normalised/MINT00296) | Yok |
| Anne Tarrant'a 60 sekizlik | Mercer | **doğru** | M: Donanmada usta denizci ay başına 24 şilin alırdı. 60 sekizlik yaklaşık on bir aylık maaştır. | Yok |
| Rooke'un 300 sekizliği | Rooke | **doğru** | Hesap: yaklaşık 67 sterlin. Küçük bir iş kurmaya yakın. | Yok |
| 100 sekizlik kazanmak için yeter; 12 yataklı ev 20 sekizlik | Eşik, Baptiste | **yanlış** | Hesap: 100 sekizlik 22,5 sterlin, 20 sekizlik 4,5 sterlindir. Kaptana konan 100 sterlinlik ödül yaklaşık 444 sekizlik eder. | Kalır. Bilinçli serbestlik ve bir kural (bölüm 3) |

### 2.7 Hekimlik ve nesneler

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Baptiste'in gözlüğünün sapı telle onarılmış | 02, 08, `characters.json` | **yanlış** | M: Saplı gözlük 18. yüzyılda çıktı ve Londralı bir gözlükçüye bağlanır. Ondan önce gözlük burunda durur ya da elle tutulurdu. [College of Optometrists](https://www.college-optometrists.org/history-of-spectacles). Ö: İlk ilan yaklaşık 1727. | Burna takılan, sapsız, köprüsü telli gözlük |
| Cerrah uzuv keser, uyutma yoktur | Finch'in bacağı | **doğru** | Ö: Ağrı için afyonlu ilaç (laudanum) bilinirdi. Ne kadar kullanıldığı tartışmalıdır. | Yok. "Rom içirip kestiler" yazılmaz |
| İlaç değerlidir | Charles Town | **doğru** | M: Mayıs 1718'de bir kaptan şehri kuşatıp para değil **ilaç sandığı** istedi. Sandık 300–400 sterlin değerindeydi. Johnson, bölüm 3 | Yok |
| "Baptiste's Sickbay" / revir | Kart adı | **yanlış** | M: Söz ilk kez 1805–15'te görülür. [Dictionary.com](https://www.dictionary.com/browse/sick-bay). "Revir" Almancadan sonradan girmiştir (TDK). | "Baptiste'in Masası" / "Baptiste's Table" |
| Geminin tarifi basıldı | İlan aşaması | **yanlış** | M: Jamaika'daki ilk matbaa 1718 baharında kuruldu. [Weekly Jamaica Courant](https://en.wikipedia.org/wiki/Weekly_Jamaica_Courant). İlan elle yazılır, kapıya çakılırdı. | "Yazılıp dağıtıldı" |
| Kraliyet ilanının basılı nüshası elden ele dolaşır | Takvim, olaylar | **doğru** | M: Bermuda valisine nüshalar geldi, o da yolladı (no. 345). G: İlan Londra'da basılmıştı. | Yok |
| Mektup "posted" | Mercer ölürse | **kısmen** | G: "Post" fiilinin bu anlamı sonradır. | "sent" |
| 1748'den önce üniforma yok, birlik bayrağında kırmızı çapraz yok | 08 bölüm 1.3 | **doğru** | 08 bölüm 21'deki RMG kaynakları | Yok |

### 2.8 Siyah denizciler ve dalgıçlar

| İddia | Nerede | Hüküm | Kaynak | Ne değişir |
|---|---|---|---|---|
| Köleleştirilmiş dalgıçlar batıklarda çalıştı, kiraya verildi | Dalgıçların Payı | **doğru** | M: Charles Townlı dalgıç Ned Grant "kiralanıp" 1715 batıklarına götürüldü. Orada bir korsan onu kaçırdı. Kasım 1718'de Charles Town mahkemesinde hem sahibi hem onu bulan tüccar üzerinde hak istedi. [Dawson 2019](https://www.cambridge.org/core/product/32AF3664A5CBF704BB35CF1B571E9B02/core-reader) | Yok. Kwaku ve Kofi'ye çok yakın bir gerçek |
| Dalgıçlara tam pay sözü | Dalgıçların Payı | **doğru** | M: 1680'lerde bir batıkta dört dalgıca birer tam pay yazıldı. Bir başka batıkta bir dalgıcın payı 2.358 sekizlikti. Ö: Büyük olasılıkla aynı kişi sonra özgürlüğünü satın aldı. Aynı makale | Yok |
| Port Royal dalgıçları | Penhallow Evi'nin kira kâğıdı | **doğru** | M: 1692'den sonra sular altındaki kasabada 200'den fazla köleleştirilmiş dalgıç yetişti. Aynı makale | Yok |
| Nefes iki dakika, kulak kanar | Dalgıç geçmişi, Kofi | **doğru** | M: Çoğu iki üç dakika dayanırdı. Aynı makale. Ö: Kulak zarı basınçtan yırtılabilir. | Yok |
| Esir düşen özgür Siyah denizci satılabilirdi | Baptiste'in kâğıdı | **doğru** | M: İngiliz ganimet düzeni, ele geçen Siyah denizciyi köle varsayıyordu. Yüzlerce denizci satıldı. [Foy 2010](https://thekeep.eiu.edu/history_fac/129) | Yok. 1708 esareti bu yüzden ağırdır |
| Özgür doğmuş, La Rochelle'de yetişmiş Siyah cerrah | Baptiste | **kanıt bulunamadı** | Ö: 1716 öncesinden belgeli bir örnek bulmadık. En yakın bilinen örnek 1771 doğumlu. | Kalır. Bileşik kişidir |
| Siyah ya da melez kaptan, kılavuz, tüccar | Quao, Reed | **doğru** (olabilir) | M: 1715'te Jamaika valisi bir beratı melez bir kaptana verdi. Adamın adada mülkü vardı. No. 158 | Yok |
| Korsan gemisi özgürlük müydü, kölelik mi | 01 bölüm 2 | **doğru** anlatım | Ö: Kinkor yüksek katılım, Bialuschewski sömürü ve satış görür. Tartışma sürüyor. | Yok |

### 2.9 Türkçe terimler

| Terim | Hüküm | Karar |
|---|---|---|
| **şalopa** (sloop) | **kısmen** | TDK iki anlam verir: büyük sandal ve iki direkli küçük savaş gemisi. Oyundaki gemi tek direklidir. Söz kalır, sözlüğe "tek direkli yelkenli" açıklaması girer |
| **snov** (snow) | **kanıt bulunamadı** | TDK'de yok. Oyunun aldığı bir sözdür. Sözlüğe açıklama girer: iki direkli, arkasında ince bir üçüncü direk olan tüccar |
| **korvet** (sloop-of-war) | **kısmen** | TDK yalnız bugünkü anlamını verir. Yelken dönemi için yerleşmiş çeviridir. Kalır, sözlüğe girer |
| **serdümen** (quartermaster) | **kısmen** | TDK'de dümenci tayfadır. Korsan gemisinde ise tayfanın seçtiği temsilcidir. Kalır, sözlük açıklar |
| **tüfekçi** (musketman) | **kısmen** | TDK'de tüfek yapan ya da saray muhafızı. Metinde anlam açık. Kalır, sözlüğe girer |
| **berat, beratlı** | **doğru** | İzin belgesi için uygundur. "Beratlı Korsan" yazılmaz; oyunda korsan beratsız olandır |
| **korsan** (pirate) | **doğru** | TDK'ye göre deniz haydudu. Akademik dilde izinli denizci için de kullanılır; oyun bu ikinci anlamı kullanmaz |
| **ırgat, yeke, randa, borda** | **doğru** | TDK ile uyuşur |
| **palamar** (demir halatı yerine) | **yanlış** | Palamar iskeleye bağlayan halattır. Demirli gemi "demir halatı" keser |
| **firkateyn** | **yanlış** yazım | TDK yazımı "fırkateyn" |

TDK karşılıkları [Güncel Türkçe Sözlük](https://sozluk.gov.tr) sorgusundan alındı (M).

## 3. Bilerek yaptığımız serbestlikler

Bunlar hata değildir. Oyun bunları seçti ve sebebi var. Mağaza sayfasında "gerçek olaylara dayanır" yazılmaz; "gerçek bir dönemde geçen kurgu" yazılır.

| Serbestlik | Gerçek | Neden kalıyor |
|---|---|---|
| Kaptan dağıtılan paranın %8–15'ini alır, kurucu Maddelerle yaklaşık %11'ini | 2 pay, bu gemide yaklaşık %4 | Oyunun adı ve kazanma ölçüsü budur |
| Para küçültülmüş bir ölçektir | 100 sekizlik bir denizcinin bir buçuk yıllık maaşıdır, servet değil | Küçük sayı okunur. **Kural: hiçbir metin sterlin ile sekizliği birbirine çevirmez.** Sterlin yalnız ilandaki ödülde geçer |
| Donanma limanları kapatır | Bütün Karayip'te birkaç gemi vardı | Baskının son basamağı gerekir. Metin "abluka"yı iki üç gemi olarak anlatır, filo olarak değil |
| Kiralık donanma şalopası ilk seferlerde görülür | Bilinen örnek Kasım 1718 | Küçük ve hızlı bir avcı gerekir |
| Ödül Eylül 1718'den önce işler | İlan 6 Eylül 1718'de başlar | Baskı saati takvimden ayrıdır |
| Her cinsiyetten kaptan olur, kimse şaşırmaz | Bilinen kadın korsan örneği çok azdır (1720) | Oyuncunun kendini görmesi daha önemli |
| Yazılı Maddeler ve oy düzeni ayrıntılıdır | Ayrıntılı metinler 1720'lerden | Oyunun siyaseti buna dayanır |
| Mahkeme Penhallow Evi'ne komşu, Harbour Adası'nda kilise var | Mahkeme başka kasabada; kilise belgesiz | Küçük sahnede yüzler yakın durmalı |
| Küçük şalopada dik ırgat başı var | Yatay ırgat daha olası | Bölüşme masası ve oyunun baş görüntüsü |
| "HMS" yazılır | Kısaltma sonradandır (Ö: ilk kayıt 1789) | Oyuncu hemen anlar. Dönem belgesinin içinde "Majestelerinin Gemisi" yazılır |
| Kırk sekiz kişi yirmi toplu gemiyi alabilir | Neredeyse olanaksız | Zor düşman yenilebilir olmalı |

## 4. Yazarın kullanabileceği gerçekler

Hepsi yukarıdaki kaynaklarda geçer.

- **Af malı korumuyordu.** Teslim olanlar paralarını kaybetmekten korktu: "Boynumuzu boşuna mı tehlikeye attık?" anlamında bir söz mektupta duruyor (29 Mart 1718, [no. 474](https://www.british-history.ac.uk/cal-state-papers/colonial/america-west-indies/vol30/pp215-227)). "Af Listesi" çıkışında Shaw'un itirazı bu olmalı.
- **İlan yalnız söz veriyordu.** Valilerin affetme yetkisi yoktu; ellerine bir belge verip beklettiler (no. 345 ve 466).
- **Donanma da çaresizdi.** Dibi yosunlu, tayfası hasta, sığlığa giremeyen gemiler. Vail bu yüzden sabırlıdır.
- **Yeni vali hastalıkla geldi.** Yüzden fazla adamı aynı anda yattı (no. 737). Baptiste için bir sahnedir.
- **Bir dalgıcı herkes istedi.** Ned Grant kaçırıldı, New England'a kaçtı, yeniden yakalandı ve mahkemede "kurtarılan mal" sayılmak istendi (Dawson 2019). "Dalgıçların Payı"nın en yakın gerçeğidir. Adı oyunda geçmez.
- **Kaçan kaptan ertesi gün oylanır.** Vane olayı, oyundaki "erken kaçış, sonra meydan okuma" zincirine çok yakındır.

## 5. İnsan gözü isteyen işler

Hiçbiri henüz yapılmadı. İkisi de M5'ten önce biter; bu iki okuma olmadan etiketli metin yayımlanmaz.

### 5.1 Karayip denizcilik tarihçisi

1. 24 ve 25 Nisan 1716 ilanlarının tam metni. Biz yalnız tezdeki aktarımı okuduk. İlk belge 1718 tarihli bir kitapçıktadır.
2. Altı aylık beratın uzatılıp uzatılamadığı ve Harrow'un yalanının inandırıcı olup olmadığı.
3. Good Intent çizimi: dik ırgat, dört librelik toplar, kapaklı top lumbarları, çan.
4. Port Royal 1716: tersane, tüccar evi, mahkeme görevlisi. Kingston'a ne kadarı geçmişti?
5. Petit-Goâve 1716: yönetim, şeker, nüfus. Fransızca kaynak okuyan biri gerekir.
6. Fransız **tüccar** gemisinin bayrağı. Beyaz bayrak tüccara yasaktı, ama kolonilerde ne çekildiğini bilmiyoruz.
7. Siyah cerrah için dönemden bir örnek.
8. Hatteras ve Yamasee adlarının 1716'daki kullanımı.
9. Affı uzatan ikinci ilanın günü ve haberin Bahama'ya ne zaman ulaştığı.

### 5.2 Hassasiyet okuru

Karayip ve Siyah Atlantik tarihi bilen en az bir kişi. Yerli halklar için ayrıca o tarihi bilen bir kişi.

Okura iki şey verilir: `content_tags` taşıyan metinlerin tamamı ve etiket taşıyamayan iki dosyanın, `ports.json` ile `characters.json` dosyalarının tamamı. Aşağıdaki liste nereye özellikle bakılacağını söyler.

1. "Dalgıçların Payı" bütünüyle. Ned Grant'in gerçek hikâyesi (Dawson 2019) okura verilir.
2. Good Intent'in 1710 seferi, ambardaki sekiz tıkaç ve Cole ile Shaw'un payı.
3. Baptiste'in sahte kâğıdı ve "kâğıt sahte, ben değilim" sözü.
4. Rooke'un yazdığı satış senetleri ve bunun ona yakınlık kazandırıp kazandırmadığı.
5. Haritada olmayan yerleşimler ve oradaki kişiler (Efua dahil).
6. Jonah Reed'in annesi ve Hatteras köyü.
7. Judith Amory'nin Yamasee Savaşı'na bakışı: tek taraflı mı?
8. Charles Town rıhtımı ve Petit-Goâve şeker tarlaları: kısa anmak yeterli mi, yoksa süs mü oluyor?
9. Türkçe ve İngilizce "köleleştirilmiş insan" kullanımı ve karakter ağzındaki dönem sözleri.

## 6. Kaynaklar üzerine

| Kaynak | Ne kadar okundu |
|---|---|
| Devlet kayıtları (Calendar of State Papers), 1716–1718, iki cilt | İlgili web bölümleri okundu ve sözcükle tarandı. Bu yayın mektupların özetidir; asıl mektuplar daha uzundur |
| David Wilson, *Pirates, Merchants, and Imperial Authority*, Strathclyde doktora tezi, 2017 | İlgili sayfalar okundu, tamamı değil |
| Captain Charles Johnson, 1724 | Teach, Bonnet, Vane, Rackam, Roberts, Anstis ve Lowther bölümlerinin ilgili yerleri. Taraflı ve süslü bir kaynaktır; tek başına kanıt sayılmaz |
| Dawson 2019, Foy 2010 | Dawson'ın ilgili bölümleri, Foy'un yalnız özeti |
| College of Optometrists, Charleston Time Machine, Newton'ın çizelgesi | Sayfa açıldı, ilgili yerler okundu |
| Leeson 2007 | Yalnız sayfa özeti. Pay ve tazminat rakamları için Johnson'a gidildi |
| Wikipedia | Yalnız ilanın alıntılanan metni, Fransız bayrağı ve Jamaika matbaası için |
| Açılamayanlar | History Today, İngiliz Ulusal Arşivi sayfaları, Falconer'ın tam maddesi, USNI |
