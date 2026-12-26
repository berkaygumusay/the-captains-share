# İçerik şeması: olay, zincir, sahne, temas, toparlanma, gözlem, kapanış

Bu belge yazarlar içindir. Burada yazan biçime uyan her dosya oyuna girer. Uymayanı `tools/verify_foundation.py` satırıyla gösterir.

Yetki: [omurga](../../../docs/foundation/00-omurga.md) Bölüm 10. Kuralların nedeni: [05 Sefer, olay, ilerleme](../../../docs/foundation/05-sefer-olay-ilerleme.md). Dil ve hassas konular: [01 Dünya ve hikâye](../../../docs/foundation/01-dunya-ve-hikaye.md) Bölüm 9 ve 10. Kişiler ve hazır sahne kimlikleri: [02 Karakterler](../../../docs/foundation/02-karakterler.md).

## 1. Çalışma biçimi

1. `prototypes/foundation/content/` içinde kendi dosyanı aç. İki yazar aynı dosyada çalışmaz. Önerilen adlar: `events_weather_sea.json`, `chains_a.json`, `scenes_mercer.json`, `contacts.json`, `recovery_scenes.json`, `observations.json`, `epilogues.json`. Ad serbesttir; denetçi klasördeki bütün `.json` dosyalarını okur.
2. Yaz.
3. Çalıştır: `python3 tools/verify_foundation.py`. Hata sıfır olmalı. Uyarıların her birini oku: ya düzelt ya da neden kaldığını bil.
4. Yayın öncesi son kapı: `python3 tools/verify_foundation.py --strict`. Bu kapıda eksik dosya, yazılmamış başvuru ve taban altı sayı da hatadır.

## 2. Dosyanın dışı

```text
{
  "schema_version": 1,
  "id": "foundation.content.<dosya_adi>",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "memory_facts": [ ... ],      isteğe bağlı
  "promise_rules": [ ... ],     isteğe bağlı
  "events": [ ... ],            aşağıdaki yedi listeden en az biri
  "chains": [ ... ],
  "crew_scenes": [ ... ],
  "contacts": [ ... ],
  "recovery_scenes": [ ... ],
  "observations": [ ... ],
  "epilogues": [ ... ]
}
```

Yalnızca tam sayı kullanılır. Bilinmeyen alan hatadır. Bir alan boşsa `[]` veya `null` yazılır, atlanmaz. İsteğe bağlı alanlar tablolarda "isteğe bağlı" diye işaretlidir.

## 3. Ortak parçalar

### 3.1 Kimlik

`önek.kisa_ingilizce_ad`. Küçük harf, rakam, alt çizgi. Önekler: `event`, `chain`, `scene`, `contact`, `recovery`, `observation`, `epilogue`, `flag`, `promise`, `fact`, `grievance`, `card`. Bir kimlik bütün dosyalarda bir kez tanımlanır. Seçenek kimliği öneksizdir ve kendi olayının içinde tektir: `haul_it_up`.

### 3.2 Metin

Her metin `{"tr": "...", "en": "..."}` olur. İki dil de doludur. Sınırı aşan metin uyarı verir.

| Parça | En çok sözcük |
|---|---:|
| `title` | 6 |
| Olay ve toparlanma `body` | 60 |
| `setting`, `first_sight`, `identified` | 35 |
| Konuşma satırı | 25 |
| Seçenek `label`, söz `text` | 14 |
| `result`, `reply`, kapanış metni | 35 |
| Gözlem | 25 |
| `flag_shown` | 8 |

**Yer tutucular.** Yalnızca şunlar: `{captain_name}`, `{ship}`, `{port}`, `{region}`, `{speaker}`, `{other}`, `{third}`, `{enemy}`, `{count}`, `{amount}`, `{watches}`, `{to}`, `{promise_text}`, `{value}`, `{threshold}`, `{percent}`, `{services}`, `{name}`, `{date}`, `{place}`. İngilizce metinde ayrıca `{captain.they}`, `{captain.them}`, `{captain.their}`.

- İki dilde aynı yer tutucular bulunur.
- Türkçede ek yapıştırılmaz: "`{port}'a`" hatadır. Ya hâl eki yer tutucunun içine yazılır (`{port:dat}`; haller `nom acc dat loc abl gen`) ya da cümle ek istemeyecek biçimde kurulur. `{captain_name}` hâl almaz.
- Çoğul İngilizcede: `{count|coin|coins}`. Bu biçim **yalnız sözcüğü** yazar, sayıyı yazmaz. Sayı ayrıca `{count}` ile yazılır: `{count} {count|coin|coins}` → “3 coins”. Türkçede sayıdan sonra çoğul eki gelmez, yalnız `{count}` yeter: `{count} sekizlik`.

### 3.3 Koşul

```text
{ "state": "ship.crew", "operator": "less_than_or_equal", "value": 24 }
```

Bir listedeki koşulların **hepsi** tutmalıdır. Boş liste "her zaman" demektir.

| Durum | Değer | İşleçler |
|---|---|---|
| `ship.hull`, `ship.rigging`, `ship.crew`, `ship.readiness`, `ship.powder`, `ship.provisions` | tam sayı | altısı da |
| `company.cash`, `company.reserve`, `company.debt`, `captain.share` | tam sayı | altısı da |
| `pressure.value` (0–20), `pressure.stage` (1–5) | tam sayı | altısı da |
| `pillar.fairness`, `pillar.fortune`, `pillar.courage`, `pillar.seamanship` (−5…5) | tam sayı | altısı da |
| `trust.crew.mercer` … `trust.cohort.artisans` (−5…5) | tam sayı | altısı da |
| `run.voyage` (1'den), `run.watch` (1'den, tur boyunca) | tam sayı | altısı da |
| `alive.crew.mercer` … | true / false | `equals`, `not_equals` |
| `flag.<ad>` | true / false veya tam sayı | tam sayıda altısı da |
| `route.region` | bölge kimliği | `equals`, `not_equals` |
| `route.tag` | [voyage.json](../voyage.json) `route_tags` listesinden | `equals` = etiket var, `not_equals` = etiket yok |

`alive.<kişi>` "sağ ve görev başında" demektir. Ağır yaralı veya ölü kişi için yanlıştır. Bunun nasıl olduğunu yalnızca bir kural yazar: ağır kayıplı bir tam savaş (`politics.json` `named_crew_state`, anlatımı [04](../../../docs/foundation/04-ekonomi-siyaset-baski.md) Bölüm 4.6). İçerik adı bilinen kişiyi yaralayamaz, öldüremez; `injury` etkisi adsız tayfa içindir. Hiç yazılmamış bayrak `false` sayılır.

Bazı bayrakları oyun kendisi yazar; içerik onları yalnızca okur: `flag.arc_<kişi>_1` ve `_2` (yay adımı bitti), `flag.arc_lead_<kişi>`, `flag.arrested`, `flag.flagship_changed` (gemi değişti, [05](../../../docs/foundation/05-sefer-olay-ilerleme.md) Bölüm 9.5).

### 3.4 Etki

Etkiler yazıldığı sırayla uygulanır. Sınır dışı sayı hatadır.

