# Maddeler Sözleşmesi

**Durum:** M0 3. hafta, A hattı 5. iş. Maddelerin nasıl işlediğini bu belge belirler.
**Üstündeki belge:** [Omurga](../foundation/00-omurga.md). Çelişki varsa omurga geçerlidir.
**Yetki:** Buradaki yeni kararlar 26 Aralık 2026 devriyle alındı, kullanıcı tek tek onaylamadı. Bağımsız masa denetiminin son kararı ve bulguları [denetim raporundadır](../playtests/m0-week-3-articles-audit.md).
**Kural sınıfı:** `[P]` değişmez. `[T]` ayar sayısıdır, değişebilir.

Maddeler, kumpanyanın kendi arasında imzaladığı beş kuraldır. Parayı, yaralı hakkını, oyları, komutayı ve davranışı bağlar. Bir turda her an tam beş Madde yürürlüktedir. Kaptan Madde değiştirmek isterse oy ister.

## 1. Tek katalog

| Dosya | Ne tutar |
|---|---|
| `prototypes/articles/article-definitions.json` | On iki Maddenin sayıları, metinleri ve kimin neyi sevdiği |
| `prototypes/articles/conflict-matrix.json` | Hangi iki Madde yan yana duramaz ve neden |
| `prototypes/articles/article-rules.json` | Aşamalar, formüller, sınırlar, veri biçimleri, hata kodları, oyuncu mesajları |

- `[P]` Bu üçünden başka katalog yoktur. `article-rules.json` içine ikinci bir tanım listesi ya da çatışma tablosu konursa doğrulayıcı reddeder.
- `[P]` `prototypes/articles/fixtures/` kural kanıtıdır, içerik değildir. Aynı kimlikleri kullanır. Her durum ayrı bir dünyadır; iki dosyada geçen aynı ad (örneğin `article_set.player_company`) birbirine bağlı değildir. Bir anlık görüntü kimliği iki farklı içerik taşıyamaz.
- On iki tanım bu paket içindir. 1.0 hedefi 27, tabanı 20 Maddedir.

## 2. Beş bölüm

| Sıra | Kimlik | Ekrandaki ad | Yazdığı tek kural (kanca) |
|---:|---|---|---|
| 1 | `prize_and_common_stock` | Ganimet ve ortak kasa | `economy.reserve_rule` |
| 2 | `welfare_and_compensation` | Yaralı ve bakım | `economy.injury_compensation_rule` |
| 3 | `offices_and_votes` | Görev ve oylama | `politics.electorate_rule` |
| 4 | `command_and_ship` | Komuta ve gemi | `command.flagship_change_rule` |
| 5 | `conduct_and_discipline` | Davranış ve ceza | `conduct.discipline_rule` |

- `[P]` Kuruluştan sonra her bölümde tam bir Madde vardır. Boş bölüm, altıncı bölüm ve aynı bölümde iki Madde reddedilir.
- `[P]` Bir Madde yalnızca kendi bölümünün kuralını yazar. Serbest ifade, betik ya da veri yolu yazamaz.
- `[P]` Tanım, örnek (instance), revizyon, anlık görüntü, işlem, oy ve olgu ayrı kimlik taşır. Kod kimliğin yazılışından anlam çıkarmaz.

### 2.1 Her kuralın alanları

Kancanın `payload` alanı tam olarak aşağıdaki alanları taşır. Aynı liste `article-rules.json` `hooks[].payload_fields` içindedir.

| Kanca | Alan | Alabileceği değer |
|---|---|---|
| `economy.reserve_rule` | `reserve_basis_points` | 500–2500. 10000, kasanın tamamıdır |
| | `role_share_units` | Altı rolün payı, bölüm 3.1 |
| `economy.injury_compensation_rule` | `eligible_injuries` | Hep `treatment`, `incapacitation`, `permanent_loss` |
| | `compensation_units` | Aynı sırada üç tutar, sekizlik |
| `politics.electorate_rule` | `electorate_rule` | Hep `eligible_named_and_cohort_members` |
| | `adoption_majority_rule` | `strict_yes` ya da `two_thirds_yes` |
| | `challenge_majority_rule` | Hep `strict_challenger` |
| | `adoption_margin` | Hep `null` |
| `command.flagship_change_rule` | `immediate_danger_authority` | Hep `captain` |
| | `ordinary_attack_authority`, `pursuit_authority`, `flagship_change_authority` | `captain` ya da `eligible_officer_concurrence` |
| `conduct.discipline_rule` | `action_id`, `enforcement` | Bölüm 8 |
| | `severity`, `visibility_rule`, `restitution_demand` | `breachable` ise 1–5, bölüm 8.3'teki görünürlük, `typed_no_obligation`. `hard_guard` ise üçü de `null` |

## 3. On iki Madde

Kalın yazılanlar beş kurucu Maddedir. Bütün sayılar `[T]`.

| Madde | Kimlik (`article.` ile başlar, `.v1` ile biter) | Kural |
|---|---|---|
| **Eşit eller** | `prize.equal_hands` | İhtiyat %10, kaptan 4 pay |
| Derin sandık | `prize.deep_chest` | İhtiyat %25, kaptan 3 pay |
| Kaptanın riski | `prize.captains_risk` | İhtiyat %5, kaptan 6 pay |
| **Sabit yaralı payı** | `welfare.fixed_claims` | Tedavi 5, iş göremez 15, kalıcı kayıp 30 |
| Cömert yaralı payı | `welfare.generous_claims` | Tedavi 8, iş göremez 20, kalıcı kayıp 40 |
| **Bütün kumpanya oy verir** | `governance.whole_company` | Madde değişikliği için evet, hayırdan fazla |
| Üçte iki sözü | `governance.entrenched` | Madde değişikliği için en az üçte iki evet |
| **Tehlikede söz kaptanın** | `command.captains_danger` | Saldırı, takip ve gemi değişikliği kaptanın |
| Önce danışılır | `command.council_before_action` | Tehlike yokken bir zabitin onayı gerekir |
| **Ganimet saklanmaz** | `discipline.no_concealed_prize` | `conceal_prize` yasak, şiddet 3, herkes duyar |
| Ölçülü ceza | `discipline.measured_punishment` | Geri dönüşü olmayan ceza serdümensiz verilemez |
| Sandıktan rüşvet çıkmaz | `discipline.chest_buys_no_favour` | `bribe_from_chest` yasak, şiddet 2, tanıklar bilir |

**Tanımın alanları:** `schema_version`, `id`, `definition_version`, `lineage_id`, `category`, `historical_posture`, `enforcement`, `violation_action`, `capabilities_provided`, `capabilities_required`, `display`, `voter_leanings`, `hooks`. Fazlası ya da eksiği reddedilir. `hooks` içinde tek kayıt vardır: `{kind, payload}`.

`capabilities_provided` ve `capabilities_required`, bir Maddenin başka bir Maddeden beklediği yeteneği yazar. On iki tanımda ikisi de boştur, çünkü hiçbiri ötekine muhtaç değildir. İleride dolarsa, karşılığı bulunmayan beşli reddedilir. `article-definitions.json` içindeki `known_capabilities`, kullanılabilecek yetenek adlarının kapalı listesidir. `conflict-matrix.json` içindeki `capability_requirements` aynı ilişkiyi tabloda tutmak için ayrılmıştır ve bugün boştur.

**Hangisi oyunda sunulur.** On iki Madde de baştan, ilk turdan açıktır; başlangıç havuzu bunlardan oluşur. 1.0 hedefinin kalan 15 Maddesi henüz yazılmadı. Onları `progression.json` içindeki üç açılım beşer beşer açacak; açılan bir Madde ancak o turun `StartRun.unlocked_ids` listesindeyse önerilebilir. Yazılmamış Madde hiç sunulmaz.

Tek ek koşul “Ölçülü ceza” içindir. Derlenmiş içerikte bu Maddenin kapatabileceği en az bir seçenek yoksa (bölüm 8.1) onu ne kaptan ne mürettebat önerebilir. Oyuncu işe yaramayan bir Maddeyi oylatmaz.

### 3.1 Paylar

Pay birimi, ekonominin pay bloğudur. `role_share_units` içindeki 1, bir bloktur.

| Rol | Kim | Pay |
|---|---|---:|
| `deckhands` | `cohort.deckhands` | 10 |
| `gunners` | `cohort.gunners` | 7 |
| `artisans` | `cohort.artisans` | 5 |
| `quartermaster` | `crew.mercer` | 3 |
| `officer` | `crew.shaw`, `crew.baptiste`, `crew.cole`, `crew.rooke` | her biri 2 |
| `captain` | `captain.player` | 3–6, Maddeye göre |

