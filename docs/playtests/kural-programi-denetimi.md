# Kuralların küçük bir programla denetimi

**Karar, onarımdan sonraki yeniden oynatma: APPROVE (geçer).** Aynı gün verilen ilk karar REJECT idi. O denetimde bulunan 11 şeyin 11'i de düzeltildi. Kuralların yeni hâlini 40.000 turda yeniden oynattım: hiçbir tur kilitlenmedi, para kaybolmadı, onarımların hepsi tuttu.

**Sonrası (işi yöneten ajanın notu, 2026-12-27).** Aşağıda açık görünen dokuz yer bu rapordan sonra belgelerde ve veride düzeltildi. Kurallar o düzeltmelerle yeniden oynatılmadı.

**Geçti demek kusursuz demek değildir.** Onarım sırasında bazı cümleler yalnız bir dosyada düzelmiş, eşi eski kalmış. Dokuz yer hâlâ açık; beşi önemli, dördü küçük. Listesi aşağıda. Hiçbiri turu durdurmaz ve hazırlık kararındaki bir sözü yanlış çıkarmaz. Beş önemlisi, ilgili kural kodlanmadan önce düzeltilmelidir.

## Kim, ne yaptı

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`), 2026-12-27. İnsan değil. **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **İş:** Yazılı kurallar küçük bir programa döküldü. Program rastgele yasal hamlelerle tur oynadı. Bu dördüncü geçiştir; hepsini yapay zekâ ajanları yaptı. İkincisi sekiz boşluk bulmuştu, `8d9ca34` ile kapatıldı. Üçüncüsü bu raporun ilk hâlidir. Dördüncüsünü, yani onarımdan sonrakini, kuralları ve onarımı yazmamış başka bir ajan yaptı.
- **Kaynak:** Kurallar belgelerden ve veri dosyalarından alındı. Projenin kendi simülasyonuna (`run_sim.py`) yalnız karşılaştırmak için bakıldı.
- **Oynanan hâl:** `prototypes` klasörünün onarımdan sonraki kopyası (özet `5218e3ff06abff05`). Rapor biterken dosyalar aynıydı.

## Yeniden oynatma

| Takım | Tur | Zafer | Batma | Düşürülme |
|---|---:|---:|---:|---:|
| Para eklenmeden, her hamle rastgele | 8.000 | 0 | 673 | 7.327 |
| Para eklenmeden, savaşta ve alışverişte biraz akıllı | 4.000 | 0 | 463 | 3.537 |
| Para eklenerek | 6.000 | 482 | 2.006 | 3.512 |
| Para eklenerek, ilk dört sefer bitmiş sayılarak | 10.000 | 2.335 | 6.713 | 952 |
| Dört yemin, her biri 1.500 tur (4.000'inde para eklendi) | 6.000 | 666 | 2.252 | 3.082 |
| Yalnız yeni profilin ilk turu (1.000'inde para eklendi) | 3.000 | 247 | 816 | 1.937 |
| Araya konan darbelerle: kasa, erzak, gövde ya da tayfa birden düşer (2.000'inde az para) | 3.000 | 11 | 519 | 2.470 |
| **Toplam** | **40.000** | **3.741** | **13.442** | **22.817** |

17.000 turda hiç para eklenmedi. Tohumlar yenidir (20.000.001'den başlar). Toplam 5,6 milyon hamle ve 88.729 temas oynandı. Hesap 14.768 kez kapatılmaya başlandı, 14.706 kez son sefere çıkıldı. Bu sayılar denge ölçüsü değildir: para, kapanış ve son sefer sık denensin diye elle eklendi.

**Her hamleden sonra sınandı, hiçbiri bozulmadı:** defterin toplamı sıfırdır, hiçbir kasa eksiye düşmez, bütün değerler sınırındadır. Her durumda en az bir yasal hamle vardır. Kayıp yalnız iki türlüdür. Son sayım yapılmadan zafer gelmez. Her temas bir gemi bulur. Zaferle biten her turda Harrow tam bir kez dönmüştür.

**Bu geçişte eklenen sınamalar:**

| Sınama | Kaç kez denendi | Sonuç |
|---|---:|---|
| 1. sefer dört vardiya olarak kalkar | 40.000 tur, ayrıca 108.000 başlangıç | Tuttu. Başlangıçların 20'sinde geçiş kartı çıktı, 8'i o kartla ve dört vardiyayla kalktı |
| 1. sefer dört vardiya **oynanır** | 39.671 varış | **535'inde tutmadı**; aşağıda 1. madde |
| Açık sözle zafer yoktur | 3.741 zafer | Tuttu. Son seferde 552 söz verildi; 212'si kıyıda hâlâ açıktı ve düştü |
| Zaferden sonra bekleyen bir şey kalmaz | 3.741 zafer | Tuttu. Son seferde ardından iş bırakacak olay 7.686 kez elendi |
| Haberin kesinleştirdiği kademe yanlış çıkmaz | 54.213 haber, ardından gelen 6.095 temas | Tuttu |
| Gözlemin haber verdiği gemi aynen gelir | 1.328 | Tuttu; 166'sı abluka devriyesiydi |

**Bir sınama ilk denemede bozuldu.** Bir turda (tohum 20500462) "devriye" denen kartın teması zor hedef çıktı. Kusur programdaydı: kart yenilenip geçiş kartına dönmüş, program eski haberin etiketini silmemişti. Düzelttim ve 40.000 turun hepsini baştan oynattım; öbür 39 dosyanın sonucu aynı çıktı.

**Sınamalar gerçekten yakalıyor mu?** On onarımı programdan teker teker geri çıkardım. Onunda da en az bir sınama bozuldu. Onarılan her cümleyi elle kurulmuş bir durumla da denedim: 26 yeni, 44 eski sınama, 70'i de geçti.

## İlk geçişte bulunanlar ve bugünkü hâli

İlk hâlinde bu rapor bunların hepsine "açık" diyordu. Bugün o 11 bulgudan açık kalan yok. "Eşi kaldı" yazan satırda kural kapandı, ama aynı kuralın başka yerdeki cümlesi eski kaldı.

| İlk geçişte ne bulundu | Ne sıklıkta (o geçişte) | Bugün |
|---|---|---|
| **Çelişki, ilk REJECT'in nedeni.** 1. sefer "hep dört vardiya" sürer, erzak alamayan kumpanyanın geçiş kartı ise üç vardiyadır | Para eklenmeden 108.000 başlangıcın 9'u | Kapandı: 1. seferde kart dört vardiyadır |
| Son seferde verilen söz ne olur? | 2.213 zaferin 172'si | Kapandı: kıyıda düşer, ne tutulmuş ne çiğnenmiş sayılır. Eşi kaldı (7) |
| Haber alınan avda devriye sınaması ne zaman yapılır? | Haber 80.002 kez alındı | Kapandı: haber anında yapılır ve kilitlenir. Eşi kaldı (4) |
| Ablukanın eklediği devriyenin kaydı yalnız "var" ya da "yok" yazar | 473 | Kapandı: devriyenin kendi kaydı var |
| Sakin Sular'da "rakip kazanamayacağı oylamayı istemez" sözü yanlış | 11.476 uyarının 6.709'u | Kapandı: söz bunu artık açıkça yazıyor. Yeni geçişte 7.265 uyarının 4.314'ü |
| Kural, oylamanın limanda da yapılabildiğini yazar; hiç gelmez | 47.698 oylamada 0 | Kapandı: yalnız denizde yazıyor. Yeni geçişte 29.799 oylamanın hepsi denizdeydi. Eşi kaldı (2) |
| Altı küçük seçim: geçiş kartının etiketleri, refakatte devriye, son vardiyada "sıradaki vardiya", "Yelken ara" ile gelen temasın kademesi, ilk turda hangi kart, bekleyen iş | binlerce | Kapandı. Eşi kaldı (5) |
| Üç para ayrıntısı: ödenemeyen alacaktan sonrakine geçmek, Maddelerden önceki yara, kapanışta önce hangi yük | 1.992 / 16.589 / 51 | Kapandı |
| Dört siyaset ayrıntısı: dilekçeden sonra Rooke'un denetimi, vadesi durmuş derdin sönmesi, olgunun açtığı derdin şiddeti, ödemeden sonra son sahne | 201 / 155 / 70 / 6 | Kapandı. Eşi kaldı (3 ve 6) |
| Yeminlerin üç ayrıntısı | 6.000 yemin turu | Kapandı. 425 yemin turunda zorluk düşürüldü, yeminler bitti. Eşi kaldı (8) |
| Son seferde, ardından gelecek vardiyası olmayan bir olay açılır | 37 zafer | Kapandı |

## Bugün açık olan dokuz yer

Hiçbirini kendim düzeltmedim. Her biri için hazır cümleyi işi yöneten ajana verdim. Sayılar yeni 40.000 turdandır.

**Önemli:**

1. **1. sefer erken bitebiliyor.** Kural "hep dört vardiya sürer, süresini değiştirecek her şey kapalıdır" der. Denizde açlık ya da ağır hasar gelirse "En yakın kıyıya dön" ve "Issız kumsala çek" çıkışları 1. seferde de seferi bitirir. 535 turda oldu; darbe konmayan 37.000 turda 382. Çıkışlar kalabilir; cümle bunu söylemelidir.
2. **Oylama hangi vardiyada?** Bir cümle "iki uyarı vardiyasından sonraki ilk vardiya" der. Öbürü "8. vardiyada uyarı, en erken 10. vardiyada oylama" der. İlkini harfiyen okuyan 11'i bulur. Programda ve projenin simülasyonunda uyarı ile oylama arasında tek vardiya vardır; 28.991 oylamanın hepsi böyle geldi. İlk cümleyi bu raporun ilk hâli önermişti; yanlış öneriydi.
3. **Rooke ne zaman denetler?** Teknik belge "sahne, dilekçe ya da oylama sonunda" der. Ekonomi dosyası ve ekonomi belgesi yalnız "sahneden sonra" der. Saklanan para varken denizde 4.978 dilekçe ya da oylama bitti; 126'sının ardından Rooke fiyat söyledi ya da konuştu.
4. **Haber alınan kart değişince haber ne olur?** Haber 1. kartı okuyup kart iz sürmeye dönünce iki yerde "kademesi çekilir", teknik belgede "çekilmediyse çekilir" yazar. 14.458 kez oldu; 464'ünde haber "devriye" demişti. 2. kart alacaklının işine dönünce ne kalacağı hiç yazılı değil: 2.903 kez.
5. **Kademenin kalkıştan sonra yeri yok.** "Yelken ara" ile gelen temas, haberin sabitlediği kademeyi alır. O kademe kalkışta liman kaydıyla birlikte silinir; sefer kaydında yeri yoktur. 101 kez gerekti.

**Küçük:**

6. Güven sınavını anlatan bir cümle hâlâ "ya oylama ya son sahne" der. Üçüncü yolu, mürettebatın ödeme almasını, yazmaz.
7. "Sözü yalnız verilen kişi geri bırakabilir" cümlesi kıyıda düşen sözü saymaz. Teknik sırada da bu düşme yazılı değil.
8. Zorluk düşünce yeminler biter. Durum tablosu yemin sayısını kimsenin değiştirmediğini yazar.
9. Harita Sandığı ile bir kart yenilenince "öbür ikisi değişmez" denir. Kasa boşsa 3. kart yine de geçiş kartına döner: 146 kez.

## Denenmeyenler

- Gemi değiştirme (M4), geri dönüş yardımı, "Geri Dönüş Yok" seçeneği, turu bırakmak. Savaşın ertelediği oylama 1.0'da hiç gelmez, denenmedi.
- Kayıt dosyaları ve özetleri, olayların tam alanları, ret nedenleri, ekranlar ve metinler.
- Savaş kodu ilk denetimden alındı. Projenin savaş aracıyla karşılaştırılmadı.
- Oylama hakkı bitince mürettebatın ödeme alması 40.000 turda hiç gelmedi. Yalnız elle kurulmuş bir durumda denendi.
- Tayfa kıtlığı çöküşü yalnız darbeli takımda görüldü.
- Yukarıdaki dokuz yer için önerilen cümleler oynanmadı.

## İlk geçişin sayıları

İlk hâlinde rapor 50.000 tur oynatmıştı: 20.000'i para eklenmeden, 14.000'i para eklenerek, 6.000'i yeminlerle, 4.000'i ilk tur olarak, 6.000'i darbelerle. Sonuç 2.213 zafer, 11.181 batma, 36.606 düşürülmeydi; 110.102 temas oynandı. "İlk geçişte bulunanlar" tablosundaki sıklıklar oradandır. Kuralların o günkü kopyasının özeti `d37f0a50cb548fe7` idi. `8d9ca34` ile gelen sekiz onarım iki geçişte de tuttu.

## Program oyundan nasıl ayrılır

Program Python'dur, kısadır, ekranı yoktur ve depoda değildir. Oyunun kodu değildir, oyuna girmeyecektir. Hamleleri zar seçer, düşünen bir oyuncu gibi oynamaz. Kapalı düğmenin nedenini ve metinleri üretmez. Bu denetim kuralların birbirine uyduğunu yoklar; oyunun iyi olduğunu göstermez.
