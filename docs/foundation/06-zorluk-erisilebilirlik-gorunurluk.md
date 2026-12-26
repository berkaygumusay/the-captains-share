# Zorluk, erişilebilirlik ve bilgi görünürlüğü

**Tarih:** 2026-12-26
**Uyduğu belge:** [00-omurga.md](00-omurga.md)
**Sayıların yeri:** [difficulty.json](../../prototypes/foundation/difficulty.json), [accessibility.json](../../prototypes/foundation/accessibility.json)
**Başlangıç değerleri ve eşikler:** [run.json](../../prototypes/foundation/run.json)

## 1. Kısa özet

- Üç zorluk vardır: Sakin Sular, Açık Deniz, Sert Hava. Sert Hava kazanılınca dört yemin sırayla açılır.
- Zorluk bilgi saklamaz. Görünürlük tablosu her düzeyde aynıdır.
- Oyun gemiyi, parayı ve sütunları kesin gösterir. Belirsiz olan, belirsiz olduğunu sözle söyler.
- Kayıt kendiliğinden tutulur. Oyun olağan hâlinde yalnızca ileri gider. Erişilebilirlik için kapalı gelen bir geri alma yardımı vardır.
- Hiçbir erişilebilirlik ayarı ödülü azaltmaz, açılışı durdurmaz. Geride kalan tek iz, geri alma kullanıldıysa arşivdeki nottur.

## 2. Zorluk

### 2.1 Üç düzey

| | Sakin Sular | Açık Deniz | Sert Hava |
|---|---|---|---|
| Kimlik | `calm` | `normal` | `hard` |
| Açılış | Baştan | Baştan | Açık Deniz'de bir zafer |
| Kazanma eşiği | 85 sekizlik | 100 | 115 |
| Başlangıç farkı | Kasa +20, herkesin güveni +1 | Yok | Baskı +2 |
| Düşman Gövdesi | %90 | %100 | %100 |
| Son seferin açılış ateşi | %50 | %100 | %100 |
| Kararsız oy | Hep kaptana | −1, 0 veya +1 pay | −1, 0 veya +1 pay |
| Planlanan kazanma oranı | %65–80 | %45–55 | %30–45 |

Eşik ve başlangıç farkı `run.json` dosyasındadır; tablo oradan okunmuştur. Seçilen hayal eşiği ayrıca düşürebilir.

Yalnızca Açık Deniz'in kazanma oranı simülasyonla sınanır. Öteki iki oran tasarım hedefidir. Üçü de insanla doğrulanmadı.

### 2.2 Yeminler

Sert Hava kazanıldıktan sonra açılır. Her yemin kendinden öncekileri de içerir. En yeni yeminle kazanmak sıradakini açar.

| Sıra | Yemin | Eklediği tek kural |
|---:|---|---|
| 1 | Kalın Tekneler | Düşman Gövdesi %10 artar |
| 2 | Uzun Hafıza | Her ikinci liman varışında Baskı 1 fazla artar |
| 3 | Kısa Sabır | Dertlerin süresi 1 vardiya kısalır, en az 2 kalır |
| 4 | Derin Cep | Kazanma eşiği 10 sekizlik artar |

Her yemin oyunun bir köşesine dokunur: savaş, Kraliyet, siyaset, para.

### 2.3 Değişmeyenler

- Her düzeyde iki kayıp vardır ve bütün toparlanma yolları açıktır.
- Zorluk öğrenilmiş bir kuralı değiştirmez, yalnızca sayı değiştirir.
- Tur sırasında yalnızca Sakin Sular'a inilebilir. Etkisi sıradaki limanda başlar, tur Sakin Sular olarak kaydedilir.

## 3. Kayıt ve geri alma

### 3.1 Kayıt

