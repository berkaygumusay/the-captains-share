# Savaş: kurallar, kartlar ve düşmanlar

**Durum:** İlk oynanabilir dilim için kodlamaya hazır. Sayılar `[T]`, yani denge ayarıdır; insanlarla henüz denenmedi.
**Bağlı olduğu belgeler:** [Omurga](00-omurga.md) bölüm 4, [savaş kural kitabı](../design/combat-rulebook.md).
**Veri:** `prototypes/foundation/combat/` altında `cards.json`, `enemies.json`, `conditions.json`, `outcomes.json`.
**Ölçüm aracı:** `tools/foundation/combat_sim.py`.

Tur sırası, görünürlük, maliyet ödeme, sonuç sırası ve teslim teklifinin ömrü kural kitabındaki gibidir. Bu belge o kuralları doldurur ve genişlettiği yerleri tek tek yazar (bölüm 9). Çelişki olursa `[P]` kuralında kural kitabı, sayıda buradaki veri dosyası geçerlidir; istisna sahibin 27 Aralık 2026 kararlarıdır (DEC-COMBAT-038, 039, 041), orada bu belge geçerlidir. DEC-COMBAT-043 ve 044 sahibin onayını bekler.

## 1. Bir savaş neye benzer

Oyuncu her tur üç Komuta ve beş kartla şu soruya cevap verir: **ganimeti mi kovalıyorum, gemiyi mi kurtarıyorum?**

- Ganimet dört yoldan gelir: rampa, topla yıldırma, gözdağı veya bunların karışımı. Gemiyi batırmak neredeyse hiç para etmez.
- Karşındaki gemi ya **senden kaçar** ya da **senin peşindedir**. Kaçanda sorun yetişmek, kovalayanda sorun kurtulmaktır.
- Düşmanın o turki niyeti tam görünür. Sürpriz yoktur; zaman baskısı vardır.
- Kaçmak en az iki tur ister. Geç kalan kaçamaz.
- 8. turda hava kararmaya başlar. Hiçbir savaş 11. turu geçmez.
- Son çare teslim olmaktır. Gemiyi kurtarır, kaptanlığı yakar.

## 2. Sayılar ve eşikler

### 2.1 Oyuncu gemisi

Gövde 30, Arma 18, Tayfa 48, Hazırlık 10, Barut 12. Her tur 3 Komuta, el 5 kart. Savaşa geminin o anki değerleriyle girilir. Üst sınır bu tam değerlerdir; tek istisna Tayfadır.

**Tayfanın üst sınırı savaşa giren sayıdır.** Baptiste’in Masası bu savaşta kaybedilen adamı geri getirir, gemiye yeni adam eklemez. Kaynağı `conditions.json` içindeki `prize_crew_rule` cümlesidir.

### 2.2 Değer ne işe yarar

| Değer | Eşik | Ne olur |
|---|---|---|
| Hazırlık | 3 veya altı | O tur Komuta 3 yerine 2 |
| Arma | 6 veya altı | O tur kartlardan en çok 1 Kaçış |
| Arma | 0 | O tur kartlardan Kaçış yok |
| Tayfa | 24 veya altı | O tur rampa kartı oynanamaz |
| Tayfa | 12 veya altı | El 5 yerine 4 |
| Düşman arması | yarı veya altı | Düşman o tur en çok 1 Kaçış kazanır; Arma 0 ise hiç |
| Düşman tayfası | yarı veya altı | Niyetlerindeki her gövde ve tayfa hasarı 2 azalır |
| Düşman gövdesi | yarı veya altı | Direnç kaybı 1 yerine 2 (bölüm 3) |

"Rampa kartı", `assault` etiketi taşıyan karttır: Rampala ve Zapt Et, Küpeşteden Öteye, Mercer’ın İlk Dalgası.

Oyuncu eşikleri ve düşman arması eşiği 2. adımda bir kez okunur ve bütün tur sabit kalır. Tur ortasında düşen Tayfa o turun kartlarını yasaklamaz. Düşman tayfası eşiği ise her hasar satırı işlenirken okunur; o tur tayfasını yarıya indirirsen aynı tur işe yarar.

### 2.3 Kaçış

Kaçmak 4 Kaçış ister. Bir turda kartlardan en çok 2 kazanılır; düşman da niyetlerinden en çok 2 kazanır. Yelken Ayarla hem Kaçış verir hem yaklaştırır: gemi hız kazanır, yönü sonraki emir belirler.

### 2.4 Hava kararıyor

8. turdan başlayarak her turun 2. adımında iki taraf da 1 Kaçış kazanır. Bu puan 2.2'deki arma sınırlarına, 2.3'teki tur sınırına ve kenetlenmeye takılmaz. Karanlıkta kimsenin Kaçışı düşürülemez. Bu iki kural birlikte savaşın en geç 11. turda bitmesini garanti eder. İki taraf aynı anda 4'e ulaşırsa kural kitabındaki sıra gereği sonuç oyuncunun kaçışıdır.

4. puan hava kararmasından gelse bile o tur oynanır. Oyuncunun son bir hamlesi vardır; o turda gemiyi ele geçirirse ganimet onundur.

### 2.5 Adımların tam sırası

2. adımda sıra şudur: hava kararması (öncelik 10), oyuncu ve düşman eşikleri (20–41), yangın gibi yazılmış durumlar (50 ve sonrası). Yangın bu yüzden o turun eşiklerini değiştirmez.

Düşmanın bir hasar satırı şöyle hesaplanır: yazılı değer → düşman tayfası yarı veya altındaysa −2 → Siper gibi önleme havuzu → kalan işlenir. Senin gövde hasarın şöyle: yazılı değer → Toplar Nişanlı varsa +5 → işlenir → Direnç düşer.

## 3. Direnç ve teslim

### 3.1 Düşman ne zaman bayrak indirir

- Senin bir kartının, düşman gövdesine veya tayfasına en az 1 hasar işleyen **her satırı** Direnci 1 düşürür. Hasar işlendikten sonra düşman gövdesi yarı veya altındaysa 2 düşürür. Arma hasarı Direnci etkilemez.
- Gözdağı kartları Direnci doğrudan düşürür.
- Direnç düşmanın eşiğine inince ve takip mesafesinde değilseniz **Teslim Talebi** kabul edilir. Talep o turun bütün emridir, kart oynanmaz; kabul edilince düşmanın niyeti de iptal olur.
- Tüccar Snovu eşiğe inince kendisi teklif eder. Diğerlerinden senin istemen gerekir.
- Hiçbir düşman Direnci düşmeden teslim olmaz.

Arayüz talep düğmesini her zaman gösterir ve sonucunu baştan söyler: "Kabul eder" veya "Reddeder: Direnç 7, gereken 3".

### 3.2 Sen teslim olursan

Teslim olmak her planlama adımında mümkündür ve gemiyi kurtarır. Kendin bayrak indirsen de düşmanın çağrısını kabul etsen de bedel aynıdır: **taşınan ganimet ve yük gider, borç +20, Barutun yarısı gider.** Sayıların sahibi `economy.json` içindeki `surrender_terms` bölümüdür. İlk üçünü savaşın teslim şartı, Barutu savaş sonrası işler; hiçbiri iki kez uygulanmaz. Ambarda duran takılmamış donanım yükle gider, takılı parça kalır.

Teslim emri de turun bütün emridir, yanına kart konmaz. Tur onaylanana kadar geri alınabilir; geri alınca yeniden kart dizilebilir.

Düşmanın çağrısı Gövden zayıflayınca bir kez gelir. O tur sana ateş etmez; bu yüzden çağrı aynı zamanda bir nefes turudur. Siyasi sonuç da her yolda aynıdır (bölüm 7).

### 3.3 Rampanın bedeli

Başarılı rampa, düşmanın o anki tayfasının altıda biri kadar (yukarı yuvarlanır) kendi tayfana mal olur. Küpeşteden Öteye kartında bu oran dörtte birdir. Bu kayıp önlenemez; Siper onu azaltmaz. Rampadan önce düşman tayfasını kırmak bu yüzden hem güvenliktir hem tasarruf.

### 3.4 Tayfa kaybı yaralıya dönüşür

Savaş, kaç kişi kaybedildiğini bildirir ve gemiye kalan tayfayı yazar. Bu kaybın kaçının hafif yaralı, tedavilik, iş göremez veya kalıcı kayıp (savaşta ölü sayılır) olduğunu, kimin ne zaman döndüğünü ve tazminatı `economy.json` içindeki `injury_compensation` listesi belirler. Savaş burada ayrı bir oran tutmaz.

### 3.5 Beş kişiden biri vurulabilir

Bir tam savaş 18 veya daha çok Tayfaya mal olursa Mercer, Shaw, Baptiste, Cole ve Rooke'tan biri vurulur. Zar yoktur: savaşta zabit kartı son çözülen kişi, zabit kartı oynanmadıysa savaşın bittiği mesafede görevli olan kişi (borda Mercer, ateş Shaw, takip Cole). Savaş ekranı, kayıp 9'a ulaşınca ya da açıklanan niyet eşiği aşırabiliyorsa bu kişinin adını ve eşiği yazar. Sonuçlar ve sayılar `politics.json` `named_crew_state` içindedir, anlatımı `04` Bölüm 4.6'dadır. Kovalamaca tam savaşa dönmedikçe kimseyi vurmaz.

Ganimetle giden tayfa savaşta yoktur: savaşın Tayfası, gemideki tayfadır (`04` Bölüm 2.7).

## 4. Kartlar