| `op` | Alanlar | Sınır | Not |
|---|---|---|---|
| `resource` | `target`, `delta` | aşağıdaki tablo | Gemi değerleri 0'da, Gövde savaş dışında 1'de durur |
| `pillar` | `pillar`, `delta` | −2…2, 0 olamaz | `fairness`, `fortune`, `courage`, `seamanship` |
| `trust` | `who`, `delta` | −2…2, 0 olamaz | Beş kişi veya üç grup. Kişi ölü veya ağır yaralıysa hiçbir şey yapmaz |
| `pressure` | `delta` | −3…3, 0 olamaz | |
| `promise` | `id`, `to`, `due_watches`, `text` | süre 4–12 | Bkz. 3.6 |
| `resolve_promise` | `id`, `result` | `kept`, `broken` | Söz verilmemişse hiçbir şey yapmaz |
| `grievance` | `definition`, `owner`, `severity` | şiddet 1–3 | Tanımlar `politics.json` içindedir, yeni tanım yazılmaz |
| `resolve_grievance` | `definition` | | |
| `fact` | `id`, `visibility` | `public`, `witnesses_only`, `private`, `record_only` | Bkz. 3.5 |
| `flag` | `id`, `value` | true / false / tam sayı | `id` tam yazılır: `flag.buoy_robbed` |
| `schedule` | `kind`, `id`, `after_watches` | 1–8 | `event`, `crew_scene`, `contact` |
| `card` | `action`, `id` | `add`, `remove` | Kart `cards.json` içinde olmalı. `remove`: kart destede yoksa hiçbir şey olmaz. `add`: kopya sınırı doluysa hiçbir şey olmaz. İki durumda da seçenek panelinde bu etki gösterilmez |
| `injury` | `count`, `grade` | 1–4 | `treatment`, `incapacitation`, `permanent_loss` |
| `cargo` | `units`, `value` | 0–4 birim, 5–120 değer | İnsan asla yük olarak yazılmaz |

| `resource` hedefi | En az | En çok |
|---|---:|---:|
| `ship.hull` | −6 | 6 |
| `ship.rigging` | −5 | 5 |
| `ship.crew` | −6 | 8 |
| `ship.readiness` | −4 | 4 |
| `ship.powder` | −4 | 4 |
| `ship.provisions` | −6 | 10 |
| `company.cash` | −60 | 60 |
| `company.reserve` | −40 | 40 |
| `company.debt` | −40 | 60 |
| `captain.share` | −20 | 10 |

**Kumpanya borcu.** `company.debt` azalırken 0'da durur; artan kısım ödenmez ve kimseye geri verilmez. İçeriğin eklediği borç [economy.json](../economy.json) `loans.due_port_calls` kadar liman uğrağı sonra ödenir ve borç tavanını geçmez.

**Para ödetiyorsan koşul yaz.** `company.cash`, `company.reserve` veya `captain.share` azalıyorsa seçeneğin `requires` listesinde en az o kadar para koşulu bulunur. Gemi değerleri kayıptır, ödeme değildir; koşul gerekmez.

### 3.5 Olgu

- Kimlik `politics.json` içindeki `facts` listesindeyse **etkisi kendiliğinden gelir.** Örnek: `fact.storm_mastered` zaten Denizciliği 2 artırır. Aynı sütunu bir de `pillar` ile yazma; denetçi uyarır.
- Listede olmayan olgu yalnızca hatıradır: "neden değişti?" ekranında ve sonda görünür, kendi başına bir şey değiştirmez. Adını dosyanın `memory_facts` listesine yazman gerekir.
- Söz vermek o kişinin güvenini kendiliğinden 1 artırır. Ayrıca `trust` yazma.
- Sütunda 2 puanlık değişim, o sütuna değer veren kişilerin güvenini de oynatır. Kural `politics.json` içindedir.

### 3.6 Söz

Askıda söz bırakılmaz. İçerikte verilen her sözün cevabı iki yoldan biriyle gelir (dilekçeye verilen sözlerin kuralı `politics.json` içindedir, buraya yazılmaz):

1. **Devam içeriği.** Sözü veren seçenek aynı etki listesinde bir `schedule` yazar. Çağrılan içerikte hem `kept` hem `broken` sonucu bulunur. `after_watches + 3`, `due_watches` değerini geçmez; çünkü zamanlanan içerik en geç üç vardiya gecikir.
2. **Kural.** Dosyanın `promise_rules` listesine yazılır: `{ "id": "promise.first_chase", "kept_by_facts": ["fact.prize_taken"] }`. İsteğe bağlı alanlar: `kept_when` (koşul listesi), `broken_by_facts`, `note`.

Kuralı yazılmış ama hiçbir seçeneğin vermediği söz de hatadır.

Süre dolunca tutulmamış söz kendiliğinden bozulur. Aynı anda en çok iki söz açık olur; üçüncü sözü isteyen seçenek oyunda kapalı görünür. Bu yüzden söz veren seçenek hiçbir zaman tek açık seçenek olamaz.

