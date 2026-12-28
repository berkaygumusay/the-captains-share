# Ekonomi, siyaset, baskı

**Tarih:** 2026-12-26
**Bağlı olduğu belge:** [00-omurga.md](00-omurga.md)
**Sayılar:** [economy.json](../../prototypes/foundation/economy.json), [politics.json](../../prototypes/foundation/politics.json), [pressure.json](../../prototypes/foundation/pressure.json), [recovery.json](../../prototypes/foundation/recovery.json), [run.json](../../prototypes/foundation/run.json)
**Ölçen araç:** [run_sim.py](../../tools/foundation/run_sim.py)

Bu belge üç soruya cevap verir. Para nereden gelir, nereye gider? Mürettebat kaptanı ne zaman indirir? Kraliyet ne zaman yetişir? Kodlayan kişi sayıları JSON dosyalarından okur. Belgedeki tablolar o dosyalardan üretildi. İkisi ayrı düşerse JSON geçerlidir.

## 1. Kısa sonuç

- Kaptan normal zorlukta 100 sekizlik kendi payı biriktirince hesabı kapatabilir. Bunu yetkin bir oyuncu genelde beşinci seferin sonunda başarır; altıncı sefer son seferdir.
- Mürettebatın kararı rastgele değildir. Olay sütunu, sütun kişiyi, kişi grubunu, grup oyu etkiler. Her halka ekranda açılabilir.
- Saklamak en büyük kısa yoldur. Rooke'un güveni yerindeyken bir ya da iki kez işe yarar. Her bölüşmede yaparsan zarar ettirir.
- Baskı tek sayıdır, turu bitirmez. Pahalılık, devriye ve son seferin açılış ateşi olarak geri döner.
- Cömert kaptan sevilir ama geç kalır. Bedeli zaman, Baskı ve paradır; sırf cömert olduğu için indirilmez.
- İhtiyat harcanmadıkça güvence olur. İhtiyatını faturaya saymayan kaptan kötü bir seferi açlık çekmeden atlatır.
- Yedi çöküşün hepsinden çıkış vardır. En az biri koşulsuzdur.

| Kod | Ölçüt | Ölçülen (üç tohum) | Sonuç |
|---|---|---|---|
| R1 | Yetkin oyuncu %45–55 kazanır | %52,3 / %52,3 / %51,7 | Geçti |
| R2 | Rastgele oyuncu %5–25 kazanır | %5,3 / %5,5 / %5,8 | Geçti |
| R3 | Tek boyutlu hiçbir tarz %60'ı geçmez | açgözlü %35,7 / %35,6 / %35,8<br>korkak %11,4 / %11,3 / %11,0<br>savaşçı %17,3 / %17,2 / %17,1<br>gönül alan %23,3 / %22,5 / %23,2 | Geçti |
| R4 | Kayıpların her türü en az %25 | batma %70 / %69 / %70<br>indirilme %30 / %31 / %30 | Geçti |
| R5 | Eşikten sonra fazladan sefer kazanma şansını düşürür (0 / 1 / 2 sefer) | %65,8 → %56,0 → %38,2<br>%66,5 → %56,0 → %36,4<br>%65,5 → %55,5 → %37,1 | Geçti |
| R6 | Kilitlenme ve üçüncü kayıp yok | 510.000 turda 0 ve 0; toparlanma kanıtı geçti | Geçti |
| R7 | Ortanca 6 sefer; zaferlerin en az %95'i 5–7 seferde | ortanca 6 / 6 / 6; %98,1 / %98,0 / %98,1 | Geçti |
| R8 | Düşünerek oynanan her tarz en az %10 kazanır | en düşüğü korkak: %11,4 / %11,3 / %11,0 | Geçti |
| R9 | Açık arayan hiçbir bot %55'i geçmez | en yükseği teslim çiftçisi: %51,6 / %51,3 / %50,9 | Geçti |
| R10 | *Yalnız raporlanır.* Yetkin turların %5–20'sinde 6. sefere kadar bir oylama uyarısı gelir | %5,7 / %5,5 / %5,9 | İçinde |

Omurganın açık sorunlarından burada kapananlar: S5 (Bölüm 4), S6 (4.3, kaçış olguları), S7 (5.1), S8 (2 ve 8.1), S9 (3.3), S11 (5.3), S12 (6 ve 7).

Üç sayı, üç ayrı tohum takımının sonucudur; her takımda bot başına 10.000 tur oynandı. R8 ve R9 omurgada yoktur, denge çalışması ekledi (`run.json`, `acceptance`). R10 bir kabul ölçütü değildir: politikanın olağan uzunluktaki bir turda da hissedilip hissedilmediğini gösterir ve bandın alt ucundadır (9.7).

**R2 nasıl okunur.** Rastgele bot tur kararlarının hepsini rastgele verir: rota, temas, tutum, olay seçenekleri, rüşvet, çıkış. Kartlarını rastgele atmaz; savaşa girince yetkin bot kadar iyi dövüşür. Kart becerisini C1–C6 ayrı ölçer. Birkaç zarı düz değildir, akla ilk gelen seçeneğe ağır basar: temasların %80'ine girer, hesabı %75 kapatır, aldığı gemiyi %80 götürür, %8 yükünü alıp bırakır, %8 yakar, %4 dokunmadan bırakır (`run.json` `policy_tuning`, `random_*`). Önceki geçişte ölçüldü: dört ganimet kararı eşit olasılıkla seçilseydi bu bot %3,5 kazanır, R2 kalırdı. Ganimetini sokağa atan kaptan kazanamaz.

Bu sonuçlar botların sonuçlarıdır. Oyunun eğlenceli ya da insanlar için dengeli olduğunu göstermez. Sınırlar Bölüm 10'da yazılı.

## 2. Para

### 2.1 Limanda hesap sırası

Sıra değişmez. Bir adım bitmeden sonraki açılmaz.

1. Varış: Baskı +1, yaralılar döner, sütunlar söner, Rooke'un denetimi yapılır, tutuklanma riski sınanır. Tutuklanma hemen burada çözülür.
2. Yük ve ganimet satılır.
3. Liman masrafı ödenir: kesinti, demirleme, satılan teknelerin çekme gideri.
4. Vadesi gelen borçlar ödenir.
5. Yaralı alacakları ödenir.
6. Zorunlu ihtiyat ayrılır.
7. Kaptan donatım payını belirler: sonraki sefer için kasada tutulacak para.
8. Kalan para bölüşülür. Kaptan bir tutum seçer.
9. Garantili mürettebat sahnesi oynanır, ardından Rooke'un denetimi yapılır.
10. Zamanı geldiyse mürettebatın Madde teklifi oylanır (`articles-contract` 5.3). Ardından varsa yakalama teklifi gelir ve üç sefer kartı çekilir (`05` Bölüm 9.1).
11. Donatım alışverişi ve kaptan eylemleri açılır.
12. Kaptan kalkmak ister. Tutuklanma dışındaki bir çöküş hâlâ sürüyorsa şimdi açılır (Bölüm 7).

2. adımdan 8. adıma kadar oyun tek bir ekranda bekler: hesap masası. Kaptan burada satar, isterse borç alır veya öder, sonra böler. Bölünecek para çıkmıyorsa "satışı bitir" der; masraf, vadeli borç ve yaralı alacakları yine ödenir, ihtiyat ayrılmaz, para kasada kalır. Mürettebatın teklifi bu yüzden hep bölüşmeden sonraki Adalete bakar. Durumların ve komutların adı `07` TK-03'tedir.

**Ödeme sırası** hep budur: masraf, vadesi gelen borç, yaralı alacağı, ihtiyat, donatım, bölüşme. Ödenmemiş vadeli borç veya yaralı alacağı varsa 6, 7 ve 8 açılmaz. Eski defter sözleşmesindeki öncelik sayıları yalnız aynı adımın içindeki ödemeleri sıralar (`economy.json` `ledger_extension.payment_order`). Bölüşmeye kasadaki bütün para girer: satış, geçen limandan artan donatım ve olayların parası.

**Liman masrafı neyden alınır?** Yalnız bu uğrağın getirdiği paradan: satış ve iş ücreti birlikte, %8. Önceki limandan açık kalmış hesabın eski geliri ikinci kez kesinti ödemez. Demirleme (4) uğrakta bir kez, hesap masası kapanırken alınır; o uğrakta hiç gelir yoksa alınmaz. Önce nakit, sonra ihtiyat öder; ikisi de yetmezse kalan kısım borç olmaz (`economy.json` `fees.rule`).

**Hesap ne zaman açılır.** Aynı anda en çok bir hesap açıktır.

- Açık hesap yokken kumpanyaya giren ilk ganimet, yük ya da iş ücreti (refakat, batık arama, geçiş) hesabı açar. Hesap o andaki Maddeleri ve hak sahiplerini kilitler.
- Bölüşmeye kadar gelen her ganimet, yük ve ücret aynı hesaba girer; arada Madde değişmiş olsa da.
- Bölüşmeden sonra gemide satılmamış yük ya da tekne kaldıysa hemen yeni hesap açılır ve o andaki Maddeleri kilitler.
- Ambarda duran donanım hesap açmaz. Açık hesap yokken satılırsa hesabı o satış açar ve o andaki görüntüyü kilitler.
- Olayların verdiği küçük para hesap açmaz.
- Açık hesap, içindeki her şey kaybedilse ya da bırakılsa da açık kalır ve Maddelerini bir sonraki ganimete taşır.

**Hesap ne zaman bölünebilir.** Hesaba en az bir satış ya da ücret yazılmış olmalı. Masraf, vadeli borç, yaralı alacakları ve ihtiyat çıktıktan sonra, donatım payı %0 iken kalan para hesabın toplam payına yetmelidir.

| Durum | Ne açıktır |
|---|---|
| Donatım %100 iken de yetiyor | Yalnız bölüşme |
| Ancak daha düşük bir yüzdeyle yetiyor | Bölüşme ve "satışı bitir" |
| %0 ile bile yetmiyor | Yalnız "satışı bitir" |

Havuzu toplam payın altına düşüren donatım yüzdesi kapalıdır ve nedenini yazar. Kaynak: `economy.json` `share_blocks` içindeki `account_rule` ve `divisible_rule`.

### 2.2 Örnek hesap

İkinci aşamada (İlan), 640 sekizliğe satılan olağan bir ganimet. Savaşta 9 Tayfa kaybedilmiş; kasa boş, ihtiyatta 60 var.

| Kalem | Harfiyen böl | Sakla |
|---|---:|---:|
| Satış | 640 | 640 |
| Deftere girmeyen kese (%12, en çok 35) | 0 | −35 |
| Liman kesintisi %8 ve demirleme 4 | −55 | −55 |
| Çekme gideri | −10 | −10 |
| Yaralı alacakları | −20 | −20 |
| İhtiyat %10 | −55 | −52 |
| Donatım payı (fatura 63; ihtiyattan 57 ve 56 karşılanır) | −6 | −7 |
| **Dağıtılan** | **494** | **461** |
| Blok başına (37 blok) | 13 | 12 |
| Kaptanın payı (4 blok) | 52 | 48 |
| İhtiyata dönen kırıntı | 13 | 17 |
| **Kaptanın eline geçen** | **52** | **83** |

Kese en çok 35 sekizlik alır; %12 burada 76 ederdi. Saklayan kaptan aynı gemiden 31 sekizlik fazla alır. Tayfa blok başına 1 sekizlik eksik alır ve bunu bilmez.

### 2.3 Fiyatlar ve sınırlar

| Kalem | Fiyat | En çok |
|---|---:|---:|
| Gövde, 1 puan | 2 | 30 |
| Arma, 1 puan | 2 | 18 |
| Erzak, 1 birim | 1 | 30 |
| Barut, 1 birim | 2 | 12 |
| Tayfa, 1 kişi | 3 | 48 |
| Yaralı tedavisi, 1 kişi | 3 | — |
| Karaya çekip yenileme | 24 | liman başına 1 |
| İstihbarat | 6 | liman başına 1 |
| Karaya izin | 12 | liman başına 1 |
| Donanım, kademe 1 / 2 / 3 | 30 / 55 / 90 | satışta yarısı |

- Erzak her vardiya azalır: Tayfa ÷ 12, yukarı yuvarlanır. Tam kadroda 4.
- Toplam fatura önce bölgeyle, sonra Baskı aşamasıyla çarpılır ve bir kez yukarı yuvarlanır.
- Hangi limanda ne kadar alınabildiği `voyage.json` içindeki hizmet düzeylerindedir.
- Her liman varışında Hazırlık 3 artar.
- Satın alınan erzak ve barut gider yazılır, varlık yazılmaz. Ganimetten ayrılan malzeme varlık olarak kalır.
- Başlangıç: kasa 50, Nassau tüccarına 30 borç (iki liman sonra), Gövde 27, Tayfa 46, Barut 10, Erzak 20.

**Kredi:** 20, 40, 60 sekizlik; %20 eklenir; iki liman sonra ödenir. Toplam borç 120 ile sınırlıdır. Geciken borç her limanda %10 büyür ve bölüşmeyi durdurur.

**Olayların borcu.** Bir olay veya sahne borç eklerse faiz işlemez, o da iki liman sonra ödenir. Toplam 120'yi aşan kısım yazılmaz; teslimin borcu için de böyledir. Bir olay borcu azaltırsa en eski borçtan başlar ve 0'da durur; artan kısım kimseye ödenmez.

### 2.4 Ganimetin değeri

| Hedef | Değer | Ambar yeri | Çekme gideri |
|---|---:|---:|---:|
| Yumuşak | 335–435 | 4 | 4 |
| Olağan | 610–805 | 7 | 10 |
| Zor | 870–1115 | 10 | 16 |
| Kraliyet devriyesi | 240–360 | 3 | 16 |

Değer sırayla dört şeyle çarpılır, her adımda aşağı yuvarlanır:

1. **Düşmanın ağırlığı.** `enemies.json` içindeki `prize_weight_percent` geminin aralıktaki yerini belirler: 60 en alt, 200 en üst. Tek bir zar bu yeri en çok beşte bir oynatır: yer = clamp(floor((prize_weight_percent − 60) × 100 ÷ 140), 0, 100) + Bounded(41) − 20, sonra 0–100 arasına kırpılır; değer = alt + floor((üst − alt) × yer ÷ 100). Değer, gemi ikinci tanıma düzeyinde görülünce kesinleşir.
2. **Kaptanın adı.** Sefer sırasına göre %55, %60, %75, %100, %150, %190, %120. Yeni kaptana kimse büyük gemiden söz etmez. Altıncı seferden sonra ünü aleyhine işler: zengin gemiler kafileyle gider ya da limandan çıkmaz. Son sayı sonraki seferlerde de geçerlidir.
3. **Bölge.** Yakın sular %90, ticaret yolu %100, zengin sular %115. Zengin sularda gider %115. Devriye payı ticaret yolunda 4, zengin sularda 10 puan fazladır.
4. **Durum.** Sağlam %100, hırpalanmış %80, harap %55. Ganimet Bütünlüğü %75 ve %40'ta bant değiştirir. Para sistemi bütünlük sayısını görmez, yalnızca bandı okur.

Ambar 12 birimdir; sığmayan yük bırakılır.

**Satış geliri tek adımda yuvarlanır:** floor(parça × talep × aşama satış yüzdesi × bölge satış yüzdesi ÷ 1.000.000). Teknede talep yoktur: floor(tekne × aşama × bölge ÷ 10.000). Bir yükün bir kısmı satılırsa parça = floor(yükün değeri × satılan birim ÷ toplam birim). Sınama değerleri Bölüm 11'dedir.

Kısa kovalamacada alınan gemi değerinin ancak %40'ını getirir; gerisini denize atmıştır. Batan gemiden değerin %15'i kurtarılır: 1 birim yük, geminin kendi yük sınıfından. Burada değer, kaptanın adı ve bölge işlendikten sonraki değerdir, durum bandı uygulanmaz. Yazılmış bir olayın verdiği yük, başka sınıf yazmıyorsa gemi malzemesidir (`economy.json` `cargo_defaults`).

**Pazar bundan ibarettir:** her liman altı yük sınıfını yüksek (%115), olağan (%100) veya düşük (%85) işaretler. Sikke her yerde olağandır.

