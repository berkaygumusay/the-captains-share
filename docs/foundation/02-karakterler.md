# Karakterler

**Tarih:** 2026-12-26
**Bağlı olduğu yer:** [Omurga](00-omurga.md)
**Kardeş belge:** [Dünya ve hikâye](01-dunya-ve-hikaye.md)
**Veri:** `prototypes/foundation/content/characters.json`

Bu belge kişilerin kim olduğunu söyler. Güvenin başlangıç değeri, oy ağırlığı ve sütun etkileri `prototypes/foundation/politics.json` dosyasındadır. Burada sayı tekrarlanmaz.

Her kişinin sonundaki “Çizer için” satırında sayılan ifadelerin kimlikleri `characters.json` `visual.expressions[].id` alanındadır; varlık listesindeki durum adlarıyla aynıdır. Sahnede hangi yüzün görüneceğini konuşma satırının `expression` alanı söyler, yazılmamışsa listenin ilki görünür. Vurgu renkleri `ui-tokens.json` `world_ramps` içinden seçilmiştir.

Karakterler oyuncuya sırlarıyla tanıtılmaz. Sırlar yalnız yaylarda ve çarpışmalarda açılır.

## 1. Tek bakışta

| Kişi | Tek cümle | Oyuncuyu nereye çeker |
|---|---|---|
| Elias Mercer | Herkesin payını sayar, kendi borcunu söylemez. | Açık hesaba |
| Gideon Shaw | Kaptan olmak istiyor ve acelesi var. Acelesinin sebebini söylemiyor. | Dövüşe ve büyük ava |
| Isaac Baptiste | Ölenlerin listesini tutar ve listeyi kimin uzattığını yazar. | Geri çekilmeye ve yaralıya |
| Ansel Cole | Gemiyi o yaptı. Nerede kırılacağını da biliyor. | Onarıma ve sabra |
| Thomas Rooke | Deftere hiç yalan yazmadı. Bir ikinci defter olduğunu da hiç söylemedi. | Kazanca ve sırra |

Beşinin de haklı olduğu günler vardır. Hiçbiri danışman, hiçbiri düşman değildir. Beşi de bir şey saklar, tıpkı senin gibi. Oyunun gizli sorusu budur: herkesin bir 41. sayfası varken kim kimden dürüstlük isteyebilir?

**Ten ve saç (çizer için).** Ten rampasının renkleri `ui-tokens.json` `world_ramps` içindedir. Aynı bilgi `characters.json` `visual.costume` alanında da durur.

| Kişi | Ten rampası | Saç |
|---|---|---|
| Mercer | `skin_weathered` | gri, kısa kesilmiş |
| Shaw | `skin_weathered` | koyu kestane, ensede bağlı |
| Baptiste | `skin_deep` | siyah, kısa; şakakları kır |
| Cole | `skin_brown` | seyrek, kırlaşmış |
| Rooke | `skin_weathered` | düz kahverengi, ensede bağlı |
| Harrow | `skin_weathered` | kır, düzgün taranmış |

- Altı satır da öneridir (`approval: owner`): sahibin onayını bekler. Onaydan önce büstleri ve jetonları çizilmez.
- Ten ve saç kişiyi tanıtır, huyunu anlatmaz. Kimsenin sayısını, kartını ya da olasılığını değiştirmez ([01](01-dunya-ve-hikaye.md) Bölüm 10).

## 2. Değişmez gerçekler

Aşağıdaki bilgiler hiçbir olayda ya da sahnede değiştirilemez.

| Kişi | Doğum | 1716'da yaş | Gemiye geliş | Önceden nerede |
|---|---|---|---|---|
| Ansel Cole | 1661 | 55 | 1709, gemiyle birlikte | Port Royal'da gemi ustası |
| Elias Mercer | 1669 | 47 | 1714 | 1702–1713 HMS Thornbury |
| Josiah Harrow | 1671 | 45 | 1711, kaptan olarak | 1710'a kadar Constancy'nin kaptanı |
| Isaac Baptiste | 1675 | 41 | 1712 | Fransız beratlı gemileri, 1708'de esir |
| Gideon Shaw | 1680 | 36 | 1709, ilk topçu | Savaşta beratlı gemiler |
| Sen | seçilen portreye göre | 27–45 | 1712 | Seçtiğin geçmiş |
| Thomas Rooke | 1689 | 27 | 1715 | 1711–1715 Penhallow Evi |

**Ortak geçmişin sırası**

| Yıl | Olay |
|---|---|
| 1692 | 7 Haziran. Port Royal depremi. Cole karısı Marian'ı kaybeder. |
| 1709 | Cole, Good Intent'i yapar. Omurga ekini yaş keresteyle geçer ve “sağlam” diye imzalar. Shaw ilk topu ateşler. |
| 1710 | Gemi bir kere köleleştirilmiş insan taşır. Cole ve Shaw gemidedir. Aynı yıl Harrow, Constancy'yi kaybeder; dokuz adamı sakat kalır. |
| 1711 | Harrow borçla kaptan olur. Shaw'un dostu Will Tarrant zorla HMS Thornbury'ye alınır. Rooke, Penhallow Evi'nde işe başlar. |
| 1712 | Baptiste ve sen gemiye yazılırsınız. |
| 1713 | Bahar. HMS Thornbury'de maaş dilekçesi. Mercer, Tarrant'ın adını verir. Tarrant kırbaçtan sonra ölür. |
| 1714 | Mercer, Good Intent'e yazılır. Shaw ona Tarrant'ı tanıyıp tanımadığını sorar. Mercer “büyük gemiydi” der ve konuyu kapatır. |
| 1715 | Harrow berat alır. Rooke gemiye konur. Batıklara gidilir. |
| 1716 | 29 Nisan. Geri çağırma mektubu gelir, 41. sayfa yazılır. Kasım. Harrow düşer. |

**Kim neyi biliyor (oyun başında)**

| Sır | Bilen | Sezen |
|---|---|---|
| 41. sayfa: mektubu gördün, yazmadın | Sen, Harrow, Rooke | Kimse |
| Tarrant'ın adını Mercer verdi | Yalnız Mercer | Baptiste, Mercer'ın bir ölüyü sakladığını. Shaw yalnız aynı gemide olduklarını bilir |
| Shaw sağır oluyor | Shaw, Baptiste | Yaşlı topçular |
| Baptiste'in belgesi sahte | Baptiste, ablası, Rooke | Kimse |
| Omurga eki çürük | Cole, Harrow | Mercer, tulumba sayısından |
| Rooke Evin adamı | Rooke, Harrow, Penhallow Evi | Mercer, belli belirsiz |

Harrow üç sırrı bilir. Bu yüzden dönüşü tehlikelidir. 41. sayfayı başlangıçta söylediysen Rooke'un elinde sana karşı bir şey kalmaz ve “Söylemedi, bekliyor” bilgisi o andan sonra kullanılmaz.

## 3. Elias Mercer, serdümen

`crew.mercer` · 47 yaşında · Bristol, İngiltere · 1714'ten beri gemide

**Herkesin payını sayar, kendi borcunu söylemez.**

|  |  |
|---|---|
| Değerleri | Adalet ve Denizcilik |
| Etkilediği grup | Güverteciler |
| Geçmişi | On bir yıl HMS Thornbury'de porsun yardımcısıydı. 1713 baharında gemi üç yıldır maaş ödememişti. Mercer tayfaya dilekçe yazdırdı. Adları çember biçiminde imzaladılar ki ilk imzayı kim attı belli olmasın. Aynı yıl elinde bozduramadığı bir maaş senediyle karaya bırakıldı. 1714'te Good Intent'e yazıldı. |
| Ne istiyor | Kimsenin tek başına bedel ödemediği bir gemi. Somut olarak: Will Tarrant'ın Bristol'daki dul eşi Anne'e 60 sekizlik göndermek. |
| Neden korkuyor | Bir gün yine birinin ona “kim başlattı?” diye sorması. |
| Sırrı | 1713'te bir subay ona “kim başlattı?” diye sordu. Mercer, Will Tarrant'ın adını verdi. Dilekçeyi yazan Mercer'dı. Tarrant kırbaçlandı ve yaraları iltihaplanıp öldü. |
| Çelişkisi | Açık hesap ister, kendi hesabı kapalıdır. |
| Asla yapmaz | Bir tayfanın adını bir daha asla bir subaya vermez. Ortak sandığı tek başına açmaz. Oyları saymadan oylama başlatmaz. |