- `[P]` Mürettebatın 33 payını hiçbir Madde değiştirmez. Madde yalnızca kaptanın payını ve ihtiyatı değiştirir.
- `[T]` Kaptan 3–6 pay, ihtiyat %5–25 arasındadır. Beş karakter de gemideyken en yüksek oran 6/39, yani %15,4'tür. Mercer öldüyse 6/36, yani %16,7 olur; turda en çok bir kişi öldüğü için oran bunu geçmez.
- `[P]` Kaptan ve üç grup her bölüşmede hak sahibidir. Ölen ya da gemiden ayrılan karakter, ondan sonra açılan ilk **hesapta** listeden çıkar; başkasının payı değişmez. Açık hesap değişmez: o kişi listedeyse payı yine `crew.distributed_shares` hesabına yazılır.
- Ağır yaralı (`incapacitated`) karakter gemidedir: her hesapta payını alır, ama oy veremez (bölüm 6.1).
- Toplam pay sabit değildir. Beş karakter de gemideyse kaptan 4 payla 37'nin 4'ünü alır. Mercer giderse toplam 34 olur, kaptanın payı yine 4'tür. Bu yüzden Madde kartı yalnızca kaptanın payını yazar; o anki toplamı ve yüzdeyi ekran hesaplar.
- Bu sayılar `prototypes/foundation/economy.json` ile aynıdır. Doğrulayıcı iki dosyayı karşılaştırır; ayrılırlarsa `ARTICLE_ECONOMY_MISMATCH` verir.

## 4. Kuruluş ve değişiklik

- `[P]` Kuruluş beş kurucu Maddeyi tek işlemde kurar. Oy yoktur, bu yüzden tur başında tıkanma olmaz. Beş `ArticleInstanceAdopted` ve bir `ArticleSetFounded` olayı yazılır.
- `[P]` Sonraki her değişiklik oyla olur ve bir Maddenin yerine başka bir **tam** Madde koyar. Yarım düzeltme yoktur.

| Tür | Ne zaman | Eski Madde |
|---|---|---|
| `adoption` | Yalnızca kuruluşta | Yok |
| `amendment` | Aynı soydan (`lineage_id`) bir Maddeye geçiş | Adı yazılmaz |
| `replacement` | Başka soydan bir Maddeye geçiş | `replaced_article_instance_id` ile adı yazılır |

`amendment` yalnızca `article-definitions.json` içindeki `amendment_successors` çiftleriyle olur. `[P]` Her çiftin dönüşü de listededir: kumpanya oyla verdiğini oyla geri alabilir. Doğrulayıcı, 42 geçerli beşlinin her birinden diğer hepsine tek tek değişiklikle ulaşıldığını sınar.

## 5. Bir teklifin hayatı

```text
eligible → drafted → debated → ballot_ready → passed
                │         │            │     → failed
                └─────────┴────────────┴────→ withdrawn
```

Oyundaki karşılığı:

| Komut | Aşama | Ne olur |
|---|---|---|
| `ProposeArticle` | `eligible → drafted → debated` | Teklif denetlenir ve masaya konur. Herkesin tutumu hemen hesaplanıp gösterilir. `ArticleProposed` yazılır. |
| `TakeArticlePosition` `support` veya `oppose` | `debated → ballot_ready → passed` veya `failed` | Kaptan sözünü söyler ve oylama aynı işlemde biter. |
| `TakeArticlePosition` `withdraw` | `→ withdrawn` | Kaptan kendi teklifini geri çeker. `ArticleProposalWithdrawn` yazılır. |

Mürettebatın teklifini komut değil sistem açar (bölüm 5.3). O da aynı `ArticleProposed` olayını yazar.

Durumda en çok bir açık teklif durur: `article_proposal`. Alanları `proposal_id`, `proposer_id`, `stage`, `change_kind`, `proposed_definition_id`, `replaced_article_instance_id`, `captain_position`. Teklif bitince alan `null` olur; sonuç olay kaydında kalır.

Her Madde olayı yedi ortak alan taşır: `event_id`, `sequence`, `watch`, `revision_id`, `article_instance_id`, `kind`, `transaction_id`. `revision_id` olaydan sonra yürürlükte olan revizyondur. `article_instance_id` kabul edilen örneği, ihlalde çiğnenen Maddeyi yazar; `ArticleSetFounded`, `ArticleProposed`, `ArticleProposalWithdrawn` ve kalan oylamada `null`dır. Bazıları bunlara alan ekler:

| Olay | Eklediği alanlar |
|---|---|
| `ArticleProposed` | `proposal_id`, `proposer_id`, `change_kind`, `proposed_definition_id` |
| `ArticleProposalWithdrawn` | `proposal_id`, `reason` |
| `ArticleBallotResolved` | `proposal_id`, `vote_id`, `proposed_definition_id`, `captain_position`, `eligible_weight`, `yes_weight`, `no_weight`, `majority_rule`, `outcome` |
| `ArticleViolationRecorded` | `fact_instance_id` |
| `ArticleSetFounded`, `ArticleInstanceAdopted`, `ArticleSetChanged` | yok |

Oyundaki kayıt iki olayda bir alan daha taşır: `ArticleBallotResolved` içinde `ballots`, `ArticleViolationRecorded` içinde `violation` ([07](../foundation/07-teknik-temel.md) TK-04). Kanıt dosyalarında bu iki alan yoktur.

`reason` üç değerden biridir:

| `reason` | Ne zaman |
|---|---|
| `captain_withdrew` | Kaptan kendi teklifini geri çekti |
| `port_departure` | Gemi limandan ayrıldı, teklif açık kalmıştı |
| `ballot_refused` | Mürettebatın teklifi bozuk kayıt yüzünden oylanamadı |

`port_departure` olayı terk edilen limanın vardiyasını yazar, varılan vardiyayı değil.

### 5.1 Çatışma ne zaman bakılır, oylama nasıl kilitlenmez

`[P]` Teklif değişikliği uygulandığında oluşacak beşlinin **tamamı** iki kez denetlenir:

1. **Teklif verilirken.** Çatışan teklif burada reddedilir ve hiç var olmaz. Geride bekleyen bir şey kalmaz, başka teklif hemen verilebilir.
2. **Oylanırken.** Yalnızca bozuk ya da eski kayda karşı ikinci bekçidir. Olağan oyunda burada ret çıkmaz. Çıkarsa ret hiçbir şeyi değiştirmez, teklif açık kalır ve aşağıdaki çıkışlar geçerlidir.

`[P]` Açık bir teklifin her aşamada çıkışı vardır:

- Kaptan kendi teklifini geri çekebilir.
- Limandan ayrılınca açık teklif kendiliğinden `withdrawn` olur (`port_departure`). Hiçbir teklif bir limandan ötekine taşınmaz.
- Kaptan mürettebatın teklifini geri çekemez. Bu teklif bozuk ya da eski kayıt yüzünden oylanamazsa kendiliğinden düşer: sistem reddin ardından ayrı bir işlemle teklifi kapatır ve `ballot_refused` yazar. Kanıt dosyası bunu iki girdiyle gösterir; oyunda ikisi tek kabuldür ve yalnızca bu olayı yazar. Oylanabilen bir teklifi bu yolla kapatmak yasaktır.

Olağan oyunda son iki çıkışa gerek kalmaz: masada teklif varken oyun yalnızca kaptanın cevabını bekler, limandan kalkılamaz. Bu iki kural, gemi limandan başka bir yolla çıkarsa ya da kayıt bozuk veya eskiyse çalışır.

Oy verenlerin listesi kayıtta durmaz, her oylamada o anki kişilerden ve tayfadan yeniden kurulur. Bu yüzden yanlış kurulmuş bir liste oyu durdurur ama teklifi düşürmez. Teklif masada kalır ve doğru listeyle oylanır.

Geri çekilen ya da düşen teklif revizyonu ilerletmez, bekleme süresi başlatmaz ve o limanın oy hakkını harcamaz. Kaptan aynı uğrakta yeni bir teklif verebilir. Harcanan kaptan işi geri gelmez.

### 5.2 Nerede ve ne sıklıkta