- Üç profil vardır. Her profilde tek süren tur bulunur, son iki yedek saklanır.
- Kabul edilen her komuttan sonra kendiliğinden kaydedilir. Savaşta kuyruk düzenlerken kaydedilmez; tur işlenince kaydedilir.
- Vardiyanın ne getirdiği görüldüğü anda kayda geçer. Çıkıp girmek onu değiştirmez.
- Rastgelelik kaydın parçasıdır. Aynı seçim aynı sonucu verir.
- Karar ortasında çıkan oyuncu aynı karara döner.
- Tur istenen anda bırakılabilir. Bırakılan tur kayıp sayılmaz ve sayfa vermez.

Dosya biçimi [07-teknik-temel.md](07-teknik-temel.md) TK-09'dadır.

### 3.2 Neyi, ne zamana kadar geri alabilirsin

| Yer | Serbest mi | Sınır |
|---|---|---|
| Savaşta kart sırası | Evet | "Turu oyna" |
| Limanda alım, onarım, donanım, talim | Evet | O ekrandan çıkış |
| Sefer parası ve bölüşme tutumu | Evet | Tutumu onaylama |
| Sefer, rota, erzak | Evet | Kalkış |
| Olay, sahne, buyruk, temas emri, savaş sonrası emir, ganimet kararı, Rooke'a cevap | Hayır | Onaylanan basış. "Kararlarda onay iste" ikinci basış ekler |
| Oylama, teslim, saklama, Madde oyu, son sefer | Hayır | Sonuçları sayan ayrı onay ekranı; her ayarda çıkar |

### 3.3 Geri alma yardımı

- Kapalı gelir, ayarlardan açılır.
- Bulunduğun sefere veya limana ait son üç kayıt noktasından birine döner.
- Kalkışın, varışın, oylama sonucunun ve tur sonunun ötesine geçmez.
- Bedeli yoktur. Açılışlar ve zafer olağan sayılır, arşiv yalnızca not düşer.
- Yanlış basan, yanlış okuyan veya çabuk yorulan oyuncu içindir. Aynı seçim aynı sonucu verdiği için zar değiştirmez.

### 3.4 Geri Dönüş Yok

Tur başında seçilebilen bir seçenektir. O turda geri alma ve zorluk düşürme kapanır, arşivde küçük bir işaret görünür. Hiçbir şey açmaz. Öbür erişilebilirlik ayarlarının hepsi açık kalır.

## 4. Oyuncu neyi bilir

Dört düzey vardır:

- **Kesin:** gerçek sayı.
- **Aralık:** en düşük ve en yüksek değer.
- **Eğilim:** yön ve neden, sayı olmadan.
- **Gizli:** gösterilmez. Ekran, tabloda yazan yerlerde bir şeyin gizli olduğunu söyler.