36 kart tanımı var: 10 başlangıç, 5 rampa, 6 top, 5 gözdağı, 4 kaçış, 1 onarım, 5 zabit. Her kartın tek bir geliştirilmiş hali vardır. "Savaşta bir kez kullanılır" yazan kart oynanınca o savaşta bir daha gelmez, sonraki temasta desteye döner.

Tablolardaki kısaltmalar: **takip** `chase`, **ateş** `gun`, **borda** `alongside`. Evreler tur sırasıdır: **Yelken** 7. adımda, **Ateş ve emir** 8. adımda, **Rampa ve onarım** 9. adımda işler. Aynı evredeki kartlar oyuncunun dizdiği sırayla çözülür.

### 4.1 Başlangıç destesi (13 kart)

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Rotayı Koru** / Hold Course<br>`card.hold_course` | 1 | 0 | Yelken | takip, ateş | Takip mesafesindeyken: Kaçış +1. Bu tur düşman mesafeyi zorla değiştiremez. | Takip mesafesindeyken: Kaçış +1. Konum +1. Bu tur düşman mesafeyi zorla değiştiremez. |
| **Rampala ve Zapt Et** / Board and Seize<br>`card.board_and_seize` | 2 | 0 | Rampa ve onarım | borda | Konum en az +2 ve düşman arması yarı veya altında olmalı. Gemiyi ele geçir. Düşman tayfasının altıda biri kadar (yukarı yuvarlanır) kendi tayfandan kayıp ver. Mercer görevdeyse bunu hanesine yazar. Tutmazsa: Hazırlık −2. | Konum en az +2 ve düşman arması yarı veya altında olmalı. Gemiyi ele geçir. Düşman tayfasının altıda biri kadar (yukarı yuvarlanır) kendi tayfandan kayıp ver. Mercer görevdeyse bunu hanesine yazar. Tutmazsa: Hazırlık −2. Oynanana kadar elde kalır. |
| **Yelken Ayarla** / Trim Sails ×2<br>`card.trim_sails` | 1 | 0 | Yelken | hepsi | Konum +1. Takip mesafesinden başladıysan Kaçış +1. Sonra bir kademe yaklaş. | Konum +2. Takip mesafesinden başladıysan Kaçış +1. Sonra bir kademe yaklaş. |
| **Tramola** / Come About<br>`card.come_about` | 1 | 0 | Yelken | hepsi | Konum +2. Hazırlık −1. | Konum +3. |
| **Gülle Ateşi** / Fire Round ×2<br>`card.fire_round` | 1 | 1 | Ateş ve emir | ateş, borda | Düşman gövdesine 4, armasına 4 hasar. Ganimet −2. | Düşman gövdesine 5, armasına 5 hasar. Ganimet −1. |
| **Zincirli Gülle** / Chain Shot<br>`card.chain_shot` | 1 | 1 | Ateş ve emir | ateş | Düşman armasına 4 hasar. Konum +1. | Düşman armasına 7 hasar. Konum +1. |
| **Siper Al** / Brace ×2<br>`card.brace` | 1 | 0 | Rampa ve onarım | hepsi | Bu tur gövdene veya tayfana gelecek ilk 4 hasarı önle. | Bu tur gövdene veya tayfana gelecek ilk 6 hasarı önle. |
| **Tayfayı Topla** / Rally Hands<br>`card.rally_hands` | 1 | 0 | Ateş ve emir | hepsi | Hazırlık +3. Mercer görevdeyse bunu hanesine yazar. | Hazırlık +5. Mercer görevdeyse bunu hanesine yazar. |
| **Eğreti Arma** / Jury Rig<br>`card.jury_rig` | 1 | 0 | Rampa ve onarım | hepsi | Kendi armana +4. Güvertedeki yangını söndür. Hazırlık −1. | Kendi armana +6. Güvertedeki yangını söndür. |
| **Teması Kes** / Break Off<br>`card.break_off` | 1 | 0 | Yelken | hepsi | Mesafeyi bir kademe aç. Kaçış +1. Konum 0 veya üstündeyse Kaçış +1 daha. | Mesafeyi bir kademe aç. Kaçış +2. |

Eski on kart adı korundu. Değişen sayılar: Siper Al 3 yerine 4 önler; Teması Kes artık bordadan da oynanır ve mesafe açar; Rotayı Koru kaçış ve kilit etkisini birlikte verir; Eğreti Arma yangını da söndürür. Yelken Ayarla ile Rampala ve Zapt Et'in kilitli koşulları aynen durur.

### 4.2 Rampa kartları

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Borda Kancaları** / Grappling Hooks<br>`card.grappling_hooks` | 1 | 0 | Yelken | borda | Konum +2. İki gemi 2 tur kenetlenir: kimse mesafe açamaz, Kaçış kazanamaz. | Konum +3. İki gemi 2 tur kenetlenir: kimse mesafe açamaz, Kaçış kazanamaz. |
| **Tüfek Yaylımı** / Musket Volley<br>`card.musket_volley` | 1 | 0 | Ateş ve emir | ateş, borda | Düşman tayfasına 5 hasar. | Düşman tayfasına 7 hasar. |
| **El Humbaraları** / Grenadoes<br>`card.grenadoes` | 1 | 1 | Ateş ve emir | borda | Düşman tayfasına 9 hasar. Konum +1. Ganimet −1. | Düşman tayfasına 11 hasar. Konum +1. |
| **Küpeşteden Öteye** / Over the Rail<br>`card.over_the_rail` | 2 | 0 | Rampa ve onarım | borda | Düşman tayfası yarı veya altında olmalı. Konum ve arma aranmaz. Gemiyi ele geçir. Düşman tayfasının dörtte biri kadar (yukarı yuvarlanır) kendi tayfandan kayıp ver. Tutmazsa: Hazırlık −2. Savaşta bir kez kullanılır. | Düşman tayfası yarı veya altında olmalı. Konum ve arma aranmaz. Gemiyi ele geçir. Düşman tayfasının altıda biri kadar (yukarı yuvarlanır) kendi tayfandan kayıp ver. Tutmazsa: Hazırlık −2. Savaşta bir kez kullanılır. |
| **Pala Talimi** / Cutlass Drill<br>`card.cutlass_drill` | 1 | 0 | Ateş ve emir | hepsi | Hazırlık +1. 2 tur içindeki ilk rampanda 4 daha az tayfa kaybedersin. | Hazırlık +2. 3 tur içindeki ilk rampanda 4 daha az tayfa kaybedersin. |

### 4.3 Top kartları

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Tam Borda Ateşi** / Full Broadside<br>`card.full_broadside` | 2 | 2 | Ateş ve emir | ateş | Düşman gövdesine 8, tayfasına 4 hasar. Ganimet −2. | Düşman gövdesine 10, tayfasına 5 hasar. Ganimet −2. |
| **Baştan Kıça Ateş** / Raking Fire<br>`card.raking_fire` | 2 | 1 | Ateş ve emir | ateş | Konum en az +2 olmalı. Düşman gövdesine 5, tayfasına 6 hasar. Direnç −1. Tutmazsa: gövdeye 3 hasar. | Konum en az +1 olmalı. Düşman gövdesine 6, tayfasına 7 hasar. Direnç −1. Tutmazsa: gövdeye 3 hasar. |
| **Misket Ateşi** / Grapeshot<br>`card.grapeshot` | 1 | 1 | Ateş ve emir | ateş, borda | Düşman tayfasına 7 hasar. | Düşman tayfasına 9 hasar. |
| **Su Kesimine Atış** / Waterline Shot<br>`card.waterline_shot` | 1 | 1 | Ateş ve emir | ateş, borda | Düşman gövdesine 6 hasar. Ganimet −1. | Düşman gövdesine 8 hasar. Ganimet −1. |
| **Baş Topları** / Bow Chasers<br>`card.bow_chasers` | 1 | 1 | Ateş ve emir | takip, ateş | Düşman gövdesine 2, armasına 3 hasar. Takip mesafesinden de atılır. | Düşman gövdesine 3, armasına 4 hasar. Takip mesafesinden de atılır. |
| **Topları Nişanla** / Lay the Guns<br>`card.lay_the_guns` | 1 | 0 | Ateş ve emir | hepsi | Hazırlık +1. 2 tur içinde düşman gövdesine vereceğin ilk hasar 5 artar. | Hazırlık +2. 3 tur içinde düşman gövdesine vereceğin ilk hasar 5 artar. |

### 4.4 Gözdağı kartları

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Uyarı Atışı** / Warning Shot<br>`card.warning_shot` | 1 | 1 | Ateş ve emir | takip, ateş | Direnç −1. Takip mesafesindeyken Direnç −1 daha. Gemiye zarar vermez. | Direnç −2. Takip mesafesindeyken Direnç −1 daha. Gemiye zarar vermez. |
| **Kara Bayrağı Çek** / Raise the Black Flag<br>`card.raise_black_flag` | 1 | 0 | Ateş ve emir | hepsi | Direnç −2. Panikle yük atarlar: Ganimet −2. Tayfa bunu görür: Cesaret kaydı. Savaşta bir kez kullanılır. | Direnç −4. Panikle yük atarlar: Ganimet −2. Tayfa bunu görür: Cesaret kaydı. Savaşta bir kez kullanılır. |
| **Güverteyi Ayağa Kaldır** / Vapouring on Deck<br>`card.vapouring` | 1 | 0 | Ateş ve emir | ateş, borda | Direnç −1. Düşman tayfası senden kalabalık değilse Direnç −1 daha. Ganimet −1. | Direnç −1. Düşman tayfası senden kalabalık değilse Direnç −2 daha. Ganimet −1. |
| **Aman Sözü** / Promise Quarter<br>`card.promise_quarter` | 1 | 0 | Ateş ve emir | ateş, borda | Direnç −1. Düşman gövdesi yarı veya altındaysa Direnç −2 daha. Söz verilmiş olur: gemiyi batırırsan sözün bozulur. | Direnç −2. Düşman gövdesi yarı veya altındaysa Direnç −2 daha. Söz verilmiş olur: gemiyi batırırsan sözün bozulur. |
| **Sahte Bayrak** / False Colours<br>`card.false_colours` | 1 | 0 | Yelken | takip | Bir kademe yaklaş. Konum +2. Direnç −1. Savaşta bir kez kullanılır. | Bir kademe yaklaş. Konum +3. Direnç −2. Savaşta bir kez kullanılır. |