### 3.7 Seçenek

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id` | evet | Öneksiz kısa ad |
| `label` | evet | Oyuncunun okuduğu eylem |
| `requires` | evet | Koşul listesi. Boşsa her zaman açık |
| `effects` | evet | En az bir etki |
| `result` | olay | Sonuç metni |
| `intent`, `reply` | sahne | Niyet ve karşıdakinin cevabı |
| `needs_role` | isteğe bağlı | Bu roldeki kişi yoksa seçenek gizlenir |
| `risk` | isteğe bağlı | `{ "percent", "effects", "result" }` |
| `ends_chain` | isteğe bağlı | Zinciri bilerek bitirir. Yalnızca `true` yazılır |
| `article_action` | geri dönüşü olmayan cezada zorunlu | Yalnız `events` ve `crew_scenes` seçeneklerinde. Tek değeri `irreversible_punishment_without_quartermaster_concurrence` |

- Seçenek sayısı 2–5'tir. En az biri `requires: []` olur, `needs_role` ve `article_action` taşımaz.
- **`article_action`.** Asma, ıssız adaya bırakma, sakat bırakma gibi geri alınamaz her cezaya yazılır. Dayak, zincir, payı kesme ve gemiden indirme ceza sayılır ama geri alınamaz değildir; bu alanı istemez. “Ölçülü ceza” Maddesi yürürlükteyse ve Mercer razı değilse oyun bu seçeneği kapatır, nedenini yazar. Bu yüzden aynı listede alansız ve koşulsuz bir seçenek hep bulunur.
- **Kapalı seçenek ne zaman gizlenir?** Tutmayan koşullarından biri `flag.*` veya `alive.*` ise seçenek hiç gösterilmez. Başka her kapalı seçenek görünür kalır ve neden kapalı olduğu yazar (“Kasada 10 sekizlik gerekir”). Bir seçeneğin iki hâlini yazacaksan ikisini aynı bayrağa ters koşulla bağla: oyuncu yalnız birini görür. Bayraklar ve kişiler nasıl olursa olsun ekranda **en az iki** seçenek kalmalıdır; denetçi bütün birleşimleri dener. Olayın ya da sahnenin zaten şart koştuğunu doğru sayar: `eligible` listesindeki koşullar ve onsuz oynanmadığı kişiler (`speaker`, `others`, `block` katılımcısı).
- **Risk.** Yüzde 10 ile 60 arasındadır ve oyuncuya aynen gösterilir. Tutarsa `risk.effects` normal etkilere **eklenir**, `risk.result` normal sonucun yerine okunur. Bir seçenekte en çok bir risk olur. Gizli zar yoktur.
- Bir seçenek ötekinden her bakımdan iyiyse denetçi uyarır. Her seçenek savunulabilir olmalıdır.
- Sahne niyetleri: `reassure`, `promise`, `threaten`, `concede`, `lie`, `investigate`, `defer`, `refuse`.

**Oyuncu ne görür?** Gemi, para, sütun ve Baskı etkileri sayı olarak; güven etkisi kişi ve yön olarak; `schedule` "bunun devamı olabilir" diye; tanıklar adla. Tam tablo: [06 Zorluk, erişilebilirlik, görünürlük](../../../docs/foundation/06-zorluk-erisilebilirlik-gorunurluk.md).

### 3.8 İçerik uyarısı

Kölelik, sömürge şiddeti, zorlama veya tıbbi içerik geçiyorsa `content_tags` yazılır: `slavery`, `colonial_violence`, `coercion`, `medical`. Olay, sahne, temas ve toparlanma sahnesinde kullanılabilir.

### 3.9 Resim

Olay, sahne ve toparlanma sahnesi `art` alanı taşır: `{ "scene": "storm_sea", "props": ["broken_spar"] }`. Bir zemin sahnesi, en çok üç eşya. İki liste de [voyage.json](../voyage.json) `event_art` içinde kapalıdır. Listede olmayan bir resme ihtiyacın varsa listeyi değil metni değiştir. Hava, ışık ve Baskı rengi oyunun durumundan gelir, buraya yazılmaz.

### 3.10 Metnin ikinci hâli

Aşağıdaki alanlar yalnızca hikâye dosyalarında ([characters.json](characters.json), [ports.json](ports.json)) kullanılır. Yedi listenin birine yazılırsa hatadır.

| Alan | Ne zaman okunur | Kural |
|---|---|---|
| `text_if_<hâl>` | `<hâl>` tutunca `text` yerine | `<hâl>` ya bir bayrağın öneksiz adıdır (`page_41_told`, `tarrant_truth_out`) ya da `<kişi>_absent`: o kişi ölü veya ağır yaralı |
| `if_lost_if_<hâl>` | Aynı, `if_lost` yerine | Aynı |
| `harrow_line_rule` | `harrow_line` tablosunun okunma sırası | Tablonun anahtarları bayraktır; yazıldığı sırada ilk doğru olan okunur. `voyage.json` `harrow_return` içindeki her son için bir satır gerekir |

- Asıl metin hep yanında durur. İkinci hâl aynı yer tutucuları taşır.
- Hâl, seçilen seçeneğin etkileri işlenmeden önceki duruma göre sınanır. İkisi birden tutuyorsa önce yazılan okunur.

## 4. Olay (`events`)

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `art`, `title`, `body`, `options` | evet | `art`: bkz. 3.9 |
| `family` | evet | `weather_sea`, `ship_upkeep`, `stores_health`, `order_aboard`, `rumour_fortune`, `coast_wreck`, `crown_law`, `strangers`, `ledger_debt` |
| `pool` | evet | Aşağıdaki tablo |
| `chain` | evet | Zincir kimliği veya `null` |
| `eligible` | evet | Koşul listesi |
| `participants` | evet | Rol listesi, boş olabilir |
| `weight` | isteğe bağlı | 1–30, olağan 10 |
| `run_cap`, `cooldown_watches` | isteğe bağlı | Olağan 1 ve 0 |
| `voyages` | isteğe bağlı | `{ "min": 2, "max": 5 }` |
| `region_any`, `tags_any` | isteğe bağlı | Listeden biri yeter |
| `ports_any` | isteğe bağlı | Liman kimlikleri. Olay denizde gelir; bu yüzden seferin **varış limanı** listedeyse uygundur |
| `relevance` | isteğe bağlı | Koşullar tutarsa ağırlık 1,5 katına çıkar |
| `content_tags` | isteğe bağlı | |

| `pool` | Ne zaman gelir |
|---|---|
| `standard` | Olay seçici, koşullar tutunca |
| `chain_opener` | Olay seçici, zincir açılabiliyorsa. `chain` dolu olmalı |
| `follow_up` | Yalnızca bir `schedule` çağırırsa |
| `evergreen` | Başka hiçbir olay uygun değilse. Koşulsuz, bölgesiz, etiketsiz, `block` katılımcısız. Aile başına bir tane |
| `first_run` | Yeni oyuncunun ilk seferinin ilk vardiyası |

**Katılımcı:** `{ "role", "who", "if_absent", "stand_in" }`. Roller `speaker`, `other`, `third`. `if_absent`: `block` (olay gelmez), `substitute` (yerine `stand_in` geçer), `drop` (rol boş kalır, `needs_role` seçenekleri gizlenir). Metinde kişi adı yerine `{speaker}` yaz; ad ancak `block` varsa düz yazılabilir. Yerine grup geçerse "yaşlı bir güverteci", "topçulardan biri" veya "marangoz yamağı" görünür.

## 5. Zincir (`chains`)

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `title` | evet | |
| `key_people` | evet | Biri ölür veya ayrılırsa zincir kapanır |
| `min_watches_to_finish` | evet | Son halkaya kadar gereken vardiya; her `after_watches` için 3 ekle |
| `last_opening_voyage` | isteğe bağlı | 1–4 |
| `steps` | evet | 2–6 satır: `{ "step", "kind", "id" }`. Sıra 1'den başlar, en çok 4. Aynı sırada birden çok dal olabilir |
| `if_broken` | evet | `{ "text", "effects" }`. Zincir yarıda kalırsa bir kez gösterilir |

- 1. halka tek bir `chain_opener` olayıdır.
- Sonraki her halkayı önceki bir halkanın seçeneği `schedule` ile çağırır. Zincir geri dönmez.
- Son sıradan önceki her seçenek ya çağırır ya da `ends_chain: true` yazar. Temasın sonuçları zinciri kendiliğinden bitirir.
- Halka olan olay 144 olayın içinde, sahne 40 sahnenin içinde, temas 20 temasın içinde sayılır.

## 6. Mürettebat sahnesi (`crew_scenes`)

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `art`, `title`, `options` | evet | `art`: bkz. 3.9 |
| `type` | evet | `arc`, `clash`, `ordinary`, `final`, `follow_up` |
| `speaker` | evet | Beş kişiden biri. Yoksa sahne gelmez |
| `others` | isteğe bağlı | Sahnedeki öteki kişi veya gruplar. `clash` ikinci bir ana karakter ister |
| `arc_step` | yalnız `arc` | 1, 2, 3 |
| `place` | evet | `port`, `sea`, `any`, `final` |
| `chain`, `eligible` | evet | `null` ve `[]` olabilir |
| `setting` | evet | Odayı kuran bir iki cümle |
| `lines` | evet | 1–5 satır: `{ "who", "text" }`. `who`: `speaker`'daki kişi, `others`'tan biri veya `captain.player` |
| `ports_any` | isteğe bağlı | Yalnız `place` alanı `port` olan sahnede. Sahne yalnız bu limanlarda oynar |
| `weight`, `voyages`, `content_tags` | isteğe bağlı | |

15 yay sahnesinin ve 10 çarpışmanın kimliği, koşulu ve sorusu [characters.json](characters.json) içinde hazırdır; oradan alınır, değiştirilmez. Kalan 15 sahne: kişi başına iki `ordinary`, bir `final`. Yay sahnesinin 1. ve 2. adımı bitince `flag.arc_<kişi>_<adım>` bayrağını oyun kendisi yazar; sıradaki adımı da oyun çağırır. Bunlar için `flag` veya `schedule` yazma. 3. adımda sonucu seçenek yazar: ilk sonucun seçeneği `characters.json` içindeki koşulları `requires` olarak taşır ve o sonucun bayrağını (örneğin `flag.arc_mercer_told`) `true` yapar; koşulsuz seçenek ikinci sonucun bayrağını yazar.

**3. adımın sonuç metni.** `characters.json` içindeki `outcomes[].text`, 3. adımda seçilen seçeneğin `reply` metninden hemen sonra, aynı ekranda okunur. `reply` bunu bilerek yazılır ve aynı şeyi söylemez.

**Çarpışma 3. adımdan önce gelir.** Öne çıkan iki kişinin çarpışması oynanana veya iptal olana kadar ikisinin de 3. adımı bekler, zamanı gelmiş olsa bile. Çarpışma bir yayı kapattıysa (o yayın ikinci sonucunun bayrağı `true` ise, örneğin `flag.arc_cole_unmended`) o yayın 3. adımı hiç oynamaz.

**Kişi yoksa.** `speaker` veya `others` içindeki kişilerden biri ölü veya ağır yaralıysa sahne oynamaz. Metinde adı geçen ama listede olmayan kişi sahneyi durdurmaz; o kişiye bağlı seçeneğe `alive.<kişi>` koşulu yaz.

Mercer, Baptiste ve Rooke kaptana "siz" der. Shaw ve Cole "sen" der.

## 7. Temas (`contacts`)

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `chain`, `eligible` | evet | |
| `pool` | evet | `standard`, `first_run`, `follow_up`, `final_temptation`, `final_hunter` |
| `tier` | evet | Değeri: `soft`, `normal`, `hard`, `patrol` |
| `enemy` | evet | Tehlikesi: `combat/enemies.json` kimliği |
| `stance` | evet | `quarry` kaçar, `wary` bekler, `hunter` senin için gelir. `patrol` hep `hunter` |
| `flag_shown`, `first_sight`, `identified` | evet | İlk bakış, tanıma düzeyi 1 ve 2 metinleri |
| `cargo_class` | evet | `economy.json` yük sınıfı veya `null` |
| `parley` | yalnız `wary` | `{ "text", "effects" }`. "İşaret ver" emrinin sonucu |
| `outcomes` | evet | `taken`, `sunk`, `enemy_escaped`, `player_escaped`, `player_surrendered`, `declined`. `hunter` için `declined` yazılmaz |
| `weight`, `voyages`, `region_any`, `tags_any`, `content_tags` | isteğe bağlı | |

`quarry` düşmanın kovalamaca rolü `pursue`, `hunter` düşmanınki `evade` olmalıdır. Alınan ganimetin değeri, savaşın olguları ve Baskı artışı sistemden gelir. `outcomes` içine yalnızca bu temasa özgü ek etki yazılır; çoğu zaman `[]` doğrudur. `outcomes` ve `parley` para ödetemez, çünkü seçenek değildir.

## 8. Toparlanma sahnesi (`recovery_scenes`)

Çöküş durumunu, çıkışları, bedelleri ve düğme metinlerini [recovery.json](../recovery.json) tutar. Burada yalnızca durumun anlatımı ve her çıkışın sonuç metni yazılır.

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id` | evet | `recovery.<durum>_<ayırt_edici>`; `recovery.json` kimliklerinden farklı olmalı |
| `state` | evet | `recovery.starving`, `recovery.short_handed`, `recovery.penniless`, `recovery.in_debt`, `recovery.no_powder`, `recovery.arrested`, `recovery.crippled` |
| `place` | evet | `sea` veya `port` |
| `eligible`, `art`, `title`, `body` | evet | `art`: bkz. 3.9 |
| `exit_results` | evet | O yerdeki **bütün** çıkışlar için bir sonuç metni |
| `weight`, `content_tags` | isteğe bağlı | `recovery.short_handed` anlatılıyorsa zorla adam alma çıkışı yüzünden `coercion` yazılır |