| Alan | Değer | Düzey | Nasıl gösterilir | Ne zaman kesinleşir |
|---|---|---|---|---|
| Gemi | Gövde, Arma, Tayfa, Hazırlık, Barut, Erzak | **Kesin** | Değer / en yüksek değer. Eşiğe yaklaşınca eşiğin ne yapacağı yazılır. | — |
| Gemi | Erzağın yettiği vardiya | **Kesin** | Bugünkü tayfayla kaç vardiya yeteceği. | — |
| Para | Ortak kasa, ihtiyat, borç | **Kesin** | Üç ayrı satır. Borcun vadesi liman sayısıyla yazılır. | — |
| Para | Kaptanın Payı ve eşik | **Kesin** | Pay / eşik. Deftere girmeyen kese yalnız kaptanın kendi hesabında görünür. | — |
| Para | Taşınan ganimet ve yük değeri | **Aralık** | En düşük ve en yüksek satış geliri. | Satış limanında ya da gözlemle |
| Para | Her tutumun bölüşme sonucu | **Kesin** | Onaydan önce herkesin payı satır satır yazılır. | — |
| Siyaset | Dört sütun | **Kesin** | −5 ile +5 arası sayı ve son üç neden. | — |
| Siyaset | Güven | **Kesin** | Önce bir söz: Düşman (−5…−3), Soğuk (−2, −1), Kararsız (0), Yakın (1, 2), Sadık (3…5). Üzerine gelince sayı ve son üç neden. | — |
| Siyaset | Grubun sıradaki adımı | **Eğilim** | Yukarı veya aşağı ok ve kime doğru kaydığı. | Gözlemle |
| Siyaset | Söylenmiş dert | **Kesin** | Sahibi, nedeni, şiddeti, son vardiyası ve çözüm yolları. | — |
| Siyaset | Biriken dert | **Eğilim** | Kişinin yanında bir ünlem: aklında bir şey var. | Gözlemle ya da söylenince |
| Siyaset | Sözler | **Kesin** | Kime, ne, kaç vardiya kaldı. | — |
| Siyaset | Oy tahmini | **Kesin** | Seninle, karşında, kararsız blok sayısı; her oyun toplamı satır satır açılır. | — |
| Siyaset | Kararsız oyun payı | **Gizli** | Kararsızların payı oylama anında açılır. Gizli olduğu yazılır. | Sayım anında |
| Siyaset | Arkandan konuşulanlar | **Gizli** | Yalnız sana ulaşan söz gösterilir. Görmediğin bir olay güveni değiştirdiyse neden satırında “Nedeni sana ulaşmadı” yazar; kimin ne yaptığı yazılmaz. | — |
| Siyaset | Rooke'un suskunluğu | **Eğilim** | Güvende, sallantıda, kırılmak üzere. | Saklama düğmesinde ve gözlemle |
| Baskı | Baskı, aşama, sıradaki eşik | **Kesin** | Sayı, aşama adı, sonraki aşamaya kalan. | — |
| Baskı | Kararların Baskıya etkisi | **Kesin** | Her kararın Baskıya etkisi karardan önce yazılır. | — |
| Baskı | Tutuklanma tehlikesi | **Kesin** | Yüzde olarak, limana girmeden önce. | — |
| Rota | Seferin süresi, etiketleri, temas ve kademe yüzdeleri | **Kesin** | Sefer kartında. | — |
| Rota | Gelecek vardiyaların türü | **Gizli** | Sıra bilinmez. | Gözlemle, bir vardiya önceden |
| Rota | Bu seferde temas olup olmadığı | **Gizli** | Yalnız yüzdesi bilinir. | Gözlemle ya da gelince |
| Olay | Seçeneğin gemi ve para etkisi | **Kesin** | Seçeneğin altında sayı olarak. | — |
| Olay | Seçeneğin sütun etkisi | **Kesin** | Sütunun simgesi, adı ve sayısı. | — |
| Olay | Seçeneğin güven etkisi | **Eğilim** | Kimin sevineceği veya darılacağı ok ile. Sayı seçimden sonra yazılır. | Seçimden sonra |
| Olay | Seçeneğin riski | **Kesin** | Yüzde ve kötü sonucun sayıları. | — |
| Olay | Seçeneğin devamı | **Eğilim** | “Bunun devamı olabilir” yazısı. Ne zaman ve ne olduğu yazmaz. | — |
| Olay | Kural açan bayrak | **Kesin** | Yalnız kural açan bayrak yazılır: `flag.lead_known` için “sıradaki limanda bir iz”. Hikâye bayrağı gösterilmez. | — |
| Olay | Kimin gördüğü | **Kesin** | Tanıkların adları. | — |
| Temas | Geminin bayrağı, boyu, kademesi | **Kesin** | İlk bakışta. | — |
| Temas | Tanınmamış geminin Gövdesi ve Tayfası | **Aralık** | En düşük ve en yüksek değer. | Tanıma düzeyi 2'de ya da savaşta |
| Temas | Ganimetin değeri | **Aralık** | Kademenin alt ve üst sınırı. | Satıştan sonra |
| Temas | Ganimet kararının sonucu | **Kesin** | Çekme gideri, giden tayfa, savaşa kalan Tayfa, Baskı ve sütun değişimi, gemi alıcısı. Yalnız satış değeri aralıktır. | — |
| Savaş | Beş kişiden kimin, hangi kayıpta vurulacağı | **Kesin** | Eşik Tayfa sayısının açıklamasında hep yazar. Kayıp yaklaşınca kişinin adı savaş ekranına gelir. | — |
| Savaş | Savaş sonrası emrin sonucu | **Kesin** | Üç düğmenin üstünde sayı olarak. | — |
| Savaş | Düşmanın bu turki niyeti | **Kesin** | Kural kitabı 12. bölüm. | — |
| Savaş | İki geminin savaş değerleri | **Kesin** | Kural kitabı 12. bölüm. | — |
| Savaş | Düşmanın sonraki niyetleri | **Gizli** | Yalnız bu turun niyeti görünür. | Sırası gelince |
| Savaş | Çekme destesinin sırası | **Gizli** | İçindeki kartlar görünür, sırası görünmez. | — |
| İlerleme | Açılış sırası | **Kesin** | Sonraki paketin ne açtığı baştan yazılıdır. | — |