Uyarı Atışı en çok savaş başlamadan önce, takip mesafesinde korkutur. Yakında top zaten konuşmaktadır; orada yarı etkilidir.

### 4.5 Kaçış ve onarım kartları

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Borayı Yakala** / Catch the Squall<br>`card.catch_the_squall` | 1 | 0 | Yelken | takip, ateş | Konum +1. Kaçış +1. Konum artık +1 veya üstündeyse Kaçış +1 daha. | Konum +2. Kaçış +2. |
| **Barut Dumanı** / Powder Smoke<br>`card.powder_smoke` | 1 | 1 | Ateş ve emir | hepsi | Kaçış +1. Bu tur gövdene veya tayfana gelecek ilk 5 hasarı önle. | Kaçış +1. Bu tur gövdene veya tayfana gelecek ilk 7 hasarı önle. |
| **Kes ve Kaç** / Cut and Run<br>`card.cut_and_run` | 1 | 0 | Yelken | hepsi | Mesafeyi iki kademe aç. Kaçış +2. Hazırlık −2. Savaşta bir kez kullanılır. | Mesafeyi iki kademe aç. Kaçış +2. Konum +1. Savaşta bir kez kullanılır. |
| **Orsaya Gel** / Luff Up<br>`card.luff_up` | 1 | 0 | Yelken | ateş, borda | Mesafeyi bir kademe aç. Konum +1. | Mesafeyi bir kademe aç. Konum +2. |
| **Delikleri Tıka** / Plug the Shot Holes<br>`card.plug_the_shot_holes` | 1 | 0 | Rampa ve onarım | hepsi | Kendi gövdene +4. Güvertedeki yangını söndür. Savaşta bir kez kullanılır. | Kendi gövdene +6. Güvertedeki yangını söndür. Savaşta bir kez kullanılır. |

### 4.6 Zabit kartları

| Kart (TR / EN) | Komuta | Barut | Evre | Mesafe | Etki | Geliştirilmiş hali |
|---|---:|---:|---|---|---|---|
| **Mercer’ın İlk Dalgası** / Mercer’s First Wave<br>`card.mercers_first_wave` | 1 | 0 | Rampa ve onarım | borda | Düşman tayfasına 8 hasar. Direnç −1. Kendi tayfan −2. Mercer bunu hanesine yazar. | Düşman tayfasına 11 hasar. Direnç −1. Kendi tayfan −2. Mercer bunu hanesine yazar. |
| **Shaw’un Sıralı Ateşi** / Shaw’s Rolling Fire<br>`card.shaws_rolling_fire` | 2 | 2 | Ateş ve emir | ateş | Düşman gövdesine üç kez 3 hasar. Hazırlık −1. Ganimet −2. Shaw bunu hanesine yazar. | Düşman gövdesine üç kez 4 hasar. Ganimet −2. Shaw bunu hanesine yazar. |
| **Baptiste’in Masası** / Baptiste’s Table<br>`card.baptistes_sickbay` | 1 | 0 | Rampa ve onarım | hepsi | Bu savaşta kaybettiğin tayfadan en çok 6 kişi döner. Hazırlık +1. Baptiste bunu hanesine yazar. Savaşta bir kez kullanılır. | Bu savaşta kaybettiğin tayfadan en çok 9 kişi döner. Hazırlık +2. Baptiste bunu hanesine yazar. Savaşta bir kez kullanılır. |
| **Cole’un Direk Sargısı** / Cole’s Fished Mast<br>`card.coles_fished_mast` | 1 | 0 | Rampa ve onarım | hepsi | Kendi armana +5, gövdene +2. Güvertedeki yangını söndür. Cole bunu hanesine yazar. Savaşta bir kez kullanılır. | Kendi armana +7, gövdene +4. Güvertedeki yangını söndür. Cole bunu hanesine yazar. Savaşta bir kez kullanılır. |
| **Rooke Listeyi Okur** / Rooke Reads the Manifest<br>`card.rooke_reads_the_manifest` | 1 | 0 | Ateş ve emir | ateş, borda | Direnç −2. Ganimet +2 (başlangıç değerini aşamaz). Rooke bunu hanesine yazar. Savaşta bir kez kullanılır. | Direnç −3. Ganimet +3 (başlangıç değerini aşamaz). Rooke bunu hanesine yazar. Savaşta bir kez kullanılır. |

- Zabit kartı ödül ekranında çıkmaz; o karakterin mürettebat sahnesinden kazanılır. Her birinden en çok bir tane olur.
- Karakter görevde değilse (ölü ya da ağır yaralı) kart savaş kurulurken kenara konur, o dönünce desteye geri gelir.
- Karakterin güveni −2 veya altındaysa kartın Komuta bedeli 1 artar. Kart ekranda nedenini yazar.
- Kartı son oynanan zabit en öndedir: savaş çok kişiye mal olursa vurulan o olur (bölüm 3.5).
- Kart oynanınca o zabit övgü alır: savaş başına en çok bir kez güven +1. Rampala ve Zapt Et ile Tayfayı Topla da, Mercer görevdeyse, ona yazar.

### 4.7 Deste nasıl büyür

Kart teklifinin, talimin ve kart çıkarmanın kuralı `progression.json` içindeki `deck` ve `training` bölümlerindedir, anlatımı `05` Bölüm 13'tedir. Burada ikinci bir kural yoktur.

## 5. Düşmanlar

### 5.1 Düşman nasıl karar verir

Her düşmanın bir **düzeni** ve birkaç **huyu** vardır. Tur sonunda önce huylara sırayla bakılır; koşulu tutan ve dinlenme süresi dolmuş ilk huy sıradaki niyeti belirler. Hiçbiri tutmazsa düzendeki sıradaki niyet gelir. Huy araya girdiğinde düzenin sırası ilerlemez.

Oyuncu huyları savaşın başından itibaren düz cümleyle görür. Düzenin sırasını görmez, yalnızca o turun niyetini görür. Seçimde zar yoktur.

Niyetin koşuluna, oyuncunun kartları işlendikten sonra yeniden bakılır. Tutmazsa sağdaki sütun işler. Oyuncu bu yüzden mesafeyi değiştirerek bir niyeti boşa çıkarabilir.

"Ganimet ağırlığı" geminin ne kadar zengin bir av olduğunu söyler: 60 en yoksul, 200 en zengin. Ekonomi gemiyi kendi kademesinin değer aralığında buna göre yerleştirir (`economy.json`, `targets` ve `appraisal`).

### 5.2 Kim kaçar, kim kovalar

Bu ayrım `chase_plan.player_role` alanındadır ve iki şeyi belirler: geminin hangi temasta çıkabileceğini ve kovalamacadaki rolünü.

| Gemi | Kademe | Ne yapar | Kovalamacada rolün |
|---|---|---|---|
| Tüccar Snovu | Kolay | Kaçar | yakalamak |
| Silahlı Kıyı Gemisi | Kolay | Kaçar | yakalamak |
| Beratlı Şalopa | Normal | Kovalar | kurtulmak |
| Rakip Korsan Şalopası | Normal | Kovalar | kurtulmak |
| Silahlı Tüccar Gemisi | Normal | Kaçar | yakalamak |
| Kiralık Donanma Şalopası | Zor | Kovalar | kurtulmak |
| Donanma Korveti | Zor | Kovalar | kurtulmak |
| Kayıtlı İspanyol Tüccarı | Zor | Kaçar | yakalamak |

- `quarry` (av) temasında yalnızca kaçan gemi, `hunter` (avcı) temasında yalnızca kovalayan gemi kullanılır. `wary` (tetikte) temasta ikisi de olabilir.
- Kraliyet devriyesi ve son seferin avcısı her zaman **kovalayan** gemidir. Kayıtlı İspanyol Tüccarı devriye olamaz.
- Doğrudan saldırıda açılışı temasın duruşu belirler (`voyage.json` `contact_flow`): av takip mesafesinde ve 1 Kaçışla başlar; tetikteki ve avcı gemi kendi başlangıç mesafesinde, sen Konum +1 ile başlarsın. Bu belgede buna **temas açılışı** denir. Ölçüm kaçan gemiyi av, kovalayan gemiyi avcı sayar; kaçan türden tetikte bir gemi ayrıca ölçülmedi. Düşman kartlarındaki "Başlangıç" satırı, bu ek uygulanmadan önceki haldir.

### 5.3 Kolay

#### Tüccar Snovu / Merchant Snow (`enemy.merchant_snow`)

Kaçmayı, yük atmayı ve can kurtarmayı bilen bir tüccar. Topu az, yelkeni çok.