**Güvenini ne kazandırır, ne kaybettirir**

| Kazandırır | Kaybettirir |
|---|---|
| Bölüşmeyi yazıldığı gibi yaparsan. Övmez. Çetelesine bir çentik atar. `fact.divided_by_book` | Deftere girmeyen bir kesen olduğu ortaya çıkarsa. Bağırmaz. Sana “siz” demeyi sürdürür, o kadar. `fact.concealment_exposed` |
| Kendi payından tayfanın önüne koyarsan. `fact.waived_half_share` | Parayı gerekenden uzun süre kasada tutarsan. `fact.accounts_withheld` |
| Verdiğin sözü günü dolmadan tutarsan. `fact.promise_kept` | Bir Maddeyi herkesin gözü önünde çiğnersen. `fact.article_breached_grave` |
| Maddeye uymak pahalıya geldiğinde yine uyarsan. `fact.articles_upheld_at_cost` | Tayfa aç kalırsa. Sebebini sormaz, gününü sorar. `fact.hunger` |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | Seni seçimde o önerdi. Yanılırsa bunun da adını kendisi koyacak. |
| Shaw | Cesaretini sever, hesabına güvenmez. Shaw ilk gün sormuştu: “Thornbury'de Will Tarrant'ı tanır mıydın?” Mercer “büyük gemiydi” dedi. |
| Baptiste | Ona saygısı korkuya yakındır. Baptiste ölenlerin adını yazar; Mercer bir ad bilir ki listede yoktur. |
| Cole | Konuşmadan anlaşırlar. Cole tulumbayı kaç kişinin çektiğini söylemezse Mercer sorar. |
| Rooke | Çetele ile defter her ay karşılaştırılır. Şimdiye kadar hep tuttu. Mercer'ı rahatsız eden de bu. |
| Harrow | Harrow'a iki yıl sayı verdi. Son altı ay sayıların nereye gittiğini sormadı. |

**Sesi.** Kaptana “siz” der ve “Kaptan” diye seslenir.

- Kısa cümle. Önce sayı, sonra söz.
- “Ben” demekten kaçınır, “tayfa” der. “Ben” dediği an bir şey itiraf ediyordur.
- Benzetmesi halattan ve ağırlıktan gelir.
- Tehdit etmez. Ne olacağını bildirir.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Adil bölüşmeden sonra | Kırk altı kişi, herkesinki yazıldığı kadar. Tuttu. | Forty-six hands, and every share as written. It came out. |
| Kaptan bir haberi saklarken | Tayfa bir şey biliyor Kaptan. Ne olduğunu bilmiyor. Bu daha kötü. | The hands know something, Captain. They don't know what. That's worse. |
| Dilekçe getirirken | İmzalar çember. İlkini aramayın. | It's signed in a ring. Don't go looking for the first one. |
| Erzak azalırken | Üç günlük ekmek var. Dört gün dersem yalan olur, iki dersem kavga çıkar. | There's bread for three days. If I say four I'm lying. If I say two there'll be a fight. |
| Sırrını söylerken | Dilekçeyi ben yazdım. Başkasının adını verdim. Şimdi siz de biliyorsunuz. | I wrote it. I gave them somebody else's name. Now you know too. |

**Çizer için.** Uzun, ince, hafif öne eğik. Omuzları bir direk gibi düz. Solmuş mavi denizci ceketi, kısa kesilmiş gri saç, boynunda porsun düdüğü. Düdüğü hiç çalmaz. Düğümlü çetele ipi. Her düğüm bir kişinin payı. Vurgu rengi `#476377`. İfadeler: sayarken, bekleyen, hayal kırıklığı, dudak ince, utanç, göz yerde, nadir gülümseme. Kaçınılacak: Bilge dede tipi. Kırk yedi yaşında, hâlâ güçlü.

### Yayı: Çember İmza

*Başkasına yükletmediği bir bedeli kendi adına ödeyebilir mi?*

| Adım | En erken | Sahne | Ne olur | Kaptanın seçimi |
|---|---|---|---|---|
| 1 | 1. sefer | `scene.mercer_open_book` | Mercer her bölüşmenin direğin dibinde yüksek sesle okunmasını ister. Harrow bunu yasaklamıştı. | Söz ver, yalnız Rooke'la oku, ya da reddet. |
| 2 | 2. sefer | `scene.mercer_name_given` | Mercer sana Anne Tarrant adına bir kese emanet etmek ister. Nedenini sorarsan anlatır. | Sırrı tut, Shaw'a söylemesini iste, ya da sormadan keseyi al. |
| 3 | 4. sefer | `scene.mercer_circle` | Tayfa bir konuda çember imza hazırlar ve Mercer'ın imzasını bekler. Bu kez kâğıdın tepesinde boş bir yer var. | Onu ilk imzayı atmaya ve gerçeği söylemeye çağır, ya da çemberde kalmasına izin ver. |

| Sonuç | Koşul | Ne olur | Son ekrandaki satırı |
|---|---|---|---|
| **İlk İmza**<br>`flag.arc_mercer_told` | 3. adımda ilk yol ve Mercer'ın güveni en az 1, hiç para saklamamış olmak | Mercer adını kâğıdın tepesine yazar ve Will Tarrant'ı tayfanın önünde anlatır. Shaw bir hafta onunla konuşmaz. Sonra bir akşam yanına oturur. | Mercer Bristol'a gitti. Anne Tarrant kapıyı açtı, parayı aldı, onu içeri çağırmadı. Mercer bunun doğru olduğunu düşünüyor. |
| **Çemberde Kaldı**<br>`flag.arc_mercer_hid` | Öteki her durum | Mercer çembere imza atar, ortalarda bir yere. Çeteleyi tutmaya devam eder ama artık yüksek sesle saymaz. | Mercer başka bir gemiye yazıldı. Orada da çeteleyi o tutuyor. Bristol'a giden bir kese yok. |

Ölürse: Mercer öldü. Eşyasının arasında Anne Tarrant'a yazılmış dokuz mektup vardı. Hiçbiri gönderilmemişti.

Öne çıkmadıysa kısa sonu: güven yüksekse “Mercer seninle iskeleye kadar yürüdü. Sayacak bir şey aradı, bulamadı.” Orta ise “Mercer payını aldı, saydı, başıyla selam verdi.” Düşükse “Mercer payını iki kere saydı. İkincisinde sana bakarak.”

## 4. Gideon Shaw, baş topçu

`crew.shaw` · 36 yaşında · Wapping, Londra · 1709'den beri gemide

**Kaptan olmak istiyor ve acelesi var. Acelesinin sebebini söylemiyor.**

|  |  |
|---|---|
| Değerleri | Cesaret ve Talih |
| Etkilediği grup | Topçular |
| Geçmişi | Savaş boyunca beratlı gemilerde topçuluk yaptı. 1709'da Good Intent denize indiğinde ilk topu o ateşledi. Dostu Will Tarrant 1711'de Port Royal'da, yasak olmasına rağmen, zorla kraliyet donanmasına alındı. Harrow ona üç kere “bir sonraki gemi senin” dedi. Üçünde de gemi satıldı. |
| Ne istiyor | Kendi gemisi, kendi sesiyle verdiği emir. Duyabildiği sürece. |
| Neden korkuyor | Karada, başkasının parasını ödediği bir yatakta ölmek. |
| Sırrı | Sol kulağı tamamen sağır, sağ kulağı da gidiyor. Duymayan adama kimse gemi vermez. Bunu yalnızca Baptiste biliyor. |
| Çelişkisi | Herkesi tehlikeye çağırır, kendi topçusunu tehlikeye atmaz. |
| Asla yapmaz | Topçusunu geride bırakmaz. Teslim olmuş bir adama ateş etmez. Arkandan konuşmaz, karşında söyler. |

**Güvenini ne kazandırır, ne kaybettirir**