## 9. Gözlem (`observations`)

Karar istemez, hiçbir şeyi değiştirmez, doğru bir bilgi verir.

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `eligible`, `text` | evet | |
| `reveals` | evet | Bilgi türü, aşağıdaki tablo |
| `speaker` | evet | Beş kişiden biri veya `null` |
| `weight` | isteğe bağlı | |

| `reveals` | Metinde bulunması gereken | Oyun ne yazar |
|---|---|---|
| `forming_grievance` | `{name}`, `{value}` | Derdin sahibi; derdin konusu |
| `cohort_drift` | `{name}`, `{to}`, `{watches}` | Grubun adı; **liderinin adı**; sıradaki adıma kalan vardiya |
| `ship_threshold` | `{value}`, `{threshold}` | Değerin adı ve bugünkü sayısı; sınır sayısı **ve açtığı kural** |
| `stores_margin` | `{watches}` | Bugünkü tayfayla yetecek vardiya |
| `contact_ahead` | `{value}` | Kademe ve bayrak |
| `port_market` | `{port}`, `{value}` | Liman; ambardaki yük sınıfları ve talepleri |
| `port_watch` | `{port}`, `{percent}`, `{services}` | Liman; tutuklanma ihtimali; kapalı hizmetler. Kapalı hizmet yoksa “yok” / “none” |
| `clerk_silence` | `{value}`, `{threshold}` | Rooke'un **bugünkü** güveni; susması için **gereken** güven |
| `echo_of_choice` | `{value}`, `{watches}` | Kararın verildiği olayın veya sahnenin başlığı; en geç kaç vardiya |
| `next_watch_sign` | `{value}` | Vardiya türünün adı |
| `echo_remark` | yer tutucu yok | Aşağıya bak |

**Biçim.** `{value}` ve `{services}` iki noktadan sonra durabilen bir addır, cümle değildir: “Kapalı: {services}.” Cümlenin öznesi yapma, ek isteme. `{percent}`, `{watches}` ve `clerk_silence` içindeki iki sayı çıplak tam sayıdır; “yüzde” veya “vardiya” sözcüğünü sen yazarsın. Tam tanım: [voyage.json](../voyage.json) `observations.kinds[].formats`.

**Harrow yankısı (`echo_remark`).** Kaptan Harrow'un dört işinden birini ilk kez tekrarlayınca (`flag.echo_*` ilk kez `true` olunca) güverteden bir cümle gelir. Sıradaki gözlem vardiyasında bütün türlerden önce okunur, bayrak başına turda bir kez. `eligible` listesinde tam bir tane `flag.echo_*` koşulu bulunur: `equals`, `true`. `{value}` ve `{watches}` kullanılmaz. `speaker` alanı `null` olur, çünkü adı olan biri o gün ölmüş olabilir.

