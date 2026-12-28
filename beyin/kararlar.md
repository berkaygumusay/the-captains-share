# Kararlar

Tam ve resmî kayıt: [karar kaydı](../docs/production/decision-log.csv). Burası onun kısa Türkçesidir; her kararı ayrı ayrı, akış sırasıyla okumak için [karar sayfası](../docs/foundation/okuma/kararlar.html) var. Bir karar değişirse önce kayda yeni satır eklenir, sonra burası düzeltilir. `[P]` değişmez kuraldır, `[T]` denemeyle ayarlanır, `[E]` kanıt bekler.

## Senin kararların

26 Aralık 2026'da onunun da kalmasını istedin. Bunları yalnızca sen değiştirebilirsin (DEC-PRODUCT-008).

| Karar | Kayıt |
|---|---|
| Gerçekçi ama kurgusal 1716–1718 Atlantik'i | DEC-PRODUCT-008 |
| Yalnızca iki kaybetme yolu: gemi savaşta batar ya da mürettebat kaptanı oyla indirir | DEC-PRODUCT-002 |
| Tek aktif gemi, filo yok | DEC-PRODUCT-003 |
| Tam beş ana karakter; turlar arasında kalıcı güç yok | DEC-PRODUCT-005 |
| Savaşta ıska yok; düşmanın niyeti görünür | DEC-COMBAT-001, DEC-COMBAT-007 |
| Başarılı tur 75–110 dakika, 5–7 sefer | DEC-PACING-001 |
| Oyun içinde canlı yapay zekâ yok; görseller önceden üretilir ve elle düzeltilir | DEC-PRODUCT-004, DEC-ART-001…002 |
| Diyalog hazır seçeneklerle | SCOPE-DEFER-004 |
| İçerik hedefi: 3 bölge, 6 liman, 144 olay, 24 zincir, 20 temas, 108 kart, 14 düşman, 27 Madde, 32 ekipman | DEC-SCOPE-001 |

Aynı gün ayrıca: **GitHub deposu herkese açık kalacak** (DEC-PRODUCTION-007). **Biten iş ilerledikçe commit'lenecek, gün sonunda depoya gönderilecek** (DEC-PRODUCTION-008).

27 Aralık 2026'da, Temmuz'da kabul edilmiş savaş kurallarında yapılan dört değişikliğin **kalmasını istedin**:

| Karar | Kayıt |
|---|---|
| Rampa adam kaybettirir; Siper Al bunu önlemez; tayfa 24 ya da altındaysa rampa yapılamaz | DEC-COMBAT-038 |
| "Küpeşteden Öteye" ikinci ele geçirme kartıdır; Konum ve Arma aramaz, bedeli daha yüksektir | DEC-COMBAT-039 |
| Tüccar Snovu kaçarken mesafe açar, yanaşınca ateş eder, Direnci düşünce teslim olur | DEC-COMBAT-040 |
| Düşman sabit sırayla değil duruma göre davranır; niyeti görünür, zar yoktur | DEC-COMBAT-041 |

Temelleri bitirme işini 26 Aralık'ta bana devrettin. Aşağıda "Senin verdiğin yetkiyle" yazan bölümdekileri tek tek onaylamadın. Beğenmediğini söylersen değişir.

## Temmuz 2026'da kabul edilen kurallar

| Konu | Kısaca | Kayıt |
|---|---|---|
| Ürün | Savaş, ganimet ve siyaset aynı olguları paylaşır; kayıplar ortak biçimde yazılır | DEC-PRODUCT-001…006 |
| Tempo | Her vardiyada tek sonuç, boş dolgu yok, siyaset ve bölüşme kısılmaz | DEC-PACING-001…008 |
| Savaş | 13 adımlı tur, kart sırası onaylanınca kilitlenir, teslim ve kaçış kaybettirmez | DEC-COMBAT-001…022 |
| Ekonomi | Çift taraflı hesap, kalan kuruş ihtiyata, kaptanın payı ayrı mal | DEC-ECONOMY-001…003 |
| Siyaset | Dert ancak kanıtla doğar, oy tahmini görünür, eşitlik kaptanı korur | DEC-POLITICS-001…005, DEC-INTEGRATION-001 |
| Veri | Oyun verisi JSON | DEC-CONTENT-001 |
| Kapılar | 1. ve 2. hafta kapandı; anlaşılırlık ve denge insanla kanıtlanacak | DEC-M0W1-001, DEC-M0W2-001, DEC-VALIDATION-001…002 |

