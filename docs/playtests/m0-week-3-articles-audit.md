# M0 3. Hafta Maddeler: Bağımsız Masa Denetimi

**8. tur kararı: REJECT.**

7. turun iki ret nedeni ve altı küçük bulgusu kapandı. Bütün hesaplar yine tuttu. Üç liman uğrağını baştan sona izleyince, hesabı neyin açtığını anlatan yeni kuralın iki yerde yarım kaldığı görüldü:

- **R8-M1.** Yeni kural, refakat ücretinin de hesap açtığını söyler. Böyle bir hesapta “Sakla” açık mı? `07` ve tur simülatörü evet der. `economy.json` içindeki defter bekçisi, `04` ve `08` hayır der, çünkü satış yoktur.
- **R8-M2.** Ganimetten çıkan donanım ambarda kalırsa yeni hesap açılır mı? Bir yerde “yük ya da tekne”, başka yerde “artan mal” yazar. İkinci okuyuşta yeni geçen Madde sonraki ganimete işlemez.

İkisi de birkaç cümleyle düzelir. Kanıt dosyalarına, tanımlara ve çatışma tablosuna dokunmak gerekmez. Bot ölçümünü yinelemek de gerekmez.

## Denetçi ve yöntem

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım, bu rapordan başka dosyaya dokunmadım.
- **Tarih:** 2026-12-27, 8. tur.
- **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **Hesap.** Bütün kanıt dosyalarını sözleşmeye göre yazdığım yeni bir betikle yeniden oynattım. Projenin doğrulayıcısını ve önceki turların betiklerini kullanmadım. Fark çıkmadı.
- **Betiğin sınanması.** Dosyalarda 3.412 değeri tek tek bozdum. Beklenen sonuçlardaki 1.675 bozmanın hepsini yakaladı. Girdilerdeki 1.737 bozmanın 357'sini yakalamadı; çoğu etiket adı ya da zaten reddedilen bir girdinin alanıdır.
- **Sıklık.** Tur simülatörünü değiştirmeden saydırdım: yetkin bot, 800 tur. Bunlar bot sayısıdır, insan sayısı değildir.
- **Doğrulayıcı.** `python3 tools/verify_m0_week3.py` tek tanı verir: henüz yazılmamış `docs/production/m0-week-3-scorecard.md`. Paketin 171 testi geçiyor. Doğrulayıcı R8-M1 ve R8-M2'yi görmez.
- **Ölçüt.** Önceki turlarla aynı. Bir programcıya yanlış iş yaptıran ya da iki kaynağı davranışta çeliştiren bulgu ret nedenidir. Söz ve cila değildir.
- **Sınır.** Beklenen sonuçlar girdilerle aynı dosyada durur, 7. turun raporunu da okudum. Kör bir hesap değildir.

## Kapsam

Karar şu baytlara bağlıdır. SHA-256 değerlerinin ilk 16 hanesi yazılıdır.

| Paketin dosyası | Önek | 7. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `6aa889e014791ea7` | değişti |
| `prototypes/articles/article-rules.json` | `833c15bc73670207` | değişti |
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
| `docs/foundation/00-omurga.md` | `c4e351eebea7d067` |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `1964cb655b40f924` |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `de332efdc489844a` |
| `docs/foundation/07-teknik-temel.md` | `643133a7a274e389` |
| `docs/foundation/08-gorsel-ses-arayuz.md` | `36c8d1594896c9de` |
| `docs/foundation/gelistirme-paketleri.csv` | `7a624d050e36ac12` |
| `docs/foundation/arayuz-taslaklari.html` | `76695141af10dd7b` |
| `prototypes/foundation/economy.json` | `287a7eddfc8ad2e0` |
| `prototypes/foundation/politics.json` | `496ffb0ce6371e21` |
| `prototypes/foundation/voyage.json` | `414eab1729480a79` |
| `prototypes/foundation/pressure.json` | `a2d93416b3118146` |
| `prototypes/foundation/recovery.json` | `daab45717468f4a3` |
| `prototypes/foundation/progression.json` | `76b2baa03cb21a45` |
| `prototypes/foundation/run.json` | `56a8a69406657ea1` |
| `docs/design/game-flow-spec.md` | `fb2f6cb03eb854a4` |
| `docs/design/economy-ledger-contract.md` | `e22e41c7e562b306` |
| `docs/design/crew-politics-contract.md` | `fae502cf93aebbc5` |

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
- **Kural ağı:** 72 beşliden 42'si geçerli, hepsi tek tek değişiklikle bağlı. “Ölçülü ceza” yokken kalan 28 de bağlı. Çatışma tablosunun 144 hücresi sözleşme 7 ile aynı.
- **Yeni satır (`support_own_gain`):** Kaptanın payını değiştiren altı geçişin hepsinde bedel doğru: pay azalınca Adalet +1, artınca −2. `article-rules.json`, `politics.json`, sözleşme 6.2, `04`, `08` 15.4, M2-17 ve M3-19 aynı sayıyı yazar. −2 güven zincirinden geçince Mercer ve Baptiste 1'er düşer; `04` bunu da yazar.