| Kazandırır | Kaybettirir |
|---|---|
| Büyük bir gemiye gider ve alırsan. `fact.hard_prize_taken` | Gemi sağlamken kaçarsan. `fact.retreat_early` |
| Kraliyet gemisinden kaçmaz ve kazanırsan. `fact.hunter_beaten` | Kolay bir avı göz göre göre bırakırsan. `fact.prey_let_go` |
| Gemi su alırken bayrağı indirmezsen ve hâlâ yüzüyorsanız. `fact.fought_on_and_lived` | Bayrağı indirirsen. Topçularının yüzüne bakar, sonra sana. `fact.surrendered_first` |
| Bölüşmede herkesin eli dolarsa. `fact.fat_division` | Bir sefer pay dağıtmadan biterse. `fact.no_division` |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | Seçimde karşına çıktı ve az farkla kaybetti. Kin tutmuyor. Bekliyor. |
| Mercer | “Kasanın bekçisi” der ona. Yine de barutu Mercer'ın saydığı gün rahat uyur. Tarrant'la aynı gemide olduğunu bilir, bir şey bildiğini bilmez. |
| Baptiste | Sırrını bilen tek adam. Bu yüzden hem borçlu hem öfkeli. |
| Cole | Daha ağır top ister, Cole hayır der. Yedi yıldır aynı konuşma. |
| Rooke | Kâtibe güvenmez ama getirdiği haberi sever. Zengin bir geminin adı kimden gelirse gelsin zengindir. |
| Harrow | Harrow'u affetmedi. Aldattığı için değil, üçünde de elini sıktığı için. |

**Sesi.** Kaptana “sen” der ve adıyla seslenir ({captain_name}).

- Yüksek sesle ve gülerek konuşur. Sesini ayarlayamaz; bunun sebebi sonradan anlaşılır.
- Soruyu yanlış anlarsa şakaya çevirir. Yazar bunu ipucu olarak kullanır.
- Benzetmesi ateşten, demirden ve kumardan gelir.
- Övgüsü kısa, suçlaması yüzünedir.

| Durum | Türkçe | İngilizce |
|---|---|---|
| İlk karşılaşmada | Oyu sen aldın, gemi senin. Topların sahibi benim. Karıştırmayalım. | You got the votes, so the ship is yours. The guns are mine. Let's not mix them up. |
| Av görüldüğünde | Bak şuna. Bayrağını bile ütülemiş. Gidip soralım, kim ütülemiş. | Look at her. She's even pressed her flag. Let's go and ask who does her laundry. |
| Erken çekilmeden sonra | Gemi sağlam, toplar soğuk. Söyle bana, neyi kurtardık? | The ship's whole and the guns are cold. So tell me, what did we save? |
| Duymadığı bir sorudan sonra | Güzel. Neyse sorduğun, cevabı evet. | Fine by me. Whatever you asked, the answer's yes. |
| Sırrı öğrenildiğinde | Çanı duyuyorum. Rüzgârı duyuyorum. Senin sesini duymuyorum, {captain_name}. Üç aydır dudağına bakıyorum. | I can hear the bell. I can hear the wind. I can't hear you, {captain_name}. I've been watching your mouth for three months. |

**Çizer için.** Geniş omuz, geriye atılmış baş, sağ yanını sana döner. Kolları kesilmiş kırmızı yelek, barut lekeli beyaz gömlek, belinde kısa fitil çubuğu. Sol yanağında barut benekleri. Elinde hep bir şey çevirir: zar, tapa, bozuk para. Vurgu rengi `#B54A3D`. İfadeler: sırıtan, duymayan, gülümseyerek bakan, öfke, çene önde, top başında tam dikkat, yalnızken yorgun. Kaçınılacak: Aptal kabadayı. Zekidir, planlıdır, sevilir.

### Yayı: Sağ Taraf

*Gücünü kaybetmekte olan biri, elindekini paylaşmayı kabul eder mi?*

| Adım | En erken | Sahne | Ne olur | Kaptanın seçimi |
|---|---|---|---|---|
| 1 | 1. sefer | `scene.shaw_will_tarrant` | Shaw bir gece topun üstünde oturup Will Tarrant'ı anlatır: “Biri adını verdi. Kim, bilmiyorum. Bulursam ne yapacağımı biliyorum.” | Aramasına yardım sözü ver, unutmasını iste, ya da dinle ve bir şey söyleme. |
| 2 | 2. sefer | `scene.shaw_missed_order` | Talimde “dur” emri verildi, Shaw'un topu yine ateşledi. Bir topçunun eli yandı. Shaw güldü, kimse gülmedi. | Yalnızken sor, tayfanın önünde sor, ya da suçu fitile at. |
| 3 | 4. sefer | `scene.shaw_two_voices` | Shaw yanına gelir: ya ona açıkça emir ortaklığı verirsin, ya da duyabildiği son oylamada karşına çıkar. | Emirlerini el işaretiyle tekrar eden bir ortak yap, ya da reddet ve oylamayı bekle. |

| Sonuç | Koşul | Ne olur | Son ekrandaki satırı |
|---|---|---|---|
| **İki Ses**<br>`flag.arc_shaw_stands` | 3. adımda ilk yol ve Shaw'un güveni en az 1, Cesaret en az 0 | Shaw sağırlığını topçularına kendisi söyler. Topların başında emirler artık el işaretiyle verilir ve gemi bir daha yanlış ateş açmaz. | Shaw Petit-Goâve rıhtımında genç topçulara işaret öğretiyor. Yaşlılar onu düzeltiyor. |
| **Karşı Aday**<br>`flag.arc_shaw_rival` | Öteki her durum | Shaw bunu saklamaz. Direğin dibinde durur ve kaptanlığı istediğini söyler. Sebebini soran olmaz, o da söylemez. | Shaw bir kış daha denizde kaldı. Sonra bir sabah çanı duymadı. Bunu kimseye söylemedi, vardiyasına yetişti. |

“Cerrahın Susuşu”nda sağırlığı herkesin önünde ortaya çıktıysa iki sonucun da ikinci hâli okunur (`text_if_shaw_deafness_known`): topçular zaten görmüştür.

Ölürse: Shaw öldü. Topçular o gün hiç bağırmadı. Her emir elle verildi.

Öne çıkmadıysa kısa sonu: güven yüksekse “Shaw adını bağırdı, iskelenin öbür ucundan. Herkes dönüp baktı.” Orta ise “Shaw kesesini havaya attı, tuttu, gitti.” Düşükse “Shaw elini uzatmadı. “Harrow da sıkardı” dedi.”

## 5. Isaac Baptiste, cerrah

`crew.baptiste` · 41 yaşında · Petit-Goâve, Saint-Domingue · 1712'den beri gemide

**Ölenlerin listesini tutar ve listeyi kimin uzattığını yazar.**

|  |  |
|---|---|
| Değerleri | Adalet; Cesaret ters (boşa can harcanınca düşer) |
| Etkilediği grup | Yok |
| Geçmişi | Annesi özgür bir ebeydi, babası La Rochelle'li bir gemi cerrahı. Özgür doğdu. Babasının yanında, sonra La Rochelle hastanesinde yetişti. Fransız beratlı gemilerinde çalıştı. 1708'de İngilizlere esir düştü ve bir daha bir Fransız gemisine dönmedi. 1712'den beri Good Intent'te. |
| Ne istiyor | On iki yataklı bir ev, kapısında kendi adı. Kapı içeriden kilitlenecek. |
| Neden korkuyor | Bir limanda birinin kâğıdına bakıp başını kaldırmaması. |
| Sırrı | Taşıdığı özgürlük belgesi sahte. Gerçeği 1708'de yandı. Belgenin söylediği her şey doğru, belge doğru değil. |
| Çelişkisi | Kaptandan doğruyu ister, ölmekte olan adama yalan söyler. |
| Asla yapmaz | Kimin yarası olduğuna bakarak sıra vermez. Bir bedene fiyat biçmez. Bir hastasının sırrını, sorulsa da söylemez; hasta başkasını tehlikeye atıyorsa bunu önce hastaya söyler. |

**Güvenini ne kazandırır, ne kaybettirir**

