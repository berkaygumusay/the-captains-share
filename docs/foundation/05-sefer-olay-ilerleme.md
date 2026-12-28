# Sefer, olay ve ilerleme

**Tarih:** 2026-12-26
**Uyduğu belge:** [00-omurga.md](00-omurga.md)
**Sayıların yeri:** [voyage.json](../../prototypes/foundation/voyage.json), [progression.json](../../prototypes/foundation/progression.json)
**Yazarların şeması:** [SCHEMA.md](../../prototypes/foundation/content/SCHEMA.md)
**Denetçi:** `python3 tools/verify_foundation.py`

Bu belge bir turun ritmini anlatır: sefer nasıl seçilir, her vardiyada ne gelir, limanda ne yapılır, deste nasıl büyür, turlar arasında ne açılır.

## 1. Kısa özet

- Bir tur 6 seferdir, her sefer 3–5 vardiya sürer. Vardiyada tek bir şey olur: olay, temas, mürettebat sahnesi, sakin vardiya veya gözlem.
- Ne geleceğini içinde 20 pul olan bir torba belirler. Pul sayıları hedef karışımın kendisidir. Bu yüzden karışım her turda tutar, yalnızca ortalamada değil.
- Limanda üç kaptan işin vardır ve on farklı iş arasından seçersin (gemi değişimi M4'te on birincisi olur). Alışveriş kaptan işi harcamaz.
- Deste 13 kartla başlar, sağlıklı tur sonunda 18–22 kart olur.
- Turlar arasında güç kazanılmaz. Yalnızca yeni kart, donanım, Madde ve geçmiş açılır.

## 2. Hangi sayı nerede

Aynı sayı iki yerde yazılıysa denetçi eşit olup olmadığına bakar.

| Konu | Sahibi |
|---|---|
| Hedeflerin temas yüzdesi ve geliri, ava çıkılan suyun kademe tablosu, son seferin bedelleri, eşikler | `run.json` |
| Fiyatlar, denizde onarım miktarı, donanım fiyat kademeleri | `economy.json` |
| Baskı kaynakları, rüşvet, gözden kaybolma, devriye yüzdesi | `pressure.json` |
| Olgular, dertler, söz sınırları | `politics.json` |
| Kovalamacanın tur kuralları | `combat/conditions.json`, `chase_mode` |
| Çöküşten çıkışlar | `recovery.json` |
| Beş kişiden birinin vurulması ve ölümü | `politics.json`, `named_crew_state` |
| Ganimet gemisine ne olacağı | `economy.json`, `prize_disposition` |
| Kişilerin sahne sırası, iki öne çıkan kişi | `content/characters.json` |
| Limanların hizmet düzeyi, dört çıkışın metni | `content/ports.json` |
| Vardiya düzeni, rota, liman işleri, buyruklar, savaş sonrası emir, gözlemler, olay seçici | `voyage.json` |
| Deste, talim, donanım, geçmişler, açılış sırası | `progression.json` |

## 3. Bir turun iskeleti

| Bölüm | Ne olur | Olağan süre |
|---|---|---:|
| Başlangıç ve Maddeler | 3–4 karar, seçim, beş kurucu Madde | 10 dk |
| Nassau, ilk liman uğrağı | Erzak, barut, ilk sefer | 4 dk |
| 1. sefer | Hep 4 vardiya. Zor hedef ve devriye gelmez | 13 dk |
| 2.–5. sefer | Asıl oyun: av, bölüşme, siyaset | her biri limanıyla 14 dk |
| Hesap kapatma | En erken 4 seferden sonra | 3 dk |
| Son sefer | 4 vardiya; çıkışa göre 3 veya 5 | 12 dk |

Her olağan sefer bir limanda biter. Son sefer turu bitirir, limana dönülmez.

## 4. Vardiya nasıl seçilir

### 4.1 Torba

| Pul | Sayı | Karışım |
|---|---:|---:|
| Olay veya temas | 9 | %45 |
| Sakin vardiya | 4 | %20 |
| Gözlem | 3 | %15 |
| Mürettebat siyaseti | 4 | %20 |

Dört vardiyalık beş sefer tam bir torbadır. Pul geri konmaz.

### 4.2 Sıra

Her vardiyada aşağıdaki sorular sırayla sorulur. İlk "evet" vardiyayı alır.

1. Son sefer mi? Yalnız Bölüm 12'deki sıra uygulanır, aşağıdaki sorular sorulmaz.
2. Bekleyen resmî meydan okuma veya oylama var mı?
3. Bekleyen başka bir mürettebat işi var mı? Üst üste iki siyaset vardiyasından sonra üçüncüsü bir vardiya bekler.
4. Açık bir çöküş var mı? Toparlanma sahnesi gelir.
5. Zamanı dolan bir devam olayı veya teması var mı?
6. Bir gözlem sıradaki türü önceden açıkladı mı? O gelir.
7. Kalan vardiya, hâlâ gelmemiş planlı temas sayısı kadar mı? Temas gelir. Tek planlı temasta bu, seferin son vardiyasıdır.
8. Torbadan çekilir.

### 4.3 Süzgeçler

Süzgeçler yalnızca torba çekilişini sınırlar. Sayaçlar her kalkışta sıfırlanır, çünkü liman ritmi zaten keser.

- Aynı tür üç kez üst üste gelmez.
- İki hafif vardiyadan (sakin veya gözlem) sonra büyük bir şey gelir.
- Üç büyük vardiyadan sonra hafif bir şey gelir.
- Temasın hemen ardından temas gelmez.
- Her seferde en az iki büyük vardiya olur.

### 4.4 Temas planı

Kalkışta bir kez zar atılır: bu seferde temas var mı? Yüzdesi sefer kartında yazar. Av %65, refakat %45, alacaklının işi %35, batık arama %30 (sayıların sahibi `run.json`, `objectives`). Gizli rota yüzdeyi yarıya indirir, fırsatçı rota 1,5 katına çıkarır ve o zaman en çok %95 olur. İz sürmede temas kesindir (%100), Gizli rotada %50.

Olay-temas pulu çekildiğinde planlı temas henüz gelmediyse %60 temas, %40 olay gelir. Oyuncu temasın geleceğini bilir ama hangi vardiyada geleceğini bilmez.

**Ablukada iki temas olabilir.** Baskının 5. aşamasında her sefere bir devriye eklenir. Bu devriye seferin kendi temasının yerine geçmez, onun üstüne gelir. İkisi de bekliyorsa önce devriye gelir. İkisine tek vardiya kaldıysa seferin kendi teması düşer.

### 4.5 Kodcu için tam akış

```text
kalkış:      bekleyen_temas = Yüzde(temas_yüzdesi) ? 1 : 0   # world akışı
             aşama 5 ise bekleyen_temas += 1                 # abluka devriyesi
             kalan = seferin vardiya sayısı; geçmiş = []

her vardiya: zorunlu = 4.2'deki 1-7. maddelerden ilki
             zorunlu varsa: pulunu al; pul yoksa borç[tür] += 1
             yoksa: açık = süzgeçlerin izin verdiği pullar
                    açık içinde pul kalmadıysa torbayı doldur (borç düşülür)
                    bir tam sayı çek: Bounded(açık pulların toplamı)   # event_selection akışı
                    olay-temas pulu çıktıysa ve temas bekliyorsa: Yüzde(60) temas, yoksa olay
             geçmişe ekle; kalan -= 1
```

**Pul borcu.** Zorunlu bir siyaset vardiyası pulsuz gelirse borç yazılır, sonraki torbada düşülür. Böylece çok kavga eden bir tur sonsuza kadar uzamaz.

Çalışan başvuru hâli `tools/verify_foundation.py` içindeki `WatchScheduler` sınıfıdır. C# kodu aynı tohumla aynı sırayı vermelidir.

### 4.6 Deneme sonucu

5000 tur yalnızca ritim açısından oynatıldı: `python3 tools/verify_foundation.py --pacing`. Sefer seçimi sabit bir karışımla yapıldı (%60 av). Bu bir oyuncu testi değildir.

| Ölçü | Sonuç | Hedef |
|---|---|---|
| Olay veya temas, olağan seferlerde | %44,4 | %45 |
| Sakin vardiya | %19,1 | %20 |
| Gözlem | %14,3 | %15 |
| Mürettebat siyaseti | %22,1 | %20 |
| Tur başına temas, son av teklifi hariç | ortanca 4; turların %79'u 3–5 arasında | 3–5 |
| Tur başına siyasi sahne, liman dahil | ortanca 11; %5–95 aralığı 10–13 | yaklaşık 10 |
| Üç hafif vardiya üst üste | 0 | 0 |
| İki büyük karardan az sefer | 0 | 0 |

Siyasetin %20'yi biraz aşması beklenir: dilekçe ve oylama kendi zamanında gelir.

## 5. Süre hesabı

Birim süreler tahmindir. Metin sınırlarına ve dakikada 180 sözcük okuma hızına dayanır. Yetişkinlerin ortalama sessiz okuma hızı İngilizcede 238 sözcüktür; oyuncu karar verirken okuduğu için daha düşük alındı. Türkçe için ölçüm bulunamadı.

| Birim | Olağan dk | 6 seferlik turda adet | Toplam |
|---|---:|---:|---:|
| Başlangıç ve Maddeler | 10 | 1 | 10 |
| Liman işi | 2,75 | 6 | 16,5 |
| Liman sahnesi | 1,25 | 6 | 7,5 |
| Bölüşme | 1 | 4 | 4 |
| Olay | 1,25 | 6 | 7,5 |
| Denizde siyaset | 1,5 | 5 | 7,5 |
| Sakin vardiya | 0,5 | 5 | 2,5 |
| Gözlem | 0,3 | 3 | 0,9 |
| Temas kararı | 0,75 | 5 | 3,75 |
| Kısa kovalamaca | 2,5 | 2 | 5 |
| Tam savaş | 8 | 3 | 24 |
| Savaş sonrası | 1 | 3 | 3 |
| Vardiya geçişi | 0,15 | 24 | 3,6 |
| Hesap kapatma | 3 | 1 | 3 |
| **Toplam** | | | **98,8** |

| Tur | Hızlı | Olağan | Yavaş |
|---|---:|---:|---:|
| 5 sefer | 71,5 | 90,4 | 103,6 |
| 6 sefer | 78,0 | 98,8 | 113,3 |
| 7 sefer | 85,5 | 108,2 | 124,1 |

"Savaş sonrası" birimi tam savaşın ardından gelen bütün ekranı kapsar: kayıplar, kaptanın tek emri, ganimet kararı ve kart teklifi. Olağan süreler 75–110 bandının içindedir. Sınanan bütçe budur; `run.json` içindeki kaba tahmin yalnızca raporlanır (`04` Bölüm 10). Her birimde en hızlı veya en yavaş oyuncu bandın dışına çıkabilir. Bağlayıcı ölçü M4'teki gerçek ortancadır. Ortanca 110'u geçerse sıra bellidir: vardiya 24'ten 20'ye, temas 4'ten 3'e, son sefer kısalır, canlandırmalar hızlanır. Siyaset, bölüşme ve savaş sonrası kesilmez.

## 6. Sefer seçimi

### 6.1 Üç öneri

Limanda her zaman üç sefer kartı vardır.

| Kart | İçerik |
|---|---|
| 1 | Bir bölgede av. `flag.lead_known` varsa iz sürme |
| 2 | Refakat %40, batık arama %40, geçiş %20. Borç çıkışı seçildiyse alacaklının işi |
| 3 | 1. karttan **başka** bir bölgede av |

Böylece hangi suya girileceği, yani ne kadar risk alınacağı her limanda bir karardır. Hesabı kapatma düğmesi kart değildir; Liman ekranında, "Rota seç" düğmesinin üstünde durur (`04` Bölüm 8.2).

**Ne zaman çekilir.** Mürettebatın Madde teklifinden sonra, kaptan işleri açılmadan önce. Kaptan aynı limanda sonradan iz haberi alırsa 1. kart o anda iz sürmeye döner: bölgesi ve limanı kalır, kademesi haberle belli olmadıysa çekilir, seçilmişse seçim silinir.

**Süre.** Aynı bölge veya komşu bölge 4 vardiya, uzak bölge 5. Bahama Sığlıkları ortadadır; Carolina ile Rüzgârüstü Geçidi birbirine uzaktır. 1. sefer hep 4 vardiyadır ve uzak bölge önermez. Süresini değiştirecek her şey o seferde nedeniyle kapalı durur: Hızlı ve Temkinli biçim, "Gözden kaybol", "Yelken bas", "Rotayı değiştir". Yalnız denizde seçilen ve seferi bitiren bir toparlanma çıkışı onu kısaltabilir.

**Güvenceler.**

- Aynı hedef aynı bölgede iki kez önerilmez. Üç kart en az iki ayrı limana varır. Hiçbir liman kapanmaz, bu yüzden her liman varış olabilir.
- Kasa ve ihtiyat üç kartın hiçbirinin eksik erzağını bu limanın fiyatıyla karşılamıyorsa üçüncü kart, aynı bölgenin öteki limanına 3 vardiyalık geçişe döner. Bu kart yukarıdaki iki güvenceden önce gelir; öbür iki kart değişmez. 1. seferde bu kart da 4 vardiyadır.
- **Baptiste'in limanı.** Öne çıkan iki kişiden biri Baptiste ise ve ikinci adımı (`scene.baptiste_paper`) bekliyorsa kartlardan en az biri Port Royal'a ya da Charles Town'a varır. Üçünden hiçbiri varmıyorsa, bölgesinde bu limanlardan biri olan en küçük numaralı kartın varışı değişir. 1. ve 3. kart hep ayrı bölgededir, yani böyle bir kart her zaman vardır. Erzak alamayan kumpanyanın geçiş kartı bu kuraldan önce gelir.

**Kartta her zaman yazanlar:** bölge, varış limanı, hedef, vardiya sayısı, gereken ve eldeki erzak, etiketler, temas yüzdesi, avın kademe yüzdeleri, gelir aralığı, varıştaki hizmetler.

### 6.2 Hedefler

| Hedef | Temas | Kazanç | Özel kural |
|---|---|---|---|
| Av | `run.json` | Ganimet | Temas bir av veya tetikte bir gemidir |
| İz sürme | %100 | Ganimet | Haber harcar. Kademe önceden kesin yazılır; temas tanıma düzeyi 2 ve Konum +1 ile başlar |
| Refakat | `run.json` | Sabit ücret | Temas gelirse müşterini isteyen bir avcıdır. Kaçar, teslim olur veya çekilirsen ücret gider; yolda çıkan kraliyet devriyesi de bu avcı gibi sayılır, onu satın alırsan ücret kalır |
| Batık arama | `run.json` | Para, varışta | İlk olay "Kıyı ve batık" ailesinden gelir |
| Geçiş | %30 | 10–25 sekizlik | Varış limanında bir kaptan işi fazla |
| Alacaklının işi | `run.json` | Borçtan düşer | Yalnızca borç çıkışından sonra |

### 6.3 Rota biçimi

| Biçim | Vardiya | Ne zaman | Bedel ve etki |
|---|---:|---|---|
| Doğrudan | 0 | Her zaman | Yok |
| Hızlı | −1 | Taban 4 veya 5 | Arma −1, Hazırlık −1 |
| Temkinli | +1 | Taban 4 ve yolda fırtına veya sığlık | Fırtına ve sığlık etiketi kalkar |
| Gizli | 0 | Kıyı, sığlık veya sis | Hazırlık −1. Devriye etiketi kalkar, temas yüzdesi yarıya iner |
| Fırsatçı | 0 | Ticaret yolu, av değilse | Temas yüzdesi 1,5 kat. 3. aşamadan başlayarak devriye etiketi eklenir |

Oyuncu "Doğrudan" ile birlikte en çok iki başka biçim görür. Av ve iz sürme dışında, limanda imkân varsa "Gözden kaybol" açılır: Baskı −3, sefer bir vardiya uzar, temas gelmez.

## 7. Sakin vardiyada kaptan ne yapar

Tek buyruk verilir ya da vardiya bitirilir. Bedel ve etki seçmeden önce yazar.

| Buyruk | Koşul | Bedel | Etki |
|---|---|---|---|
| Vardiyayı bitir | Yok | Yok | Hazırlık +1 |
| Denizde onar | Yok | Yok | Gövde +2 (en çok %70'e kadar), Arma +2. "Bakımsız gemi" derdi 1 hafifler. Cole yoksa yalnız Arma |
| Tayfayı dinlendir | Yok | Yok | Hazırlık +4 |
| Fazladan tayın dağıt | Erzak 9 | Erzak −5 | Adalet +1, güverteciler +1 (olgu üzerinden) |
| Yelken ara | Bu seferde temas olmadı, Erzak 4 | Erzak −2 | Planlı temas varsa hemen gelir. Yoksa %50 yeni temas eklenir |
| Ticaret yolunu izle | Yolda ticaret etiketi | Hazırlık −1 | Bu seferin teması tanıma düzeyi 2 ile başlar |
| Kıyıyı ara | Kıyı veya batık etiketi | Hazırlık −2 | Sıradaki olay "Kıyı ve batık" ailesinden gelir |
| Yelken bas | Arma 5 | Arma −2, Hazırlık −2 | Sefer 1 vardiya kısalır |
| Rotayı değiştir | Yok | 1 vardiya fazla erzak | Devriye veya fırtına etiketi kalkar |
| Top talimi yaptır | Barut 2 | Barut −1, Hazırlık −1 | Talim +1 |
| Birini kamarana çağır | Yok | Vardiya | Seçtiğin kişinin sahnesi sıradaki vardiyada |
| Bir derde cevap ver | Bilinen açık dert | Vardiya | Derdin süresi durur, cevap sahnesi sıradaki vardiyada |

"Vardiyayı bitir" ve "Denizde onar" her sakin vardiyada verilebilir. Öbür buyruklar seferde birer kez verilir.

## 8. Gözlem gerçek bilgi taşır

Gözlem karar istemez ve hiçbir şeyi değiştirmez. Karşılığında başka yerde bulunmayan ya da birazdan gerekecek doğru bir bilgi verir. Aşağıdaki sırada uygun olan ilk tür seçilir; aynı tür 6 vardiya içinde tekrar gelmez. O türün uygun metinlerinden biri ağırlıkla çekilir.

| Tür | Ne zaman | Ne öğrenirsin |
|---|---|---|
| Harrow yankısı | Kaptan Harrow'un dört işinden birini ilk kez yaptı | Kaptanın Harrow'a benzediğini. Kimsenin işi öğrendiği anlamına gelmez. Bayrak başına turda bir kez, bütün türlerden önce |
| Biriken dert | Görmediğin bir dert var | Kimin, ne hakkında |
| Grup kayması | Bir grup liderinden iki adım uzak | Yönü ve sıradaki adımın vardiyası |
| Gemi eşiği | Bir gemi değeri savaş eşiğine üç puan yakın | Eşik ve ne yapacağı |
| Erzak payı | Erzak rotadan iki vardiyadan az fazla | Kaç vardiya kaldığı |
| Yaklaşan temas | Planlı temas henüz gelmedi | Kademesi ve bayrağı; o andan sonra değişmez |
| Liman pazarı | Ambarda yük var | Varış limanının kesin talebi |
| Liman gözü | Baskı 3. aşama veya üstü | Kesin tutuklanma yüzdesi ve kapalı hizmetlerin adları; kapalı hizmet yoksa "yok" |
| Kâtibin suskunluğu | Saklama yapıldı | Rooke'un susması için gereken güven ve şimdiki güven |
| Geri dönecek karar | Bekleyen bir devam var | Hangi kararın, en geç kaç vardiyada döneceği |
| Sıradaki vardiya | Her zaman | Bir sonraki vardiyanın türü. Belli değilse çekilir ve kilitlenir; belliyse ve son seferde yalnız adı yazılır |

Her yer tutucunun tam biçimi (`{to}` lider adıdır, `{percent}` çıplak sayıdır, `{value}` iki noktadan sonra durabilen bir addır) `voyage.json` içindeki `observations.kinds[].formats` alanındadır. Yazar için özeti SCHEMA Bölüm 9'dadır.

## 9. Liman

### 9.1 Sıra

1. Varış sonuçları, Rooke'un denetimi ve tutuklanma tehlikesi
2. Yük ve ganimet satışı
3. Kesinti, borç, yaralı tazminatı
4. Sefer parası ve bölüşme tutumu
5. Garantili mürettebat sahnesi, ardından Rooke'un denetimi
6. Mürettebatın Madde teklifi, zamanı geldiyse. Kaptan cevap vermeden sonraki adım açılmaz (`articles-contract` 5.3)
7. 4. ve 5. uğrakta, şartı tutuyorsa yakalama teklifi (Bölüm 13.2)
8. Üç sefer kartı çekilir (Bölüm 6.1)
9. Kaptan işleri, istenen sırayla. Tutuklanma dışındaki çöküş burada açılır: kaptan kalkmak istediğinde durum hâlâ sürüyorsa. O ana kadar onarıp, alıp, tutup, borçlanıp kurtulabilir
10. Sefer seçimi, erzak, kalkış

2, 3 ve 4. adımlar tek bir ekrandır: hesap masası. Orada satılır, borç alınır veya ödenir, hesap bölünür. Masadan kalkınca satış biter; sonraki satış sonraki limandadır. Hesabın ne zaman açıldığı ve ne zaman bölünebildiği `04` Bölüm 2.1'dedir.

### 9.2 Kaptan işi istemeyenler

Satış, bölüşme, Gövde ve Arma onarımı, erzak, barut, tayfa toplama, yaralı tedavisi, talim puanı harcama. Bunları para ve limanın hizmet düzeyi sınırlar. Baptiste görevdeyse her limanda 2 yaralıyı bedelsiz tedavi eder.

**Tedavi ne yapar?** Tedavi edilen her iş göremez yaralı, ikinci limanı beklemeden hemen göreve döner. Tedavilik yaralı limana varınca zaten dönmüştür; kalıcı kayıp tedavi edilmez. Yaralının alacağı yine ödenir. Önce Baptiste'in iki kişisi sayılır, bunlar limanın hizmet düzeyinden düşmez.

### 9.3 Üç kaptan işi

| İş | Etki | Sınır |
|---|---|---|
| Karina et ve yenile | Gövde ve Arma tam olur. Baskıya "uzun kaldın" kaynağı yazılır | Uğrakta bir |
| Haber topla | Hizmet düzeyine göre | Uğrakta bir |
| Donanıma bak | Düzey kadar teklif; istediğin kadar al ve tak | Uğrakta bir |
| Karada talim yaptır | Talim +2, Hazırlık −1 | Uğrakta bir |
| Biriyle baş başa konuş | Seçtiğin kişinin fazladan bir sahnesi | Uğrakta bir |
| Karaya izin ver | `fact.shore_leave`, Hazırlık +3 | Uğrakta bir |
| Memura rüşvet ver | Baskı −2. Bedelin hepsi tek kaynaktan çıkar. Ortak kasadan çıkarsa `fact.bribe_from_chest` yazılır ve bunu yalnız tanıklar bilir | Aşamanın izni kadar |
| Tanığı sustur | Baskı −1 | Kaçan tanık başına bir |
| Af iste | Baskı −6; yan etkiler `pressure.json` | Turda bir |
| Madde değişikliği öner | Oylama açar | Uğrakta bir **sonuçlanmış oylama**. Geri çekilen teklif hakkı bitirmez, ama harcanan kaptan işi geri gelmez. O uğrakta mürettebatın teklifi oylandıysa kapalıdır |
| Gemiyi değiştir | Bölüm 9.5 | Turda bir. M4'te gelir |

**Bir gün daha kal:** bir kaptan işi daha verir. Baskı +1 ve bir vardiyalık erzak ister. Uğrakta bir kez.

### 9.4 Hizmet düzeyi

| Hizmet | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Onarım, puan | 0 | 10 | 20 | sınırsız |
| Karina | kapalı | kapalı | açık | açık |
| Donanım, teklif ve en yüksek kademe | 0 | 1 | 2 | 3 |
| Erzak, birim | 0 | 12 | 24 | sınırsız |
| Barut, birim | 0 | 4 | 8 | sınırsız |
| Yük satışı, birim | 0 | 4 | 8 | sınırsız |
| Gemi satışı | 0 | 1 | 1 | sınırsız |
| Tayfa | 0 | 8 | 14 | sınırsız |
| Cerrah, yaralı | 0 | 4 | 8 | sınırsız |
| Haber | kapalı | Bir öneride kademe veya batık değeri kesinleşir | Ayrıca `flag.lead_known` | Ayrıca bütün limanların kesin talebi |
| Rüşvet, gözden kaybolma | kapalı | açık | açık | açık |

Satılamayan yük gemide kalır ve yer tutar. Satılamayan ganimet gemisi geride bırakılabilir, içindeki tayfa hemen döner (`AbandonPrize`, `04` Bölüm 2.7). Alıcısı olmayan liman sefer seçilmeden önce işaretlidir.

### 9.5 Gemi değiştirmek (M4)

Ele geçirilen bir şalopa yeni gemi olabilir. Verinin yeri: `voyage.json`, `flagship_change`. Komut: `ReplaceFlagship`. Bu kural M4'te kodlanır ve tur simülasyonunda yoktur.

| Konu | Kural |
|---|---|
| Hangi gemi | Yalnız `ship_class` alanı `sloop` olan, satılmamış ganimet. Böylece çizimler, kayıt ve savaş kuralları tek bir şalopanınki olarak kalır |
| Ne zaman | Liman uğrağında, bölüşmeden sonra, kaptan işleri sırasında |
| Bedel | Bir kaptan işi ve "karina et ve yenile" fiyatı, ortak kasadan. Hizmet düzeyi aranmaz |
| Geminin değeri | Kumpanya onun satış değerinden vazgeçer. Eski şalopa tersanede kalır, para getirmez |
| Onay | Komuta Maddesine bağlı. "Önce danışılır" yürürlükteyse güveni 0 veya üstünde bir zabit razı olmalıdır |
| Sınır | Turda bir kez |
| Cole | Yayı başlamış ve bitmemişse kapalıdır. Değişimden sonra oynanmamış adımları gelmez, kısa sonunu kullanır. Öne çıkan iki kişiden biriyse çarpışma iptal olur |
| Aynen taşınan | Donanım, yük, erzak, barut, tayfa, yaralılar, Hazırlık, para, bayraklar, dertler, sözler, deste. Yeni sınırı aşan değer sınıra iner |
| Dolu başlayan | Gövde ve Arma |
| Hikâye | Çan, sandık, ceket, defter ve Good Intent adı taşınır. Hiçbir metnin ikinci hâli gerekmez |

| Alınan gemi | Artan | Azalan | Oyuncunun okuduğu |
|---|---|---|---|
| Beratlı Şalopa | En yüksek Arma +3 | En yüksek Gövde −2 | Daha çok yelken taşır, tahtası incedir |
| Rakip Korsan Şalopası | En yüksek Barut +3 | En yüksek Arma −2 | Barutluğu geniş, direkleri yorgundur |
| Kiralık Donanma Şalopası | En yüksek Gövde +4 | En yüksek Arma −2 | Kaburgası kalın, yelkeni ağırdır |

Fark, onaydan önce ekranda yazar. Oyun `flag.flagship_changed` bayrağını kendisi yazar.

## 10. Temas

### 10.1 Duruşlar ve emirler

- **Av:** seni tanıyınca kaçar.
- **Tetikte:** uzak durur, saldırırsan dövüşür.
- **Avcı:** senin için gelmiştir. Devriye hep avcıdır.

| Emir | Av | Tetikte | Avcı |
|---|---|---|---|
| **Uzak dur** | Temas biter; vazgeçme olgusu yazılır | Aynı | Kısa kovalamaca, kaçan sensin. Her zaman kurtulursun; eksik kalan her Kaçış puanı 3 Gövde ve 2 Arma götürür. Tam savaşa dönmez. Son seferde kapalıdır |
| **İzle** | Hazırlık −1, tanıma düzeyi 2, yeniden seç. Bir kez | Aynı | Kapalı |
| **İşaret ver** | Kovalamaca Konum +1 ile başlar. 4. aşamadan sonra gemin tanınır ve −1 olur | Konuşma metni ve etkisi, temas biter | 2. aşamaya kadar blöf Konum +1 verir, sonra işe yaramaz. Bir kez |
| **Peşine düş** | Kısa kovalamaca, kovalayan sensin. Yakalarsan tam savaş; kolay gemi doğrudan teslim olur. Böyle bir gemide düğme, kovalamacadaki düşük ganimet aralığını yazar (%40) | Kapalı | Kapalı |
| **Doğrudan saldır** | Tam savaş; o 1 Kaçış ile başlar | Tam savaş, Konum +1 | Tam savaş, Konum +1 |
| **Satın al** | Kapalı | Kapalı | Yalnız devriye, yalnız ilk üç aşama. Kasadan ödenirse `fact.bribe_from_chest` yazılır, kaptan kendi payından öderse hiçbir olgu yazılmaz |

**Her duruşta bir emir hep açıktır**, bu yüzden temas kilitlenmez: av ve tetikteki gemide "Uzak dur", avcıda "Doğrudan saldır". Av ve tetikteki gemiye saldırmak, "Önce danışılır" Maddesi yürürlükteyken bir zabitin onayını isteyebilir; avcıya karşı onay hiç aranmaz.

### 10.2 Kısa kovalamaca

Aynı deste, aynı 13 adımlı tur, en çok 3 tur. Tur kuralları `combat/conditions.json` içindedir; burada yalnızca giriş ve çıkış yazılıdır.

- Kovalamacada harcanan ve kaybedilen her şey tam savaşa taşınır ve o savaşın kaybına, harcanan Barutuna sayılır.
- Kovalamaca savaşa dönerse el ve kuyruk atılır, deste yeniden karılır, Kaçış 0'lanır.
- Vazgeçilmeyen her temas desteyi kullanır: kısa kovalamaca, tam savaş ya da art arda ikisi.
- **Savaş bitince** aynı vardiyada sırayla: beş kişiden biri vurulduysa onun metni, kaptanın tek emri, ganimet kararı ve onunla birlikte donanım zarı (Bölüm 13.4), kart teklifi. Kurallar `04` Bölüm 4.6, 2.6 ve 2.7'dedir.

### 10.3 Hangi gemi gelir

- Avda kademe, girilen suyun tablosundan çekilir. Öbür temaslarda da aynı tablo kullanılır.
- Av dışındaki her temas önce devriye yüzdesine bakar: Baskı aşamasının yüzdesi artı bölgenin payı (ticaret yolu +4, zengin sular +10; `economy.json` `patrol_percent_add`). Avda bu toplamın yarısı sınanır, iz sürmede hiç. Haber ya da gözlem kademeyi önceden kesinleştirirse bu sınama o anda yapılır ve sonuç kilitlenir; devriye de çıkabilir.
- Devriye yalnızca seni kovalayan gemilerden seçilir (`chase_plan.player_role` alanı `evade`). Senden kaçan zor bir gemi, örneğin Kayıtlı İspanyol Tüccarı, devriye olmaz.
- 1. seferde zor hedef ve devriye gelmez.
- Refakatte gelen gemi ve her devriye avcıdır. Öbür seferlerde kaçan gemi av, kaçmayan gemi tetiktedir.
- Aynı temas bir turda iki kez gelmez. Uygun yeni temas kalmadıysa uygun olanlardan en eski görülen yeniden gelir; o da yoksa oyun yalın bir temas kurar: gemisi kademesine ve duruşuna göre çekilir, bayrağının yerinde "Bayrağı seçilmiyor" yazar (`voyage.json` `contact_tiers.empty_rule`). Refakatte yumuşak kademeden bir avcı gerekirse gemi olağan kademenin düşmanlarından seçilir, değeri yumuşak kalır.

## 11. Olay seçici

### 11.1 Adımlar

1. Zamanı gelmiş devam olayı varsa o kullanılır. En erken dolacak olan öndedir.
2. Koşulu, sefer aralığı, bölgesi ve etiketi tutan olaylar alınır. Olayın `ports_any` listesi varsa seferin varış limanı o listede olmalıdır.
3. Tur sınırını dolduranlar ve bekleme süresinde olanlar çıkar.
4. Zorunlu katılımcısı ölü veya ağır yaralı olanlar çıkar.
5. Zincir kurallarını bozan açılışlar çıkar.
6. Aile sınırını aşanlar çıkar: bir aile turda en çok 2 kez, aynı aileden iki olay arasında en az 2 başka olay.
7. Ağırlıklar çarpılır, liste kimliğe göre sıralanır, tek çekiliş yapılır. Çarpanların hepsi önce çarpılır, sonra bir kez aşağı yuvarlanır; sonuç en az 1'dir. Örnek: ağırlık 10, hiç görülmemiş, ilgi koşulu tutuyor, zincir açılışı → 10 × 150 × 150 × 200 ÷ 1.000.000 = 45.

| Ağırlık çarpanı | Yüzde |
|---|---:|
| Bu profil hiç görmedi | 150 |
| Bir önceki turda görüldü | 25 |
| İki veya üç tur önce görüldü | 50 |
| Olayın ilgi koşulu tutuyor | 150 |
| Hiç zincir açık değil ve bu bir açılış | 200 |

Olağan ağırlık 10'dur. Çoğu olay turda bir kez gelir.

**Liste boş kalırsa:** önce aile sınırı bırakılır, sonra koşulsuz "her zaman" olaylarına bakılır, o da yoksa vardiya gözleme döner ve pul torbaya geri konur. Oyun hiçbir durumda takılmaz.

### 11.2 Kişi yoksa

Her katılımcının yanında ne olacağı yazar: olay hiç gelmez, yerine adı yazılı başkası geçer ya da rol boş kalır ve ona bağlı seçenekler gizlenir. Yerine bir grup geçerse metinde adsız biri görünür: "yaşlı bir güverteci".

### 11.3 Zamanlama, zincir, söz

- Bir seçenek ileride gelecek bir olayı, sahneyi veya teması çağırabilir. Yazılan süre en erkendir; içerik en geç 3 vardiya sonra zorla gelir. Liman uğrağı vardiya sayılmaz.
- Çağrılan içeriğin koşulu geldiği anda tutmuyorsa düşer. Zincirin halkasıysa zincir kapanış metniyle biter.
- Aynı anda en çok 2 zincir açık olur. 2. seferin son vardiyasına kadar hiç zincir açılmadıysa sıradaki olay bir açılıştır. 4. seferden sonra yeni zincir açılmaz.
- Zincirin ana kişisi ölür veya ayrılırsa zincir bir kez kapanış metni gösterir ve biter.
- Söz üç yoldan sonuçlanır. Devam içeriğinde "tutuldu" ve "bozuldu" seçenekleri vardır. Ya da hangi olgunun sözü tutmuş sayacağı `promise_rules` listesinde yazılıdır. Ya da söz bir dilekçeye cevaptır ve kuralı `politics.json` içindeki `resolutions` satırındadır. Bir savaşın olguları önce hep birlikte yazılır, sonra söz bir kez sınanır; bozan olgu tutandan önce gelir. Süresi dolan söz kendiliğinden bozulur. Hesap kapatılırken hâlâ açık olan söz ya ödenir ya bozulur (`04` Bölüm 8.2). Söz vermek ayrı bir komut değildir: sözü seçenek, dilekçe cevabı ya da oylama öncesi son hamle verir.

### 11.4 Harrow bir kez geri döner

Bu olay her turda tam bir kez olur. Başlangıç üç bayraktan birini yazar; hangi olayın geleceğini o bayrak belirler.

| Bayrak | Olay | En geç |
|---|---|---|
| `flag.harrow_aboard` | `event.harrow_under_the_hatch` | 2. sefer |
| `flag.harrow_lost` | `event.six_receipts` | 5. sefer |
| `flag.harrow_ashore` | `event.harrow_on_the_jetty` | 5. sefer |

- O sefere kadar olay ötekiler gibi çekilir. Tablodaki sefer başlarken hâlâ gelmediyse çağrılmış olay sayılır ve en geç sondan bir önceki vardiyada gelir.
- Sefer yarıda biterse sonraki seferin ilk vardiyasında gelir. Son sefer daha önce başlarsa oradaki ilk olay yeri onundur; yer yoksa avcılardan önce bir olay vardiyası eklenir.
- Olay denizde, kıyıda bir iskelede geçer. Liman uğrağı değildir.

## 12. Mürettebat sahneleri ve son sefer

**Kim konuşur?** Şu sırayla bakılır:

1. Bekleyen oylama, dilekçe ve çağrılmış sahneler
2. İki öne çıkan kişinin çarpışması
3. Öne çıkan kişinin sıradaki adımı. Biten adım sonrakini, seçenek başka sayı yazmadıysa, en erken 3 vardiya sonraya çağırır
4. Öteki kişilerin ilk adımı. Bu profilin bir önceki turda okuduğu ilk adım atlanır; hepsi okunmuşsa sıra genel sahneye geçer
5. Genel sahne: turda en az konuşan, eşitse en uzun susan kişi. O kişinin sahnelerinden önce bu profilin hiç görmedikleri gelir, sonra ağırlık

Yeni bir profilde bu, turda 6 yay adımı, 3 ilk adım ve 1 çarpışma eder: 10 sahne. Sonraki turlarda ilk adımların yerini çoğunlukla genel sahneler alır. Dilekçe ve oylama önce genel sahnelerin yerini alır. Aynı kişi üst üste iki kez konuşmaz; bekleyen iş bunun dışındadır.

- **Çarpışma üçüncü adımdan önce gelir.** Öne çıkan iki kişinin üçüncü adımı, zamanı gelmiş olsa bile, aralarındaki çarpışma oynanana veya iptal olana kadar bekler. Çarpışma şu üç durumda iptal olur: ikisinden biri öldü; Cole öne çıkan kişidir, ikinci adımı bitmeden gemi değişti; hesap kapatılıyor ve çarpışma hâlâ oynanmadı. Biri yalnız ağır yaralıysa çarpışma onu bekler.
- **Çarpışmanın kapattığı yay.** Çarpışmadaki seçenek bir yayın ikinci sonucunun bayrağını yazdıysa o yayın üçüncü adımı oynanmaz.
- **Kişi yoksa.** Konuşan veya sahnedeki öteki kişi ölü ya da ağır yaralıysa sahne oynamaz. Zamanı dolup düşen yay adımı, kişi dönünce yeniden sıraya girer. Görevde olmayan kişiye yazılmış güven etkisi hiçbir şey yapmaz.
- **Belli limanların sahnesi.** `ports_any` listesi olan sahne yalnız o limanlarda oynar. Başka limanda bekler, düşmez. Öne çıkan Baptiste'in böyle bir adımı beklerken sefer kartlarından biri o limana varır (Bölüm 6.1).
- **Sonuç metni.** Üçüncü adımda önce kişinin cevabı, hemen ardından yayın sonuç metni okunur.

**Son seferin sırası.** Son av teklifi, ara vardiyalar, avcılar, güven sınavı. Avcı sayısı kalkıştaki Baskı aşamasından gelir, en az birdir.

| Avcı | 3 vardiya | 4 vardiya | 5 vardiya |
|---|---|---|---|
| 1 | teklif, avcı, sınav | teklif, olay, avcı, sınav | teklif, olay, hafif, avcı, sınav |
| 2 | teklif, avcı, avcı, sınav (4 olur) | teklif, avcı, avcı, sınav | teklif, olay, avcı, avcı, sınav |

Bekleyen dilekçe bir sonraki olay ya da hafif vardiyayı alır; teklifin, avcının ve sınavın vardiyasını alamaz. Harrow hâlâ dönmediyse onun olayı dilekçeden önce gelir (Bölüm 11.4). Çöküş aynı vardiyanın sonunda sorulur, ne vardiya ne sıra harcar (öneri, sahibin onayını bekler: DEC-PACING-014). Onay ile sınav arasında, ikinci teslimin zorunlu uyarısı dışında, yeni oylama uyarısı yazılmaz. Sefer, listedeki her şey oynanınca biter; vardiya sayısı onu bitirmez.

Son seferde kısa kovalamaca yoktur. Son av teklifinde bu yüzden yalnız "Uzak dur", "İzle" ve "Doğrudan saldır" açıktır; tetikte bir gemide "İşaret ver" de açıktır, konuşup geçmek teklifi geri çevirmek sayılır. Hafif vardiyada "Yelken bas", "Rotayı değiştir", "Yelken ara" ve "Ticaret yolunu izle" nedeniyle kapalıdır, çünkü süreyi ve temasları yukarıdaki sıra belirler. "Birini kamarana çağır" ile "Bir derde cevap ver" de kapalıdır, çünkü ardından yalnız avcı ve sınav gelir; çağrılan sahneye vardiya kalmaz.

Koşulu tutan her çıkış önerilir. Hiçbiri tutmuyorsa Uzun Su koşulsuz açılır ve Baskı 2 artar; tur her zaman bitirilebilir. Açık söz son sefere taşınmaz: hesap kapatılırken ya ödenir ya bozulur (`04` Bölüm 8.2). Son seferde verilen söz kıyıya varınca hâlâ açıksa düşer: ne tutulmuş ne çiğnenmiş sayılır. Sığmayan zincir kapanış metniyle biter. Güven sınavında sayım çubuğu her zaman gösterilir, oylama mümkün olmasa da.

## 13. Deste, talim, donanım

### 13.1 Kart teklifi

Kart teklifinin tek kuralı budur; sayıları `progression.json` `deck` içindedir. Batmayla, teslimle veya düşmanın kaçışıyla bitmeyen her tam savaştan sonra 3 kart gösterilir. Düşmanı batırmak ve kaçarak kurtulmak da teklif getirir, kısa kovalamaca getirmez. Biri alınır ya da hiçbiri. Almazsan talim +1.

- 1. kart: destende en çok bulunan tarzdan.
- 2. kart: destende en az bulunan tarzdan.
- 3. kart: açık bütün kartlardan.
- Aynı kartın üçüncü kopyası çıkmaz. 1. seferde yalnız sıradan kart gelir; 2. ve 3. seferde seyrek kart payı %25, 4. seferden başlayarak %40. Üst üste iki teklifte hiç seyrek kart çıkmadıysa üçüncü kart seyrek olur.
- Destede 22 kart olunca teklif "ekle ve birini çıkar" seçeneğini de gösterir. 26'da yalnız bu yol açıktır.
- Olay veya sahnenin verdiği kart: destede iki kopyası varsa eklenmez, destede olmayan kart çıkarılamaz. İki durumda da seçenek panelinde bu etki yazmaz. Destede 26 kart varsa önce bir kart çıkarılır.

### 13.2 Deste nasıl büyür

| Kaynak | Az | Olağan | Çok |
|---|---:|---:|---:|
| Başlangıç | 13 | 13 | 13 |
| Tam savaş teklifleri | 2 | 3 | 4 |
| Subay kartı (güven 2 ve üstü, kişi başına bir) | 1 | 2 | 3 |
| Donanımın kartı | 0 | 1 | 2 |
| Olaylar | 0 | 1 | 2 |
| Yakalama teklifi | 2 | 0 | 0 |
| Çıkarılan | 0 | −1 | −3 |
| **5. sefer sonunda** | **18** | **19** | **21** |

**Yakalama teklifi:** 4. liman uğrağında deste 16'dan, 5.'de 18'den azsa bedelsiz teklif açılır. Bu tablo planlama hesabıdır; gerçek dağılımı tam tur simülasyonu göstermelidir.

Subay ölür veya ağır yaralanırsa kartı savaştan önce kenara konur. Güveni −2 veya altındaysa kart 1 fazla Komuta ister (`cards.json`, `officer_card_rules`).

### 13.3 Talim

En çok 6 birikir. Kaynaklar: alınmayan teklif +1, top talimi +1, karada talim +2. Limanda 2 talim bir kartı geliştirir ya da çıkarır; kaptan işi harcanmaz. Geliştirmenin uğrak sınırı yoktur, her kart bir kez geliştirilir. Bir uğrakta en çok bir kart çıkarılır, deste 12'nin altına inmez.

### 13.4 Donanım

Dört yuva vardır: Batarya, Yelken ve arma, Gövde, Kamara. Her yuvada bir parça. Tur dört boş yuvayla başlar. Her parça bir şey verir, bir şey ister.

| Parça | Yuva | Kademe | Verir | İster |
|---|---|---:|---|---|
| Çift Baş Topu | Batarya | 1 | Baş Topları kartı | En yüksek Arma −1 |
| Küpeşte Topları | Batarya | 1 | Misket Ateşi kartı | Savaşa Hazırlık −1 ile başlarsın |
| Uzun Cıvadra | Yelken | 1 | Savaşa ve kovalamacaya Konum +1 | En yüksek Arma −2 |
| Yedek Yelken Takımı | Yelken | 1 | En yüksek Arma +3, denizde onarım Arma +1 | Yük yeri −1 |
| Çift Kaplama | Gövde | 2 | En yüksek Gövde +4 | Kovalamacaya Konum −1 |
| Sahte Bölme | Gövde | 2 | Teslimde 2 birim yük bulunmaz (birim değeri en yüksek yükten) | En yüksek Tayfa −2 |
| Cerrah Sandığı | Kamara | 1 | Baptiste görevdeyken her tam savaştan sonra tedavilik 2 yaralı hemen göreve döner ve alacağı doğmaz; kaptanın emrinden sonra, alacaklar açılmadan önce işler | En yüksek Erzak −3 |
| Harita Sandığı | Kamara | 1 | Her limanda bir sefer önerisi yeniden çekilir | Teslimde Baskı +2 |

Takılı parçanın üstüne yenisi takılırsa silahçı eskisini o anda, satış fiyatından alır. Eski parçanın bağlı kartı da onunla gider; deste bu yüzden 12'nin altına inebilir. Ambarı, içindeki yükten küçük bırakacak parça takılamaz. Donanım ganimetten de çıkabilir. Gemiyi götüren, yükünü alıp bırakan ya da yakan kaptan için tek zar atılır: olağan hedefte ve devriyede %35 kademe 1, zor hedefte yalnız %50 kademe 2, yumuşak hedefte hiç. Dokunmadan bırakılan gemide zar atılmaz. Parça ambara girer, yük yeri kaplamaz ve satılana kadar hesap açmaz (`04` Bölüm 2.1). Yüzde, ganimet kararının düğmelerinde yazar. Hedef 32 parçadır; kalan 24'ü bu sekizin biçiminde, yuva başına altı parça yazılır.

## 14. Turlar arası

### 14.1 İlke

Açılan her şey başka bir oynayış yoludur, daha güçlü bir başlangıç değildir. Olaylar, zincirler, sahneler, temaslar, düşmanlar, limanlar ve ilk iki zorluk baştan açıktır. Hikâye kilitlenmez.

### 14.2 Altı geçmiş

Kaptan her zaman deneyimli bir seyir yardımcısıdır. Geçmiş, ondan öncesidir.

| Geçmiş | Güçlü yanı | Zayıf yanı | Açılış |
|---|---|---|---|
| Sığlık Kılavuzu | Gizli rota her seferde seçilebilir | Topçuların güveni −1 | Baştan |
| Batık Dalgıcı | Batık arama geliri +30 | Ortak kasa −15 | Baştan |
| Topçu Yamağı | Bir Siper Al yerine Su Kesimine Atış | Denizcilik −1 | 2 sayfa |
| Tüccar Gemisi Zabiti | Liman kesintisi yarıya iner | Cesaret −1 | 8 sayfa |
| Donanma Kaçağı | Devriyeden kaçarken Konum +1 | Baskı +2 | 14 sayfa |
| Kâtip Çocuğu | Rooke'un güveni +2 | Mercer'ın güveni −1 | 20 sayfa |

### 14.3 Açılış sırası

Biten her tur seyir defterine sayfa ekler: bitirmek 1, 4. seferi tamamlamak 1, kazanmak 1. Kaybeden de ilerler. Tur her an, duraklat panelinden bırakılabilir. Yedinci seferi bitirdikten sonra bırakılan tur, bitmiş tur gibi sayfa verir. Daha önce bırakılan tur sayfa vermez; onay kutusu kaç sayfa geleceğini önceden yazar.

**Yedinci seferden sonra.** O limandan başlayarak, pay ve kese eşiğin altındaysa sefer kartlarının üstünde tek satır durur: "Eşiğe {missing} sekizlik var. Ganimet artık %120, her kalkış Baskı +9. Turu burada bırakabilirsin; sayfaların sayılır." Bırakma düğmesi o uğraktan başlayarak Liman ekranında da durur. 8. seferin sonundan başlayarak ikinci bir cümle eklenir, çünkü sıradaki kalkış dokuzuncu seferdir: "Bu kalkış bir dert de açar: Bitmeyen sefer, şiddet 3; Adalet −2." Aynı cümle Baskı panelindeki kalkış satırında da yazar. Bırakılan tur kayıp değildir, arşive "bırakıldı" diye girer; iki kayıp yine tektir. Metnin ve kuralın sahibi `progression.json` `between_runs.abandoned_run` bölümüdür.

| Sayfa | Açılan |
|---:|---|
| 1 | İki yeni hayal (hedef) |
| 2 | Topçu Yamağı |
| 4 | 12 kart: rampa ve gözdağı |
| 6 | 8 donanım: güverte |
| 8 | Tüccar Gemisi Zabiti |
| 10 | 5 Madde: paylar |
| 12 | 12 kart: yelken ve kaçış |
| 14 | Donanma Kaçağı |
| 16 | 8 donanım: ambar |
| 18 | 5 Madde: görev ve oy |
| 20 | Kâtip Çocuğu |
| 22 | 12 kart: top ve barut |
| 24 | 5 Madde: davranış |
| 26 | 8 donanım: kamara |

Baştan açık havuz: 72 kart, 8 donanım, 12 Madde, 2 geçmiş, 1 hayal. Yazılmış on iki Maddenin hepsi baştan açıktır. 27'lik hedefin kalan 15'i henüz yazılmadı; üç Madde paketi yazıldıkça beşer beşer açacak. Yazılmamış Madde önerilmez. Ayarlardaki **Her şeyi aç** seçeneği ilk açılıştan başlayarak her şeyi açar ve hiçbir yerde hile sayılmaz.

## 15. İlk saat

Öğretici ayrı bir bölüm değildir. İlk tur gerçek bir turdur; yalnızca ekranlar sırayla açılır. Hiçbir kural kapatılmaz. İki şey öbür turlardan ayrılır: 1. seferin dört vardiyası sabittir ve öğretici gemisi topçulara verilen ilk av sözünü tutar (`promise.first_chase`); söz de o turda "önümüze çıkan ilk gemi" diye yazılır (`text_first_run`). Böylece oyuncu tutulan bir sözün neye benzediğini görür. Kapalı bir sistem erken lazım olursa ekranı o anda açılır.

| Dakika | An | Öğrenilen | Nasıl |
|---:|---|---|---|
| 0–2 | İlk açılış | Yazı, karşıtlık, hareket, tuşlar | Dört soru, geçilebilir |
| 2–12 | "Eksik Sayım" başlangıcı | Seçenek, kesin etki, güven | İlk seçenekte etkiler tek tek işaretlenir |
| 12–15 | Nassau | Erzak, barut, sefer | Tek sefer kartı; zorunlu iki düğme |
| 15–17 | 1. vardiya: olay | Seçim ve sonuç | İki seçenekli kısa olay |
| 17–28 | 2. vardiya: yumuşak av | Temas emri; mesafe, niyet, kuyruk, "Turu oyna" | Dört kısa not; not kuralın yanında durur |
| 28–29 | 3. vardiya: sakin | Buyruk | Gemi yaralıysa "Denizde onar" öne çıkar |
| 29–30 | 4. vardiya: gözlem | Bilgi okumak | Sıradaki tehlikeyi söyler |
| 30–38 | 2. liman | Satış, hesap, Kaptanın Payı, iki tutum | Hesap satır satır açılır |
| 38–40 | Sefer seçimi | Üç kart, rota, Baskı | Baskı paneli burada açılır |
| 40–60 | 2. sefer ve 3. liman | Dert, tahmin, donanım, talim, bütün tutumlar | Paneller ilk gerektiğinde |

4. limanda Madde önerisi ekranı açılır. Öğretici yalnız kaptanın öneri ekranını erteler: kural ilk turdan açıktır, mürettebat kendi teklifini zamanı gelince getirir. O andan sonra gizli ekran kalmaz.

**Dört büyük not.** Şu dört şey ilk karşılaşıldığı anda bir kez söylenir. Anların sahibi `voyage.json` `first_run.disclosure`, metinlerin sahibi `system_texts.json` `tutorial` bölümüdür.

| An | Ne öğrenilir |
|---|---|
| Nassau, ilk liman | Hedef: kendi payın eşiğe ulaşınca eve dönebilirsin |
| 2. liman | İki kayıp: gemi batar ya da kumpanya seni oyla indirir |
| Açıklanan niyetin gemiyi batırabildiği ilk savaş turu | Bayrak indirilebilir; gemi kurtulur, tayfa unutmaz |
| Hesap kapatmanın ilk kez açıldığı an | Son sefer ateşle başlar. Kapatınca gemi paranın yettiği kadar onarılır; kaç Gövdeyle çıkacağını önce oku |

Son ikisi ilk turda gelmeyebilir. O zaman not, ilk gerektiği turda bir kez gösterilir.

**Notların kuralı.** Bir not en çok 20 sözcüktür ve bir düğmeyle geçer. Notları yeniden görmek isteyen Öğretici ayarını "her zaman" yapar. Öğretici ayarı: ilk tur, her zaman, kapalı.

**Geri dönen oyuncu.** 12 saatten uzun aradan sonra en çok 80 sözcüklük bir özet gelir: neredesin, pay ve eşik, en yakın tehlike, en yakın söz, son kararın ve sonucu. Tek düğmeyle geçilir.

## 16. Doğrulama

- `python3 tools/verify_foundation.py`: bütün dosyalar, başvurular, sınırlar, süre bütçesi ve 400 turluk ritim denemesi. Ayrıca belgelerle veriyi karşılaştırır: işleyici listesi, komut ve olay adları, bekleyen kararların ekranı, sahne katmanları, `SCHEMA.md` alanları.
- `python3 tools/verify_foundation.py --pacing`: Bölüm 4.6'daki tablo.
- `python3 -m unittest tests.test_verify_foundation`: denetçinin kendisi, bozuk örnekler dahil. Yaklaşık 15 saniye sürer.

**Tur simülasyonunun oynadıkları.** `run_sim.py` bu belgeden şunları oynar: Baptiste'in limanı, bir profilin gördüğü olay ve sahneleri hatırlaması (dörder turluk profillerle), iş göremez yaralının tedavisi, sefer kartlarının kaptan işlerinden önce çekilmesi, öğreticinin 1. seferi ve ilk av sözü (`--first-run`), yedinci seferden sonra bırakılan tur (`--decisions`).

**Kanıtlanmamış olanlar.** Birim süreler, destenin gerçek büyümesi, geçmişlerin birbirine denkliği, donanım fiyatı ile faydası ve ilk saatin anlaşılırlığı insanla sınanmadı. Sekiz donanım, talim, rota biçimleri, Madde oyları ve gemi değişimi tur simülasyonuna henüz girmedi.

## 17. Kaynaklar

- Okuma hızı: Brysbaert 2019 üst çözümlemesi, özet üzerinden: [BPS Research Digest](https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower).
- Torba yöntemi: [Shuffle Bags, Envato Tuts+](https://code.tutsplus.com/shuffle-bags-making-random-feel-more-random--gamedev-1249t). Yöntemin adı ve mantığı buradan; pul sayıları ve süzgeçler bizim kararımız.
