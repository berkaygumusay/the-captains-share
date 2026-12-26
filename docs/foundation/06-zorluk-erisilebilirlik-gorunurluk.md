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

Eşik, başlangıç farkı ve son seferin açılış ateşi `run.json` dosyasındadır; tablo oradan okunmuştur. Seçilen hayal eşiği ayrıca düşürebilir. Düşman Gövdesi yukarı yuvarlanır.

Üç düzeyin kazanma oranı da botlarla ölçülür ([04](04-ekonomi-siyaset-baski.md) Bölüm 9.6). Kabul ölçütü olan yalnızca Açık Deniz'dir (R1). Üçü de insanla doğrulanmadı.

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
- Zorluk öğrenilmiş bir kuralı değiştirmez, yalnızca sayı değiştirir. Tek istisna: Sakin Sular'da kararsız oy kaptanındır. Oylama ekranı bunu kararsız oyun yanında yazar.
- Tur sırasında yalnızca Sakin Sular'a inilebilir. Sıradaki limandan başlayarak eşik, düşman Gövdesi, kararsız oy ve son seferin açılış ateşi Sakin Sular'ınki olur. Başlangıçta verilen kasa, güven ve Baskı değişmez. Tur Sakin Sular olarak kaydedilir.

## 3. Kayıt ve geri alma

### 3.1 Kayıt

- Üç profil vardır. Her profilde tek süren tur bulunur, son iki yedek saklanır.
- Kabul edilen her komuttan sonra kendiliğinden kaydedilir. Savaşta kuyruk düzenlerken kaydedilmez; tur işlenince kaydedilir.
- Vardiyanın ne getirdiği görüldüğü anda kayda geçer. Çıkıp girmek onu değiştirmez.
- Rastgelelik kaydın parçasıdır. Aynı seçim aynı sonucu verir.
- Karar ortasında çıkan oyuncu aynı karara döner.
- Tur istenen anda bırakılabilir. Bırakılan tur kayıp sayılmaz; yedinci sefer bitmeden bırakılırsa sayfa vermez. Yedinci seferi bitirdikten sonra bırakılan tur bitmiş tur gibi sayfa verir ([05](05-sefer-olay-ilerleme.md) Bölüm 14.3).

Dosya biçimi [07-teknik-temel.md](07-teknik-temel.md) TK-09'dadır.

### 3.2 Neyi, ne zamana kadar geri alabilirsin