## Senin verdiğin yetkiyle, 26 ve 27 Aralık 2026

### Savaş

| Karar | Kayıt |
|---|---|
| Tam savaşta düşman koşulsuz teslim olmaz, Direnci düşünce teslim olur; kısa kovalamacada yakalanan kolay gemi hemen teslim olur | DEC-COMBAT-023 |
| 8. turda gece iner, 11. turdan uzun savaş olmaz | DEC-COMBAT-024 |
| Hazırlık, Arma ve Tayfa azalınca savaşta görünür bedeli olur | DEC-COMBAT-025 |
| Rampa, düşmanın kalan tayfasına göre adam götürür; Pala Talimi bu kaybı 4 azaltır | DEC-COMBAT-026 |
| Düşmanın alışkanlığı görünür, zar atmaz | DEC-COMBAT-027 |
| Kovalamaca en çok üç turdur; kaçamamak hasar verir ama batırmaz | DEC-COMBAT-028 |
| Savaş yalnız ne olduğunu söyler; sonucu siyaset ve ekonomi hesaplar | DEC-COMBAT-029 |
| Sağlıklı deste 18–22 karttır, 26'yı hiç geçmez | DEC-COMBAT-030 |
| Her düşman ya kaçar ya avlar | DEC-COMBAT-031 |
| "Teslim olmam" ancak gerçek tehlikede Cesaret kazandırır | DEC-COMBAT-032 |
| Tam bir savaştan sonra kaptan üç emirden birini verir, vardiya harcamaz | DEC-COMBAT-033 |
| Tayfa kartı yaralıyı geri getirir, yeni adam yaratmaz | DEC-COMBAT-034 |
| Teslim olunca yük ve ganimet gider, borç 20 artar, barutun yarısı gider; son seferde ayrıca payının ve kesenin dörtte biri gider, Baskı 2 artar | DEC-COMBAT-035 |
| Düşman teslim ol derken niyeti ve batma tehlikesi ekranda kalır | DEC-COMBAT-036 |
| Kovalamaca savaşa dönerse kayıplar kovalamacanın başından sayılır | DEC-COMBAT-037 |
| Planladığın teslimi, turu onaylamadan geri alabilirsin | DEC-COMBAT-042 |
| **Öneri, senin onayını bekliyor:** kartların arayabildiği koşulların listesi uzasın | DEC-COMBAT-043 |
| **Öneri, senin onayını bekliyor:** kovalamacada kaçamamanın hasarını Siper Al önlemesin | DEC-COMBAT-044 |

### Para ve siyaset

