# M0 3. Hafta Maddeler: Bağımsız Masa Denetimi

**6. tur kararı: REJECT.** Paketin kendi dosyalarında hata bulmadım, bütün hesaplar tuttu. 5. turun iki ret nedeni de kapandı. Geriye tek neden kaldı ve paketin dışındaki bir dosyadadır:

- `07-teknik-temel.md`, mürettebatın Madde teklifini satıştan ve bölüşmeden **önce** cevaplatır. Sözleşme, bölüşmeden **sonra** ister (R6-M1). Bölüşme Adaleti değiştirir, teklifin gelip gelmeyeceğine de Adalet karar verir. Bu yüzden iki belge aynı limanda iki farklı oyun çıkarır.

Düzeltme `07` içinde bir durum satırı, bir komut satırı ve bir cümledir. Paketin dosyaları değişmezse sonraki tur yalnızca buna bakabilir.

## Denetçi ve yöntem

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım.
- **Tarih:** 2026-12-26, 6. tur. Rapor 21.30 dolayında yazıldı.
- **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **Hesap.** Bütün kanıt dosyalarını başlangıç durumundan, sözleşmenin metnine göre yazdığım yeni bir betikle yeniden oynattım. Projenin doğrulayıcısını ve önceki turun betiğini kullanmadım. Betiğim 12 kasıtlı bozmanın 12'sini yakaladı, yani “fark yok” sonucu boş değildir.
- **Karşılaştırma.** İkinci bir betik sözleşmeyi, üç kural dosyasını ve komşu dosyaları 312 noktada karşılaştırdı. Fark çıkmadı. R6-M1'i betik değil, liman sırasını elle izlemek buldu.
- **Doğrulayıcı.** `python3 tools/verify_m0_week3.py` tek tanı verir: henüz yazılmamış `docs/production/m0-week-3-scorecard.md`. Paketin 171 testi geçiyor. Doğrulayıcı R6-M1'i görmez, çünkü `07`nin durum tablosuna bakmaz.
- **Ölçüt.** Bir programcıya yanlış iş yaptıran ya da iki kaynağı davranışta çeliştiren bulgu ret nedenidir. Söz ve cila değildir.
- **Sınır.** Beklenen sonuçlar girdilerle aynı dosyada durur, eski raporu da okudum. Kör bir hesap değildir.

## Kapsam

Karar şu baytlara bağlıdır. SHA-256 değerlerinin ilk 16 hanesi yazılıdır.

| Paketin dosyası | Önek | 5. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `27cda460400cc80c` | değişti |
| `prototypes/articles/article-rules.json` | `cb6322c6a2092ce0` | aynı |
| `prototypes/articles/article-definitions.json` | `6df61d2494031012` | aynı |
| `prototypes/articles/conflict-matrix.json` | `914862cff03c0209` | aynı |
| `fixtures/001_…` | `5d23ca6b7715e301` | aynı |
| `fixtures/002_…` | `8bc947fddeaa4d2b` | aynı |
| `fixtures/003_…` | `efc207a02d5b8c5b` | aynı |
| `fixtures/004_…` | `e9e6de8324582240` | aynı |
| `fixtures/005_…` | `95d9c06dbf994eeb` | aynı |
| `fixtures/006_…` | `3e630f6350322a2b` | aynı |
| `fixtures/007_…` | `3daec2ec571a94a2` | aynı |
| `fixtures/008_…` | `82066e3b624db99e` | aynı |
| `fixtures/009_…` | `e3384a785e19e131` | aynı |
| `fixtures/010_…` | `189c89d37174212a` | aynı |
| `fixtures/011_…` | `9bcead4eba7b8fc2` | aynı |
| `fixtures/012_…` | `0a5374f4ccfad9c9` | aynı |
| `fixtures/013_…` | `ff0453f1650c2641` | aynı |
| `fixtures/014_…` | `512a2a7b98cc6309` | aynı |
| `fixtures/015_…` | `bd44e01128884d20` | aynı |

