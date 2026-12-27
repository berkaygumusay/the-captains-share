# M0 3. Hafta Maddeler: Bağımsız Masa Denetimi

**9. tur kararı: APPROVE.**

8. turun iki ret nedeni kapandı, yanındaki liman masrafı bulgusu da kapandı. Yeni cümlelerin Madde kurallarıyla çeliştiği bir yer bulmadım. Paketin dışında, defteri derleyen iş paketinde tek bir ters cümle var (R9-D1); Madde kodunu etkilemez, ama M1-18 başlamadan düzelmelidir.

- **R8-M1.** “Sakla” artık her kaynakta satışı ve iş ücretini birlikte sayar. Yalnız ücret taşıyan hesapta da açıktır.
- **R8-M2.** Ambarda duran donanım hesap açmaz. Açık hesap yokken satılırsa hesabı o satış açar ve o günkü Maddeleri kilitler. Cümle her yerde aynıdır.

## Denetçi ve yöntem

- **Denetçi:** Claude ajanı (model `claude-opus-5-6`). İnsan değil. Bu paketi ben yazmadım, bu rapordan başka dosyaya dokunmadım.
- **Tarih:** 2026-12-27, 9. tur.
- **Bu bir insan denemesi değildir (not a human playtest).** Eğlence, anlaşılırlık ya da denge hakkında hiçbir şey göstermez.
- **Hesap.** Sözleşme metni değiştiği için bütün kanıt dosyalarını yeni yazdığım bir betikle yeniden oynattım. Projenin doğrulayıcısını ve önceki turların betiklerini kullanmadım. Fark çıkmadı.
- **Betiğin sınanması.** Beklenen sonuçlardaki 3.916 değeri tek tek bozdum, 3.906'sını yakaladı. Kaçan 10'u, 012'de içeride yinelenen oylama girdisinin beklentileri ile 011'in betiğimin okumadığı bir alanıdır.
- **Liman izi.** İkinci bir betik uğrakları kural cümlelerinden yürüttü. Her kayıt üç şeyle sınandı: toplamı sıfır mı, defterin izin verdiği yolda mı, hesabın aşama sırası geri gidiyor mu.
- **Simülatör.** Değiştirmeden, yetkin botla 800 tur saydırdım: 4.914 liman masrafı ve 698 kese yazılı kuralla aynı çıktı. Bunlar bot sayısıdır, insan sayısı değildir.
- **Doğrulayıcılar.** `verify_m0_week3.py` tek tanı verir: henüz yazılmamış `docs/production/m0-week-3-scorecard.md`. 171 testi geçiyor. `verify_foundation.py` 0 hata verir, 189 testi geçiyor.
- **Ölçüt.** Önceki turlarla aynı. Bir programcıya yanlış iş yaptıran ya da iki kaynağı davranışta çeliştiren bulgu ret nedenidir. Söz ve cila değildir.
- **Sınır.** Beklenen sonuçlar girdilerle aynı dosyada durur, 8. turun raporunu da okudum. Kör bir hesap değildir.

## Kapsam

Karar şu baytlara bağlıdır. SHA-256 değerlerinin ilk 16 hanesi yazılıdır.

| Paketin dosyası | Önek | 8. turdan beri |
|---|---|---|
| `docs/design/articles-contract.md` | `35da9d72b133ac09` | değişti |
| `prototypes/articles/article-rules.json` | `833c15bc73670207` | aynı |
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

Sözleşmede dört yer değişti: 6.2'de bir cümle, 9.1'de iki madde, bölüm 13'te komşu dosya tablosunun `economy.json` satırı.

| Karşılaştırılan komşu dosya | Önek |
|---|---|
| `docs/foundation/00-omurga.md` | `214b9e801e262f09` |
| `docs/foundation/01-dunya-ve-hikaye.md` | `28014e7bba3d02f5` |
| `docs/foundation/04-ekonomi-siyaset-baski.md` | `54e70a143e587dbc` |
| `docs/foundation/05-sefer-olay-ilerleme.md` | `7f39b8a758b22d9e` |
| `docs/foundation/06-zorluk-erisilebilirlik-gorunurluk.md` | `17a8e143c20df10a` |
| `docs/foundation/07-teknik-temel.md` | `bd0e297e968cc044` |
| `docs/foundation/08-gorsel-ses-arayuz.md` | `854f92873367a28a` |
| `docs/foundation/gelistirme-paketleri.csv` | `a7530d812251c0b7` |
| `docs/foundation/arayuz-taslaklari.html` | `5cb57b65128cbbd6` |
| `prototypes/foundation/economy.json` | `4e172ded4b843868` |
| `prototypes/foundation/politics.json` | `12954abb81c85b6c` |
| `prototypes/foundation/voyage.json` | `f4167ae76b19e475` |
| `prototypes/foundation/recovery.json` | `ec3ab99608994398` |
| `prototypes/foundation/progression.json` | `38b14c7522a3a340` |
| `prototypes/foundation/run.json` | `e3a5382c2d7c6c54` |
| `prototypes/foundation/content/glossary.json` | `beb4249f74e1df5c` |
| `docs/design/game-flow-spec.md` | `f9564daf1cfc06d3` |
| `docs/design/economy-ledger-contract.md` | `3f3436d09bde2c6a` |
| `docs/design/crew-politics-contract.md` | `98b2bbeda4b7cf3b` |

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
- **Mürettebat teklifi (014):** 5.3'ün kuralı Mercer'a “Önce danışılır”ı verdirir. Dosya da böyle.
- **Kural ağı:** 72 beşliden 42'si geçerli, hepsi tek tek değişiklikle bağlı. “Ölçülü ceza” yokken kalan 28 de bağlı. Çatışma tablosunun 144 hücresi sözleşme 7 ile aynı.