| Yer | Serbest mi | Sınır |
|---|---|---|
| Savaşta kart sırası | Evet | "Turu oyna" |
| Limanda alım, onarım, donanım, talim | Evet | O ekrandan çıkış |
| Donatım payı, ihtiyattan alınan, işaretlenen işler ve bölüşme tutumu | Evet | Tutumu onaylama |
| Sefer, rota, erzak | Evet | Kalkış |
| Olay, sahne, buyruk, temas emri, savaş sonrası emir, ganimet kararı, dilekçe cevabı, kapanışta açık söze cevap, Rooke'a cevap, satılmayan ganimet gemisini bırakma | Hayır | Onaylanan basış. "Kararlarda onay iste" ikinci basış ekler |
| Oylama, teslim, saklama, Madde oyu, hesabı kapatma, son çıkış | Hayır | Sonuçları sayan ayrı onay ekranı; her ayarda çıkar |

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
| Para | Kaptanın adı | **Kesin** | Bu seferin yüzdesi ve sonraki seferinki, sefer kartında: "Adın: %60, sonra %75". | — |
| Para | Donatım faturası, ihtiyattan alınan, bölüşmeyi açan en az tutar | **Kesin** | Hesap masasında. İhtiyattan alınan 0'dan başlar, kaptan artırır. | — |
| Para | Liman fiyatı, hizmet sınırı, aşama zammı | **Kesin** | Basmadan önce toplam tutar ve sınır. Zam, aşamanın adıyla yazar. | — |
| Para | Taşınan ganimet ve yük değeri | **Aralık** | En düşük ve en yüksek satış geliri. | Satış limanında ya da gözlemle |
| Para | Her tutumun bölüşme sonucu | **Kesin** | Onaydan önce herkesin payı satır satır yazılır. | — |
| Siyaset | Dört sütun | **Kesin** | −5 ile +5 arası sayı ve son üç neden. | — |
| Siyaset | Güven | **Kesin** | Önce bir söz: Düşman (−5…−3), Soğuk (−2, −1), Kararsız (0), Yakın (1, 2), Sadık (3…5). Üzerine gelince sayı ve son üç neden. | — |
| Siyaset | Grubun sıradaki adımı | **Eğilim** | Yukarı veya aşağı ok ve kime doğru kaydığı. | Gözlemle |
| Siyaset | Söylenmiş dert | **Kesin** | Sahibi, nedeni, şiddeti, son vardiyası ve çözüm yolları. | — |
| Siyaset | Biriken dert | **Eğilim** | Kişinin yanında bir ünlem: aklında bir şey var. | Gözlemle ya da söylenince |
| Siyaset | Sözler | **Kesin** | Kime, ne, kaç vardiya kaldı. Bir seçenek açık bir sözü tutuyor ya da bozuyorsa seçeneğin altında yazar (`promise_rules`). | — |
| Siyaset | Oy tahmini | **Kesin** | Seninle, karşında, kararsız blok sayısı; her oyun toplamı satır satır açılır. | — |
| Siyaset | Meydan okumanın gelmesi için ne eksik | **Kesin** | Mürettebat panelinde tek satır: gereken dert şiddeti, gereken kesin karşı oy, en erken kaç vardiya sonra, bu dönemde kaç tane kaldığı (`politics.json` `challenge`). | — |
| Siyaset | Kararsız oyun payı | **Gizli** | Kararsızların payı oylama anında açılır. Gizli olduğu yazılır. | Sayım anında |
| Siyaset | Arkandan konuşulanlar | **Gizli** | Yalnız sana ulaşan söz gösterilir. Söylenti güven değiştirmez; güveni değiştiren her olgunun nedeni açıktır. | — |
| Siyaset | Rooke'un suskunluğu | **Eğilim** | Güvende, sallantıda, kırılmak üzere. | Saklama düğmesinde ve gözlemle |
| Siyaset | Son denetimde Rooke'un istediği güven | **Kesin** | Kaptanın kendi hesabında ve "Hesabı kapat" ekranında: gereken, bugünkü, tutmazsa ne olacağı. Denetim fiyat söylemez. | — |
| Baskı | Baskı, aşama, sıradaki eşik | **Kesin** | Sayı, aşama adı, sonraki aşamaya kalan. | — |
| Baskı | Kararların Baskıya etkisi | **Kesin** | Her kararın Baskıya etkisi karardan önce yazılır. | — |
| Baskı | Uzayan turun bedeli | **Kesin** | 5. limandan başlayarak Baskı panelinde: "7. seferden başlayarak her kalkış +9". | — |
| Baskı | Eşikten sonra bir seferin bedeli | **Kesin** | Hesap kapatma ekranında, "Bir sefer daha" düğmesinde: Baskı, varılacak aşama, Adalet ve güven. | — |
| Baskı | Son seferin avcı sayısı ve açılış ateşi | **Kesin** | Baskı panelinde, her aşama için: "Bugün kapatsan: 1 avcı, Gövde −14, Arma −5". Kapanış ekranında her çıkış için ayrı yazar. | — |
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
| Temas | Ganimetin değeri | **Aralık** | Kademenin sınırları × kaptanın adı × bölge, aşağı yuvarlanır. Peşine düş düğmesinde ayrıca kovalamaca değeri yazar (%40): yakalanınca teslim olan gemi yükünün gerisini denize atar. | Satıştan sonra |
| Temas | Ganimet kararının sonucu | **Kesin** | Çekme gideri, giden tayfa, savaşa kalan Tayfa, Baskı ve sütun değişimi, gemi alıcısı. Yalnız satış değeri aralıktır. | — |
| Savaş | Beş kişiden kimin, hangi kayıpta vurulacağı | **Kesin** | Eşik Tayfa sayısının açıklamasında hep yazar. Kayıp yaklaşınca kişinin adı savaş ekranına gelir. | — |
| Savaş | Savaş sonrası emrin sonucu | **Kesin** | Üç düğmenin üstünde sayı olarak. | — |
| Savaş | Düşmanın bu turki niyeti | **Kesin** | Kural kitabı 12. bölüm. | — |
| Savaş | İki geminin savaş değerleri | **Kesin** | Kural kitabı 12. bölüm. | — |
| Savaş | Bu tur batma tehlikesi | **Kesin** | Niyet panelinde. Sıraya konan her kartla yeniden hesaplanır. | — |
| Savaş | Etkin koşullar ve önleme havuzu | **Kesin** | Mesafe şeridinin altında simge satırı; odaklanınca adı, etkisi ve süresi. | — |
| Savaş | Teslimin bedeli, düşmanın teslim çağrısı ve süresi | **Kesin** | Teklif kâğıdında ve onay kutusunda: ne gider, ne kalır, kaç tur geçerli, reddedersen ne olur. | — |
| Savaş | Havanın kararacağı tur | **Kesin** | Tur sayacının açıklamasında. | — |
| Savaş | Düşmanın sonraki niyetleri | **Gizli** | Yalnız bu turun niyeti görünür. | Sırası gelince |
| Savaş | Çekme destesinin sırası | **Gizli** | İçindeki kartlar görünür, sırası görünmez. | — |
| Kapanış | Hesabın kapanması için ne eksik | **Kesin** | Limanda, kapalı duran "Hesabı kapat" düğmesinde: eksik pay, kalan sefer, açık borç ya da alacak (`run.json` `settlement.requires`). | — |
| Kapanış | 7. seferden sonra eşiğin altında kalan tur | **Kesin** | "Rota seç" düğmesinin üstünde tek satır: eksik pay, ganimetin yüzdesi, kalkışın Baskısı, turun burada bırakılabileceği ve sayfaların sayılacağı. | — |
| Kapanış | Kapatmanın bedeli | **Kesin** | Hesap kapatma ekranında: satılacaklar, borç, tazminat, son bölüşmeden sana düşecek, açık her sözün bedeli ve ödeyince kalan pay. Eşik son denetimden sonra bir daha sınanmaz. | — |
| Kapanış | Her çıkışın bedeli | **Kesin** | Vardiya, pay, Baskı, güven, avcı, açılış ateşi; kapalıysa nedeni. | — |
| Kapanış | Mürettebatın bugünkü sayımı | **Kesin** | Son çıkışın onay kutusunda: "Bugün sayılsa: 21 seninle, 6 karşında". Rakip kazanabiliyorsa kutu bunu uyarı olarak yazar. Son seferdeki sayımın çubuğu her turda gösterilir. | — |
| Kapanış | Son avdan payın | **Aralık** | Ayartmanın emir düğmesinde: "Sana düşecek: yaklaşık 178–228, eşiğe sayılmaz". | Tur özetinde, kendi satırında |
| İlerleme | Açılış sırası | **Kesin** | Sonraki paketin ne açtığı baştan yazılıdır. | — |