**Üç kural.**

1. Kesin olmayan her değer bunu sözle belirtir: "yaklaşık", "bilinmiyor". Yalnız renk yetmez.
2. Her değişikliğin "neden değişti?" satırı vardır. Zincir ilk olaydan son sayıya kadar açılır.
3. Gizli bilgi oyuncu kaybettikten sonra açılır. Tur özetinde son oylamanın bütün satırları ve gizli paylar yazar.

**Neden güven sayısı açık?** Oylamada her sayı zaten görünür. Güveni önceden saklamak yalnızca sonradan "bunu neden söylemedin" dedirtir. Ekran önce sözü gösterir, sayı isteyene açılır.

## 5. Erişilebilirlik tabanı

Bunlar ayar değildir, her ekranda her zaman geçerlidir.

| Konu | Kural |
|---|---|
| Yazı boyutu | 1080p'de hiçbir yazı 18 pikselden küçük değildir. Gövde metni başlangıçta en az 22 piksel |
| Büyütme | Her ekran %200 yazıda bilgi kaybetmeden çalışır, yalnızca tek yönde kaydırılır |
| Satır | En çok 80 karakter, 1,5 satır aralığı, sola dayalı |
| Karşıtlık | Olağan yazı ve önemli simge 4,5:1. Büyük yazı ve kapalı seçenek 3:1. Yüksek karşıtlıkta her şey 7:1 |
| Renk | Hiçbir anlam yalnız renkle verilmez; yanında simge, biçim veya söz vardır |
| Kumanda | Yön, onay ve geri ile her şey yapılır. Sürükleme ve iki tuşa birden basma gerekmez. Basılı tutma ayarla kaldırılır |
| Süre | Hiçbir kararın süresi yoktur. Hiçbir yazı kendiliğinden kaybolmaz |
| Ses | Bilgi taşıyan her sesin görünen bir karşılığı vardır |
| Parlama | Hiçbir şey bir saniyede üçten çok yanıp sönmez |
| Resim | Resmin içinde yazı yoktur, logo dışında |
| Kapalı seçenek | Görünür kalır ve nedeni yazar. Tek istisna Bölüm 5.1 |
| Terim | Denizcilik ve para sözleri metnin içinden sözlüğe açılır |

Yazı, karşıtlık ve süre sayıları Xbox Erişilebilirlik Kılavuzu 101, 102 ve 116'dan alındı. Parlama sınırı WCAG 2.3.1'dir.

### 5.1 Hiç gösterilmeyen seçenek

Tutmayan koşullarından biri `flag.*` veya `alive.*` olan seçenek hiç gösterilmez. Çünkü nedeni yazmak, oyuncunun görmediği bir sahneyi ya da bir sırrı ele verir.

| Tutmayan koşul | Oyuncu ne görür |
|---|---|
| Para, gemi değeri, sütun, güven, Baskı, sefer, rota | Seçenek kapalı durur, nedeni yazar: “Kasada 10 sekizlik gerekir” |
| Bir Madde veya serdümenin onayı | Seçenek kapalı durur, nedeni yazar |
| Hikâye bayrağı ya da kişinin sağ ve görevde olması | Seçenek görünmez |
| İkisi birden | Seçenek görünmez |

