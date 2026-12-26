# M0 3. Hafta Maddeler: Bağımsız Masa Denetimi

**7. tur kararı: REJECT.** 6. turun ret nedeni (R6-M1) ve yedi küçük bulgusu kapandı. Bütün hesaplar yine tuttu. Bir liman uğrağını baştan sona elle izleyince iki yeni ret nedeni çıktı:

- **R7-M1.** Sözleşme, hesabı yalnızca ganimet açar der. Oysa refakat ücreti, batık yükü ve önceki bölüşmeden kalan yük de bölüşülür. Bunların hesabını neyin açtığı ve hangi Maddeleri kilitlediği hiçbir yerde yazmaz.
- **R7-M2.** Limanda önce borç mu ödenir, önce yaralı mı? `04`, `05`, `07` ve `voyage.json` borç der. Defter sözleşmesi yaralı der. Defterin kuralları iki sırayı da reddeder. Sıra Adaleti değiştirir, Adalet de mürettebatın teklifini.

İkisi de birer paragrafla düzelir. Kanıt dosyalarına, tanımlara ve çatışma tablosuna dokunmak gerekmez.

## Denetçi ve yöntem

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım, bu rapordan başka dosyaya dokunmadım.
- **Tarih:** 2026-12-26, 7. tur.
- **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **Hesap.** Sözleşmenin metni değiştiği için bütün kanıt dosyalarını, sözleşmeye göre yazdığım yeni bir betikle yeniden oynattım. Projenin doğrulayıcısını ve önceki turların betiklerini kullanmadım. İlk denemede iki fark çıktı; ikisi de betiğimin hatasıydı (012'deki oylama bir düzey içeride durur). Düzeltince fark kalmadı. Betik 14 kasıtlı bozmanın 14'ünü yakaladı.
- **Defter.** R7-M2'yi 2. haftanın kendi doğrulayıcısına iki küçük örnek vererek sınadım.
- **Sıklık.** Tur simülatörünü değiştirmeden saydırdım: yetkin bot, 800 tur. Bunlar bot sayısıdır, insan sayısı değildir.
- **Doğrulayıcı.** `python3 tools/verify_m0_week3.py` tek tanı verir: henüz yazılmamış `docs/production/m0-week-3-scorecard.md`. Paketin 171 testi geçiyor. Doğrulayıcı R7-M1 ve R7-M2'yi görmez.
- **Ölçüt.** Bir programcıya yanlış iş yaptıran ya da iki kaynağı davranışta çeliştiren bulgu ret nedenidir. Söz ve cila değildir.
- **Sınır.** Beklenen sonuçlar girdilerle aynı dosyada durur, eski raporu da okudum. Kör bir hesap değildir.

## Kapsam

Karar şu baytlara bağlıdır. SHA-256 değerlerinin ilk 16 hanesi yazılıdır.

| Paketin dosyası | Önek | 6. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `d0293ea594b29068` | değişti |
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
| `docs/foundation/00-omurga.md` | `92b66f366a5529bf` |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `3c28c24120558ecd` |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `1cc37423a8df865d` |
| `docs/foundation/07-teknik-temel.md` | `524f3bff42681391` |
| `docs/foundation/08-gorsel-ses-arayuz.md` | `48691fc30907096e` |
| `docs/foundation/gelistirme-paketleri.csv` | `9549e256f361f4bc` |
| `docs/foundation/arayuz-taslaklari.html` | `f1455e1f63db13ee` |
| `prototypes/foundation/economy.json` | `69773527baee917a` |
| `prototypes/foundation/politics.json` | `8a0af30bfc6a5af4` |
| `prototypes/foundation/voyage.json` | `3f3a01ccecf509e8` |
| `prototypes/foundation/pressure.json` | `b1a5292c827d5a7c` |
| `prototypes/foundation/recovery.json` | `abe8218810476b78` |
| `prototypes/foundation/progression.json` | `7ca84ef708e9e349` |
| `prototypes/foundation/run.json` | `9216f01ab7f06be5` |
| `docs/design/game-flow-spec.md` | `b561861536b136cd` |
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
| 004 | Saf ret: oy listesi bozuk |
| 005 | 20–11 geçer |
| 006 | Çatışan teklif baştan ret; 23–8 geçer; geri çekme; limandan ayrılınca düşme; sıra 14 |
| 007 | 23–8 geçer |
| 008 | 8. vardiyada ret, 9'da 19–12 geçer |
| 009 | İhtiyat %10, kaptan 37 payın 4'ü; yaralı 5, 15, 30 |
| 010 | Üç alan; 33 blokluk liste ayrı durur |
| 011 saklama | Alındı Rooke ve oyuncuya |
| 011 rüşvet | Alındı Mercer, Rooke ve oyuncuya |
| 012 hesap | A hesabı eski Maddeyle bölünür (%10, 4/37), B yenisini okur (%25, 3/36) |
| 012 oylama | 16–16 kaptan kalır, sonra 21–11 geçer, sıra 20 |
| 013 | 21–12 kalır (63 < 66); 22–11 geçer (66 = 66) |
| 014 söz sayılıyor | 14–17 kalır, ikinci teklif liman sınırında ret |
| 014 söz sayılmıyor | 23–8 geçer, sıra 11 |
| 014 bozuk kayıt | Çatışan oylama ret, `ballot_refused`, aynı limanda yeni teklif, sıra 13 |
| 015 üç durum | 4 iş kapalı, 6 iş açık; hiçbiri durumu değiştirmez |

- **Toplam:** 15 dosya, 23 durum, 68 girdi, 55 kabul, 13 ret. Sözleşme bölüm 13 ile aynı.
- **Mürettebat teklifi (014):** Kaptan konuşmadan geçecek üç değişiklik var (19–12, 20–11, 23–8). 5.3'ün kuralı Mercer'a “Önce danışılır”ı verdirir. Dosya da böyle.
- **Kural ağı:** 72 beşliden 42'si geçerli, hepsi tek tek değişiklikle bağlı. “Ölçülü ceza” yokken kalan 28 de bağlı.
- **İçerik:** Kasadan para alan 32 seçeneği okudum. Memura giden iki ödeme `fact.bribe_from_chest` yazıyor, öbürleri rüşvet değil. İki ceza seçeneği (`event.fifth_of_september`, `event.candle_end`) `article_action` taşıyor; ikisinde de hep açık başka seçenek var.

## Bir liman uğrağının elle izi

Durum: 4. uğrak, 12. vardiya, beş kurucu Madde, Adalet −2 (bu seferde değişti, sönmez). Kasa boş. `04` 2.2'nin örneği: 640 satış, yaralılar 5 + 15.

| Adım | Hesap | Adalet | Kaynaklar aynı mı |
|---|---|---:|---|
| 1. Varış, Rooke'un denetimi, tutuklanma | Sönme yok | −2 | Evet |
| 2. Satış (`PortAccountPending`) | Kasa 640 | −2 | Evet |
| 3. Kesinti, demirleme, ganimet mürettebatı | −55, −10 | −2 | Evet |
| 4. Borç, sonra yaralılar | −20, `wounded_paid` | −1 | **Hayır: R7-M2** |
| 5. İhtiyat, donatım, bölüşme | 55, 6; 494 ÷ 37 = 13; kaptan 52; artan 13 | 0 | Evet; hesabı neyin açtığı **R7-M1** |
| 6. Garantili sahne, Rooke'un denetimi | Etkisi olmayan sahne varsayıldı | 0 | Evet |
| 7. Mürettebatın teklifi | 0 > −2, teklif gelmez | 0 | Evet |
| 8. Kaptan işleri (`PortActionPending`) | Limanın oy hakkı kaptanda | 0 | Evet; çöküş ekranının yeri **R7-D2** |

Karşılaştırılan yerler: sözleşme 5.3, `voyage.json` `port.order`, `04` 2.1, `05` 9.1, `07` TK-03 ve TK-04, `game-flow-spec` 7.1, iş paketleri M2-26 ve M2-27. Satış, bölüşme, sahne, denetim, teklif ve işlerin sırası hepsinde aynıdır. R6-M1 bu yüzden kapandı. Doğrulayıcı da artık bakıyor: durumu, komutu ya da sırayı kopyada bozunca her birinde hata verdi.

## Ret nedenleri

### R7-M1. Bir hesabı ne açar?

- **Yer:** Sözleşme 9.1, “Üç okuyucu” tablosu: ekonomi projeksiyonu “Ganimet alınıp hesabı açılınca” alınır. Bölüm 13'teki girdi tablosu da “Ganimet hesabı açılır” der. Defter sözleşmesi 9 aynıdır (“prize-secure/open-account boundary”), 012 de öyle.
- **Karşısında:**
  - `04` 2.4 refakate 185–250, batık aramaya 140–320 sekizlik verir. Tur simülatörü bu parayı böler; R1–R9 ölçümleri böyle yapıldı.
  - `run.json` son bölüşmede “şimdi açılan hesap”tan söz eder. O anda alınan ganimet yoktur.
  - `07` TK-03: “satılacak bir şey, açık hesap ve vadesi gelen ödeme … yoksa” hesap masası atlanır.
- **Sonuç.** Sözleşmeyi yazıldığı gibi kodlayan kişi refakatten dönen kaptana hesap açmaz. Bölüşme düğmesi gelmez, kaptan pay almaz, “harfiyen böl”ün +1 Adaleti yazılmaz ve mürettebatın teklifi başka çıkar.

| Cevapsız durum | Botun 800 turunda |
|---|---|
| Ganimet yokken yapılan bölüşme | 3.418 bölüşmenin 1.056'sı (%31); turların %77'sinde en az bir kez |
| Bölüşmeden sonra gemide kalan yük ya da tekne, sonraki limanda satılıyor | Turların %49'u |
| Bölünemeyen hesap açık kalıyor, üstüne yeni ganimet geliyor | Turların %25'i |

- **Örnek.** Bölüşmeden sonra dört birim yük kalır. Aynı limanda “Kaptanın riski” geçer. Yük sonraki limanda satılır, bölüşülecek 300 sekizlik çıkar. Eski görüntüyle ihtiyat 30, kaptan 28 alır; yenisiyle 15 ve 42. Hangisi olduğu yazmaz. Üçüncü durumda da `ChooseDivisionStance` hesap adı taşımadığı için iki hesap birden bölünemez.
- **Bir yan sonuç.** Tern Geçidi ne yük ne gemi alır. `07`nin “bölünebilir hesap” tanımı satış şartı aramaz. Kasasında eski parası olan kaptan orada, ganimeti satılmadan hesabını bölmek zorunda kalır; “satışı bitir” kapalıdır.
- **Önceki turlar da bu satırı okudu, fark etmedi.** 6. turda önerilen `FinishPortSales` hesabı limandan limana taşıyınca boşluk büyüdü.
- **Çözüm:**
  1. Sözleşme 9.1 tablosunda ekonomi satırı: “Hesap açılınca”. Altına şu paragraf: “**Hesap ne zaman açılır.** Aynı anda en çok bir hesap açıktır. Açık hesap yokken kumpanyaya giren ilk ganimet, yük ya da iş ücreti (refakat, batık arama, geçiş) hesabı açar. Hesap o andaki Madde görüntüsünü ve hak sahiplerini kilitler. Bölüşmeye kadar gelen her ganimet, yük ve ücret aynı hesaba girer; arada Madde değişmiş olsa da. Bölüşmeden sonra gemide satılmamış yük ya da tekne kaldıysa aynı kabulde yeni hesap açılır ve o andaki görüntüyü kilitler. Olayların verdiği küçük para hesap açmaz.”
  2. `economy.json` `share_blocks` içine aynı kural İngilizce, `account_rule` adıyla.
  3. `07` TK-03 “Bölünebilir hesap” maddesine: “Hesaba en az bir satış ya da ücret yazılmış olmalıdır.”
  4. Sözleşme 13'teki iki “Ganimet hesabı açılır” sözü “Hesap açılır” olur. `verify_neighbour_files` `account_rule` alanını arar.
- Bu kural simülatörün bugün yaptığıyla aynıdır, yeniden ölçüm istemez.

### R7-M2. Önce borç mu, önce yaralı mı?

- **Borç önce:** `04` 2.1 adım 4 ve 5 (“Sıra değişmez”), `05` 9.1, `07` (“masraf, borç, tazminat”), `voyage.json` “Pay fees, debts and wounds”, simülatör.
- **Yaralı önce:** `economy-ledger-contract.md` 8: yaralı alacağının önceliği 10, borcunki 20; vadesi gelenler “ascending priority” ile ödenir. M2-13'ün 3. ölçütü bunu ister: “Ödeme sırası öncelik ve kimliğe göredir.” `economy.json` `ledger_extension` da “Everything in version 1 still holds” der.
- **Kanıt.** 003'e 004'ün yaralı alacağını ekleyip 2. haftanın doğrulayıcısına verdim:

| Sıra | Doğrulayıcı |
|---|---|
| Borç, sonra yaralı | `OBLIGATION_ORDER_INVALID` |
| Yaralı, sonra borç | `STAGE_ORDER_INVALID` |

- Yani ikisi aynı limana denk gelirse defter iki sırayı da reddeder ve bölüşme hiç açılmaz. Bot turlarının %48'inde en az bir kez denk geliyor. Köken borcunun vadesi zaten ikinci limandadır.
- **Maddelere etkisi.** Kasa 40, ihtiyat 0, borç 30, alacaklar 5 ve 15, Adalet 0. Borç önce ödenirse 15'lik alacak kalır: `wounded_unpaid`, Adalet −3, teklif koşulu tutar. Yaralı önce ödenirse `wounded_paid`, Adalet +1, koşul tutmaz.
- **Çözüm:**
  1. `economy.json` `ledger_extension` içine `payment_order`: “Fees, then matured debts, then injury claims. The priority numbers of version 1 order payments inside one stage only.”
  2. Defter sözleşmesinin başındaki nota: “Borç ile yaralı alacağının sırası `ledger_extension.payment_order` içindedir.” (o belgenin dilinde)
  3. M2-13 ölçüt 3: “Önce vadeli borç, sonra yaralı alacağı; aynı aşamanın içinde öncelik ve kimlik sırası.”
- Yaralıyı öne almak da mümkündür, ama aşama sırasını, `04`ü ve simülatörü değiştirir.

## Düzeltilmesi iyi olanlar

Bunlar onayı engellemez.

| Kod | Dosya ve alan | Bulgu | Önerim |
|---|---|---|---|
| R7-S1 | Sözleşme 13; kanıt 012 | 012'de kaptan limanda önce oylatır, sonra aynı limanda A hesabını böler. Oyunda bölüşme oydan önce biter; bu sıra yalnızca hesap kapatmanın son bölüşmesinde görülebilir | “Burada görünmeyenler”e: “012'nin sırası oyunda yalnızca bölünemeyip açık kalmış hesapta, sonraki limanda ya da hesap kapatırken görülür; dosya yalnızca kilidi sınar” |
| R7-S2 | `verify_neighbour_files` | `SellCargo` `07`nin “Liman komutları” listesine geri konunca doğrulayıcı susuyor | O satırda `SellCargo` ve `ChooseDivisionStance` aransın |
| R7-S3 | `08` 13 ve 14.3 | `FinishPortSales` düğmesinin iki adı var: “satışı bitir” ve “Defteri kapat” | Her yerde “Satışı bitir” |

**Paketin dışında.** Madde kodunu yanlış yaptırmazlar, ama limanı kodlayanı durdururlar.

| Kod | Önem | Yer | Bulgu ve öneri |
|---|---|---|---|
| R7-D1 | önemli | `07` TK-03 `PortAccountPending`; `economy.json` `ledger_extension.guards` | Hesap masası `TakeLoan` ve `PayDebt` de kabul eder. Defterde ikisi 5. aşamadır, satış 4. aşama. Borç alıp sonra satan kaptanı doğrulayıcı `STAGE_ORDER_INVALID` ile reddetti. “Sakla” da ilk 5. aşama kaydından sonra yasaktır, ama ekran bunu yazmaz. `FinishPortSales` ile açık kalan hesap sonraki limanda aynı engele takılır. **Öneri:** `ledger_extension` içine: aşama sırası yalnızca hesabın kendi kayıtlarında aranır; borç alma, erken ödeme, sus payı, rüşvet, çöküş ve olay kayıtları hesabın dışındadır; açık kalan hesap sonraki limanda satış aşamasından sürer; “Sakla” yalnızca o bölüşmenin kesintisinden önce yazılır |
| R7-D2 | önemli | `voyage.json` `port.order`; `07` TK-03; `recovery.json` | Tutuklanma dışındaki liman çöküşlerinin (tayfa kıtlığı, barutsuzluk, borç, parasızlık, açlık, sakat gemi) hangi adımda açıldığı yazmaz. Üç çıkış Adaleti 2 oynatır (`press_men`, `captain_pays`, `settle_from_share`), yani teklifin önünde ya da arkasında olması sonucu değiştirir. Tayfası 16'nın altındaki kaptan, adam toplamadan ekrana düşebilir. **Öneri:** `port.order` 7. adımına ve `07`ye: “Tutuklanma dışındaki çöküş, mürettebatın teklifinden sonra, kaptan `DepartPort` isteyip durum hâlâ sürüyorsa açılır” |
| R7-D3 | küçük | `m0-week-2-economy-audit.md`, `m0-week-2-politics-audit.md`, `docs/superpowers/plans/2026-07-16-project-audit-desk-clickable-file-references.md` | Üç eski dosyada bir bilgisayarın tam klasör yolu yazıyor. Depo herkese açıktır | Yolu sil |

## Önceki bulguların durumu

| Kod | Durum | Dayanak |
|---|---|---|
| R6-M1 bölüşme ve teklifin sırası | **Bu tur kapandı** | `07` `PortAccountPending`, `FinishPortSales`, `PortSalesFinished`; M2-26 ve M2-27; yukarıdaki iz |
| R6-S1 “dört sürüm” | **Bu tur kapandı** | Sayı yerine bu rapora bağlantı |
| R6-S2 `debated` cümlesi | **Bu tur kapandı** | Sözleşme 13, bozuk kayıt ayrı yazılı |
| R6-S3 saklamanın dört yolu | **Bu tur kapandı** | Sözleşme 8.2, `politics.json`, `04` 3.4. İçerikte olguyu yazan tek seçenek listededir |
| R6-S4 ölenin payı | **Bu tur kapandı** | “Sonra açılan ilk hesap”: sözleşme 3.1, `economy.json`, `04` |
| R6-S5 kilit kaydı | **Bu tur kapandı** | Sözleşme 9.1; 012'deki alanlarla aynı |
| R6-S6 öğretici | **Bu tur kapandı** | Sözleşme 5.2, `voyage.json` `article_proposals_rule` |
| R6-S7 akış belgesi | **Bu tur kapandı** | `game-flow-spec` 7.1, 5. adım |
| R6-D1 Rooke'un fiyatı | **Bu tur kapandı** | `ConcealmentPricePending`, `AnswerConcealmentPrice` |
| R6-D2 kişi nasıl yaralanır | **Bu tur kapandı** | `politics.json` `named_crew_state`, `04` 4.6 |
| R3-M2 teklifin anı | Kapalı | R6-M1 ile birlikte |
| M1–M8, A1–A12 | Kapalı | Kanıtların yeniden oynatılması |
| R2, R3, R4 ve R5'in bütün öbür bulguları | Kapalı | Kanıtlar ve komşu dosya denetimi. Metin bulgularını tek tek yeniden okumadım |

## Masa denetiminin gösteremediği

- Oyuncunun Madde ekranını anlayıp anlamadığı, tahmini okuyup okumadığı.
- `[T]` sayılarının dengesi. Tur simülasyonu Madde değişikliği oynamıyor.
- Türkçe ve İngilizce Madde metinlerinin insana nasıl geldiği.
- “Ölçülü ceza”nın oylatmaya değip değmediği: iki olay bir turda hiç gelmeyebilir.
- Kodun bu kurallara uyacağı. Oyun kodu yok.
- Bu turda bakmadıklarım: savaş, harita, son sefer ve çizim belgeleri; Madde ekranının ölçüleri.
- Kör noktalar: denetçi de yazan da yapay zekâ ajanıdır. R7-M1'i altı tur görmedi; başka bir şey de kaçmış olabilir.

## Ret nasıl kalkar

1. Sözleşme 9.1, hesabı neyin açtığını ve kalan yükün hangi görüntüyü okuduğunu yazar; `economy.json` ve `07` aynı kuralı taşır (R7-M1).
2. Borç ile yaralı alacağının sırası tek yerde yazılır, defterin öncelik kuralı buna uyar (R7-M2).

Başka şart yok. Kanıt dosyaları değişmezse sonraki tur yalnızca bu ikisine bakabilir.

## Önceki turlar

Altısı da 26 Aralık 2026'da, eski sürümler üzerinde **REJECT** ile bitti. Hiçbirinde hesap hatası çıkmadı.

| Tur | Sözleşme öneki | Ret nedenleri |
|---|---|---|
| 1 | `eb49b2aaf7302f4f` | M1–M8, A1 |
| 2 | `3a9c34709d56087a` | R2-M1, R2-M2, R2-M3 |
| 3 | `de7115b86c1db4f7` | R2-M3, R3-M1, R3-M2, R3-M3 |
| 4 | `5688036d316cbfb1` | R2-M3, R3-M3 |
| 5 | `36aef55ce65d387c` | R5-M1, R5-M2 |
| 6 | `27cda460400cc80c` | R6-M1 |