**Üç kural.**

1. Kesin olmayan her değer bunu sözle belirtir: "yaklaşık", "bilinmiyor". Yalnız renk yetmez.
2. Her değişikliğin "neden değişti?" satırı vardır. Zincir ilk olaydan son sayıya kadar açılır.
3. Gizli bilgi oyuncu kaybettikten sonra açılır. Tur özetinde son oylamanın bütün satırları ve gizli paylar yazar.

**Neden güven sayısı açık?** Oylamada her sayı zaten görünür. Güveni önceden saklamak yalnızca sonradan "bunu neden söylemedin" dedirtir. Ekran önce sözü gösterir, sayı isteyene açılır.

### 4.1 Turu belirleyen sayılar ilk ne zaman görünür

Bir turu kazandıran ya da bitiren sayı, oyuncu ona karşı bir şey yapabilirken görünür. Aşağıdaki an, sayının **en geç** göründüğü andır. Veride aynı bilgi `difficulty.json` `visibility.rows` içindeki `first_seen` alanındadır.

| Sayı | İlk göründüğü an | O sırada ne yapılabilir | Sayının sahibi |
|---|---|---|---|
| Kazanma eşiği | Yeni tur ekranı | Zorluk ve hayal seçilir | `run.json` `victory` |
| Kaptanın adının yüzdesi | İlk sefer kartı | Av ya da ücretli iş seçilir | `economy.json` `captain_name_value_percent` |
| Ganimetin değeri, kovalamacanın %40'ı | Gemi görününce, emirden önce | Peşine düşülür, saldırılır ya da vazgeçilir | `economy.json` `targets`, `conditions.json` `chase_mode` |
| Bu tur batma tehlikesi | Turun başı | Siper, onarım, kaçış, teslim | Kural kitabı 12 |
| Teslimin bedeli | İlk savaş, "Teslim ol" onay kutusu | Savaşı sürdürmek hâlâ mümkündür | `economy.json` `surrender_terms` |
| Meydan okuma için ne eksik | İlk söylenmiş dert | Dert kapatılır, söz tutulur, pay bölünür | `politics.json` `challenge` |
| Oyların bugünkü dağılımı | İlk limandan sonra, mürettebat paneli | Aynı | `politics.json` `vote` |
| Rooke'un susması için gereken güven | İlk saklamadan önce, "Sakla" düğmesi | Saklanmaz | `economy.json` `concealment` |
| Son denetimin istediği güven | Kese saklandığı an, sonra hesap kapatma ekranı | Rooke'un güveni kazanılır, açık bedel ödenir | `economy.json` `settlement_audit` |
| Uzayan turun Baskısı | 5. seferi kapatan liman | Bir tam sefer daha vardır | `pressure.json` `farming_brake` |
| Avcı sayısı ve açılış ateşi | Baskı paneli ilk açıldığında | Rüşvet, onarım, daha erken kapatma | `pressure.json` `stages`, `final_voyage` |
| Kapatmanın ve her çıkışın bedeli | Hesap kapatma ekranı ilk açıldığında | Limandaki bütün işler hâlâ açıktır | `run.json` `settlement`, `final_voyage.exits` |
| Mürettebatın bugünkü sayımı | Hesap kapatma ekranı ve son çıkışın onayı | Kapatmaktan vazgeçilir; son çıkışta yalnız çıkış değişir | `run.json` `final_voyage.confidence_test` |

## 5. Erişilebilirlik tabanı

Bunlar ayar değildir, her ekranda her zaman geçerlidir.

| Konu | Kural |
|---|---|
| Yazı boyutu | 1080p'de hiçbir yazı 18 pikselden küçük değildir. Gövde metni başlangıçta en az 22 piksel |
| Büyütme | Her ekran %200 yazıda bilgi kaybetmeden çalışır, yalnızca tek yönde kaydırılır. %150'den başlayarak ekran sayfalara bölünür ([08](08-gorsel-ses-arayuz.md) Bölüm 12.5) |
| Satır | En çok 80 karakter, sola dayalı. 1,5 satır aralığı gövde ve söz metnindedir (`body`, `speech`); etiket, düğme ve kart metninde en az 1,3, başlıkta ve tek duran sayıda en az 1,1. Geniş aralık ayarı hepsini 1,5 yapar |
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
