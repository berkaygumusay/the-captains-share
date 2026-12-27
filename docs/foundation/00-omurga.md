# Omurga: Captain's Share temelleri

**Tarih:** 2026-12-26
**Yetki:** Kullanıcı 26 Aralık 2026'da kilitli on kararı onayladı ve temelleri tamamlama sürecinin yönetimini devretti. Buradaki yeni kararlar bu devirle alındı; kullanıcı tek tek onaylamadı. Kayıtta `By delegated authority on 2026-12-26` ifadesiyle ayrılırlar.
**Kural:** Bu klasördeki her belge bu omurgaya uyar. Çelişki varsa önce burası düzeltilir.

## 1. Değişmeyen on karar

1. Gerçekçi ama kurgusal 1716–1718 Atlantik'i.
2. Yalnızca iki kayıp: `sunk_in_combat`, `deposed_by_vote`.
3. Tek aktif gemi, filo yok.
4. Tam beş ana siyasi karakter: Mercer, Shaw, Baptiste, Cole, Rooke.
5. Savaşta ıska yok, düşmanın o turki niyeti tam görünür.
6. Başarılı tur 75–110 dakika, 5–7 sefer.
7. Turlar arasında kalıcı güç yok; yalnızca yeni seçenek açılır.
8. Oyun içinde canlı yapay zekâ yok; görseller önceden üretilir, elle düzeltilir, kaynağı kaydedilir.
9. Diyalog hazır seçeneklerle; serbest yazma yok.
10. Hedef içerik: 3 bölge, 6 liman, 144 olay, 24 zincir, 20 temas, 108 kart, 14 düşman, 27 Madde, 32 ekipman.

## 2. Hangi dosya neyin sahibi

| Konu | Mekanik (nasıl işler) | Sayılar ve içerik |
|---|---|---|
| Savaş | `docs/design/combat-rulebook.md` | `prototypes/foundation/combat/` |
| Ekonomi | `docs/design/economy-ledger-contract.md` | `prototypes/foundation/economy.json` |
| Siyaset | `docs/design/crew-politics-contract.md` | `prototypes/foundation/politics.json` |
| Maddeler | `docs/design/articles-contract.md` | `prototypes/articles/article-definitions.json`, `conflict-matrix.json`, `article-rules.json` |
| Tempo | `docs/design/run-pacing-contract.md` | `prototypes/foundation/run.json`, `voyage.json` |
| Baskı ve toparlanma | `04-ekonomi-siyaset-baski.md` | `prototypes/foundation/pressure.json`, `recovery.json` |
| Savaş sonrası emir | `04-ekonomi-siyaset-baski.md` 2.6 | `voyage.json` `aftermath_orders` |
| Ganimet gemisine ne olur | `04-…` 2.7 | `economy.json` `prize_disposition` |
| Beş kişiden birinin yaralanması ve ölümü | `04-…` 4.6 | `politics.json` `named_crew_state` |
| Kart teklifi, talim, kart çıkarma, donanım | `05-…` 13 | `progression.json` `deck`, `training`, `equipment` |
| Limanda hesap: ne açar, ne zaman bölünür, ödeme sırası | `04-…` 2.1 | `economy.json` `share_blocks` (`account_rule`, `divisible_rule`), `fees` (`rule`), `ledger_extension` (`payment_order`, `journal_rule`) |
| İlerleme, zorluk, erişilebilirlik | `05-…`, `06-…` | `prototypes/foundation/progression.json`, `difficulty.json`, `accessibility.json` |
| Metin ve karakterler | `01-…`, `02-…` | `prototypes/foundation/content/` (biçim: `SCHEMA.md`) |
| Renk ve ölçü | `08-gorsel-ses-arayuz.md` | `prototypes/foundation/ui-tokens.json` |

M0'ın eski örnek verileri (`prototypes/combat`, `economy`, `politics`) **donmuş kanıttır**: kuralların çelişmediğini gösterir, oyunun dengesi değildir. Oyunu kodlayan kişi sayıları `prototypes/foundation/` altından, Madde tanımlarını `prototypes/articles/` altındaki üç dosyadan alır. `prototypes/articles/fixtures/` kural kanıtıdır, içerik değildir. Eski `[T]` sayıları burada değişir, `[P]` kuralları yalnızca sahibin kararıyla değişir; savaşta bugüne kadar değişenler DEC-COMBAT-038, 039 ve 041'dir.