## Üç liman uğrağının elle izi

Üçü de sözleşme 5.3 ve 9.1, `voyage.json` `port.order`, `economy.json`, `04` 2.1, `05` 9.1, `07` TK-03 ve TK-04, `game-flow-spec` 7.1 ve iş paketleri M2-13, M2-15, M2-26, M2-27 üzerinden izlendi.

| Adım | 1. Ganimet ve iki yaralı | 2. Yalnız refakat ücreti | 3. Kalan yük, borç, bir yaralı |
|---|---|---|---|
| Başlangıç | Kasa 0, ihtiyat 60, Adalet −2 | Kasa 0, ihtiyat 40, Adalet −2 | Kasa 10, ihtiyat 30, Adalet 0 |
| Hesabı ne açtı | Gemi alınınca, denizde | Varışta ücret (240'ın %75'i, 180) | Önceki bölüşme, oydan önce |
| Gelir | 640 | 180 | 300 |
| Masraf | 55 + 10 | 14 + 4 | 24 + 4 |
| Vadeli borç, sonra yaralı | —, 5 + 15 | —, — | 48, 5 |
| İhtiyat, donatım | 55, 6 | 16, 22 | 22, 14 |
| Bölüşülen | 494 ÷ 37 = 13 | 124 ÷ 37 = 3 | 193 ÷ 37 = 5 |
| Kaptana | 52 | 12 | 20 (yeni Maddeyle 30 olurdu, yanlış) |
| Adalet, sonunda | 0 | −1 | 2 |
| Mürettebatın teklifi | Gelmez | Gelmez | Gelmez |
| Kaynaklar aynı mı | Evet; gemiden donanım çıktıysa **R8-M2** | “Sakla” dışında evet: **R8-M1** | Evet |

Sıra, ödeme önceliği, kilitlenen görüntü, bölünebilirlik ve çöküş ekranının yeri artık bütün kaynaklarda aynıdır.

## Ret nedenleri

### R8-M1. Yalnız ücret olan hesapta “Sakla” açık mı?

- **Açık diyenler:**
  - `economy.json` `conceal` koşulu: `gross_proceeds_at_least` 100. `07` durum tablosu bu alanı tanımlar: `Account.gross_proceeds`, “Satış ve ücret tutarı”.
  - Tur simülatörü. R1–R9 böyle ölçüldü.
- **Kapalı diyenler:**
  - `economy.json` `ledger_extension.guards`, ilk cümle: “conceal is legal only in an account that contains a completed liquidation”. Ücrette satış (`liquidate`) yoktur.
  - `04` 3.3: “Saklamak için satış en az 100 sekizlik olmalı”. `08` 14.3: “Satış 100'den az … ‘Sakla’ kapalı”.
- **Sonuç.** Düğmeyi yazan açık bırakır, defteri yazan aynı kaydı reddeder. Kese de ayrışır: 120 satış ve 180 ücrette bir okuyuş 14, öteki 35 sekizlik saklatır.
- **Neden Madde işi.** Saklama, “Ganimet saklanmaz” ihlalinin kanıtıdır. Açık sayan oyunda ihlal doğar, kapalı sayan oyunda doğmaz. Yalnız ücret taşıyan hesabı da bu paketin 9.1 kuralı tanımladı.
- **Sıklık.** 800 turun 389'unda (%49) en az bir kez, satışsız bir hesapta “Sakla” simülatörde açıktı.
- **Çözüm:** Simülatörün yaptığı kalsın.
  1. `economy.json` ilk bekçi cümlesi: “conceal is legal only in an account in which at least one sale or wage is booked, only once per account and only before the fees of the same division.”
  2. `04` 3.3: “Saklamak için hesaba yazılan satış ve ücret toplamı en az 100 sekizlik olmalı”. Aynı bölümün tablosunda ve `08` 14.2'de “satışın yüzde 12'si” yerine “satış ve ücretin yüzde 12'si”. `08` 14.3: “Satış ve ücret 100'den az”.
  3. `07` `proceeds_too_small` metni: “{available} sekizlik hesaptan kese çıkmaz. En az {needed} gerekir.” / “No purse can vanish from an account of {available}. It takes at least {needed}.”

