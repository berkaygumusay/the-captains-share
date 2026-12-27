# M0 3. Hafta Maddeler: Bağımsız Masa Denetimi

**10. tur kararı: APPROVE.**

Pakette 9. turdan sonra değişen her satırı ve komşu dosyalarda Maddelere değen her yeni cümleyi okudum. Ret nedeni bulmadım. Kanıt dosyaları yine tutuyor. Son seferde teslim olup dönen kaptan Madde önerebilir ve hesabı yeniden kapatabilir. Bunu sözleşme, `politics.json`, `run.json` ve `07` aynı söylüyor. `04` bu istisnayı henüz yazmıyor (R10-D1); onayı engellemez, ama M2-22 ve M2-36 başlamadan bir cümleyle düzelmelidir.

## Denetçi ve yöntem

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım, bu rapordan başka dosyaya dokunmadım.
- **Tarih:** 2026-12-27, 10. tur.
- **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **Hesap.** Bütün kanıt dosyalarını yeni yazdığım bir betikle yeniden oynattım. Kural sayılarını sözleşmenin metninden elle yazdım; dosyadan yalnız eğilimleri okudum. Projenin doğrulayıcısını kullanmadım. Fark çıkmadı.
- **Betiğin sınanması.** Beklenen sonuçlardaki 4.084 değeri tek tek bozdum, 4.071'ini yakaladı. Kaçan 13'ün hepsi ret iletisinin açıklama metnidir. Betiğim kodu, kimlikleri ve gerekçeyi karşılaştırır, açıklama cümlesini karşılaştırmaz.
- **Dört yürüyüş.** Son seferde teslim, eşitlik, kasadan rüşvet ve geri dönüşü olmayan ceza. Her birini kural dosyalarından adım adım izledim, sonra belgelerle karşılaştırdım.
- **Doğrulayıcı.** Paketin dosyalarına 3.545 rastgele bozma yaptım. `verify_m0_week3.py` hiç çökmedi. Bozmaların 186'sında tanı sayısı artmadı; hangilerinin zararsız olduğuna tek tek bakmadım.
- **Öbür denetimler.** `verify_foundation.py` ve `verify_m0_week2.py` hatasız. Test takımları geçiyor: temel 191, 2. hafta 99, 3. hafta 180, beyin 11. `verify_m0_week3.py` yalnız onay kartından iki tanı verir: `m0-week-3-scorecard.md` içindeki onay satırları henüz yazılmamış. Bu betik artık bu raporun kararını da okur; o yüzden geçmesi karara kanıt sayılmaz.
- **Ölçüt.** Önceki turlarla aynı. Bir programcıya yanlış iş yaptıran ya da iki kaynağı davranışta çeliştiren bulgu ret nedenidir. Söz ve cila değildir.
- **Sınır.** Kör bir hesap değildir: beklenen sonuçlar girdilerle aynı dosyadadır, 9. turun raporunu ve betiğini de okudum. Komşu dosyaların Maddelere değmeyen değişikliklerini tek tek sınamadım. Ben çalışırken başka ajanlar başka belgeleri düzenliyordu. Aşağıdaki önekleri raporu yazarken aldım.

## Kapsam

Karar şu baytlara bağlıdır. SHA-256 değerlerinin ilk 16 hanesi yazılıdır.

| Paketin dosyası | Önek | 9. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `d9b2875a1252f02a` | değişti |
| `prototypes/articles/article-rules.json` | `833c15bc73670207` | aynı |
| `prototypes/articles/article-definitions.json` | `454ad944a3cbc4b7` | değişti |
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

**Pakette ne değişti.** Sözleşmede altı yer: oyundaki iki ek olay alanı (5), son onayın uyarısı (5.2), eşit farkın sırası (5.3), oyunun tek ret kodu (11), testlerin denetlediği etki satırları (12), onay kartının okunması (13). Tanımlarda iki Maddenin etki satırı, iki dilde. Hiçbir sayı, eğilim ya da çatışma değişmedi.