## 3. Çözülmesi gereken sorunlar

Eski veriler simülasyonla sınandı. Simülatör projenin yedi örnek savaşını birebir tekrarladı.

| Kod | Sorun | Çözüm yönü |
|---|---|---|
| S1 | Tüccar koşulsuz teslim oluyor; hiçbir şey yapmamak kazandırıyor | Teslim yalnızca Direnç düşünce |
| S2 | Savaşta batma riski yok denecek kadar az; fırkateyn yaklaşamıyor | Her düşmanın mesafe ve baskı planı olur |
| S3 | Hazırlık, Tayfa, Arma ve Direnç hiçbir şeyi etkilemiyor | Bölüm 4.2 |
| S4 | Savaş sonsuza kadar sürebiliyor | Bölüm 4.3 |
| S5 | Güveni neyin değiştirdiği yazılmamış; dört sütun oya girmiyor | Bölüm 5 |
| S6 | Kaçış, oylamada tanığa kaptan lehine +3 veriyor (ters işaret) | Bölüm 5 tablosu |
| S7 | Oy tahmini kesin oyları belirsiz gösteriyor | Bölüm 5.3 |
| S8 | Kazanma eşiği ve fiyat yok; pay birimi belirsiz | Bölüm 6 |
| S9 | Bölüşme anında oyuncu kararı yok | Bölüm 6.3 |
| S10 | Siyaset vardiyaların %10'u; sahne hedefi yok | Bölüm 7 |
| S11 | Turda en fazla bir resmî meydan okuma; atlatan dokunulmaz oluyor | Bölüm 5.4 |
| S12 | Kraliyet Baskısı ve toparlanma yolları tanımsız | Bölüm 8 |

## 4. Savaş

### 4.1 Teslim olmak batmaya bağlanır
`ConcedeBattle` kilitli kurala göre her zaman mümkündür; dikkatli oyuncu her batıştan teslim olarak kaçabilir. Bu bir açık değil, oyunun ana gerilimi olacak: **teslim olmak gemiyi kurtarır, kaptanlığı yakar.** İlk teslim ağır yara açar, aynı turdaki ikinci teslim neredeyse kesin meydan okuma doğurur. Oyuncu bazen batma riskini bilerek alır.

### 4.2 Ölü değerler canlanır
- **Hazırlık ≤ 3:** o tur Komuta 3 yerine 2.
- **Arma ≤ 6:** turda en fazla 1 kaçış ilerlemesi. **Arma 0:** kaçış ilerlemesi yok.
- **Tayfa ≤ 24:** rampa kartları oynanamaz. **Tayfa ≤ 12:** el 5 yerine 4.
- **Rampa bedeli:** başarılı rampa, düşman tayfasının altıda biri kadar (yukarı yuvarlanır) kendi tayfana mal olur. Bu kayıp yaralı tazminatına dönüşür.
- **Düşman Direnci:** gövde ve tayfa hasarı, uyarı ateşi ve gözdağı kartlarıyla düşer. Teslim talebi Direnç eşiğinin altında kabul edilir.

Bunlar kural kitabının 2. adımındaki görünür sistem koşulları olarak yazılır; gizli etki yoktur.

### 4.3 Savaş biter
8. turdan başlayarak "Hava kararıyor" koşulu her tur iki tarafa da 1 kaçış ilerlemesi verir. Yeni bir sonuç türü eklenmez.

### 4.4 Deste
Başlangıç destesi 13 kart kalır. Vazgeçilmeyen her temas desteyi kullanır: tam savaş olmayan temaslar en çok 3 turluk kovalamacadır. Seni kovalamayan bir gemiden vazgeçmek kovalamaca açmaz, yalnızca bir olgu yazar. Tur sonunda sağlıklı deste 18–22 karttır.

## 5. Siyaset

### 5.1 Zincir
`Olay → sütun değişir → değeri o sütun olan karakterin güveni değişir → karakterin grubu liderine doğru kayar → oy`. Her halka oyuncuya görünür ve "neden değişti?" ile açılabilir.

| Karakter | Değerleri | Etkilediği grup |
|---|---|---|
| Elias Mercer, serdümen | Adalet, Denizcilik | Güverteciler |
| Gideon Shaw, baş topçu | Cesaret, Talih | Topçular |
| Isaac Baptiste, cerrah | Adalet, Cesaret (ters: boş yere can harcanınca düşer) | Yaralılar ve yeni katılanlar üzerinden güverteciler |
| Ansel Cole, marangoz | Denizcilik | Zanaatkârlar |
| Thomas Rooke, kâtip | Talih | Grup etkilemez; kanıtı elinde tutar |