### R8-M2. Ambarda kalan donanım hesap açar mı?

- **Yer:** Sözleşme 9.1, `economy.json` `account_rule`, `04` 2.1 ve M2-26: bölüşmeden sonra “yük ya da tekne” kaldıysa yeni hesap açılır.
- **Karşısında:** `07` TK-04 `ChooseDivisionStance` satırı: “artan mal varsa `AccountOpened`”. `game-flow-spec` 15.1: “goods left unsold”. Ganimetten çıkan donanım ambara “loot” olarak konur (`progression.json`), `SellCargo` onu satar.
- **İki okuyuşun sonucu.** Donanım ancak hesap masasından sonra takılır (`InstallEquipment`, `PortActionPending`). Yani takmak isteyen her kaptan onu bölüşmede ambarda tutar.

| Okuyuş | Ne olur |
|---|---|
| Donanım artan maldır | Bölüşmede yeni hesap açılır ve o günkü Maddeyi kilitler. Donanım takılır, hesap boş kalır. Aynı limanda “Kaptanın riski” geçse de sonraki ganimet eskisiyle bölünür: 640'lık satışta kaptan 78 yerine 52 alır |
| Donanım artan mal değildir | Madde hemen işler. Ama arada ganimet ya da ücret gelmediyse ve kaptan parçayı sonraki limanda satarsa ortada hesap yoktur; `CargoSold` ise boş olamayan bir `account_id` ister |

- **Sıklık.** Olağan ganimette %35, zor ganimette %50 zar vardır. Yetkin botun ganimetlerine bu zarı kendim attım: 800 turun 455'inde (%57) en az bir parça çıktı. Simülatör donanımı oynamaz.
- **Çözüm:**
  1. `account_rule` içine, “Small money …” cümlesinden önce: “Equipment found on a prize opens no account while it lies in the hold; if it is sold while no account is open, that sale opens one.”
  2. Sözleşme 9.1 ve `04` 2.1 listesine: “Ambarda duran donanım hesap açmaz. Açık hesap yokken satılırsa hesabı o satış açar ve o andaki görüntüyü kilitler.”
  3. `07`: `ChooseDivisionStance` satırında “artan mal varsa” yerine “satılmamış yük ya da tekne kaldıysa”; `SellCargo` olaylarının başına “gerekiyorsa `AccountOpened`”; `opened_by` değerlerine `equipment`. `game-flow-spec` 15.1'de “goods” yerine “cargo or a hull”.

## Düzeltilmesi iyi olanlar

Bunlar onayı engellemez.

| Kod | Dosya ve alan | Bulgu | Önerim |
|---|---|---|---|
| R8-S1 | `verify_neighbour_files` | `account_rule` içinden ücret açılışı silinince doğrulayıcı susuyor; aradığı sözcükler sonraki cümlede de geçiyor. Bekçi cümlesine hiç bakmıyor | Açılış cümlesi ayrı aransın; ilk bekçide “sale or wage” aransın |
| R8-S2 | Sözleşme 9.1 | Kalan tekne aynı limanda bırakılırsa ya da yük teslimde giderse hesap boş ama açık kalır ve eski Maddeyi sonraki ganimete taşır. Kural bunu söylüyor, ama örneği yok | Bir cümle: “Hesap boşalsa da bölüşmeye kadar açık kalır” |

**Paketin dışında.** Madde kodunu yanlış yaptırmaz, ama defteri kodlayanı durdurur.