Gövde 20, Arma 14, Tayfa 24, Direnç 9, Ganimet 12. Başlangıç: takip mesafesi, Konum 0. Ganimet ağırlığı %100.

**Düzeni:** Yelken Bas → Kıç Topu → Yükü At → Kıç Topu, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Borda bordaya gelirsen çevirme topları kullanır. → **Çevirme Toplar** (iki tur üst üste olmaz)
- Arması yarıya inerse kaçmayı bırakıp vuruşur. → **Dön ve Vuruş** (iki tur üst üste olmaz)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Yelken Bas / Crowd On Sail | takip mesafesindeyse | onun Kaçışı +1, Konum −1 | bir kademe uzaklaşır |
| Kıç Topu / Stern Chaser | borda dışında | armana 3, Hazırlığın −1 | tayfana 2 |
| Yükü At / Cut Loose Cargo | Ganimet 2 veya üstüyse | Ganimet −2, onun Kaçışı +1 | onun Kaçışı +1 |
| Çevirme Toplar / Swivel Guns | borda mesafesindeyse | tayfana 4, gövdene 1 | Hazırlığın −1 |
| Dön ve Vuruş / Turn and Fight | takip dışında | gövdene 4, tayfana 1 | onun Kaçışı +1 |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Direnç 3 olunca kendisi bayrak indirir. Kovalamacada rolün: yakalamak.

#### Silahlı Kıyı Gemisi / Armed Coaster (`enemy.armed_coaster`)

Sığlıkları avucunun içi gibi bilen, birkaç topu olan yerli bir gemi.

Gövde 24, Arma 12, Tayfa 26, Direnç 10, Ganimet 12. Başlangıç: ateş mesafesi, Konum 0. Ganimet ağırlığı %60.

**Düzeni:** Borda Ateşi → Sığlığa Çek → Misket Ateşi, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Konumun +2 veya üstüne çıkarsa demirle dönüp üstünlüğünü siler. → **Demirle Dön** (arada en az 3 tur)
- Gövdesi yarıya inerse sığlığa kaçar. → **Sığlığa Sığın** (iki tur üst üste olmaz)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Borda Ateşi / Broadside | takip dışında | gövdene 4 | Konum −1 |
| Sığlığa Çek / Haul Inshore | her zaman | Konum −1, onun Kaçışı +1 | — |
| Misket Ateşi / Grapeshot | takip dışında | tayfana 4 | Hazırlığın −1 |
| Demirle Dön / Club-Haul | her zaman | Konum −2, bir kademe uzaklaşır | — |
| Sığlığa Sığın / Run for the Shoals | her zaman | onun Kaçışı +2 | — |

Teslim: Direnç 4 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: yakalamak.

### 5.4 Normal

#### Beratlı Şalopa / Privateer Sloop (`enemy.privateer_sloop`)

Beratı var, sabrı yok. Önce topla yıpratır, arman yırtılınca bordana yapışır.

Gövde 30, Arma 18, Tayfa 42, Direnç 15, Ganimet 12. Başlangıç: takip mesafesi, Konum 0. Ganimet ağırlığı %90.

**Düzeni:** Yelkene Yüklen → Gülle Bordası → Zincirli Borda, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Borda bordaya gelince rampa eder. → **Rampa!** (iki tur üst üste olmaz)
- Arman 9 veya altına inerse yanaşır. → **Bordaya Gel** (arada en az 3 tur)
- Gövdesi 10 veya altına inerse açılıp onarır. → **Uzaklaş ve Onar** (arada en az 2 tur)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Yelkene Yüklen / Press Sail | takip mesafesindeyse | bir kademe yaklaşır, Konum −1, Kaçışın −1 | Konum −2, Kaçışın −1 |
| Zincirli Borda / Chain Broadside | takip dışında | armana 4, gövdene 3 | bir kademe yaklaşır, armana 2 |
| Gülle Bordası / Round Shot | takip dışında | gövdene 7 | bir kademe yaklaşır, gövdene 4 |
| Bordaya Gel / Close for Boarding | her zaman | bir kademe yaklaşır, tayfana 4 | — |
| Rampa! / Boarders Away | borda mesafesindeyse | tayfana 6, gövdene 4 | bir kademe yaklaşır, Konum −1 |
| Uzaklaş ve Onar / Haul Off | her zaman | bir kademe uzaklaşır, arması +3, onun Kaçışı +1 | — |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: kurtulmak.

#### Rakip Korsan Şalopası / Rival Pirate Sloop (`enemy.rival_pirate`)

Senin ambarını istiyor. Kalabalık, gürültülü ve pahalıya mal olunca çabuk dağılır.

Gövde 28, Arma 18, Tayfa 54, Direnç 14, Ganimet 14. Başlangıç: ateş mesafesi, Konum 0. Ganimet ağırlığı %120.

**Düzeni:** Üstüne Gel → Düzensiz Borda → Ateş Çömlekleri, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Borda bordaya gelince güverteye hücum eder. → **Güverteye Hücum** (iki tur üst üste olmaz)
- Tayfası yarıya inerse yüreği gider. → **Dağılma** (iki tur üst üste olmaz)
- Gövden 12 veya altına inerse ambarını ister. → **Ambarı İste** (savaşta bir kez)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Üstüne Gel / Bear Down | her zaman | bir kademe yaklaşır, Konum −2, Kaçışın −1, Hazırlığın −1 | — |
| Ateş Çömlekleri / Fire Pots | takip dışında | güvertende 2 tur yangın, tayfana 2 | bir kademe yaklaşır |
| Düzensiz Borda / Ragged Broadside | takip dışında | gövdene 6, tayfana 1 | bir kademe yaklaşır, gövdene 2 |
| Güverteye Hücum / Rush the Deck | borda mesafesindeyse | tayfana 7, gövdene 4, Konum −1 | bir kademe yaklaşır |
| Ambarı İste / Demand the Hold | açık teklif yoksa | teslim çağrısı açar | tayfana 2 |
| Dağılma / Losing Heart | her zaman | Direnci −2, onun Kaçışı +1 | — |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: kurtulmak.

#### Silahlı Tüccar Gemisi / Armed Merchantman (`enemy.armed_merchantman`)

Ambarı dolu, kıçında uzun topları olan büyük bir tüccar. Dövüşmek istemez; ama peşine düşeni pişman edecek kadar demiri var.

Gövde 32, Arma 16, Tayfa 36, Direnç 14, Ganimet 14. Başlangıç: takip mesafesi, Konum 0. Ganimet ağırlığı %150.

**Düzeni:** Pupa Yelken → Kıç Bataryası → Dönüp Bordadan Vur → Kıç Bataryası, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Borda bordaya gelirsen tayfası kapalı sipere çekilip deliklerden ateş eder. → **Kapalı Siper** (iki tur üst üste olmaz)
- Gövdesi yarıya inerse yükünü atıp kaçmaya bakar. → **Ambarı Boşalt** (arada en az 2 tur)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Pupa Yelken / Run Before the Wind | takip mesafesindeyse | onun Kaçışı +1, Konum −1 | onun Kaçışı +1 |
| Kıç Bataryası / Stern Battery | borda dışında | gövdene 6, armana 2 | tayfana 3 |
| Dönüp Bordadan Vur / Yaw and Fire | takip dışında | gövdene 10, tayfana 2, Konum −1 | Konum −1 |
| Kapalı Siper / Close Quarters | borda mesafesindeyse | tayfana 7, gövdene 2, Konum −1 | onun Kaçışı +1 |
| Ambarı Boşalt / Lighten Ship | Ganimet 3 veya üstüyse | Ganimet −3, onun Kaçışı +1 | onun Kaçışı +1 |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: yakalamak.

### 5.5 Zor

#### Kiralık Donanma Şalopası / Navy Hired Sloop (`enemy.hired_sloop`)

Donanmanın kiralayıp kendi adamlarıyla doldurduğu bir şalopa. Hafif, hızlı ve inatçı; işi seni batırmak değil, kaçırmamak.

Gövde 34, Arma 24, Tayfa 46, Direnç 16, Ganimet 12. Başlangıç: takip mesafesi, Konum 0. Ganimet ağırlığı %150.

**Düzeni:** Kovala → Baştan Kıça Ateş → Tüfekçi Yaylımı, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Kaçışın 2 veya üstüne çıkarsa yolunu keser. → **Kaçış Yolunu Kes** (iki tur üst üste olmaz)
- Gövden 10 veya altına inerse teslim ol çağrısı yapar. → **Teslim Çağrısı** (savaşta bir kez)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Kovala / Run Down | her zaman | bir kademe yaklaşır, Konum −2, gövdene 3 | — |
| Baştan Kıça Ateş / Raking Fire | takip dışında | gövdene 12, gövdene 2 (Konum −2 veya altındaysa), tayfana 2 | bir kademe yaklaşır, gövdene 2 |
| Kaçış Yolunu Kes / Hold the Escape Line | her zaman | Konum −2, Kaçışın −1, gövdene 2 | — |
| Tüfekçi Yaylımı / Musketmen’s Volley | takip dışında | tayfana 9, gövdene 1, Hazırlığın −2 | bir kademe yaklaşır, Hazırlığın −1 |
| Teslim Çağrısı / Demand Surrender | açık teklif yoksa | teslim çağrısı açar | gövdene 2 |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: kurtulmak.

#### Donanma Korveti / Naval Sloop-of-War (`enemy.naval_sloop_of_war`)

Ağır, disiplinli ve yavaş. Yakalanırsan pahalı, erken kaçarsan çaresiz.