**Savaşsız gelir:** refakat 200–270, batık arama 150–345. Bu gelir de kaptanın adıyla çarpılır ama %100'ü geçmez: ilk seferlerde iş azdır, ünlü kaptana da tuz taşıdığı için fazla ödenmez. Üçü de (geçiş dâhil) varışta para olarak ödenir. Refakatte gelen gemi müşteriyi ister; ondan kaçarsan ücret gider.

### 2.5 Kayıp ve tazminat

Savaşta kaybedilen Tayfa sabit bir listeyle ayrılır. Zar yoktur; fatura savaş biter bitmez bellidir. Liste baştan yürür, yirmiden sonra başa döner:

> hafif · hafif · **tedavi** · hafif · hafif · hafif · **iş göremez** · hafif · hafif · **tedavi** · hafif · hafif · hafif · **kalıcı kayıp** · hafif · hafif · **tedavi** · hafif · **iş göremez** · hafif

| Derece | Temel Madde | Cömert Madde | Göreve dönüş |
|---|---:|---:|---|
| Hafif | 0 | 0 | hemen |
| Tedavi | 5 | 8 | sonraki liman |
| İş göremez | 15 | 20 | ikinci liman |
| Kalıcı kayıp | 30 | 40 | dönmez |

Rampa bedeli de bu listeye girer. Teslim olmak, hangi yolla olursa olsun, taşınan ganimeti ve bütün yükü, Barutun yarısını götürür ve 20 borç ekler. Ambarda duran takılmamış donanım yükle birlikte gider, takılı parça kalır. Hiçbiri iki kez uygulanmaz.

**Alacağın vadesi.** Yaralı alacağı, denizde de limanda da doğsa, bir sonraki liman uğrağında ödenir. Alacak ya bütünüyle ödenir ya hiç; önce en eskisi. Para birine yetmiyorsa sıradakine bakılır. Kökende doğan yara temel Maddeyle hesaplanır. **Yaralının yeri** durur: geri dönecek kişi kadar yatak boş tutulur, tayfa toplarken yalnız kalan yerler dolar.

**Kim ölü sayılır?** Savaşta bu listenin verdiği her kalıcı kayıp, kaptanın savaş sonrası emrinden sonra hâlâ kalıcıysa, bir ölüdür. Bir olayın `deaths` alanı da yazdığı sayı kadar ölü ekler. Olayın yazdığı kalıcı kayıp yarası sakat kalan ama yaşayan biridir; Tayfanın başka yoldan azalması gidenleri anlatır (`economy.json` `dead_rule`).

### 2.6 Savaştan sonra tek emir

Tam savaş bitince kaptan üç emirden birini verir. Vardiya ve para harcanmaz. Her düğmenin üstünde kesin sayı yazar. Sayıların sahibi `voyage.json` içindeki `aftermath_orders` bölümüdür.