| Karşılaştırılan komşu dosya | Önek | 9. turdan beri |
|---|---|---|
| `docs/foundation/00-omurga.md` | `09c20d3624618d72` | değişti |
| `docs/foundation/01-dunya-ve-hikaye.md` | `28014e7bba3d02f5` | aynı |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `dc763e3a51d38cbb` | değişti |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `67c77053b3b308c7` | değişti |
| `docs/foundation/06-zorluk-erisilebilirlik-gorunurluk.md` | `115649f7bfe7be7a` | değişti |
| `docs/foundation/07-teknik-temel.md` | `6337be1c477f437a` | değişti |
| `docs/foundation/08-gorsel-ses-arayuz.md` | `aeaa625e713fe933` | değişti |
| `docs/foundation/gelistirme-paketleri.csv` | `b02533592d2fd023` | değişti |
| `docs/foundation/arayuz-taslaklari.html` | `5cb57b65128cbbd6` | aynı |
| `prototypes/foundation/economy.json` | `9891b7ebb846ac93` | değişti |
| `prototypes/foundation/politics.json` | `a056841a510205b9` | değişti |
| `prototypes/foundation/voyage.json` | `5b4f201291538b43` | değişti |
| `prototypes/foundation/recovery.json` | `17d4675691a9141e` | değişti |
| `prototypes/foundation/progression.json` | `83c9dc9e9385f6c7` | değişti |
| `prototypes/foundation/run.json` | `a67739eb1a275a3d` | değişti |
| `prototypes/foundation/pressure.json` | `1b67c347dbb4a091` | listede yoktu |
| `prototypes/foundation/content/glossary.json` | `025e9d1655ab00db` | değişti |
| `prototypes/foundation/content/system_texts.json` | `05ffa2dfa1e4e5f5` | listede yoktu |
| `prototypes/foundation/content/SCHEMA.md` | `c5b680b894557bb5` | listede yoktu |
| `docs/design/game-flow-spec.md` | `b6e4fe3000e0cff3` | değişti |
| `docs/design/economy-ledger-contract.md` | `90ae11195666358e` | değişti |
| `docs/design/crew-politics-contract.md` | `98b2bbeda4b7cf3b` | aynı |
| `tools/verify_m0_week3.py` | `8aada100a6a3ab74` | listede yoktu |
| `tests/test_verify_m0_week3.py` | `c3e0bec2dac9a5af` | listede yoktu |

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
- **Kural ağı:** 72 beşliden 42'si geçerli, hepsi tek tek değişiklikle bağlı. “Ölçülü ceza” yokken kalan 28 de bağlı. Çatışma tablosunun 144 hücresi sözleşme 7 ile aynı.
- **Oyunla karşılaştırma tablosu** (`07` TK-15). Kanıt dosyalarındaki durum alanlarının ve beklenen adım sonuçlarının hepsinin satırı ya da sözü var; tek eksik, anlam taşımayan `schema_version`.
- **Kanıtı olmayan ret kodları.** Sözleşme 11 sırasındaki kodlardan yedisi hiçbir dosyada geçmiyor. M2-17'nin 10. ölçütü tam bu yediyi sayıyor.

## Dört yürüyüş

### Son seferde teslim ve sonraki liman uğrağı

| Adım | İlk teslim | Turdaki ikinci teslim |
|---|---|---|
| Son onay | Rakip kazanabiliyorsa uyarı gösterilir, kaydı açılmaz | Aynı |
| Teslim | Yük ve ganimet gider, borç en çok 20 artar, barutun yarısı, payın ve kesenin dörtte biri, Baskı +2 | Aynı bedel, ayrıca zorunlu uyarı: gerçek bir meydan okuma açılır |
| Dönüş | Olağan varış, yeni uğrak. Önceki uğrakta Madde oylanmış olsa da oy hakkı yenidir | Aynı |
| Mürettebatın teklifi | Olağan koşullarla bakılır | Gelmez: süren meydan okuma koşulu bozar |
| Kaptan Madde önerebilir mi | **Evet.** Üç vardiyalık bekleme sürer: 30. vardiyada oylanan bölüm 31'de kapalı, öbürleri açık | **Hayır**, oylama bitene kadar |
| Hesap yeniden kapatılabilir mi | **Evet**, öbür şartlar tutuyorsa (pay eşiği, ödenebilen borç, kalkış) | **Hayır**, oylama bitene kadar |