Gövde 50, Arma 24, Tayfa 50, Direnç 17, Ganimet 16. Başlangıç: ateş mesafesi, Konum 0. Ganimet ağırlığı %160.

**Düzeni:** Tam Borda → Çubuklu Gülle → Çanaklıkta Tüfekçiler, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Takip mesafesinde kalırsan boca edip peşine düşer. → **Boca Et** (iki tur üst üste olmaz)
- Borda bordaya gelince tüfekçiler rampayı püskürtür. → **Rampayı Püskürt** (iki tur üst üste olmaz)
- Gövden 10 veya altına inerse kılıcını ister. → **Teslim Çağrısı** (savaşta bir kez)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Tam Borda / Full Broadside | takip dışında | gövdene 12 | bir kademe yaklaşır |
| Çubuklu Gülle / Bar Shot | takip dışında | armana 6, gövdene 3, Konum −1 | bir kademe yaklaşır |
| Çanaklıkta Tüfekçiler / Musketmen in the Tops | takip dışında | tayfana 6, gövdene 3, Hazırlığın −2 | bir kademe yaklaşır |
| Boca Et / Wear Ship | her zaman | bir kademe yaklaşır, Konum −1 | — |
| Rampayı Püskürt / Repel Boarders | borda mesafesindeyse | tayfana 7, gövdene 3, Konum −2 | gövdene 5 |
| Teslim Çağrısı / Demand Surrender | açık teklif yoksa | teslim çağrısı açar | gövdene 3 |

Teslim: Direnç 4 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: kurtulmak.

#### Kayıtlı İspanyol Tüccarı / Spanish Register Ship (`enemy.register_ship`)

Cádiz’de deftere yazılmış, tek başına sefere izinli büyük bir İspanyol gemisi. Tayfası kalabalık, topu ağır. Kaçmayı seçer; yetişirsen canını pahalıya satar.

Gövde 42, Arma 20, Tayfa 60, Direnç 14, Ganimet 18. Başlangıç: takip mesafesi, Konum 0. Ganimet ağırlığı %200.

**Düzeni:** Havana’ya Kır → Kıç Kamara Topları → Alt Güverte Bordası → Kıç Kamara Topları, sonra başa döner.

**Huyları (oyuncuya baştan görünür):**

- Borda bordaya gelirsen askerleri küpeşteye dizer. → **Küpeştede Askerler** (iki tur üst üste olmaz)
- Gövden 12 veya altına inerse kaçmayı bırakıp üstüne döner. → **Üstüne Dön** (iki tur üst üste olmaz)

| Niyet | Koşul | Koşul tutarsa | Tutmazsa |
|---|---|---|---|
| Havana’ya Kır / Bear Away for Havana | takip mesafesindeyse | onun Kaçışı +1, Konum −1 | onun Kaçışı +1, gövdene 3 |
| Kıç Kamara Topları / Great-Cabin Guns | borda dışında | gövdene 8, armana 3 | tayfana 4 |
| Alt Güverte Bordası / Lower-Deck Broadside | takip dışında | gövdene 12, tayfana 2, Konum −1 | Konum −1, gövdene 2 |
| Küpeştede Askerler / Soldiers at the Rail | borda mesafesindeyse | tayfana 6, gövdene 3 | onun Kaçışı +1 |
| Üstüne Dön / Turn on You | her zaman | gövdene 6, tayfana 2, Kaçışın −1 | — |

Teslim: Direnç 3 veya altındayken ve takip mesafesi dışında teslim talebini kabul eder. Kovalamacada rolün: yakalamak.

Yangın her tur başında gövdeye 2 hasar verir ve 2 tur sürer. Eğreti Arma, Delikleri Tıka ve Cole’un Direk Sargısı onu söndürür.

### 5.6 Tarih notu

- 1716–1718'de Kraliyet Donanması'nda kotra yoktu; ilk kotralar 1740'larda geldi. Donanma küçük iş için ticaret şalopası kiralar, içine kendi adamlarını koyardı. Kasım 1718'de Karasakal'ı bulan iki gemi böyle kiralanmış şalopalardı. `enemy.hired_sloop` bu yüzden kotra değil şalopadır.
- Deniz piyade alayları 1713'te dağıtıldı, 1739'da yeniden kuruldu. Donanma gemisinde tüfek atanlar bu yüzden "tüfekçi" diye anılır; kırmızı ceket çizilmez, "deniz piyadesi" yazılmaz.
- Kayıt gemisi, İspanyol sömürgelerine filosuz, tek başına gitmesine izin verilen ve yükü deftere yazılan ticaret gemisidir.
- "Kapalı siper", ticaret gemilerinin gerçek savunmasıdır: tayfa kalın bölmelerin arkasına çekilir, deliklerden ateş ederdi.

## 6. Kovalamaca

Tam savaş olmayan temaslar aynı desteyle, aynı 13 adımla ve en çok 3 turda oynanır. Takip mesafesinde, Konum 0'da, iki tarafın Kaçışı 0 iken başlar. Hava kararmaz. Düşman huylarını kullanmaz, yazılı üç niyetini sırayla oynar.

| Rol | Hedef | Başarırsan | Başaramazsan |
|---|---|---|---|
| Yakala (`pursue`) | Bir turun sonunda ateş mesafesinde veya bordada ve Konum +2 veya üstünde ol | Kolay düşman teslim olur (`enemy_surrender`), ganimeti normalin %40'ıdır. Normal veya zor düşmanla tam savaş açılır | 3. tur sonunda kaçar (`enemy_escape`) |
| Kurtul (`evade`) | 3 turda 3 Kaçış topla | Bedelsiz kurtulursun (`player_escape`) | Yine kurtulursun, ama eksik her puan 3 Gövde ve 2 Arma götürür |

Eksik puan bedeli gövdeyi 1'in altına indirmez ve önlenemez. Yalnızca düşmanın kendi ateşi gemiyi batırabilir. Bedel 11. adımda, yangın ve süreli durumlar bittikten sonra uygulanır; ardından Kaçış 3'e tamamlanır ve sonuç normal sırayla seçilir. Yeni bir sonuç türü yoktur.

Kovalarken kendi Kaçışın sayılmaz: her turun 11. adımında 0'a çekilir. Kovalayan kaptan yanlışlıkla "kaçmış" olmaz; vazgeçmek isterse av uzaklaşana kadar oynar, bu en çok 3 turdur.

Yakaladığın gemi teslim olmazsa (Silahlı Tüccar Gemisi ve Kayıtlı İspanyol Tüccarı böyledir) ateş mesafesinde, 1. turdan yeni bir tam savaş açılır. Konum, hasar ve harcanan barut kalır; iki tarafın Kaçışı sıfırlanır, bütün kartlar desteye döner ve deste yeniden karılır. Kaçan taraf sensen kovalamaca hiçbir zaman tam savaşa dönüşmez: eksik puanın bedelini ödersin ve temas biter.

## 7. Savaş sonrası ne bildirilir

Savaş yalnızca **olanı** bildirir. Ne kadar Cesaret, güven veya dert yazılacağı `politics.json` olgularının işidir; para ve ganimet durumu `economy.json` içindedir. Aşağıdaki eşleme `conditions.json` içindeki `aftermath` bölümündedir. Birden çok satır aynı anda tutabilir.

| Ne oldu | Bildirilen olgu |
|---|---|
| Rampa veya teslimle ganimet | `fact.soft_prize_taken`, `fact.prize_taken`, `fact.hard_prize_taken` (temasın kademesine göre) |
| Devriye alındı veya battı | `fact.hunter_beaten` |
| Ganimet sağlamlığı %40'ın altında | `fact.prize_battered` |
| Düşman battı | `fact.enemy_sunk_no_prize`; aman sözü verilmişse ayrıca `fact.quarter_broken` |
| Aman sözünden sonra düşman teslim oldu | `fact.quarter_kept` |
| Düşman kaçtı | `fact.enemy_escaped` |
| Avcı olmayan bir gemiyle tam savaştan kartla kaçtın | Gemi tehlikedeyse `fact.retreat_saved_ship`, değilse `fact.retreat_early`; bir önceki tam savaştan da kaçtıysan ayrıca `fact.retreat_again` |
| Avcıdan kartla kaçtın (kovalamaca veya savaş); çekilme olgularının yerine geçer | `fact.hunter_evaded` |
| Karanlık ayırdı, avcı dahil; bu durumda `fact.hunter_evaded` yazılmaz | Düşmana hasar verdiysen `fact.parted_in_the_dark`, vermediysen `fact.waited_for_dark` |
| **Turdaki ilk teslim** | `fact.surrendered_first`: ağır yara |
| **İkinci ve sonraki teslim** | `fact.surrendered_again`: meydan okuma getirir |
| Batma riski varken teslim olmayıp kurtuldun | `fact.fought_on_and_lived` |
| Ganimetli savaşta 16+ kişi, ganimetsiz savaşta 12+ kişi kaybı | `fact.heavy_casualties`, `fact.wasted_lives` |
| Ganimetsiz savaşta 7+ barut | `fact.powder_wasted` |
| Savaşta barut 0'a indi | `fact.powder_ran_dry` |

"Gemi tehlikede": savaş Gövde 15 veya altı ya da Tayfa 24 veya altı ile bitti. "Batma riski": 1. adımda açıklanan niyet, o anki Gövdeyi önlemsiz 0'a indirebiliyordu.

Zabit kartı veya zabite yazan başlangıç kartı oynandıysa o zabitin güveni savaş başına en çok 1 artar.