| Karşılaştırılan komşu dosya | Önek |
|---|---|
| `docs/foundation/00-omurga.md` | `c788d3d3d0c9546c` |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `4d52f2b006ef5bd9` |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `681623a4cca9cdfc` |
| `docs/foundation/06-zorluk-erisilebilirlik-gorunurluk.md` | `219eb2cabc41ff2a` |
| `docs/foundation/07-teknik-temel.md` | `aa84358a96c363c7` |
| `docs/foundation/09-uretim-ve-hazirlik.md` | `3a3102a73cdda3db` |
| `docs/foundation/gelistirme-paketleri.csv` | `1b614d3bbd0195ce` |
| `docs/foundation/arayuz-taslaklari.html` | `0ed2ec646555546c` |
| `prototypes/foundation/economy.json` | `740ceff0cc3b23fb` |
| `prototypes/foundation/politics.json` | `1ca14310b540479d` |
| `prototypes/foundation/voyage.json` | `e766ac2863cc5f7e` |
| `prototypes/foundation/pressure.json` | `5379b7b651a55dd7` |
| `prototypes/foundation/recovery.json` | `ebd93875602bf596` |
| `prototypes/foundation/progression.json` | `187022586b3b65c1` |
| `prototypes/foundation/run.json` | `0241efe9e88d6f19` |
| `prototypes/foundation/content/SCHEMA.md` | `40664a9d789d4ac2` |
| `docs/design/game-flow-spec.md` | `99f49b16ca9db663` |
| `docs/design/economy-ledger-contract.md` | `656156895059e863` |
| `docs/design/crew-politics-contract.md` | `d8ebbe0c7ef3617f` |

## Yeniden hesaplananlar

Her satırda benim sonucum dosyanınkiyle aynıdır: oylar, olaylar, sıra numaraları, son durum, projeksiyonlar, kabul, ret ve ret kodu.

| Durum | Benim sonucum |
|---|---|
| 001 kuruluş | Oy yok, 6 olay, revizyon 1 |
| 001 yaralı Maddesi | 29–4 geçer, sıra 10 |
| 002 | 19–12 geçer, sıra 10 |
| 003 | 16–16 kalır, revizyon yine ilerler, sıra 9 |
| 004 | Saf ret: Mercer iki kez, ölü Rooke bir kez sayılmış |
| 005 | 20–11 geçer |
| 006 | Çatışan teklif baştan ret; 23–8 geçer; geri çekme; limandan ayrılınca düşme; sıra 14 |
| 007 | 23–8 geçer |
| 008 | 8. vardiyada ret, 9'da 19–12 geçer |
| 009 | İhtiyat %10, kaptan 37 payın 4'ünü alır; yaralı 5, 15, 30 |
| 010 | Üç alan; 33 blokluk liste ayrı durur |
| 011 saklama | Alındı Rooke ve oyuncuya |
| 011 rüşvet | Alındı Mercer, Rooke ve oyuncuya |
| 012 hesap | A hesabı, yeni Madde yürürlükteyken eskisiyle bölünür (%10, 4/37). B hesabı yenisini okur (%25, 3/36) |
| 012 oylama | 16–16 kaptan kalır, sonra 21–11 geçer, sıra 20 |
| 013 bir eksik | 21–12 kalır (63 < 66) |
| 013 tam üçte iki | 22–11 geçer (66 = 66) |
| 014 söz sayılıyor | Gruplarsız liste ret, erken düşürme ret, doğru listeyle 14–17 kalır, ikinci teklif liman sınırında ret |
| 014 söz sayılmıyor | 23–8 geçer, sıra 11 |
| 014 bozuk kayıt | Çatışan oylama ret, `ballot_refused`, aynı limanda yeni teklif, sıra 13 |
| 015 üç durum | 4 iş kapalı, 6 iş açık; hiçbiri durumu değiştirmez |