| Karar | Kayıt |
|---|---|
| Pay ve oy aynı birimle sayılır; kaptanın oyu yoktur | DEC-ECONOMY-004 |
| Para saklamak kayıt bırakır, sınırı vardır | DEC-ECONOMY-005 |
| Yaralılar sabit listeyle belirlenir | DEC-ECONOMY-006 |
| Payın tamamından vazgeçmek yalnız krizde açılır | DEC-ECONOMY-007 |
| Metindeki her para etkisi hesaba işler | DEC-ECONOMY-008 |
| **Öneri, senin onayını bekliyor:** kaptanın payı bölüşmenin dışında da biraz artabilsin | DEC-ECONOMY-028 |
| Tanınmayan kaptana kiralık iş az para getirir; ücret 4. seferde tam olur, daha artmaz. Kaptanın adı altıncı seferden sonra ganimetin değerini düşürür | DEC-ECONOMY-009 |
| Limanda önce satış ve bölüşme olur, sonra mürettebat konuşur | DEC-ECONOMY-010 |
| Aynı anda tek hesap açıktır; ne zaman açılıp bölüşüldüğü bellidir | DEC-ECONOMY-011…012 |
| Masada sıra: liman ücreti, borç, yaralı, ihtiyat ve donatım, sonra paylar | DEC-ECONOMY-013 |
| Ele geçen gemi için dört seçenek: götür, yükünü alıp bırak, yükünü alıp yak, dokunmadan bırak | DEC-ECONOMY-014 |
| Rooke'un susması bozulunca hemen ele vermez, önce fiyatını söyler; son denetim fiyat söylemez, yakalanan kese tümüyle kumpanyaya geçer | DEC-ECONOMY-015, DEC-ECONOMY-017 |
| Borcun üst sınırı vardır; hesap kapanırken bütün borçlar ödenir | DEC-ECONOMY-016, DEC-ECONOMY-018 |
| Hesap kapatma eşiğine iki kere bakılır; ondan sonra payını eşiğin altına yalnız son çıkışın bedeli indirebilir | DEC-ECONOMY-019 |
| Kaptan bir şey öderse önce gizli kese, sonra pay harcanır | DEC-ECONOMY-020 |
| Liman kesintisi yalnız o limanda gelen paradan alınır; saklarken ücret de sayılır; ambardaki donanım hesap açmaz | DEC-ECONOMY-021…023 |
| Batık aramanın parası nakit gelir; açık hesap kapanmadan yeni ganimet alırsa sırası baştan başlar | DEC-ECONOMY-024…025 |
| Teslimde ambardaki donanım gider, takılı olan kalır | DEC-ECONOMY-026 |
| Rooke'un söylediği fiyat ödenince ya da güveni düzelince unutulur | DEC-ECONOMY-027 |
| Rooke'un susma sınırı görünür | DEC-POLITICS-006 |
| Küçük işler itibarı, büyük işler insanları oynatır | DEC-POLITICS-007 |
| Rakip, kazanabileceğini sayınca meydan okur: ortada en az 2 şiddetinde bir dert ve kaptana karşı kesin %25 oy olmalı | DEC-POLITICS-008 |
| Sekiz seferlik dönemde en çok iki meydan okuma | DEC-POLITICS-009 |
| Aynı dert her şiddette bir kere dinlenir | DEC-POLITICS-010 |
| Oy puanı 1 ve üstüyse kesin senden yana, −2 ve altıysa kesin karşı; −1 ve 0 kararsız | DEC-POLITICS-022 |
| Beş kişiden biri ancak kanlı bir savaşta vurulur; önce yaralanır, ikincide ölebilir, turda en çok biri ölür. Kimin vurulacağı zarla seçilmez, ekranda yazar | DEC-POLITICS-011…012 |
| Dert sahibi ölürse ya da ağır yaralanırsa derdi arkasındaki tayfa devralır, geri vermez; oyu o gün görevde olanlar verir | DEC-POLITICS-013…014 |
| Her sözün neyle tutulduğu yazılıdır; hesap kapanırken ödenir ya da reddedilir. Son seferde verilip kıyıda hâlâ açık olan söz düşer | DEC-POLITICS-015 |
| Son oylamayı, son sefer onayındaki sayım çubuğu önceden haber verir | DEC-POLITICS-016 |
| Birini ödüllendirmek rakibine küçük bir dert açar; her düğme, açacağı derdi basmadan önce söyler | DEC-POLITICS-017, DEC-POLITICS-019 |
| Uyarı en erken 8. vardiyada gelir, oylama uyarıdan sonraki ikinci vardiyada, denizde yapılır; ikinci teslimde uyarı 8. vardiyayı beklemez | DEC-POLITICS-018 |
| Sakin Sular'da kararsız oylar sana gider; rakip orada kazanamayacağı oylamayı da isteyebilir | DEC-POLITICS-023 |
| Oylama beklerken ikinci kez teslim olursan o oylamadan artık kaçış yoktur | DEC-POLITICS-020 |
| Bir dert aynı anda hem sönüp hem vadesini kaçıracaksa önce söner | DEC-POLITICS-021 |
| Kraliyet Baskısı beş görünür aşama; af pahalı ve tek seferlik | DEC-PRESSURE-001 |
| Parası yetmeden 7. sefere çıkan kaptan her kalkışta 9 Baskı alır; oyun bunu önceden söyler | DEC-PRESSURE-002 |
| Denge için ayarlanan üç sayı: son savaşın açılış ateşi, refakat ve batık ücreti | DEC-PRESSURE-003 |
| Her çöküşten en az iki bedelli çıkış, biri hep açık | DEC-RECOVERY-001 |
| Limanda çöküş, kaptan ayrılmak isteyince sorulur; yalnız tutuklanma varışta açılır. Alınamayan eksik parça da çöküş sayılır | DEC-VOYAGE-005, DEC-VOYAGE-008 |