| Emir | Ne yapar | Ne zaman iyi |
|---|---|---|
| **Önce yaralılar** | Bu savaşın en ağır yarası bir derece hafifler: kalıcı kayıp → iş göremez → tedavi → hafif. Tedavilik yara hafife inerse adam hemen döner ve alacağı silinir; daha ağır yarada alacak düşer, dönüş öne gelir. Beş kişiden biri vurulduysa o da 6 yerine 4 vardiya yatar | Kayıp ağırsa: gidecek bir adam yaşar, fatura 5–15 sekizlik düşer |
| **Önce delikler** | Gövde +2 (en çok %70'e kadar), Arma +2 | Gemi delik deşikse ve liman uzaksa |
| **Önce toplar** | Hazırlık +3 | Limandan önce bir savaş daha bekleniyorsa |

- Savaş nasıl biterse bitsin, gemi yüzüyorsa emir verilir. Kısa kovalamacadan sonra verilmez; kovalamaca tam savaşa döndüyse verilir.
- Gövde ve Arma tamsa ve ciddi yaralı yoksa ekran hiç açılmaz. Hiçbir şeyi değiştirmeyecek emir, nedeniyle kapalı durur.
- **Baptiste görevde değilse** yalnız tedavilik bir yara hafifler, vurulan kişinin süresi kısalmaz. **Cole görevde değilse** yalnız Arma onarılır.

### 2.7 Ganimet gemisine ne olur

Alınan her gemi için dört karar vardır. Emirden hemen sonra, aynı vardiyada verilir. Sayıların sahibi `economy.json` içindeki `prize_disposition` bölümüdür. Ganimetin değeri ikiye ayrılır: tekne ve yük. Teknenin payı yumuşak, olağan ve zor hedefte %10, Kraliyet devriyesinde %60'tır.

| Karar | Sende kalan | Bedeli | İyi oyuncu ne zaman seçer |
|---|---|---|---|
| **Gemiyi de götür** | Yük ve tekne | Çekme gideri (4 / 10 / 16 / 16). Yumuşak hedefte 4, olağanda 6, zorda 8, devriyede 6 kişi öbür gemiye geçer: gemi satılana kadar hiçbir savaşta yanında değillerdir | Para azken olağan seçim budur |
| **Yükünü al, bırak gitsin** | Yük | Tekne gider. Kaptanı seni anlatır: Baskı +1; yumuşak hedefte yok. Sonraki limanda 6 sekizliğe susturulabilir | Yakında bir savaş daha varsa ya da tekne az para ediyorsa |
| **Yükünü al, gemiyi yak** | Yük | Tekne gider. Tayfa parasının yandığını görür: Talih −1. Adamları sandala biner, tanık kalmaz | Bir puan Baskı sonraki aşamayı açacaksa ve gemiyi götürecek adam yoksa |
| **Hiçbir şeye dokunma, bırak** | Hiçbir şey | Bütün değer gider. Adalet +1, Baskı −1. Bırakılan gemi tanık sayılmaz | Paranın artık önemi yoksa: son seferde, sayımdan önce; ya da ganimet yoksul, Adalet düşükse |

- **Ne zaman kapalıdır.** Götürmek, gemide 16'dan az kişi kalacaksa. Yükünü almak, ambara tek birim bile sığmıyorsa. Dokunmadan bırakmak her zaman açıktır. Her kapalı karar nedenini yazar.
- **Onaydan önce ekranda:** yükün ve teknenin değeri (aralık), çekme gideri, giden tayfa ve savaşa kalan Tayfa, Baskı ve sütun değişimi, bunu kimin gördüğü, varış limanında gemi alıcısı olup olmadığı, donanım çıkma yüzdesi (`05` Bölüm 13.4).
- **Giden tayfa kumpanyadandır.** Yemek yer, pay alır, oy verir. Yalnız savaşta yoktur; savaşa 24 veya daha az kişiyle giren gemi rampa yapamaz.
- **Alıcı yoksa beklenir.** Tern Geçidi hiç gemi almaz; Charles Town, Baskının 3. aşamasından başlayarak almaz. Satılamayan gemi içindeki tayfayla sonraki limana gelir. Çekme gideri, satıldığı limanda bir kez ödenir. Kaptan satılmamış gemiyi her limanda geride bırakabilir (`AbandonPrize`): değeri gider, tayfası hemen döner, gider ödenmez, kaptan işi harcanmaz. Düğme giden değeri ve dönen tayfayı yazar. Hesap kapatılırken o limanın almadığı gemi kendiliğinden bırakılır. Tekneye pazar talebi işlemez; bölge ve Baskı fiyatı işler.
- **Teslimde** gemi, yük gibi bütünüyle gider; içindeki tayfa geri döner.
- **Kısa kovalamacada** alınan gemi de sorulur, dört karar da açıktır. Batan gemi sorulmaz: ondan yalnız enkaz kalır.
- **Son seferde** dört karar da açıktır. Değer eşiğe sayılmaz, yalnız özetteki "Son avdan payın" satırına girer (8.4); giden tayfa ise sıradaki avcıya karşı eksiktir. Götürmek orada nadiren akıllıcadır.
- **Devriye gemisi** de götürülebilir. Değerinin çoğu teknededir, yükü azdır.
- **Ölçüm.** Hiçbir gemiyi götürmeyen yetkin bot belirgin biçimde az kazanır, her gemiyi götüren ise seçerek davranandan geri kalmaz (9.4). Yani götürmek paranın yoludur; öbür üçü belli durumların kararıdır.

## 3. Bölüşme

### 3.1 Bloklar

Pay kişiye değil bloğa bölünür: Güverteciler 10, Topçular 7, Zanaatkârlar 5, Mercer 3, diğer dört ana karakterin her biri 2, kaptan 4. Toplam 37. Kaptanın temel oranı %10,8'dir. Bir Madde kaptan bloğunu 3 ile 6 arasında değiştirebilir; 6 blokta oran %15,4 olur; Mercer ölmüşse en çok %16,7.

Kaptan dışındaki sayı aynı zamanda oy bloğudur. Oyuncu tek bir sayı öğrenir. Dağıtılacak para, hesabın kendi görüntüsündeki toplam blok sayısından azsa bölüşme açılmaz ve para kasada kalır. Hesabın görüntüsü, açıldığı anda kilitlediği Maddeler ve hak sahipleridir (2.1). Toplam ilk gün 37'dir; bir ana karakter ölünce veya bir Madde kaptan bloğunu değiştirince yalnızca sonra açılan hesaplarda değişir. Ağır yaralı kişi payını her hesapta alır.

### 3.2 Donatım payı ve ihtiyat

Oyun sonraki seferin faturasını çıkarır: tam onarım, tam barut, altı vardiyalık erzak (dört vardiyalık sefer artı iki; bugünkü Tayfa ile başlangıç Tayfasından büyük olanına göre), eksik tayfa, işaretlenen kaptan eylemleri. İşaretlenebilenler rüşvet, karaya izin ve istihbarattır; işaret yalnız faturayı büyütür, para ya da kaptan işi harcamaz, kimseyi bağlamaz. Kaptan bu faturanın %0 ile %125'i arasını kasada tutar. Önerilen %100'dür. %110'un üstü Adaleti 2 düşürür: tayfa saklanan parayı görür.

İhtiyat her bölüşmede kasanın %10'udur (Maddeyle %5–25). Kaptan her bölüşmede ihtiyatın yarısına kadarını faturaya sayabilir; bu bölüşmede ayrılan ihtiyat da içindedir. Sayı 0'dan başlar, oyun onun yerine seçmez. Gerisi yalnızca nakit yetmezse çözülür. İhtiyat rüşvete ve kaptanın payına gitmez. İhtiyatı saymak bugün daha çok pay, kötü bir seferde boş kasa demektir.

### 3.3 Tutumlar

Oyun Madde hesabını önce gösterir, sonra tek bir tutum sorar. Bütün sonuçlar düğmenin üstünde yazar.

| Tutum | Kaptana kalan | Hemen etkisi | Defter yolu |
|---|---|---|---|
| Harfiyen böl | Payın tamamı | Adalet +1 | Olağan bölüşme |
| Payından vazgeç, yarısı | %50 | Adalet +2, üç grup +1, açık her dert −1 şiddet | `divide_shares × captain_grant`: kaptan −X, tayfa +X |
| Payından vazgeç, tamamı<br>*yalnızca bunalımda* | 0 | Adalet +3, üç grup +2, Shaw ve Cole +1, açık her dert −2 şiddet | Aynı |
| Birini ödüllendir | %70 | O kişi +2, grubu +1, rakibi −1 ve "Kayırma" derdi (şiddet 1) | Aynı, alan kişinin kimliğiyle |
| Sakla | Payın tamamı ve hesaba yazılan satış ve ücretin %12'si, en çok 35 | Kimse görmez; Rooke'a bir kanıt | `liquidate × conceal`: kasa −X, `captain.concealed_hoard` +X |

Ödül yalnız görevdeki birine verilir. Görevde olmayan rakip kıskanmaz. Rakipler: Mercer ↔ Shaw; Baptiste ödüllenirse Shaw, Cole ödüllenirse Rooke, Rooke ödüllenirse Cole kıskanır. Aynı kişi yeniden atlanırsa açık "Kayırma" derdi 1 büyür, ödülle en çok 3 olur. Atlanan kişiyi ödüllendirmek onun bu derdini kapatır. Vazgeçmek "yeni kaptan istiyoruz" derdini hafifletmez.

Payın tamamından vazgeçmek ancak 3 veya üstü şiddette açık bir dert varken ya da oylama uyarısı gelmişken sunulur. Olağan bir bölüşmede kimse kaptandan bunu istemez.

Ödüllendirmek için kaptanın o bölüşmedeki payı en az 8 sekizlik olmalıdır. Saklamak için hesaba yazılan satış ve ücret toplamı en az 100 sekizlik olmalı ve Rooke görevde bulunmalıdır. Mercer bölüşmeyi tek başına saymaya başladıysa (`flag.mercer_counts_alone`) saklamak kapanır; düğme "Artık her bölüşme bir kere de herkesin önünde sayılıyor." yazar.

### 3.4 Saklama ve Rooke

Saklanan para kazanma eşiğine sayılır. Kanıt tek kişidedir: Rooke'ta.

- **Susma kuralı.** Rooke güveni gereken sayıdaysa susar. Bir kanıtta 2, iki kanıtta 4, üç kanıtta 5. Üç kanıtta son denetim 6 ister, güven ise en çok 5 olur: üç kez saklayanın kesesi son denetimi geçemez. Dördüncü kanıttan sonra Rooke'u hiçbir güven susturmaz, yalnız sus payı oyalar. İki sayı da, bugün gereken ve son denetimin istediği, saklamadan önce düğmede yazar.
- **Ne zaman bakılır.** Her liman varışında, denizde ve limanda her mürettebat sahnesinden, dilekçeden ve kaptanlık oylamasından sonra ve hesap kapatılırken.
- **Önce uyarır.** Kural varışta ya da bir sahneden, dilekçeden veya kaptanlık oylamasından sonra ilk bozulduğunda Rooke fiyatını söyler. Bu bir mürettebat sahnesi değil, bir sistem ekranıdır: denetimin hemen ardından açılır, vardiya, sahne yeri veya kaptan işi harcamaz. İki düğmesi vardır: öde, ödeme. Kaptanın 3 vardiyası veya bir sonraki limana kadar vakti vardır; hangisi daha sonraysa o geçerlidir. Bu süre boyunca ödeme düğmesi kaptanın kendi hesap ekranında durur; ikisi de aynı komuttur (`AnswerConcealmentPrice`). Bedelin hepsi tek kaynaktan çıkar: ya kaptanın payından ya saklanan keseden. Metinler `system_texts.json` içindedir.
- **Sus payı.** Kanıt başına 9 sekizlik. Rooke +1 olur; varışta ve sahnelerden sonra yapılan denetim yeni bir saklamaya kadar durur. Turda en çok 2 kez.
- **Son denetim.** Hesap kapatılırken gereken güven 1 fazladır. Bu denetim fiyat söylemez ve ödenmiş sus payı onu atlatmaz: tutmazsa saklama o anda ortaya çıkar, kesenin hepsi ortak kasaya döner, dert 2 hafif açılır. Gereken sayı kapatmaya başlamadan önce ekranda yazar; hesap kapatılabildiği andan kapatma düğmesine basılana kadar, fiyat hiç söylenmemiş olsa da Rooke'a ödeme düğmesi açıktır.
- **Dört yoldan çıkar.** Rooke konuşur (ya da defter Mercer'a geçmiştir), son denetim yakalar, kaptan oylamadan önce defteri açar, ya da bir mürettebat sahnesinde keseyi kendisi getirir. Olguyu ne yazarsa yazsın kural aynıdır.
- **Ortaya çıkarsa.** Adalet −5, güven zinciri çöker, Mercer 4 şiddetinde bir dertle gelir. Kaptan bütün keseyi geri verirse şiddet 2 düşer. Vermezse 5 olur. Yürürlükteki davranış Maddesi saklamayı yasaklıyorsa ayrıca `conceal_prize` ihlali kaydedilir.
- **Rooke öldüyse.** Defterler Mercer'a geçer ve ilk bakışta her şey görülür.
- **Rooke yatıyorsa.** Denetim yapılmaz, başlamış süre durur, yeni para saklanamaz. Hesap kapatılırken yapılan son denetim yine yapılır.

### 3.5 Defterin yeni yolları

Eski defter kuralları aynen geçerlidir: her kayıt sıfıra toplanır, dağıtılmış kaptan payı bölüşme veya kapanışla geri alınamaz. Kural sürümü 2, bir hesap ve altı kayıt türü ekler.

| Aşama | Tür | Hesaplar | Ne için |
|---|---|---|---|
| `liquidate` | `conceal` | `company.cash` → `captain.concealed_hoard` | Saklama |
| `fees_and_debts` | `restitution` | kese veya pay → `company.cash` | İade |
| `fees_and_debts` | `personal_spend` | kese veya pay → tayfa, liman, alacaklı, kasa | Rüşvet, sus payı, derdi kapatma |
| `fees_and_debts` | `personal_gain` | `external.creditor` → `captain.personal_share` | Yazılmış bir olay veya sahnenin kaptana verdiği para, en çok 10 |
| `divide_shares` | `captain_grant` | `captain.personal_share` → `crew.distributed_shares` | Vazgeçme ve ödül |
| `carry_cargo` | `personal_loss` | pay ve kese → `external.enemy_concession` | Son seferde teslim |
| `close_settlement` | `personal_spend` | kese → `captain.personal_share` | Denetimi geçen para |

Olay ve sahnelerdeki kaynak etkilerinin hangi kayda dönüştüğü `economy.json` içinde `ledger_extension.effect_postings` altındadır. `conceal` bir hesapta en çok bir kez, hesaba en az bir satış ya da ücret yazıldıktan sonra ve ilk ödemeden önce yazılır. Buradaki "ilk ödeme", aynı bölüşmenin masrafıdır. Tam bir `record_only` olgusu üretir ve kayıt tanığı olarak Rooke'u gösterir. **Aşama sırası yalnız aynı hesabın kayıtları arasında aranır:** kaynak, satış, masraf, vadeli borç, alacak, ihtiyat, bölüşme. Kredi, erken borç ödemesi, sus payı, rüşvet, çöküş çıkışı, yazılmış etkiler, kaybedilen yük ve ganimet, bir faturayı ödemek için ihtiyattan alınan para hesabın dışında kaydedilir, onun aşamasını oynatmaz. Bölünmeden kalan hesabın sırası, masrafı ve ödemeleri bitince başa döner: denizde alınan ganimet, sonraki ücret ve satış aynı hesaba baştan sırayla yazılır (`journal_rule`).

**Donanımın kaydı.** Ambardaki ve takılı her parça `ship.installed_equipment` hesabında, satış fiyatıyla durur. Bulunan parça girer, satılan ya da yenisiyle değiştirilen parça çıkar, alımda bedel gider yazılır. Ambardaki parçanın satışı açık hesabın satışıdır; bulma, alma, değiştirme ve teslimde kaybetme hesabın dışındadır (`ledger_extension.equipment_postings`).

Kaptanın kendi hesap ekranı saklanan parayı her zaman gösterir; kumpanya ekranı yalnızca bildirilen satışı gösterir. Simülatör her oyuncu tipinin ilk 300 turunda bütün defteri baştan oynatır; toplamı sıfır olmayan veya yasak yoldan geçen tek bir kayıt aracı durdurur.

## 4. Güven zinciri

### 4.1 Kim neye bakar

| Kişi | Değer verdiği sütun | Grubu | Başlangıç güveni | Oy bloğu |
|---|---|---|---:|---:|
| Mercer | Adalet, Denizcilik | Güverteciler | +2 | 3 |
| Shaw | Cesaret, Talih | Topçular | −1 | 2 |
| Baptiste | Adalet, Cesaret (ters) | yok | +1 | 2 |
| Cole | Denizcilik | Zanaatkârlar | +2 | 2 |
| Rooke | Talih | yok | +1 | 2 |
| Güverteciler | liderinin sütunları | lider: Mercer | +2 | 10 |
| Topçular | liderinin sütunları | lider: Shaw | 0 | 7 |
| Zanaatkârlar | liderinin sütunları | lider: Cole | +2 | 5 |

Baptiste Cesareti ters okur. Bu, güvenine tablodan değil, can kurtaran veya can harcayan olgulardan işler. Oylamada Cesaret 3 veya üstüyse onun puanı 1 düşer.

### 4.2 Sütundan güvene

**Küçük işler sütunu oynatır, büyük işler insanı.** Bir olgu bir sütunu 1 değiştirirse güven oynamaz. 2 veya 3 değiştirirse o sütuna değer veren herkesin güveni 1, 4 veya 5 değiştirirse 2 oynar. Olgunun kendi güven etkisi buna eklenir. Bir olgu bir kişiyi en çok 2 oynatır. Olay ve sahnelerin içindeki sütun etkileri de aynı kurala uyar.

- Sütun ve güven −5 ile +5 arasındadır.
- Son limandan beri değişmeyen sütun, varışta 0'a bir adım yaklaşır. Sütunlar yakın geçmişi anlatır.
- Her grup üç vardiyada bir ve her limanda liderinin güvenine bir adım yaklaşır. Gemide yaralı veya yeni katılan varken güverteciler Mercer ile Baptiste'in ortalamasına bakar.
- Lider ölürse grup 0'a kayar. Mercer ile Baptiste'ten biri ölürse ortalamada öteki tek başına sayılır. Lider yalnız yatıyorsa güveni yerinde durur, grup ona yaklaşmayı sürdürür.
- Sözleşmedeki `debt`, `fear` ve `closeness` alanları 1.0'da 0 kalır, gösterilmez ve okunmaz.

### 4.3 Olgu tablosu

64 olgu vardır. "Güven" sütunu kuralın sonucu ile olgunun kendi etkisinin toplamıdır.

**Savaş**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Kolay ganimet<br>`soft_prize_taken` | Yumuşak hedef alınır | Talih +1 | — | — |
| Ganimet alındı<br>`prize_taken` | Olağan hedef alınır | Talih +2, Cesaret +1 | Shaw +1, Rooke +1 | — |
| Büyük ganimet alındı<br>`hard_prize_taken` | Zor hedef alınır | Talih +3, Cesaret +2 | Shaw +2, Rooke +1 | — |
| Ganimet harap edildi<br>`prize_battered` | Alınan gemi "harap" durumdadır | Talih −1 | — | — |
| Ganimet yakıldı<br>`prize_burned` | Kaptan yükü alır, gemiyi yakar | Talih −1 | — | — |
| Ganimet dibe gitti<br>`enemy_sunk_no_prize` | Düşman batar, yalnızca enkaz kalır | Cesaret +1, Talih −1 | — | — |
| Av kaçtı<br>`enemy_escaped` | Düşman önce kaçar | Talih −1, Denizcilik −1 | — | — |
| Gemiyi kurtaran çekilme<br>`retreat_saved_ship` | Tam savaştan kaçılır; Gövde %50 veya altında ya da Tayfa 24 veya altında | Cesaret −1, Denizcilik +2 | Mercer +1, Baptiste +1, Cole +1 | — |
| Erken çekilme<br>`retreat_early` | Gemi tehlikede değilken tam savaştan kaçılır | Cesaret −2 | Shaw −1 | — |
| Üst üste kaçış<br>`retreat_again` | Bir önceki savaş da kaçışla bitmişti (üsttekine eklenir) | Cesaret −1 | Shaw −1, Topçular −1 | `coward_command` (2) |
| Karanlık iki gemiyi ayırdı<br>`parted_in_the_dark` | Kaçışı gece tamamlar, düşmana en az bir darbe vurulmuştur | Denizcilik +1 | — | — |
| Hava kararsın diye beklendi<br>`waited_for_dark` | Kaçışı gece tamamlar, düşmana hiç dokunulmamıştır | Cesaret −1 | — | — |
| Aman sözü tutuldu<br>`quarter_kept` | Aman sözü verilen gemi teslim olur | Adalet +1 | — | — |
| Aman sözü çiğnendi<br>`quarter_broken` | Aman sözü verilen gemi batırılır | Adalet −2 | Mercer −1, Baptiste −2 | `broken_quarter` (2) |
| Devriye atlatıldı<br>`hunter_evaded` | Devriyeden ya da refakat edilen gemiyi isteyen avcıdan kaçılır | Cesaret −1, Denizcilik +1 | — | — |
| Toplar soğuk kaldı<br>`guns_stayed_cold` | Üst üste ikinci ve sonraki her sefer savaşsız ve ganimetsiz biter | Cesaret −2 | Shaw −1, Topçular −1 | — |
| Devriye yenildi<br>`hunter_beaten` | Kraliyet devriyesi alınır veya batırılır | Cesaret +3, Talih +1 | Shaw +1 | — |
| Bayrak indirildi<br>`surrendered_first` | Turdaki ilk teslim | Cesaret −3, Talih −2 | Shaw −2, Baptiste +1, Rooke −1, Güverteciler −1, Topçular −1 | `struck_colours` (3) |
| Bayrak ikinci kez indirildi<br>`surrendered_again` | Turdaki ikinci ve sonraki teslim | Cesaret −4, Talih −3 | Mercer −2, Shaw −2, Cole −1, Rooke −2, Güverteciler −2, Topçular −2, Zanaatkârlar −1 | `unfit_captain` (5) |
| Batarken dövüşüldü<br>`fought_on_and_lived` | Batma riski varken teslim olunmaz ve gemi kurtulur | Cesaret +2 | Shaw +1, Baptiste −1 | — |
| Ağır kayıp<br>`heavy_casualties` | Ganimetli savaşta 16 veya daha çok Tayfa kaybı | Cesaret −1 | Baptiste −1 | — |
| Boşa giden canlar<br>`wasted_lives` | Ganimetsiz savaşta 12 veya daha çok Tayfa kaybı | Adalet −1 | Baptiste −2, Güverteciler −1 | `wasted_lives` (2) |
| Barut boşa yandı<br>`powder_wasted` | Ganimetsiz savaşta 7 veya daha çok Barut harcanır | Talih −1, Denizcilik −1 | Rooke −1 | — |
| Top başında barut bitti<br>`powder_ran_dry` | Savaş sırasında Barut 0 olur | Denizcilik −2 | Mercer −1, Cole −1 | — |
| Av göz göre göre bırakıldı<br>`prey_let_go` | Yumuşak veya olağan hedeften vazgeçilir | Talih −1, Cesaret −1 | — | — |
| Büyük avdan vazgeçildi<br>`great_prey_declined` | Zor hedeften vazgeçilir | Cesaret −1 | — | — |

**Para**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Harfiyen bölüşüldü<br>`divided_by_book` | Bölüşme Maddelere göre yapılır | Adalet +1 | — | — |
| Kaptan payının yarısını bıraktı<br>`waived_half_share` | "Payının yarısından vazgeç" tutumu | Adalet +2 | Mercer +1, Baptiste +1, Güverteciler +1, Topçular +1, Zanaatkârlar +1 | — |
| Kaptan payının tamamını bıraktı<br>`waived_whole_share` | "Payının tamamından vazgeç" tutumu | Adalet +3 | Mercer +1, Shaw +1, Baptiste +1, Cole +1, Güverteciler +2, Topçular +2, Zanaatkârlar +2 | — |
| Biri kayrıldı<br>`rewarded_one` | "Birini ödüllendir" tutumu (kişi etkileri Bölüm 3.3) | — | — | — |
| Bol pay<br>`fat_division` | Birim değer 7 veya üstü | Talih +2 | Shaw +1, Rooke +1 | — |
| Cılız pay<br>`thin_division` | Birim değer 1 veya 2 | Talih −1 | — | — |
| Bölüşecek bir şey yok<br>`no_division` | Sefer biter, bölüşme açılmaz | Talih −1 | — | — |
| Para kasada tutuldu<br>`accounts_withheld` | Donatım payı faturanın %110'unu aşar | Adalet −2 | Mercer −1, Baptiste −1 | — |
| Yaralıların hakkı ödendi<br>`wounded_paid` | Vadesi gelen bütün yaralı alacakları ödenir | Adalet +1 | Baptiste +1 | — |
| Yaralılar bekletildi<br>`wounded_unpaid` | Liman hesabı kapanırken ödenmemiş yaralı alacağı kalır | Adalet −3 | Mercer −1, Baptiste −2 | `unpaid_wounds` (3) |
| Kaptan kendi kesesinden ödedi<br>`paid_from_own_purse` | Kaptan kumpanyanın ihtiyacını kendi payından öder | Adalet +2 | Mercer +1, Baptiste +1 | — |
| Deftere girmeyen kese<br>`prize_concealed` | "Sakla" tutumu; yalnızca Rooke öğrenir | — | — | — |
| Saklama ortaya çıktı<br>`concealment_exposed` | Saklama dört yoldan biriyle ortaya çıkar (3.4) | Adalet −5 | Mercer −2, Shaw −1, Baptiste −2, Güverteciler −2, Topçular −2, Zanaatkârlar −1 | `concealed_prize` (4) |

**Söz**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Söz tutuldu<br>`promise_kept` | Söz vadesinden önce yerine gelir | Adalet +1 | söz verilen +1 daha | — |
| Söz çiğnendi<br>`promise_broken` | Söz vadesini kaçırır | Adalet −2 | Mercer −1, Baptiste −1, söz verilen −2 daha | `broken_promise` (3) |

**Madde**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Maddeye küçük aykırılık<br>`article_breached_light` | Şiddeti 1–2 olan Madde ihlali | Adalet −1 | — | — |
| Madde açıkça çiğnendi<br>`article_breached_grave` | Şiddeti 3 ve üstü Madde ihlali (saklama hariç) | Adalet −3 | Mercer −1, Baptiste −1 | `broken_articles` (3) |
| Bedeline rağmen Maddeye uyuldu<br>`articles_upheld_at_cost` | Yalnız yazılmış içerik verir: bir olay veya sahne, pahalı ama Maddeye uygun yolu gösterir. Hiçbir sistem kuralı bunu kendiliğinden yazmaz | Adalet +2 | Mercer +1, Baptiste +1 | — |
| Kendi payını kısan Maddeye destek<br>`backed_a_smaller_share` | Kaptanın desteklediği bir Madde geçer ve kaptanın blok sayısı azalır | Adalet +1 | — | — |
| Kendi payını büyüten Maddeye destek<br>`backed_a_larger_share` | Kaptanın desteklediği bir Madde geçer ve kaptanın blok sayısı artar. Bedel, destek düğmesinde yazar | Adalet −2 | Mercer −1, Baptiste −1 | — |
| Tayfanın teklifine karşı çıkıldı<br>`opposed_a_proposal` | Kaptan bir ana karakterin Madde teklifine karşı çıkar | — | teklif eden −1 | — |

**Erzak**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Tayın kısıldı<br>`short_rations` | Erzak bir vardiyaya daha yetmez (seferde en çok bir) | Adalet −1, Denizcilik −1 | — | — |
| Açlık<br>`hunger` | Vardiyanın erzağı düşünce ambarda 0 kalır (3 vardiyada en çok bir) | Adalet −1, Denizcilik −2 | Mercer −1, Cole −1, Güverteciler −1 | `empty_stores` (2) |
| Fazladan tayın<br>`extra_ration` | 5 erzaklık ziyafet verilir | Adalet +1 | Güverteciler +1 | — |

**Gemi**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Gemi toparlandı<br>`ship_made_whole` | Limanda 8+ puan onarım, Gövde ve Arma %90 üstünde | Denizcilik +1 | Cole +1 | — |
| Yaralı gemiyle açılındı<br>`sailed_broken` | Gövde veya Arma %60 altındayken açılınır | Denizcilik −2 | Mercer −1, Cole −1 | `neglected_ship` (2) |
| Fırtına ustalıkla geçildi<br>`storm_mastered` | Hava olayı iyi sonuçla biter | Denizcilik +2 | Mercer +1, Cole +1 | — |
| Kötü denizcilik<br>`poor_seamanship` | Rota veya hava olayı kaptanın emriyle kötü biter; refakat edilen gemi kaybedilir | Denizcilik −2 | Mercer −1, Cole −1 | — |

**Liman**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Karaya izin verildi<br>`shore_leave` | Karaya izin parası ödenir | Adalet +1 | Güverteciler +1, Topçular +1 | — |
| Zorla adam alındı<br>`pressed_hands` | Zorla adam alınır | Adalet −2 | Mercer −1, Baptiste −1 | — |
| Rüşvet ortak kasadan çıktı<br>`bribe_from_chest` | Memur, devriye veya hâkim ortak kasadan ödenir. Yalnız tanıklar bilir | Adalet −1 | — | — |
| Liman halkı soyuldu<br>`port_plundered` | Karadaki insanlar soyulur | Talih +1, Adalet −2 | Mercer −1, Baptiste −1 | — |
| Esirler salındı<br>`captives_released` | Esirler sağ salim salınır ya da alınan gemi dokunulmadan bırakılır | Adalet +1 | — | — |
| Esirlere kötü davranıldı<br>`captives_misused` | Esirler dövülür, aç bırakılır veya terk edilir | Adalet −2, Cesaret −1 | Mercer −1, Baptiste −2 | — |
| Af için konuşuldu<br>`pardon_talks` | Kraliyetle af pazarlığı yapılır | Cesaret −2, Adalet +1 | Shaw −1 | — |

**Siyaset**

| Olgu | Ne zaman | Sütun | Güven | Dert |
|---|---|---|---|---|
| Bitmeyen sefer<br>`overlong_cruise` | Hesap kapatılabilecekken yeni sefere çıkılır, ya da dokuzuncu ve sonraki sıradan sefer başlar | Adalet −2 | Mercer −1, Baptiste −1, Güverteciler −1, Zanaatkârlar −1 | `overlong_cruise` (3) |
| Kaptan oyunu kazandı<br>`challenge_survived` | Kaptan resmî oylamayı kazanır | Cesaret +1 | — | — |
| Son av geri çevrildi<br>`temptation_refused` | Son seferdeki büyük avdan vazgeçilir | Talih −2 | Shaw −1, Rooke −1 | — |

### 4.4 Dertler

| Dert | Sahibi | Şiddet | Vade | Nasıl kapanır |
|---|---|---:|---:|---|
| "Bir daha kaçarsak bayrağı ben tutarım."<br>`coward_command` | Shaw | 2 | 6 | Olağan, zor veya devriye bir gemiyi yen; Shaw'a top düzenini bırakacağına söz ver (vade 6 vardiya) |
| "Bayrağı indirenin emrini kim dinler?"<br>`struck_colours` | Shaw | 3 | 5 | Kumpanyanın önünde hesap ver (paydan 10, şiddet −2); Olağan, zor veya devriye bir gemiyi yen (şiddet −2) |
| "Yeni bir kaptan istiyoruz. Oylansın."<br>`unfit_captain` | Shaw | 5 | 4 | Oylamayı kazan (şiddet 3'e iner) |
| "Bu adamlar ne için vuruldu? Bana bunu söyleyin."<br>`wasted_lives` | Baptiste | 2 | 6 | Ailelere para gönder (kasadan 15); Yaralıların başında otur (şiddet −1) |
| "Onlara aman sözü verdik. Ben duydum, onlar da duydu."<br>`broken_quarter` | Baptiste | 2 | 6 | Sağ kalanları gemiye al, bakımını öde (kasadan 12); Suçu açıkça üstlen (şiddet −1) |
| "Yaralının parası beklemez."<br>`unpaid_wounds` | Baptiste | 3 | 5 | Bütün alacakları öde; Kendi kesenden öde (paydan 12) |
| "Sakladığınızı masaya koyun. Hepsini."<br>`concealed_prize` | Mercer | 4 | 4 | Saklanan parayı iade et (şiddet −2); İade et ve sonraki bölüşmede payının yarısından ya da tamamından vazgeç (şiddet −2, o bölüşmede −2 daha; vazgeçmezsen ikinci indirim yanar) |
| "Bana verilen söz tutulmadı."<br>`broken_promise` | Söz verilen kişi | 3 | 5 | Zararı kapat (paydan 10); Açıkça kabul et (şiddet −1) |
| "Maddeler herkes içindir. Kaptan için de."<br>`broken_articles` | Mercer | 3 | 5 | Cezayı öde (paydan 12); Madde değişikliğine destek sözü ver (vade 8 vardiya): kaptanın desteklediği bir Madde oylaması sonuçlanınca tutulur |
| "Kap kacak boş. Önce kumanya."<br>`empty_stores` | Mercer | 2 | 4 | Erzak 12'ye çıksın; Fazladan tayın dağıt |
| "Bu tekne bir çarpışma daha kaldırmaz."<br>`neglected_ship` | Cole | 2 | 5 | Gövde ve Arma %80'e çıksın; Denizde bir onarım vardiyası ver |
| "Kese boş, pay yok. Bizi nereye götürüyorsun?"<br>`empty_chest` | Shaw | 2 | 6 | Bir sonraki bölüşme; Zengin bir hedef sözü ver (vade 6 vardiya) |
| "İmza attığımız seferler çoktan bitti. Neden hâlâ denizdeyiz?"<br>`overlong_cruise` | Mercer | 3 | 4 | Hesabı kapat; Sonraki payından tamamen vazgeç (şiddet −2: bu, her derdi hafifleten aynı −2'dir, üstüne eklenmez) |
| "Kayrılan o oldu. Bir de bana bakılsın."<br>`passed_over` | Kayrılanın rakibi (3.3) | 1 | 6 | Dinle (şiddet −1); Onu da ödüllendir |

- **Büyür.** Vadesi kaçan dert 1 şiddet artar, sahibinin güveni 1 düşer, yeni vade 4 vardiyadır. En çok 5 olur.
- **Söner.** 1 veya 2 şiddetindeki dert, sebebi tekrarlanmazsa 6 vardiyada 1 azalır. 3 ve üstü kendiliğinden geçmez. Söz yüzünden vadesi durmuş dert de söner. Sönme ile vade aynı vardiyaya düşerse önce söner; dert hâlâ açıksa vadesi sınanır.
- **Birleşir.** Aynı sebep tekrarlanırsa yeni dert açılmaz, eskisi 1 artar; yeni sebep daha ağır bir şiddet yazıyorsa o geçerli olur.
- **Dilekçe.** 3 şiddetinde sahibi dilekçe verir. Dilekçe ilk uygun siyaset vardiyasını veya liman sahnesini alır. Aynı dert her şiddette bir kez dinlenir; şiddet artmadan geri gelmez. Reddedilirse şiddet 1 artar, sahibinin güveni 1 düşer. "Bir sonraki gemide", "limanda onaracağız" gibi işle verilen cevap ret sayılmaz: dert açık kalır, vadesi işler.
- **Sahibi yoksa.** Derdin sahibi ölü veya ağır yaralıysa onun adına konuşan grup derdi aynı şiddet ve aynı vadeyle devralır: Mercer, Baptiste ve Rooke için güverteciler, Shaw için topçular, Cole için zanaatkârlar. O andan sonra derdin sahibi gruptur; kişi iyileşip dönse de dert geri geçmez.

### 4.5 Sözler

Kişi başına bir, toplam iki açık söz olabilir. Söz vermek o kişinin güvenini hemen 1 artırır ve bağlı olduğu derdin saatini durdurur. Söz bozulursa dert eski vadesiyle geri döner; o vade geçmişse dert ilk vade sınamasında büyür. Olağan vade 6 vardiyadır. Tutulan söz oyda +1 (en çok +2), çiğnenen −2 (en çok −4) sayılır ve tur boyunca unutulmaz. Kişinin grubu bunun yarısını taşır; derdi devralan grup, kendisine verilen sözü tam sayar. Sözü yalnızca verilen kişi geri bırakabilir. O kişi ölürse söz düşer: ne tutulmuş ne çiğnenmiş sayılır. Ağır yaralıysa vade işlemeye devam eder.

Söz ayrı bir komut değildir. Onu bir seçenek, bir dilekçe cevabı ya da oylama öncesi son hamle verir. Hesap kapatılırken hâlâ açık olan her söz ya kaptanın payından 14 sekizliğe tutulur ya da bozulur (8.2). Bir seçenek açık bir sözü tutuyor ya da bozuyorsa bu, seçeneğin altında yazar. Bir savaşın bütün olguları önce yazılır; sonra her açık söz bir kez sınanır ve önce onu bozan olguya bakılır (`voyage.json` `promise_resolution`).

**İlk av sözü** (`promise.first_chase`, 12 vardiya) olağan ya da zor bir gemi ele geçirilince ya da devriye yenilince tutulur. Yalnız yeni profilin ilk turunda öğreticinin yumuşak gemisi de yeter.

Dilekçeye verilen üç sözün koşulu, oyuncunun okuyacağı cümleyle düğmenin altında yazar; cümle ve sözün hangi olguyla tutulduğu `politics.json` içindedir: Shaw'a verilen top düzeni sözü olağan ya da zor bir gemi ele geçirilince ya da devriye yenilince tutulur, erken veya üst üste kaçışta ve teslimde bozulur; zengin hedef sözü olağan veya zor bir ganimetle. Madde sözü, kaptanın desteklediği bir Madde oylaması sonuçlanınca tutulur: teklif onun olabilir, mürettebatın olabilir, geçebilir veya kalabilir. Geri çekilen teklif ya da kaptanın karşı çıktığı oylama sözü tutmaz.

### 4.6 Beş kişiden biri vurulursa

Mercer, Shaw, Baptiste, Cole ve Rooke yalnız tek bir yoldan yaralanır veya ölür: çok kişiye mal olan bir tam savaş. Sayıların sahibi `politics.json` içindeki `named_crew_state` bölümüdür. Hiçbir olay ya da sahne bu beşinden birini yaralayamaz.

| Soru | Cevap |
|---|---|
| Ne zaman? | Tam savaş bitti, gemi yüzüyor ve savaş **18 veya daha çok Tayfaya** mal oldu. Bir savaş en çok bir kişiyi vurur |
| Kim? | Savaşta zabit kartı son çözülen kişi. Zabit kartı oynanmadıysa savaşın bittiği mesafenin görevlisi: borda Mercer, ateş Shaw, takip Cole. O kişi görevde değilse sıradaki: Mercer, Shaw, Cole, Baptiste, Rooke |
| Zar var mı? | Hayır. Ekran, savaş o an bitse kimin vurulacağını hep bilir |
| İlk vuruluş | **Ağır yaralı:** 6 vardiya görevde değildir. "Önce yaralılar" emriyle 4 |
| İkinci vuruluş | **Ölür.** Turda bu beş kişiden en çok biri ölür; biri öldükten sonra her vuruluş yine ağır yaradır |
| Önceden nerede yazar? | Eşik her zaman Tayfa sayısının açıklamasındadır. Kayıp 9'a varınca ya da açıklanan niyet eşiği aşırabiliyorsa savaş ekranında kişinin adıyla uyarı çıkar. İkinci vuruluşsa uyarı öleceğini söyler |
| Olgu | Ayrı bir olgu yoktur. Bu kayıpta savaş zaten "ağır kayıp" ya da "boşa giden canlar" yazmıştır |

Kişi görevde değilken neyin değiştiği başka kurallarda zaten yazılıdır. Burada yalnız toplanır:

| Konu | Ağır yaralı | Ölü |
|---|---|---|
| Kaptanlık ve Madde oyu | Oy vermez, toplam oydan düşer | Aynı |
| Rakip olmak | Olamaz; sıradaki aday bakılır. Uyarıyla oy arasında vurulan rakibin yerine de aynı kuralla yenisi geçer | Aynı |
| Pay | Alır | Sonraki hesapta listeden çıkar |
| Güven | Yerinde durur, hiçbir şey oynatmaz | Artık okunmaz |
| Grubu | Güvenine yaklaşmayı sürdürür | 0'a kayar |
| Açık derdi | Onun adına konuşan gruba geçer, geri dönmez | Aynı |
| Ona verilen söz | Vade işler | Düşer |
| Zabit kartı | Dönene kadar kenarda durur | Aynı |
| Sahneleri | Oynanmaz. Öne çıkan kişinin adımı ve çarpışma onu bekler | Yayı biter, çarpışma iptal olur, zinciri kapanır |
| Harrow'un dönüşü | Değişmez: olaylar başkasını yerine geçirir | Aynı |
| Kapanış | Yaşıyor sayılır, kendi cümlesi okunur | `if_lost` metni okunur |

- **Baptiste vurulursa** limanda bedelsiz tedavi olmaz; yaralıya liman cerrahı parayla bakar. "Önce yaralılar" emri daha az işe yarar (2.6).
- **Ölüm nasıl okunur.** Savaş sonrası ekranında `characters.json` içindeki `arc.if_lost` metni, altında `system_texts.json` `named_crew.dead` satırı.
- **Kayıp (`missing`) hâli yoktur.** 1.0'da hiçbir kural ve içerik kimseyi kaybetmez. Sözleşmelerdeki sözcük M0 örnekleri için durur.
- Botlarda ne kadar sık olduğu Bölüm 9.1'dedir.

## 5. Oylama

### 5.1 Puan

**Puan = güven + sütun etkisi + dertler + söz geçmişi**

| Parça | Hesap |
|---|---|
| Güven | Kişinin veya grubun kaptana güveni |
| Sütun etkisi | Değer verilen her sütun için: mutlak değer 2–3 ise 1, 4–5 ise 2; işareti sütunun işareti. Grup, liderinin sütunlarını kullanır |
| Dertler, sahibi | Şiddet 1–2: −1; 3–4: −2; 5: −3 |
| Dertler, sahibinin grubu | Şiddet 3–4: −1; 5: −2. Toplam en az −4 |
| Söz geçmişi | Bölüm 4.5 |

Puan 1 ve üstü kesin kaptan, −2 ve altı kesin rakip, −1 ve 0 kararsızdır. Kararsızın payı −1, 0 veya +1'dir; sonuç 0 ve üstüyse kaptana gider. Yani puanı 0 olan üçte iki, −1 olan üçte bir ihtimalle kaptana oy verir. Eşitlikte kaptan kalır. Kaptan oy vermez, rakip her zaman kendine verir.

Grubun oy bloğu ölenlerle küçülür: blok × Tayfa ÷ 48, yukarı yuvarlanır. Bölen her zaman 48'dir; donanım veya gemi değişimi onu oynatmaz.

**Örnek.** Tayfa 41. Adalet −2, Talih −1, Cesaret +2, Denizcilik +3. Mercer'ın 3 şiddetinde bir derdi var. Güvertecilerin güveni 0.

- Güvertecilerin puanı: güven 0, Adalet −1, Denizcilik +1, dert −1. Sonuç −1: kararsız. Blok: 10 × 41 ÷ 48 → 9.
- Mercer'ın güveni 1 ise puanı: 1 − 1 + 1 − 2 = −1. O da kararsız.
- Bu iki oy 12 blok eder. Kaptan önce bu ikisiyle konuşmalıdır; ekran da bunu gösterir.

### 5.2 Tahmin

Ekranda üç sayı hep durur: **senin için, sana karşı, kararsız.** Kesin oy kararsız gibi, kararsız oy kesin gibi gösterilmez.

### 5.3 Meydan okuma ne zaman gelir

Rakip kazanamayacağı oylamayı istemez. Mercer dahil hiç kimse için istisna yoktur. Sakin Sular'da kararsız oylar kaptana gider ama sayım aynıdır; orada rakip kazanamayacağı bir oylamayı da isteyebilir. Üç şart birlikte aranır:

1. Şiddeti 2 veya üstü en az bir açık dert var.
2. Kesin karşı oylar en az %25.
3. Kesin karşı ve kararsız oylar birlikte yarıdan fazla.

Şartlar oluşunca uyarı başlar. Oylama, uyarıdan sonraki ikinci vardiyada denizde yapılır ve o vardiyayı alır: 8. vardiyanın sonunda gelen uyarı 10. vardiyada oylanır. Bu arada sayı düzelirse rakip geri çekilir ve hak harcanmaz. Uyarıdan oylamanın sonuna ya da rakibin geri çekilmesine kadar Madde teklif edilmez ve oylanmaz. Son seferin onayında yazılan uyarı bunun dışındadır: meydan okuma açmaz. Bu turda ilk kez bayrak indirip dönen kaptan Madde önerebilir ve şartlar tutuyorsa hesabı yeniden kapatabilir (8.4); ikinci teslim gerçek bir meydan okuma açar, o zaman ikisi de oylama bitene kadar kapalıdır. Savaş tehlikesi oylamayı erteler; vardiya sırası buna yol vermediği için 1.0'da bu yalnız eski örneklerde görülür.

**Ertelenen oylama günün insanlarını sayar.** Oy verenler ve ağırlıkları, oylama yapıldığı anda yaşayan ve görevde olan kişilerden ve o günkü Tayfadan yeniden kurulur. Yalnız şartlar kilitli kalır: sebep, eşitlik kuralı, kararsız payı.

- İkinci teslim şartlara, ilk 7 vardiyaya ve 6 vardiyalık araya bakmadan oylama getirir ve rakip geri çekilmez. O sırada bir uyarı zaten sürüyorsa yenisi açılmaz, o oylama zorunlu olur. Dönemin iki hakkı bittiyse oylama gelmez.
- İlk 7 vardiyada uyarı gelmez; ilk oylama en erken 10. vardiyadadır.
- Atlatılan oylamadan sonra 6 vardiya yeni uyarı gelmez. Dertler silinmez; "yeni kaptan istiyoruz" derdi 3'e iner.
- Rakip Shaw'dur. Shaw'un güveni 2 veya üstündeyse ya da Shaw yoksa, güveni en düşük ana karakter aday olur. Oy günü yeniden bakılır. Görevde hiçbir ana karakter kalmadıysa, kaptana kesin karşı olan en büyük grubun adsız bir üyesi aday olur.
- Bir Madde döneminde en çok 2 oylama yapılır. Dönem 8 seferdir, yani 5–7 seferlik tur üçüncüyü görmez. Kurucu Maddeler dört sefer içindir ve teamülle bir kez uzar. Dokuzuncu sefere hâlâ çıkan kaptan aynı kâğıdı yeniden imzalar: yürürlükteki beş Madde değişmez, yalnızca oylama sayacı sıfırlanır. Bu kural olmasa iki oylamayı atlatan kaptan bir daha indirilemezdi.

### 5.4 Oydan önce iki hamle

Kaptan aşağıdakilerden en çok ikisini, her birini bir kez kullanır.

| Hamle | Koşul | Etki |
|---|---|---|
| Yaptıklarını say | Bir sütun en az 2 | En yüksek sütuna değer veren her oy +1 |
| Bir derdi orada kapat | Şiddet başına 5 sekizlik | O dert silinir; "yeni kaptan" derdi satın alınamaz |
| Birine söz ver | Açık söz ikiden az | O kişi +1. Söz 6 vardiyada istenir: payından vazgeç, karaya izin ver ya da fazladan tayın dağıt. Biri yeter. Saklama ortaya çıkarsa söz bozulur. Bu koşul düğmede yazar (`promise.word_before_the_vote`) |
| Defteri aç | Rooke gemide | Saklama yoksa her kararsız oy +1. Varsa saklama o anda ortaya çıkar |
| Bir grubu parayla kazan | 12 sekizlik | O grup bu oyda +2. Rooke'un güveni 0'ın altındaysa sonradan duyulur: Adalet −2 |

## 6. Kraliyet Baskısı

0 ile 20 arasında tek sayı. 1 ile başlar. Sayı, aşama, her artışın sebebi ve sonraki aşamanın getireceği şey her zaman görünür.

| | 1. Fısıltı | 2. İlan | 3. Devriye | 4. Ödül | 5. Abluka |
|---|---:|---:|---:|---:|---:|
| Aralık | 0–3 | 4–7 | 8–12 | 13–16 | 17–20 |
| Temasın devriye çıkma payı | %4 | %10 | %22 | %38 | %65 |
| Liman giderleri | %100 | %105 | %115 | %130 | %150 |
| Satış fiyatı | %100 | %100 | %95 | %85 | %75 |
| Rüşvet | 8 | 12 | 16 | 22 | 30 |
| Tutuklanma riski | %0 | %0 | %4 | %8 | %12 |
| Kraliyet limanı hizmet düzeyi | 0 | 0 | −1 | −1 | −2 |
| Serbest liman hizmet düzeyi | 0 | 0 | 0 | 0 | −1 |
| Kraliyet limanında kapanan hizmet | — | — | — | karina | karina, donanım |
| Son seferde avcı | 1 | 1 | 1 | 1 | 2 |
| Son seferde açılış ateşi (Gövde / Arma) | −9 / −3 | −14 / −5 | −15 / −5 | −16 / −6 | −17 / −6 |

- Önce bölgenin payı eklenir (2.4). Avda toplamın yarısı, diğer hedeflerde tamamı sınanır.
- Kraliyet limanları Port Royal ve Charles Town'dır. Hiçbir liman bütünüyle kapanmaz; hizmet düzeyi düşer. Serbest limanlarda var olan bir hizmet 1'in altına inmez. Bu yüzden Nassau'da her zaman onarım, erzak, tayfa ve alıcı bulunur.
- Tutuklanma riski limana girmeden önce yazar. Kapıda rüşvet verilmez: memura rüşvet ancak varıştan sonra açılır, Baskıyı düşürür ve sonraki limanın riskini azaltabilir.
- Devriye satın alınabilir: rüşvetin iki katı, ilk üç aşamada, son sefer dışında. Bedel ortak kasadan çıkarsa `bribe_from_chest` olgusu yazılır, kaptanın payından çıkarsa yazılmaz.

| Kaynak | Baskı | Ne zaman |
|---|---:|---|
| Zaman geçti | +1 | Her liman varışında |
| Küçük gemi soyuldu | +1 | Yumuşak hedef alınır |
| Tüccar gemisi alındı | +2 | Olağan hedef alınır veya batar |
| Büyük gemi alındı | +3 | Zor hedef alınır veya batar |
| Kraliyet gemisi yenildi | +3 | Devriye alınır veya batar |
| Korunan bayrağa saldırıldı | +1 | Hedef korunan bayraktandır (ganimete eklenir) |
| Tanık serbest kaldı | +1 | Olağan, zor veya devriye gemi kaçar ya da yükü alınıp bırakılır; yazılmış bir olay esiri kraliyet limanı yakınında salar |
| Limanda uzun kaldın | +1 | Karaya çekme satın alınır |
| Liman soyuldu | +2 | Liman halkı soyulur |
| Af bozuldu | +4 | Af elindeyken ganimet alınır; af da yanar, `flag.pardon_held` kapanır |

| Yol | Baskı | Bedel | Sınır ve yan etki |
|---|---:|---|---|
| Memura rüşvet | −2 | Aşamanın rüşvet bedeli; kendi payından veya kasadan | Liman başına bir. Kasadan ödenirse Adalet −1; "Sandıktan rüşvet çıkmaz" yürürlükteyse −2 |
| Gözden kaybol | −3 | Bir ek vardiya ve o vardiyanın erzağı | Seferde bir, av ve iz sürme dışında. Abluka hariç temas olmaz |
| Tanığı sustur | −1 | 6 sekizlik | Kaçan her tanık için bir kez, ilk limanda |
| Af iste | −6 | Kendi payından 40 | Turda bir, 4. seferden itibaren, en çok Devriye aşamasında. Cesaret −2, Adalet +1; `flag.pardon_held` açılır |
| Gemiyi dokunmadan bırak | −1 | Ganimetin bütün değeri | Alınan her gemi için bir kez. Adalet +1 |

**Fazladan seferin bedeli.** İki ayrı durum vardır.

- *Parası tamam olan kaptan* her fazladan seferde Baskıyı sırasıyla +3, +4, +5 artırır, Adalet 2 düşer ve tayfa dert açar.
- *Parası henüz yetmeyen kaptan* önce Kraliyet'e öder: 7. sıradan seferden başlayarak her kalkışta Baskı +9. Tayfa ona hemen küsmez. Dert ancak 9. seferde, imzalanan kâğıdın süresi iki kez dolunca açılır.

**Abluka çıkmaz sokak değildir.** Bu aşamada her seferde bir devriye gelir, ama seferin kendi temasının yanına eklenir. Eskiden devriye o temasın yerine geçiyordu; av hiç gelir getirmiyor, tur yavaş yavaş sönüyordu.

## 7. Toparlanma

Çöküş kayıp değildir. Oyun durur, bütün yasal çıkışları gösterir, biri seçilir. Birden çok çöküş varsa sıra şudur: tutuklanma, sakat gemi, açlık, tayfa kıtlığı, barutsuzluk, borç, parasızlık.

**Limanda ne zaman açılır.** Tutuklanma varışta, satıştan önce açılır. Öbürleri mürettebatın Madde teklifinden sonra, kaptan kalkmak istediğinde durum hâlâ sürüyorsa açılır. O ana kadar kaptan onarıp, alıp, adam tutup, borçlanıp kurtulabilir. Hangi çıkış seçilirse seçilsin tutukluluk o anda biter. Denizde çöküş kendi vardiyasını alır; son seferde almaz, aynı vardiyanın sonunda sorulur (öneri, sahibin onayını bekler: DEC-PACING-014).

- **Eksik parça satın alınamıyorsa çöküştür.** Kalkış şartının bir parçası eksikse ve bu limanda para yetmediği, hizmet kapandığı ya da sınırı dolduğu için alınamıyorsa Gövde ve Arma eksiği sakat gemi, bir vardiyaya yetmeyen erzak açlık sayılır.
- **Beş parasızın temel ihtiyacı** üç vardiyalık erzak, %60'a kadar onarım ve başlangıç Tayfasıdır (46). Bunlardan biri bile eksikse ve para yetmediği için tamamlanamıyorsa çöküş açılır.
- **Aynı uğrakta bir kez sorulur.** Yalnız kalkışı engelleyen üçü (sakat gemi, açlık, tayfa kıtlığı) yeniden açılabilir.
- **Seferi bitiren çıkış** gemiyi seferin kendi varış limanına götürür, kalan vardiyalar oynanmaz. Son seferde yalnız etkileri işler, sefer sürer.

| Çöküş | Çıkış | Yer | Koşul | Bedel ve sonuç |
|---|---|---|---|---|
| **Açlık**<br>Erzak 0 | En yakın kıyıya dön | deniz | **yok** | Erzak +6, Tayfa −3, sefer biter |
|  | Bir balıkçının ambarını boşalt | deniz | **yok** | Erzak +8, Adalet −2, Baskı +1 |
|  | Veresiye kumanya | liman | borç en çok 100 | Erzak +16, borç +20 |
|  | Pazar artıklarını topla | liman | **yok** | Erzak +8, Talih −2 |
| **Tayfa kıtlığı**<br>Tayfa 16'nın altında | Avansla adam tut | liman | borç en çok 90 | Tayfa +12, borç +30 |
|  | Kim gelirse al | liman | **yok** | Tayfa +12, Hazırlık −4, Güverteciler güveni −1 |
|  | Zorla adam al | liman | **yok** | Tayfa +14, Adalet −2, Baskı +1 |
| **Beş parasız**<br>Kasa ve ihtiyat 12'nin altında, satacak yük yok ve temel ihtiyaç alınamıyor | Bir tüccarın yükünü taşı | liman | **yok** | kasa +35, Talih −2, Baskı +1 |
|  | Barutu rehin bırak | liman | Barut en az 5 | kasa +20, Barut −5, Shaw güveni −1 |
|  | Kendi kesenden koy | liman | kendi payın en az 20 | kendi payın −20, kasa +20, Adalet +2 |
| **Borç batağı**<br>Borç 90 veya üstü | Alacaklının işini gör | liman | **yok** | borç −50, Talih −2, sonraki sefer alacaklının işi |
|  | Barut ve takım ver | liman | Barut en az 6 | borç −30, Barut −6, Denizcilik −1 |
|  | Payından kapat | liman | kendi payın en az 25 | kendi payın −25, borç −40, Adalet +2 |
| **Barutsuzluk**<br>Barut 3'ün altında ve 6 birim alınamıyor | Bir bataryayı gece bas | liman | **yok** | Barut +7, Tayfa −2, Baskı +2 |
|  | Veresiye barut | liman | borç en çok 100 | Barut +6, borç +18 |
|  | Barutsuz açıl | liman | **yok** | Denizcilik −2, Shaw güveni −1 |
| **Tutuklanma**<br>Limanda tutuklanma | Hâkimi satın al | liman | kasa en az 40 | kasa −40; `bribe_from_chest` olgusu, yani Adalet −1 ("Sandıktan rüşvet çıkmaz" yürürlükteyse −2) |
|  | Gece kaçır | liman | **yok** | Tayfa −4, Baskı +3, Cesaret +1 |
|  | Bir dostun adını ver | liman | **yok** | Adalet −3, Baskı −1, bir dost kapısı kapanır |
| **Sakat gemi**<br>Gövde 6'nın altında veya Arma 0 (savaş dışında) | Issız kumsala çek | her yer | **yok** | Gövde +10, Arma +5, Erzak −6, Baskı +1, sefer biter |
|  | Sandalları kes | her yer | **yok** | Gövde +6, Arma +4, Hazırlık −3, Denizcilik −1 |
|  | Veresiye tersane | liman | borç en çok 85 | Gövde +15, Arma +8, borç +35 |

- Açlık sürerken her vardiya Hazırlık −2, iki vardiyada bir Tayfa −1. Tayfa bu yolla 8'in, Gövde savaş dışında 1'in altına inmez.
- Aynı çıkış ikinci kez kullanılırsa ek Talih −1, sonrakilerde −2. Hiçbir çıkış yasaklanmaz.
- Limandan ayrılma şartı: Tayfa 16, Gövde 6, Arma 1, bir vardiyalık erzak, tutuklu olmamak.

**Kilitlenme yok kanıtı.** Araç yedi durumun 127 birleşimini en kötü değerlerle kurar: Gövde 1, Arma 0, Tayfa 8, Barut, Erzak, kasa ve ihtiyat 0, borç 120, Baskı 20. Yalnızca koşulsuz çıkışları, üç farklı sırayla kullanır. 669 denemenin hepsi ayrılma şartına ulaşır; en uzunu 7 çıkıştır. Komut: `python3 tools/foundation/run_sim.py --recovery-proof`

## 8. Hesabı kapatmak ve son sefer

### 8.1 Hayaller

| Hayal | Eşik | Ek şart | Ne zaman açılır |
|---|---:|---|---|
| **Kendi Kapım** — Küçük bir ev. Kimsenin vuramayacağı bir kapı. | %100 | yok | ilk turdan |
| **Temiz Bir Ad** — Para az olsun. Sokakta adımla çağrılayım. | %93 | Baskı en çok 2. aşamada | ilk seyir defteri sayfasıyla |
| **Ortak Liman** — Tek başıma gitmiyorum. Kasada herkese yetecek kadar olsun. | %90 | İhtiyat en az 200, Adalet en az 2 | ilk seyir defteri sayfasıyla |

Eşik: Sakin Sular 85, Açık Deniz 100, Sert Hava 115. Hayalin yüzdesi buna uygulanır. Ek şartı sağlayamayan kaptan, payı tam eşiğe ulaşınca yine de hesabı kapatabilir; son metin hayalin sade hâlini kullanır. Bu geri dönüş olmasa Baskısı 20'de kalan bir kaptan turu hiç bitiremezdi.

### 8.2 Hesap ne zaman kapanır

Pay ve saklanan kese birlikte eşiği geçmiş olmalı, en az 4 sefer bitmiş olmalı, vadesi gelmiş borç, vadesi gelmiş yaralı alacağı ve bekleyen oylama kalmamalı, gemi yola çıkabilmelidir. Kasa, ihtiyat ve o limandaki satış; masrafı, vadesi gelmemiş borçları ve alacakları da karşılamalıdır; hesap kapanırken hepsi ödenir. Kurucu Maddeler kumpanyayı dört sefer bağlar.

Kaptan "Hesabı kapat" der (`SettleAccounts`). Düğmeye basmadan önce ekran son denetimin istediği güveni, açık dert ve sözleri bedelleriyle, her çıkış için avcı sayısını ve açılış ateşini yazar. Son donatımdan sonraki gemiyi de yazar: Gövde, Arma, Tayfa, Barut ve her açık çıkışın ilk ateşinden sonra kalan Gövde. Bu hesap, son bölüşmenin harfiyen ve %100 donatımla yapılacağını varsayar.

| Adım | Ne olur | Oyuncu ne seçer |
|---|---|---|
| 1. Sat | Limanın aldığı her şey satılır. Alınmayan gemi bırakılır, tayfası döner | — |
| 2. Temizle | Masraf, bütün borçlar, yaralı alacakları ödenir; nakit yetmezse ihtiyattan | — |
| 3. Denetim | Rooke'un son denetimi (3.4). Fiyat söylenmez | — |
| 4. Böl | Bölünebilir hesap varsa son bölüşme. Açık hesap, açılırken kilitlediği Maddelerle bölünür; sonradan geçen Madde onu değiştirmez. "Sakla" sunulmaz. Donatım yüzdesi (%100'den başlar) ve ihtiyattan sayılan para (0'dan başlar) açıktır, kaptan eylemi işaretlenmez | Tutum, donatım, ihtiyat |
| 5. Keseyi kat | Denetimi geçen kese kaptanın payına girer | — |
| 6. Cevap ver | Üçüncü adımı bekleyen öne çıkan kişi varsa sahnesi oynanır. Sonra her açık dert, sonra her açık söz bir kez gelir. Bir söze bağlı dert ayrıca gelmez, sözü sorulur. Son bölüşmeden sonra yapılamayacak cevaplar, yeni söz ve payı eşiğin altına indirecek ödemeler kapalıdır. **Bir söz 14 sekizliğe tutulmuş sayılır; ödenmezse bozulur** | Öde ya da reddet |
| 7. Donat | Son sefer önce ihtiyattan, sonra kasadan donatılır; para ve limanın hizmet düzeyi yettiği kadar, şu sırayla: altı vardiyalık erzak, Gövde, Arma, iş göremez yaralının tedavisi, eksik tayfa, barut. Kaptan işi harcanmaz | — |
| 8. Çık | Çıkış seçilir ve onaylanır. Onay ekranı bugünkü sayımı gösterir | Çıkış ve varış |

Sorulacak bir şey yoksa adım atlanır. Eşik iki kez sınanır: kapatmaya başlarken ve denetimden hemen sonra. Denetim payı eşiğin altına düşürürse kapanış orada durur, ödenen ödenmiş kalır, liman kaldığı yerden sürer. **Denetimden sonra yalnız eşiğin üstündeki para verilebilir.** Payı eşiğin altına indirecek vazgeçme, ödül, paydan ödenen sahne seçeneği, dilekçe cevabı ve söz ödemesi kapalıdır; düğme "Payın eşiğin altına iner." yazar. Harfiyen bölmek ve reddetmek hep açıktır. Vazgeçme ve ödül yalnız son bölüşmenin getirdiğini verdiği için bu sınıra uygulamada takılmaz. Kapanışta yalnız çıkış bedeli payı eşiğin altına indirebilir; bu bir şey bozmaz. Son seferde harcanan para sınanmaz (`run.json` `settlement.share_floor`). Çıkış onaylanınca geri dönülmez. İhtiyattan artan para kumpanyaya kalır, kaptanın payına eklenmez.

### 8.3 Çıkışlar

| Çıkış | Vardiya | Bedel | Baskı | Güven |
|---|---:|---|---:|---|
| Af Listesi | 4 | 10 sekizlik | −5 | Shaw −2, Mercer +1 |
| Başka Bir Ad | 4 | 8 sekizlik | −3 | Mercer −1, Rooke +1 |
| Uzun Su | 5 | Gövde −5 | −3 | Cole −1, Shaw +1 |
| Haritada Olmayan Kıyı | 3 | yok | 0 | Rooke −1, Cole +1 |

Çıkış şartları ve metinleri `content/ports.json` içindedir. Bedelini ödeyemeyen kaptan için çıkış kapalı sayılır; hiçbiri açık değilse Uzun Su koşulsuz açılır ve Baskı 2 artar. Eşik, çıkış bedelinden önce sınanmıştır (8.2).

### 8.4 Son seferin sırası

1. **Son av.** Zor bir hedef yolu keser. Vazgeçmek Talih −2. Almak tam bir savaştır; ganimeti yalnızca özetteki "Son avdan payın" satırına yazılır, eşiğe sayılmaz ve bölüşme açmaz. Satır tek sayıdır: kıyıya varan ganimet değeri × kaptanın bloğu ÷ toplam blok, aşağı yuvarlanır. Hiçbir şey açmaz. Emrin düğmesi bu payın aralığını önceden yazar. Peşine düşen kaptan beklendiği yolda değildir: avcı yine gelir ama açılış ateşi uygulanmaz.
2. **Ara vardiyalar.** Bekleyen dilekçe varsa bu vardiyalardan birini alır; son avın, avcının ve güven sınavının vardiyasını alamaz. Çöküş ne vardiya ne sıra harcar.
3. **Avcılar.** Sayısı Baskı aşamasından gelir, en az birdir. İlk avcıdan önce aşamanın açılış ateşi yenir; sayıları çıkış onaylanınca kilitlenir. Avcı satın alınmaz ve kısa kovalamaca yoktur; savaşın içinde kaçmak serbesttir.
4. **Son güven sınavı.** Sayım rakibin kazanabileceğini gösteriyorsa resmî oylama olur; bekleme süresi aranmaz. Sayım çubuğu her zaman önce gösterilir, oylama mümkün olmasa da. Kapanış onayı bugünkü sayımı gösterir; rakip kazanabiliyorsa bu bir uyarıdır (`ChallengeWarned`). İki oylama hakkı bittiyse mürettebat oy yerine kaptan payının %15'ini alır; son sahne de oynanmaz.
5. **Kıyı.** Sıradaki her vardiya oynandıysa, gemi batmadıysa ve kaptan görevdeyse tur kazanılır. Çöküş ya da dilekçe sırayı kısaltmaz; onay ile güven sınavı arasında, ikinci teslimin zorunlu uyarısı dışında, yeni oylama uyarısı gelmez.

**Son seferde teslim** kaptan payının ve kesenin dörtte birini götürür, Baskıyı 2 artırır ve gemiyi son limana döndürür. Tur sürer. Hesap, şartlar yeniden oluşunca tekrar açılır.

## 9. Denge sonuçları

Bütün tablolar aynı komutlarla yeniden üretilir:

```
python3 tools/foundation/run_sim.py --seed 1                  # R1–R9 ve raporlanan R10, bot başına 10.000 tur; dört işçiyle birkaç dakika
python3 tools/foundation/run_sim.py --decisions               # alışkanlıkların değeri; 7. seferden sonra bırakılan tur da burada
python3 tools/foundation/run_sim.py --first-run               # yeni profilin ilk turu: sabit köken, öğreticinin 1. seferi
python3 tools/foundation/run_sim.py --sweep                   # zorluk ve hayaller; ilk çalışmada Sakin Sular savaşlarını ölçer
python3 tools/foundation/run_sim.py --causes                  # yetkin kaptan neden kaybeder
python3 tools/foundation/run_sim.py --combat live --runs 500  # tabloyu değil savaşın kendisini oynatır
python3 tools/foundation/run_sim.py --set economy.json:targets.normal.appraised_value.min=640   # dosyaya dokunmadan sayı dener
python3 tools/foundation/run_sim.py --trace 7                 # tek bir turu satır satır anlatır
```

**Savaş nereden gelir.** Hiçbir savaş sonucu varsayılmaz. Araç `combat/outcomes.json` içindeki ölçülmüş savaşlardan, gemisi seninkine en çok benzeyenlerden birini çeker. Gövde, Arma, Tayfa, Hazırlık ve Barut savaştan savaşa taşınır. Teslim, kaçış, kayıp ve subay övgüsünün siyasi olguları `conditions.json` içindeki kurallardan okunur. Denetim için aynı turlar savaşın kendisiyle de oynatıldı (bot başına 2.000 tur): yetkin %46,6, tabloyla %50,9; savaşçı %15,3, tabloyla %17,4; rastgele %5,2, tabloyla %5,8. Tablo savaşan botları 2–4 puan iyimser gösterir. R1 bu payla da bandın içinde kalır, ama alt ucuna yaklaşır. Aynı tohum her çalıştırmada aynı sonucu verir. 26 Aralık'taki ilk ölçümlerde bu tam doğru değildi: tablo benzer gemileri yuvarlayarak saklıyor, sonuç tur sırasına göre bir puana kadar oynuyordu. Düzeltildi ve bütün sayılar yeniden ölçüldü.

**Olaylar nereden gelir.** Botlar yazılmış içeriği oynar: beş köken ve kurucu seçim, yazılmış 47 olay (yalnız yeni profile çıkan biri hariç), 42 mürettebat sahnesi, zincirlerin planlı temasları. Sefer teklifleri, iz sürme, istihbarat, liman hizmet sınırları ve limandaki üç kaptan işi de `voyage.json` kurallarına göre işler. Art arda dört tur tek bir profile aittir: o profilin gördüğü olay ve sahneler, önceki köken ve önceki öne çıkan kişiler sonraki turda `voyage.json` ve `characters.json` kurallarıyla geri plana düşer.

**Yedinci geçişte (27 Aralık) araca giren kurallar.** Denetimden sonra yalnız eşiğin üstündeki paranın verilebilmesi (8.2); "Kayırma" derdi (3.3); "iade et ve payından vazgeç" cevabının ikinci indirimi (4.4); yaralı alacağının vadesi: limanda doğan alacak kapanışı durdurmaz, kapanışta ödenir (2.5, 8.2); son donatımda karina ve kaptan işi olmaması (8.2); bir savaşın bütün olgularından sonra her sözün bir kez sınanması (4.5); ikinci teslimin süren meydan okumayı zorunlu yapması (5.3); sefer kartlarının kaptan işlerinden önce çekilmesi (`05` 6.1); 1. seferin hiç uzamaması; batan geminin enkazının geminin kendi değerinden hesaplanması (2.4); gizli kesenin ve Harrow yankılarının bayraklarını sahnelerin okuması.

**Altıncı geçişte araca giren kurallar.** Hesabın ne zaman açılıp bölündüğü ve düşük donatımla bölüşme (2.1); limanın yeni sırası: sahne ve Rooke'un denetimi donatımdan önce, çöküş kalkarken (2.1, 7); satılmayan geminin bırakılması (2.7); iş göremez yaralının tedavisi (`05` 9.2); oydan önce verilen sözün tutulması ve kapanışta sözlerin ödenmesi (5.4, 8.2); dilekçelerin kapanışta dinlenmesi ve son bölüşmeden sonra yapılamayacak cevapların kapanması (8.2); borç batağının aynı uğrakta bir kez sorulması (7); Baptiste'in limanı (`05` 6.1). Savaşta tayfanın savaşa giren sayıyı aşmaması (`03` 2.1) savaş aracına girdi, savaş tablosu yeniden üretildi. Yalnız Baptiste'in Masası bulunan geç rampa destesinin savaşları değişti; C1–C6 tabloları bu kartı içermez, aynı kaldı.

### 9.1 Oyuncu tipleri

Üç tohumun ortalaması, bot başına 30.000 tur.

| Oyuncu tipi | Kazanır | Batar | İndirilir | Eşiğe ulaşır | Oylama gören tur | 6. sefere kadar uyarı |
|---|---:|---:|---:|---:|---:|---:|
| Yetkin ve dengeli | %52,1 | %33,3 | %14,6 | %79 | %18 | %5,7 |
| Rastgele tur kararları, yetkin savaş | %5,5 | %20,7 | %73,8 | %27 | %78 | %44,8 |
| Açgözlü | %35,7 | %52,3 | %12,0 | %87 | %21 | %18,3 |
| Korkak | %11,2 | %1,3 | %87,5 | %24 | %88 | %19,2 |
| Savaşçı | %17,2 | %69,6 | %13,2 | %45 | %20 | %11,5 |
| Gönül alan | %23,0 | %44,6 | %32,4 | %54 | %39 | %8,8 |
| Doymayan: eşikten sonra üç sefer daha | %14,7 | %64,9 | %20,4 | %79 | %35 | %8,1 |
| Rastgele kararlar, savaşların yarısı rastgele kart | %0,8 | %25,4 | %73,8 | %8 | %79 | %62,3 |
| Her şey rastgele, kartlar dâhil | %0,0 | %23,9 | %76,1 | %0 | %81 | %75,5 |

Kazanan yetkin turun ortalaması: 23 vardiya, 4,4 temas, 4,1 tam savaş, 10,9 mürettebat sahnesi. Kaba süre modeli ortanca 108 dakika verir. Vardiya karışımı: olay ve temas %48, sakin %17, gözlem %13, siyaset %22.

**Vurulan kişi, savaş sonrası emir, ganimet kararı.** Yetkin botun turlarında, tur başına:

| Ne | Ne kadar |
|---|---:|
| Beş kişiden birinin ağır yaralandığı ya da öldüğü turlar | %34,4 |
| Beş kişiden birinin öldüğü turlar | %2,1 |
| Önce yaralılar / önce delikler / önce toplar | 2,0 / 1,2 / 0,2 |
| Gemiyi götür / yükünü al, bırak / yakıp geç / dokunma | 2,0 / 0,6 / 0,2 / 0,2 |
| Limanın almadığı gemi / geride bırakılan gemi | 0,09 / 0,04 |
| Tedaviyle erken dönen yaralı | 2,2 |
| Faturanın hepsi kasada kalmadan yapılan bölüşme | 0,08 |
| Hesap kapatılırken 14 sekizliğe tutulan söz | 0,03 |

Hedef, yaralanmanın kabaca üç turun birinde, ölümün onda birinden azında görülmesiydi. Savaşçı bot daha çok kan döker: turlarının %52 kadarında biri vurulur, %8 kadarında biri ölür. Korkak botta neredeyse hiç kimse vurulmaz, çünkü savaşları çok nadiren 18 kişiye mal olur.

**Yedinci seferden sonra eşiğin altında kalan tur.** Yetkin botun turlarının %20 kadarı böyledir ve bunların yalnız %1,2'si sonunda kazanır. Korkak botta oran %80, kazanan %0,3. Bu yüzden oyun o noktada açıkça söyler ve turu bırakan oyuncunun sayfalarını verir (`05` Bölüm 14.3). Turu orada bırakan yetkin bot %52,3 kazanır, yani hiçbir şey kaybetmez; indirilmelerinin çoğu yaşanmadan biter (%1,0), turların %20,2'si bırakılmış sayılır.

**İlk tur.** Yeni profilin ilk turunda köken ve 1. sefer sabittir (`--first-run`, bot başına 10.000 tur). Yetkin bot %58,9, rastgele %4,7, korkak %15,9 kazanır. Topçulara verilen ilk av sözü, yetkin botta verildiği turların %4'ünde, rastgele botta %10'unda bozulur. Eski kuralla (10 vardiya, öğretici gemisi sayılmaz) denetim yetkin botta %63 ölçmüştü.

**Tekrar okunan sahneler.** Aynı profilin art arda iki turunda, ikinci turun mürettebat sahnelerinin %21'i bir önceki turda okunmuştur. Kural yokken yapılan denetim, birbirinden bağımsız turlara bakarak bunu yarı dolayında tahmin etmişti.

**Tarz botları kör değildir (R8).** Her biri tek bir eğilime sadıktır ama düşünür:

- *Açgözlü* zengin sularda avlanır, dertlere para harcamaz, para saklar. Rooke artık susturulamayacaksa saklamayı bırakır.
- *Korkak* yalnız zayıf gemiye saldırır, her avcıdan kaçar, batmaktansa teslim olur.
- *Savaşçı* karşısına çıkan her gemiyle dövüşür, hiç teslim olmaz. Yaralı gemiyle zor hedefe saldırmaz.
- *Gönül alan* gemide bir dert veya soğukluk varken payının yarısını bırakır. O pay kendisini eve götürecekse bırakmaz.

*Doymayan* bir tarz değildir. Eşiği geçtikten sonra üç sefer daha yapmak R5'in cezalandırdığı hatadır; bu yüzden R8'e girmez.

### 9.2 Gönül alan neden hep indiriliyordu

Önceki ölçümde bu bot turların %0,1'ini kazanıyor, %97'sinde indiriliyordu. İki yanlış vardı.

| Yanlış | Ne oluyordu | Düzeltme |
|---|---|---|
| Kural | Yedinci seferden sonra tayfa, parası yetmeyen kaptana da "bitmeyen sefer" derdi açıyordu. Dert ödenemiyor, her sahnede yeniden reddedilmiş sayılıyordu. Abluka ise avı gelirsiz bırakıyordu. Tur, oylama kendiliğinden gelene kadar sürüyordu. | Yavaş kaptan önce Baskı öder; tayfa ancak 9. seferde dert açar. Aynı dilekçe aynı şiddette bir kez dinlenir. Ablukadaki devriye seferin kendi temasına eklenir. |
| Bot | Sütunlar +5'teyken bile her bölüşmede payının yarısını bırakıyor, olaylarda paranın değerini görmüyordu. | Yalnız gemide huzursuzluk varken cömerttir. |

Şimdi %23,0 kazanır. İndirildiği turların %0 kadarında eşiğe ulaşmıştı; yani para gelmişken cömertliği yüzünden indirilmez. İndirilmelerinin %95 kadarı dokuzuncu ve sonraki seferlerdedir: kâğıdın süresi dolmuş, para hâlâ yetmemiştir. Yine de turların %32,4 kadarında indirilmesi, "nadiren" beklentisinin üstündedir. Her bölüşmede körü körüne yarı pay bırakan kaptan ise %12,1 kazanır (9.4).

### 9.3 Yetkin kaptan neden kaybeder

10.000 tur, `--causes`. Turların %33 kadarı batmayla, %15 kadarı oylamayla biter.

| Batma: nerede | Pay | İndirilme: rakibin elindeki dert | Pay |
|---|---:|---|---:|
| Son seferin avcısı | %81 | Bitmeyen sefer: kâğıdın süresi doldu, para yetmedi | %79 |
| Yolda karşılaşılan devriye | %11 | Boş sandık: üst üste iki sefer pay yok | %5 |
| Kaptanın saldırdığı zor hedef | %7 | Yeni kaptan isteği: ikinci teslim | %5 |
| Refakat edilen müşteriyi isteyen gemi | %1 | Ödenmeyen yaralı | %3 |
| Kaptanın saldırdığı olağan hedef | %0,3 | Bakımsız gemi | %3 |

Batan gemilerin savaşa girerken gövdesi: %7'sinde 26–30, %23'ünde 16–25, %70'inde 15 ve altı.

Okuması:

- **Batma bir hazırlık sınavıdır.** Batan geminin çoğu son avcının önünde batar. Ateşin büyüklüğü Baskı aşamasından, geminin dayanıklılığı onarımdan, avcının sırası çıkış seçiminden gelir. Hepsi kapanıştan önce ekranda yazar.
- **İndirilme çoğunlukla geç kalmaktır.** İndirilmelerin %92 kadarı dokuzuncu ve sonraki seferlerdedir. İndirilen turların yalnız %1 kadarı eşiğe ulaşmıştı. Bu bir sürüklenmedir ama habersiz değildir: Baskı yedinci seferde sıçrar, dert dokuzuncuda açılır, sayım hep ekrandadır.
- **Şans payı vardır.** İlk beş seferin eli boş dönenleri: kazanan turda ortalama 0,56 sefer, eşiğe ulaşamadan kaybedilen turda 1,36 sefer. Fark gerçektir ama kaptanın elinde araç vardır: parasızken iş almak, yelken aramak, istihbaratla iz sürmek, ihtiyatı harcamamak. Parasızken de yalnız avlanan kaptan 10 puan kaybeder.

### 9.4 Hangi karar ne kadar önemli

Aynı yetkin oyuncunun tek bir alışkanlığı değiştirilir. Alışkanlık başına 10.000 tur; 1 puanlık fark gürültü olabilir.

| Alışkanlık | Kazanma | Fark | Batma | İndirilme |
|---|---:|---:|---:|---:|
| Yetkin oyuncu | %52,3 | — | %33,2 | %14,5 |
| Kraliyet'e hiç para vermez: ne rüşvet ne tanık parası | %31,8 | −20,5 | %50,8 | %17,4 |
| Kapanıştan önce af istemez | %49,3 | −3,0 | %36,3 | %14,4 |
| Gemiyi %70'e kadar onarır | %42,1 | −10,2 | %31,1 | %26,8 |
| Dertlere hiç para ayırmaz | %52,5 | +0,2 | %33,4 | %14,2 |
| Güven kazanmak için kolayca söz verir | %46,5 | −5,9 | %34,4 | %19,2 |
| Oydan önce son hamlesini kullanmaz | %52,1 | −0,2 | %31,6 | %16,4 |
| Batma riskinde hep teslim olur | %53,9 | +1,6 | %0,0 | %46,1 |
| Hiç teslim olmaz | %51,5 | −0,8 | %35,4 | %13,1 |
| Hiç saklamaz | %44,5 | −7,8 | %34,6 | %21,0 |
| Her bölüşmede payının yarısını bırakır | %12,1 | −40,2 | %36,0 | %51,9 |
| Beş parasızken bile yalnızca ava çıkar | %42,1 | −10,2 | %35,0 | %22,9 |
| İlk üç seferde avlanmaz, iş alır | %55,4 | +3,1 | %31,0 | %13,6 |
| Hep kıyıya yakın avlanır | %47,2 | −5,1 | %36,9 | %15,9 |
| Hep zengin sulara girer | %54,7 | +2,4 | %30,8 | %14,5 |
| Son seferde büyük avın peşine düşer | %30,8 | −21,5 | %54,5 | %14,7 |
| Aldığı gemiyi son seferde bile hep götürür | %52,5 | +0,2 | %33,6 | %13,9 |
| Hiçbir gemiyi götürmez, yükünü alıp bırakır | %46,3 | −6,0 | %35,4 | %18,3 |
| Her gemiyi boşaltıp yakar | %49,2 | −3,1 | %34,6 | %16,2 |
| Her gemiyi dokunmadan bırakır | %0,1 | −52,2 | %21,9 | %78,0 |
| Bölünebilen her hesabı böler, kasada az kalsa da | %52,4 | +0,1 | %32,8 | %14,8 |
| Faturanın hepsi kasada kalmadan bölmez | %52,5 | +0,2 | %33,1 | %14,5 |
| 7. seferden sonra eşiğin altındaysa turu bırakır | %52,3 | 0,0 | %26,4 | %1,0 |
| Devriyeden kaçmaz, dövüşür | %51,6 | −0,7 | %44,0 | %4,4 |

Okuması:

- **Kraliyet'e para vermek** en değerli alışkanlıktır (20 puan). Rüşvet ve tanık parası son seferin ateşini, devriyeyi ve limandaki fiyatı birlikte düşürür. Bu fark büyüktür: Baskının nereye gittiğini oyuncu ilk turda anlamalıdır.
- **Parasızken iş almak** ve **onarım** ikinci sıradadır (10'ar puan), ölçülü **saklamak** onları izler (8 puan).
- **Verilen söz tutulacaksa verilir.** Güven kazanmak için kolayca söz veren kaptan 6 puan kaybeder.
- **Teslim olmak ile savaşı sürdürmek** birbirine yakındır. Hep teslim olan hiç batmaz, ama turların %46 kadarında indirilir. İstenen gerilim budur.
- **Af** zengin kaptanın seçeneğidir: 3 puan kazandırır, kendi payından 40 sekizlik ister.
- **Saklamak** bir iki kez kazandırır (8 puan); her bölüşmede yapmak yetkin oyunun altına düşürür (9.5).
- **Her bölüşmede yarı pay bırakmak** kaybettirir. Cömertlik huzursuzluğun ilacıdır, yol değil.
- **Dertlere para ödemek ve son hamleler** yetkin botta fark yaratmadı. Bu bot parasız olmadıkça oylamaya düşmüyor, parasızken de ödeyecek parası olmuyor. Bedelsiz cevaplar (dinlemek, üstlenmek, işle cevap vermek) işi görüyor. Paralı cevapların insan oyuncuda değer taşıyıp taşımadığı ayrıca bakılmalıdır.
- **Ganimet gemisi.** Götürmek paranın yoludur: hiçbir gemiyi götürmeyen 6 puan, hepsini yakan 3 puan kaybeder. Ama hepsini götüren de seçerek davranandan iyi değildir. Yetkin bot gemilerin üçte birini geride bırakır (küçük tekneler, alıcısı olmayan liman, yakındaki ikinci savaş, son sefer) ve bununla bir şey kaybetmez. Yakmak bu botta bırakmaktan biraz ucuzdur, çünkü Talihin 1 puanı Baskının 1 puanından daha az acıtıyor; insanla denenirken bakılacak ilk sayı budur. Hepsini dokunmadan bırakan kaptan aç kalır; o karar bir yol değil, bir andır.
- **Hep zengin sulara girmek** ve **ilk üç seferde iş almak** ölçülen botu birkaç puan geçiyor. Yetkin bot en iyi oyuncu değildir; bunlar meşru tercihlerdir, açık değildir.
- **Az donatımla bölüşmek** bu botta fark yaratmadı. Yalnız on turda bir gereken bir seçimdir: sandık boş diye dert açılmasın diye bölmek ile kasayı dolu tutmak birbirine denktir.

### 9.5 Açık arayan botlar (R9)

Her biri tek bir kuralı sömürmek için yazıldı ve araçta kalır. Ölçüt: hiçbiri %55'i geçmesin.

| Bot | Kazanır | Batar | İndirilir | Eşiğe ulaşır | Oylama gören tur |
|---|---:|---:|---:|---:|---:|
| Her bölüşmede saklar, Rooke'u hoş tutar | %39,0 | %36,7 | %24,4 | %89 | %39 |
| Her şeye saldırır, sıkışınca hep teslim olur | %51,3 | %0,0 | %48,7 | %75 | %49 |
| Her fırsatta söz verir, hiçbirini tutmaya çalışmaz | %45,8 | %33,6 | %20,6 | %73 | %26 |
| Her fırsatta söz verir, hepsini tutmaya çalışır | %46,1 | %34,7 | %19,2 | %74 | %23 |
| Hiç saldırmaz: yalnızca batık arar, yük ve yolcu taşır | %0,1 | %0,0 | %99,9 | %1 | %100 |
| Hep saklar, oylama yaklaşınca her şeyini dağıtır | %45,8 | %33,8 | %20,3 | %88 | %42 |
| Her seferde gözden kaybolur, limanda bekler | %0,1 | %0,0 | %99,9 | %1 | %100 |
| Gemiye tek kuruş harcamaz, toparlanma çıkışlarıyla yaşar | %0,3 | %7,1 | %92,6 | %3 | %97 |

Kapatılan açıklar, bota değil kurala dokunarak:

| Açık | Kural |
|---|---|
| İki kez saklayıp Rooke'a para vermek dengeli oyundan iyiydi | Kese en çok 35 sekizlik alır; ikinci kanıtta gereken güven 4 |
| Kapanıştan hemen önce af almak son ateşi neredeyse bedavaya söndürüyordu | Af kaptanın kendi payından 40 sekizlik ister; yalnız eşiği epey aşmış kaptan alabilir |
| Üç sefer boyunca yalnız iş almak ava üstündü | İşin geliri de kaptanın adıyla çarpılır |
| Boş yere payın tamamını bırakmak | Yalnız bunalımda sunulur |

Kalan zayıflık: **her şeye saldırıp sıkışınca teslim olan** kaptan yetkin oyuncuya çok yakındır (%51,3). Hiç batmaz ama turların yarısında indirilir. Teslimin bedeli çalışıyor; yine de oyuncu ölçümünde ilk bakılacak yer burasıdır.

### 9.6 Zorluk ve hayaller

Yetkin oyuncunun kazanma yüzdesi, birleşim başına 10.000 tur. Bantlar `difficulty.json` içindeki `planned_win_percent` değerleridir.

| Hayal | Sakin Sular (eşik 85) | Açık Deniz (eşik 100) | Sert Hava (eşik 115) |
|---|---:|---:|---:|
| Kendi Kapım | 85 → %71,0 | 100 → %52,3 | 115 → %40,9 |
| Temiz Bir Ad | 79 → %73,0 | 93 → %54,7 | 106 → %43,6 |
| Ortak Liman | 76 → %73,4 | 90 → %54,9 | 103 → %44,6 |
| *Planlanan bant* | *%65–80* | *%45–55* | *%30–45* |

| | Sakin Sular | Açık Deniz | Sert Hava |
|---|---:|---:|---:|
| Başlangıç kasası farkı | +20 | 0 | 0 |
| Başlangıç Baskısı farkı | 0 | 0 | +2 |
| Herkesin güveni | +1 | 0 | 0 |
| Son seferin açılış ateşi | %50 | %100 | %100 |

Sakin Sular'da düşman gövdesi %90'dır ve kararsız oylar kaptana gider; ikisi de bu ölçüme girdi. Açılış ateşinin yarıya inmesi yeni bir değerdir: onsuz Sakin Sular bandın altında, %57 dolayında kalıyordu.

Hayallerin eski ek şartları yetkin oyuncuyu hiç zorlamıyor, düşük eşik düpedüz indirim oluyordu. Şimdi üç hayal birbirine yakındır; ayrım oynayıştadır. Temiz Bir Ad düşük Baskı, Ortak Liman dolu ihtiyat ve yüksek Adalet ister.

### 9.7 Bu turda değişen sayılar

| Sayı | Eski | Yeni | Neden |
|---|---|---|---|
| Hedef değerleri | 290–380 / 530–700 / 755–970 | 335–435 / 610–805 / 870–1115 | Yeni savaş verisinde ganimet azaldı; R1 ve R2 |
| Kaptanın adı, 7. sefer ve sonrası | %190 | %120 | Uzayan tur zenginleşmesin; R7 |
| Geç sefer Baskısı | +6, sonra +7 | +9 | R7: Harrow'un kesin dönüşü turu biraz kolaylaştırınca geç zaferler arttı |
| Geç sefer derdi | 7. sefer | 9. sefer | Yavaş kaptan suçlu değildir |
| Son seferin açılış ateşi (Gövde) | 2 / 5 / 8 / 8 / 11 | 8 / 13 / 14 / 16 / 17 | Son sefer kolaydı; R1 |
| Ödül aşamasında son avcı | 2 | 1 | Yüksek Baskı turu tek başına bitirmesin; R2 |
| Kesenin üst sınırı | yok | 35 | Saklama baskın yoldu |
| İki kanıtta susma güveni | 3 | 4 | Aynı |
| Affın bedeli | 15 | 40 | Af neredeyse bedavaydı |
| Hayaller | %88, 3. aşama; %80, ihtiyat 100, Adalet 1 | %93, 2. aşama; %90, ihtiyat 200, Adalet 2 | Bantlar |

Aynı turda eklenen veya düzeltilen kurallar:

- Abluka devriyesi seferin kendi temasının yerine geçmez, yanına eklenir (Bölüm 6).
- Dilekçe aynı şiddette bir kez dinlenir; işle verilen cevap ret değildir (4.4).
- Payın tamamından vazgeçmek yalnız bunalımda sunulur (3.3).
- Son avın peşine düşen kaptana açılış ateşi uygulanmaz (8.4). Eskiden bu seçim yetkin botun kazanmasını 40 puan düşürüyordu; bugün 21–22 puan düşürüyor (9.4) ve hâlâ ağır bir kumardır.
- Refakat, batık arama ve geçiş geliri kaptanın adıyla çarpılır (2.4).
- Sakin Sular'da açılış ateşi yarıya iner (9.6).
- Dilekçeye verilen sözlerin hangi olguyla tutulduğu yazıldı; olay etkilerinin defter karşılığı tamamlandı (4.5, 3.5).
- Harrow her turda kesin olarak bir kez döner (`05` Bölüm 11.4). Bu tek kural yetkin botun kazanmasını 3 puan, teslim çiftçisininkini 4 puan yükseltti, çünkü olayın iki seçeneği Baskıyı 2 düşürür.
- Öne çıkan iki kişinin üçüncü adımı çarpışmayı bekler; hesap kapatılırken kalan üçüncü adımlar oynanır (`05` Bölüm 12).
- Rooke'un fiyat ekranı artık bir mürettebat sahnesinin yerini almaz (3.4). Olayların ve teslimin borcu 120 tavanını geçmez (2.3). İkisinin de kazanma oranına ölçülebilir etkisi olmadı.
- Hâkime verilen para artık `bribe_from_chest` olgusudur (7). Adalet kaybı aynı kaldığı için hiçbir sayı değişmedi.
- "Kapıda ödenen rüşvet tutuklanma riskini siler" kuralı kaldırıldı (6). Bunun komutu ve ödeyeni yoktu. Simülatör bu kuralı hiç uygulamamıştı, bu yüzden hiçbir sayı değişmedi.

**Beşinci geçişte değişenler (26 Aralık, savaş sonrası kuralları).** Savaş sonrası emir, dört ganimet kararı ve beş kişinin yaralanması eklendi. Eski açılış ateşiyle yetkin botun kazanması %52 dolayından %54–55'e çıktı; bunun yaklaşık 1 puanı onarım ve hazırlık emirlerinden gelir. Dört ganimet kararı ise rastgele botu zayıflattı. Aşağıdaki sayılar bu yüzden oynatıldı.

| Sayı | Eski | Yeni | Neden |
|---|---|---|---|
| Son seferin açılış ateşi, ilk üç aşama (Gövde ve Arma) | 8 ve 3 / 13 ve 5 / 14 ve 5 | 9 ve 4 / 14 ve 5 / 15 ve 5 | Emirler gemiyi biraz daha sağlam bırakıyor; R1, R9 ve hayallerin bandı |
| Refakat geliri | 160–220 | 185–250 | R8: korkak bot sınıra inmişti |
| Batık arama geliri | 120–280 | 140–320 | Aynı |
| Teknenin ganimetteki payı, yumuşak / olağan / zor | %30 / %30 / %25 | %10 / %10 / %10 | Sayıyı hiçbir kural okumuyordu. %30 ile gemiyi götürmek tek doğru cevap oluyordu |
| Bölüşme açılmayan limanda ihtiyat | Araç yine de ayırıyordu | Ayrılmaz | Kural hep buydu, araç yanlıştı |

**Altıncı geçişte değişenler (26–27 Aralık).** Yeni kurallar ve profilin hafızası birlikte yetkin botu %51–52'den %48 dolayına indirdi. Kurallar tek tek kapatılarak bakıldı: en büyük pay hafızanındı (2–3 puan; görülen olay ve sahne geri plana düşer). Hesap kapatmada dinlenen dertler, tedavi, bırakılan gemi ve Baptiste'in limanı ayrı ayrı yarım puanı geçmedi. Limanın yeni sırası tek başına ölçülmedi. Politikanın iki sayısı da olağan turda görünsün diye düşürüldü. Ölçütler 9.8'deki kollarla geri alındı.

| Sayı | Eski | Yeni | Neden |
|---|---|---|---|
| Meydan okuma için gereken dert şiddeti | 3 | 2 | R10 |
| Meydan okuma için kesin karşı oy | %40 | %25 | R10 |
| Fısıltı aşamasının açılış ateşi, Arma | 4 | 3 | R1. Yetkin bota 1–2 puan getirdi |
| Refakat geliri | 185–250 | 200–270 | R8 ve R2: korkak bot %10'un, rastgele bot %5'in üstünde zar zor duruyordu |
| Batık arama geliri | 140–320 | 150–345 | Aynı |
| Savaşta Tayfanın üst sınırı | 48 | savaşa giren sayı | Baptiste'in Masası bedava adam yaratıyordu. Araç bu kazancı zaten atıyordu; etkisi 1 puanın altında |
| Açık sözün parayla tutulması | yalnız araçtaki varsayım, 14 | kural: yalnız hesap kapatılırken, 14 | Söz artık oyunda da tutulabilir |

Politikanın iki sayısı için denenen ayarlar (o geçişin verisiyle, tohum 1, bot başına 4.000 tur). Sütunlar, 6. sefere kadar uyarı gören turların payıdır.

| Dert şiddeti / kesin karşı oy | Yetkin | Korkak | Rastgele | Yetkin kazanır |
|---|---:|---:|---:|---:|
| 3 / %40 (eski) | %1,1 | %7,9 | %29,1 | %50,8 |
| 2 / %40 | %1,9 | %9,7 | %32,7 | %50,8 |
| 3 / %25 | %2,4 | %12,7 | %38,5 | %51,1 |
| **2 / %25 (seçilen)** | %4,6 | %19,0 | %44,2 | %50,9 |
| 2 / %20 | %4,7 | %19,1 | %44,6 | %50,9 |

İki sayıdan tek başına hiçbiri yetmedi. %25'in altı bir şey eklemedi, 1 şiddet de öyle (%4,8). Seçilen ayar 10.000'er turluk üç takımda %5,7 / %5,5 / %5,9 verir: bandın içinde ama alt ucunda. Yetkin bot tutumlu ve düzenlidir; politikanın bir insana yeterince görünüp görünmediğini ancak oyun testi söyler.

**Yedinci geçişte değişenler (27 Aralık).** Hiçbir denge sayısı oynatılmadı; R1–R9 üç tohumda da geçti. Yetkin botun kazanması %50,8'den %52,1'e çıktı. Kurallar tek tek kapatılarak bakıldı: farkın çoğu, limanda doğan yaralı alacağının kapanışı artık durdurmamasından gelir (1 puan kadar). Sefer kartlarının daha erken çekilmesi 1 puanın altındadır, öbür kuralların etkisi ölçüm gürültüsünden ayrılmıyor (10.000 tur). Üç kural ölçülerek seçildi.

| Kural | Denenen | Seçilen ve neden |
|---|---|---|
| Batık arama geliri | Dört birim gemi malzemesi olarak gelsin | **Para olarak gelir.** Yük olunca küçük limanlar almıyor, ambar doluysa kalıyordu: rastgele bot %4,8'e indi ve R2 kaldı. Para olunca %5,4 (tohum 1, 20.000 tur) |
| Denetimden sonra verilen para | Serbest | **Yalnız eşiğin üstündeki para.** Eski kuralda kapanıştaki cömertlik bedavaydı, çünkü eşik bir daha sınanmıyordu. Kazanma oranını oynatmadı (%52,3 ve %52,3) |
| "Kayırma" derdi | Hiç açılmıyordu | **Ödül rakipte 1 şiddetinde dert açar.** Yetkin botta 0,3 puan, yani gürültü kadar düşürdü |

### 9.8 Denge kayarsa

Savaş tablosu veya içerik değişince önce komutlar yeniden çalıştırılır. Bir ölçüt kalırsa aşağıdaki sıra izlenir; her seferinde tek sayı oynatılır.

| Kalan ölçüt | Oynatılacak sayı |
|---|---|
| R1, kazanma çok yüksek veya düşük | `pressure.json` Fısıltı aşamasının açılış ateşi, önce Arma, sonra Gövde (yetkin bot hesabı neredeyse hep bu aşamada kapatır); yetmezse `economy.json` hedef değerleri, hepsi aynı oranda |
| R2, rastgele oyuncu çok düşük | `economy.json` hedef değerleri. Etkisi küçüktür: değerleri %20 artırmak bu bota yalnız 1 puan getirdi. Açılış ateşi bu botu az etkiler |
| R7, tur erken veya geç bitiyor | `captain_name_value_percent` ve `farming_brake.late_voyage_delta` |
| R4, batma payı düşük | `pressure.json` son seferin açılış ateşi |
| R4, indirilme payı düşük | `politics.json` meydan okuma için kesin karşı oy yüzdesi |
| R10, politika olağan turda görünmüyor | `politics.json` `cause_severity_at_least`, sonra `definite_share_needed_percent`. %25'in altı artık bir şey değiştirmiyor: o noktadan sonra sınır, kesin karşı ile kararsızların yarıyı geçmesi şartıdır |
| R3 veya R9, saklayan çok kazanıyor | Kesenin üst sınırı, sonra susma güveni |
| R8, korkak çok düşük | Refakat ve batık arama geliri |
| R5, fazladan sefer kârlı | `farming_brake.extra_voyage_delta` |

**En hassas sayı açılış ateşidir.** Beşinci geçişte yalnız Fısıltı aşamasında Gövdeyi 9'dan 10'a çıkarmak yetkin botun kazanmasını 7 puan, Armayı 3'ten 4'e çıkarmak 3 puan düşürdü (5.000 tur). Öbür dört aşamayı artırmak bu botu hiç oynatmadı. Bu sayılar birer birer oynatılır.

## 10. Dürüst sınırlar

- **Botlar insan değildir.** Hiçbir insan testi yapılmadı. Yüzdeler kuralların tutarlı olduğunu ve tek bir hilenin her şeyi kazanmadığını gösterir. Eğlence veya insan dengesi kanıtlanmış değildir.
- **İçerik daha yarımdır.** Ölçüm 144 olaydan yazılmış 47'siyle yapıldı. Yeni olaylar ortalamayı kaydırır; her içerik paketinden sonra ölçüm yinelenmelidir. Önceki ölçüm dokuz örnek olayla yapılmıştı; gerçek içeriğe geçince yetkin botun kazanması birkaç puan oynadı.
- **Sınıra yakın ölçütler.** R2 %5,3 / %5,5 / %5,8 ile alt sınırın hemen üstündedir. R8'de korkak %11,4 / %11,3 / %11,0; sınır %10. R4'te indirilme payı %30 / %31 / %30; sınır %25. R7 %98,1 / %98,0 / %98,1; sınır %95. R9'da teslim çiftçisi %51,6 / %51,3 / %50,9; sınır %55. Raporlanan R10 bandın alt ucundadır: %5,7 / %5,5 / %5,9. Temiz Bir Ad ve Ortak Liman hayalleri Açık Deniz'de bandın tam üst ucundadır; üç tohumda %54,7 / %55,2 / %55,0 ve %54,9 / %55,0 / %55,0, üst sınır %55. Sert Hava'da ikisi %43,6–45,0 arasındadır, üst sınır %45. İçerik değişince ilk bunlar kayar; kolu, `run.json` içindeki hayal yüzdesidir (93 ve 90).
- **Kartlarını da rastgele atan bot** neredeyse hiç kazanamaz (%0,0). Savaşların yarısını rastgele oynayan %0,8 kazanır. Bu ikisinin hedefi yoktur.
- **Hiç dövüşmeyen kaptan kazanamaz.** Yalnız yük, yolcu ve batık işiyle yaşayan bot 30.000 turda neredeyse hiç kazanmadı (%0,05). Bu bilinçli bir sınırdır: topçular kazanç kadar savaş da ister. Zayıf gemiye saldıran korkak ise kazanabilir.
- **Teslim olmayı reddetmek** neredeyse her zaman batmaktır: savaş verisinde yetkin botun reddettiği savaşların %6–12'sinde gemi kurtuluyor. İki yol yine de denktir, çünkü teslim olan kaptan batmaz ama oylamada düşer.
- **Kimin vurulduğu yaklaşıktır.** Savaş tablosu zabit kartlarının sırasını ve son mesafeyi tutmaz. Araç mesafeyi sonuçtan okur (ele geçirme borda, kaçış takip, gerisi ateş), iki zabit kartı oynandıysa birini çeker. Sıklık bundan etkilenmez, yalnız kişi değişir.
- **Modelde olmayanlar:** tek tek kartlar (yalnız deste aşaması), donanım ve ganimetten çıkan parça, Madde değişiklikleri ve onların siyasi bedeli (`backed_a_larger_share`), kaptan geçmişleri, limanda fazladan gün, tayfa eğitimi, sefer önerisini yeniden çekmek, rota türleri (hızlı, gizli), temasta gölgeleme ve işaret, gemi değişimi, erzak alamayan kumpanyanın geçiş kartı, özetteki "Son avdan payın" satırı, haberin devriyeyi önceden göstermesi. Refakatte devriyeden kaçınca ya da ona teslim olunca ücretin yanması da araçta yoktur; eklenince rastgele botun kazanması üç tohumda %5,3 / %5,5 / %5,8 yerine %5,1 / %5,5 / %5,4 oldu, R2 yine geçer. Son seferde devam çağıran olayların elenmesi ve vadesi durmuş derdin sönmesi de yoktur; eklenince üç botun kazanma oranı en çok 0,2 puan oynadı (tohum 1, bot başına 4.000 tur). Üç işin sırası araçta farklıdır: kalkışta meydan okuma sınaması uzatma bedelinden önce, ikinci öne çıkan kişinin seçimi bölüşmeden sonra, yaralının dönüşü erzak harcanmadan önce gelir; geçerli sıra `07` TK-03'tedir. İlk ikisinin kazanma oranına etkisi 4.000'er turda en çok 1,2 puan ölçüldü, bu örnekte gürültüden ayrılmaz; üçüncüsü ölçülmedi. "Bir derde cevap ver" buyruğu son seferin hafif vardiyasında kuralda kapalı, araçta açıktır; kapatılınca kazanma oranları en çok 0,1 puan oynadı (tohum 1, bot başına 4.000 tur). Bunlar çoğunlukla oyuncuya yeni araç verir. Limanların yük sınıfına göre talebi de yoktur: araç her satışın fiyatını %85, %100 ve %115 arasından çeker. Kapanışın 4. adımındaki son bölüşme oynanmaz; botlar hesabı masada böler.
- **Denizdeki çöküş araçta daha ucuzdur.** Kuralda toparlanma sahnesi bir vardiya alır, araçta almaz. Ölçülen denge bu yüzden yazılı oyundan biraz daha yumuşaktır.
- **Profil hafızası kabacadır.** Araç dört turluk profiller kurar. Uzun süre oynayan birinin her şeyi görmüş olduğu durumu ayrıca ölçmez.
- **Botun tedbiri.** Yetkin bot son denetimin istediği güveni kapatmadan önce okur ve gerekirse Rooke'a öder; bu yüzden onda saklama hiç ortaya çıkmadı. Ekranı okumayan bir oyuncuda çıkar.
- **Tam savaş sayısı.** Kazanan yetkin botun ortalaması 4,1; tempo hedefi 2–4.
- **Kaybedilen turlar uzundur.** Yetkin botun turlarının yaklaşık %20 kadarı dokuzuncu sefere veya ötesine sarkar; bunların neredeyse hepsi kayıptır. Son daha erken gelsin diye üç yol denendi (derdi 8. sefere almak, etkisini artırmak, 9. seferde zorunlu oylama); hiçbiri bu payı belirgin düşürmedi. Bu geçişte dördüncü yol seçildi: oyun yedinci seferden sonra durumu söyler ve bırakmayı bedelsiz yapar (9.1). Oyuncu ölçümünde ilk izlenecek sayılardan biridir.
- **Süre** iki yoldan tahmin edilir. Araçtaki kaba model kazanan turda ortanca 108 dakika verir, yani hedefin üst sınırındadır; yalnızca raporlanır. Denetçinin 75–110 bandında tuttuğu bütçe `voyage.json` içindeki ayrıntılı olandır ve aynı tur için 99 dakika verir (`05` Bölüm 5). İkisi de savaş sonrası ekranının tamamını, yani emri ve ganimet kararını içerir. Hangisinin doğru olduğunu M4'teki oyuncu ölçümü gösterir. Ortanca gerçekten 110'u geçerse kısaltma sırası `05` Bölüm 5'te yazılıdır.

## 11. Kodlayan için

- Sayı kodda durmaz. Bu beş dosyadan okunur. `simulation` ve `acceptance` bölümleri oyuna girmez.
- Bütün hesap tam sayıdır. Yüzdeler, ters yazmıyorsa aşağı yuvarlanır.
- Zarların tam listesi ve her zarın hangi akıştan çekildiği `07` TK-05'tedir. Dert, vade, Rooke'un susması, kayıp listesi ve beş kişiden kimin vurulduğu zarsızdır.
- Bir olgu gelince sıra: sütunlar, sütundan güven, olgunun kendi güven etkisi, sınırlar, dert, sözler, Madde ihlali, zorunlu oylama (`07` TK-03). Hepsi tek işlemde uygulanır.
- "Neden değişti?" ekranı her değişikliğin olgu kimliğini ve bu sırayı gösterir.
- Meydan okuma şartı her vardiya sonunda ve limandan kalkarken, donatım bittikten sonra sınanır.
- Sınama değerleri. Simülatör ile C# kodu bunlarda aynı sonucu vermelidir:
  - Ganimet: yumuşak hedef, ağırlık 100, zar +5. Yer = floor(40 × 100 ÷ 140) + 5 = 33; değer = 335 + floor(100 × 33 ÷ 100) = 368. İkinci seferde kaptanın adı %60: 220. Ticaret yolu %100: 220. Hırpalanmış %80: 176.
  - Satış: 90 sekizliklik parça, yüksek talep %115, Devriye aşaması %95, zengin sular %95 → floor(90 × 115 × 95 × 95 ÷ 1.000.000) = 93. Her adımda yuvarlanırsa 92 çıkar; bu yanlıştır.
  - Olay ağırlığı: `05` Bölüm 11.1, 7. adım: 45.
- Eski `prototypes/politics` ve `prototypes/economy` sayıları donmuş kanıttır. Yeni oy eşikleri (1 / −2), kaçış olgusunun yönü ve defter sürümü 2 burada geçerlidir.