- `[P]` Teklif ve oy yalnızca kökende (`origin`) ya da liman siyasetinde (`port_crew_politics`) olur. Denizde (`at_sea`) olmaz.
- Kural ilk turda da açıktır. Öğretici yalnızca kaptanın öneri ekranını erteler (`voyage.json` `first_run`).
- 1.0'da kökende teklif sunulmaz. Köken yalnızca beş kurucu Maddeyi kurar (`AdoptStartingArticles`), oylama limanda başlar. Kanıt dosyası 001'deki köken oyu yalnızca kuralı sınar. Kökende liman kimliği boş olduğu için “limanda bir oy” sınırı orada işlemez.
- `[T]` Bir liman uğrağında en çok bir Madde oylanır (`maximum_ballots_per_port_call`). Sayılan şey teklif değil, sonuçlanan oylamadır.
- `[T]` Oylanan bölüm, geçse de kalsa da üç vardiya kapanır. 6. vardiyada oylanan bölüm 8'de kapalı, 9'da açıktır.
- `[P]` Kaptanlık için meydan okuma sürerken (`challenge_pending`, `active`, `deferred_for_combat`, `electorate_locked`) Madde teklif edilemez ve oylanamaz.
- Rakip uyarısını verdiği anda (`ChallengeWarned`) aşama `challenge_pending` olur ve oylama etkinleşene kadar öyle kalır; uyarı vardiyalarında da Madde oylanmaz. Tek istisna son seferin onayında (`CommitFinalVoyage`) yazılan uyarıdır: kayıt açmaz, aşama yazmaz, Maddeleri kapatmaz (`run.json` `final_voyage.confidence_test.closing_warning`). Eski siyaset sözleşmesinin `warning` ve `organizing` adımları aynı işlemde geçilir, oyun onlarda beklemez. Rakip geri çekilirse engel kalkar.

### 5.3 Mürettebatın teklifi `[T]`

Kaptanın adaleti düşünce mürettebat onu bağlamak ister.

**Ne zaman bakılır.** Her liman uğrağında bir kez. Limanın sırası `voyage.json` `port.order` içindedir:

1. Varış: sütunlar söner, Rooke'un varış denetimi yapılır.
2. Kaptan satar ve hesabı böler. Bölüşmenin Adalete etkisi işlenir.
3. Garantili mürettebat sahnesi oynanır, ardından Rooke'un denetimi yapılır.
4. **Mürettebatın teklifine bakılır.** Koşul Adaletin bu andaki değerini okur.
5. Kaptan işleri açılır.

Liman çöküşleri (tayfa kıtlığı, barutsuzluk, borç, parasızlık, açlık, sakat gemi) teklifin önüne geçmez: kaptan kalkmak isteyince açılır (`recovery.json` `port_moment`). Tutuklanma bunun dışındadır, varışta çözülür.

Satış, bölüşme ya da sahne yoksa o adım atlanır, teklife yine bakılır. Aynı uğrakta ikinci kez bakılmaz; “Bir gün daha kal” da yeniden baktırmaz.

Örnek: Adalet −2'dir ve son limandan beri değişmemiştir. Varışta söner ve −1 olur. Bölüşme ile sahne de değiştirmezse teklif gelmez.

**Koşullar.** Hepsi doğruysa bir teklif aranır:

- 4. uğrak ya da sonrası. İlk seferden önceki liman 1. uğraktır, köken sayılmaz.
- Adalet −2 veya altı.
- Bu turda ikiden az mürettebat teklifi gelmiş. Geçen, kalan ve düşen teklif de sayılır.
- Açık teklif yok, meydan okuma yok, bu uğrakta Madde oylanmamış.

**Hangi teklif.**