### Sefer ve ilerleme

| Karar | Kayıt |
|---|---|
| Vardiyalar torbadan çekilir: 9 olay ya da temas, 4 sakin, 3 gözlem, 4 siyaset | DEC-PACING-009 |
| Hesap en erken dört seferden sonra kapanır; oyalanmak Baskı getirir | DEC-PACING-010 |
| Süre bütçesi iş iş yazılıdır; hesap kapatma yaklaşık 3 dakikadır, bütün tur yine 75–110 dakikadır | DEC-PACING-013 |
| Son seferde mutlaka gerçek bir savaş olur | DEC-PACING-011 |
| **Öneri, senin onayını bekliyor:** son seferde açlık gibi bir çöküş aynı vardiyanın sonunda sorulsun | DEC-PACING-014 |
| Hesap kapatma, adım adım tek yoldur; parası ödenemeyen son çıkış kapalıdır, koşulsuz bir çıkış hep kalır | DEC-PACING-012, DEC-VOYAGE-009 |
| Son savaşı ve son sayımı hiçbir şey atlatamaz | DEC-VOYAGE-010 |
| İşe yaramayacak buyruk ilk ve son seferde nedeniyle birlikte kapalıdır | DEC-VOYAGE-011…012 |
| Turu istediğin an bırakabilirsin | DEC-PRODUCT-007 |
| Limanda üç sefer önerisi, üç kaptan işi | DEC-VOYAGE-001 |
| Uzak durmak kaçan ve bekleyen gemiye karşı hep açık | DEC-VOYAGE-002 |
| Ele geçen şalopa turda bir kere ana gemi olabilir (M4) | DEC-VOYAGE-003 |
| Harrow her turda bir kere döner | DEC-VOYAGE-004 |
| İki ana kişinin çarpışması, hikâyelerinin son adımından önce gelir | DEC-VOYAGE-006 |
| Bu profilin hiç okumadığı sahneler öne alınır | DEC-VOYAGE-007 |
| Temas havuzu bitse de denizde hep bir gemi çıkar; zengin sularda devriye daha sıktır | DEC-VOYAGE-013…014 |
| Satın aldığın haber doğru kalır: devriye çıkacaksa haber bunu söyler. Kaçan gemi av, kaçmayan tetikte, devriye hep avcıdır | DEC-VOYAGE-016…017 |
| Erzak alacak parası kalmayan kumpanyaya kısa bir geçiş kartı verilir | DEC-VOYAGE-015 |
| Kazanılan da kaybedilen de yeni seçenek açar; güç açmaz | DEC-PROGRESSION-001 |
| 7. seferden sonra bırakılan tur da sayfa kazandırır, yenilgi sayılmaz | DEC-PROGRESSION-002 |
| Kart ve donanım ödülünün kuralı tek dosyadadır, yüzdesi görünür | DEC-PROGRESSION-003…004 |
| Donanım değişince kartı da gider; yüke yer bırakmayan parça takılmaz | DEC-PROGRESSION-005 |
| Zorluk bilgi saklamaz | DEC-DIFFICULTY-001 |
| Sakin Sular'a geçince o turun yeminleri biter | DEC-DIFFICULTY-002 |
| Tek kayıt, geri dönüş yok; isteyene kapalı gelen geri alma yardımı | DEC-ACCESS-001 |

### Hikâye ve metin