## 10. Kapanış (`epilogues`)

Son ekranının ana metni ve beş hatıra yuvası [ports.json](ports.json) içindedir. Kapanışlar onun altına gelen en çok üç kısa paragraftır.

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id`, `text` | evet | |
| `slot` | evet | `company` (kumpanya ne oldu), `crew` (bir kişi veya grup), `world` (deniz ne konuşuyor) |
| `results` | evet | `victory`, `sunk_in_combat`, `deposed_by_vote` listesinden |
| `exit_any` | isteğe bağlı | `pardon_list`, `another_name`, `long_water`, `unmarked_shore` |
| `eligible` | evet | |
| `priority` | evet | 1–100. Yuvada koşulu tutan en yüksek öncelik seçilir; eşitlikte kimlik sırası |
| `fallback` | evet | `true` ise koşulsuzdur. Her yuva ve her sonuç için en az bir tane gerekir |

## 11. Denetçinin kodları

| Kod | Anlamı |
|---|---|
| `CNT-JSON-001…004` | Okunamadı, yinelenen alan, bilinmeyen alan, eksik alan |
| `CNT-TYPE-001…006` | Yanlış tip, tanınmayan etki, durum yolu, işleç, liste dışı değer, ondalık sayı |
| `CNT-ID-001`, `002` | Biçimsiz veya yinelenen kimlik |
| `CNT-REF-001`, `002` | Var olmayan veya uyumsuz başvuru |
| `CNT-REF-003` | Uyarı: başvurulan içerik henüz yazılmadı |
| `CNT-DUP-001` | Aynı sayı iki dosyada farklı |
| `CNT-RANGE-001` | Sınır dışı sayı |
| `CNT-OPT-001…007` | Seçenek sayısı, hep açık seçenek yok, ödeme koşulu yok, etkisiz seçenek, uyarı: üstün seçenek, uyarı: `article_action` unutulmuş ceza, gizlenenlerden sonra 2'den az seçenek |
| `CNT-CHAIN-001…004` | Kopuk zincir, geri dönen zincir, ulaşılmayan halka, çağrılmayan devam içeriği |
| `CNT-PROM-001`, `002` | Askıda söz, hiç verilmemiş sözün cevabı veya kuralı |
| `CNT-FLAG-001`, `002` | Hiç yazılmayan bayrak okunuyor, uyarı: yazılan bayrak okunmuyor |
| `CNT-RECOV-001` | Eksik veya bedelsiz çıkış |
| `CNT-LOC-001…005` | Eksik dil, farklı yer tutucu, bilinmeyen yer tutucu, yapıştırılmış ek, uyarı: uzun metin |
| `CNT-POL-001` | Uyarı: aynı etki iki kez yazılmış |
| `CNT-PACE-001…004` | Süre bütçesi veya vardiya düzeni bozuk |
| `CNT-BUDGET-002`, `CNT-FILE-001` | Eksik yedek, eksik dosya |

## 12. Çalışan örnekler

Aşağıdaki örnekler birbirine bağlıdır ve birim testinde denetçiden geçer. Oyunun içeriği değildir; kimliklerini kullanma.

**İki bağlı olay.** Birincisi zinciri açar ve risk taşır. İkincisi yalnızca çağrılınca gelir ve sözü kapatır.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_events",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "events": [
    {
      "id": "event.marked_buoy",
      "family": "coast_wreck",
      "pool": "chain_opener",
      "chain": "chain.marked_buoy",
      "weight": 10,
      "voyages": { "min": 1, "max": 3 },
      "tags_any": ["shoals", "wreck_ground"],
      "eligible": [],
      "participants": [
        { "role": "speaker", "who": "crew.cole", "if_absent": "substitute", "stand_in": "cohort.artisans" }
      ],
      "art": { "scene": "shoal_water", "props": ["cask", "rope_coil"] },
      "title": { "tr": "İşaretli Şamandıra", "en": "The Marked Buoy" },
      "body": {
        "tr": "Sığlıkta boş bir fıçı yüzüyor. Halatı dümdüz dibe iniyor, tahtasında üç çentik var. {speaker} halatı parmağıyla tartıyor. “Ucundaki taş değil” diyor. “Kilitli bir şey. Üç çentik de birinin adı.” Dipte köşeli bir gölge duruyor.",
        "en": "An empty cask rides over the shoal, its line running straight to the bottom. Three notches are cut in the wood. {speaker} weighs the line on one finger. “That's no stone,” he says. “There's a lock on it. And three notches is somebody's name.” Down there lies a square shadow."
      },
      "options": [
        {
          "id": "haul_it_up",
          "label": { "tr": "Halatı çek, fıçıyı bırak gitsin.", "en": "Haul the chest up and let the cask go." },
          "requires": [],
          "effects": [
            { "op": "cargo", "units": 2, "value": 45 },
            { "op": "flag", "id": "flag.buoy_robbed", "value": true },
            { "op": "schedule", "kind": "contact", "id": "contact.buoy_owners", "after_watches": 3 }
          ],
          "risk": {
            "percent": 30,
            "effects": [ { "op": "injury", "count": 1, "grade": "treatment" } ],
            "result": {
              "tr": "Halat gerilince bir adamın eli makarada kaldı. Sandık yine de çıktı. İçinde bakır levha vardı.",
              "en": "The line came taut with a man's hand still in the block. They got the chest up all the same. It was copper sheet."
            }
          },
          "result": {
            "tr": "Sandıktan bakır levha ve ıslak bir mendil çıktı. Fıçı akıntıyla uzaklaştı. Gözcü ondan sonra hep ufka baktı.",
            "en": "Copper sheet, and a wet handkerchief. The cask went off on the current. After that the lookout never took his eyes from the horizon."
          }
        },
        {
          "id": "add_a_notch",
          "label": { "tr": "Yarısını al, yanına kendi çentiğini at.", "en": "Take half, and cut your own notch beside theirs." },
          "requires": [],
          "effects": [
            { "op": "cargo", "units": 1, "value": 25 },
            { "op": "schedule", "kind": "crew_scene", "id": "scene.mercer_two_marks", "after_watches": 1 }
          ],
          "result": {
            "tr": "Dördüncü çentiği sen attın. Artık kimin aldığı belli.",
            "en": "You cut the fourth notch yourself. Now it is plain who took it."
          }
        },
        {
          "id": "leave_it",
          "label": { "tr": "Dokunma. Sahibi var.", "en": "Leave it. It belongs to someone." },
          "requires": [],
          "effects": [
            { "op": "pillar", "pillar": "fortune", "delta": -1 },
            { "op": "resource", "target": "ship.readiness", "delta": 1 }
          ],
          "ends_chain": true,
          "result": {
            "tr": "Topçulardan biri dönüp fıçıya baktı. Görünmez olana kadar baktı.",
            "en": "One of the gunners looked back at the cask, and went on looking until it was out of sight."
          }
        }
      ]
    },
    {
      "id": "event.second_mark",
      "family": "ledger_debt",
      "pool": "follow_up",
      "chain": "chain.marked_buoy",
      "eligible": [],
      "participants": [],
      "art": { "scene": "open_sea", "props": ["boat", "net"] },
      "title": { "tr": "Aynı Üç Çentik", "en": "The Same Three Notches" },
      "body": {
        "tr": "Aynı üç çentik, bu kez bir sandalın küpeştesinde. İçinde yaşlı bir kadınla oğlu ağ çekiyor. Kadın gemiyi tanıdı. Bağırmıyor. Dört parmağını kaldırıp bekliyor. Ayırdığınız pay ambarda, bezine sarılı.",
        "en": "The same three notches, this time on the gunwale of a boat. An old woman and her son are hauling a net. She knows the ship. She doesn't shout. She holds up four fingers and waits. The share you set aside is in the hold, wrapped in its cloth."
      },
      "options": [
        {
          "id": "pay_in_coin",
          "label": { "tr": "Paylarını parayla öde.", "en": "Pay their share in coin." },
          "requires": [ { "state": "company.cash", "operator": "greater_than_or_equal", "value": 10 } ],
          "effects": [
            { "op": "resource", "target": "company.cash", "delta": -10 },
            { "op": "resolve_promise", "id": "promise.buoy_share", "result": "kept" }
          ],
          "result": {
            "tr": "Kadın parayı saydı, birini geri verdi. “Bu fazla” dedi. Dört parmağından birini indirdi.",
            "en": "She counted the money and gave one coin back. “That's too much,” she said, and folded one of the four fingers."
          }
        },
        {
          "id": "pay_in_food",
          "label": { "tr": "Paylarını erzakla öde.", "en": "Pay their share in provisions." },
          "requires": [ { "state": "ship.provisions", "operator": "greater_than_or_equal", "value": 8 } ],
          "effects": [
            { "op": "resource", "target": "ship.provisions", "delta": -5 },
            { "op": "resolve_promise", "id": "promise.buoy_share", "result": "kept" }
          ],
          "result": {
            "tr": "Oğlan un çuvalını kucağına aldı ve bırakmadı. Kadın ağına döndü.",
            "en": "The boy took the sack of flour in his arms and would not put it down. The woman went back to her net."
          }
        },
        {
          "id": "sail_by",
          "label": { "tr": "El salla ve geç.", "en": "Wave, and sail on." },
          "requires": [],
          "effects": [ { "op": "resolve_promise", "id": "promise.buoy_share", "result": "broken" } ],
          "result": {
            "tr": "Kadın elini indirmedi. Uzaktan hâlâ dört parmağı görünüyordu.",
            "en": "She didn't lower her hand. A long way off you could still make out four fingers."
          }
        }
      ]
    }
  ]
}
```