- Dönemin iki oylama hakkı bittiyse ikinci teslim meydan okuma açmaz; o zaman ikisi de açık kalır.
- Kaynaklar: sözleşme 5.2, `politics.json` `warning_stage_rule` ve `forced_rule`, `run.json` `closing_warning`, `surrender`, `settlement.requires`, `voyage.json` `final_slot`, `07` TK-03 ve durum tablosu. Hepsi aynı sonucu verir. `04` ve `05` için R10-D1 ve R10-D2'ye bakın.

### Eşitlik olan mürettebat teklifi

- **Seçimde eşitlik.** Bir kişi iki değişikliği aynı kadar isterse `definitions` listesinde önce gelen seçilir. Sözleşme 5.3, `07` TK-05, M2-17 (9) ve doğrulayıcının örnek işlevi aynıdır.
- M2-17'nin örneğini hesapladım: Mercer “Derin sandık”ı önerir. Kimlik sırası kullanılsaydı “Ganimet saklanmaz” çıkardı.
- Kenar durumu değildir. 49.896 başlangıç denedim: 42 beşli, tayfa 16–48, en çok bir kişi eksik, en çok bir bölüm kapalı. 8.409'unda eşitlik çıktı, 6.922'sinde kimlik sırası başka bir Madde seçerdi.
- **Oyda eşitlik.** Tayfa 43 iken Mercer'ın “Önce danışılır” teklifi 16–16 kalabilir. Teklif düşer, revizyon ilerler, bölüm üç vardiya kapanır, uğrağın hakkı ve turun iki teklifinden biri harcanır. Kaptan karşı çıktıysa Mercer'ın güveni yine 1 düşer.

### “Sandıktan rüşvet çıkmaz” yürürlükteyken kasadan rüşvet

| Kim öder | Yazılan | Adalet | Kaptanın sözü |
|---|---|---:|---|
| Kasa | Rüşvet olgusu, ihlal, Mercer, Rooke ve oyuncuya alındı, küçük aykırılık olgusu | −2 | Altı vardiya sayılmaz: 9'da yazıldıysa 15'te yeniden sayılır |
| Kaptanın payı | Hiçbiri | 0 | Sayılır |
| Kasa, başka davranış Maddesi | Yalnız rüşvet olgusu | −1 | Sayılır |

- Yeni etki satırı bununla aynıdır (“Adalet 1 daha düşer”). `04`ün rüşvet ve hâkim satırları da artık −2'yi yazar. İki olgu ayrı ayrı 1 oynattığı için kimsenin güveni değişmez.
- Varışta hâkim kasadan satın alınırsa bu −2, aynı uğraktaki teklif koşulunu tutturabilir. Kurucu dört Madde ve tayfa 41 ile Mercer “Önce danışılır”ı getirir ve teklif 23–8 geçer; kaptanın sözü sayılmadığı için karşı çıkmak sonucu değiştirmez.

### “Ölçülü ceza” yürürlükteyken geri dönüşü olmayan ceza

- Mercer'ın üç hâlini ve on bir güven değerini denedim: 33 birleşimden yalnız 6'sında ceza açıktır, hepsinde Mercer görevdedir ve güveni 0 veya üstüdür. Yeni etki satırı 33'ünde de doğru çıkar.
- Kapalı ceza hiçbir şeyi değiştirmez, ihlal yazmaz. Başka davranış Maddesinde etiketin etkisi yoktur.
- İçerikteki iki etiketli seçeneğin (`event.fifth_of_september`, `event.candle_end`) yanında hep açık başka seçenek durur.

## Bu turda bakılan onarımlar

9. turun raporundaki dört bulgu (R9-D1, R9-S1, R9-S2, R9-S3) kapandı. 3. hafta kapısını okuyan öbür ajanların Maddelere değen bulguları:

| Konu | Durum | Nerede |
|---|---|---|
| Son onayın uyarısı Maddeleri kapatır mı | Kapandı; `04` kaldı (R10-D1) | Sözleşme 5.2, `politics.json` |
| Güven sınavındaki oylamanın kaydını kim açar | Kapandı | `07` durum tablosu, M2-36 (10) |
| Eşit farkta hangi sıra | Kapandı | Sözleşme 5.3, `07` TK-05, M2-17 (9) |
| Herkesin duyduğu ihlalde alındı, ihlal kaydının yeri | Kapandı | `07` durum ve olay tabloları, M2-17 (11) |
| Madde kimlikleri, kanıtların oyunla karşılaştırılması, donmuş kopya | Kapandı | `07` kimlikler ve TK-15, M1-05 |
| Kurucu listenin ret kodu | Kapandı | `07` komut tabloları |
| Kaptanın sözünün güven bedeli ekranda | Kapandı | `08` 15.4, M3-19 (6) |
| “Şiddet” sözü, iki etki satırı | Kapandı | Oyun içi sözlük, tanımlar |
| Tekliften önce Rooke'un denetimi | Kapandı | `game-flow-spec` 7.1 |
| Bozuk girdide çöken doğrulayıcı, okunmayan onay kartı | Kapandı | `verify_m0_week3.py`, 15 yeni bozuk örnek |

## Ret nedenleri

Yok.

## Düzeltilmesi gereken, onayı engellemeyen

| Kod | Önem | Yer | Bulgu ve öneri |
|---|---|---|---|
| R10-D1 | önemli | `04` 5.3 ve 8.4; M2-36 | `04`, “Uyarıdan oylamanın sonuna … kadar Madde teklif edilmez” der ve son onaydakine de “uyarı” der. İstisnayı yazmaz. **Öneri**, 5.3'teki cümlenin arkasına: “Son seferin onayında yazılan uyarı bunun dışındadır: meydan okuma açmaz. Bayrak indirip dönen kaptan Madde önerebilir ve hesabı yeniden kapatabilir (8.4).” M2-36'ya ölçüt: “Son onayın uyarısından sonra ilk kez teslim olup dönen kaptanda politics.challenge boştur; ProposeArticle ve SettleAccounts bu uyarı yüzünden kapanmaz” |
| R10-D2 | küçük | `04` 8.4 (5), `05` 12 “Bekleyen dilekçe” paragrafı, M2-36 (2) | Onay ile güven sınavı arasında uyarı yazılmaz derler. `voyage.json` tek istisnayı yazar: ikinci teslimin zorunlu uyarısı. **Öneri:** üçüne de “ikinci teslimin zorunlu uyarısı dışında” |
| R10-S1 | küçük | Sözleşme 11; `07` hata kodları | “Metne göre ilk olanı” kuralı 8. adımda ters düşer. Hem hedef hem soy yanlışsa `LINEAGE` çıkar; doğrulayıcı ise `TARGET` verir. Aynı bölümün dosya denetimi `diagnostic_precedence` sırasını kullanır, o da `TARGET` der. **Öneri:** iki yerde “`diagnostic_precedence` sırasında önce gelen, eşitlikte metne göre ilk olanı” |
| R10-S2 | küçük | `verify_neighbour_files` | Kopyada son onay istisnasını sözleşmeden ve `politics.json`dan, eşitlik cümlesini sözleşmeden ve `07`den sildim. Doğrulayıcı dördünde de sustu. **Öneri:** bu dört yer aransın |
| R10-S3 | küçük | M1-21 (2); `07` TK-07 | “Dosya sırası özeti değiştirmez” der. Artık `definitions` listesinin iç sırası kural taşır. **Öneri:** “Dosyaların okunma sırası” yazılsın; `definitions` sırasının pakete girdiği TK-07'de de söylensin |
| R10-S4 | küçük | Sözleşme 1 | “Bu üçünden başka katalog yoktur.” M1-05 bu üçünün donmuş kopyasını `tests/golden/m0/articles` altına alacak. **Öneri:** “O kopya içerik değildir, yalnız kanıtları oynatır” |