| Karar | Kayıt |
|---|---|
| 41. sayfa: 29 Nisan 1716, "Kayda değer bir şey yok" | DEC-NARRATIVE-001 |
| Harrow'un dört işi ceza değil, hatıra | DEC-NARRATIVE-002 |
| Turda iki ana yay, bir çarpışma | DEC-NARRATIVE-003 |
| Gerçek kişi adı geçmez; Nassau yönetimsiz bir kasabadır | DEC-NARRATIVE-004, DEC-NARRATIVE-008 |
| Kim "siz", kim "sen" der, sabit | DEC-NARRATIVE-005 |
| Harrow lacivert ceketini yalnız açılışta giyer; sen onun gizli bir işini tekrarlarsan hatırası "o da böyle yaptı" demez, çünkü bunu kimsenin fark ettiği bilinmez | DEC-NARRATIVE-006…007 |
| İnsan asla mal değildir; kimlik sayı değiştirmez; hassas metni dış okur görür | DEC-SENSITIVITY-001…003 |
| Havada kalan söz ve zincir yok; risk hep görünür; hikâyeye bağlı kapalı seçenek gizlenir; her sistem ekranının metni vardır | DEC-CONTENT-002…005 |
| Her durumda en az iki seçenek görünür; ceza ödül getirmez; ölüler tek kuralla sayılır; kullanılan ad bir daha verilmez | DEC-CONTENT-006…009 |
| Hesap kapanırken artık tutulamayacak cevaplar nedeniyle birlikte kapanır; metinde ölen adam tayfadan düşer | DEC-CONTENT-010…011 |
| Oyunun içinde iki dilde sözlük var | DEC-CONTENT-012 |
| Söz, onu neyin tuttuğunu açıkça söyler; sondaki ölü sayısına ölen ana kişiler de girer | DEC-CONTENT-013…014 |
| 1.0'da limanlar bayrak ve hizip hatırlamaz, zabit atanmaz, mod yüklenmez | DEC-SCOPE-003 |
| Mürettebat sahnesi içerik sayıldı: hedef 40, taban 30. **Bunu listeye ben ekledim**; gözlem (30), toparlanma sahnesi (14) ve son yazısı (24) hedeflerini de | DEC-SCOPE-002, DEC-SCOPE-004 |
| Kotra ve deniz piyadesi yok; bilinçli serbestlikler yazılı; "gerçek olaylara dayanır" denmez | DEC-HISTORY-002…004 |

### Maddeler (3. hafta)

| Karar | Kayıt |
|---|---|
| Beş kategori, çelişen Madde birlikte yürümez, eşit oy reddedilir, üç vardiya bekleme | DEC-ARTICLES-001…004 |
| Madde ya işi kapatır ya ihlal kanıtı bırakır; tek başına ceza kesmez | DEC-ARTICLES-005…007 |
| "Önce danışılır" Maddesi yürürlükteyse saldırı, kovalamaca ve gemi değişimi bir zabitin onayını ister; "Ölçülü ceza" yürürlükteyse geri dönüşü olmayan ceza Mercer'ın onayını ister | DEC-ARTICLES-008, DEC-ARTICLES-011 |
| Mürettebat da Madde önerebilir, turda en çok iki kere | DEC-ARTICLES-009 |
| Neyin rüşvet olduğu kapalı listedir; geri dönüşü olmayan ceza işaretlenir | DEC-ARTICLES-010…011 |
| Kaptanın sözünün bedeli oydan sonra işler; kendi payını artırmak Adalete mal olur | DEC-ARTICLES-012…013 |
| Limanda tek Madde oylaması sonuçlanır; oy listesi hep tamdır | DEC-ARTICLES-014…015 |
| Maddeler kurmacadır, "korsan demokrasisi" iddiası yok; 3. hafta kapısı | DEC-HISTORY-001, DEC-M0W3-001 |

### Kod, çizim, arayüz