**Zincir.** İkinci sırada iki dal var. Üçüncü halkaya yalnızca söz veren yol gider.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_chains",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "chains": [
    {
      "id": "chain.marked_buoy",
      "title": { "tr": "Dördüncü Çentik", "en": "The Fourth Notch" },
      "key_people": ["crew.mercer"],
      "last_opening_voyage": 3,
      "min_watches_to_finish": 10,
      "steps": [
        { "step": 1, "kind": "event", "id": "event.marked_buoy" },
        { "step": 2, "kind": "contact", "id": "contact.buoy_owners" },
        { "step": 2, "kind": "crew_scene", "id": "scene.mercer_two_marks" },
        { "step": 3, "kind": "event", "id": "event.second_mark" }
      ],
      "if_broken": {
        "text": {
          "tr": "Çentikli fıçıdan bir daha söz edilmedi. Dördüncüyü kimin attığını herkes biliyordu.",
          "en": "Nobody mentioned the notched cask again. They all knew who had cut the fourth."
        },
        "effects": []
      }
    }
  ]
}
```

**Mürettebat sahnesi.** Söz, devam içeriğiyle aynı etki listesinde.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_scenes",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "crew_scenes": [
    {
      "id": "scene.mercer_two_marks",
      "type": "follow_up",
      "speaker": "crew.mercer",
      "place": "any",
      "chain": "chain.marked_buoy",
      "eligible": [],
      "art": { "scene": "captain_cabin", "props": ["tally_cord"] },
      "title": { "tr": "Ortak mı, Hırsız mı", "en": "Partners or Thieves" },
      "setting": {
        "tr": "Mercer kapıyı çalmadan önce iki kere öksürdü. Çetelesi elinde, parmağı son düğümün üstünde.",
        "en": "Mercer coughed twice before he knocked. He has his tally in his hand, and his thumb on the last knot."
      },
      "lines": [
        {
          "who": "crew.mercer",
          "text": {
            "tr": "Orada üç çentik vardı, Kaptan. Dördüncüyü siz attınız. Şimdi neyiz, ortak mı, hırsız mı?",
            "en": "There were three notches on that cask, Captain. You cut the fourth. So which are we now, partners or thieves?"
          }
        },
        {
          "who": "captain.player",
          "text": { "tr": "Hangisi daha ucuz?", "en": "Which is cheaper?" }
        }
      ],
      "options": [
        {
          "id": "set_it_aside",
          "intent": "promise",
          "label": { "tr": "“Paylarını ayırırız. Söz veriyorum.”", "en": "“We'll set their share aside. You have my word.”" },
          "requires": [],
          "effects": [
            { "op": "promise", "id": "promise.buoy_share", "to": "crew.mercer", "due_watches": 7, "text": { "tr": "Şamandıranın sahiplerine paylarını öde.", "en": "Pay the owners of the buoy their share." } },
            { "op": "schedule", "kind": "event", "id": "event.second_mark", "after_watches": 3 }
          ],
          "reply": {
            "tr": "“Yazıyorum” dedi. Yazmadı. Bir düğüm daha attı.",
            "en": "“I'll put it down,” he said. He wrote nothing. He tied another knot."
          }
        },
        {
          "id": "finders_keep",
          "intent": "refuse",
          "label": { "tr": "“Dipteki, çıkaranındır.”", "en": "“What's on the bottom belongs to whoever lifts it.”" },
          "requires": [],
          "effects": [
            { "op": "trust", "who": "crew.mercer", "delta": -1 },
            { "op": "pillar", "pillar": "fortune", "delta": 1 }
          ],
          "ends_chain": true,
          "reply": {
            "tr": "Başını salladı. Onaylamadı, yalnız duyduğunu belli etti.",
            "en": "He nodded. He wasn't agreeing. He was letting you know that he had heard."
          }
        },
        {
          "id": "whose_notches",
          "intent": "investigate",
          "label": { "tr": "“O çentikleri tanıyor musun?”", "en": "“Do you know whose notches they are?”" },
          "requires": [],
          "effects": [
            { "op": "trust", "who": "crew.mercer", "delta": 1 },
            { "op": "resource", "target": "ship.readiness", "delta": -1 }
          ],
          "ends_chain": true,
          "reply": {
            "tr": "Tanıyordu. Bir saat o aileyi anlattı. Paradan bir daha söz etmedi.",
            "en": "He did. He talked about that family for an hour, and never came back to the money."
          }
        }
      ]
    }
  ]
}
```