1. O an kaptanın da önerebileceği (bölüm 3'e göre açık, bekleme süresi dolmuş, çatışmayan) ve kaptan konuşmadan oylansa geçecek değişiklikler bulunur.
2. Sırayla Mercer, Baptiste, Cole, Shaw, Rooke'a bakılır. Eğilim farkı en az 1 olan ilk kişi teklif eder. Görevde olmayan kişi (bölüm 6.1) atlanır.
3. En büyük farkı yaratan değişikliği seçer. Eşitse `article-definitions.json` içindeki `definitions` listesinde önce gelen seçilir; kimlik sırasına bakılmaz.
4. Böyle bir değişiklik yoksa teklif gelmez ve sayaç artmaz.

Bu teklif o uğrağın oy hakkını kullanır. Kaptan destekler ya da karşı çıkar, geri çekemez. Cevap verilmeden kaptan işleri açılmaz. Zar yoktur.

## 6. Oylama

### 6.1 Kim, kaç oyla

| Oy veren | Ağırlık |
|---|---|
| Mercer 3, Shaw 2, Baptiste 2, Cole 2, Rooke 2 | `politics.json` `vote_blocks` |
| Güverteciler 10, topçular 7, zanaatkârlar 5 | `ceil(blok × mevcut tayfa / 48)`, en az 1 |

- Bölen her zaman 48'dir: `economy.json` `ship_limits.crew` alanındaki taban değer. Sahte Bölme gibi donanımlar ya da gemi değişikliği en yüksek Tayfayı oynatsa da bölen değişmez. Örnek: tayfa 41 iken topçular hep 6 oy eder.
- Kaptan oy vermez. Üç grup her oylamada listededir.
- Bir ana karakter ancak görevdeyse oy verir. Ölen ve ağır yaralanan listeden çıkar; iyileşen, ilk oylamada geri gelir. Kaptanlık oylamasında da kural aynıdır (`politics.json` `named_ineligible`).
- 1.0'da karakterin üç durumu vardır: görevde (`healthy`), ağır yaralı (`incapacitated`), ölü (`dead`). Nasıl yaralandığı ve öldüğü `politics.json` `named_crew_state` içindedir. Kanıt dosyaları görevdeki hafif yaralıyı (`wounded`), kaybolanı (`missing`) ve gemiden ayrılanı (`departed`) da tanır; 1.0'da hiçbir kural bu üçünü yazmaz.
- `[P]` Beş karakterin her biri ya oy verenler ya da gerekçesiyle dışarıda kalanlar listesindedir. Kimse iki yerde sayılmaz. Gerekçe `dead`, `missing`, `incapacitated` ya da `ineligible` olur; gemiden ayrılan kişi `ineligible` yazılır.
- `[P]` Her karakter bir oy, her grup tek bir toplu oy verir. Grubun ağırlığı üyelerinden yeniden toplanır. Bir oy bloğu bir üye kaydıdır (`block.deckhands.01`).
- `[P]` Oy `yes` ya da `no`dur. Çekimser yoktur. Kişi ya da blok ağırlığı 1–64, toplam 1–256'dır.

### 6.2 Oy nasıl çıkar `[T]`

Her tanımda sekiz oy verenin o Maddeyi ne kadar sevdiği yazar: `voter_leanings`, −2 ile +2 arası.

```text
puan = eğilim(yeni) − eğilim(eski) + kaptanın etkisi
kaptanın etkisi = güven adımı            (destekliyorsa)
                = güven adımının tersi   (karşı çıkıyorsa)
puan ≥ 1  → evet,  değilse hayır
```

| Kaptana güven | −5, −4 | −3, −2 | −1, 0, 1 | 2, 3 | 4, 5 |
|---|---:|---:|---:|---:|---:|
| Güven adımı | −2 | −1 | 0 | 1 | 2 |

Adımın işareti güvenin işaretidir. Dosyada yalnızca büyüklüğü yazar (`trust_step_by_absolute_trust`), işaret kuralı `trust_step_sign` alanındadır. Sana güvenmeyen kişi, sen destekleyince karşıya geçer. `[P]` Zar ve pay yoktur: ekranda görünen sonuç, oylanınca çıkan sonuçtur.

**Kaptanın sözü düşerse.** Kaptan bir Maddeyi çiğnerse sözü bir süre sayılmaz: kaptanın etkisi herkes için 0 olur. Hesap bekleme süresiyle aynıdır. İhlal `w` vardiyasında yazıldıysa etki, `w + 6`'dan küçük her vardiyada 0'dır. Örnek: 9. vardiyada çiğneyen kaptanın sözü 14'te sayılmaz, 15'te sayılır.

- `w`, kaptanın son `ArticleViolationRecorded` olayının vardiyasıdır. Saklamada bu, paranın saklandığı değil ortaya çıktığı vardiyadır.
- Yeni bir ihlal süreyi baştan başlatır. Süreler üst üste eklenmez.
- Ekranda yazan “kalan vardiya”, `w + 6` eksi şimdiki vardiyadır. Bekleme süresi mesajı da aynı yolla sayar.
- Kaptan bu sürede de destekler ya da karşı çıkar ve aşağıdaki bedeli öder.

**Sözün bedeli `[T]`.**

| Kaptan ne yaptı | Bedeli | Yazdığı olgu |
|---|---|---|
| Kendi payını azaltan bir teklifi destekledi ve teklif geçti | Adalet +1 | `fact.backed_a_smaller_share` |
| Kendi payını artıran bir teklifi destekledi ve teklif geçti | Adalet −2 | `fact.backed_a_larger_share` |
| Bir karakterin teklifine karşı çıktı | O kişinin güveni −1 | `fact.opposed_a_proposal` |

“Kaptanın riski” bu yüzden bedava değildir. Bedel “Teklifi destekle” düğmesinde önceden yazar. Bedel oylar sayıldıktan sonra işlenir, bu yüzden ekrandaki tahmini değiştirmez. Oylama reddedilirse bedel ödenmez. Kendi teklifine karşı çıkan kaptan da bedel ödemez; teklif yine de geçerse payı bedelsiz değişir. Aynı sayılar `article-rules.json` `position_effects` içindedir ve bir kez, olgu üzerinden uygulanır.

### 6.3 Eşik formülleri `[P]`

Hepsi tam sayıyla hesaplanır, yuvarlama yoktur.

| Kural | Geçer | Eşitlik |
|---|---|---|
| `strict_yes` | `evet × 2 > toplam` | Geçmez |
| `two_thirds_yes` | `evet × 3 ≥ toplam × 2` | Tam üçte iki geçer |
| `strict_challenger` | `rakip × 2 > toplam` | Kaptan kalır |

Örnek: toplam 33 iken 22 evet üçte ikiyi tutar, 21 tutmaz. Toplam 31 iken 21 gerekir.

- `[P]` Madde oyunun eşiği, oydan **önce** yürürlükte olan görev Maddesindeki `adoption_majority_rule` alanıdır. Yeni görev Maddesi kendi oylamasında kendi eşiğini kullanamaz. Oy listesinin `article_terms_snapshot_id` alanı o revizyonun kimliğini yazar.
- `[P]` Siyaset projeksiyonundaki `majority_rule` yalnızca kaptanlık oylaması içindir. Madde oyu onu okumaz.
- `[P]` Bir Madde geçişi zorlaştırabilir, `strict_yes` altına indiremez.
- `adoption_margin` her zaman `null`dır: Madde oyunda kararsızlık payı olmadığını yazar.
- `[P]` Madde oyu kaptanı indiremez, `deposed_by_vote` üretmez.

### 6.4 Örnek

Mevcut tayfa 41, herkesin güveni −1 ile 1 arasında, yani kaptanın etkisi 0. Kaptan “Derin sandık”ı önerir ve destekler (kanıt 002).

| Oy veren | Ağırlık | Eğilim farkı | Oy |
|---|---:|---:|---|
| Güverteciler | 9 | 2 − 1 = 1 | evet |
| Zanaatkârlar | 5 | 1 − 0 = 1 | evet |
| Mercer | 3 | 2 − 1 = 1 | evet |
| Baptiste | 2 | 2 − 1 = 1 | evet |
| Topçular | 6 | −1 − 0 = −1 | hayır |
| Shaw | 2 | −1 − 0 = −1 | hayır |
| Cole, Rooke | 2 + 2 | 0 | hayır |

Evet 19, hayır 12. 38 > 31 olduğu için geçer.

### 6.5 Sonuç

| | Geçti | Kaldı |
|---|---|---|
| Beş Madde | Biri değişir | Aynı kalır |
| Revizyon | +1 | +1 |
| Bölümün bekleme süresi | Başlar | Başlar |
| Uğrağın oy hakkı | Harcanır | Harcanır |
| Olaylar | `ArticleBallotResolved`, `ArticleInstanceAdopted`, `ArticleSetChanged` | `ArticleBallotResolved`, `article_instance_id: null` |

Kalan teklifte de revizyon ilerler, çünkü bekleme süresi ve son oylanan liman revizyonun parçasıdır.

## 7. Çatışma tablosu

`[P]` Tablo 12×12'dir ve simetriktir. Köşegen `self`, diğer her hücre `compatible` ya da `incompatible`dır. Eksik hücre “uyar” demek değildir, hatadır. Aynı bölümden iki Madde hiçbir zaman yan yana duramaz.

| Farklı bölümden çatışan çift | Neden |
|---|---|
| Üçte iki sözü × Tehlikede söz kaptanın | Üçte iki arayan kumpanya saldırıyı tek kişiye bırakmaz |
| Kaptanın riski × Önce danışılır | Altı pay, tek başına karar vermenin karşılığıdır |

- `[P]` Kazanan Madde yoktur. Sıra, dosya yeri ya da yenilik öncelik vermez. Beşli ya tümüyle geçer ya hiçbir şey değişmez.
- Oyuncu gerekçeyi `conflict_reasons` metninden okur. Çatışan her çift ayrı satırda bildirilir, iki kimlik alfabe sırasıyla yazılır.
- Yol: “Üçte iki sözü” isteyen kaptan önce “Önce danışılır”ı geçirir, sonraki limanda bunu önerir.

## 8. Engel ve ihlal

Her tanım `enforcement` yazar.

| Değer | Anlamı | `violation_action` |
|---|---|---|
| `hard_guard` | Aykırı iş yapılamaz. Seçenek kapalıdır, nedeni yazar. | `null` |
| `breachable` | Yapılabilir ama yazılır. | İşin adı |

- `[P]` Yalnızca davranış Maddeleri çiğnenebilir. Diğer dört bölüm bir hesabı ya da yetkiyi tarif eder, çiğnenecek bir şey yoktur.
- Davranış kancasındaki `action_id`, Maddenin adını verdiği iştir. `breachable` ise `violation_action` ile aynıdır. `hard_guard` ise engellenen işin adıdır, ihlal üretmez.
- `[P]` Engel saf ret verir: durum, revizyon, vardiya, olay sırası ve zar değişmez.
- Engel ve ihlal kendiliğinden çalışır. Bir Maddeyi çağıran ayrı bir oyuncu komutu yoktur.
- `[P]` Defterin korunumu ve sırası, kilitli anlık görüntüler, oy ağırlığının korunumu, savaş kuralları ve iki kayıp kuralı her Maddeden bağımsız engeldir.

### 8.1 Kod işi nasıl tanır

| `action_id` | Ne zaman |
|---|---|
| `ordinary_attack` | `ChooseContactOrder` `engage` |
| `pursuit` | `ChooseContactOrder` `pursue`. Av duruşundaki (`quarry`) gemiye verilen `signal` emri de |
| `flagship_change` | `ReplaceFlagship`. Kuralı `voyage.json` `flagship_change` içindedir, M4'te gelir |
| `conceal_prize` | Saklama **ortaya çıkınca** (`fact.concealment_exposed`) |
| `bribe_from_chest` | Rüşvet `company.cash` ile ödenince (`fact.bribe_from_chest`) |
| `irreversible_punishment_without_quartermaster_concurrence` | Olay ya da sahne seçeneğinin `article_action` alanı bunu yazınca |

**Sahte bayrak da kovalamacadır.** Kaçan gemiye `signal` vermek kovalamacayı kendisi başlatır, bu yüzden `pursue` ile aynı onayı ister. Tetikteki (`wary`) gemiye işaret vermek konuşmadır, onay istemez. `avoid`, `shadow` ve `buy_off` hiçbir zaman onay istemez. Saldırı ve kovalamaca yalnızca temas emridir; olay, sahne ve toparlanma seçenekleri (örneğin bir bataryayı basmak) onay istemez. Doğrulayıcı `voyage.json` emirlerini okur: kovalamaca ya da savaş başlatan bir emir bu tabloda yoksa hata verir.

**Zabit onayı `[T]`.** “Önce danışılır” yürürlükteyken onay verebilecek kişi, beş karakterden görevde olan biridir (bölüm 6.1).

- Güveni 0 veya üstündeyse razı olur. Bir kişinin razı olması yeter.
- Oyuncu kişi seçmez ve komut kişi taşımaz. İş açıksa ekranda razı olanların adı yazar.
- Temas `hunter` duruşundaysa ya da kovalamaca veya savaş başladıysa tehlike var sayılır, onay gerekmez.
- Soracak kimse kalmadıysa kaptan karar verir.
- Onay çıkmazsa oyun kilitlenmez: kaçan ya da tetikteki gemide `avoid` her zaman açıktır, avcıya karşı zaten onay gerekmez.

**Rüşvetin kaynakları.** Kod yalnızca olguya bakar. Hangi işin olguyu yazdığı bu tabloda kapalıdır; aynı liste `article-rules.json` `bribe_sources` içindedir.

| Kaynak | Kim öder | Kasadan ödenince |
|---|---|---|
| Memura rüşvet: `port_action.bribe_official` | Kasa ya da kaptan, `payer` | Olgu yazılır |
| Devriyeyi satın almak: `ChooseContactOrder` `buy_off` | Kasa ya da kaptan, `payer` | Olgu yazılır |
| Hâkimi satın almak: `recovery.arrested` `pay_the_magistrate` | Kasa | Olgu yazılır |
| Etkileri arasında `fact.bribe_from_chest` olan olay ya da sahne seçeneği | Kasa | Olgu yazılır |
| Tanığı susturmak: `port_action.silence_witness` | Kasa ya da kaptan, `payer` | Olgu yazılmaz. Para bir memura değil, bir tanığa gider |

- Bedelin tamamını tek kaynak öder. Kaptan kendi payından öderse olgu da ihlal de yazılmaz.
- Olgu Adaleti 1 düşürür. Rüşvet seçeneği bunun üstüne kendi Adalet kaybını yazmaz. “Sandıktan rüşvet çıkmaz” yürürlükteyse ihlal de 1 düşürür, toplam −2 olur.
- Olgunun görünürlüğü ihlalinkiyle aynıdır: `witnesses_only`.
- Yeni bir rüşvet yazan kişi önce bu tabloya satır ekler.

**Geri dönüşü olmayan ceza.** Asmak, ıssız adada bırakmak ya da sakat etmek gibi bir cezayı yazan içerik, o seçeneğe `article_action` alanını ekler.

- Alan yalnızca olay (`events`) ve sahne (`crew_scenes`) seçeneğinde bulunur. Başka seçenekte yazılmaz. Geri dönüşü olmayan her cezada ise zorunludur.
- Kabul ettiği tek değer `irreversible_punishment_without_quartermaster_concurrence` olur. Başka değer hatadır.
- Denetçi bir cezayı metinden tanıyamaz. Eksik alanı bulmak, içeriği okuyan kişinin işidir.
- “Ölçülü ceza” yürürlükteyse seçenek ancak Mercer razıysa açıktır. Aynı güven kuralı geçerlidir, başka bir zabitin onayı yetmez. Mercer razı değilse ya da görevde değilse seçenek kapalı görünür ve nedeni yazar. Başka bir davranış Maddesi yürürlükteyse alanın etkisi yoktur.
- `[P]` Aynı listede bu alanı taşımayan, koşulsuz (`requires: []`) ve hep görünen (`needs_role` yazmayan) en az bir seçenek daha bulunur. Kapanan ceza oyunu kilitlemez.
- Kural `article-rules.json` `content_option_tag` içindedir, yazım biçimi `SCHEMA.md` 3.7'dedir. `verify_m0_week3.py` alanı taşıyan her seçeneği ayrıca denetler.

### 8.2 Saklama

Ekonomideki `conceal` tutumu seçildiği anda ihlal yazılmaz: yalnızca Rooke'un gördüğü `fact.prize_concealed` doğar. Saklama dört yoldan ortaya çıkar ve dördü de `fact.concealment_exposed` yazar:

| Yol | Nerede |
|---|---|
| Suskunluk denetimi tutmaz ve Rooke konuşur. Rooke öldüyse defter Mercer'dadır ve ilk denetim her şeyi çıkarır | `economy.json` `concealment` |
| Hesap kapatmanın son denetimi yakalar | `economy.json` `concealment.settlement_audit` |
| Kaptan, kaptanlık oylamasından önce defteri açar | `politics.json` `last_actions` `open_the_books` |
| Kaptan keseyi kendisi getirir | `scene.clash_open_book` `bring_out_your_purse` |

Olguyu ne yazarsa yazsın kural aynıdır; kod yola değil olguya bakar. Olgu yazıldığı anda “Ganimet saklanmaz” yürürlükteyse ek olarak bir `ArticleViolationRecorded` yazılır. Başka bir davranış Maddesi yürürlükteyse yazılmaz; olgu ve dert yine doğar. Farkı şudur: ihlal yazılan kaptanın sözü Madde oylarında bir süre sayılmaz (bölüm 6.2).

İhlalin kanıtı `fact.prize_concealed` kaydıdır. Ortaya çıkan işin böyle bir kaydı yoksa ihlal yazılmaz. Örnek: kökende alınan kese (`fact.purse_taken`) Maddeler imzalanmadan önceki bir iştir. Ortaya çıkması olguyu ve derdi doğurur, Madde ihlali doğurmaz. Daha önce ortaya çıkmış bir saklama da yeniden sayılmaz.

### 8.3 İhlal kaydı

`[P]` Her ihlal tam bir `ArticleViolationRecorded` olayı ve tam bir `PoliticalFactInstanceV2` kaydı üretir. Alanlar: `schema_version`, `id`, `semantic_fact_id`, `source_system`, `source_event_id`, `source_sequence`, `watch`, `actor_id`, `subject_id`, `severity`, `interpretation`, `visibility_rule`, `witness_ids`, `causation_id`, `article_definition_id`, `article_instance_id`, `article_set_revision_id`, `hook_kind`, `action_id`, `evidence_ids`, `restitution_demand`.

Kod alanları işe göre şöyle doldurur:

| Alan | `conceal_prize` | `bribe_from_chest` |
|---|---|---|
| `witness_ids` | Defteri tutan tek kişi: Rooke, o yoksa Mercer | Sandığın anahtarını taşıyan herkes: Mercer ve Rooke |
| `evidence_ids` | Ortaya çıkan her saklamanın `fact.prize_concealed` kaydı. En az bir tane | Rüşveti kasadan çıkaran defter işlemi |
| `source_event_id`, `causation_id` | `fact.concealment_exposed` olayı | `fact.bribe_from_chest` olayı |
| `severity`, `visibility_rule` | 3, `public` | 2, `witnesses_only` |

- İki işte de `actor_id` `captain.player`, `subject_id` kumpanyanın `article_set_id` değeridir. `semantic_fact_id` `ArticleViolationRecorded`, `source_system` `articles`, `interpretation` ise `action_id` ile aynıdır. `source_sequence` hep `null`dır. Listeler harf sırasındadır.
- `id` bu ihlalin kimliğidir. `source_event_id` ihlale yol açan olayı gösterir, ihlal olayının kendisini değil.
- Görünürlük sözlüğü `public`, `witnesses_only`, `record_only`, `private`tır. Bugünkü iki Madde son ikisini kullanmaz.

**Tanık.** `[P]` Tanıklık göreve değil kişiye bağlıdır. Ölen, kaybolan ya da gemiden ayrılan kişi (`dead`, `missing`, `departed`) tanık olamaz. Ağır yaralı (`incapacitated`) kişi olur: gemidedir, defter ya da anahtar hâlâ ondadır. Uygun kimse yoksa `witness_ids` boş kalır, ihlal yine yazılır.

**Alındı.** Alındı (receipt), ihlali ilk elden bilenin elindeki kanıttır.

- `[P]` `public` ve `witnesses_only` ihlalde her tanık bir alındı alır. Bir alındı da oyuncuya gider. Başka kimse almaz. Sıra: önce tanıklar, sonra oyuncu.
- `public` ihlali kumpanyanın geri kalanı olgunun kendisinden duyar, bunun için alındı yazılmaz. `witnesses_only` ihlali başka kimse bilmez.
- `[P]` Oyuncu kendi ihlalini her zaman görür.

| Alındının alanı | Değeri |
|---|---|
| `id`, `fact_instance_id`, `observer_id` | Alındının, ihlalin ve bilen kişinin kimliği |
| `channel`, `source_id`, `source_receipt_id` | `direct`, işi yapan kişi (kaptan), `null` |
| `delivery_watch`, `fidelity`, `canonical_evidence` | İhlalin vardiyası, 100, `true` |
| `claim` | `semantic_fact_id` ve `action_id` |
| `player_visible` | `public` ise her alındıda `true`. `witnesses_only` ise yalnızca oyuncununkinde `true` |

**Sonuç.**

- `[P]` İhlal kendi başına dert, borç, meydan okuma, oy ya da kayıp doğurmaz. Bunlar siyaset kurallarıyla ayrıca çıkar: şiddet 1–2 `fact.article_breached_light`, 3 ve üstü `fact.article_breached_grave`, saklama ise `fact.concealment_exposed`. Bugünkü iki çiğnenebilir Maddeden `fact.article_breached_grave` çıkmaz; bu olgu sonra yazılacak Maddeler içindir. `fact.articles_upheld_at_cost` olgusunu Madde sistemi yazmaz, yalnızca içerik yazar.
- `restitution_demand` yalnızca kanıttır. `typed_no_obligation` yazar ve tutarı 0'dır. Geri ödeme ekonominin işidir.

## 9. Revizyon ve anlık görüntü

**Revizyon** beş örneği, bölümlerin bekleme sürelerini ve son oylanan limanı tutar. **Anlık görüntü** bir revizyonun dondurulmuş hâlidir; para ve oy hesapları onu okur.

`[P]` `ArticleSetSnapshotV1` tam on alan taşır: `schema_version`, `snapshot_id`, `article_set_id`, `article_set_revision`, `article_set_revision_id`, `captured_watch`, `source_transaction_id`, `ordered_article_instance_ids`, `resolved_hooks`, `term_sources`. İlk listedeki sıra bölüm sırasıdır. `resolved_hooks` beş kuralı bütün değerleriyle taşır. `term_sources` on üç terimin hangi Maddeden geldiğini yazar; “neden değişti?” ekranı bunu kullanır.

| Kural | Terimler (`semantic_term_id`) |
|---|---|
| Ganimet | `economy.claimant_role_share_units`, `economy.reserve_basis_points` |
| Yaralı | `economy.injury_compensation_units`, `economy.injury_eligible_injuries` |
| Görev ve oylama | `politics.adoption_electorate_rule`, `politics.adoption_majority_rule`, `politics.challenge_electorate_rule`, `politics.challenge_majority_rule` |
| Komuta | `command.flagship_change_authority`, `command.immediate_danger_authority`, `command.ordinary_attack_authority`, `command.pursuit_authority` |
| Davranış | `conduct.discipline_enforcement` |

Son terim davranış kuralının beş alanını birlikte taşır; eylem, şiddet ve görünürlük ayrı terim almaz. `electorate_rule` iki terimi birden besler. `adoption_margin` hep `null` olduğu için terimi yoktur. `term_sources` terim kimliğine göre harf sırasındadır.

- `[P]` Her revizyonun tek anlık görüntüsü vardır ve aynı işlemde alınır. Geçmeyen oylamanın revizyonu da buna dahildir. Sonraki değişikliğe kadar bütün hesaplar bu görüntüyü okur. `captured_watch` görüntünün alındığı vardiyadır, hesabın açıldığı vardiya değil.
- İki görüntü alan alan, sıra dahil karşılaştırılır. M0'da özet (hash) algoritması seçilmemiştir.

### 9.1 Üç okuyucu

| Projeksiyon | Ne zaman alınır | Alanları | Ne zamana kadar |
|---|---|---|---|
| Ekonomi | Hesap açılınca | `snapshot_id`, `source_article_id`, `reserve_rule`, `claimants`, `vote_override` | Bölüşmeye kadar |
| Yaralı hakkı | Savaş sonrası ya da yaralayan olayda | `id`, `currency`, `amount_by_grade` | Alacak ödenene kadar |
| Siyaset | Meydan okuma etkinleşince | `id`, `electorate_rule`, `majority_rule` | Oylama bitene kadar |

**Hesap ne zaman açılır.** Aynı anda en çok bir hesap açıktır.

- Açık hesap yokken kumpanyaya giren ilk ganimet, yük ya da iş ücreti (refakat, batık arama, geçiş) hesabı açar. Hesap o andaki Madde görüntüsünü ve hak sahiplerini kilitler.
- Bölüşmeye kadar gelen her ganimet, yük ve ücret aynı hesaba girer; arada Madde değişmiş olsa da.
- Bölüşmeden sonra gemide satılmamış yük ya da tekne kaldıysa aynı kabulde yeni hesap açılır ve o andaki görüntüyü kilitler. Örnek: bölüşmeden sonra dört birim yük kalır, aynı limanda “Kaptanın riski” geçer. Yük sonraki limanda satılınca eski Maddeyle bölünür, çünkü hesap oydan önce açılmıştır.
- Ambarda duran donanım hesap açmaz. Açık hesap yokken satılırsa hesabı o satış açar ve o andaki görüntüyü kilitler.
- Açık hesap, içindeki her şey gitse de açık kalır: kalan tekne bırakılsa ya da yük teslimde kaybedilse bile eski Maddelerini bir sonraki ganimete taşır.
- Olayların verdiği küçük para hesap açmaz, kasaya girer.

Aynı kural `economy.json` `share_blocks.account_rule` içindedir. Hangi hesabın bölünebilir olduğunu yanındaki `divisible_rule` yazar; ekrandaki karşılığı [07](../foundation/07-teknik-temel.md) TK-03'tedir.

- `[P]` Ekonominin beş, siyasetin üç alanı 2. haftanın biçimidir, genişletilmez. `vote_override` hep `null`dır. `source_article_id` anlamsız bir uyum kimliğidir.
- `[P]` Sonradan geçen Madde açık hesabı, doğmuş alacağı ve süren meydan okumayı değiştirmez. Bölüşme ve meydan okumanın her adımı terimleri kilitli görüntüden yeniden hesaplar; fark varsa reddeder.
- Bugün iki görev Maddesinin kaptanlık kuralı aynıdır. Kilidin doğru görüntüyü okuduğu oy sonucundan anlaşılmaz; sınama kilitteki `article_snapshot_id` değerine bakar.
- Kilit kaydı `article_snapshot_id`, `article_set_revision`, `context` ve `projection` taşır. Hesabın kaydında ayrıca `divided` (bölündü mü), meydan okumanınkinde `pre_lock_roster` (oy verenler), `eligible_weight`, `stage` ve `outcome` durur. `outcome` oylama bitene kadar `null`dır, sonra `captain_retained` ya da `deposed_by_vote` olur.
- Meydan okumada kilitlenen terimlerdir, kişiler değil. `pre_lock_roster` etkinleşme anının listesidir; oylama yapılırken liste ve `eligible_weight` o anki kişilerden ve tayfadan yeniden kurulup kayda yazılır. Oylamayı erteleyen savaşta ölen ya da ağır yaralanan bu yüzden oy veremez.
- `claimants` hak sahibi kimliğine göre harf sırasındadır. Ekonomi dosyasındaki liste kimlerin hak sahibi olduğunu söyler, sırayı değil.

**İhtiyat.** `reserve_rule` türü `percentage_floor`dur: `floor(company.cash × basis_points / 10000)`. `company.cash`, masraf, vadeli borç ve tazminat ödendikten sonra, ihtiyat adımından hemen önceki tutardır.

**Yaralı hakkının yolu.** Ekonomi, savaşın yaralı listesini çıkarır (`economy.json` `casualty_sequence`). Kaptanın savaş sonrası emri bir yarayı hafifletebilir (`voyage.json` `aftermath_orders`); borçlar bu emirden sonra açılır. Kalan her tedavi, iş göremez ve kalıcı kayıp için bir `injury_claim` borcu doğar. Borcun `original_amount` alanına `amount_by_grade` içindeki tutar yazılır. Kilit budur: borç açıldıktan sonra Madde değişse de tutar değişmez. Beş ana karakter bu listede yoktur; yaralanmaları ve ölümleri borç açmaz (`politics.json` `named_crew_state`). Ödeme sırası ve ihtiyattan önce gelmesi defterin kuralıdır, Madde bunu değiştiremez.

## 10. Zaman

`[P]` Hiçbir Madde komutu vardiyayı ya da limanı değiştirmez. Teklif ve oy, durumdaki vardiya ve limanla aynı değeri yazmak zorundadır. Vardiyayı yürüten sefer sistemidir. Kanıt dosyaları bunu `enter_article_boundary` girdisiyle açıkça gösterir.

## 11. Ret ve hata kodları

Biçim: `[KOD] fixture=<kimlik> transaction=<kimlik> detail=<açıklama>`.

- `[P]` Reddedilen girdi hiçbir şeyi değiştirmez ve hiçbir kimliği tüketmez.
- Oyun sırasında denetim aşağıdaki sırayla yürür ve ilk kalan adımda durur. O adımın bütün hataları birlikte döner. Oyundaki `Rejected` tek kod taşır: birden çok hata varsa metne göre ilk olanı.
- Dosya denetimi bütün hataları birden döner. Sıralama `diagnostic_precedence` listesine, eşitlikte metne göredir. Koddaki her hata kodu bu listededir.

| Sıra | Denetim | Kod |
|---:|---|---|
| 1 | Çatışma tablosu tam ve simetrik mi | `ARTICLE_CONFLICT_MATRIX_INVALID` |
| 2 | Girdi biçimi | `ARTICLE_ADOPTION_INPUT_INVALID` |
| 3 | Kimlikler yeni mi, oy listesi doğru revizyonu mu gösteriyor | `ARTICLE_ADOPTION_ID_INVALID` |
| 4 | Revizyon, yer ve vardiya tutuyor mu, yürürlükteki beşli sağlam mı | `ARTICLE_ADOPTION_INPUT_INVALID`, `ARTICLE_ADOPTION_SET_INVALID` |
| 5 | Meydan okuma sürüyor mu, gemi yazılan limanda mı | `ARTICLE_ADOPTION_BLOCKED` |
| 6 | Bu limanda oylandı mı | `ARTICLE_ADOPTION_PORT_LIMIT` |
| 7 | Teklifte: açık teklif var mı. Oyda: hazır teklif var mı | `ARTICLE_ADOPTION_BLOCKED` |
| 8 | Hedef ve soy | `ARTICLE_ADOPTION_TARGET_INVALID`, `ARTICLE_ADOPTION_LINEAGE_INVALID` |
| 9 | Oyda: açık teklifle aynı mı | `ARTICLE_PROPOSAL_MISMATCH` |
| 10 | Bekleme süresi | `ARTICLE_ADOPTION_COOLDOWN` |
| 11 | Oluşacak beşli | `ARTICLE_SET_CONFLICT` |
| 12 | Oyda: oy verenler ve oylar | `ARTICLE_ADOPTION_ELECTORATE_INVALID` |

`ARTICLE_CONFLICT_MATRIX_INVALID` komut çalışırken çıkar. Dosya denetimindeki eşi `ARTICLE_MATRIX_INVALID`dır: tablonun bölüm 7'deki çatışmalarla birebir aynı olduğunu sınar.

Kaptanın sözü için ayrı kod `ARTICLE_POSITION_INVALID`, kapalı iş için `ARTICLE_HARD_GUARD`dır. Oyuncunun gördüğü cümleler `player_messages` içindedir. Bir kodun iki cümlesi varsa ret `reason` değerini de taşır ve cümleyi o seçer:

| Kod | `reason` | Ne zaman |
|---|---|---|
| `ARTICLE_ADOPTION_BLOCKED` | `challenge_open` | Kaptanlık için meydan okuma sürüyor |
| `ARTICLE_ADOPTION_BLOCKED` | `proposal_open` | Masada başka bir teklif var |
| `ARTICLE_HARD_GUARD` | `officer_refuses` | “Önce danışılır” yürürlükte, uygun zabitlerin hiçbiri razı değil |
| `ARTICLE_HARD_GUARD` | `quartermaster_refuses` | “Ölçülü ceza” yürürlükte, Mercer razı değil ya da görevde değil |

`player_messages` içinde cümlesi olmayan bir rete oyundaki hiçbir düğme yol açmaz.

**Sayılar.** `[P]` `true` ve `false` sayı değildir. İşaretli değerler 64 bite sığar; taşma karşılaştırmadan önce reddedilir. Pay 0–256, `basis_points` 0–10000, şiddet 1–5, vardiya ve revizyon 0 veya üstüdür. Bozuk JSON, yanlış tür, eksik ya da fazla alan ve tekrarlanan kimlik hata döndürür, programı düşürmez.

## 12. Metin

Her tanımın `display` alanında Türkçe ve İngilizce üç metin vardır. İkisi de tam olmalıdır.

| Alan | Kural | En çok |
|---|---|---:|
| `name` | Kartın adı | 30 karakter |
| `text` | Kumpanyanın ağzından tek cümle | 140 karakter |
| `effect` | Oyundaki sonucu, düz sözle | 130 karakter |

Doğrulayıcı etki satırındaki yüzdeyi, kaptanın payını, tutarı, şiddeti ve kaptanın sözünün sayılmadığı süreyi kural değerleriyle karşılaştırır. Sayı değişip metin değişmezse hata verir. Rüşvet Maddesindeki Adalet kaybını ve iki Maddedeki güven eşiğini testler aynı yolla sınar. Bölüm adları `category_names` içindedir. Ekrandaki sözler [dünya belgesinin sözlüğüne](../foundation/01-dunya-ve-hikaye.md) uyar: kumpanya, ihtiyat, tazminat, zabit.

## 13. Kanıt dosyaları

On beş dosya, yirmi üç durum, 68 girdi: 55 kabul, 13 ret.

- **Oyların dayanağı.** Oylaması kabul edilen her durum `ballot_basis` taşır: gemideki tayfa, sekiz oy verenin güveni ve kaptanın son ihlal vardiyası. Doğrulayıcı ağırlıkları ve oyları bundan yeniden hesaplar.
- **Mürettebat teklifinin dayanağı.** Mürettebatın teklifini masaya koyduğu her durum `crew_proposal_basis` taşır: uğrak sırası, Adalet ve bu turda daha önce gelen mürettebat teklifi. Doğrulayıcı teklifin bölüm 5.3'ten gerçekten çıktığını sınar. 014'ün son durumunda teklif baştan açıktır, bu yüzden dayanak yazmaz.
- **Olay sırası.** `event_sequence` bu dosyalarda yalnızca Madde ve meydan okuma olaylarını sayar: kuruluş 6, teklif 1, geri çekme 1, geçen oy 3, kalan oy 1, ihlal 1. Meydan okumada uyarı (`ChallengeWarned`), etkinleşme (`ChallengeActivated`), erteleme, sürdürme, kilit ve sonuç 1'er sayılır. Durum kaç olay yaşadıysa sayaç oradan başlar. Oyunda sayaç bütün olaylarda ortaktır.
- **Burada görünmeyenler.** Sözün bedeli (bölüm 6.2) ve ihlalin Adalete etkisi siyaset kurallarınındır, bu dosyalarda yazmaz. 012'deki ertelemede ne kişiler ne tayfa değişir; bu yüzden yeniden kurulan liste etkinleşmedekiyle aynıdır. 012'nin sırası oyunda yalnızca bölünemeyip açık kalmış hesapta, sonraki limanda ya da hesap kapatırken görülür; dosya yalnızca kilidi sınar. `pending_work` hep boş, `rng_cursor` hep aynıdır: Madde kuralı ertelenmiş iş bırakmaz, zar çekmez.

**Girdilerin oyundaki karşılığı.** Dosyalardaki adlar küçük adımlardır, oyunun komut adları değildir.

| Dosyadaki girdi | Oyunda |
|---|---|
| `found_article_set` | `AdoptStartingArticles` |
| `draft_article_proposal`, öneren kaptan | `ProposeArticle` |
| `draft_article_proposal`, öneren mürettebat | Komut yok. Sistem bölüm 5.3'teki anda açar |
| `take_article_position` `withdraw` | `TakeArticlePosition` `withdraw` |
| `take_article_position` `support` ya da `oppose`, ardından `resolve_article_ballot` | Tek komut: `TakeArticlePosition` |
| `amend_article_snapshot` | Aynı oylama. Yeni revizyonun görüntüsünü de alır |
| `lapse_refused_proposal` | Ayrı komut yok. Bölüm 5.1'deki düşme, `TakeArticlePosition` kabulünün içinde olur |
| `enter_article_boundary` | `DepartPort` ve limana varış. Yeri ve vardiyayı sefer sistemi yazar |
| `project_economy_terms`, `open_economy_account` | Hesap açılır (bölüm 9.1) |
| `divide_economy_account` | `ChooseDivisionStance` |
| `project_injury_terms` | Savaş sonrası ya da yaralayan olay |
| `project_formal_vote_terms`, `activate_formal_challenge` | Meydan okuma etkinleşir |
| `defer_formal_challenge`, `resume_formal_challenge` | Savaş tehlikesi doğar, biter |
| `lock_and_resolve_formal_challenge` | `CallCompanyVote` |
| `record_article_violation` | Komut yok. Bölüm 8.1'deki olgu doğunca sistem yazar |
| `attempt_article_action` | `ChooseContactOrder`, `ReplaceFlagship`, `ChooseEventOption`, `ChooseDialogueOption` |

Destek ya da karşı çıkma, dosyalarda iki girdi ve iki `transaction_id`dir. Oyunda tek işlemdir ve oylamanın `transaction_id` değeri kalır. İlk girdi olay yazmaz, bu yüzden onun kimliği hiçbir olayda geçmez. Oyunda oylama reddedilirse kaptanın sözü de yazılmamış olur ve teklif `debated` aşamasında kalır; bozuk kayıttaki mürettebat teklifi bunun dışındadır, o düşer (bölüm 5.1). `ballot_ready` bu yüzden kayıtlı bir oyunda görülmez.

| Dosya | Neyi gösterir |
|---|---|
| 001 | Kuruluş oysuz kurulur; yaralı Maddesi 29–4 geçer |
| 002 | Olağan çoğunluk 19–12 geçer |
| 003 | 6. vardiyada Madde çiğneyen kaptanın sözü tam 12. vardiyada yeniden sayılır. Topçular ona güvenmediği için oylama 16–16 kalır; geçmez, revizyon ve bekleme yine ilerler |
| 004 | İki kez sayılan Mercer ve ölü Rooke'un oyu reddedilir |
| 005 | Uyumlu Madde, girdi sırası ne olursa olsun aynı sonucu verir |
| 006 | Çatışan teklif baştan reddedilir, oylama açık kalır, engel kalkınca aynı teklif kabul edilir. Geri çekilen teklif aynı limanda yeniden verilir, gemi ayrılınca düşer |
| 007 | Başka soydan değişiklik 23–8 geçer |
| 008 | Aynı teklif 8. vardiyada kapalı, 9. vardiyada açık |
| 009 | 37 paylık ekonomi terimleri ve yaralı tutarları |
| 010 | Kaptanlık oyunun terimleri; 33 blokluk liste ayrı durur |
| 011 | Ortaya çıkan saklamanın tanığı Rooke'tur, sandıktan rüşvetin tanıkları Mercer ile Rooke. Alındı yalnızca onlara ve oyuncuya gider, başka sonuç doğmaz |
| 012 | Eski hesap eski, yeni hesap yeni Maddeyi okur; meydan okuma sonradan değişen görev Maddesinden etkilenmez |
| 013 | “Üçte iki sözü” yürürlükteyken 33'te 21 evet yetmez, 22 evet tam üçte ikidir ve geçer |
| 014 | Mercer “Önce danışılır”ı getirir, kaptan karşı çıkar ve geri çekemez. Sözü sayılırken teklif 14–17 kalır, aynı limanda ikinci oylama açılmaz. Kaptan üç vardiya önce Madde çiğnemişse aynı kişilerle 23–8 geçer. Grupları unutan oy listesi reddedilir ama teklifi düşürmez. Eski bir kayıtta çatışan teklif kalmışsa oylama onu reddeder, sistem düşürür (`ballot_refused`) ve kaptan aynı limanda kendi teklifini verebilir |
| 015 | Razı zabit yokken saldırı, kovalamaca ve av gemisine `signal` kapalıdır; `avoid`, tetikteki gemiyle konuşmak ve avcıyla savaş açıktır. Güveni 0 olan tek zabit yeter. Geri dönüşü olmayan cezayı yalnızca Mercer açar. Kapalı iş hiçbir şeyi değiştirmez |

`python3 tools/verify_m0_week3.py` üç dosyayı, bu kanıtları, ekonomiyle uyumu, `voyage.json` temas emirlerini ve içerikteki `article_action` alanlarını denetler. 3. haftanın onay kartını ve denetim raporunu da okur: doldurulmamış yer, açık kutu, eksik onay ya da APPROVE dışında bir karar varsa geçmez. Örnek uygulamalar aynı dosyadadır:

| Bölüm | İşlev |
|---|---|
| 5.3 | `crew_proposal_due`, `choose_crew_proposal` |
| 6.1, 6.2 | `vote_block_weights`, `derive_article_ballots`, `captain_word_silenced` |
| 8.1 | `detect_article_action`, `agreeing_officers` |
| 8.3 | `derive_violation_witnesses` |

Bu sözleşmenin başka dosyalardan istediği şeyler de aynı betikte denetlenir (`verify_neighbour_files`). Eksikler çıktıda `transaction=neighbour` diye görünür ve betiği başarısız kılar.

| Dosya | Ne aranır |
|---|---|
| `SCHEMA.md`, `verify_foundation.py` | `article_action` alanı |
| İçerik | `article_action` taşıyan en az bir seçenek |
| `pressure.json`, `voyage.json`, `recovery.json`, `politics.json`, içerik | Kasadan ödenen rüşvet `fact.bribe_from_chest` yazar, görünürlüğü `witnesses_only`dir |
| `voyage.json` | Liman sırası: satış, bölüşme, sahne, mürettebatın teklifi, kaptan işleri. Sonuçlanan oylamayı sayan liman sınırı, her duruşta hep açık olan emir |
| `politics.json` | Kaptanın payını azaltan ve artıran Maddeye desteğin iki olgusu, `position_effects` ile aynı sayılar (bölüm 6.2). “Değişikliğe destek” sözü, kaptanın desteklediği bir teklif oylanınca tutulur. Kaptanlık oylamasında da ölü ve ağır yaralı karakter oy veremez |
| `economy.json` | En küçük havuz sabit bir sayı değildir, hesabın kendi görüntüsündeki toplam paya bakar. Ölen karakter sonraki hesapta çıkar, ağır yaralı karakter payını korur. Hesabı neyin açtığı `account_rule` alanında yazar: ganimet, yük ve iş ücreti; bölüşmeden kalan yük ya da tekne; ambardaki donanım ancak satılınca; olay parası açmaz (bölüm 9.1). Borç ile yaralı alacağının sırası `payment_order` alanındadır |
| `run.json` | Hesap kapatmanın son bölüşmesinde açık hesap, kilitlediği görüntüyü korur (bölüm 9.1) |
| `07-teknik-temel.md` | Bütün Madde olayları. `ProposeArticle` içinde `replaced_article_instance_id?`, `ChooseContactOrder` içinde `payer?`; ikisi de her komutta yazılmadığı için `?` taşır. Satışı ve bölüşmeyi sahneden önce kabul eden `PortAccountPending` durumu (`SellCargo`, `ChooseDivisionStance`, `FinishPortSales`); `PortActionPending` bölüşme kabul etmez; “Liman komutları” listesinde `SellCargo` ve `ChooseDivisionStance` yoktur |

## 14. Tarih ve duyarlılık

- `[P]` Metin “bu kumpanyanın Maddeleri” der. Bütün korsanları bağlayan bir yasa varmış gibi yazmaz. Beş bölüm bugünün oyun düzenidir. Bütün sayılar kurgudur.
- Döneme yakın kaynaklar ilham verir, kanıt sayılmaz. Tartışmalı yazarlık ve sonradan anlatılanlar kaynak notunda görünür kalır.
- `[P]` Oyun korsan oylamasını bugünün demokrasisi gibi göstermez. Zorlama, şiddet, sömürge ticareti ve kölelik düzeni silinmez.
- `[P]` Irk, köken, cinsiyet ve kölelik geçmişi hiçbir sayıyı değiştirmez. Ceza gösteri, ödül ya da kaynak değildir.

## 15. Bu belgenin söylemediği

- `[P]` Turu yalnızca `sunk_in_combat` ve `deposed_by_vote` bitirir. Maddeler üçüncü bir kayıp ekleyemez.
- Bölüm 5.3, 6.2 ve 8.1'deki `[T]` sayıları insanla denenmedi. Tur simülasyonu Madde değişikliklerini henüz oynamıyor. Bu sayılar çelişkisizdir, dengeli olduğu gösterilmemiştir.
- İçerikte `article_action` taşıyan seçenekler var (örneğin `event.fifth_of_september`, `event.candle_end`), bu yüzden “Ölçülü ceza” oyunda sunulur. Bu olaylar bir turda hiç gelmeyebilir; Maddenin oylatmaya değip değmediği insanla denenmedi. Son etiketli seçenek silinirse doğrulayıcı hata verir.
- 3. hafta yalnızca A hattı 5. işini kapatır. Üretim kataloğu, oyun kodu, erişilebilirlik ve insan denemesi ayrı işlerdir.