| Kazandırır | Kaybettirir |
|---|---|
| Yaralının parasını ilk limanda, eksiksiz ödersen. `fact.wounded_paid` | Adamlar karşılığında hiçbir şey alınmayan bir dövüşte ölürse. `fact.wasted_lives` |
| Can kurtarmak için geri çekilirsen. `fact.retreat_saved_ship` | Yaralıyı parası için bekletirsen. `fact.wounded_unpaid` |
| Esirleri sağ ve aç olmadan salarsan. `fact.captives_released` | Esir dövülür, aç bırakılır ya da kıyıya atılırsa. `fact.captives_misused` |
| Kendi payını ortaya koyarsan. `fact.waived_half_share` | Batan gemide dövüşmeyi seçersen. Kazanmış olman onu ilgilendirmez. `fact.fought_on_and_lived` |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | Henüz karar vermedi. Harrow'a da ilk yıl bir şey dememişti. |
| Mercer | Mercer'ın saydığı şeyi sever, saymadığı şeyi merak eder. |
| Shaw | Kulağını üç kere muayene etti. Üçünde de aynı şeyi söyledi. Bir daha sorarsa dördüncüyü de söyleyecek. |
| Cole | Birbirlerine alet ödünç verirler. Testere iki işe de yarar; bu şakayı yalnız ikisi yapar. |
| Rooke | Rooke bir kere kâğıdına baktı ve gereğinden uzun baktı. Baptiste o günden beri bekliyor. |
| Harrow | Listesinde Harrow'un adının yanında on yedi ad var. |

**Sesi.** Kaptana “siz” der, “Kaptan” der. Kızınca unvanı bırakır, yalnız “siz” der.

- Cümlesi tam ve özenlidir. Soru sorar, cevabı bekler.
- İnce ve kuru bir mizahı vardır. Kötü haberde şaka yapmaz.
- İnsandan adıyla söz eder. “Yaralı” demez, “Tobias Finch” der.
- Aksanı yazıyla taklit edilmez. Fransızca sözcük yalnız ablasıyla konuşurken geçer.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Rampadan önce | Bana sayı vermeyin Kaptan. Ad verin. Kimleri gönderiyorsunuz? | Don't give me a number, Captain. Give me names. Whom are you sending? |
| Sessiz bir akşam | Bugün kimseyi dikmedim. Bunu deftere yazın, güzel bir gündü. | I sewed up nobody today. Put that in the log. It was a good day. |
| Yaralı parası gecikince | Finch'in bacağı bekleyemedi. Parası neden bekliyor? | Finch's leg couldn't wait. Why should his money? |
| Kâğıdı sorulduğunda | Kâğıt sahte. Ben değilim. | The paper is false. I am not. |
| Boşa giden bir dövüşten sonra | Dört kişi. Hepsine iyileşeceksin dedim. Şimdi siz bana ne diyeceksiniz? | Four of them. I told each one he would get well. What are you going to tell me? |

**Çizer için.** Dik duruş, dar omuz, uzun parmaklar. Ellerini önünde temiz tutar. Koyu tenli, şakakları kırlaşmış bir adam. Kahverengi önlük altında iyi dikilmiş siyah yelek. Burna takılan sapsız yuvarlak gözlük, köprüsü telle onarılmış. Küçük, meşin kaplı defter: liste. Vurgu rengi `#A07A2C`. İfadeler: dinleyen, kuru gülümseme, ameliyatta, yüzü boş, soğuk öfke, kâğıdı uzatırken. Kaçınılacak: Egzotik büyücü ya da mağdur figürü. O gemideki en iyi eğitimli kişidir ve bunu bilir.

### Yayı: On İki Yatak

*Saydığı ölülerin karşısına bir şey koyabilecek mi?*

| Adım | En erken | Sahne | Ne olur | Kaptanın seçimi |
|---|---|---|---|---|
| 1 | 1. sefer | `scene.baptiste_list` | Baptiste listeyi gösterir. Harrow'un sütununda on yedi ad var. Yanında senin sütunun duruyor. Tek isteği var: rampadan önce haber verilsin. | Söz ver, elinden geleni yapacağını söyle, ya da sütunu kapatmasını emret. |
| 2 | 2. sefer | `scene.baptiste_paper` | Port Royal'da ya da Charles Town'da bir memur Baptiste'in kâğıdını ışığa tutar. Petit-Goâve'de oynanmaz; orada özgür doğdu ve herkes onu tanır. Rooke bir adım öne çıkar ve durur; bir şey biliyordur. | Kendi adını kefil yaz, memuru parayla oyala, ya da Rooke'tan daha iyi bir kâğıt iste. |
| 3 | 4. sefer | `scene.baptiste_door` | Marguerite mektup yazmıştır: Petit-Goâve'de satılık bir ev var, on iki yatak alır. Baptiste para istemez. Fiyatı söyler ve susar. | Ortak kasadan pay ayırmayı öner, kendi payından ver, ya da şimdi olmaz de. |

| Sonuç | Koşul | Ne olur | Son ekrandaki satırı |
|---|---|---|---|
| **İçeriden Kilitli Kapı**<br>`flag.arc_baptiste_door` | 3. adımda ilk yol ve Baptiste'in güveni en az 1, boşa adam harcamamış olmak | Ev alınır. İlk hasta Good Intent'ten bir güvertecidir. Baptiste o gün listeye yeni bir sütun açar: yaşayanlar. | Kapıda “I. Baptiste, Cerrah” yazıyor. On iki yatağın on biri dolu. Biri hep boş duruyor, neden diye sorulmuyor. |
| **Liste Okundu**<br>`flag.arc_baptiste_list` | Öteki her durum | Baptiste listeyi direğin dibinde okur. Yalnız adları ve emri vereni. Yorum yapmaz. Okuması bitince alet çantasını toplar. | Baptiste listeyi sana bıraktı. Son sayfada boş satırlar var. |

Ölürse: Baptiste öldü. Listeye onun adını Cole yazdı. Yanındaki sütunu boş bıraktı.

Öne çıkmadıysa kısa sonu: güven yüksekse “Baptiste elini verdi. Eli titremiyordu.” Orta ise “Baptiste sana bir merhem kavanozu bıraktı ve nasıl kullanılacağını iki kere anlattı.” Düşükse “Baptiste vedalaşmadı. Yaralılarla vedalaştı.”

## 6. Ansel Cole, marangoz

`crew.cole` · 55 yaşında · Port Royal, Jamaika · 1709'den beri gemide

**Gemiyi o yaptı. Nerede kırılacağını da biliyor.**

|  |  |
|---|---|
| Değerleri | Denizcilik |
| Etkilediği grup | Zanaatkârlar |
| Geçmişi | Port Royal'da gemi ustasıydı. 7 Haziran 1692'de kasabanın yarısı denize kaydı. Karısı Marian ve atölyesi o yarıdaydı. On yedi yıl sonra Penhallow Evi için Good Intent'i yaptı. Gemi suya indiği gün Cole da bindi ve bir daha inmedi. |
| Ne istiyor | Geminin savaşta değil, yaşlılıktan, bir kumsalda ölmesi. Kendisinden sonra. |
| Neden korkuyor | Kara. Karanın durduğuna inanmıyor. |
| Sırrı | Omurganın eki çürük. 1709'da Penhallow Evi kuru meşeyi pahalı buldu, Cole yaş keresteyle ek yaptı ve sağlamdır diye imza attı. Tayfanın “Dul” dediği sızıntı oradan gelir. |
| Çelişkisi | Tahta yalan söylemez der. Yedi yıldır tahta adına yalan söylüyor. |
| Asla yapmaz | Gemiyi terk eden ilk kişi olmaz. Çalışmayan bir şeye “tamam” demez, bir kere dedi. Karada uyumaz. |

**Güvenini ne kazandırır, ne kaybettirir**

| Kazandırır | Kaybettirir |
|---|---|
| Limanda para varken önce gemiyi onarırsan. `fact.ship_made_whole` | Gövdesi yaralı gemiyle limandan çıkarsan. `fact.sailed_broken` |
| Fırtınada gemiyi dinler ve zorlamazsan. `fact.storm_mastered` | Uyarıya rağmen kötü havaya girersen. `fact.poor_seamanship` |
| Kraliyet gemisini topla değil, yelkenle geride bırakırsan. `fact.hunter_evaded` | Dövüşün ortasında barut biterse. Hazırlıksız demektir. `fact.powder_ran_dry` |
| Gemi yaralıyken dövüşü bırakırsan. `fact.retreat_saved_ship` | Gemiyi iki kere yabancı ellere bırakırsan. `fact.surrendered_again` |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | Dört yıldır rotayı sen çiziyordun, yolu hiç şaşırmadın. Bu onun için bir referanstır. |
| Mercer | Mercer sayıyı sorar, Cole sayıyı söyler. Yalnız tulumba sayısında duraklar. |
| Shaw | Her top ateşinde ayağının altındaki tahtayı dinler. Shaw'a kızgın değil. Ondan korkuyor. |
| Baptiste | Baptiste onu karada muayene etmek ister. Cole gülümser ve gemide kalır. |
| Rooke | Kâtibin çantasında geminin tapusu var. Cole o çantayı bir çivi kutusuna bakar gibi izler. |
| Harrow | Harrow sızıntıyı biliyordu ve parayı başka yere harcadı. Cole ona kızamıyor, çünkü sebebini de biliyordu. |