- **Toplam:** 15 dosya, 23 durum, 68 girdi, 55 kabul, 13 ret. Sözleşme bölüm 13 ile aynı.
- **Mürettebat teklifi (014):** Kaptan konuşmadan geçecek üç değişiklik var: 19–12, 20–11, 23–8. 5.3'ün kuralı Mercer'a “Önce danışılır”ı verdirir. Dosya da böyle.
- **Kural ağı:** 72 beşliden 42'si geçerli, hepsi birbirine tek tek değişiklikle bağlı. “Ölçülü ceza” sunulmazken kalan 28 beşli de bağlı.
- **Dört kaynak:** Sözleşme, kural dosyası, tanımlar ve çatışma tablosu aynı şeyi söylüyor.
- **İçerik:** Kasadan para alan 32 seçeneği okudum. Memura giden iki ödeme de `fact.bribe_from_chest` yazıyor, öbürleri rüşvet değil. Geri dönüşü olmayan ceza yazan seçenek yok.
- **Taslak ekran:** Madde ekranındaki 28 ve 21 sekizlik, aynı dosyadaki son hesaptan doğru çıkıyor (281 ÷ 37 ve 252 ÷ 36).

## Ret nedeni

### R6-M1. Mürettebatın teklifi bölüşmeden önce mi, sonra mı?

- **Yer:** `docs/foundation/07-teknik-temel.md`, TK-03. “Bekleyen kararlar” tablosunun Port satırları ve “Mürettebatın Madde teklifi komut değildir” paragrafı.
- **Ne yazıyor:** `SellCargo` ve olağan bölüşmenin `ChooseDivisionStance` komutu yalnızca `PortActionPending` durumunda kabul edilir. Aynı bölüm, mürettebatın teklifi için “Cevap verilmeden `PortActionPending` açılmaz” der. Yani önce teklif, sonra satış ve bölüşme.
- **Karşısında:** Sözleşme 5.3: “bölüşme tutumu … o ana kadar işlenmiştir.” `voyage.json` `port.order`, `04` 2.1 ve `05` 9.1 de bölüşmeyi garantili sahneden ve tekliften önceye koyar. Tur simülatörü de önce böler.
- **Oyunda nasıl çıkar:** 4. uğrakta Adalet, sönmeden sonra −2'dir. Kaptan harfiyen böler; bu Adaleti 1 artırır.

| Sıra | Bakılan Adalet | Sonuç |
|---|---:|---|
| Sözleşme: önce bölüşme | −1 | Teklif gelmez. O limanın oy hakkı kaptanda kalır |
| `07`: önce teklif | −2 | Teklif gelir. 014'teki mürettebatla bu, kaptan konuşmadan 23–8 geçecek “Önce danışılır”dır. O limanın oy hakkı harcanır |

- **Ne kadar sık:** Harfiyen bölmek ve saklamak +1, yarıdan vazgeçmek +2, tamamından vazgeçmek +3 Adalet verir. Sekiz başlangıç değeri, beş tutum ve üç hesap durumunu denedim: 120 birleşimin 24'ünde iki sıra ayrı sonuç verdi. Kenar durumu değildir.
- **Yumuşak okuma da kurtarmıyor.** `PortActionPending`in varışta bir kez açıldığını varsayarsak, o durum bütün liman komutlarını kabul eder. Kaptan sahneyi beklemeden kendi Maddesini önerebilir. M2-27'nin 6. ölçütü bunu yasaklar. Garantili sahneyi neyin başlattığı da `07`de yazmaz.
- **Neden ret:** M1-10 bu tabloyu olduğu gibi tiplere çevirir. Eksik durum, liman ve Madde kodundan önce sabitlenir.
- **Bu satır 5. turda da vardı.** O tur teklifin sahneden sonra gelmesine bakmış, bölüşmeyle sırasını karşılaştırmamıştı.
- **Çözüm (`07`):**
  1. TK-03 tablosunda Port'a yeni durum: `PortAccountPending`. Kabul ettikleri: `SellCargo`, `TakeLoan`, `PayDebt`; bölünebilir hesap varsa `ChooseDivisionStance`, yoksa `FinishPortSales`. `PortActionPending` satırından `SellCargo` ve `ChooseDivisionStance` çıkar.
  2. Paragrafa şu cümle: “Varış sonuçları çözülünce `PortAccountPending` açılır; satılacak bir şey ve açık hesap yoksa atlanır. `ChooseDivisionStance` ya da `FinishPortSales` kabul edilince sırayla garantili sahne, Rooke'un denetimi ve mürettebatın teklifi işlenir. `PortActionPending` ondan sonra açılır.”
  3. TK-04 komut tablosuna `FinishPortSales`: parametresiz, M2. Bölünemeyen hesap açık kalır.
  4. `verify_neighbour_files` tabloda `PortAccountPending` satırını arasın.

