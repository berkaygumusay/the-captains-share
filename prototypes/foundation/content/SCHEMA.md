# İçerik şeması: olay, zincir, sahne, temas, toparlanma, gözlem, kapanış; kişiler, limanlar, köken, sözlük

Bu belge yazarlar içindir. Burada yazan biçime uyan her dosya oyuna girer. Uymayanı `tools/verify_foundation.py` satırıyla gösterir. `content/` altındaki her dosyanın her alanı bu belgede yazar; burada adı olmayan alan hatadır. Bölüm 4–10 yazarların yedi listesini, 14–18 kendi biçimi olan beş dosyayı anlatır.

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

`önek.kisa_ingilizce_ad`. Küçük harf, rakam, alt çizgi. Önekler: `event`, `chain`, `scene`, `contact`, `recovery`, `observation`, `epilogue`, `flag`, `promise`, `fact`, `grievance`, `card`, `term`. Bir kimlik bütün dosyalarda bir kez tanımlanır. Seçenek kimliği öneksizdir ve kendi olayının içinde tektir: `haul_it_up`.

### 3.2 Metin

Her metin `{"tr": "...", "en": "..."}` olur. İki dil de doludur. Sınırı aşan metin uyarı verir.

| Parça | En çok sözcük |
|---|---:|
| `title` | 6 |
| Olay ve toparlanma `body` | 60 |
| `setting`, `first_sight`, `identified` | 35 |
| Konuşma satırı | 25 |
| Seçenek `label`, söz `text`, ikisinin `text_first_run` hâli | 14 |
| `result`, `reply`, kapanış metni | 35 |
| Gözlem, sözlük açıklaması | 25 |
| `flag_shown` | 8 |

**Yer tutucular.** Yalnızca şunlar: `{captain_name}`, `{ship}`, `{port}`, `{region}`, `{speaker}`, `{other}`, `{third}`, `{enemy}`, `{count}`, `{amount}`, `{watches}`, `{to}`, `{promise_text}`, `{value}`, `{threshold}`, `{percent}`, `{services}`, `{name}`, `{date}`, `{place}`. İngilizce metinde ayrıca `{captain.they}`, `{captain.them}`, `{captain.their}`.

Bazı adlar tek bir yerde geçer ve başka yerde yazılmaz:

| Yer tutucu | Nerede |
|---|---|
| Bölüm 16.4'ün listesi | Son ekranı, `ports.json` `endings` |
| `{crew_count}` | Limandaki tanıdığın sözü, `ports.json` `people[].line`: bugünkü Tayfa |
| `{missing}` | `progression.json` `abandoned_run`: eşiğe kaç sekizlik kaldığı |
| `{min}`, `{max}` | Sefer kartı, `difficulty.json` görünürlük satırı: aralığın iki ucu |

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

`captain.share` koşulu yasal pay ile saklı kesenin **toplamına** bakar, çünkü bedeli de ikisi birlikte öder: önce kese, sonra pay ([economy.json](../economy.json) `ledger_extension.effect_postings`).