Ekonomi savaşın iç değerlerini okumaz. Ona giden kayıt şudur: hangi düşman, ne yolla alındı, ganimetin durum bandı, kaç kişi kaybedildi, ne kadar barut harcandı.

## 8. Ölçümler

### 8.1 Botlar

| Bot | Nasıl oynar |
|---|---|
| Hareketsiz | Hiçbir şey yapmaz |
| Rastgele | Yasal kart kümelerinden (boş küme dahil) ve varsa teslim talebinden birini eşit şansla seçer. Kendisi teslim olmaz |
| Bir tur ileri bakan | Yalnızca bu turun sonucuna göre en iyi görüneni oynar |
| Yetkin | Her umut veren hamle için savaşın devamını 4 kez, 6 tur ileri dener. Çekeceği kartları ve düşmanın düzen sırasını bilmez, huylarını bilir. Gövde 12 veya altındayken teslim olmayı da tartar |

`outcomes.json` iki bot daha kullanır: hiç kaçmayan **savaşçı** ve hep kaçmaya çalışan **temkinli**. İkisi de yetkin botun kopyasıdır.

Yetkin botun değer ölçüsü sabittir: ganimet 40 ile 100 arası (sağlamlığa göre) çarpı ganimet ağırlığı, batmak −200, teslim −100, kaçmak −12. Botun katsayıları daha iyi oynaması için ayarlandı. Deneme sayısı 4'te tutuldu; 12 denemeli daha güçlü sürümün sonucu ve ganimet ağırlığının etkisi bölüm 11'de açıkça yazılıdır.

### 8.2 Kabul ölçütleri

Her ölçüm iki kez yapıldı. **Kart açılışı**, savaşı düşman kartındaki başlangıç satırıyla açar. **Temas açılışı**, oyuncu doğrudan saldırdığında oyunda gerçekten olan açılıştır (bölüm 5.2). Önce peşine düşülen geminin savaşı bölüm 8.5'tedir.

| Ölçüt | İstenen | Kart açılışı | Temas açılışı | Sonuç |
|---|---|---|---|---|
| C1 | Hiçbir şey yapmamak kâr ettirmez | 160 savaşta ganimet 0 | 160 savaşta ganimet 0 | Geçti |
| C2 | Rastgele oyuncu normalde %5–25, zorda %25–60 batar veya teslim olur | Normal %11,4, zor %55,7 | Normal %10,3, zor %52,6 | Geçti |
| C3 | Yetkin oyuncu normalde en çok %12, zorda %12–40 batar veya teslim olur | Normal %0,4, zor %15,2 | Normal %0,2, zor %14,6 | Geçti |
| C4 | Ortanca 6–9 tur, %95 en çok 12 tur | Ortanca 7 (kolay 6, normal 8, zor 7); %95 en çok 10; en uzun 11 | Ortanca 7 (kolay 6, normal 7, zor 7); %95 en çok 9; en uzun 11 | Geçti |
| C5 | Üç tarz normal düşmana karşı 20 puandan yakın | Rampa %88, top %90, gözdağı %94 (başlangıç %81) | Rampa %86, top %85, gözdağı %91 (başlangıç %80) | Geçti |
| C6 | Her değer okunur ve değiştirilir | 14 değerin 14'ü (`--lint`) | aynı | Geçti |
| — | Her gemi kendi kademesinin C2 ve C3 aralığında mı? | Evet | Evet | — |

"Her gemi kendi kademesinin aralığında mı?" satırı ölçütten daha serttir: C2 ve C3 ortalamaya bakar, bu satır ortalamanın arkasına saklanan gemi olup olmadığına bakar. Sonuç iki açılışta da evet. En dar yer Donanma Korveti'dir: kart açılışında rastgele oyuncunun yaklaşık %60'ını batırır, yani tam sınırdadır.

| Gemi | Rastgele oyuncu battı (kart / temas) | Yetkin oyuncu kaybetti, temas: başlangıç / rampa / top / gözdağı |
|---|---:|---:|
| Beratlı Şalopa | %12 / %11 | %0 / %0 / %0 / %0 |
| Rakip Korsan Şalopası | %14 / %13 | %0 / %0 / %0 / %0 |
| Silahlı Tüccar Gemisi | %8 / %7 | %0 / %0 / %1 / %1 |
| Kiralık Donanma Şalopası | %55 / %49 | %7 / %13 / %12 / %17 |
| Donanma Korveti | %60 / %58 | %9 / %22 / %9 / %17 |
| Kayıtlı İspanyol Tüccarı | %52 / %51 | %9 / %17 / %19 / %24 |

Komutlar:

```bash
python3 tools/foundation/combat_sim.py --measure --damaged --games 300 --seed-base 1000000 --workers 5
python3 tools/foundation/combat_sim.py --measure --damaged --games 300 --seed-base 1000000 --workers 5 --opening contact
```

Her komut 40.960 savaş oynar ve birkaç dakika sürer. Ayar başka savaş kümeleriyle yapıldı; 1000000 ile başlayan küme önceden seçildi ve son veriyle bir kez çalıştırıldı. Hızlı sürüm `--measure` tek başınadır. Kart ve düşman verisi değişince önce `--lint`, sonra `--measure` çalıştırılır. `--legacy-check` aynı motorun eski yedi örnek savaşı 406 değerde sıfır farkla tekrarladığını gösterir.

### 8.3 Yetkin bot, sağlam gemi, temas açılışı

| Düşman | Deste | Ganimet aldı | Battı veya teslim | Kaçtı | Kaçırdı | Tur (ortanca) | Gövde kaybı | Tayfa kaybı | Barut | Ganimet payı |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tüccar Snovu | Başlangıç | %90 | %0 | %6 | %3 | 6 | 3,2 | 7,5 | 2,2 | %56 |
| Tüccar Snovu | Rampa | %75 | %0 | %9 | %16 | 7 | 1,7 | 5,1 | 1,8 | %57 |
| Tüccar Snovu | Top | %91 | %0 | %4 | %4 | 6 | 0,7 | 1,3 | 3,4 | %56 |
| Tüccar Snovu | Gözdağı | %97 | %0 | %0 | %3 | 6 | 0,5 | 1,1 | 1,4 | %72 |
| Silahlı Kıyı Gemisi | Başlangıç | %86 | %0 | %4 | %10 | 7 | 2,8 | 4,5 | 3,1 | %51 |
| Silahlı Kıyı Gemisi | Rampa | %90 | %0 | %2 | %8 | 7 | 3,4 | 4,7 | 2,1 | %69 |
| Silahlı Kıyı Gemisi | Top | %95 | %0 | %1 | %5 | 6 | 2,9 | 2,4 | 4,0 | %67 |
| Silahlı Kıyı Gemisi | Gözdağı | %100 | %0 | %0 | %0 | 6 | 2,1 | 1,8 | 1,3 | %89 |
| Beratlı Şalopa | Başlangıç | %81 | %0 | %19 | %0 | 8 | 15,5 | 10,4 | 3,1 | %61 |
| Beratlı Şalopa | Rampa | %89 | %0 | %11 | %0 | 8 | 16,3 | 12,3 | 2,4 | %73 |
| Beratlı Şalopa | Top | %92 | %0 | %2 | %0 | 7 | 12,1 | 0,6 | 6,7 | %53 |
| Beratlı Şalopa | Gözdağı | %97 | %0 | %3 | %0 | 8 | 13,5 | 0,1 | 2,9 | %78 |
| Rakip Korsan Şalopası | Başlangıç | %76 | %0 | %24 | %0 | 7 | 15,1 | 16,7 | 3,0 | %66 |
| Rakip Korsan Şalopası | Rampa | %96 | %0 | %4 | %0 | 8 | 16,3 | 19,8 | 2,7 | %72 |
| Rakip Korsan Şalopası | Top | %95 | %0 | %3 | %0 | 7 | 12,5 | 8,5 | 6,5 | %54 |
| Rakip Korsan Şalopası | Gözdağı | %95 | %0 | %5 | %0 | 8 | 15,3 | 9,7 | 3,2 | %55 |
| Silahlı Tüccar Gemisi | Başlangıç | %82 | %0 | %12 | %6 | 6 | 13,8 | 14,5 | 2,0 | %77 |
| Silahlı Tüccar Gemisi | Rampa | %73 | %0 | %9 | %18 | 7 | 13,8 | 15,7 | 1,8 | %79 |
| Silahlı Tüccar Gemisi | Top | %69 | %1 | %12 | %17 | 6 | 16,8 | 6,8 | 4,5 | %59 |
| Silahlı Tüccar Gemisi | Gözdağı | %81 | %1 | %7 | %11 | 7 | 16,4 | 8,6 | 2,6 | %72 |
| Kiralık Donanma Şalopası | Başlangıç | %47 | %7 | %46 | %0 | 8 | 22,1 | 16,3 | 2,8 | %61 |
| Kiralık Donanma Şalopası | Rampa | %57 | %13 | %31 | %0 | 8 | 23,5 | 16,3 | 2,1 | %77 |
| Kiralık Donanma Şalopası | Top | %66 | %12 | %17 | %0 | 8 | 21,9 | 11,9 | 6,5 | %40 |
| Kiralık Donanma Şalopası | Gözdağı | %56 | %17 | %27 | %0 | 9 | 23,0 | 12,5 | 3,2 | %52 |
| Donanma Korveti | Başlangıç | %37 | %9 | %54 | %0 | 6 | 20,3 | 11,6 | 2,7 | %73 |
| Donanma Korveti | Rampa | %37 | %22 | %41 | %0 | 7 | 22,5 | 14,7 | 2,0 | %77 |
| Donanma Korveti | Top | %71 | %9 | %20 | %0 | 7 | 23,4 | 6,3 | 7,1 | %55 |
| Donanma Korveti | Gözdağı | %35 | %17 | %48 | %0 | 7 | 22,7 | 9,0 | 3,0 | %58 |
| Kayıtlı İspanyol Tüccarı | Başlangıç | %64 | %9 | %18 | %8 | 6 | 20,6 | 16,6 | 2,5 | %72 |
| Kayıtlı İspanyol Tüccarı | Rampa | %27 | %17 | %44 | %12 | 6 | 18,9 | 10,4 | 1,6 | %70 |
| Kayıtlı İspanyol Tüccarı | Top | %48 | %19 | %25 | %7 | 6 | 22,2 | 7,0 | 4,0 | %63 |
| Kayıtlı İspanyol Tüccarı | Gözdağı | %38 | %24 | %28 | %10 | 7 | 20,9 | 9,7 | 2,2 | %66 |