**R10-D1 neden ret değil.** Maddeleri kapatan şey durumdaki meydan okuma kaydıdır. `07` bu kaydın son onayda boş kaldığını açıkça yazar; sözleşme, `politics.json` ve `run.json` da öyle. `04`ün kendi 8.4'ü de hesabın yeniden açılacağını söyler. Kodu yazan kişi, olmayan bir kaydı engel sayamaz. **R10-S1 neden ret değil.** O komutu hiçbir düğme gönderemez.

## Önceki turların ret nedenleri ve onarımları

Bu bölüm ret nedenlerini sayar, küçük bulguları saymaz. Bugünkü baytlarda 22 onarımın her birine yeniden baktım; hepsi yerinde.

**Raporların durumu.** Git geçmişinde yalnız 4, 6, 7, 8 ve 9. turların raporu vardır. 1, 2, 3 ve 5. turların raporu depoya hiç girmedi. İlk üçünün cümlelerini 4. tur raporunun özet tablolarından aldım. 5. turun iki cümlesini 6. tur raporundaki onarım kaydından ve git geçmişindeki eski metinlerden kurdum. O dört turun küçük bulgularının tam listesi yoktur.

| Tur | Kod | Ne yanlıştı | Nasıl onarıldı |
|---|---|---|---|
| 1 | M1 | İki ayrı Madde kataloğu ve iki çatışma tablosu vardı, sonuçları farklıydı | Tek katalog kaldı; kural dosyası yalnız öbür iki dosyanın adını taşır |
| 1 | M2 | Tanımların alan adları sözleşmeden farklıydı, sekiz tanımda engel türü yoktu | Bütün tanımlar aynı on üç alanı taşır |
| 1 | M3 | Sözleşme görüntüde üç alan istiyordu, dosyalarda on vardı | Sözleşme 9 on alanı ve on üç terimi sayar |
| 1 | M4 | İhlal kaydının iki alanı eksikti | Yirmi bir alan tek listede, 011 ile aynı |
| 1 | M5 | 012, kuruluşun oluşturamayacağı bir beşliyle başlıyordu | 012 kurucu beşliyle başlar |
| 1 | M6 | 008'de ilk teklif sonuçlanmadan ikincisi geçiyordu | İlk teklif hiç oluşmadan reddedilir, sonra aynı kimlikle verilir |
| 1 | M7 | 001 ve 003'ün dosya adları yanlış kuralı söylüyordu | Adlar içeriğe uyduruldu |
| 1 | M8 | Mercer kaptandı, serdümen 4 pay alıyordu, olmayan bir grup vardı | Kişiler ve paylar omurga ve `economy.json` ile aynı |
| 1 | A1 | Çatışan bir teklif oylamayı turun sonuna kadar kilitleyebiliyordu | Çatışma teklif verilirken aranır; her açık teklifin çıkışı var |
| 2 | R2-M1 | İhlalin tanığının kim olduğu yazmıyordu | Tanık kuralı işe göre yazıldı: saklamada defteri tutan, rüşvette anahtar taşıyanlar |
| 2 | R2-M2 | Kaptanın sözünün düştüğü süre 15 ya da 16. vardiyada bitiyor diye okunabiliyordu | Sınır formülle yazıldı; 003 sınırı, 014 sürenin içini sınar |
| 2, 3, 4 | R2-M3 | “Ölçülü ceza”nın istediği etiketi içerik biçimi kabul etmiyordu | `SCHEMA.md` 3.7 ve iki denetçi etiketi tanır; 6. tur kapalı buldu |
| 3 | R3-M1 | Kaçan gemiye sahte bayrak, kovalamacayı onaysız başlatıyordu | O emir de kovalamaca sayılır; 015 sınar |
| 3 | R3-M2 | Mürettebat teklifine limanın hangi adımında bakıldığı yazmıyordu | Sözleşme 5.3 anı yazar; `07`deki kalanı R6-M1 oldu |
| 3, 4 | R3-M3 | Devriye ve hâkim kasadan satın alınınca ihlal yazılmıyordu | Rüşvet kaynakları kapalı listeye alındı, bütün dosyalar aynı olguyu yazar; 6. tur kapalı buldu |
| 5 | R5-M1 | Hesap kapatmanın son bölüşmesi o günkü Maddeyi okuyordu, oysa açık hesap eskisini kilitlemişti | Açık hesap kilitlediği görüntüyü korur (`run.json` 4. adım) |
| 5 | R5-M2 | Teklif komutu, yerine geçilecek Maddeyi her değişiklikte istiyordu | Alan yalnız başka soydan değişiklikte yazılır |
| 6 | R6-M1 | `07` mürettebatın teklifini satıştan ve bölüşmeden önce soruyordu | Hesap masası ayrı bir durum oldu, teklif ondan sonra gelir |
| 7 | R7-M1 | Ücretin ya da kalan yükün hesabını neyin açtığı yazmıyordu | “Hesap ne zaman açılır” kuralı sözleşmeye ve `economy.json`a girdi |
| 7 | R7-M2 | Bir belge önce borcu, öbürü önce yaralıyı ödüyordu; defter ikisini de reddediyordu | Sıra tek yerde: masraf, borç, yaralı |
| 8 | R8-M1 | Yalnız ücret taşıyan hesapta “Sakla” bir kaynakta açık, öbüründe kapalıydı | Her kaynak satışı ve ücreti birlikte sayar |
| 8 | R8-M2 | Ambarda kalan donanımın hesap açıp açmadığı belirsizdi | Donanım hesap açmaz, ancak satılınca açar |