| Karar | Kayıt |
|---|---|
| Godot 4.8, .NET 10, C# 14; kural çekirdeği motordan bağımsız | DEC-TECH-001…002 |
| Tek komut kapısı, kendi rastgele üreticimiz, denetlenebilir kayıt, katı içerik derleyici | DEC-TECH-003…006 |
| Oyun kendi kendine internete veri göndermez | DEC-TECH-007 |
| Tur, oyuncu profiline bakmadan aynen yeniden oynatılabilir | DEC-TECH-008 |
| Cümleyle yazılmış her kuralın kodda bir karşılığı ve paketi vardır | DEC-TECH-009, DEC-TECH-013 |
| Gizli dosyalar olmadan da oyun derlenir ve açılır | DEC-TECH-010 |
| Her zarın yeri ve her durum alanı tek listede yazılıdır | DEC-TECH-011…012 |
| Varışta, kalkışta, vardiyada ve savaş sonunda işlerin sırası sabittir; tur tohumunu oyun kabuğu üretir; Madde kayıtlarının kimlikleri kurala bağlı | DEC-TECH-014…016 |
| Işık rengi yalnız oyuncunun seçiminde; dünya tuvali 864×408 | DEC-ART-003…004 |
| Yapay zekâ çizimi taslaktır; müzik ve seste yapay zekâ yok; olmazsa çizer tutulur | DEC-ART-005…006 |
| Çizen kişi kendi çizimini onaylamaz; 14 düşman altı gövdeden kurulur; sahne katmanları veride durur | DEC-ART-007…009 |
| **Kaptan için altı gövde ve ana kişilerin ten ile saç renkleri öneridir; sen onaylamadan çizilmez** | DEC-ART-010…011 |
| Bayrak, tayfa ve duman her gövdede belli yerde durur; bütün müzik re minördür | DEC-ART-012…013 |
| Her rengin tek anlamı; tahmin tek sayı gibi gösterilmez; ağır karardan önce sonuç kutusu | DEC-UX-001…003 |
| Kart yüzünde en çok 70 harf; son avın değeri yalnız özette durur | DEC-UX-004…005 |
| Turu belirleyen her sayı, işe yarayacağı andan önce görünür; sondaki iki onay kapatılamaz | DEC-UX-006…007 |
| İlk açılışın dili Steam'den ya da bilgisayardan alınır, üstte dil düğmesi durur | DEC-UX-008 |
| Tanınmamış gemi tek sayı değil aralık gösterir; turu bırakmak ve zorluğu düşürmek hep onay ister | DEC-UX-009…010 |

### Üretim ve deneme

| Karar | Kayıt |
|---|---|
| Oyun ve bütçe kararı senin; yapay zekâ onayı insan onayı sayılmaz | DEC-PRODUCTION-001 |
| Bir paket, bir oturum, bir PR; ilk beş paket belli; süre ölçülene kadar varsayım | DEC-PRODUCTION-002…003 |
| Kısmak gerekirse sıra belli; isim şimdilik çalışma adı | DEC-PRODUCTION-004…005 |
| Mağazada yapay zekâ kullanımı açıklanır | DEC-PRODUCTION-006 |
| Lisanslı ses, ücretli yazı tipi ve katmanlı çizim dosyası depoya girmez, ayrı ve gizli bir yerde durur | DEC-PRODUCTION-009 |
| `main`e sana sormadan bir şey birleştirilmez | DEC-PRODUCTION-010 |
| Biten temeller `main`e alınır; bu kodlamayı başlatmaz (senin kararın) | DEC-PRODUCTION-012 |
| Kural çekirdeği, elle yapılacak dört kanıtı beklemez; sen "başla" deyince başlar | DEC-PRODUCTION-011 |
| Bot ölçütleri dengeyi kanıtlamaz; insan denemesi yedi dalga (T0–T6) | DEC-VALIDATION-003…005 |
| Rastgele botun birkaç zarı yüklüdür: temasa girme, hesap kapatma, ganimeti götürme; bu, sonucun yanında yazar. Doldurulmuş deneme formu depoya girmez | DEC-VALIDATION-006…007 |
| M3 denemesi üç parçadır ve oyunun gerçek kurallarıyla yapılır; hazır kayıtlarını betik üretir; "düşman kaçmak üzere mi" sorusu geri kondu | DEC-VALIDATION-008…010 |