Her listede koşulsuz bir seçenek bulunduğu için gizleme listeyi boşaltamaz. Tutmayan kart etkisi de panelde yazmaz: destede olmayan kartı çıkarmak ya da sınırı dolmuş kartı eklemek hiçbir şey yapmaz.

## 6. Ayarlar

İlk açılış dört soru sorar: yazı boyutu, karşıtlık, hareket, tuşlar. Bütün ayarlar hikâyenin ilk satırından önce açılabilir ve tur sırasında hemen işler.

| Bölüm | Ayar | Başlangıç | Değerler |
|---|---|---|---|
| Yazı | Yazı boyutu | %100 | %100, %115, %135, %150, %175, %200 |
| Yazı | Sade yazı tipi | kapalı | kapalı, açık |
| Yazı | Geniş aralık | kapalı | kapalı, açık |
| Yazı | Yazının akışı | anında | anında, hızlı, yavaş |
| Görme | Yüksek karşıtlık | kapalı | kapalı, koyu, açık renk |
| Görme | Renk takımı | olağan | olağan, kırmızı-yeşil güvenli, mavi-sarı güvenli |
| Görme | Arka planı karart | %0 | %0, %25, %50, %75, %100 |
| Görme | Ekran okuma | kapalı | kapalı, açık |
| Hareket | Az hareket | kapalı | kapalı, açık |
| Hareket | Sarsıntı | %50 | %0, %25, %50, %75, %100 |
| Hareket | Parlama | %50 | %0, %50, %100 |
| Hareket | Yağmur ve duman yoğunluğu | %100 | %0, %50, %100 |
| Hareket | Canlandırma hızı | olağan | olağan, hızlı, atla |
| Kumanda | Tuşları değiştir | olağan düzen | boştaki her tuş ve düğme |
| Kumanda | Kararlarda onay iste | önemli olanlar | hiç, önemli olanlar, her zaman |
| Kumanda | Onay biçimi | basılı tut | basılı tut, iki kez bas |
| Kumanda | Tekrar gecikmesi | olağan | kapalı, olağan, uzun |
| Ses | Ses yazıları | önemli olanlar | kapalı, önemli olanlar, hepsi |
| Ses | Altyazı zemini | %80 | %0, %50, %80, %100 |
| Ses | Ses düzeyleri | %80 | ana, müzik, deniz, etkiler, arayüz, sesler |
| Anlama | Sözlük ipuçları | açık | açık, kapalı |
| Anlama | Öğretici | ilk tur | ilk tur, her zaman, kapalı |
| Anlama | Dönüş özeti | aradan sonra | aradan sonra, her zaman, kapalı |
| Anlama | Ayrıntılı günlük | kapalı | kapalı, açık |
| Yardım | Kararı geri alma | kapalı | kapalı, açık |
| Yardım | Her şeyi aç | kapalı | kapalı, açık |

## 7. Söz verilmeyenler

- Tam seslendirme yoktur.
- Ekran okuma sunulur, ama görmeyen oyuncularla sınanmadı. Oyunun yazı okumadan oynanabildiği söylenmez.
- Tek elle veya gözle oynama için tuş değiştirmenin ötesinde özel düzen yoktur.

## 8. Yayından önce sınanacaklar

1. Yalnız klavyeyle tam tur
2. Yalnız kumandayla tam tur
3. %200 yazıyla, 1280 × 800 ve 1920 × 1080 ekranda tam tur
4. Yüksek karşıtlık ve az hareketle tam tur
5. Ses kapalı tam tur
6. Engelli oyuncularla oturum. **Henüz yapılmadı.**

## 9. Kaynaklar

- [XAG 101: Yazı](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/101): PC için 1080p'de en az 18 piksel, %200 büyütme, satır kuralları.
- [XAG 102: Karşıtlık](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102): 4,5:1, 3:1, 7:1.
- [XAG 116: Süre](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/116).
- `accessibility.json` içindeki öteki XAG numaraları bu çalışmada sayfa sayfa okunmadı; uygulamadan önce [güncel kılavuzda](https://docs.xbox.com/build/game-principles/accessibility/xbox-accessibility-guidelines) doğrulanmalıdır.