## Liman uğraklarının izi

Kural kaynakları: sözleşme 5.3 ve 9.1, `economy.json` (`account_rule`, `divisible_rule`, `fees`, `ledger_extension`), `04` 2.1 ve 3, `07` TK-03 ve TK-04, `run.json` `settlement`, M2-12, M2-13, M2-15, M2-26, M2-36.

**8. turun üç uğrağı, yeniden.** Sayılar değişmedi: ganimet ve iki yaralıda 494 ÷ 37 = 13, kaptana 52. Yalnız refakatte 124 ÷ 37 = 3, kaptana 12. Kalan yük, borç ve bir yaralıda 193 ÷ 37 = 5, kaptana 20.

**Bu turun yeni uğrakları.**

| Uğrak | Ne olur | Kaynaklar aynı mı |
|---|---|---|
| Yalnız ücretten kese | 180 ücret, kese %12'den 21. Masraf 18, ihtiyat 14, havuz 105 ÷ 37 = 2, kaptana 8 ve kesede 21 | Evet |
| Açık hesap yokken donanım satışı | Bölüşmede parça ambarda, hesap açılmaz. “Kaptanın riski” geçer. Sonraki limanda 15'e satılır: hesap açılır, 39 payın 6'sı kilitlenir. Masraf 1 + 4. Bölünmez, açık kalır; sonraki 640'lık ganimet yeni Maddeyle bölünür, kaptana 84 | Evet |
| Donanım satılmaz, takılır | Hiç hesap açılmaz; sonraki ganimet yine yeni Maddeyi okur, kaptana 84 | Evet |
| İki limanda açık kalan hesap, arada Madde | 1. limanda 60 ücret, 40 borç: bölünmez, masraf 4 + 4. “Derin sandık” geçer. 2. limanda 300 satış: masraf yalnız 300'den, 24 + 4. Kese iki limanın 360'ından, en çok 35. Eski Maddeyle bölünür: %10, 37 payın 4'ü, kaptana 20 | Evet |
| Her şey teslimde gider | Hesap boş ama açık kalır. Aynı seferdeki sonraki ganimet eski Maddeyle bölünür | Evet |
| Hesap kapatma, açık hesapla | 250 satış, masraf 20, ikinci demirleme yok. Borç 24, alacak 10. Son bölüşme eski Maddeyle: 212 ÷ 37 = 5, kaptana 20. “Sakla” yok | Evet |
| Hesap kapatma, hesap yok, donanım var | Donanım satılınca hesap o anda yürürlükteki Maddeyle açılır: 87 ÷ 39 = 2, kaptana 12 | Evet |
| Masraf kasadan büyük | 12 masraf, kasada 4, ihtiyatta 3: 7 ödenir, 5 borç yazılmaz | Evet |

## 8. turun bulguları

| Kod | Durum | Nereye baktım |
|---|---|---|
| R8-M1 | **Kapandı** | `economy.json` ilk ve üçüncü bekçi, `purse_rule`, `gross_proceeds_at_least`; `04` 3.3 ve 3.5; `07` `Account.gross_proceeds` ve `proceeds_too_small`; `08` 14.2 ve 14.3; `00` 6.3; M2-15 (12); simülatör |
| R8-M2 | **Kapandı** | `account_rule`; sözleşme 9.1; `04` 2.1; `05` 13.4; `07` TK-03, `ChooseDivisionStance`, `SellCargo`, `SettleAccounts`, `opened_by`; `game-flow-spec` 15.1; defter sözleşmesinin notu; `run.json` 4. adım; M2-26 (9) |
| R8-D1 | **Kapandı** | `fees.rule`; `PortContext.proceeds` ve `tow_fees`; `04` 2.1; `run.json` 2. adım; M2-13 (7); simülatör. Çözüm benim önerdiğim alan değil, koordinatörün seçtiğidir; aynı sonucu verir |
| R8-S1 | **Kapandı** | Kopyada ücret açılışını, donanım cümlesini, kalan yük cümlesini ve bekçiyi tek tek bozdum; doğrulayıcı dördünde de hata verdi |
| R8-S2 | **Kapandı** | Sözleşme 9.1'in beşinci maddesi, `account_rule` son cümlesi |