**Sesi.** Kaptana “sen” der. Geminin adını kullanmaz, “kız” der.

- Yavaş konuşur, cümlenin ortasında durur ve bir yeri tıklatır.
- İnsanları tahta gibi tarif eder: yaş, kuru, budaklı, çatlak.
- “Bilmiyorum” demez, “dinlemem lazım” der.
- Yalan söylerken uzun konuşur.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Gemiyi tanıtırken | Şuraya elini koy. Hissettin mi? Uyuyor. Uyandırma. | Put your hand there. Feel that? She's asleep. Leave her be. |
| Ağır top istendiğinde | Bu kız dört librelik için yapıldı. Altılık koyarsan ilk salvoda sana küser, ikincide açılır. | She was built for four-pounders. Put sixes in her and she'll sulk at the first broadside and open at the second. |
| Limanda karaya çağrılınca | Siz gidin. Benim burada kalmam lazım. Birinin kalması lazım. | You go. I'd best stay with her. Somebody had best. |
| Sızıntı sorulduğunda, yalan söylerken | Dul mu? Her geminin bir dulu olur, tahta terler, mevsimdendir, kuzey rüzgârı da çekti, merak etme sen. | The Widow? Every ship has one. Timber sweats, it's the season, and we've had all that north wind on her. Nothing to trouble you. |
| İtiraf ederken | Ek yaş ağaçtan. Ben yaptım. Sağlam diye imzaladım. | The scarf's green wood. I cut it. I signed for it. |

**Çizer için.** Kısa, kambur, büyük elli. Hep bir yere dokunuyor. Talaş rengi önlük, kulağının arkasında kurşun kalem, sol başparmağında tırnak yok. Çıplak ayak. Tahta tokmak. Vurmak için değil, dinlemek için. Vurgu rengi `#7C563A`. İfadeler: kulağı tahtada, dinleyen, çocuksu sevinç, kaçamak, fazla konuşan, karaya bakan, donuk, yas. Kaçınılacak: Bunak ihtiyar. Elli beş yaşında, keskin ve becerikli.

### Yayı: Dul

*Sevdiği şeyi, kusurunu söyleyerek kurtarabilir mi?*

| Adım | En erken | Sahne | Ne olur | Kaptanın seçimi |
|---|---|---|---|---|
| 1 | 1. sefer | `scene.cole_widow_weeps` | Dul her zamankinden çok ağlıyor. Cole iki gün sakin su ister ama sebebini anlatırken fazla konuşur. | İki günü ver, tulumbaya adam ekle, ya da “yeterince kuru” de. |
| 2 | 2. sefer | `scene.cole_bad_scarf` | Cole seni ambara indirir, lambayı omurgaya tutar ve 1709'da ne imzaladığını söyler. | Aranızda tut, tayfaya söyle, ya da ona bunu kendisinin söylemesi için süre ver. |
| 3 | 4. sefer | `scene.cole_new_bone` | Omurga eki değişebilir: temiz kumsal, kuru meşe, bir seferlik para. Ya da birkaç cıvata ve dua. | Parayı ver ve gemiyi yatır, ya da cıvatalarla devam et. |

| Sonuç | Koşul | Ne olur | Son ekrandaki satırı |
|---|---|---|---|
| **Tulumbasız Gece**<br>`flag.arc_cole_mended` | 3. adımda ilk yol ve Cole'un güveni en az 0, kasa en az 24 | Eski ek sökülür. Cole çürük parçayı atmaz, kendi sandığına koyar. O gece tulumba susar ve kimse uyuyamaz, çünkü sese alışmışlardır. | Cole artık karada uyuyor. Yatağını kendi yaptı, o çürük eki de başucuna koydu. |
| **Cıvatalar**<br>`flag.arc_cole_unmended` | Öteki her durum | Cole cıvataları çakar ve tayfaya artık gerçeği söyler: “Bizi taşır. Ne kadar, bilmiyorum.” Bilmiyorum dediğini ilk kez duyarlar. | Cole tulumbanın kolunu söküp yanında götürdü. Geminin sağlam olmadığını artık soran herkese söylüyor. |

Çürük eki 2. adımda tayfaya gösterdiysen “Cıvatalar” sonucunun ikinci hâli okunur (`text_if_scarf_shown`), çünkü gerçeği o gün öğrenmişlerdir.

Ölürse: Cole öldü. Tokmağını ırgatın başına astılar. O gün gemi her gıcırdadığında dönüp tokmağa baktılar.

Öne çıkmadıysa kısa sonu: güven yüksekse “Cole sana bir takoz verdi. “Kapı çarparsa” dedi.” Orta ise “Cole güverteye iki kere vurdu. Vedalaşmak buydu.” Düşükse “Cole sana bakmadı. Küpeştedeki yeni çiziğe baktı.”

## 7. Thomas Rooke, kâtip

`crew.rooke` · 27 yaşında · Cheapside, Londra · 1715'ten beri gemide

**Deftere hiç yalan yazmadı. Bir ikinci defter olduğunu da hiç söylemedi.**

|  |  |
|---|---|
| Değerleri | Talih |
| Etkilediği grup | Yok |
| Geçmişi | Babası borçtan Fleet hapishanesinde öldü. Rooke 1711'de Port Royal'a, Penhallow Evi'ne kâtip olarak geldi. Dört yıl boyunca şeker, barut ve insan satışlarının senetlerini temize çekti. 1715'te Harrow'un hesabını tutmak için gemiye konuldu. |
| Ne istiyor | Vazgeçilmez olmak. Rakamla: 300 sekizlik ve kapısında kendi adı yazan bir masa. |
| Neden korkuyor | Borçlu bir adam olarak ölmek. Babasının ayakkabıları gardiyana kalmıştı. |
| Sırrı | Penhallow Evi'nin adamı. Harrow'un hesabının bir kopyasını her limandan Eve gönderiyordu. Seçimden sonra bir mektup daha yazdı. Göndermedi, yırtmadı da. |
| Çelişkisi | Rakamlara karşı dürüst, insanlara karşı değil. |
| Asla yapmaz | Deftere yanlış rakam yazmaz. Sessizliğinin fiyatını gizlemez. Bir daha bir insanın satış senedini yazmaz; bunu söylediğinde sesi değişir. |

**Güvenini ne kazandırır, ne kaybettirir**

| Kazandırır | Kaybettirir |
|---|---|
| Yazmaya değer bir rakam getirirsen. `fact.hard_prize_taken` | Sayfa boş kalırsa. `fact.no_division` |
| Bölüşmenin toplamı onu bile şaşırtırsa. `fact.fat_division` | Kazanılmış para bir bayrakla birlikte gidereyse. `fact.surrendered_first` |
| Her sefer deftere bir satır eklenirse. `fact.prize_taken` | Barut yakılır, karşılığında bir şey yazılmazsa. `fact.powder_wasted` |
| Ona verdiğin sözü tutarsan. Yazılı olmasa da. `fact.promise_kept` | Son büyük avı geri çevirirsen. Doğru olduğunu bilir, yine de içi yanar. `fact.temptation_refused` |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | 41. sayfadaki satırı senin yazdığını biliyor. Söylemedi. Bildiğini bilmeni bekliyor. |
| Mercer | Çetelesiyle defteri karşılaştıran adamdan hoşlanır. İlk defa biri onun işini kontrol edecek kadar ciddiye alıyor. |
| Shaw | Ona zengin gemilerin adını verir. Karşılığında topçular onu tekmelemez. |
| Baptiste | Kâğıdın sahte olduğunu ilk bakışta anladı. Bir yıldır susuyor. Bunun iyilik mi, yatırım mı olduğunu kendisi de bilmiyor. |
| Cole | Geminin tapusundaki imzayı tanır: “A. Cole, sağlamdır.” |
| Harrow | Harrow'u okuyordu, satır satır. Düşeceğini herkesten önce rakamlardan gördü ve kimseye söylemedi. |