**Temas.** `wary` durduğu için `parley` var. Sistem sonuçlarının üstüne yalnızca bir etki ekliyor.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_contacts",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "contacts": [
    {
      "id": "contact.buoy_owners",
      "pool": "follow_up",
      "tier": "soft",
      "enemy": "enemy.armed_coaster",
      "stance": "wary",
      "chain": "chain.marked_buoy",
      "eligible": [ { "state": "flag.buoy_robbed", "operator": "equals", "value": true } ],
      "flag_shown": { "tr": "Bayrak yok", "en": "No flag" },
      "first_sight": {
        "tr": "Alçak bir kıyı gemisi, güvertesinde makara ve ıslak halat. Kaçmıyor. Yaklaşmıyor da.",
        "en": "A low coaster with blocks and wet line on her deck. She isn't running. She isn't coming closer either."
      },
      "identified": {
        "tr": "Küpeştesinde üç çentik var. Sekiz kişiler. Dördü size, dördü suyun dibine bakıyor.",
        "en": "Three notches on her rail. Eight people. Four of them are watching you and four are watching the bottom."
      },
      "cargo_class": "ship_stores",
      "parley": {
        "text": {
          "tr": "Sandığın yarısını istediler. Verdiniz. Kimse teşekkür etmedi, kimse ateş etmedi.",
          "en": "They wanted half of the chest. You gave it to them. Nobody said thank you and nobody fired."
        },
        "effects": [
          { "op": "pillar", "pillar": "fairness", "delta": 1 },
          { "op": "pillar", "pillar": "fortune", "delta": -1 }
        ]
      },
      "outcomes": {
        "taken": {
          "text": {
            "tr": "Onların sandığını, sonra da gemilerini aldınız. Üç çentikli tahtayı Mercer söktü ve denize attı.",
            "en": "First you took their chest and then their ship. Mercer pried off the board with the three notches and dropped it in the sea."
          },
          "effects": [ { "op": "trust", "who": "crew.mercer", "delta": -1 } ]
        },
        "sunk": {
          "text": { "tr": "Makaralar en son battı. İpleri suyun üstünde bir süre kaldı.", "en": "The blocks went down last. Their lines lay on the water for a while." },
          "effects": []
        },
        "enemy_escaped": {
          "text": { "tr": "Suyu sizden iyi biliyorlardı. Sığlığın üstünden geçip gittiler.", "en": "They knew the water better than you. They went straight across the shoal and were gone." },
          "effects": []
        },
        "player_escaped": {
          "text": { "tr": "Küçük bir kıyı gemisinden kaçtınız. Güvertede kimse konuşmadı.", "en": "You ran from a little coaster. Nobody on deck said a word." },
          "effects": []
        },
        "player_surrendered": {
          "text": { "tr": "Sandıklarını geri aldılar, yanında sizinkileri de.", "en": "They took back their chest, and yours along with it." },
          "effects": []
        },
        "declined": {
          "text": { "tr": "Uzaktan geçtiniz. Sekiz kişi, görünmez olana kadar sizi izledi.", "en": "You passed at a distance. Eight people watched you until you were out of sight." },
          "effects": []
        }
      }
    }
  ]
}
```

**Toparlanma sahnesi.** Çıkışların kendisi `recovery.json` içindedir; burada denizdeki iki çıkışın sonucu yazılır.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_recovery",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "recovery_scenes": [
    {
      "id": "recovery.starving_bare_kettle",
      "state": "recovery.starving",
      "place": "sea",
      "eligible": [],
      "art": { "scene": "main_deck", "props": ["kettle"] },
      "title": { "tr": "Boş Kazan", "en": "The Bare Kettle" },
      "body": {
        "tr": "Aşçı kazanı ters çevirip güverteye bıraktı. İçinden bir şey düşmedi. Kimse sıraya girmedi. Güverteciler kazanın çevresinde oturuyor, sanki dolacakmış gibi.",
        "en": "The cook turned the kettle over on the deck. Nothing fell out. Nobody has lined up. The deckhands are sitting around it as if it might fill."
      },
      "exit_results": {
        "run_for_shore": {
          "tr": "Üç kişi su aramaya gitti ve dönmedi. Dönenler ellerinde yengeçle geldi.",
          "en": "Three men went to look for water and did not come back. The rest came back with crabs."
        },
        "empty_a_fisherman": {
          "tr": "Kuru balık üç gün yetti. Kimse teknedeki çocukların yaşını sormadı.",
          "en": "The dried fish lasted three days. Nobody asked how old the children in the boat were."
        }
      }
    }
  ]
}
```