"Kaçırdı": av kurtuldu. Satır toplamı 100'den azsa kalan pay düşmanın batmasıdır; yuvarlama 1 puan oynatabilir.

### 8.4 Yıpranmış ve hasarlı gemi, temas açılışı

Yıpranmış gemi: Gövde 22, Arma 14, Tayfa 42, Hazırlık 8, Barut 9. Hasarlı gemi: Gövde 15, Arma 10, Tayfa 34, Hazırlık 7, Barut 7.

| Düşman | Gemi | Oyuncu | Ganimet aldı | Battı veya teslim |
|---|---|---|---:|---:|
| Kolay | Yıpranmış | Yetkin, 13 kart | %87 | %0 |
| Kolay | Yıpranmış | Yetkin, 18 kart | %91 | %0 |
| Kolay | Hasarlı | Yetkin, dört deste | %89 | %0 |
| Kolay | Hasarlı | Rastgele, 13 kart | %2 | %0 |
| Normal | Yıpranmış | Yetkin, 13 kart | %74 | %2 |
| Normal | Yıpranmış | Yetkin, 18 kart | %79 | %2 |
| Normal | Hasarlı | Yetkin, dört deste | %43 | %16 |
| Normal | Hasarlı | Rastgele, 13 kart | %1 | %72 |
| Zor | Yıpranmış | Yetkin, 13 kart | %22 | %17 |
| Zor | Yıpranmış | Yetkin, 18 kart | %14 | %40 |
| Zor | Hasarlı | Yetkin, dört deste | %2 | %63 |
| Zor | Hasarlı | Rastgele, 13 kart | %0 | %91 |

Yarım gövdeyle zor düşmana girmek neredeyse her zaman kötü bir karardır. Sefer tasarımı bu yüzden zor teması önceden göstermeli ve kaçınma seçeneği vermelidir.

### 8.5 Kovalamaca

| Rol | Düşman | Deste | Oyuncu | Başarı | Ganimetle bitti | Battı veya teslim | Ortalama gövde kaybı |
|---|---|---|---|---:|---:|---:|---:|
| Yakala | Kolay | 13 kart | Yetkin | %99 | %99 | %0 | 0,4 |
| Yakala | Normal | 13 kart | Yetkin | %97 | %93 | %1 | 11,2 |
| Yakala | Zor | 13 kart | Yetkin | %94 | %78 | %11 | 18,9 |
| Yakala | Kolay | 18 kart | Yetkin | %74 | %74 | %0 | 0,6 |
| Yakala | Normal | 18 kart | Yetkin | %83 | %81 | %0 | 12,3 |
| Yakala | Zor | 18 kart | Yetkin | %64 | %50 | %12 | 17,2 |
| Yakala | Kolay | 13 kart | Rastgele | %42 | %42 | %0 | 0,8 |
| Yakala | Normal | 13 kart | Rastgele | %53 | %5 | %5 | 12,0 |
| Yakala | Zor | 13 kart | Rastgele | %53 | %1 | %38 | 16,6 |
| Kurtul | Normal | 13 kart | Yetkin | %23 | — | %0 | 6,8 |
| Kurtul | Zor | 13 kart | Yetkin | %52 | — | %0 | 9,2 |
| Kurtul | Normal | 18 kart | Yetkin | %9 | — | %0 | 9,5 |
| Kurtul | Zor | 18 kart | Yetkin | %32 | — | %0 | 12,0 |
| Kurtul | Normal | 13 kart | Rastgele | %3 | — | %0 | 12,8 |
| Kurtul | Zor | 13 kart | Rastgele | %16 | — | %0 | 16,4 |

"Yakala" satırlarında başarı, avı yakalamaktır; sonraki sütun kovalamaca ve ardından açılan savaş sonunda ganimeti alanların payıdır. "Kurtul" satırlarında başarı, eksik puan bedeli ödemeden kurtulmaktır. Yetkin bot kötü gördüğü avı bilerek bırakabilir; düşük yakalama oranı yalnızca güçlük anlamına gelmez. Tarz desteleri kaçış kartlarını seyrelttiği için daha pahalıya kurtulur; destesinde kaçış kartı tutmanın karşılığı budur.

## 9. Kural kitabına eklenenler

Programcının kapalı sözlüğe eklemesi gereken her şey bu listededir. Listede olmayan alan veya kod geçersiz içeriktir.

**Kimlikler.** `prototype.combat.*` yerine `card.*`, `prototype.enemy.*` yerine `enemy.*`, `prototype.officer.elias_mercer` yerine `crew.mercer`. Eski `naval_cutter` düşmanının yeni kimliği `enemy.hired_sloop`tur; `prototypes/combat` altındaki eski dosya donmuş kanıttır, adı değişmez. Durumlar `condition.*`, sistem koşulları `condition.system.*`. Bütün görünen metinler `{"tr","en"}` nesnesidir.

**Kart alanları.**

| Alan | Anlamı |
|---|---|
| `pool`, `archetype`, `rarity`, `officer` | Ödül havuzu, tarz, seyreklik, bağlı karakter |
| `retain` | `true` ise kart 13. adımda atılmaz, elde kalır ve el sınırına sayılır. Dilimde yalnızca Rampala ve Zapt Et'in geliştirilmiş halinde vardır |
| `upgrade.changes` | Yazılan alanlar temel kartın alanlarının yerine geçer; yazılmayanlar aynı kalır |
| `face` | Kartın yüzünde yazan kısa metin: yalnız etki ve tutmazsa olan, dil başına en çok 70 karakter. Tam açıklama `text` alanında kalır |
| `order_hint` | Yalnızca arayüzün "önerilen sıra" düğmesi ve botlar içindir; kural değildir |

**Etki alanı `when`.** Her etki, isteğe bağlı bir `when` dizisi taşıyabilir. Dizideki koşulların hepsi doğruysa etki işler, değilse atlanır ve olay kaydına "atlandı" yazılır. Koşul o ana kadarki etkilerden sonraki durumu okur; `read_at: "source_start"` varsa kartın başladığı andaki mesafeyi okur. Yeni veri `conditional_add` kullanmaz.

**Yeni etki kodları.**

| `op` | Alanlar | Kural |
|---|---|---|
| `boarding_toll` | `from`, `to`, `divisor`, `rounding: up`, `preventable: false` | Düşmanın o anki tayfasını böler, yukarı yuvarlar, oyuncu tayfasından düşer. `capture_ship`ten hemen önce yazılır |
| `apply_condition` | `condition`, `turns` | Durumu verilen süreyle kurar. Zaten varsa süre uzun olana çekilir, üst üste binmez |
| `clear_condition` | `condition` | Durumu kaldırır; yoksa etkisizdir |

**Genişleyen kodlar.**

- `add` kendi tayfana savaşa giren sayıdan fazlasını veremez (bölüm 2.1).
- `capture_ship` ikinci bir kayıt daha tanır: `combat.fact.crew_stormed_the_prize` (oyuncu tayfası, düşman, 1, `courage`).
- Oyuncu `change_range` artık `farther` yönünü ve 2 adımı da kullanır.
- Oyuncu kartları `enemy.resolve` ve `combat.prize_integrity` değerine `add` yapabilir. Kendi tayfasına `damage` yazan kart (Mercer’ın İlk Dalgası) önleme havuzuna tabidir.
- `add` ile verilen Kaçış, o turun üst sınırıyla kırpılır. Aynı tur düşürülen Kaçış sınırı geri açmaz.

**Yeni koşul yolları.** `combat.turn` (tam sayı) ve ölçekli karşılaştırmada şu çiftler: `enemy.rigging`–`enemy.rigging_max` (2:1), `enemy.hull`–`enemy.hull_max` (2:1), `enemy.crew`–`enemy.crew_max` (2:1), `enemy.crew`–`player.crew` (1:1). Durum koşulunda `less_than_or_equal` ve `not_equals` işleçleri kartlara da açıldı.

**Düşman alanları.** `tier`, `ship_class`, `description`, `start`, `prize_weight_percent`, `chase_plan`.

- `tier`: `easy`, `normal`, `hard`.
- `ship_class`: `snow`, `coaster`, `sloop`, `sloop_of_war`, `merchant_ship`. Yalnızca gövde takımını seçer, kural değildir.
- `chase_plan.player_role`: `pursue` (gemi kaçar) veya `evade` (gemi kovalar). `chase_plan.sequence`: kovalamacada sırayla oynanan üç niyet.
- `prize_weight_percent`: 60–200 arası tam sayı.

Seçim türü `plan`:

- `sequence`: niyet kimliklerinin sırası. Yalnızca buradan seçim yapılınca imleç ilerler.
- `branches`: sırayla bakılan huylar. Her birinde `tell` (oyuncuya görünen cümle), `when`, `intent`, `cooldown_turns` bulunur.
- `cooldown_turns: N`: huy seçildikten sonra araya en az N başka tur girmeden yeniden seçilemez. 1 değeri üst üste iki turu engeller; 99 savaşta bir kez demektir.
- `when` yalnızca seçim anında okunur, 10. adımda yeniden okunmaz. Niyetin kendi dinamik koşulları okunur.

**Durumlar.** `ticks_at: start_turn` olanlar 2. adımda etkisini yapar, sonra süresi 1 azalır. `ticks_at: end_resolution` olanlar 11. adımda 1 azalır ve kuruldukları tur ilk tur sayılır.

| Durum | Etki |
|---|---|
| Güvertede Yangın | Tur başında gövdeye 2 hasar |
| Kenetlenme | Kimse mesafe açamaz, kart veya niyetten Kaçış kazanamaz |
| Toplar Nişanlı | Düşman gövdesine sıradaki hasar +5, sonra biter |
| Palalar Hazır | Sıradaki rampa bedeli −4, sonra biter |

**Savaş sonrası yolları.** `aftermath.*` yolları ve `in` işleci yalnızca `conditions.json` içindeki `aftermath` bölümünde geçerlidir; anlamları aynı bölümün `state_paths` listesindedir.

**Kovalamaca alanları.** `conditions.json` içindeki `chase_mode` bölümündedir. `pursue.player_escape_counts: false` değeri, kovalayan oyuncunun Kaçışının her turun 11. adımında 0'a çekildiğini söyler.

**Savaş durumu.** `combat.mode` (`battle` veya `chase`), `combat.player_role` (`pursue` veya `evade`), her tarafın o tur kalan Kaçış hakkı, huy başına son seçilme turu.

## 10. `outcomes.json` nasıl kullanılır

Tur simülatörü savaşı yeniden oynamaz; bu dosyadan **ölçülmüş tek bir savaş** çeker. Dosyada 68 tür temas ve 15.360 savaş vardır. Bir tür altı alanla ayrılır:

| Alan | Değerler |
|---|---|
| `mode` | `battle` (tam savaş), `chase` (kovalamaca) |
| `player_role` | Kovalamacada `pursue` veya `evade`; tam savaşta boş (`null`) |
| `tier` | `easy`, `normal`, `hard` |
| `stakes` | `prize`: ganimet kendi ağırlığı kadar değerli. `patrol`: devriye, değer %50. `landfall`: son seferin avcısı, değer 0 |
| `deck_stage` | `start_13`, `archetype_18`, `late_21` |
| `policy` | `competent`, `fighter`, `cautious`, `random` |

- `patrol` ve `landfall` satırlarında yalnızca kovalayan gemiler vardır.
- Tam savaşlar temas açılışıyla başlar. Kovalamaca kendi kuralıyla başlar.
- Her satır, savaşa giren geminin tam halini ve savaştan çıkarken kaybettiklerini taşır. Giriş hali rastgeledir: yarısı yeni onarılmış, yarısı sağlamla enkaz arasında.
- Okuyan taraf kendi gemisine en çok benzeyen satırlardan birini bütün olarak çeker. Ortalama alınmaz; kayıp ile sonuç birbirine bağlıdır.
- Alan sırası `battle_fields`, bayrakların anlamı `flag_bits` içindedir. `chase_became_battle` bayrağı, yakalanan geminin teslim olmayıp savaştığını söyler; o zaman ganimet %40 değil tam değerdedir.
- Bot teslim olduysa satırın devamında aynı savaşın "teslim olmasaydı" kaydı vardır.
- `sink_risk_was_revealed` yalnızca açıklanan niyet gemiyi gerçekten batırabiliyorsa yazılır. Tehlike yokken teslim olmamak Cesaret kazandırmaz.

Yeniden üretmek için `python3 tools/foundation/combat_sim.py --export --games 320 --workers 5`. Birkaç dakika sürer ve her çalıştırmada aynı dosyayı verir.

## 11. Dürüst sınırlar

1. **Botlar insan değildir.** Bu sayılar kuralların çökmediğini ve tek bir stratejinin her şeyi ezmediğini gösterir. Şunları **gösteremez**: oyunun eğlenceli, anlaşılır veya adil hissettirdiğini; yeni bir oyuncunun niyetleri doğru okuyup okumadığını; bir savaşın kaç dakika sürdüğünü; teslim olmanın gerçek bir oyuncuya ne kadar ağır geldiğini; bir düşmanın "karakterli" görünüp görünmediğini. Bunları yalnızca oyun testi söyler. Bu sürümü henüz hiçbir insan oynamadı.
2. **Zor düşmanda iki sınırın arası açıldı ama geniş değil.** Rastgele oyuncu %55,7 (temas açılışında %52,6) batar, üst sınır %60. Yetkin oyuncu %15,2 (temas açılışında %14,6) kaybeder, alt sınır %12. Yetkin sonucun örnekleme hatası yaklaşık ±0,6 puandır. Aralığı açan iki şey oldu: zor düşmanların hasarı tek büyük ve önceden görünen vuruşta toplandı, bir de kaçtığı için rastgele oyuncuyu daha az, peşine düşen yetkin oyuncuyu daha çok yoran Kayıtlı İspanyol Tüccarı eklendi.
3. **C3 botun gücüne bağlıdır.** Aynı bot her hamleyi 4 yerine 12 kez denerse zor düşmana karşı kaybı iki açılışta da %9,2'ye iner. Yani C3 bu botla geçer, daha güçlü botla **geçmez**. Yetkin bir insanın hangisine benzediğini bilmiyoruz.
4. **Normal düşman yetkin botu neredeyse hiç yenemez** (%0,2–0,4). C3 buna izin verir. Normal savaş geminin gövdesini, tayfasını ve barutunu yer; tehlikesi bir sonraki temasa yıpranmış girmektir. Oyun testinde fazla kolay görünürse bakılacak yer burasıdır.
5. **Asıl tehlike yıpranmış gemiyle gelir.** Gövde 22 ile zor düşmana giren yetkin bot başlangıç destesiyle %17, 18 kartlık desteyle %40 kaybeder. Tur dengesi bu satırlarla kurulmalıdır, sağlam gemi satırıyla değil.
6. **C3 ganimetin büyüklüğüne artık daha az bağlıdır ama bağımsız değildir.** Üç zor geminin ganimeti sıradan bir tüccarınki kadar olsaydı (100) kayıp kart açılışında %12,2, temas açılışında %11,3 olurdu; ikincisi alt sınırın biraz altındadır. Önceki sürümde iki donanma gemisinin ağırlığı tavanda (200) tutulmak zorundaydı; şimdi 150 ve 160. Tavanda yalnızca Kayıtlı İspanyol Tüccarı var.
7. **Gözdağı hâlâ en güvenli yoldur ama fark azaldı.** Önceki sürümde normal düşmana karşı gözdağı %98, top %84 idi. Şimdi gözdağı %94, top %90, rampa %88 (temas açılışında %91, %85, %86). Bunun için iki kart zayıflatıldı: Uyarı Atışı ateş mesafesinde Direnç −1 verir, takip mesafesinde −2; Kara Bayrağı Çek −3 yerine −2. Gözdağı ayrıca topun yarısı kadar barut harcar ve ganimeti ondan daha sağlam bırakır; ilk oyun testinde bakılacak ilk denge konusu yine budur.
8. **Tarzların zayıf olduğu düşman vardır.** Rampa destesi kalabalık Kayıtlı İspanyol Tüccarı'na, gözdağı destesi korvete ve aynı İspanyol gemisine karşı zorlanır. Rampa ve top desteleri doğrudan saldırdıkları Silahlı Tüccar Gemisi'ni altı savaştan birinde kaçırır; önce peşine düşmek daha iyi sonuç verir. Bu bilinçlidir; oyuncu teması seçerken destesini düşünmelidir.
9. **Başlangıç destesi Kayıtlı İspanyol Tüccarı'na karşı 18 kartlık destelerden iyi çıktı** (%64'e karşı %27–48). Bot, küçük destede Rampala ve Zapt Et'i daha çabuk bulur. İlk seferde zor temas yasaktır (`run.json`, `learning_voyage`); yine de ikinci seferde erken bir büyük vurgun mümkündür. Oyun testinde izlenmelidir.
10. **Her kart her desteye iyi gelmez.** Kartlar ve düşmanlar son kez değişmeden önce yapılan ölçümde, başlangıç destesine tek bir ödül kartından iki kopya eklemek çoğu zaman botu güçlendirmedi; aynı tarzdan beş kart eklemek normal düşmana karşı başarıyı artırdı. Reddetme seçeneği bu yüzden önemlidir. Bu ölçüm yeni veriyle tekrarlanmadı.
11. **Ölçülmeyenler:** kaçış destesiyle tam savaş, zabit güveninin kart bedeline etkisi, kart tekliflerinin tur boyunca nasıl birikeceği, kaçan türden bir geminin tetikte (`wary`) açılışı, işaret verme emrinin Konum etkisi, donanımların savaşa etkisi.
12. **Tayfa kaybı yüksektir.** Temas açılışında normal bir savaş desteye ve düşmana göre 0 ile 20 kişi götürür; ortalama yaklaşık 10. Kaybın çoğu göreve dönmezse oyuncu ikinci savaşta rampa yapamaz.