**Sesi.** Kaptana “siz” der. “Efendim” demez, bunu fark ettirmek ister.

- Düzgün ve hafif alaycı. Cümlesinin sonunda bir şart bırakır.
- Soruya cevap vermez, sorunun fiyatını söyler.
- Rakam verirken gözünü kaçırmaz, insandan söz ederken kaçırır.
- Tehdidi her zaman bir ihtimal gibi kurar.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Hesap sorulduğunda | Yalan yok. Eksik var mı diye sormadınız. | There's nothing false in it. You didn't ask whether there's anything missing. |
| Saklanan keseden sonra | On dört. Yazmadım. Yazmadığımı da bir yere yazdım. | Fourteen. I didn't enter it. I have made a note that I didn't. |
| Zengin bir geminin haberini verirken | Şeker, indigo ve sigortası yüksek bir kaptan. Dövüşmez. Dövüşürse de sigortası var. | Sugar, indigo, and a master who is well insured. He won't fight. If he does, he's covered. |
| Harrow sorulduğunda | İyi bir kaptandı. Son on sayfaya kadar. | A good captain. Up to the last ten pages. |
| Sessizliği bozulurken | İki yüz on iki senet yazdım. İçinde şeker olmayanları hatırlıyorum. | I copied two hundred and twelve bills of sale. I remember the ones that weren't sugar. |

**Çizer için.** İnce, yan duran, çantasını gövdesiyle koruyan genç bir adam. Gemiye fazla iyi bir gri ceket, dirsekleri parlamış. Sağ manşeti mürekkepli. Ayakkabıları her zaman temiz. Kilitli yassı evrak çantası. İçinde iki defter. Vurgu rengi `#47525A`. İfadeler: hesaplayan, ince alay, yakalanmış, donuk, gerçek heyecan, büyük bir rakamda, utanç. Kaçınılacak: Sinsi kötü adam. Kimsenin fark etmediği yalnız bir genç.

### Yayı: İki Defter

*Bildiğini satacak mı, söyleyecek mi?*

| Adım | En erken | Sahne | Ne olur | Kaptanın seçimi |
|---|---|---|---|---|
| 1 | 1. sefer | `scene.rooke_neat_copy` | Rooke'un masasında aynı sayfanın iki kopyası var. “Rutubet” der. Kamara kurudur. | Kopyayı iste, kopyanın sende durmasını öner, ya da görmemiş gibi yap. |
| 2 | 2. sefer | `scene.rooke_unsent_letter` | Penhallow Evi'ne yazılmış, mühürlenmemiş mektup bulunur. İçinde geminin yeri, kasanın toplamı ve senin adın var. | Yak, geri ver ve kararı ona bırak, ya da Eve yanlış bir mektup yazdır. |
| 3 | 4. sefer | `scene.rooke_ash_or_ink` | Rooke iki defteri masaya koyar. Biri Evin, biri tayfanın. İkisinde de 41. sayfanın notu var. İkisi aynı gemide kalamaz. Ne yapacağını sana soruyor. | Tayfanın önünde ikisini de okut, senin sayfanla birlikte. Ya da ikisini de sessizce yaktır. |

| Sonuç | Koşul | Ne olur | Son ekrandaki satırı |
|---|---|---|---|
| **Yüksek Sesle**<br>`flag.arc_rooke_read` | 3. adımda ilk yol ve Rooke'un güveni en az 1 | Rooke iki defteri direğin dibinde okur. 41. sayfaya gelince durur ve sana bakar. Sen başını sallarsın, o da okur. | Rooke'un küçük bir masası var. Okuma bilmeyenlerin mektuplarını yazıyor. Kopyasını saklamıyor. |
| **Kopya Satıldı**<br>`flag.arc_rooke_sold` | Öteki her durum | Rooke bir limanda bir saatliğine iner ve hafiflemiş bir çantayla döner. Kime sattığını söylemez. Rakamı söyler. | Rooke üç yüz sekizliğine kavuştu. Masasının üstünde adı yazıyor. Kapıyı kilitliyor. |

Ölürse: Rooke öldü. Çantasını Mercer açtı. Sessizce okudu, sonra tayfayı topladı.

Öne çıkmadıysa kısa sonu: güven yüksekse “Rooke sana defterin son sayfasını verdi. Boştu. “Sizin için ayırdım” dedi.” Orta ise “Rooke hesabı kapattı, kalemi sildi, kapağı örttü.” Düşükse “Rooke gülümsedi. Çantası her zamankinden ağır görünüyordu.”

## 8. Josiah Harrow, eski kaptan

45 yaşında · Plymouth · 1711'den beri gemide

**Kötü bir adam değildi. Bir haberi bir gün geç söyledi, sonra bir gün daha.**

|  |  |
|---|---|
| Geçmişi | Savaşta iyi bir beratlı kaptandı. 1710'da kendi gemisi Constancy'yi bir resifte kaybetti; dokuz adamı sakat kaldı. 1711'de borçla Good Intent'in kaptanlığını aldı. 1715'te validen berat çıkardı ve Florida batıklarına gitti. Beratın süresi altı aydı; tayfaya uzatıldığını söyledi. 29 Nisan 1716'da beratın geri çağrıldığını bildiren mektubu aldı ve sandığına kilitledi. |
| Ne istiyor | Borçlu olarak değil, kaptan olarak hatırlanmak. |
| Neden korkuyor | Kamara kapısının dışındaki ayak sesleri. |
| Sırrı | Borcun yarısı içki ya da kumar değil. Constancy'de sakat kalan dokuz adama altı yıldır para gönderiyordu. Bunu kimseye söylemedi, çünkü söylemesi için kasadan aldığını da söylemesi gerekirdi. |
| Çelişkisi | Sakatlarına sadık kaldı, sağlamlarını soydu. |
| Asla yapmaz | Yalvarmaz. Constancy'nin adını kendisi açmaz. Seni aptal yerine koymaz; seni o yetiştirdi. |

**Ötekilere bakışı**

| Kime | Nasıl bakar |
|---|---|
| Sen | Sana yıldızla mevki bulmayı o öğretti. Yerine geçmene şaşırmadı. Bu kadar çabuk olmasına şaşırdı. |
| Mercer | “Dürüst adam. Dürüst adamlar geç konuşur.” |
| Shaw | Ona üç kere söz verdi. Üçünde de tutacağına inanıyordu. |
| Baptiste | Listeyi biliyordu. Bir kere istedi, sayfayı çevirdi, geri verdi. |
| Cole | Dul'un sebebini bilen ilk kişiydi. Sustular, ikisi de. |
| Rooke | Evin casusu olduğunu ilk haftadan biliyordu. Doğru rakam yazdığı için kaldırmadı. |

**Sesi.** Kaptana “sen” der, adıyla seslenir. “Evlat” demez; bu klişe yasaktır.

- Sakin, eğitimli, yorgun. Özür dilemez, açıklar.
- Haklı olduğu bir şey mutlaka vardır.
- Uyarısı tehdit değil, tecrübedir.
- Savunması uzar, sonra yarıda kalır.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Düşerken | Kamarayı al. Kapı içeriden iyi kapanmaz. Bunu bilmen lazım. | Take the cabin. The door doesn't shut properly from the inside. You ought to know that. |
| Mektup sorulduğunda | Bir gün geç söyleyecektim. Sonra o bir gün uzadı. | I was going to tell them a day late. Then it became a longer day. |
| Ortaksa, uyarırken | İlk saklama hep iyi bir sebeple olur. İkincisinin sebebi ilkidir. | The first thing you hide, you hide for a good reason. The reason for the second is the first. |
| Constancy anıldığında | Dokuz adam. Birinin adı Pell. Çocuğu var. Konuyu değiştirelim. | Nine men. One of them is called Pell. He has a child. Let's talk about something else. |
| Vedada | İyi kaptansın. Ben de iyiydim. | You're a good captain. So was I. |

**Çizer için.** Dik, geniş, elleri arkada. Kamaradan çıkınca küçülür. Köken sahnelerinde bakımlı lacivert ceket, bir düğmesi eksik. Lacivert ceketi yalnızca o giyer ve yalnızca köken sahnelerinde. Düştüğü andan sonra ceket kamarada asılıdır; kimse giymez, indirmez. Harrow dönüşünde düz gri bir ceketle görünür. Ellerinde yüzük izi, yüzük yok. Aşınmış pirinç bir kumpas. Kaptan bunu miras alır. Vurgu rengi `#1B2A50`. İfadeler: sakin otorite, yakalanmış, gurur, yorgun kabul; dönüşü için beşinci olarak karada, sakin, düz gri ceketle. Kaçınılacak: Kükreyen zalim. Oyuncu onu biraz sevmelidir.