Bazı bayrakları oyun kendisi yazar; içerik onları yalnızca okur: `flag.arc_<kişi>_1` ve `_2` (yay adımı bitti), `flag.arc_lead_<kişi>`, `flag.arrested`, `flag.flagship_changed` (gemi değişti, [05](../../../docs/foundation/05-sefer-olay-ilerleme.md) Bölüm 9.5), `flag.purse_hidden` (gizli kese var: tam olarak `captain.concealed_hoard` 0'dan büyükken `true`). Kaptanın kendi kesesinden söz eden seçenek bu bayrağı okur; `flag.echo_short_count` keseyi değil, bir kez saklandığını söyler.

### 3.4 Etki

Etkiler yazıldığı sırayla uygulanır. Sınır dışı sayı hatadır.

| `op` | Alanlar | Sınır | Not |
|---|---|---|---|
| `resource` | `target`, `delta` | aşağıdaki tablo | Gemi değerleri 0'da, Gövde savaş dışında 1'de durur |
| `pillar` | `pillar`, `delta` | −2…2, 0 olamaz | `fairness`, `fortune`, `courage`, `seamanship` |
| `trust` | `who`, `delta` | −2…2, 0 olamaz | Beş kişi veya üç grup. Kişi ölü veya ağır yaralıysa hiçbir şey yapmaz |
| `pressure` | `delta` | −3…3, 0 olamaz | |
| `promise` | `id`, `to`, `due_watches`, `text`; isteğe bağlı `text_first_run` | süre 4–12 | Bkz. 3.6 |
| `resolve_promise` | `id`, `result` | `kept`, `broken` | Söz verilmemişse hiçbir şey yapmaz |
| `grievance` | `definition`, `owner`, `severity` | şiddet 1–3 | Tanımlar `politics.json` içindedir, yeni tanım yazılmaz |
| `resolve_grievance` | `definition` | | |
| `fact` | `id`, `visibility` | `public`, `witnesses_only`, `private`, `record_only` | Bkz. 3.5 |
| `flag` | `id`, `value` | true / false / tam sayı | `id` tam yazılır: `flag.buoy_robbed` |
| `schedule` | `kind`, `id`, `after_watches` | 1–8 | `event`, `crew_scene`, `contact` |
| `card` | `action`, `id` | `add`, `remove` | Kart `cards.json` içinde olmalı. `remove`: kart destede yoksa hiçbir şey olmaz. `add`: kopya sınırı doluysa hiçbir şey olmaz. İki durumda da seçenek panelinde bu etki gösterilmez |
| `injury` | `count`, `grade` | 1–4 | `treatment`, `incapacitation`, `permanent_loss` |
| `cargo` | `units`, `value`; isteğe bağlı `cargo_class` | 0–4 birim, 5–120 değer | `cargo_class`: `economy.json` altı yük sınıfından biri. Yazılmazsa `ship_stores` sayılır (`economy.json` `cargo_defaults`). İnsan asla yük olarak yazılmaz |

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

1. **Devam içeriği.** Sözü veren seçenek aynı etki listesinde bir `schedule` yazar. Çağrılan içerikte hem `kept` hem `broken` sonucu bulunur. `after_watches + 3`, `due_watches` değerinden küçüktür: zamanlanan içerik en geç üç vardiya gecikir, söz ise süresinin dolduğu vardiyanın başında bozulur.
2. **Kural.** Dosyanın `promise_rules` listesine yazılır: `{ "id": "promise.first_chase", "kept_by_facts": ["fact.prize_taken"] }`. İsteğe bağlı alanlar: `kept_when` (koşul listesi), `broken_by_facts`, `note`. `voyage.json` ayrıca `kept_by_facts_first_run` yazar: bu olgular sözü yalnızca yeni oyuncunun ilk turunda tutar. İçerik dosyasında kullanılmaz.

Kuralı yazılmış ama hiçbir seçeneğin vermediği söz de hatadır.

Sözün `text` cümlesi, sözü tutan işi söyler (“İlk bölüşmede payının en az yarısından vazgeç”). Oyunda karşılığı olmayan bir iş isteme: “bir saat önce haber ver” yazarsan oyuncu olmayan bir düğme arar. Dilekçeye verilen sözde de aynı cümle vardır: `politics.json` içinde `kind` alanı `promise` olan her `resolutions[]` satırı `text` taşır. Oyun bu cümleyi dilekçe düğmesinin altında, açık sözler listesinde, hesap kapanırken ve son ekranında yazar.

**İlk turun metni (`text_first_run`).** Yalnız `origin.json` içinde, bir seçenekte (`text` yanında) ve onun `promise` etkisinde bulunur; ikisi birlikte yazılır. `voyage.json` `first_run` yürürlükteyken `text` yerine okunur. Yalnız metindir: sözün ilk turda neyle tutulduğunu `voyage.json` `promise_rules` `kept_by_facts_first_run` söyler, metin de o işi anlatır.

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
| `risk` | isteğe bağlı | `{ "percent", "effects", "result" }`; ayrıca isteğe bağlı `deaths` |
| `deaths` | isteğe bağlı | 1–4. Bu seçenekte, `risk` içindeyse risk tutunca, ölen adsız tayfa sayısı |
| `ends_chain` | isteğe bağlı | Zinciri bilerek bitirir. Yalnızca `true` yazılır |
| `article_action` | geri dönüşü olmayan cezada zorunlu | Yalnız `events` ve `crew_scenes` seçeneklerinde. Tek değeri `irreversible_punishment_without_quartermaster_concurrence` |

- Seçenek sayısı 2–5'tir. En az biri `requires: []` olur, `needs_role` ve `article_action` taşımaz.
- **`article_action`.** Asma, ıssız adaya bırakma, sakat bırakma gibi geri alınamaz her cezaya yazılır. Dayak, zincir, payı kesme ve gemiden indirme ceza sayılır ama geri alınamaz değildir; bu alanı istemez. “Ölçülü ceza” Maddesi yürürlükteyse ve Mercer razı değilse oyun bu seçeneği kapatır, nedenini yazar. Bu yüzden aynı listede alansız ve koşulsuz bir seçenek hep bulunur.
- **Kapalı seçenek ne zaman gizlenir?** Tutmayan koşullarından biri `flag.*` veya `alive.*` ise seçenek hiç gösterilmez. Başka her kapalı seçenek görünür kalır ve neden kapalı olduğu yazar (“Kasada 10 sekizlik gerekir”). Bir seçeneğin iki hâlini yazacaksan ikisini aynı bayrağa ters koşulla bağla: oyuncu yalnız birini görür. Bayraklar ve kişiler nasıl olursa olsun ekranda **en az iki** seçenek kalmalıdır; denetçi bütün birleşimleri dener. Olayın ya da sahnenin zaten şart koştuğunu doğru sayar: `eligible` listesindeki koşullar ve onsuz oynanmadığı kişiler (`speaker`, `others`, `block` katılımcısı).
- **`deaths`.** Yalnız turun ölü sayısını artırır; ilk ölümün satırı ve son ekranındaki “ölüler” yuvası bu sayıyı okur (`economy.json` `injury_compensation.dead_rule`). Tayfayı düşürmez: aynı seçenek `ship.crew` etkisini en az o kadar azaltır. `injury` etkisinin `permanent_loss` derecesi ölüm değildir, sakat kalan kişidir. Tayfa başka nedenle azalıyorsa gidenler sağdır, `deaths` yazılmaz.
- **Risk.** Yüzde 10 ile 60 arasındadır ve oyuncuya aynen gösterilir. Tutarsa `risk.effects` normal etkilere **eklenir**, `risk.result` normal sonucun yerine okunur. Bir seçenekte en çok bir risk olur. Gizli zar yoktur.
- Bir seçenek ötekinden her bakımdan iyiyse denetçi uyarır. Her seçenek savunulabilir olmalıdır.
- Sahne niyetleri: `reassure`, `promise`, `threaten`, `concede`, `lie`, `investigate`, `defer`, `refuse`.

**Oyuncu ne görür?** Gemi, para, sütun ve Baskı etkileri sayı olarak; güven etkisi kişi ve yön olarak; `schedule` "bunun devamı olabilir" diye; tanıklar adla. Tam tablo: [06 Zorluk, erişilebilirlik, görünürlük](../../../docs/foundation/06-zorluk-erisilebilirlik-gorunurluk.md).

### 3.8 İçerik uyarısı

Kölelik, sömürge şiddeti, zorlama veya tıbbi içerik geçiyorsa `content_tags` yazılır: `slavery`, `colonial_violence`, `coercion`, `medical`. Olay, sahne, temas, toparlanma sahnesi ve köken şablonunda kullanılabilir. `ports.json` ve `characters.json` etiket taşımaz; ikisi de dış okura bütünüyle verilir ve yayın kapısında etiketli sayılır.

### 3.9 Resim

Olay, sahne, toparlanma sahnesi, köken kararı ve kuruluş oylaması `art` alanı taşır; hepsinde zorunludur: `{ "scene": "storm_sea", "props": ["broken_spar"] }`. Bir zemin sahnesi, en çok üç eşya. İki liste de [voyage.json](../voyage.json) `event_art` içinde kapalıdır. Listede olmayan bir resme ihtiyacın varsa listeyi değil metni değiştir. Hava, ışık ve Baskı rengi oyunun durumundan gelir, buraya yazılmaz.

Metnin yanında görünen tek yüz `bust` alanıdır. Kökende her kararda (Bölüm 17), olayda yalnız Harrow'un kendisi karşındaysa yazılır (Bölüm 4). Mürettebat sahnesinde yüzü satırın `who` ve `expression` alanları seçer.

### 3.10 Metnin ikinci hâli

Aşağıdaki alanlar yalnızca hikâye dosyalarında ([characters.json](characters.json), [ports.json](ports.json)) kullanılır. Yedi listenin birine yazılırsa hatadır.

| Alan | Ne zaman okunur | Kural |
|---|---|---|
| `text_if_<hâl>` | `<hâl>` tutunca `text` yerine | `<hâl>` ya bir bayrağın öneksiz adıdır ya da `<kişi>_absent`: o kişi ölü veya ağır yaralı |
| `if_lost_if_<hâl>` | Aynı, `if_lost` yerine | Aynı |
| `harrow_line_rule` | `harrow_line` tablosunun okunma sırası | Tablonun anahtarları bayraktır; yazıldığı sırada ilk doğru olan okunur. `voyage.json` `harrow_return` içindeki her son için bir satır gerekir |

Bugün yazılı olan hâller. Yeni bir hâl, aynı değişiklikte bu tabloya ve `07` TK-07'deki tabloya eklenir.

| Alan | Nerede | Tutan hâl |
|---|---|---|
| `text_if_tarrant_truth_out` | Mercer, `told` sonucu | `flag.tarrant_truth_out` |
| `text_if_shaw_absent` | Mercer, `told` sonucu | Shaw ölü veya ağır yaralı |
| `text_if_shaw_deafness_known` | Shaw, `stands` ve `rival` sonuçları | `flag.shaw_deafness_known`: sağırlık çarpışmada ortaya çıktı |
| `text_if_scarf_shown` | Cole, `unmended` sonucu | `flag.scarf_shown`: kaptan çürük geçmeyi herkese gösterdi |
| `text_if_page_41_told` | Rooke, `read` sonucu | `flag.page_41_told` |
| `if_lost_if_cole_absent` | Baptiste'in ölümü | Cole ölü veya ağır yaralı |
| `if_lost_if_mercer_absent` | Rooke'un ölümü | Mercer ölü veya ağır yaralı |
| `text_if_mercer_absent` | `ports.json`, düşürülme sonu | Mercer ölü veya ağır yaralı, ya da rakip Mercer'ın kendisi |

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
| `bust` | isteğe bağlı | `{ "who": "harrow", "expression": "ashore" }`. Yalnız Harrow yazılır: beş kişiden biri o gün yok olabilir, onlar katılımcıdır. İfade onun `characters.json` `visual.expressions[].id` değerlerinden biridir. Olay o zaman köken ekranının yerleşimiyle açılır ([08](../../../docs/foundation/08-gorsel-ses-arayuz.md) Bölüm 6.1) |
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
| `lines` | evet | 1–5 satır: `{ "who", "text" }`, isteğe bağlı `expression`. `who`: `speaker`'daki kişi, `others`'tan biri veya `captain.player` |
| `expression` | isteğe bağlı, satırda | Konuşanın büstünün durumu. Kapalı liste: o kişinin `characters.json` `visual.expressions[].id` değerleri. Yazılmazsa listenin ilki. Yalnız beş kişinin satırında yazılır; `captain.player` ve grup satırında hatadır. Seçenek cevabında (`reply`) son satırın yüzü kalır |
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
| `flag_art` | evet | Çizilecek bayraklar: [voyage.json](../voyage.json) `event_art.flags` listesinden 0–2 ad. `flag_shown` metniyle aynı bayrağı anlatır; bayrak yoksa `[]` |
| `cargo_class` | evet | `economy.json` yük sınıfı veya `null` |
| `parley` | yalnız `wary` | `{ "text", "effects" }`. "İşaret ver" emrinin sonucu |
| `outcomes` | evet | `taken`, `sunk`, `enemy_escaped`, `player_escaped`, `player_surrendered`, `declined`. `hunter` için `declined` yazılmaz |
| `weight`, `voyages`, `region_any`, `tags_any`, `content_tags` | isteğe bağlı | |

`quarry` düşmanın kovalamaca rolü `pursue`, `hunter` düşmanınki `evade` olmalıdır. Kolay gemilerin hiçbiri kovalamaz; `soft` kademede bir avcıya bu yüzden olağan bir düşman yazılır (`voyage.json` `hunter_combat_tier`). Alınan ganimetin değeri, savaşın olguları ve Baskı artışı sistemden gelir. `outcomes` içine yalnızca bu temasa özgü ek etki yazılır; çoğu zaman `[]` doğrudur. `outcomes` ve `parley` para ödetemez, çünkü seçenek değildir.

**`taken` metni dört ganimet kararında da doğru olmalıdır.** Oyuncu bu metni gördükten sonra gemiyi götürebilir, soyup bırakabilir, yakabilir ya da dokunmadan salabilir (`economy.json` `prize_disposition`). Metin bu yüzden yalnızca geminin teslim olduğu anı anlatır; yükün alındığını, geminin yakıldığını, götürüldüğünü ya da bırakıldığını söylemez.

## 8. Toparlanma sahnesi (`recovery_scenes`)

Çöküş durumunu, çıkışları, bedelleri ve düğme metinlerini [recovery.json](../recovery.json) tutar. Burada yalnızca durumun anlatımı ve her çıkışın sonuç metni yazılır.

| Alan | Zorunlu | Anlamı |
|---|---|---|
| `id` | evet | `recovery.<durum>_<ayırt_edici>`; `recovery.json` kimliklerinden farklı olmalı |
| `state` | evet | `recovery.starving`, `recovery.short_handed`, `recovery.penniless`, `recovery.in_debt`, `recovery.no_powder`, `recovery.arrested`, `recovery.crippled` |
| `place` | evet | `sea` veya `port` |
| `eligible`, `art`, `title`, `body` | evet | `art`: bkz. 3.9 |
| `exit_results` | evet | O yerdeki **bütün** çıkışlar için bir sonuç metni. Anahtar, çıkışın `recovery.json` içindeki kimliğidir (`exits[].id`); burada başka ad yazılmaz |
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

**Harrow yankısı (`echo_remark`).** Kaptan Harrow'un dört işinden birini ilk kez tekrarlayınca (`flag.echo_*` ilk kez `true` olunca) güverteden bir cümle gelir. Sıradaki gözlem vardiyasında bütün türlerden önce okunur, bayrak başına turda bir kez. `eligible` listesinde tam bir tane `flag.echo_*` koşulu bulunur: `equals`, `true`. `{value}` ve `{watches}` kullanılmaz. Cümle Harrow'un bir anısıdır; kaptanın yaptığını birinin bildiğini söylemez ve sezdirmez, çünkü gözlem doğru bilgi verir ve o iş hâlâ gizli olabilir. `speaker` alanı `null` olur, çünkü adı olan biri o gün ölmüş olabilir.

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
| `CNT-REF-004` | Paket listesinde olmayan paket bekleniyor, paketler birbirini bekliyor, boy ya da ölçüt numarası yanlış |
| `CNT-DUP-001` | Aynı sayı, metin ya da liste iki dosyada farklı; bir kural iki yerde |
| `CNT-RANGE-001` | Sınır dışı sayı |
| `CNT-OPT-001…008` | Seçenek sayısı, hep açık seçenek yok, ödeme koşulu yok, etkisiz seçenek, uyarı: üstün seçenek, uyarı: `article_action` unutulmuş ceza, gizlenenlerden sonra 2'den az seçenek, `deaths` yazılmış ama Tayfa o kadar azalmıyor |
| `CNT-HANDLER-001`, `002` | Kural cümlesinin işleyicisi yok ya da `07` TK-07 listesinde yok; kimlik biçimsiz, iki kez yazılmış ya da listede fazla |
| `CNT-CHAIN-001…004` | Kopuk zincir, geri dönen zincir, ulaşılmayan halka, çağrılmayan devam içeriği |
| `CNT-PROM-001`, `002` | Askıda söz, hiç verilmemiş sözün cevabı veya kuralı |
| `CNT-FLAG-001…003` | Hiç yazılmayan bayrak okunuyor, uyarı: yazılan bayrak okunmuyor, içerik oyunun kendi bayrağını yazıyor (Bölüm 3.3) |
| `CNT-RECOV-001` | Eksik veya bedelsiz çıkış |
| `CNT-LOC-001…006` | Eksik dil, farklı yer tutucu, bilinmeyen yer tutucu, yapıştırılmış ek, uzun metin (yalnız kart yüzünde ve sözlükte hata, başka yerde uyarı), sözlük teriminin `match` listesi boş ya da küçük harfle değil |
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
      "flag_art": [],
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
            "tr": "Sekizi de ellerini kaldırdı. Kimse sandığı sormadı. Üç çentikli tahtayı Mercer söktü ve denize attı.",
            "en": "All eight put up their hands. Nobody asked about the chest. Mercer pried off the board with the three notches and dropped it in the sea."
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
| Sözlük terimi | 85 | 60 | Bölüm 18 |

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
| `pressure` | `rises` ve `falls`: `stage`, `speaker`, `text`; `late_voyage` (`speaker`, `text`): uzayan turun uyarısı, 5. seferi kapatan uğrakta pay eşiğin altındaysa bir kez | Her aşama; düşüşte en üst aşama hariç; tek uyarı |
| `settlement` | `open_promise`: hesap kapanırken açık kalan sözün iki cevabı (`pay`, `refuse`; her birinde `label` ve `reply`) | `AnswerOpenPromise` komutunun iki değeri |
| `moments` | `moment`, `facts`, `lines` | `first_surrender`, `retreat_saved`, `retreat_early`, `first_prize`, `first_death`, `promise_kept`, `promise_broken` |
| `contact` | `unknown_sail`, `unknown_flag`: uygun temas kalmadığında kurulan yalın temasın ilk bakış metni ve `flag_shown` yerine geçen kısa yazısı (`voyage.json` `contact_tiers.empty_rule`) | İkisi de |
| `named_crew` | `injured`, `recovered`, `dead`: adı bilinen beş kişiden biri vurulunca, işine dönünce, ölünce okunan günlük satırı. Konuşanı yoktur | Üçü de |
| `combat` | `named_risk`, `named_risk_again`: savaş ekranındaki uyarı. İkincisi, bu vuruş kişiyi öldürecekse okunur | İkisi de |
| `content_note` | Tek metin: ana menüden önce açılan içerik notu ([08](../../../docs/foundation/08-gorsel-ses-arayuz.md) Bölüm 13, “İçerik notu”). En çok 35 sözcük, yer tutucusuz. Bölüm 3.8'deki etiketlerin konularını adıyla sayar | Tek metin |
| `tutorial` | `at` ve `notes`: `opens`, `speaker`, `text`. Konuşan `crew.mercer` ya da `null` (günlük) | `voyage.json` `first_run.disclosure` içindeki her `opens` |

İç alanlar:

| Yer | Alanlar |
|---|---|
| `challenge.last_actions[]` | `action` (`politics.json` `last_actions` kimliği), `say` (kaptanın sözü), `answer` (gelen karşılık). `stand_on_the_record` bunların yerine `by_pillar` taşır: dört sütunun her biri için `say` ve `answer`. Keseyi ortaya çıkarabilen iki hamlede (`open_the_books`, `buy_a_mess`) ayrıca `exposed`: hamle keseyi ortaya çıkarırsa `answer` yerine okunur |
| `challenge.openings`, `after_held`, `after_lost` | Anahtar: beş kişinin kimliği (`crew.mercer`, `crew.shaw`, `crew.baptiste`, `crew.cole`, `crew.rooke`) ve `cohort` |
| `challenge.call` | `crew.mercer`, `crew.cole`, ikisi de yoksa okunan `log` |
| `challenge.votes`, `closed_by_deed` | Anahtar: beş kişi ve üç grup (`cohort.deckhands`, `cohort.gunners`, `cohort.artisans`) |
| `division.reactions[]` | `stances` (`economy.json` tutum kimlikleri), `lines` (sekiz konuşan) |
| `division.reward` | `stances` ve üç tablo: `receives`, `passed_over`, `looks_on` |
| `division.concealed` | `rooke_silent`, `rooke_names_price`, `rooke_speaks`, `mercer_finds_it` |
| `moments[]` | `moment`, `facts` (anı başlatan olgular; `first_death` için boş), `lines` |
| `tutorial[]` | `at` ve `notes[]`; ikisi de `voyage.json` `first_run.disclosure` ile harfi harfine aynıdır |
| `notes` | [DocOnly]. Hangi satırın ne zaman okunduğunu İngilizce anlatır: `owner`, `demand`, `answers`, `closed_by_deed`, `missing_owner`, `cohort_voice`, `challenger`, `call`, `votes`, `division_order`, `once_per_run`, `conceal`, `concealed_lines`, `pressure`, `settlement`, `moments`, `tutorial`, `parameters`, `absent_speaker`, `named_crew`, `combat` |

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
| `pressure.late_voyage` | yok; iki sayısı `pressure.json` `farming_brake` ile aynı kalmak zorundadır |
| `settlement.open_promise` | `{amount}`, `{to}` |
| `tutorial` içinde `the goal` | `{threshold}`: turun eşiği |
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

## 15. Kişiler (`characters.json`)

Bölüm 15, 16 ve 17'deki üç dosya tektir: adları değişmez, yedi listeden hiçbirini taşımaz. Dosyanın dışı yedi listeli dosyalarla aynıdır (`schema_version`, `id`, `authority`), ayrıca `notes` taşır.

**Kim okur** sütunu üç değer alır. `kural`: çekirdek okur, oyunun durumunu ya da akışını etkiler. `ekran`: oyuncu görür, durum değişmez. `[DocOnly]`: yazar ve çizer içindir; pakete girmez, kod okumaz. `notes` ve İngilizce yazılmış her kural cümlesi [DocOnly]'dir. Tek istisna, aynı nesnede `handler` kimliği taşıyan cümledir: o kural kodda o kimlikle yazılır (`07` TK-07). Bir dosyanın `notes` alanındaki cümle kuralsa kimliği `notes.handler`, nesnelerin `handler` alanlarının açıklaması ise `notes.handlers` içindedir.

`metin`, `{ "tr", "en" }` demektir. `kimlik`, Bölüm 3.1'deki biçimdir. Sınırlar Bölüm 3.2'dekilerdir; [DocOnly] metinde sınır aranmaz.

Dosyanın dört parçası vardır: `core_crew` (tam beş kişi), `harrow`, `captain`, `clashes` (on çarpışma).

`notes` anahtarları: `samples`, `numbers`, `facts`, `arc_flags`, `outcome_rule`, `expressions`, `text_variants`, `handlers`, `closed_by_clash`, `lead_rule`, `arc_scheduling`, `arc_closing`, `ending_rule`, `clash_and_step_3`, `clash_rule`. Yayların sırasını kuran kuralların kodu [voyage.json](../voyage.json) `crew_scene_selector` bölümünün işleyicisindedir; buradaki cümleler onun açıklamasıdır.

### 15.1 Beş kişi (`core_crew[]`)

| Alan | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `id` | evet | kimlik, `crew.*` | kural | Beş kişiden biri, her biri bir kez |
| `name` | evet | tek dilli ad | ekran | İki dilde aynıdır; hâlleri `07` TK-08 tablosundadır |
| `role` | evet | metin | ekran | Görevi |
| `birth_year`, `aboard_since` | evet | tam sayı | [DocOnly] | Yaş ve gemiye geliş yılı |
| `birthplace` | evet | metin | [DocOnly] | |
| `one_line` | evet | metin | [DocOnly] | Yazar için tek cümlelik özet. Sırrı ele verdiği için ekranda görünmez |
| `values` | evet | 1–2 sütun adı | kural | `fairness`, `fortune`, `courage`, `seamanship`. `politics.json` ile aynıdır |
| `inverse_value` | evet | sütun adı veya `null` | kural | Yükselince güveni düşüren sütun. Yalnız Baptiste'te dolu |
| `influences` | evet | grup kimlikleri, boş olabilir | kural | Peşinden giden grup |
| `reward_rival` | evet | kimlik, `crew.*` | kural | “Birini ödüllendir” tutumunda kıskanan kişi. `economy.json` ile aynıdır |
| `past`, `want`, `fear`, `secret`, `contradiction`, `never` | evet | metin | [DocOnly] | Geçmişi, isteği, korkusu, sırrı, çelişkisi, asla yapmayacağı |
| `trust.earns[]`, `trust.loses[]` | evet | `{ "fact", "text" }` | [DocOnly] | Güvenini kazanan ve kaybettiren dörder iş. `fact`, `politics.json` içinde olmak zorundadır; ne kadar değiştirdiğini orası yazar |
| `relations` | evet | tablo: anahtar kişi, değer metin | [DocOnly] | Anahtarlar `captain.player`, öteki dört kişi (`crew.mercer`, `crew.shaw`, `crew.baptiste`, `crew.cole`, `crew.rooke`) ve `harrow` |
| `voice` | evet | 15.5 | [DocOnly] | Nasıl konuşur |
| `visual` | evet | 15.5 | kural ve çizer | Yalnız `expressions[].id` okunur, kalanı [DocOnly] |
| `arc` | evet | 15.2 | kural ve ekran | Yayı |

### 15.2 Yay (`core_crew[].arc`)

| Alan | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `title` | evet | metin | ekran | Yayın adı |
| `question` | evet | metin | [DocOnly] | Yayın sorduğu soru |
| `steps[]` | evet | tam üç satır | kural | `step` (1, 2, 3), `scene` (sahne kimliği), `requires` (koşul listesi) |
| `steps[].premise`, `steps[].player_choice` | evet | metin | [DocOnly] | Sahnenin kurduğu durum ve oyuncunun kararı |
| `outcomes[]` | evet | tam iki satır | kural ve ekran | Birincisi koşul ister, ikincisi koşulsuzdur |
| `outcomes[].key` | evet | öneksiz ad | kural | Bu dosyanın içinde tektir |
| `outcomes[].flag` | evet | bayrak | kural | Sonuç seçilince `true` olur; 3. adımın seçeneği yazar |
| `outcomes[].title` | evet | metin | ekran | Sonucun adı |
| `outcomes[].requires` | evet | koşul listesi | kural | İkinci sonuçta `[]` |
| `outcomes[].sets` | isteğe bağlı | bayrak listesi | kural | Bu sonuçla birlikte `true` olan öbür bayraklar |
| `outcomes[].text` | evet | metin | ekran | 3. adımın cevabından hemen sonra okunur (Bölüm 6) |
| `outcomes[].ending_line` | evet | metin | ekran | Zaferde, bu sonuca varmış sağ kişinin satırı |
| `if_lost` | evet | metin | ekran | Kişi ölünce ve son ekranında ölü olarak okunur |
| `short_endings` | evet | `high`, `middle`, `low`; üçü de metin | ekran | Yayı bitmemiş kişinin son satırı. Bandı `ports.json` `endings.crew_lines.short_ending_band` seçer |
| `text_if_…`, `if_lost_if_…` | isteğe bağlı | metin | ekran | Bölüm 3.10'daki tablo; başka ad yazılmaz |

### 15.3 Harrow (`harrow`) ve kaptan (`captain`)

Harrow sekiz oy verenden biri değildir, bu yüzden genel kimliği yoktur; `key` alanı `harrow` yazar.

| Alan | Kimde | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `key` | Harrow | `harrow` | kural | `bust.who` bu adı kullanabilir (Bölüm 17) |
| `id`, `name_token` | kaptan | `captain.player`, `{captain_name}` | kural | |
| `name` | Harrow | tek dilli ad | ekran | |
| `role` | ikisi | metin | ekran | |
| `birth_year`, `birthplace` | Harrow | tam sayı, metin | [DocOnly] | Kaptanınki yazılmaz |
| `aboard_since`, `one_line`, `want`, `fear`, `secret`, `contradiction`, `never` | ikisi | 15.1'deki gibi | [DocOnly] | |
| `past`, `relations` | Harrow | metin, tablo | [DocOnly] | |
| `fixed_past` | kaptan | metin | [DocOnly] | Her kaptanda aynı olan geçmiş |
| `relations_rule` | kaptan | metin | [DocOnly] | Kaptanın kişilere bakışı neden yazılmaz |
| `ready_names` | kaptan | 12 tek dilli ad | ekran | Kaptan ekranındaki hazır adlar. Oyuncu birini seçer ya da kendi adını yazar; hiçbiri oyundaki başka bir kişinin adı değildir |
| `player_chooses` | kaptan | liste: `name`, `pronouns`, `portrait`, `background`, `ambition` | [DocOnly] | Oyuncunun seçtikleri. `background` `StartRun` ile, öbürleri `ChooseCaptainDetail` ile gelir (`07` TK-04) |
| `four_deeds[]` | Harrow | tam dört satır | kural ve ekran | `flag` (`flag.echo_*`), `text` (yaptığı iş), `set_when` (bayrak ne zaman yazılır, insan için), `handler`: bayrağı oyunun kendisi yazıyorsa. `flag.echo_silence` satırında `handler` yoktur, onu içerik yazar |
| `returns[]` | Harrow | tam üç satır | kural | `flag` (kökendeki sonu), `earliest_voyage` (dönebileceği ilk sefer; olayının `voyages.min` değeriyle aynıdır), `text` ([DocOnly], nasıl döndüğü). En geç hangi seferde geldiğini `voyage.json` `event_selector.harrow_return` yazar |
| `voice`, `visual` | ikisi | 15.5 | 15.1'deki gibi | Kaptanda `visual.expressions` yoktur: tek ifadesi vardır. Altı gövdenin tarifi [02](../../../docs/foundation/02-karakterler.md) Bölüm 9'dadır |

### 15.4 Çarpışma (`clashes[]`)

| Alan | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `scene` | evet | kimlik, `scene.clash_*` | kural | Sahnenin kendisi `crew_scenes` listesindedir |
| `between` | evet | tam iki `crew.*` | kural | On çift, her biri bir kez |
| `requires` | evet | koşul listesi | kural | En erken sefer ve iki kişinin sağ olması |
| `title` | evet | metin | ekran | Sahnenin `title` alanıyla aynıdır |
| `spark`, `sides`, `cannot_be_undone` | evet | metin | [DocOnly] | Kıvılcım, iki taraf, geri alınamayan sonuç |

### 15.5 Ses ve görünüş

| Alan | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `voice.address` | evet | metin | [DocOnly] | Kaptana hitabı |
| `voice.rules` | evet | metin listesi | [DocOnly] | Konuşma kuralları |
| `voice.samples[]` | evet | `context`, `line`; ikisi de metin | [DocOnly] | Örnek sözler. Oyuna girerse sayı ve ad yer tutucuya çevrilir |
| `visual.silhouette`, `costume`, `prop`, `avoid` | evet | metin | [DocOnly] | Siluet, giysi, eşya, kaçınılacak tip. Saç ve ten rampası `costume` içindedir; yanında `approval: owner` yazıyorsa öneridir ve sahibin onayından önce çizilmez |
| `visual.accent_colour` | evet | `#RRGGBB` | [DocOnly] | `ui-tokens.json` `world_ramps` içindeki bir renk olmak zorundadır |
| `visual.expressions[]` | kaptan dışında evet | `id` ve `tr`, `en` | kural | `id`, varlık listesindeki durum adıdır. Sahne satırının `expression` ve kökenin `bust.expression` değeri buradan seçilir. İlk satır varsayılan yüzdür. Metni çizer içindir |

Harrow'un ilk dört ifadesi (`authority`, `caught`, `pride`, `tired`) lacivert ceketlidir, yalnız kökende kullanılır. Düşüşünden sonraki her sahnede yüzü `ashore` olur.

## 16. Limanlar, haberler, çıkışlar, sonlar (`ports.json`)

`notes` anahtarları: `service_level`, `cargo_demand`, `economy_profile`, `people_key`, `handlers`, `people_visual`, `calendar`, `pressure`, `vote_reader`. Hepsi [DocOnly].

### 16.1 Bölge (`regions[]`) ve liman (`ports[]`)

| Alan | Kimde | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `id` | ikisi | kimlik, `region.*` / `port.*` | kural | |
| `name` | ikisi | metin | ekran | Haritada ve başlıkta |
| `name_in_text` | bölge | metin | ekran | `{region}` yer tutucusunun cümle içindeki yazılışı: “the Bahama Banks” |
| `economy_profile` | bölge | `home_waters`, `trade_lane`, `rich_waters` | kural | `economy.json` `regions.profiles` |
| `ports` | bölge | liman kimlikleri | kural | Bölgenin limanları |
| `region` | liman | kimlik, `region.*` | kural | Yukarıdaki listeyle aynı şeyi söyler |
| `mood`, `danger` | ikisi | metin | [DocOnly] | Hava ve tehlike |
| `colour_note` | bölge | metin | [DocOnly] | Çizer için renk |
| `use` | liman | metin | [DocOnly] | Limanın ne işe yaradığı |
| `historical` | liman | `real_place`, `fictional_place` | [DocOnly] | Tarih denetimi için |
| `services` | liman | on iki hizmetin her biri 0–3 | kural | `repair`, `careen`, `equipment`, `provisions`, `powder`, `sell_cargo`, `sell_vessel`, `recruit`, `surgeon`, `intelligence`, `bribe`, `lie_low`. Düzeyin ne verdiği `voyage.json` `port.service_levels` içindedir |
| `cargo_demand` | liman | altı yük sınıfının her biri `high`, `fair`, `low` | kural | `sugar_and_rum`, `cloth`, `dyestuff_and_timber`, `ship_stores`, `food_and_salt`, `coin_and_plate`. Çarpanı `economy.json` `cargo_demand` yazar |
| `arrival` | liman | metin | ekran | Varış cümlesi, aşağıya bak |
| `stage_reaction` | liman | tablo: anahtar `3` ve `5`, değer metin | ekran | Baskı aşamasına göre varış cümlesi |
| `calendar_variants` | liman | liste, boş olabilir: `requires`, `text` | ekran | Takvime göre varış cümlesi |
| `crew_links` | liman | tablo: anahtar `crew.*`, değer metin | [DocOnly] | Beş kişiden kimin bu limanla bağı var; sahne yazarı içindir |
| `people[]` | liman | 2–3 satır | aşağıda | Limanın tanıdıkları |

**Varışta tek cümle okunur.** İlk tutan seçilir: `stage_reaction` içinde bugünkü aşamadan büyük olmayan en büyük anahtar (1. ve 2. aşamada yoktur, 3 ve 4 için `3`, 5 için `5`), sonra koşulu tutan ilk `calendar_variants`, sonra `arrival`. Cümle yalnız Baskı aşamasına ve sefer sayısına bakar; ayrıca bir şey hatırlanmaz.

| `people[]` alanı | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `key` | evet | öneksiz ad | ekran | Yalnız bu dosyada geçer; genel kimlik değildir. Büst varlığının adı bundan gelir: `chr_<key>_bust` |
| `name`, `role` | evet | tek dilli ad, metin | ekran | |
| `line` | evet | metin | ekran | Satış ekranı açılırken okunan söz ([08](../../../docs/foundation/08-gorsel-ses-arayuz.md) Bölüm 6.2). Kişi sırayla değişir: `run.voyage` eksi 1, kişi sayısına bölününce kalan, listedeki sıradır (0 ilk kişidir) |
| `want` | evet | metin | [DocOnly] | Ne istediği |
| `visual` | isteğe bağlı | Bölüm 15.5 | [DocOnly] | Portresi çizilecek kişide bulunur: `silhouette`, `costume`, `prop`, `accent_colour`, `expressions`, `avoid` |

### 16.2 Haber (`calendar_news[]`) ve Baskı işaretleri (`pressure_signs[]`)

| Alan | Tip | Kim okur | Anlamı |
|---|---|---|---|
| `calendar_news[].voyage` | 1–7, sırayla | kural | `run.voyage` değeri. 7'den sonra son satır kullanılır |
| `calendar_news[].season` | metin | ekran | Mevsim; son ekranında `{season}` |
| `calendar_news[].news` | metin | ekran | Limanda okunan dünya haberi |
| `pressure_signs[].stage`, `stage_id` | 1–5; `pressure.json` aşama adı | kural | `whisper`, `notice`, `patrol`, `bounty`, `blockade` |
| `pressure_signs[].name` | metin | ekran | Aşamanın adı |
| `pressure_signs[].world_sign`, `deck_line` | metin | ekran | Oyuncu Baskı panelinde aşamayı açınca okunur. Beş kişiden hiçbirinin adı geçmez. Aşama değiştiği an söylenen söz bu değil, `system_texts.json` `pressure.rises` satırıdır |

### 16.3 Son çıkış (`final_exits[]`)

| Alan | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `key` | evet | `pardon_list`, `another_name`, `long_water`, `unmarked_shore` | kural | `CommitFinalVoyage` `exit_plan_id`. Bedeli `run.json` `final_voyage.exits` içindedir |
| `name`, `pitch` | evet | metin | ekran | Çıkışın adı ve vaadi |
| `destination_ports` | evet | 1–6 liman | kural | `CommitFinalVoyage` `destination_id` buradan seçilir |
| `requires` | evet | koşul listesi | kural | Tutmazsa çıkış kapalı ve nedeniyle görünür. Dördü birden kapalıysa `long_water` yine açılır (`07` TK-03), bu yüzden kapanış kilitlenmez |
| `champion`, `objector` | evet | `crew.*`, iki ayrı kişi | kural | Çıkışı isteyen ve karşı çıkan. Güven değişimi `run.json` içindedir |
| `victory_text` | evet | metin | ekran | Bu çıkışla kazanınca okunur |

### 16.4 Sonlar (`endings`)

| Alan | Tip | Kim okur | Anlamı |
|---|---|---|---|
| `memory_slot_rule` | metin | [DocOnly] | Beş yuvanın kuralı, insan için |
| `memory_slots[]` | beş satır, yazıldığı sırayla | kural | `slot` (`promise`, `division`, `harrow_echo`, `crew_stance`, `the_dead`), `handler`, `pick_first` |
| `memory_slots[].pick_first[]` | `when`, `line` | kural | Yukarıdan aşağı ilk tutan seçilir. `when` İngilizce bir cümledir ve satırın `handler` işleyicisi onu uygular. `line`, `memory_lines` anahtarıdır. Hiçbiri tutmazsa yuva atlanır |
| `memory_lines` | tablo: anahtar satır adı, değer metin | ekran | `promise_kept`, `promise_broken`, `promise_none`, `division_waived`, `division_concealed`, `division_fair`, `division_never`, `echo_0`, `echo_1_2`, `echo_3_4`, `stance_for`, `stance_against`, `the_dead`, `the_dead_sunk`, `the_dead_none`. `the_dead_sunk` yalnız gemi battıysa okunur ve yuvanın ilk satırıdır; `the_dead_none` ancak ölü sayısı 0 ise ve beş kişiden hiçbiri ölmediyse |
| `crew_lines` | `handler` ve dört cümle | kural | `victory`, `deposed_by_vote`, `sunk_in_combat`: o sonda beş kişinin hangi satırı okunur. `short_ending_band`: `high`, `middle`, `low` sınırları |
| `sunk_in_combat`, `deposed_by_vote`, `victory` | aşağıda | ekran | Üç sonun metni |

| Son | Alanı | Anlamı |
|---|---|---|
| üçü | `title`, `text`, `log_line` | Başlık, ana metin, seyir defterinin son satırı |
| `sunk_in_combat` | `cause_line`, `cause_line_no_opening_fire` | Batmanın nedeni; `decision_line`'dan önce okunur. Açılış ateşi yoksa ikincisi. Seçen kural `cause_rule` |
| `sunk_in_combat` | `decision_line` ve `surrender_reason` | `surrender_reason` tablosu `never_surrendered`, `surrendered_before`, `vote_was_close` metinlerini taşır. Seçen kural `surrender_reason_rule` |
| `deposed_by_vote` | `text_if_mercer_absent` | Bölüm 3.10 |
| `deposed_by_vote` | `decision_line`, `leader_line` | En ağır karşı oy ve sebebi; grup liderinin peşinden gittiyse ikinci cümle. Seçen kural `heaviest_rule` |
| `deposed_by_vote` | `harrow_line`, `harrow_line_rule` | Bölüm 3.10. Anahtarlar `flag.harrow_signed_on`, `flag.harrow_ashore`, `flag.harrow_aboard`, `flag.harrow_lost` |
| `victory` | `page_41_line` | `told_crew`: `flag.page_41_told` doğruysa. `never_told`: değilse |

`sunk_in_combat` ve `deposed_by_vote` birer `handler` taşır; o nesnedeki bütün `…_rule` cümlelerini tek işleyici uygular.

**Yalnız bu bölümde geçen yer tutucular:** `{votes_against}`, `{votes_for}`, `{season}`, `{hull_at_start}`, `{opening_fire}`, `{enemy_name}`, `{surrender_reason}`, `{heaviest_voter}`, `{heaviest_reason}`, `{leader}`, `{names}`, `{captain_share}`, `{page_41_line}`. Çoğunun değerini `RunEnded` olayı ve tur özeti taşır; `{surrender_reason}` ile `{page_41_line}` yukarıdaki tablolardan gelen cümledir.

## 17. Köken (`origin.json`)

Tur bir köken şablonuyla başlar: şablonun iki ya da üç kararı oynanır, sonra Nassau'da kuruluş oylaması. `notes` anahtarları: `flow`, `selection`, `handler`, `handlers`, `opening_state`, `facts`, `harrow`, `picture`, `divers`, `content_tags`. `flow` ve `selection` cümlelerini `notes.handler` işleyicisi uygular, kalanı [DocOnly]'dir.

| `templates[]` alanı | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `id` | evet | kimlik, `event.origin_*` | kural | |
| `weight` | evet | 1–30 | kural | Çekiliş `world` akışındadır. Önceki turun şablonu çekilmez |
| `lead` | evet | `crew.*` | kural | Yayı öne çıkan ilk kişi. `on_start` onun `flag.arc_lead_*` bayrağını yazar |
| `title` | evet | metin | ekran | |
| `why_harrow_falls`, `why_you` | evet | metin | ekran | Harrow neden düştü, neden sen; tur özetinin köken satırı |
| `on_start` | evet | etki listesi | kural | İlk karardan önce işler |
| `decisions[]` | evet | 2–3 karar | kural ve ekran | Aşağıdaki tablo, yazıldığı sırayla |
| `on_complete` | evet | etki listesi, boş olabilir | kural | Son karardan sonra, oylamadan önce işler |
| `content_tags` | isteğe bağlı | Bölüm 3.8 | ekran | |

| Karar alanı | `decisions[]` | `election` | Tip | Kim okur | Anlamı |
|---|---|---|---|---|---|
| `id` | öneksiz ad | `scene.founding_election` | | kural | |
| `place` | yok | `founding_port` | | kural | Oylama ilk limanda oynanır |
| `title`, `situation` | evet | evet | metin | ekran | `situation` olay gövdesinin sınırına uyar (60 sözcük) |
| `art` | evet | evet | Bölüm 3.9 | ekran | |
| `bust` | evet | evet | `{ "who", "expression" }` veya `null` | ekran | Metnin yanındaki tek yüz. `who`: beş kişiden biri ya da `harrow`. `expression`: o kişinin `visual.expressions[].id` değeri. `null`: yüz gösterilmez |
| `options[]` | 2–5 | 2–5 | seçenek | kural ve ekran | `id`, `requires`, `text`, `result`, `effects`; isteğe bağlı `text_first_run` (Bölüm 3.6) |
| `after_text` | yok | evet | metin | ekran | Hangi seçenek seçilirse seçilsin, sonuçtan sonra okunur |
| `after_effects` | yok | evet | etki listesi | kural | Aynı anda işler: serdümen bayrağı ve `fact.captain_elected` |

- Köken seçeneği Bölüm 3.7'ye uyar, tek farkı düğme yazısının `label` değil `text` alanında durmasıdır. `intent`, `needs_role`, `risk`, `deaths`, `ends_chain` ve `article_action` burada yazılmaz.
- Etkiler `economy.json` `opening` ve `politics.json` başlangıç değerlerinin üstüne işler.
- Her yol `flag.harrow_ashore`, `flag.harrow_aboard`, `flag.harrow_lost` bayraklarından tam birini yazar.
- Kökende verilen sözün kuralı `voyage.json` `promise_rules` içindedir.

## 18. Sözlük (`glossary.json`)

Oyuncunun metinde görüp anlamını sorabileceği denizcilik, savaş ve para sözleri. Tek dosyadır: [glossary.json](glossary.json); adı değişmez, yedi listeden hiçbirini taşımaz. Dosyanın dışı öbürleriyle aynıdır (`schema_version`, `id`, `authority`), bir `notes` alanı ([DocOnly]; anahtarları `use`, `names`, `numbers`) ve tek listesi vardır: `terms`. 60–85 terim taşır.

| `terms[]` alanı | Zorunlu | Tip | Kim okur | Anlamı |
|---|---|---|---|---|
| `id` | evet | kimlik, `term.*` | ekran | Bir kez tanımlanır |
| `name` | evet | metin | ekran | Listede görünen ad; oyunun metinlerindeki yazılışıyla aynıdır |
| `match` | evet | `{ "tr": [ ... ], "en": [ ... ] }` | ekran | Metinde aranacak sözcük başları. İki dilde de en az bir tane, küçük harfle |
| `text` | evet | metin | ekran | Oyuncuya açıklama, dil başına en çok 25 sözcük. Yer tutucusuz. Yazım notu, çeviri notu ya da kural kimliği yazılmaz |

```text
{ "id": "term.resolve",
  "name": { "tr": "Direnç", "en": "Resolve" },
  "match": { "tr": ["direnç", "direnc"], "en": ["resolve"] },
  "text": { "tr": "...", "en": "..." } }
```

- **Terim metinde işaretlenmez.** Derleyici her metinde `match` başlarını arar ve bulduğu terimleri o metnin yanına listeler (`07` TK-08). Yazar cümlesini olağan biçimde yazar.
- Arama sözcük başından yapılır, büyük küçük harfe bakmaz (Türkçede i–İ ve ı–I eşidir). “gövde” hem “Gövden” hem “gövdesi” içinde bulunur, bu yüzden ekler ayrıca yazılmaz. Sonu ek alınca değişen sözcüğün iki hâli de yazılır: `direnç`, `direnc`.
- Birden çok sözcük yazılabilir (`ortak kasa`). Tek başına çok anlama gelen kısa bir söz (`pay`, `run`) yazılmaz; ayırt eden biçimi yazılır (`kaptanın payı`, `captain's share`).
- Açıklamadaki sayı oyunun sayısıysa sistem dosyasındakiyle aynı olmak zorundadır; en iyisi sayı yazmamaktır.
- Denetçi üçünü de hata sayar: boş ya da küçük harfle yazılmamış `match` (`CNT-LOC-006`), 25 sözcüğü aşan açıklama (`CNT-LOC-005`), 60–85 dışında kalan terim sayısı (`CNT-RANGE-001`).