**Gözlem.** İki yer tutucu bilgiyi taşır.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_observations",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "observations": [
    {
      "id": "observation.stopped_short",
      "reveals": "forming_grievance",
      "speaker": null,
      "eligible": [],
      "text": {
        "tr": "{name} bugün iki kere lafını yarıda kesti. Konu ikisinde de aynıydı: {value}.",
        "en": "{name} stopped short twice today. Both times it was the same subject: {value}."
      }
    }
  ]
}
```

**Kapanış.** Birincisi hatırlar, ikincisi yedektir.

```json
{
  "schema_version": 1,
  "id": "foundation.content.example_epilogues",
  "authority": "prototypes/foundation/content/SCHEMA.md",
  "epilogues": [
    {
      "id": "epilogue.notched_cask",
      "slot": "world",
      "results": ["victory", "deposed_by_vote"],
      "eligible": [ { "state": "flag.buoy_robbed", "operator": "equals", "value": true } ],
      "priority": 40,
      "fallback": false,
      "text": {
        "tr": "Sığlıkta yeni bir şamandıra var. Bu kez halatı zincir, çentiği dört.",
        "en": "There is a new buoy over the shoal. It is on a chain this time, and it has four notches."
      }
    },
    {
      "id": "epilogue.world_moves_on",
      "slot": "world",
      "results": ["victory", "sunk_in_combat", "deposed_by_vote"],
      "eligible": [],
      "priority": 1,
      "fallback": true,
      "text": {
        "tr": "Nassau'da bir hafta senden söz edildi. Sonra yeni bir gemi geldi.",
        "en": "They talked about you in Nassau for a week. Then another ship came in."
      }
    }
  ]
}
```

## 13. Hedef sayılar

| İçerik | Hedef | Taban | Dağılım |
|---|---:|---:|---|
| Olay | 144 | 108 | Dokuz ailenin her birinde 16. Havuz: 72 `standard`, 24 `chain_opener`, 38 `follow_up`, 9 `evergreen`, 1 `first_run` |
| Zincir | 24 | 18 | Zincir başına bir açılış ve bir ile üç devam |
| Mürettebat sahnesi | 40 | 30 | 15 `arc`, 10 `clash`, 10 `ordinary`, 5 `final` |
| Temas | 20 | 16 | 4 `soft`, 7 `normal`, 4 `hard`, 5 `patrol`. Bunların 2'si `final_temptation`, 2'si `final_hunter`, 1'i `first_run` |
| Toparlanma sahnesi | 14 | 7 | Her durumda iki; deniz ve liman ayrı yazılır |
| Gözlem | 30 | 20 | Bilgi türü başına üç |
| Kapanış | 24 | 9 | Yuva başına sekiz; dokuz yedek bunun içindedir |

Zincirin sahne veya temas olan halkaları için yeni sahne ya da temas açılmaz; 40 ve 20 sayılarının içinden kullanılır. `follow_up` türü bir sahne yazarsan bir `ordinary` sahnenin yerini alır. Bugün 42 sahne vardır: ikisi zincir devamıdır ve fazlalık kabul edildi. Hedef 40, taban 30 olarak kalır; yeni sahne eklenmez.

## 14. Sistem metinleri (`system_texts.json`)

Bölüşmede, oylamada, dilekçede ve öğreticide tayfanın söylediği sözler tek dosyadadır: [system_texts.json](system_texts.json). Bu dosya yedi listeden hiçbirini taşımaz ve adı değişmez. Oyunun durumunu değiştirmez; sayılar, koşullar ve etkiler sistem dosyalarında kalır. Ne zaman hangi satırın okunacağı dosyanın kendi `notes` alanında İngilizce yazılıdır.

**Neyin eksik olduğunu sistem dosyaları söyler.** Birisi `politics.json` içine yeni bir dert, `economy.json` içine yeni bir tutum eklerse denetçi metni yazılana kadar hata verir.

| Alan | İçinde ne var | Kapsaması gereken |
|---|---|---|
| `petitions` | Dert başına bir kayıt: `grievance`, `presented` (dilekçe verilirken söylenen), `answers` (`resolution`, `label`, `reply`), `refuse` (`label`, `reply`) | `politics.json` içindeki her dert ve her çözüm yolu |
| `cohort_petitions` | `speaks_for` (sahibi yoksa dilekçeyi hangi grup getirir), `replies` (grubun üç cevabı: `settled`, `waiting`, `refused`) | Beş kişi, üç grup |
| `closed_by_deed` | Dilekçesi verilmiş dert sonradan bir işle kapanınca okunan satır | Sekiz konuşan |
| `challenge` | `warning`, `stood_down`, `openings`, `last_actions`, `call`, `votes` (`with`, `against`), `results` (`held`, `lost`, `held_again`), `after_held`, `after_lost` | Aday olabilen beş kişi ve `cohort`; her son hamle; sekiz oy veren |
| `division` | `reactions` (tutum listesi ve sekiz satır), `reward` (`receives`, `passed_over`, `looks_on`), `concealed` (Rooke'un susması, bedel istemesi, konuşması; Mercer'ın bulması), `concealed_answers` (bedel ekranının iki düğmesi: `pay`, `refuse`; her birinde `label` ve `reply`) | `economy.json` içindeki her tutum tam bir kez; her rakip |
| `pressure` | `rises` ve `falls`: `stage`, `speaker`, `text` | Her aşama; düşüşte en üst aşama hariç |
| `moments` | `moment`, `facts`, `lines` | `first_surrender`, `retreat_saved`, `retreat_early`, `first_prize`, `first_death`, `promise_kept`, `promise_broken` |
| `named_crew` | `injured`, `recovered`, `dead`: adı bilinen beş kişiden biri vurulunca, işine dönünce, ölünce okunan günlük satırı. Konuşanı yoktur | Üçü de |
| `combat` | `named_risk`, `named_risk_again`: savaş ekranındaki uyarı. İkincisi, bu vuruş kişiyi öldürecekse okunur | İkisi de |
| `tutorial` | `at` ve `notes`: `opens`, `speaker`, `text`. Konuşan `crew.mercer` ya da `null` (günlük) | `voyage.json` `first_run.disclosure` içindeki her `opens` |

```text
{ "grievance": "grievance.wasted_lives",
  "presented": { "crew.baptiste": {tr,en}, "cohort.deckhands": {tr,en} },
  "answers": [ { "resolution": "pay_the_families", "label": {tr,en}, "reply": { "crew.baptiste": {tr,en} } }, ... ],
  "refuse": { "label": {tr,en}, "reply": { "crew.baptiste": {tr,en} } } }
```

**Kimin satırı gerekir?** Sahibi belli bir dertte sahibi ve onun yerine geçen grup. Sahibi ölü veya ağır yaralıysa derdi `speaks_for` içindeki grup şiddeti ve vadesiyle devralır. Adı bilinen hiçbir aday kalmadıysa rakip, kaptana karşı olan en büyük grubun adsız bir üyesidir; onun sözleri `cohort` anahtarındadır. Sahibi duruma göre değişen iki dertte (`broken_promise`, `passed_over`) beş kişi ve üç grup. Grubun cevabı ayrıca yazılmaz, `cohort_petitions.replies` içinden gelir.

**Talep ile söz ayrıdır.** `politics.json` içindeki `demand` kâğıtta yazan cümledir. `presented` kâğıdı uzatanın ağzından çıkandır. İkisi aynı ekranda durur, biri ötekini tekrar etmez.

**Cevabın türü.** Ödeme, kabul ve iade derdi hemen işler. Söz, sözü başlatır. `act` ve `vote` türündeki cevap yalnız niyeti söyler: dert açık kalır, süresi işler, ret sayılmaz.

**Karar metinleri nerede.** Savaş sonrası üç emrin adı ve satırı `voyage.json` `aftermath_orders`, dört ganimet kararınınki `economy.json` `prize_disposition` içindedir; buraya yazılmaz.

**Bölüşmede en çok üç satır okunur.** `division` ve `moments` satırları bir turda bir kez söylenir; söyleyecek yeni sözü kalmayan kişi susar. Saklamada Rooke dışında kimse keseyi bilmez, satırları da bunu sezdirmez.

**Sınırlar.** Konuşma 25, cevap ve anlatım 35, `label` 14, öğretici notu 20 sözcük. `{captain_name}` her satırda kullanılabilir. Öteki yer tutucular yalnız onları dolduran kuralın satırında geçer:

| Satır | Kullanılabilen |
|---|---|
| `challenge.warning` | `{name}`, `{watches}` |
| `challenge.stood_down`, `challenge.results` | `{name}` |
| `challenge.last_actions` | `{name}`, `{to}`, `{amount}`, `{watches}` |
| `challenge.votes` | `{value}` |
| `petitions` içindeki `reply` | `{threshold}` |
| `division.concealed.rooke_names_price`, `division.concealed_answers` | `{amount}`, `{watches}` |
| `named_crew.injured` | `{name}`, `{watches}`; ikisi de bulunmak zorundadır |
| `named_crew.recovered`, `named_crew.dead` | `{name}`; bulunmak zorundadır |
| `combat.named_risk`, `combat.named_risk_again` | `{name}`, `{threshold}`; ikisi de bulunmak zorundadır |

**Ölüm nasıl okunur.** Önce kişinin `characters.json` içindeki `arc.if_lost` metni (ya da tutan ikinci hâli), hemen altında `named_crew.dead`. İkisi aynı şeyi söylemez. `moments` içindeki `first_death` adsız bir adam içindir, beş kişiden biri ölünce okunmaz.

**Hitap.** Mercer, Baptiste, Rooke ve güverteciler "siz" der. Shaw, Cole, topçular ve zanaatkârlar "sen" der.

| Kod | Anlamı |
|---|---|
| `CNT-SYS-001` | Gereken metin yok: dert, çözüm yolu, konuşan, tutum, aşama, an veya öğretici notu |
| `CNT-SYS-002` | Kimsenin istemediği ya da iki kez yazılmış kayıt |
| `CNT-SYS-003` | Aynı cümle iki yerde |