## Düzeltilmesi iyi olanlar

Bunlar onayı engellemez.

| Kod | Dosya ve alan | Bulgu | Önerim |
|---|---|---|---|
| R6-S1 | Sözleşme, baştaki **Yetki** satırı | “Önceki dört sürümü reddetti” yazıyor; beş oldu, bu turla altı | Sayı yerine bu rapora bağlantı |
| R6-S2 | Sözleşme 13, girdi tablosunun altı | “Oylama reddedilirse … teklif `debated` aşamasında kalır” cümlesi, bozuk kayıttaki mürettebat teklifi için doğru değil; o teklif düşer (5.1) | “Bozuk kayıttaki mürettebat teklifi dışında” ekle |
| R6-S3 | Sözleşme 8.2; `politics.json` `fact.concealment_exposed` `when` | Saklamanın ortaya çıkması için iki yol sayılıyor. İki yol daha var: `last_actions` `open_the_books` ve `scene.clash_open_book` `bring_out_your_purse` | “Olguyu ne yazarsa yazsın kural aynıdır” de ve dört yolu say |
| R6-S4 | `economy.json` `share_blocks.dead_or_departed_named_crew`; sözleşme 3.1 | “Next snapshot” Madde görüntüsü diye okunabilir; o ancak oylamada yenilenir. Kayıp (`missing`) kişinin payı iki yerde de yazmıyor | “Ölen, kaybolan ya da ayrılan kişi bir sonraki **hesapta** çıkar” |
| R6-S5 | Sözleşme 9.1 | 012'nin son durumunda kilit kaydı `divided`, `eligible_weight`, `stage`, `outcome` alanlarını taşır; sözleşme bunları saymaz | Bir satırda say |
| R6-S6 | Sözleşme 5.2; `voyage.json` `first_run` | Yeni oyuncunun ilk turunda Madde önerisi ekranı 4. limanda açılır. Sözleşme yalnızca “ilk turdan açıktır” der | “Öğretici yalnızca ekranı erteler, kural açıktır” |
| R6-S7 | `game-flow-spec.md` 7.1 | Varış listesi satışı ve bölüşmeyi teklifin arkasındaki liman işlerine bırakır. Üstteki notla temel belgeler geçerli, yine de R6-M1'i besler | 5. adıma “sat, hesabı böl” ekle |

**Paketin dışında, denetim sırasında gördüklerim.** Madde kodunu yanlış yaptırmazlar ama bütün temellerin denetiminde bakılmalıdır.

| Kod | Yer | Bulgu |
|---|---|---|
| R6-D1 | `07` TK-03 ve TK-04; `economy.json` `concealment.warning` | Rooke'un fiyat ekranında “öde” ve “ödeme” düğmeleri var. `07`de ne bu ekranın bekleyen durumu ne de ödemenin komutu yazıyor |
| R6-D2 | `politics.json`, `voyage.json`, `progression.json`, sözleşme 6.1 ve 8.3 | Birçok kural bir ana karakterin ölmesini, kaybolmasını ya da ağır yaralanmasını okur. Hiçbir dosya bunun **nasıl olduğunu** yazmaz: savaş kaybı ve `injury` etkisi yalnızca adsız tayfayı sayar |

## Önceki bulguların durumu