Harrow'un güven sayısı yoktur. Dört işi ve dönüşü [Dünya ve hikâye, bölüm 7.2 ve 7.3](01-dunya-ve-hikaye.md) içindedir.

## 9. Kaptan: sen

`captain.player` · 1712'den beri gemide

**Defteri sen tutuyordun. “Kayda değer bir şey yok” cümlesini sen yazdın.**

|  |  |
|---|---|
| Değişmeyen geçmiş | Dört yıl Harrow'un seyir yardımcısıydın. Rotayı çizer, defteri tutardın. 29 Nisan 1716'da kıyıdan bir sandal geldi, Harrow bir mektup aldı, okudu ve kilitledi. Sana baktı. O günün satırına “Sandal geldi. Kayda değer bir şey yok” yazdın. Defterin 41. sayfası. |
| Ne istiyor | Oyuncunun seçtiği hırs belirler. Değişmeyen kısmı: Harrow gibi bitmemek. |
| Neden korkuyor | Bir gün birinin 41. sayfayı açması. |
| Sırrı | 41. sayfa. Rooke biliyor. Söylemek ya da söylememek tur boyunca oyuncunun elinde. |
| Çelişkisi | Bir suskunluğun üstüne kurulmuş bir güven. |
| Oyunun asla yapmayacağı | Oyun, kaptan adına duygu, pişmanlık ya da siyasi görüş yazmaz. Oyuncunun seçmediği bir zalimliği ona yaptırmaz. |

Oyuncu seçer: ad, İngilizce metin için zamir, portre, geçmiş (`background.*`) ve hırs. Beş kişinin kaptana bakışı kendi kayıtlarındaki `captain.player` satırındadır. Kaptanın onlara bakışı yazılmaz; onu oyuncu bilir.

**Sesi.** Seçenek metni kaptanın ağzından, birinci ya da ikinci tekil kişi ve kısa.

- Türkçede en çok 10, İngilizcede 16 sözcük. Niyet açık olsun, sonuç rakamı altta dursun.
- Yalnız espri olsun diye seçenek yazılmaz. Kaptanın mizahı oyuncunundur.
- İngilizcede kaptan için “he” ya da “she” yazılmaz; `{captain.they}`, `{captain.them}`, `{captain.their}` kullanılır.

| Durum | Türkçe | İngilizce |
|---|---|---|
| Adil bölüşme | Yazıldığı gibi böl. Benimki en son. | Divide it as written. Mine comes last. |
| Söz vermek | Altı vardiya içinde. Söz. | Within six Watches. You have my word. |
| Saklamak | Bu kese ağırlığından az görünüyor. Öyle kalsın. | This purse looks lighter than it is. Leave it that way. |
| Geri çekilmek | Yelken açın. Bu gemiyi bugün gömmüyorum. | Make sail. I'm not burying this ship today. |
| 41. sayfayı söylemek | O gün bir mektup geldi. Gördüm. Yazmadım. | A letter came that day. I saw it, and I left it out. |

**Çizer için.** Altı hazır gövde, ortak omuz çizgisi. Koltuğunun altında seyir defteri. Kendi sade ceketi. Harrow'un lacivert ceketi kamarada asılı kalır ve hiç giyilmez. Harrow'un kumpası, 41. sayfası köşesinden kıvrılmış defter. Vurgu rengi `#CFC6AE`. Kaçınılacak: Kahraman pozu. Portre dinleyen bir insanın yüzüdür.

**Altı gövde.** Oyuncu portre olarak bunlardan birini seçer. İlk dilimde ilk ikisi çizilir. Altısının da ceketi sade, omuz çizgisi aynı, yüzü dinleyen bir insanın yüzüdür.

| Kimlik | Çizilen kişi | Yaş | Ten rampası | Saç | Yapı | Tek ayrıntı |
|---|---|---:|---|---|---|---|
| `body_a` | kadın | 34 | `skin_brown` | siyah, sıkı örgü, ensede toplu | ince, geniş omuzlu | sol kaşında eski bir yara izi |
| `body_b` | erkek | 41 | `skin_weathered` | kısa, kırlaşmış | tıknaz, boynu kalın | eskiden kırılmış burun |
| `body_c` | erkek | 29 | `skin_deep` | çok kısa, siyah | uzun, ince | boynunda düğümlü keten mendil |
| `body_d` | kadın | 45 | `skin_weathered` | kızıl, şakakları ağarmış, gevşek topuz | sağlam yapılı, kısa boylu | burnunda ve yanaklarında çil |
| `body_e` | erkek | 37 | `skin_olive` | siyah, dalgalı; kısa sakal | orta boylu, geniş göğüslü | çenesinde sakalı bölen ince bir iz |
| `body_f` | kadın | 27 | `skin_deep` | ince örgüler, bir bezle geriye bağlı | orta boylu, dik duruşlu | sağ yanağında bir ben |

- Ten ayrı bir seçim değildir; her gövdenin teni sabittir.
- Ad, zamir ve gövde birbirinden bağımsız seçilir. Hiçbiri bir sayıyı, bir kartı ya da kimsenin sözünü değiştirmez.
- Yara izi, çil ve kırık burun kişiyi tanıtır, geçmişini anlatmaz. Göz bandı, küpe ve kanca çizilmez.
- Altı gövde öneridir; sahibin onayını bekler.

## 10. Çarpışmalar

Her turda iki kişi öne çıkar ve o ikisi bir kere çarpışır. On olası çiftin onunun da kendi sahnesi vardır.

|  | Shaw | Baptiste | Cole | Rooke |
|---|---|---|---|---|
| Mercer | Tarrant'ın Adı | Cetvelde Olmayan Yara | Tulumba Nöbeti | Açık Kitap |
| Shaw |  | Cerrahın Susuşu | Geri Tepme | Vaat Edilen Talih |
| Baptiste |  |  | Kızak mı, Kapı mı | Kâğıt ve El Yazısı |
| Cole |  |  |  | Kimin Gemisi |

Çarpışma sahnesi en erken 3. seferde, iki kişinin de ikinci adımı bittikten sonra gelir. Her sahnede en az iki, en çok üç seçenek olur. Üçü de bir şeye mal olur; herkesi memnun eden seçenek yazılmaz.

**Çarpışma üçüncü adımı değiştirebilir.** “Tarrant'ın Adı”nda gerçek söylenirse Mercer'ın üçüncü adımı yalnız ilk imza üzerinedir. “Cerrahın Susuşu”nda Shaw herkesin önünde sınanırsa üçüncü adımı, sağırlığı topçularınca bilinen bir adamla başlar. “Kızak mı, Kapı mı”da seçilmeyen işin üçüncü adımı oynanmaz ve o yay ikinci sonucuyla kapanır.

### Tarrant'ın Adı

`scene.clash_tarrants_name` · Mercer ve Shaw

- **Kıvılcım:** Shaw, Mercer'ın sandığında Anne Tarrant'a yazılmış bir mektup görür.
- **İki taraf:** Mercer söylemeye hazır değildir. Shaw topçularıyla kapıdadır.
- **Geri alınamayan:** Gerçek söylenirse Shaw'un güveni sana kayar, Mercer'ınki azalır. Saklarsan Shaw bir gün öğrenir ve ikinize birden kızar.

### Kâğıt ve El Yazısı

`scene.clash_paper_and_hand` · Baptiste ve Rooke

- **Kıvılcım:** Baptiste bir satış senedinde Rooke'un el yazısını tanır. Rooke da Baptiste'in kâğıdının sahte olduğunu biliyordur.
- **İki taraf:** İkisi de ötekini tek cümleyle bitirebilir. İkisi de bunu bilerek susar.
- **Geri alınamayan:** Rooke'a yeni ve kusursuz bir kâğıt yazdırırsan Baptiste onun eline muhtaç kalır. Yazdırmazsan Baptiste büyük limanlarda karaya çıkamaz.

### Geri Tepme

`scene.clash_recoil` · Shaw ve Cole