Yeni 6.2 cümlesi (kendi teklifine karşı çıkan kaptan bedel ödemez) `article-rules.json`, `politics.json`, `08` 15.4 ve M2-17 ile aynıdır: bedel yalnız desteğe yazılır.

## Ret nedenleri

Yok.

## Düzeltilmesi gereken, onayı engellemeyen

**Paketin dışında.** 7. ve 8. turda defterin iç işleri aynı ölçüyle ayrı tutulmuştu.

| Kod | Önem | Yer | Bulgu ve öneri |
|---|---|---|---|
| R9-D1 | önemli | `gelistirme-paketleri.csv` M1-18, ölçüt 3 | Ölçüt der ki: “Defter genişletmesi yeni hesap ve kayıt türlerini ekler, eski satırı değiştirirse hata verir”. `economy.json` `ledger_extension.rule` ise eski bir aşama ve tür yeniden yazılmışsa hesapların o satıra **ekleneceğini** söyler. Donanım için bugün üç eski satır böyle yazılıdır: `gross_source.source`, `liquidate.transfer`, `carry_cargo.loss`. Önceki turda hiç yoktu. Ölçütü olduğu gibi kodlayan, projenin kendi dosyasını reddeder. Simülatör ve doğrulayıcı ekler. **Öneri:** “(3) Defter genişletmesi yeni hesap ve kayıt türlerini ekler; sürüm 1'de bulunan bir aşama ve tür yeniden yazılmışsa hesapları o satırın listesine eklenir (economy.json ledger_extension.rule), eski hesaplar yerinde kalır; tanımsız aşama ya da hesap hata verir” |

**Neden ret değil.** Oyunun kuralı bütün kaynaklarda aynıdır, ters olan yalnız derleyicinin sınama cümlesidir. Yanlış kod ilk yüklemede durur, oyuncuya ulaşamaz. Madde kodu bu satırları okumaz.

**Küçükler.** Hiçbiri davranış değiştirmez.

| Kod | Yer | Bulgu |
|---|---|---|
| R9-S1 | `economy.json` `journal_rule` | Hesabın dışındaki kayıtları sayan listede yükün ve gemi ganimetinin kaybı ile ihtiyattan kasaya aktarım yok. Hesabın kayıtlarını sayan listede de yoklar, yani dışarıdadırlar. Adlarını yazmak yine de iyi olur: kaybı içeride sayan kod, teslimden sonraki ganimeti aşama hatasıyla reddeder (denedim) |
| R9-S2 | `economy.json` `voluntary_draw_rule`, `term.reserve` | İhtiyatın neye gittiğini sayan iki cümlede liman masrafı eksik. `fees.rule` ve `may_pay_for` doğrusunu yazar |
| R9-S3 | `04` 2.1 | “İçi boşalan hesap açık kalır” cümlesi sözleşmede ve `account_rule` içinde var, `04` listesinde yok |

## Önceki bulguların durumu

8. turda açık olanların hepsi yukarıda. 1–7. turların bulguları kapalıdır; dayanağım kanıtların yeniden oynatılması ve komşu dosya denetimidir. Metin bulgularını tek tek yeniden okumadım.

## Masa denetiminin gösteremediği

- Oyuncunun Madde ekranını anlayıp anlamadığı, tahmini okuyup okumadığı.
- `[T]` sayılarının dengesi. Tur simülasyonu Madde değişikliği, donanım ve son bölüşmeyi oynamıyor.
- Türkçe ve İngilizce Madde metinlerinin insana nasıl geldiği.
- “Ölçülü ceza”nın oylatmaya değip değmediği: iki olay bir turda hiç gelmeyebilir.
- Kodun bu kurallara uyacağı. Oyun kodu yok.
- Bu turda bakmadıklarım: savaş, harita, son seferin iç kuralları ve çizim belgeleri; Madde ekranının ölçüleri.
- Kör noktalar: denetçi de yazan da yapay zekâ ajanıdır.

## Onay neye bağlı

Onay yukarıdaki öneklere bağlıdır. Sözleşme, `prototypes/articles/` ya da `economy.json` içindeki `share_blocks`, `fees`, `division_stances` ve `ledger_extension` bölümleri değişirse o bölüm yeniden okunmalıdır. R9-D1 ve küçükler bu bölümlere anlam eklemeden düzeltilebilir.

## Önceki turlar

Sekizi de eski sürümler üzerinde **REJECT** ile bitti. İlk yedisi 26, sekizincisi 27 Aralık 2026'dadır. Hiçbirinde hesap hatası çıkmadı.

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