**Turların özeti.** Sekizi de **REJECT** ile bitti. İlk yedisi 26, sekizincisi 27 Aralık 2026'dadır. 9. tur 27 Aralık'ta onayladı. Hiçbirinde hesap hatası çıkmadı.

| Tur | Sözleşme öneki | Ret nedenleri |
|---|---|---|
| 1 | `eb49b2aaf7302f4f` | M1–M8, A1 |
| 2 | `3a9c34709d56087a` | R2-M1, R2-M2, R2-M3 |
| 3 | `de7115b86c1db4f7` | R2-M3, R3-M1, R3-M2, R3-M3 |
| 4 | `5688036d316cbfb1` | R2-M3, R3-M3 |
| 5 | `36aef55ce65d387c` | R5-M1, R5-M2 |
| 6 | `27cda460400cc80c` | R6-M1 |
| 7 | `d0293ea594b29068` | R7-M1, R7-M2 |
| 8 | `6aa889e014791ea7` | R8-M1, R8-M2 |
| 9 | `35da9d72b133ac09` | yok, onay |

## Masa denetiminin gösteremediği

- Oyuncunun Madde ekranını anlayıp anlamadığı, tahmini okuyup okumadığı.
- `[T]` sayılarının dengesi. Tur simülasyonu Madde değişikliklerini oynamıyor.
- Türkçe ve İngilizce Madde metinlerinin insana nasıl geldiği.
- “Ölçülü ceza”nın oylatmaya değip değmediği: iki olay bir turda hiç gelmeyebilir.
- Kodun bu kurallara uyacağı. Oyun kodu yok.
- Bu turda bakmadıklarım: savaş, harita ve çizim belgeleri; Madde ekranının ölçüleri; 9. turun liman izleri (o sayılar değişmedi, yeniden yürütmedim).
- Kör noktalar: denetçi de yazan da yapay zekâ ajanıdır. Son onayın uyarısındaki çelişki, 9. turdan sonraki bir düzeltmeyle doğdu; onu kapıyı okuyan başka ajanlar buldu. Bugünkü düzeltmeler de yeni bir boşluk açmış olabilir.

## Onay neye bağlı

Onay yukarıdaki paket öneklerine bağlıdır. Sözleşme ya da `prototypes/articles/` değişirse değişen yer yeniden okunmalıdır. `economy.json` içindeki `share_blocks`, `fees`, `division_stances` ve `ledger_extension`, `politics.json` içindeki `challenge` ve `run.json` içindeki `final_voyage` ile `settlement` için de aynısı geçerlidir. R10 bulguları yukarıdaki cümlelerle düzeltilirse oyundaki davranış değişmez; yine de paket dosyasına giren cümle yeni bir önek ve kısa bir okuma ister.