- **Kıvılcım:** Shaw altı librelik iki top bulmuştur. Cole “kız kaldırmaz” der ama neden kaldırmayacağını söylemez.
- **İki taraf:** Shaw korkaklık duyar, Cole korkusunu söyleyemez.
- **Geri alınamayan:** Toplar gelirse omurga eki zorlanır. Gelmezse Shaw topçularına “kaptan marangozu dinledi” der.

### Cerrahın Susuşu

`scene.clash_surgeons_silence` · Baptiste ve Shaw

- **Kıvılcım:** Shaw gece kendi sandalınıza ateş eder. Sandalda Baptiste vardır ve sebebi bilir. Hasta sırrı olduğu için söylemez, yalnız Shaw'un geceleri toplardan uzak tutulmasını ister.
- **İki taraf:** Shaw sebebi sorulmasın diye toplarını savunur. Baptiste sebebi söylemez, listesinde ayırdığı altı boş satırı gösterir.
- **Geri alınamayan:** Herkesin önünde sınarsan Shaw'un sırrı açılır, tayfa da Baptiste'e derdini açmaz olur. Topları elinden alırsan Shaw bunu unutmaz. Zaman verirsen onun yerine sen söz vermiş olursun.
- **Yazar için:** Shaw'un ikinci adımı “neden duymadın?” diye sorar. Bu sahne aynı soruyu sormaz. Sorusu şudur: sebebini söylemeyen bir adamın sözüyle baş topçundan toplarını alır mısın?

### Açık Kitap

`scene.clash_open_book` · Mercer ve Rooke

- **Kıvılcım:** Çetele ile defter ilk kez tutmaz. Fark küçüktür. Mercer herkesin önünde sayım ister.
- **İki taraf:** Rooke farkın kimden geldiğini bilir. Belki senden, belki kendisinden.
- **Geri alınamayan:** Sayım yapılırsa saklanan ne varsa çıkar. Yapılmazsa Mercer bundan sonra her bölüşmeyi kendi sayar.

### Kızak mı, Kapı mı

`scene.clash_slip_or_door` · Cole ve Baptiste

- **Kıvılcım:** Kasada tek bir iş için para var: omurga ya da ev.
- **İki taraf:** İkisi de haklıdır ve ikisi de ötekine “önce seninki” der. İkisi de bunu istemez.
- **Geri alınamayan:** Seçilmeyen iş bu turda bir daha açılmaz.

### Cetvelde Olmayan Yara

`scene.clash_wound_not_listed` · Mercer ve Baptiste

- **Kıvılcım:** Bir güverteci geceleri uyuyamaz, elleri tutmaz olmuştur. Yarası yok. Maddelerde karşılığı da yok.
- **İki taraf:** Mercer kural ister, yoksa yarın herkes ister. Baptiste bugün bu adam için ister.
- **Geri alınamayan:** Ödersen kural esner ve Mercer bunu çetelesine yazar. Ödemezsen Baptiste adamın adını listeye, yaşayan ilk ad olarak yazar.

### Tulumba Nöbeti

`scene.clash_pump_watch` · Mercer ve Cole

- **Kıvılcım:** Cole tulumbaya çift nöbet ister. Mercer sebebini sorar. Cole uzun konuşur.
- **İki taraf:** Mercer kimseyi bilmediği bir sebep için çalıştırmaz. Cole sebebi söylerse 1709'daki imzası konuşulur.
- **Geri alınamayan:** Sebebi sen açıklarsan Cole sana bir daha sır vermez. Susarsan güverteciler yorgun ve küskün olur.

### Vaat Edilen Talih

`scene.clash_promised_fortune` · Shaw ve Rooke

- **Kıvılcım:** Rooke, Shaw'a zengin bir geminin evrakını gösterir. Yanında bir kraliyet gemisi olduğunu sana söyler, ona söylemez.
- **İki taraf:** Bu bir kavga değil, tehlikeli bir ittifaktır. İkisi birden evet derse gemi oraya gider.
- **Geri alınamayan:** Shaw'a refakati söylersen Rooke bir daha sana önce gelmez. Söylemezsen bunu yalnız ikiniz bilirsiniz.

### Kimin Gemisi

`scene.clash_whose_ship` · Cole ve Rooke

- **Kıvılcım:** Penhallow Evi geminin yarısını tapuyla ister. Tapu Rooke'tadır. Altında Cole'un imzası vardır.
- **İki taraf:** Rooke kâğıdı satabilir. Cole kâğıdı yakmak ister ve bunu yapabilecek kadar ateşe yakındır.
- **Geri alınamayan:** Kâğıt yanarsa Ev borcu mahkemeye değil, devriyeye taşır. Satılırsa Cole geminin satıldığını düşünür.

## 11. Yaylar nasıl ilerler

1. Birinci öne çıkan kişiyi başlangıç şablonu belirler: `flag.arc_lead_<ad>`.
2. İkincisi 2. seferi bitiren limanda seçilir: güveni başlangıç değerinden en çok uzaklaşan yaşayan kişi. Eşitlikte sıra Mercer, Shaw, Baptiste, Cole, Rooke. Bir önceki turda öne çıkan kişi ancak başka kimsenin güveni en az 1 değişmediyse seçilir.
3. Bir adım bitince sonraki adım `schedule` etkisiyle sıraya konur. Sıradaki iş atlanamaz. Baptiste öne çıkıyorsa ve ikinci adımı bekliyorsa sefer önerilerinden en az biri Port Royal'da ya da Charles Town'da biter; bu adım yalnız orada oynanır (`voyage.json` `route_generation`).
4. İki öne çıkan kişinin üçüncü adımı, aralarındaki çarpışma oynanana ya da düşene kadar bekler; sırası gelmiş olsa bile. İyi yolun koşulları seçimden önce ekranda görünür. Koşul tutmuyorsa seçenek kilitli ve sebebi yazılı durur; hikâye bayrağına ya da birinin görev başında olmasına bağlı seçenek ise hiç görünmez.
5. İyi yol seçilmezse ya da koşul yoksa ikinci sonuç yaşanır. İkinci sonuç ceza değildir, başka bir hayattır.
6. Yayın sonuç metni (`characters.json` `outcomes[].text`) üçüncü adımın cevabından hemen sonra okunur.
7. Konuşan ya da sahnede bulunması gereken kişi ölü veya ağır yaralıysa sahne oynanmaz. Orada olmayan kişiye yazılmış güven etkisi hiçbir şey yapmaz. Bir kişinin nasıl yaralandığı ve öldüğü `politics.json` `named_crew_state` içindedir.
8. Bayrak gemisi değişirse Cole'un oynanmamış adımları oynanmaz; kısa kapanışı okunur. Yayı başlamış ama bitmemişken gemi değiştirilemez.
9. İki sonuç da siyasi sayıları kendi başına değiştirmez. Etkiler sahnenin seçeneklerindedir ve bir seçimde en çok 2 puandır. Shaw'un isteğini reddeden seçenek ayrıca “Yeni kaptan isteği” derdini açar (`grievance.unfit_captain`, şiddet 3); sözünü ettiği oylama bu dertten doğar.

**Bedeli olan iki yay.** Baptiste'in evi için kasadan 20 sekizlik ya da kendi payından 12 sekizlik istenir. Cole'un omurgası için kasadan 24 sekizlik, yani karina ve yenileme bedeli istenir. İkisi aynı turda öne çıkarsa “Kızak mı, Kapı mı” çarpışması yalnız birine izin verir. Bu rakamlar ilk tahmindir, simülasyondan geçmedi.

## 12. Yazar ve çizer için kontrol listesi

- [ ] Kişi bu sahnede kendi istediği bir şeyin peşinde mi, yoksa yalnız bilgi mi veriyor?
- [ ] Sözleri ad silinince de kime ait olduğu belli mi?
- [ ] Hitap doğru mu? Mercer, Baptiste, Rooke “siz”; Shaw, Cole, Harrow “sen”.
- [ ] Bilmediği bir şeyi söylüyor mu? Bölüm 2'deki tabloya bak.
- [ ] “Asla yapmaz” satırını çiğniyor mu?
- [ ] Etki, değer verdiği sütunla uyuşuyor mu?
- [ ] Shaw soruyu soldan mı duydu? O zaman yanlış anlamalı.
- [ ] Baptiste adıyla mı konuştu, “yaralı” mı dedi?
- [ ] Portrede “kaçınılacak” satırındaki tip var mı?