| Kod | Durum | Dayanak |
|---|---|---|
| M1 iki katalog | Kapalı | `article-rules.json` yalnızca `catalog_files` taşır |
| M2 tanım biçimi | Kapalı | 12 tanım, 13'er alan |
| M3 görüntü biçimi | Kapalı | Bütün görüntüler 10 alan ve 13 terimle yeniden kuruldu |
| M4 olgu alanları | Kapalı | 011'de iki olgu, 21'er alan |
| M5 geçersiz başlangıç | Kapalı | Bütün başlangıç beşlileri çatışmasız |
| M6 ikinci teklif | Kapalı | 008'de ilk teklif oluşmadan reddedilir |
| M7 dosya adları | Kapalı | 001 ve 003 adları içerikle aynı |
| M8 kişi ve paylar | Kapalı | `economy.json` ve `politics.json` ile aynı |
| A1 kilitlenme | Kapalı | Sözleşme 5.1; 006 ve 014 |
| A2 üçte iki formülü | Kapalı | 013 |
| A3 eşiğin kaynağı | Kapalı | 012 oylama durumu |
| A4 zaman | Kapalı | `enter_article_boundary` |
| A5 ret kodları | Kapalı | Sözleşme 11 ile `diagnostic_precedence` aynı sırada |
| A6 iki tanımsız değer | Kapalı | `percentage_floor`, `strict_challenger` tanımlı |
| A7 yaralı hakkının yolu | Kapalı | Sözleşme 9.1; 009 |
| A8 zayıf sınama | Kapalı | 012 kilitteki görüntü kimliğine bakar |
| A9 biten teklif | Kapalı | Alan `null` olur |
| A10 kanıtın dağılımı | Kapalı | 011 alındıları |
| A11 tekrarlanan kimlik | Kapalı | Her görüntü kimliği tek içerik taşır |
| A12 Cole ve Rooke | Kapalı | Beş kişi her listede ya da gerekçesiyle dışarıda |
| R2-M1 tanık | Kapalı | Sözleşme 8.3; `witnesses` |
| R2-M2 sözün düştüğü süre | Kapalı | `watch < own_breach_watch + 6`; 003 ve 014 |
| R2-M3 `article_action` | Kapalı | `SCHEMA.md` 3.7 ve iki denetçi |
| R2-S1 rüşvetin görünürlüğü | Kapalı | Her yerde `witnesses_only` |
| R2-S7 `articles_upheld_at_cost` | Kapalı | `written_by: content_only` |
| R2-S11 `07` tabloları | **Bu tur kapandı** | Olaylar ve komut satırları sözleşmeyle aynı |
| R2-S12 liman sınırı | Kapalı | `one_resolved_ballot_per_port_call` |
| R2-S13 en küçük havuz | Kapalı | `current_total_blocks` |
| R2-S14 omurga | Kapalı | Bölüm 6.3 ve 10 |
| R3-M1 sahte bayrak | Kapalı | Sözleşme 8.1; 015 |
| R3-M2 teklifin anı | **`07` için yeniden açık** | Sahneden sonra olduğu her yerde aynı; bölüşmeden sonra olduğu `07`de değil (R6-M1) |
| R3-M3 rüşvetin kaynakları | Kapalı | Beş kaynak her dosyada aynı |
| R3-S1 eksik kanıtlar | Kapalı | 013, 014, 015 |
| R3-S2 girdi adları | Kapalı | Sözleşme 13 girdi tablosu |
| R3-S3 kişi seçimi | Kapalı | “Oyuncu kişi seçmez” |
| R3-S4 ayrılan tanık | Kapalı | `departed` |
| R3-S5 kanıtsız saklama | Kapalı | Sözleşme 8.2 |
| R3-S6 pay metni | Kapalı | Etki satırları yalnızca kaptanın payını yazar |
| R3-S7 oylanamayan teklif | Kapalı | `ballot_refused` |
| R3-S8 meydan okuma sayımı | Kapalı | 012 uyarı ve etkinleşmeyi sayar |
| R3-S9 güven adımının işareti | Kapalı | `trust_step_sign` |
| R3-S10 hep açık emir | Kapalı | `always_legal_order`: `avoid`, `avoid`, `engage` |
| R3-S11 özet ekranı | Kapalı | Ekran geçmiş ve kart açıldığını yazıyor |
| R4-S1 `ballot_refused` kanıtı | Kapalı | 014'ün üçüncü durumu |
| R4-S2 bedelin anı | Kapalı | `applied_at`; sözleşme 6.2 |
| R4-S3 Rooke'un denetimi | Kapalı | `checked_at` |
| R4-S4 bölen 48 | Kapalı | Sözleşme 6.1, kurallar ve `politics.json` |
| R4-S5 örnek | Kapalı | Sözleşme 6.4'te öneren kaptan |
| R4-S6 oylama sınırı | Kapalı | `maximum_ballots_per_port_call: 1` |
| R4-S7 iş paketleri | Kapalı | M2-17, M2-24, M2-27, M2-30, M2-32 |
| R4-S8 Madde sayısı | Kapalı | `09`: 12 yazılmış, 15 kalan |
| R4-S9 destek sözü | Kapalı | `kept_by_event`: `ArticleBallotResolved`, `support` |
| R5-M1 son bölüşmenin Maddesi | **Bu tur kapandı** | `run.json` 4. adım: açık hesap kilitlediği görüntüyü korur. Eski metni geri koyunca doğrulayıcı kalıyor |
| R5-M2 `ProposeArticle` alanı | **Bu tur kapandı** | `replaced_article_instance_id?`, yalnızca `replacement` ile. `?` silinince doğrulayıcı kalıyor |
| R5-S1 en küçük havuzun sözü | **Bu tur kapandı** | “Hesabın kendi görüntüsü”: `economy.json`, `04`, `07`, sözleşme |
| R5-S2 düşen teklifin komutu | **Bu tur kapandı** | `07` TK-03 ve sözleşme 5.1. Kalan söz pürüzü R6-S2 |
| R5-S3 uyarının aşaması | **Bu tur kapandı** | `politics.json` `warning_stage: challenge_pending`; sözleşme 5.2 |
| R5-S4 taslakta öneren | **Bu tur kapandı** | Öneren artık kaptan; “Geri çek” düğmesi var |
| R5-S5 dokuzuncu sefer | **Bu tur kapandı** | Beş Madde değişmez, yalnızca sayaç sıfırlanır |
| R5-S6 kapıda rüşvet | **Bu tur kapandı** | Kural kaldırıldı; `pressure.json` ve `04` aynı |