### 5.2 Yön kuralları
- Kaçmak: Cesaret düşer; gemiyi veya canı kurtardıysa Denizcilik artar. Kaptan lehine otomatik oy **vermez**.
- Teslim: Cesaret ve Talih sert düşer.
- Adil bölüşme, tazminat ve tutulan söz: Adalet artar. Saklama ortaya çıkarsa Adalet çöker.

### 5.3 Oy
Puan = güven + değer verdiği iki sütunun etkisi + dertler + söz geçmişi. Puan ≥ 1 kesin kaptan, ≤ −2 kesin rakip, −1 ve 0 kararsız. Kararsızda pay −1, 0 veya +1; sonuç ≥ 0 ise kaptan. Böylece tahmin yalnızca gerçekten belirsiz oyları belirsiz gösterir. Eşitlikte kaptan kalır.

### 5.4 Meydan okuma
Turda normalde bir, sekiz seferlik her dönemde en fazla iki resmî meydan okuma olur. Olağan uzunluktaki tur tek dönemdir; dönem kuralı yalnızca uzatılan turu kilitlenmekten korur. Atlatılan oylamadan sonra en az 6 vardiya geçmeden yeni uyarı gelmez. Kazanmak dertleri silmez.

## 6. Ekonomi

### 6.1 Ölçek
Para birimi sekizlik (`piece_of_eight`). Pay kişi başı değil, **pay bloğu** üzerinden bölünür: güverteciler 10, topçular 7, zanaatkârlar 5, serdümen 3, diğer dört ana karakterin her biri 2, kaptan 4. Kaptan oranı temel Maddelerle yaklaşık %11'dir (37 payın 4'ü). En cömert kaptan Maddesiyle %15,4 olur (39 payın 6'sı); Mercer öldüyse en çok %16,7'ye çıkar (36 payın 6'sı).

### 6.2 Kazanma eşiği
Kaptanın payı eşiği **normal zorlukta yaklaşık 100 sekizlik**. Yetkin bir oyuncu 5. sefer civarında ulaşır. Kesin sayı simülasyonla belirlenir.

### 6.3 Bölüşme bir karardır
Maddeler oranı hesapladıktan sonra oyuncu tek bir tutum seçer:
- **Harfiyen böl:** beklenen sonuç.
- **Payından vazgeç:** kendi payının yarısı veya tamamı ortak paya gider; Adalet artar.
- **Birini ödüllendir:** kendi payından bir karaktere verir; o sevinir, rakibi kıskanır.
- **Sakla:** satışın ve iş ücretinin bir kısmı kayda girmez. Kazanç büyüktür; Rooke kanıtı görür, konuşup konuşmayacağı ilişkiye bağlıdır. Saklama anında ihlal yazılmaz. Saklama **ortaya çıkınca** ve o gün yürürlükteki davranış Maddesi saklamayı yasaklıyorsa `conceal_prize` ihlali doğar.

## 7. Tempo

6 sefer, sefer başına 4 vardiya, toplam 24. Yeni karışım: yazılmış olay veya temas %45, sakin vardiya %20, gözlem %15, mürettebat siyaseti %20. Ayrıca her liman uğrağında garantili bir mürettebat sahnesi vardır; tur başına yaklaşık 10 siyasi sahne, karakter başına 2. Yeni içerik kalemi: **mürettebat sahnesi, hedef 40, taban 30.** Ajanların bu listeye eklediği öbür hedefler gözlem 30, toparlanma sahnesi 14 ve kapanış 24'tür; dördü de sahibin itirazına açıktır ve on kararın sayılarını değiştirmez.

## 8. Kraliyet Baskısı ve toparlanma

- Baskı 0–20 arası tek sayı, beş aşama: Fısıltı, İlan, Devriye, Ödül, Abluka. Turu asla doğrudan bitirmez.
- Zamanla, saldırıyla ve ortada bırakılan tanıkla artar; rüşvet, gözden kaybolma ve bağışlanmayla azalır.
- Kazanma eşiği aşıldıktan sonra yapılan her fazladan sefer baskıyı hızla artırır; sonsuz biriktirme kârsızdır.
- Her çöküş durumunun (açlık, tayfa kıtlığı, beş parasızlık, borç, barutsuzluk, tutuklanma, sakat gemi) en az iki pahalı çıkışı olur. Üçüncü bir kayıp yoktur.

## 9. Kabul ölçütleri

**Savaş**
- C1. Hiçbir şey yapmamak hiçbir düşmana karşı kâr ettirmez.
- C2. Rastgele oynayan, tam sağlıkla, normal düşmana karşı %5–25 batar veya teslime mecbur kalır; zor düşmana karşı %25–60.
- C3. Yetkin oyuncu normal düşmana karşı en çok %12, zor düşmana karşı %12–40 batar veya teslim olur.
- C4. Yetkin oyuncunun savaşı ortanca 6–9 tur sürer; %95'i 12 turu geçmez.
- C5. En az üç deste tarzı (rampa, top, gözdağı) normal düşmana karşı birbirine 20 puandan yakın başarı verir.
- C6. Her değer en az bir kural tarafından okunur ve en az bir kart veya düşman tarafından değiştirilir.

**Tur**
- R1. Yetkin ve dengeli oyuncu %45–55 kazanır.
- R2. Rastgele oyuncu %5–25 kazanır. Bu bot kartlarını rastgele oynamaz ve birkaç zarı düz değildir (`run.json` `acceptance` içindeki `R2_definition`).
- R3. Tek boyutlu hiçbir tarz (açgözlü, korkak, savaşçı, mürettebatı memnun eden) %60'ı geçmez.
- R4. Yetkin oyuncunun kayıplarında iki kayıp türünün her biri en az %25'tir.
- R5. Eşiği aştıktan sonra fazladan sefer yapmak kazanma ihtimalini düşürür.
- R6. 10.000 turda kilitlenme veya üçüncü kayıp yok.
- R7. Başarılı turların ortancası 6 sefer, aralığı 5–7.
- R8 ve R9 sonradan denge çalışmasıyla eklendi; tanımlarının sahibi `run.json` içindeki `acceptance` bölümüdür. Oradaki R10 (6. sefere kadar meydan okuma uyarısı gören turların payı) ölçüt değildir, yalnızca raporlanır.

## 10. Ortak veri dili

İçerik dosyaları kapalı bir sözlük kullanır; kod yalnızca bunları tanır.

**Metin:** `{"tr": "...", "en": "..."}`. Kaynak dil İngilizce, Türkçe ilk günden tam destekli.

**Koşul:** `{"state": "...", "operator": "equals|not_equals|less_than|less_than_or_equal|greater_than|greater_than_or_equal", "value": ...}`

**Durum yolları:** `ship.hull`, `ship.rigging`, `ship.crew`, `ship.readiness`, `ship.provisions`, `ship.powder`, `company.cash`, `company.reserve`, `company.debt`, `captain.share`, `pressure.value`, `pressure.stage`, `pillar.<fairness|fortune|courage|seamanship>`, `trust.<crew.*|cohort.*>`, `alive.<crew.*>`, `flag.<id>`, `run.voyage`, `run.watch`, `route.region`, `route.tag`. `pressure.stage` 1–5 arası tam sayıdır. `route.tag` bir kümedir: `equals` "etiket var" demektir. `captain.share` yasal pay ile saklı kesenin toplamını okur; bedeli de ikisi birlikte öder, önce kese. Bayraklar her yerde tam adıyla yazılır (`flag.buoy_robbed`).

**Etkiler:**

| `op` | Alanlar |
|---|---|
| `resource` | `target` (yukarıdaki `ship.*`, `company.*`, `captain.share` yolları), `delta` |
| `pillar` | `pillar`, `delta` |
| `trust` | `who`, `delta` |
| `pressure` | `delta` |
| `promise` | `id`, `to`, `due_watches`, `text`; isteğe bağlı `text_first_run` (ilk turun metni, yalnız kökende) |
| `resolve_promise` | `id`, `result` (`kept` veya `broken`) |
| `grievance` | `definition`, `owner`, `severity` (1–5) |
| `resolve_grievance` | `definition` |
| `fact` | `id`, `visibility` (`public`, `witnesses_only`, `private`, `record_only`) |
| `flag` | `id`, `value` |
| `schedule` | `kind` (`event`, `crew_scene`, `contact`), `id`, `after_watches` |
| `card` | `action` (`add`, `remove`), `id` |
| `injury` | `count`, `grade` (`treatment`, `incapacitation`, `permanent_loss`) |
| `cargo` | `units`, `value`; isteğe bağlı `cargo_class` (yazılmazsa `ship_stores`) |

Seçeneğin ve riskin `deaths` alanı (1–4) etki değildir: yalnızca turun ölü sayısını artırır (`SCHEMA.md` 3.7).

**Kimlikler:** `crew.mercer`, `crew.shaw`, `crew.baptiste`, `crew.cole`, `crew.rooke`; `cohort.deckhands`, `cohort.gunners`, `cohort.artisans`; `event.<slug>`, `scene.<slug>`, `contact.<slug>`, `card.<slug>`, `enemy.<slug>`, `port.<slug>`, `region.<slug>`, `equipment.<slug>`, `background.<slug>`, `recovery.<slug>`, `chain.<slug>`, `observation.<slug>`, `epilogue.<slug>`, `fact.<slug>`, `grievance.<slug>`, `promise.<slug>`, `flag.<slug>`, `ambition.<slug>`, `command.<slug>`, `port_action.<slug>`, `aftermath.<slug>`, `term.<slug>` (sözlük). Hepsi küçük harf ve alt çizgi.

**Madde kimliği** ayrı biçimdedir: `article.<bölüm>.<slug>.v<sürüm>`, örneğin `article.prize.deep_chest.v1`. Bölüm adı `prize`, `welfare`, `governance`, `command` ya da `discipline` olur. Tanımların sahibi `prototypes/articles/article-definitions.json` dosyasıdır; kod kimliğin yazılışından anlam çıkarmaz.

**İşleyici kimliği** (`handler`), etkisi bu sözlüğe sığmayan ve cümleyle yazılmış bir kuralın koddaki adıdır. İçerik kimliği değildir; listesini `07` TK-07 anlatır. Bir `handler` durduğu nesnenin bütün kural cümlelerini kapsar; kökte tek başına duran cümlenin kimliği dosyanın `handlers` tablosundadır. Hiçbirinin kapsamında olmayan İngilizce cümle yalnızca açıklamadır.

**Donanım ve geçmiş etkileri:** `progression.json` ayrıca `maximum`, `linked_card`, `combat_start`, `chase_start` ve `rule` etkilerini kullanır. Bunlar yalnızca o dosyada geçerlidir; içerik yazarları kullanamaz.

**Tarih sözlüğü:** 1716–1718 Kraliyet Donanması'nda kotra ve deniz piyadesi yoktur. Donanmanın küçük gemisi `enemy.hired_sloop` (Kiralık Donanma Şalopası / Navy Hired Sloop), askerleri "tüfekçi"dir.

## 11. Belge haritası

| Dosya | İçerik |
|---|---|
| `01-dunya-ve-hikaye.md`, `02-karakterler.md` | Dünya, hikâye, karakterler, dil |
| `03-savas.md` | Savaş dengesi ve kartlar |
| `04-ekonomi-siyaset-baski.md` | Para, güven, oy, baskı, toparlanma, tur dengesi |
| `05-sefer-olay-ilerleme.md` | Vardiya, olay seçici, ilerleme, öğretici |
| `06-zorluk-erisilebilirlik-gorunurluk.md` | Zorluk, erişilebilirlik, bilgi görünürlüğü |
| `07-teknik-temel.md` | Teknik kararlar ve ilk kodlama paketleri |
| `08-gorsel-ses-arayuz.md`, `arayuz-taslaklari.html` | Sanat yönü, ekranlar, ses |
| `okuma/ilk-parti.md` | Sahibin okuyacağı ilk metinler; veriden üretilir, elle düzeltilmez |
| `09-uretim-ve-hazirlik.md`, `gelistirme-paketleri.csv`, `sablonlar/` | İş sırası, riskler, hazırlık kararı, paket listesi, formlar |
| `ilk-dilim-varlik-listesi.csv`, `tarih-denetimi.md` | İlk dilimin varlıkları; tarih iddialarının kaynağı |

**Depo herkese açıktır.** Proje sahibi 26 Aralık 2026'da böyle karar verdi; bu karar devirle alınmadı. Neyin depoya hiç girmeyeceği `09` Bölüm 7.1'de, özel klasörün düzeni `08` Bölüm 11.2'dedir.