| Kod | Önem | Yer | Bulgu ve öneri |
|---|---|---|---|
| R8-D1 | önemli | `economy.json` `fees`; `07` `Account.gross_proceeds` | %8 liman kesintisinin neyden alındığı yazmıyor. Açık kalan hesap sonraki limana eski geliriyle gelir ve `gross_proceeds` onu da toplar. Durumda bu limanın gelirini ayıran alan yoktur. Örnek: önceki limanda 120, burada 300; kesinti 28 mi 37 mi? Bot turlarının %32'sinde en az bir kez olur, fark küçüktür (en çok 23 sekizlik). Satışsız uğrakta demirleme alınır mı, o da yazmaz. **Öneri:** `fees` içine `fee_rule`: “The percent is taken from the sales and wages booked since fees were last paid, so nothing is charged twice. Anchorage is paid once in a port call in which a sale or a wage is booked.” Durum tablosuna `Account.fees_charged_on` (int, 0; masraf ödenince `gross_proceeds` olur). Simülatör bugün böyle yapıyor |

## Önceki bulguların durumu

| Kod | Durum | Dayanak |
|---|---|---|
| R7-M1 hesabı ne açar | **Bu tur kapandı** | Sözleşme 9.1, `account_rule`, `divisible_rule`, `04`, `07`, M2-26. Ücret ve kalan yük artık yazılı; kuralın iki kenarı R8-M1 ve R8-M2'dir |
| R7-M2 borç mu, yaralı mı | **Bu tur kapandı** | `payment_order`, defter sözleşmesinin notu, M2-13. Sırayı kopyada bozunca doğrulayıcı hata verdi |
| R7-D1 aşama sırası | **Bu tur kapandı** | `journal_rule`, `04` 3.5, `07`, M2-12 ve M2-13 |
| R7-D2 çöküşün yeri | **Bu tur kapandı** | `recovery.json` `port_moment`; `voyage.json`, `04`, `05`, `07` ve sözleşme 5.3 aynı |
| R7-D3 klasör yolları | **Bu tur kapandı** | Depoda kişisel klasör yolu kalmadı |
| R7-S1 012'nin sırası | **Bu tur kapandı** | Sözleşme 13 |
| R7-S2 liman komutları listesi | **Bu tur kapandı** | `SellCargo` ve `ChooseDivisionStance` kopyada geri konunca doğrulayıcı ikisinde de hata verdi |
| R7-S3 düğmenin adı | **Bu tur kapandı** | Her yerde “Satışı bitir” |
| 1–6. turların bulguları | Kapalı | Kanıtların yeniden oynatılması ve komşu dosya denetimi. Metin bulgularını tek tek yeniden okumadım |

## Masa denetiminin gösteremediği

- Oyuncunun Madde ekranını anlayıp anlamadığı, tahmini okuyup okumadığı.
- `[T]` sayılarının dengesi. Tur simülasyonu Madde değişikliği ve donanım oynamıyor.
- Türkçe ve İngilizce Madde metinlerinin insana nasıl geldiği.
- “Ölçülü ceza”nın oylatmaya değip değmediği: iki olay bir turda hiç gelmeyebilir.
- Kodun bu kurallara uyacağı. Oyun kodu yok.
- Bu turda bakmadıklarım: savaş, harita, son sefer ve çizim belgeleri; Madde ekranının ölçüleri.
- Kör noktalar: denetçi de yazan da yapay zekâ ajanıdır. R8-M1'in bekçi cümlesi 7. turda da duruyordu, o tur fark etmedi.

## Ret nasıl kalkar

1. “Sakla”nın koşulu her kaynakta aynı geliri sayar: satış ve ücret (R8-M1).
2. Ambarda kalan donanımın hesapla ilişkisi `account_rule`, sözleşme 9.1 ve `07` içinde aynı cümleyle yazılır (R8-M2).

Başka şart yok. Kanıt dosyaları değişmezse sonraki tur yalnızca bu ikisine bakabilir.

## Önceki turlar

Yedisi de 26 Aralık 2026'da, eski sürümler üzerinde **REJECT** ile bitti. Hiçbirinde hesap hatası çıkmadı.

| Tur | Sözleşme öneki | Ret nedenleri |
|---|---|---|
| 1 | `eb49b2aaf7302f4f` | M1–M8, A1 |
| 2 | `3a9c34709d56087a` | R2-M1, R2-M2, R2-M3 |
| 3 | `de7115b86c1db4f7` | R2-M3, R3-M1, R3-M2, R3-M3 |
| 4 | `5688036d316cbfb1` | R2-M3, R3-M3 |
| 5 | `36aef55ce65d387c` | R5-M1, R5-M2 |
| 6 | `27cda460400cc80c` | R6-M1 |
| 7 | `d0293ea594b29068` | R7-M1, R7-M2 |