## Masa denetiminin gösteremediği

- Oyuncunun Madde ekranını anlayıp anlamadığı, tahmini okuyup okumadığı.
- `[T]` sayılarının dengesi: kaptanın sözü, üç vardiyalık bekleme, 4. uğrak, Adalet −2, zabit onayı. Tur simülasyonu Madde değişikliği oynamıyor.
- Türkçe ve İngilizce Madde metinlerinin insana nasıl geldiği.
- “Ölçülü ceza”nın oyunda nasıl işlediği: etiketli seçenek henüz yazılmadı.
- Kodun bu kurallara uyacağı. Oyun kodu yok.
- Kör noktalar: denetçi de paketi yazan da yapay zekâ ajanıdır. R6-M1'i önceki tur görmemişti; başka bir şey de kaçmış olabilir.

## Ret nasıl kalkar

`07` TK-03 ve TK-04, satışı ve bölüşmeyi garantili sahneden ve mürettebatın teklifinden önce kabul eden bir durum taşır (R6-M1). Başka şart yok.

## Önceki turlar

Beşi de 26 Aralık 2026'da, eski sürümler üzerinde **REJECT** ile bitti. Hiçbirinde hesap hatası çıkmadı.

| Tur | Sözleşme öneki | Ret nedenleri |
|---|---|---|
| 1 | `eb49b2aaf7302f4f` | M1–M8, A1 |
| 2 | `3a9c34709d56087a` | R2-M1, R2-M2, R2-M3 |
| 3 | `de7115b86c1db4f7` | R2-M3, R3-M1, R3-M2, R3-M3 |
| 4 | `5688036d316cbfb1` | R2-M3, R3-M3 |
| 5 | `36aef55ce65d387c` | R5-M1, R5-M2 |
