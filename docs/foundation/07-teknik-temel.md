# Teknik temel: kodlama nasıl başlayacak

**Tarih:** 2026-12-26
**Uyduğu belge:** `docs/foundation/00-omurga.md`
**İş listesi:** `docs/foundation/gelistirme-paketleri.csv`
**Durum:** Kâğıt üzerinde karar. Bu Mac'te Godot da .NET de kurulu değil; aşağıdaki hiçbir C# parçası derlenip çalıştırılmadı. Elle denenmesi gerekenler Bölüm 16'da ayrıca listelendi.

## Proje sahibi için kısa özet

- Oyunun kuralları Godot'tan ayrı, saf bir C# kütüphanesinde yaşar. Godot yalnızca gösterir ve düğmeye basıldığını iletir. Böylece bütün tur, ekran olmadan bilgisayarda binlerce kez oynatılıp sınanabilir.
- Aynı tohum (başlangıç sayısı) ve aynı hamleler her bilgisayarda aynı turu verir. Kayıt, hata bulma ve denge ölçümü buna dayanır.
- Oyunun sayıları ve metinleri kodun içinde değil, `prototypes/foundation/` altındaki dosyalardadır. Bir denetleyici bu dosyaları okur; hatalı tek satır varsa oyunu derlemez ve hatanın yerini söyler.
- Kayıt kendiliğinden tutulur, elle kaydetme yoktur. Bozulan kayıt silinmez; bir kenara konur, yedekten devam edilir.
- Oyun hiçbir şeyi internete göndermez. Çökme olursa bilgisayarda bir klasör oluşur; oyuncu isterse kendisi yollar.
- Kodlama 96 küçük pakete bölündü. İlk beşi başka hiçbir paketi beklemeden başlar.

## Terimler

| Terim | Anlamı |
|---|---|
| Çekirdek | Oyunun kurallarını içeren C# kütüphanesi (`CaptainsShare.Core`) |
| Komut | Oyuncunun ya da botun isteği: "bu seçeneği seç", "bu kartı oyna" |
| Olay | Kabul edilen komutun gerçekten yaptığı şeyin kaydı |
| Akış (stream) | Yalnızca bir işe hizmet eden rastgele sayı dizisi |
| Özet (hash) | Bir verinin parmak izi. Veri bir harf değişse özet tamamen değişir |
| Kanonik | Aynı verinin her bilgisayarda bayt bayt aynı yazılmış hâli |
| Tekrar (replay) | Bir turun başlangıcı ve bütün komutları; turu baştan üretir |
| CI | GitHub'ın her değişiklikte testleri kendiliğinden çalıştırması |

---

## TK-01. Motor ve SDK sürümleri

**Bağlam.** Ana plan "Godot 4.7 .NET, C# 12, .NET 10" diyor. 26 Aralık 2026'da resmî kaynaklardaki durum:

- Godot 4.8, 10 Aralık 2026'da çıktı ve en az .NET 10 istiyor. 4.7.2 hâlâ tam destekli, ama paketleri desteği 10 Kasım 2026'da biten .NET 8'i hedefliyor.
- .NET 10 uzun destekli sürüm. Desteği 14 Kasım 2028'e kadar. .NET 11'in desteği de aynı gün bitiyor, yani 11'e geçmek süre kazandırmıyor.
- .NET 10'un varsayılan dili C# 14. "C# 12 on .NET 10" derlenir ama gereksiz bir kısıttır; Godot 4.8 C# 13 ve 14'ü destekliyor.
- Godot 4.8.0'da açık bir gerileme var: C# projelerinde ekransız editör modu (`--headless --import`, `--build-solutions`) çökebiliyor; aynı proje 4.7.2'de çalışıyor (godot #126525). Bu mod bizim otomatik derlememizin dayandığı moddur.

**Karar.**

| Parça | Sabit | Nerede yazılır |
|---|---|---|
| .NET SDK | `10.0.405`, `rollForward: latestPatch` | `global.json` |
| Hedef çatı | `net10.0` | `Directory.Build.props` |
| C# | `14.0` (açıkça yazılır; `latest` yasak) | `Directory.Build.props` |
| Godot | 4.8 serisi, .NET sürümü | `game/CaptainsShare.Game.csproj` ve CI |
| Godot paketleri | Godot sürümüyle aynı sayı | aynı dosya |
| Test | `xunit.v3` 4.0.4, `FsCheck.Xunit.v3` 3.6.0 | `Directory.Packages.props` |
| Yasak API denetimi | `Microsoft.CodeAnalysis.BannedApiAnalyzers` 5.6.0 | aynı |
| Steam sarmalayıcı | `Steamworks.NET.AnyCPU` 2026.165.3 | yalnızca `game/` |

Godot için kesin kural:

1. M1 ve M2 motorsuzdur. Motorun genç olması bu iki aşamayı etkilemez.
2. M1-04 denemesi 4.8.0 ile yapılır, sonuç ne olursa olsun yazılır.
3. M3-01 başlarken yayımlanmış en yeni 4.8.x yaması seçilir. Bu yama en az 4.8.1 olmalı ve M1-04'ün betiğini geçmelidir.
4. O gün böyle bir yama yoksa M3, Godot 4.7.2 ile ve yine `net10.0` hedefiyle başlar. Çekirdek değişmez.
5. Kilitlendikten sonra yalnızca yama sürümü yükseltilir. 4.9'a geçiş ayrı karar ister.

`global.json`:

```json
{
  "sdk": { "version": "10.0.405", "rollForward": "latestPatch", "allowPrerelease": false },
  "test": { "runner": "Microsoft.Testing.Platform" }
}
```

**Sonuç.** Homebrew'un `godot-mono` paketi bugün .NET SDK 11.0.101 getiriyor; `global.json` bunu kabul etmez. Kurulum bu yüzden iki resmî sayfadan elle yapılır: dotnet.microsoft.com'dan SDK 10.0.405, godotengine.org'dan Godot'nun .NET sürümü. Kurulum için proje sahibinin onayı gerekir.

**Nasıl doğrulanır.** CI ilk adımda `dotnet --version` çıktısının `10.0.4` ile başladığını denetler. Sürüm değişikliği tek başına bir commit olur ve bütün altın testler geçmeden birleşmez.

## TK-02. Klasör düzeni ve bağımlılık kuralları

**Karar.** Dört kaynak proje, üç test projesi, bir Godot projesi:

```text
global.json  Directory.Build.props  Directory.Packages.props  CaptainsShare.slnx
contracts/                    commands.json  events.json  reason-codes.json
src/
  CaptainsShare.Core/         Kernel/ Rng/ Canonical/ State/ Commands/ Events/ Definitions/
                              Combat/ Economy/ Articles/ Politics/ Voyage/ Port/ Pressure/ Recovery/ Endgame/
  CaptainsShare.Content/      JSON okuma, denetim, paket üretimi
  CaptainsShare.App/          GameSession, projeksiyonlar, kayıt, tekrar, metin çözme, günlük
  CaptainsShare.Cli/          content | run | sim | replay | save | assets komutları; Bots/
tests/
  CaptainsShare.Core.Tests/   CaptainsShare.Content.Tests/   CaptainsShare.App.Tests/
  golden/                     rng/ canonical/ m0/ replays/ saves/
game/                         project.godot  CaptainsShare.Game.csproj  CaptainsShare.Game.sln
                              Adapter/ Screens/ Components/ Platform/Steam/ i18n/ assets/ assets_private/
prototypes/                   içerik kaynağı ve donmuş M0 kanıtı (yeri değişmez)
tools/                        Python doğrulayıcılar ve simülatörler
```

| Proje | Kullanabildiği | Kullanamadığı |
|---|---|---|
| Core | .NET temel kütüphanesinin hesap, koleksiyon ve SHA-256 bölümü; `System.Text.Json` yalnızca bellek içi çevrim için | Dosya, ağ, saat, `System.Random`, `Guid.NewGuid`, ortam değişkeni, `float`, `double`, `decimal`, Godot, Steam |
| Content | Core, `System.Text.Json` | Godot, Steam, ağ, saat |
| App | Core, Content, dosya sistemi (yalnızca `IFileStore` üzerinden), saat (yalnızca `IClock` üzerinden) | Godot, Steam, ağ |
| Cli | Core, Content, App | Godot, Steam |
| game | App ve App'in açtığı Core tipleri | Çekirdek durumunu doğrudan değiştirmek |

Bağımlılık tek yönlüdür: `game → App → Content → Core`. Core kimseyi tanımaz.

Diğer kurallar:

- `Directory.Build.props`: `Nullable=enable`, `TreatWarningsAsErrors=true`, `Deterministic=true`, `RestorePackagesWithLockFile=true`.
- Dil ve kültür uyarıları (`CA1304`, `CA1305`, `CA1307`, `CA1309`, `CA1310`, `CA1311`) hatadır. Sebep somut: Türkçe ayarlı bir bilgisayarda `"TITLE".ToLower()` sonucu `tıtle` olur. Kural kodu hiçbir zaman bilgisayarın diline bakmaz.
- `game/` ayrı çözüm dosyası taşır, çünkü Godot kendi çözümünü kendi klasöründe arar.
- Yeni bir proje ancak bu tablo değişirse açılır. Genel amaçlı bağımlılık enjeksiyonu, olay veri yolu, ECS veya davranış ağacı eklenmez.

**Sonuç.** Çekirdek ekransız ve dosyasız sınanır. Bedeli, kaydetme gibi işlerin arayüz (interface) üzerinden geçmesidir.

**Nasıl doğrulanır.** `ArchitectureTests` derlenmiş dosyaların başvurularını tabloyla karşılaştırır, Core'da ondalık sayı tipi bulursa kalır. `BannedSymbols.txt` yasak çağrıları derleme hatasına çevirir.

## TK-03. Oyun durumunun tipi

**Bağlam.** Eski plan tek bir enum ve boş kalabilen alanlar kullanıyordu (`Phase`, `CurrentEventId?`). Bu, "olay bekleniyor ama olay yok" gibi saçma durumlara izin verir.

**Karar.** Durum tek bir değişmez kayıttır (`GameState`). Turun ortak verisi ile o anki evre ayrılır. Her evre kendi bekleyen kararını **zorunlu alan** olarak taşır.

```csharp
public sealed record GameState(
    int SchemaVersion,          // kayıt biçimi
    int RulesVersion,           // kural kodunun davranış sürümü
    string RunId,               // tohum + başlangıç seçimlerinden türetilir
    long Revision,              // kabul edilen her komutta tam 1 artar
    long NextEventSequence,
    RunCore Run,
    GamePhase Phase);

public sealed record RunCore(
    RunOptions Options,         // zorluk, yeminler, ironman; sonradan yalnızca LowerDifficulty değiştirir
    CaptainState Captain, CalendarState Calendar, ShipState Ship, CompanyState Company,
    DeckState Deck, ArticlesState Articles, PoliticsState Politics, PressureState Pressure,
    WorldState World, ScheduleState Schedule, FlagState Flags, RngState Rng, HistoryState History);

public abstract record GamePhase { private protected GamePhase() { } }
public sealed record BootstrapPhase(BootstrapDecision Pending) : GamePhase;
public sealed record PortPhase(PortContext Port, PortDecision Pending) : GamePhase;
public sealed record VoyagePhase(VoyageContext Voyage, VoyageDecision Pending) : GamePhase;
public sealed record CombatPhase(BattleState Battle, CombatDecision Pending, VoyageContext ReturnTo) : GamePhase;
public sealed record PoliticsPhase(PoliticsContext Politics, PoliticsDecision Pending, PhaseReturn ReturnTo) : GamePhase;
public sealed record EndedPhase(RunOutcome Outcome, RunSummary Summary) : GamePhase;

public abstract record VoyageCharter;                       // VoyageContext.Charter
public sealed record OrdinaryCharter : VoyageCharter;
public sealed record FinalCharter(string ExitPlanId, string CommitmentId) : VoyageCharter;
```

Ana plandaki yedinci evre olan "Final Voyage" ayrı bir evre değildir: normal sefer kurallarını kullandığı için `FinalCharter` taşıyan `VoyagePhase`'tir. Kural kopyalanmaz.

**Bekleyen kararlar.** Oyun yalnızca bu noktalarda durur. Her nokta aynı zamanda güvenli kayıt noktasıdır.

| Evre | Bekleyen karar | Kabul ettiği komutlar |
|---|---|---|
| Bootstrap | `CaptainDetailPending` | `ChooseCaptainDetail` |
| | `OriginOptionPending` | `ChooseOriginOption` |
| | `FoundingArticlesPending` | `AdoptStartingArticles` |
| Port | `PortAccountPending` | `SellCargo`, `TakeLoan`, `PayDebt`; bölünebilir hesap açıksa `ChooseDivisionStance`, değilse `FinishPortSales` |
| | `ConcealmentPricePending` | `AnswerConcealmentPrice` |
| | `PortActionPending` | Aşağıdaki liman komutları, `CommitFinalVoyage` |
| | `DivisionStancePending` | `ChooseDivisionStance` (yalnızca hesap kapatmanın son bölüşmesinde) |
| | `ArticlePositionPending` | `TakeArticlePosition` |
| | `CardOfferPending` | `ChooseCardOffer` |
| | `RecoveryPending` | `ChooseRecoveryOption` |
| Voyage | `BeginWatchPending` | `BeginWatch` |
| | `EventOptionPending` | `ChooseEventOption` |
| | `QuietCommandPending` | `UseCaptainCommand`, `ChangeCourse`, `InitiateCrewConversation`, `EndWatch` |
| | `ContactOrderPending` | `ChooseContactOrder` |
| | `AftermathPending` | `ChooseAftermathOption` |
| | `PrizeDispositionPending` | `ChoosePrizeDisposition` |
| | `CardOfferPending`, `RecoveryPending`, `ConcealmentPricePending` | Limandakiyle aynı |
| Combat | `CombatPlanPending` | Savaş komutlarının tümü. Kısa kovalamaca da bu evredir (`BattleState.Mode = chase`) |
| Politics | `DialoguePending` | `ChooseDialogueOption`, `MakePromise` |
| | `PetitionPending` | `RespondToPetition`, `MakePromise` |
| | `ChallengePending` | `RespondToChallenge`, `CallCompanyVote` |
| Ended | yok | yok |

- **Liman komutları:** `RepairShip`, `BuySupply`, `InstallEquipment`, `RecruitCrew`, `TreatInjury`, `GatherIntelligence`, `UsePortService`, `TakeLoan`, `PayDebt`, `ServiceCombatDeck`, `ProposeArticle`, `InitiateCrewConversation`, `ReplaceFlagship`, `ChooseObjective`, `ChooseRoute`, `DepartPort`. `SellCargo` ile olağan `ChooseDivisionStance` bu listede yoktur; ikisi yalnızca `PortAccountPending` durumunda geçerlidir. `TakeLoan` ve `PayDebt` iki durumda da açıktır: borç hem hesaptan önce hem donatım sırasında alınıp ödenebilir.
- **Savaş komutları:** `PlayCombatCard`, `WithdrawCombatCard`, `ReorderCombatQueue`, `AttemptEscape`, `OfferOrDemandSurrender`, `ConcedeBattle`, `CommitCombatTurn`.

**Limanda sıra.** Varış sonuçları çözülünce `PortAccountPending` açılır; satılacak bir şey, açık hesap ve vadesi gelen ödeme (borç, yaralı alacağı) yoksa atlanır. `ChooseDivisionStance` ya da `FinishPortSales` kabul edilince sırayla garantili sahne, Rooke'un denetimi ve mürettebatın Madde teklifi işlenir. `PortActionPending` ondan sonra açılır. Bu sıra `voyage.json` içindeki `port.order` ile aynıdır.

- **Bölünebilir hesap.** Masraf, vadesi gelen borç, yaralı alacakları, ihtiyat ve %100 donatım payı düşüldükten sonra kalan havuz, hesabın kendi görüntüsündeki toplam paya yetiyorsa hesap bölünebilir. Vadesi gelen bir borç ya da alacak ödenemiyorsa bölünemez. Ekran bunu her satıştan sonra yeniden hesaplar.
- **`FinishPortSales`.** Masraf, vadesi gelen borç ve yaralı alacakları aynı sırayla ödenir. İhtiyat ayrılmaz, bölüşme açılmaz, kalan para kasada durur. Bölünemeyen hesap açık kalır ve bir sonraki limanda sürer.
- **Garantili sahne** `PoliticsPhase` içinde oynanır, bitince liman kaldığı yerden sürer.

**Rooke'un fiyatı.** Susma kuralı (`economy.json` `concealment`) üç yerde sınanır: liman varışında satıştan önce, her mürettebat sahnesinden sonra ve hesap kapatılırken. İlk bozulduğunda `ConcealmentPriceNamed` yazılır ve oyun `ConcealmentPricePending` durumunda bekler. `AnswerConcealmentPrice` `pay` ya da `refuse` kabul eder. `refuse` hiçbir şeyi değiştirmez. Süre dolana kadar aynı komut `pay` cevabıyla `PortAccountPending`, `PortActionPending`, `BeginWatchPending` ve `QuietCommandPending` durumlarında da açıktır; kaptanın kendi hesap ekranındaki düğme budur. Vardiya ve kaptan işi harcamaz. Süre dolduğunda kural hâlâ bozuksa `fact.concealment_exposed` yazılır.

**Savaştan sonra sıra.** Savaş kapanınca oyun aynı vardiyada şu adımlardan geçer. Olmayan adım atlanır, vardiya harcanmaz.

1. Kayıplar ve olgular yazılır. Tam savaşta Tayfa kaybı `politics.json` `named_crew_state.hit` eşiğine ulaştıysa beş kişiden biri vurulur: `NamedCrewStateChanged`. Zar yoktur, komut da yoktur.
2. `AftermathPending`: kaptan `voyage.json` `aftermath_orders` içindeki üç emirden birini verir. Vurulan kişinin metni aynı ekranın başındadır. Yaralı alacakları bu emirden sonra açılır; ekran açılmadıysa hemen açılır.
3. `PrizeDispositionPending`: gemi alındıysa `economy.json` `prize_disposition` içindeki dört karardan biri seçilir.
4. `CardOfferPending`: kart teklifi.

İkinci adım kısa kovalamacadan sonra gelmez; kovalamaca tam savaşa döndüyse gelir. Üçüncü adım ikisinde de gelir. Ganimetle giden tayfa savaş kurulurken düşülür: savaşın Tayfası, `ship.crew` eksi öbür gemilerdeki tayfadır; savaş bitince bu sayı geri eklenir.

**Mürettebatın Madde teklifi komut değildir.** Limanda bölüşme, garantili mürettebat sahnesi ve Rooke'un denetimi bittikten sonra, kaptan işleri açılmadan önce, sistem Maddeler sözleşmesi 5.3'teki koşula bir kez bakar. Koşul tutuyorsa `ArticleProposed` yazar ve oyun `ArticlePositionPending` durumunda bekler. Bu teklifte `TakeArticlePosition` yalnızca `support` ve `oppose` kabul eder; `withdraw` yalnızca kaptanın kendi teklifinde geçerlidir. Cevap verilmeden `PortActionPending` açılmaz.

Mürettebatın teklifi, kaydı bozuk ya da eski olduğu için oylanamıyorsa (sözleşme 5.1) `TakeArticlePosition` reddedilmez, kabul edilir. Oylama yapılmaz, kaptanın sözü yazılmaz ve bedeli ödenmez; tek olay `ArticleProposalWithdrawn` olur (`reason` değeri `ballot_refused`). Teklif kapanır, `PortActionPending` açılır. Olağan oyunda bu görülmez.

Gözlem vardiyası (`SystemicObservation`) karar istemez; `BeginWatch` içinde çözülür ve oyun yeniden `BeginWatchPending` durumuna gelir. Arayüz gözlemi olaylardan gösterir.

**Tip kuralları.**

- Kimlikler `StableId` tipidir: küçük harf, rakam, alt çizgi, nokta. Karşılaştırma her zaman ordinal'dir.
- Sözlük benzeri alanlar `StableMap<T>` kullanır. `ImmutableSortedDictionary` doğrudan kullanılmaz; varsayılan sıralaması bilgisayarın diline bağlıdır.
- Para ve gövde gibi sayılar `int` veya `long`'dur, toplama denetimlidir (`checked`). Sınıra takılan değer sessizce taşmaz.
- İki durumun eşitliği C# kayıt eşitliğiyle değil, kanonik özetle karşılaştırılır. Dizi alanları kayıt eşitliğinde yanıltır.
- Ekranda görünen metin durumda tutulmaz; yalnızca kimlik ve parametre tutulur. Tek istisna oyuncunun yazdığı kaptan adıdır: en çok 24 karakter, App tarafından NFC biçimine çevrilmiş.

**Sonuç.** Yeni evre eklemek pahalıdır, çünkü derleyici bütün `switch` ifadelerini sorar. Bu istenen davranıştır.

**Nasıl doğrulanır.** Test, her `GamePhase` ve karar tipi için en az bir geçerli komut üretir. `InvariantChecker` her kabulden sonra sınırları, defteri, kart bölgelerini ve evre-karar uyumunu denetler; testlerde ve CLI'da hep açıktır.

## TK-04. Komut, sonuç ve olay sözleşmesi

**Karar.** Tek giriş kapısı vardır ve saf bir fonksiyondur:

```csharp
public static CommandResult Handle(GameState state, CommandEnvelope envelope, CompiledContent content);

public sealed record CommandEnvelope(long ExpectedRevision, GameCommand Command);
// CommandId = $"{RunId}:{ExpectedRevision}"  (rastgele değil, saatten bağımsız)

public abstract record CommandResult { private protected CommandResult() { } }
public sealed record Accepted(GameState Next, ImmutableArray<EventRecord> Events) : CommandResult;
public sealed record Rejected(string ReasonCode, StableMap<string> Parameters) : CommandResult;

public sealed record EventRecord(
    long Sequence, long Revision, string CommandId, long? CausationSequence,
    string CorrelationId,       // "voyage_3.watch_2.contact"
    EventVisibility Visibility, // public | witnesses_only | private | record_only
    int SchemaVersion, GameEvent Payload);
```

Kurallar:

1. **Ret hiçbir şeyi değiştirmez.** Durum, revizyon, olay sırası ve rastgele sayı aynı kalır. Ret istisna (exception) değildir; kodlu bir cevaptır.
2. **Kabul revizyonu tam bir artırır.** Çok adımlı iş (örneğin 13 adımlı savaş turu) tek kabuldür ve bir sonraki bekleyen karara kadar gider.
3. **Olay gerçekleşeni yazar.** İstenen −5, uygulanan −3 ise olayda ikisi de vardır ama `actual_delta` −3'tür.
4. Rastgelelik yalnızca kabul edilen geçişin içinde tüketilir.
5. Yanlış `ExpectedRevision`, `COMMAND_STALE_REVISION` ile reddedilir. Çift tıklama iki kez uygulanmaz.
6. `LegalCommands.Enumerate(state, content)` o anda geçerli bütün komutları listeler. Arayüzün açık düğmeleri, botlar ve "kilitlenme yok" testi aynı listeyi kullanır.
7. Çekirdekte beklenmeyen istisna bir hatadır: App eski durumu korur, çökme klasörü yazar, oyuncuyu son kayda döndürür.
8. Turu yarıda bırakmak oyun komutu değildir ve üçüncü kayıp sayılmaz. App turu "bırakıldı" diye arşivler.

### Komutların tam listesi

Kaynak: **24** = `game-flow-spec.md` Bölüm 24. **K** = savaş kural kitabı 7.2. **A** = akış belgesinin anlattığı ama komut vermediği adım. **O** = omurgadaki yeni karar. `LowerDifficulty` tur bitene kadar her evrede geçerlidir; diğerleri TK-03 tablosundaki kararlarda.

| Komut | Kaynak | Parametreler | Aşama |
|---|---|---|---|
| `StartRun` | 24 | `seed`, `difficulty_id`, `oath_order`, `ironman`, `background_id`, `unlocked_ids[]` | M2 |
| `LowerDifficulty` | `difficulty.json` | yok (yalnızca `calm`; sonraki liman uğrağında etkir) | M2 |
| `ChooseCaptainDetail` | 24 | `detail_id`, `value_id` veya `name` | M2 |
| `ChooseOriginOption` | 24 | `event_instance_id`, `option_id` | M2 |
| `AdoptStartingArticles` | 24 | `definition_ids[5]` | M2 |
| `FinishPortSales` | [denetim R6-M1](../playtests/m0-week-3-articles-audit.md) | yok | M2 |
| `CommitFinalVoyage` | 24 | `exit_plan_id`, `route_id` | M2 |
| `RepairShip` | 24 | `target` (`hull`, `rigging`), `points` | M2 |
| `BuySupply` | 24 | `kind` (`provisions`, `powder`), `units` | M2 |
| `SellCargo` | 24 | `lot_id` (yük, ekipman, değerli eşya veya ganimet gemisi) | M2 |
| `InstallEquipment` | 24 | `equipment_id`, `source` (`stock`, `purchase`) — alım ve takma tek işlemdir | M2 |
| `RecruitCrew` | 24 | `count` | M2 |
| `TreatInjury` | 24 | `grade`, `count` | M2 |
| `GatherIntelligence` | 24 | yok (liman tanıdıklarıyla görüşme de budur) | M2 |
| `ProposeArticle` | 24 | `change_kind` (`amendment`, `replacement`), `definition_id`, `replaced_article_instance_id?` (yerine geçeceği yürürlükteki Madde; yalnızca `replacement` ile ve orada zorunlu, `amendment` ile yazılmaz) | M2 |
| `TakeArticlePosition` | A §15 | `position` (`support`, `oppose`, `withdraw`; mürettebatın teklifinde `withdraw` yok) | M2 |
| `ChooseObjective` | 24 | `objective_id` | M2 |
| `ChooseRoute` | 24 | `route_id`, `variant`, `destination_id` | M2 |
| `DepartPort` | 24 | `lie_low` (doğru/yanlış) | M2 |
| `ChooseDivisionStance` | O 6.3 | `stance_id`, `outfitting_percent`, `beneficiary_id?` | M2 |
| `AnswerConcealmentPrice` | O 6.3 | `answer` (`pay`, `refuse`), `payer?` (`personal_share`, `hoard`; yalnızca `pay` ile ve orada zorunlu) | M2 |
| `UsePortService` | A §7.2, O 8 | `port_action_id`, `payer` (`company`, `captain`), `target_id?` | M2 |
| `TakeLoan` | A §7.3 | `amount` | M2 |
| `PayDebt` | A §7.1 | `obligation_id`, `amount` | M2 |
| `ChooseCardOffer` | A §12.5 | `offer_id`, `card_id` veya `decline` | M2 |
| `ServiceCombatDeck` | A §12.5 | `action` (`upgrade`, `remove`), `card_instance_id` — talim puanı harcar | M2 |
| `ReplaceFlagship` | A §7.2 | `prize_lot_id` | M4 |
| `ChooseRecoveryOption` | O 8 | `recovery_id`, `option_id` | M2 |
| `BeginWatch` | 24 | yok | M2 |
| `EndWatch` | A §9.3 | yok | M2 |
| `ChooseEventOption` | 24 | `event_instance_id`, `option_id` | M2 |
| `UseCaptainCommand` | 24 | `command_id`, `target_id?` | M2 |
| `ChangeCourse` | 24 | `command_id` (`command.press_on`, `command.change_heading`), `remove_tag?` | M2 |
| `InitiateCrewConversation` | 24 | `crew_id` | M2 |
| `ChooseContactOrder` | A §11 | `order` (`avoid`, `shadow`, `signal`, `pursue`, `engage`, `buy_off`), `payer?` (`company`, `captain`; yalnızca `buy_off` ile ve orada zorunlu) | M2 |
| `PlayCombatCard` | 24 | `instance_id`, `queue_index` | M2 |
| `WithdrawCombatCard` | K | `instance_id` | M2 |
| `ReorderCombatQueue` | K | `ordered_instance_ids[]` | M2 |
| `AttemptEscape` | 24 | `source_id` | M2 |
| `OfferOrDemandSurrender` | 24 | `mode`, `offer_id?`, `terms?`, `fallback?` | M2 |
| `ConcedeBattle` | 24 | yok | M2 |
| `CommitCombatTurn` | 24 | yok | M2 |
| `ChooseAftermathOption` | A §13 | `option_id` (`aftermath.tend_wounded`, `aftermath.stop_leaks`, `aftermath.clear_and_reload`) | M2 |
| `ChoosePrizeDisposition` | 24 | `disposition` (`strip`, `keep`, `release`, `scuttle`) | M2 |
| `ChooseDialogueOption` | 24 | `scene_instance_id`, `option_id` | M2 |
| `RespondToPetition` | 24 | `grievance_id`, `resolution_id` | M2 |
| `MakePromise` | 24 | `promise_id`, `beneficiary_id` | M2 |
| `RespondToChallenge` | 24 | `last_action_id`, `target_id?` | M2 |
| `CallCompanyVote` | 24 | yok (son hamleler bitti, oy verilsin) | M2 |

**Aynı iş iki kapıdan yapılmaz.** `prototypes/foundation/voyage.json` içindeki liman işleri ve sessiz vardiya buyrukları şu komutlara bağlanır; başka komutla denenirse `OPTION_NOT_AVAILABLE` döner.

| İçerikteki iş | Komut |
|---|---|
| `port_action.sell` | `SellCargo` |
| `port_action.divide` | `ChooseDivisionStance` |
| `port_action.repair`, `buy_stores`, `recruit`, `treat_wounded` | `RepairShip`, `BuySupply`, `RecruitCrew`, `TreatInjury` |
| `port_action.spend_training` | `ServiceCombatDeck` |
| `port_action.intelligence`, `propose_article` | `GatherIntelligence`, `ProposeArticle` |
| `port_action.meet_officer`, `command.send_for_officer` | `InitiateCrewConversation` |
| `port_action.armourer`, `careen`, `shore_drill`, `shore_leave`, `bribe_official`, `silence_witness`, `seek_pardon`, `stay_a_day` | `UsePortService` |
| `command.end_watch` | `EndWatch` |
| `command.press_on`, `command.change_heading` | `ChangeCourse` |
| Diğer bütün `command.*` | `UseCaptainCommand` |

**Rüşveti kim öder.** `UsePortService` ve `ChooseContactOrder` içindeki `payer`, bedelin tamamının ortak kasadan mı (`company`) yoksa Kaptanın Payından mı (`captain`) çıkacağını yazar. Kasadan ödenen rüşvet `fact.bribe_from_chest` olgusunu üretir; kaptanın kendi parasıyla ödediği rüşvet hiçbir olgu üretmez. Kaynakların kapalı listesi Maddeler sözleşmesi 8.1'dedir. `buy_off` komutunda `payer` yoksa ya da başka bir emirde yazılmışsa komut `VALUE_OUT_OF_RANGE` ile reddedilir.

**Ganimet kararı.** Dört değerin ne yaptığı `economy.json` `prize_disposition` içindedir, anlatımı `04` Bölüm 2.7'dedir.

| `disposition` | Yük | Tekne | Çekme gideri | Giden tayfa | Yazdığı | Ne zaman kapalı |
|---|---|---|---|---|---|---|
| `keep` | sığdığı kadar | bizde | var | `prize_crew_hands` | — | Gemide 16'dan az kişi kalacaksa |
| `strip` | sığdığı kadar | bırakılır | yok | yok | `loose_witness` Baskı kaynağı (yumuşak hedefte yok) | Ambara tek birim sığmıyorsa |
| `scuttle` | sığdığı kadar | yakılır | yok | yok | `fact.prize_burned` | Ambara tek birim sığmıyorsa |
| `release` | bırakılır | bırakılır | yok | yok | `fact.captives_released`, `prize_released` Baskı düşüşü | Hiçbir zaman |

Kabulün olayları: `PrizeDisposed`, defter kaydı, varsa `PressureChanged` ve `FactEmitted`. Kapalı karar `OPTION_NOT_AVAILABLE` ile, nedeniyle reddedilir.

**Madde için ayrı komut yoktur.** Maddeler kendiliğinden çalışır: engel seçeneği kapatır, ihlali sistem yazar. Eski `InvokeArticle` komutu kaldırıldı, çünkü hiçbir Madde oyuncunun çağıracağı bir iş tanımlamaz.

**Bölüşme sırası.** Oyuncu `PortAccountPending` durumunda istediği yükleri satar; hesap bu sırada açıktır ve masraf, borç, pay henüz işlenmemiştir. `ChooseDivisionStance` ile tutumunu seçince defterin kalan bütün adımları (masraf, borç, tazminat, ihtiyat, pay) tek kabulde yürür. "Sakla" tutumu bu yüzden masraflardan önce kaydedilir. Bölünebilir bir hesap açıkken limandan kalkılamaz. Havuz, hesabın kendi görüntüsündeki toplam paydan azsa bölüşme açılmaz, para kasada kalır ve kalkış serbesttir. Havuzu toplam payın altına düşüren tutum ya da donatım yüzdesi, bölünebilir hesapta da nedeniyle birlikte kapalıdır.

**Rooke'a kim öder.** `AnswerConcealmentPrice` içindeki `payer`, bedelin tamamının Kaptanın Payından mı (`personal_share`) yoksa saklanan keseden mi (`hoard`) çıkacağını yazar. Seçilen kaynak bedeli karşılamıyorsa komut `INSUFFICIENT_SHARE` ile, turdaki ödeme hakkı bittiyse `SERVICE_LIMIT_REACHED` ile reddedilir. Kabulün olayları sırayla: `ConcealmentPriceAnswered`, ödendiyse `LedgerTransactionPosted` (`fees_and_debts` × `personal_spend`), pay azaldıysa `CaptainsShareChanged`, Rooke için `RelationshipChanged` (+1).

**Turun başlaması.** `StartRun` önceki bir durum istemez. `GameEngine.Start(StartRun, content)` revizyonu 0 olan ilk durumu üretir; diğer bütün komutlar `Handle` üzerinden geçer.

### Olayların tam listesi

Savaş, Madde ve meydan okuma olaylarının adları donmuş M0 örneklerinden gelir; böylece eski örnekler birebir karşılaştırılabilir. Bölüm 25'teki üç savaş adı bunlara eşlenir: `CardPlayed` = `CardMoved` (`from: queue`), `ShipSunk` = `SunkLatched`, `ShipSurrendered` = `OutcomeSelected` (`player_surrender` veya `enemy_surrender`). Bölüm 25'teki diğer adlar aynen kalır.

| Aile | Olaylar |
|---|---|
| Tur | `RunStarted`, `DifficultyLowered`, `CaptainDetailChosen`, `OriginResolved`, `FinalVoyageCommitted`, `RunEnded` |
| Dünya | `TimeAdvanced`, `PressureChanged`, `PressureStageChanged`, `PortAccessChanged`, `StandingChanged` |
| Sefer | `VoyagePlanned`, `DepartedPort`, `WatchStarted`, `WatchOutcomeSelected`, `EventDrawn`, `OptionChosen`, `CaptainCommandUsed`, `ObservationReported`, `ContactSighted`, `ContactOrderChosen`, `ContactEnded`, `RouteProgressed`, `WatchCompleted`, `ArrivedAtPort` |
| Gemi | `HullChanged`, `RiggingChanged`, `CrewCountChanged`, `ReadinessChanged`, `PowderChanged`, `SupplyConsumed`, `SupplyBought`, `EquipmentInstalled`, `EquipmentRemoved`, `InjuryRecorded`, `InjuryTreated`, `CrewRecruited`, `FlagshipReplaced`, `AftermathOrderGiven` |
| Deste | `CardOffered`, `CardAdded`, `CardRemoved`, `CardUpgraded`, `TrainingChanged` |
| Savaş | `CombatStarted`, `EnemyIntentRevealed`, `SystemConditionApplied`, `CombatConditionApplied`, `CombatConditionEnded`, `ResourceSet`, `CardDrawn`, `CardsReshuffled`, `CardQueued`, `CardWithdrawn`, `QueueReordered`, `CommitAccepted`, `DamageApplied`, `ValueChanged`, `PositionChanged`, `RangeChanged`, `CardMoved`, `CombatCardSuppressedBySinking`, `PreventionPoolCreated`, `PreventionPoolConsumed`, `PreventionPoolExpired`, `EnemyIntentFallbackResolved`, `EnemyIntentSuppressed`, `SystemOrderPlanned`, `SystemOrderCommitted`, `SurrenderOfferCreated`, `SurrenderOfferExpired`, `SurrenderOfferRejected`, `ControlChanged`, `DispositionChanged`, `ShipDispositionChanged`, `InventoryTransferred`, `CompanyDebtChanged`, `FactEmitted`, `SunkLatched`, `OutcomeSelected`, `TurnAdvanced`, `CombatClosed` |
| Ekonomi | `PrizeSecured`, `PrizeDisposed`, `CargoSold`, `LedgerTransactionPosted`, `DivisionStanceChosen`, `AccountDivided`, `PortSalesFinished`, `ConcealmentPriceNamed`, `ConcealmentPriceAnswered`, `CaptainsShareChanged`, `LoanTaken`, `DebtPaid`, `ServicePurchased` |
| Maddeler | `ArticleSetFounded`, `ArticleProposed`, `ArticleProposalWithdrawn`, `ArticleBallotResolved`, `ArticleInstanceAdopted`, `ArticleSetChanged`, `ArticleViolationRecorded` |
| Mürettebat | `NamedCrewStateChanged` (`crew_id`, `from`, `to`, `returns_at_watch?`), `FactObserved`, `BeliefChanged`, `PillarChanged`, `RelationshipChanged`, `CohortDrifted`, `GrievanceAdded`, `GrievanceStageChanged`, `PromiseMade`, `PromiseResolved`, `PetitionRaised`, `CrewPoliticsScheduled`, `DialogueStarted`, `DialogueOptionChosen`, `ChallengeWarned`, `ChallengeActivated`, `ChallengeStoodDown`, `ChallengeDeferredForCombat`, `ChallengeResumed`, `ChallengeElectorateLocked`, `ChallengeResolved`, `LastActionUsed`, `VoteResolved` |
| İçerik | `ContentScheduled`, `EventChainStarted`, `EventChainAdvanced`, `EventChainEnded`, `EventCooldownApplied`, `FlagChanged` |
| Toparlanma | `RecoveryOpened`, `RecoveryResolved` |

Makine okur hâli `contracts/` altındaki üç dosyadır (paket M1-03). Kod ile bu dosyalar ayrılırsa test kalır.

### Ret kodları

Büyük harf ve alt çizgi. Savaşta kural kitabının, Maddelerde sözleşmenin kodları aynen kullanılır. Ortak kodlar: `COMMAND_WRONG_PHASE`, `COMMAND_STALE_REVISION`, `COMMAND_UNKNOWN_ID`, `OPTION_NOT_AVAILABLE`, `VALUE_OUT_OF_RANGE`, `INSUFFICIENT_CASH`, `INSUFFICIENT_SHARE`, `INSUFFICIENT_SUPPLY`, `CAPACITY_EXCEEDED`, `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `DEPARTURE_REQUIREMENT_MISSING`, `POLITICS_PENDING`, `RUN_ENDED`. Her kodun Türkçe ve İngilizce oyuncu metni vardır; metinsiz kod derlenmez.

**Sonuç.** Arayüz, bot, test ve tekrar aynı kapıdan girer; gizli yol yoktur.

**Nasıl doğrulanır.** Özellik testleri rastgele geçerli ve geçersiz komut dizileri üretir: ret sonrası kanonik özet aynı kalır, kabul sonrası revizyon tam bir artar.

## TK-05. Rastgele sayılar

**Karar.** Algoritma PCG32'dir (XSH-RR, 64 bit durum). Kodu bizim deponuzda durur; `System.Random` kullanılmaz, çünkü .NET sürümleri arasında aynı diziyi vermeyi garanti etmez. Sürüm adı: `pcg32-v1`.

```csharp
public readonly record struct Pcg32(ulong State, ulong Inc, long Draws)
{
    const ulong Mul = 6364136223846793005UL;
    public (uint Value, Pcg32 Next) NextUInt32()
    {
        uint x = (uint)(((State >> 18) ^ State) >> 27);
        int r = (int)(State >> 59);
        uint value = (x >> r) | (x << ((-r) & 31));
        return (value, new Pcg32(unchecked(State * Mul + Inc), Inc, Draws + 1));
    }
}
```

**Türetme.** Her akış tohumdan bağımsız kurulur:

```text
metin    = "tcs-rng-v1|" + tohum (16 haneli küçük harf hex) + "|" + akış adı + "|" + kapsam
özet     = SHA-256(metin, ASCII)
initstate = özetin ilk 8 baytı (big-endian);  initseq = sonraki 8 baytı (big-endian)
kurulum  = PCG'nin resmî pcg32_srandom adımları; kurulumdaki iki çekim sayaca yazılmaz
```

| Akış | Kapsam | Ne için kullanılır |
|---|---|---|
| `world` | 0 | Rota önerileri, hava, liman talebi, istihbarat aralıkları |
| `event_selection` | 0 | Vardiya torbası, olay ve temas seçimi, katılımcı bağlama |
| `combat` | turdaki savaş sırası (1, 2, 3…) | Kuruluş karıştırması, yeniden karıştırma, izinli niyet varyantı |
| `crew` | 0 | Mürettebat sahnesi seçimi, kararsız oyların payı. Beş kişiden kimin vurulduğu zarla seçilmez (`politics.json` `named_crew_state`) |
| `loot` | 0 | Ganimet değeri, kart teklifleri |

Savaş akışı her savaşta yeniden kurulur; ilk savaşın uzun sürmesi ikinci savaşın karıştırmasını değiştirmez. Görsel süs (`cosmetic`) çekirdeğin dışındadır, Godot'nun kendi rastgeleliğini kullanır ve durumda yer almaz.

**Kullanım kuralları.**

- `Bounded(n)`: resmî reddetme yöntemi. `eşik = (2^32 − n) mod n`; eşikten küçük çekim atılır, sonra `mod n`. `n = 1` de bir çekim tüketir.
- Karıştırma: sondan başa Fisher–Yates; `i = n−1 … 1`, `j = Bounded(i+1)`, yer değiştir.
- Ağırlıklı seçim: adaylar kimliğe göre sıralanır, tam sayı ağırlıklar toplanır, tek `Bounded(toplam)` çekilir. Sıfır ağırlıklı aday listeye girmez.
- Yüzde: `Bounded(100) < p`.
- Oy payı: `Bounded(3) − 1`; kararsız oylar oy kimliği sırasıyla çekilir.
- Her kullanım, olay kaydında akış adını ve önceki/sonraki çekim sayısını yazar.
- Beraberlik hiçbir zaman zarla bozulmaz; kimlik sırası karar verir.

**Sınama değerleri.** Bu değerler Python'da hesaplandı. Algoritmanın kendisi PCG'nin yayımladığı başvuru çıktısıyla (`check-pcg32.out`, beş turun tamamı) birebir eşleşti.

| Girdi | Beklenen |
|---|---|
| `initstate=42, initseq=54`, ilk altı çekim | `a15c02b7 7b47f409 ba1d3330 83d2f293 bfa4784b cbed606e` |
| Aynı kurulum, `Bounded(2147483649)` dört kez | `559678134 974992175 64156306 1067743306` (toplam 5 çekim) |
| tohum 1716, `world`, 0 | durum `b13788d2e90a888d`, artış `61f0b051337b93ad`, ilk çekim `d24f849b` |
| tohum 1716, `event_selection`, 0 | durum `2421b7a5808b5d90`, artış `b1f7237cae51ed9b`, ilk çekim `d8437d5b` |
| tohum 1716, `combat`, 1 | durum `7ef613c33a7b0e0b`, artış `ffd1a2ac245a10ab`, ilk çekim `1fafbd83` |
| tohum 1716, `combat`, 2 | durum `9843ce2692d5c529`, artış `5ab15c48180c13f7`, ilk çekim `a0d9810f` |
| tohum 1716, `crew`, 0 | durum `a3c77f6c80ce22ff`, artış `28db4a95dd171505`, ilk çekim `af3ab78e` |
| tohum 1716, `loot`, 0 | durum `459a24cc7874ce00`, artış `96b141309235ba43`, ilk çekim `5eb346b5` |
| `combat` 1 ile 0–12 karıştırma | `1 0 3 2 4 12 5 7 10 8 11 6 9`, 12 çekim |
| `crew` 0 ile sekiz oy payı | `−1 1 −1 0 0 −1 −1 −1` |

**Sınama değeri politikası.** Değerler `tests/golden/rng/` altında JSON olarak durur ve yalnızca Python başvuru betiğiyle üretilir. C# testi onları okur, üretmez. Algoritma değişecekse `pcg32-v2` adıyla yanına eklenir; eski kayıtlar eskisini kullanmaya devam eder.

**Sonuç.** İçeriğe olay eklemek seçimleri değiştirir ama savaş karıştırmasını değiştirmez.

**Nasıl doğrulanır.** M1-08'in testleri ve üç işletim sisteminde aynı sonuç.

## TK-06. Kanonik yazım ve özet

**Karar.** Durum tek bir biçimde yazılır:

- JSON, UTF-8, boşluksuz. Anahtarlar ASCII `snake_case`, kod noktası sırasıyla.
- Yalnızca nesne, dizi, metin, `true/false`, `null` ve işaretli 64 bit tam sayı. Ondalık sayı yoktur.
- Her alan her zaman yazılır; boş alan `null` olur. Eksik alan hatadır.
- İşaretsiz 64 bit değerler (rastgele sayı durumu) 16 haneli küçük harf hex metindir.
- ASCII dışı karakterler ve `0x7f` `\uxxxx` (küçük harf) olur; `\" \\ \n \r \t \b \f` kısa yazılır; `/` kaçırılmaz.
- Kümeler kimlik sırasıyla dizidir. Deste, el, kuyruk ve ıskarta kendi sırasını korur.
- Çok biçimli kayıtlarda tür alanı `kind`'dır ve bu ad başka alana verilmez. İçerikteki etkilerde tür alanı `op`'tur.

Bu tanım, Python'un şu çağrısıyla bayt bayt aynıdır; iki dil birbirini denetler:

```python
json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
```

Durum bellekte önce `JsonSerializer.SerializeToNode` ile bir ağaca çevrilir, sonra bizim küçük `CanonicalJsonWriter` sınıfımız bu ağacı yazar. `System.Text.Json`'ın doğrudan metin çıktısı özet için kullanılmaz, çünkü kaçış kuralları bu tanımla aynı değildir. Yazıcı Core'dadır ve tektir.

**Özet zinciri.**

```text
durum_özeti = SHA-256(kanonik durum)
zincir[0]   = SHA-256("tcs-chain-v1|" + durum_özeti[0])
zincir[r]   = SHA-256("tcs-chain-v1|" + zincir[r−1] + "|" + komut_özeti + "|" + olaylar_özeti + "|" + durum_özeti[r])
```

Bütün özetler küçük harf hex metindir. Zincir durumun içinde tutulmaz, tekrar dosyasındadır.

| Girdi | SHA-256 |
|---|---|
| `{}` | `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a` |
| `{"B":true,"a":-2,"a_1":null,"b":1}` | `2386b398d42ae70139d540d1dda5f8dc91c838710ad568e458a1cc512e20d5f3` |
| `{"max":9223372036854775807,"min":-9223372036854775808}` | `161a1dcda7bae00f28f0ba32675f218fd4977065d2aa0439cf451c6d066dbbfb` |
| `{"list":[3,1,2],"name":"K\u00e2\u011f\u0131thane \"Kaptan\"\n"}` | `3db85e3a26a78d9b64f84f8e9a0bfb4ce7994585ea07aee91ebe2e689f19e021` |
| Zincir: `{"revision":0}` → `{"revision":1}`, komut `{"kind":"BeginWatch"}`, olaylar `[]` | `zincir[1] = c58356a811f2bc200a02735d2a6bc70672bca86e0f376cc32c70e0edd5b947aa` |

**Sonuç.** Kayıt dosyası okunabilir metindir. Şifreleme ve hile koruması yoktur; tek oyunculu oyunda gerekmez. Sağlama toplamı bozulmayı yakalar, kasıtlı değişikliği engellemeyi amaçlamaz.

**Nasıl doğrulanır.** C# yazıcısı ile Python aynı rastgele 1.000 belgeyi yazar ve özetler karşılaştırılır. CI, Windows x64, Linux x64 ve macOS arm64'te aynı turun zincirini karşılaştırır.

## TK-07. İçerik derleyici

**Karar.** `CaptainsShare.Content`, yazarların dosyalarını okur ve tek bir değişmez `CompiledContent` üretir. Oyun ham dosya okumaz, betik çalıştırmaz.

| Girdi | İçerik |
|---|---|
| `prototypes/foundation/run.json`, `voyage.json`, `economy.json`, `politics.json`, `pressure.json`, `recovery.json` | Sistem sayıları, vardiya ve liman kuralları, toparlanma çıkışları |
| `prototypes/foundation/difficulty.json`, `progression.json`, `accessibility.json` | Zorluk ve görünürlük tablosu, deste ve ekipman ilerlemesi, geçmişler, ayarlar |
| `prototypes/foundation/combat/cards.json`, `enemies.json`, `conditions.json` | Kartlar ve desteler, düşmanlar, sistem koşulları ve kovalamaca |
| `prototypes/foundation/content/ports.json`, `characters.json`, `origin.json` | Bölgeler, limanlar, dört çıkış ve üç son; beş kişi, Harrow, kaptan, yaylar ve çarpışmalar; köken kararları |
| `prototypes/foundation/content/events_*.json`, `chains_*.json`, `contacts_*.json` | Olaylar, zincirler, deniz temasları |
| `prototypes/foundation/content/scenes_*.json` | Mürettebat sahneleri: yaylar, çarpışmalar ve son sefer, sıradan sahneler |
| `prototypes/foundation/content/recovery_scenes_*.json`, `observations_*.json`, `epilogues_*.json` | Toparlanma sahneleri, gözlemler, kapanışlar |
| `prototypes/foundation/content/system_texts.json` | Sistem ekranlarında konuşulan satırlar: dilekçe, meydan okuma, oylama, bölüşme, baskı, öğretici. Oyun durumunu değiştirmez |
| `prototypes/foundation/content/names.json` | Ad hâlleri tablosu. Bugün yoktur; TK-08'deki tabloyla M1-20'de açılır |
| `prototypes/articles/article-*.json`, `conflict-matrix.json` | Maddeler |
| `prototypes/economy/ledger-rules.json` | Defterin hesapları ve yasal kayıt tablosu (ekonomi dosyası bunu genişletir) |

Yıldızlı satırlarda dosyanın adı değil, içindeki liste adı (`events`, `chains`, `crew_scenes`…) türü belirler. Yeni bir `events_….json` dosyası koda dokunmadan eklenir. Alanların tam listesi `prototypes/foundation/content/SCHEMA.md` içindedir. Ekipman ve kaptan geçmişleri `progression.json` dosyasındadır, `content/` altında değildir.

**Metnin ikinci hâli.** Okuyucu katı olduğu için şu alanlar tiplerde açıkça tanımlanır; başka `…_if_…` alanı bilinmeyen alandır:

| Dosya | Alan | Tutan hâl |
|---|---|---|
| `characters.json`, yay sonucu | `text_if_tarrant_truth_out`, `text_if_page_41_told` | Aynı adlı bayrak `true` |
| `characters.json`, yay sonucu | `text_if_shaw_absent` | Kişi ölü veya ağır yaralı |
| `characters.json`, yay | `if_lost_if_cole_absent`, `if_lost_if_mercer_absent` | Aynı |
| `ports.json`, düşürülme sonu | `text_if_mercer_absent` | Aynı |
| `ports.json`, düşürülme sonu | `harrow_line` ve `harrow_line_rule` | `harrow_line` anahtarları bayraktır; dosyadaki sırayla ilk doğru olan okunur. `harrow_line_rule` insan içindir (`[DocOnly]`) |

`harrow_line` bu yüzden sıralı liste olarak okunur, `StableMap` olarak değil: kanonik sıralama anlamını bozar. Hâl, seçilen seçeneğin etkileri işlenmeden önce sınanır; ikisi birden tutuyorsa dosyada önce yazılan okunur. Yeni bir hâl gerekirse alanı bu tabloya ve `SCHEMA.md` 3.10'a aynı değişiklikte eklenir.

`prototypes/articles/fixtures/` altındaki kanıt dosyaları (bugün 001–015) içerik değildir, pakete girmez; yalnızca testler okur (TK-15).

Dosyalar yerinde kalır, kopyalanmaz. M4 başında `content/` klasörüne tek commit'le taşınır; taşıma öncesi ve sonrası paket özeti aynı olmalıdır.

**Aşamalar.** Her aşama bütün hatalarını toplar; hata varsa sonraki aşamaya geçilmez.

1. **Okuma.** `new JsonSerializerOptions(JsonSerializerOptions.Strict)`: bilinmeyen alan, yinelenen alan, eksik zorunlu alan ve yanlış büyük/küçük harf hatadır. Yorum ve sondaki virgül yasaktır.
2. **Tip.** Koşul ve etkiler kapalı sözlüktür. Sınıf başına bir `op`; tanınmayan `op` hatadır.
3. **Kimlik.** Tekrar, yanlış önek, silinmiş kimlik.
4. **Başvuru.** Var olmayan karakter, olay, kart, liman. Aynı sayı iki dosyada yazıldıysa (örneğin vardiya karışımı hem `run.json` hem `voyage.json` içinde) değerler eşit olmalıdır.
5. **Aralık.** Sütun −5…+5, önem 1…5, süre ≥ 1; koşulun tipi ile değerinin tipi.
6. **Karar.** Her olayda 2–5 seçenek ve en az bir koşulsuz seçenek. Bayrak ve kişi koşulları ne olursa olsun en az iki seçenek görünür kalır.
7. **Zincir.** Döngü, çıkmaz, ulaşılamayan halka.
8. **Toparlanma.** Her çöküş durumunun en az iki çıkışı.
9. **Metin.** TR ve EN dolu, yer tutucular aynı, dilbilgisi geçerli.
10. **Bütçe.** Taban altı hata değil, rapordur; M5 kapısında hataya çevrilir.
11. **Paket.** Kanonik JSON `content.pack.json` ve özeti.

**Üç ayrı kapalı sözlük vardır.** Aynı `op` adı bir sözlükten ötekine geçemez; her dosya kendi sözlüğüyle okunur.

| Sözlük | Nerede geçerli | Sahibi |
|---|---|---|
| Dünya etkileri (`resource`, `pillar`, `trust`…) | Olay, sahne, liman, toparlanma, rota | Omurga Bölüm 10 |
| Savaş etkileri (`damage`, `change_range`, `apply_condition`…) | Kart, düşman, savaş koşulu, teslim şartı | Kural kitabı Bölüm 6 ve `03-savas.md` |
| Donanım ve geçmiş etkileri (`maximum`, `linked_card`, `combat_start`, `chase_start`, `rule`) | Ekipman ve kaptan geçmişi | `progression.json` ve `05-sefer-olay-ilerleme.md` |

**Tanı biçimi.** Dosya, JSON işaretçisi, sabit kod:

```text
[CNT-REF-001] prototypes/foundation/content/events.json#/events/12/options/1/effects/0/who  bilinmeyen kimlik: crew.merccer
```

| Kod ailesi | Anlamı |
|---|---|
| `CNT-JSON-*` | Bozuk JSON, yinelenen veya bilinmeyen alan |
| `CNT-TYPE-*` | Yanlış tip, tanınmayan `op`, koşul veya işleç |
| `CNT-ID-*` | Kimlik biçimi, tekrar, silinmiş kimlik |
| `CNT-REF-*` | Var olmayan başvuru |
| `CNT-DUP-*` | İki dosyada farklı yazılmış aynı değer |
| `CNT-HANDLER-*` | Kodda karşılığı olmayan özel kural |
| `CNT-RANGE-*` | Aralık dışı sayı |
| `CNT-OPT-*` | Yetersiz veya hep kapalı seçenek |
| `CNT-CHAIN-*` | Döngü, çıkmaz, ulaşılamaz halka |
| `CNT-RECOV-*` | Çıkışı eksik çöküş durumu |
| `CNT-LOC-*` | Eksik dil, uyuşmayan yer tutucu |
| `CNT-BUDGET-*` | Taban veya hedef raporu |

**Açıklama alanları.** Veri dosyalarında insanlar için yazılmış alanlar var (`note`, `explained_in`, `mechanics` ve İngilizce kural cümleleri). Bunlar tipte `[DocOnly]` ile işaretlenir, pakete girmez, kod tarafından okunmaz. Açıklamayı düzeltmek paket özetini değiştirmez. `run.json` içindeki `simulation` ve `acceptance` ile `recovery.json` içindeki `proof` bölümleri de oyun içeriği değildir, pakete girmez. `combat/outcomes.json` savaş simülatörünün ürettiği özet tablodur; oyun onu okumaz, çünkü savaşı kendisi oynatır.

**Cümleyle yazılmış kurallar.** Bazı kayıtların etkisi kapalı sözlüğe sığmaz ve İngilizce cümleyle anlatılır (`system`, `system_requires`, geçmişlerdeki `op: rule`, bazı `limit` ve `rule` alanları). Kod cümleyi yorumlamaz. Böyle her kaydın kimliğine bağlı bir **özel işleyici** yazılır, testi aynı pakette eklenir. Derleyici, `system` alanı olup kodda işleyicisi bulunmayan kimlikte `CNT-HANDLER-001` verir. Böylece unutulmuş bir kural sessizce etkisiz kalamaz.

**Kurallar veri olarak.** Omurga 4.2 ve 4.3'teki koşullar (Hazırlık ≤ 3, Tayfa ≤ 24, hava kararması) kodda `if` değil, pakette `system_conditions` listesidir ve savaşın 2. adımında çözülür. Oy eşikleri ve pay aralığı da veridir. Böylece M0 örnekleri kendi eski paketleriyle, oyun yeni paketle, **aynı kodla** çalışır.

**Silinen ve adı değişen kimlikler.** `content/aliases` tablosu eski kimliği yenisine ya da "kaldırıldı" kaydına bağlar. Yayımlanmış bir kimlik hiçbir zaman başka bir şey için yeniden kullanılmaz.

**Sonuç.** Yazar, oyunu açmadan hatasını görür. Yeni bir `op` eklemek kod değişikliğidir ve ait olduğu sözlüğün belgesinin güncellenmesini gerektirir.

**Nasıl doğrulanır.** Her kod için en az bir bozuk örnek dosya vardır ve tam olarak o kodu üretir.

## TK-08. Metin ve diller

**Karar.**

- **Oyun metni** içerik dosyasında `{"tr","en"}` olarak yazılır. Derleyici her metne kimlikten türeyen bir anahtar verir: `event.sour_cask.option.ration.text`. Durum ve olaylar yalnızca anahtar ve parametre taşır.
- **Arayüz metni** (düğme, ayar, hata) `game/i18n/ui.en.po` ve `ui.tr.po` dosyalarındadır; Godot'nun kendi çeviri sistemi okur. Anahtarlar elle verilir. Godot'nun C# için şablon üretme aracı kullanılmaz; bu işin saatler sürdüğüne dair açık bir kayıt var (godot #125395). Eksik anahtarı CLI denetler.
- **Üçüncü diller** için `content loc export --lang de` PO dosyası üretir, `content loc import` geri alır. İçerik yazarı PO görmez.
- **Yer tutucular** kapalı bir küçük dildir. Kullanılabilecek adların tam listesi `SCHEMA.md` 3.2'dedir; aşağıdaki üç yazım o adların hepsi için aynıdır:

| Yazım | Anlamı |
|---|---|
| `{amount}` | Sayı veya metin |
| `{speaker:acc}` | Adın hâli: `nom acc dat loc abl gen`. Yalnızca Türkçe metinde yazılır |
| `{count\|coin\|coins}` | **Yalnızca sözcüğü** yazar: sayı 1 ise ilkini, değilse ikincisini. Yalnızca İngilizce metinde yazılır |

- Çoğul biçimi sayıyı yazmaz; sayı ayrıca `{count}` ile yazılır. İngilizce `{count} {count|coin|coins}` metni 1 için "1 coin", 3 için "3 coins", 0 için "0 coins" verir. Türkçe karşılığı `{count} sikke`dir, çünkü Türkçede sayıdan sonra ad tekil kalır. Çubuklu yazım `amount` ve `watches` gibi öbür sayı yer tutucularında da geçerlidir.
- İki dilin yer tutucuları karşılaştırılırken yalnızca ada bakılır: `{port:dat}` ile `{port}` aynıdır, `{count|coin|coins}` ile `{count}` aynıdır.

- Türkçe ek, yer tutucuya elle yapıştırılmaz ("`{speaker}'e`" hatadır). Ya hâl yer tutucunun içine yazılır (`{speaker:dat}`) ya da cümle ek istemeyecek biçimde kurulur. Sabit adların hâlleri `prototypes/foundation/content/names.json` dosyasında durur; dosya M1-20'de şu değerlerle açılır. Aynı tablo elle yazılmış cümleler için de kuraldır: derleyici, bu adların yanlış hâlini (`Shaw'ın`) `CNT-LOC` ile bildirir. Doğru hâlin üstüne başka ek binebilir (`Nassau'daki`).

| Ad | acc | dat | loc | abl | gen |
|---|---|---|---|---|---|
| Mercer | Mercer'ı | Mercer'a | Mercer'da | Mercer'dan | Mercer'ın |
| Shaw | Shaw'u | Shaw'a | Shaw'da | Shaw'dan | Shaw'un |
| Baptiste | Baptiste'i | Baptiste'e | Baptiste'te | Baptiste'ten | Baptiste'in |
| Cole | Cole'u | Cole'a | Cole'da | Cole'dan | Cole'un |
| Rooke | Rooke'u | Rooke'a | Rooke'ta | Rooke'tan | Rooke'un |
| Harrow | Harrow'u | Harrow'a | Harrow'da | Harrow'dan | Harrow'un |
| Good Intent | Good Intent'i | Good Intent'e | Good Intent'te | Good Intent'ten | Good Intent'in |
| Nassau | Nassau'yu | Nassau'ya | Nassau'da | Nassau'dan | Nassau'nun |
| Harbour Adası | Harbour Adası'nı | Harbour Adası'na | Harbour Adası'nda | Harbour Adası'ndan | Harbour Adası'nın |
| Port Royal | Port Royal'ı | Port Royal'a | Port Royal'da | Port Royal'dan | Port Royal'ın |
| Petit-Goâve | Petit-Goâve'i | Petit-Goâve'e | Petit-Goâve'de | Petit-Goâve'den | Petit-Goâve'in |
| Charles Town | Charles Town'ı | Charles Town'a | Charles Town'da | Charles Town'dan | Charles Town'ın |
| Tern Geçidi | Tern Geçidi'ni | Tern Geçidi'ne | Tern Geçidi'nde | Tern Geçidi'nden | Tern Geçidi'nin |
| Bahama Sığlıkları | Bahama Sığlıkları'nı | Bahama Sığlıkları'na | Bahama Sığlıkları'nda | Bahama Sığlıkları'ndan | Bahama Sığlıkları'nın |
| Rüzgârüstü Geçidi | Rüzgârüstü Geçidi'ni | Rüzgârüstü Geçidi'ne | Rüzgârüstü Geçidi'nde | Rüzgârüstü Geçidi'nden | Rüzgârüstü Geçidi'nin |
| Karolina Kıyısı | Karolina Kıyısı'nı | Karolina Kıyısı'na | Karolina Kıyısı'nda | Karolina Kıyısı'ndan | Karolina Kıyısı'nın |
| yaşlı bir güverteci | yaşlı bir güverteciyi | yaşlı bir güverteciye | yaşlı bir güvertecide | yaşlı bir güverteciden | yaşlı bir güvertecinin |
| topçulardan biri | topçulardan birini | topçulardan birine | topçulardan birinde | topçulardan birinden | topçulardan birinin |
| marangoz yamağı | marangoz yamağını | marangoz yamağına | marangoz yamağında | marangoz yamağından | marangoz yamağının |

- Son üç satır, bir kişinin yerine grubu geçtiğinde görünen adlardır (`voyage.json` `participant_names`).
- Tabloda satırı olmayan ad, hâl isteyen bir yer tutucuya bağlanamaz; derleyici `CNT-LOC` verir. Düşman gemilerinin adı tabloda yoktur: `{enemy}` hep yalın yazılır. Yeni bir kişi ya da yer adı eklenirse satırı da aynı değişiklikte eklenir.

- Kaptanın adı serbest metindir; Türkçe metin onu ek gerektirmeyecek biçimde kurar.
- Kesme işareti dosyada düz (`'`) ya da eğik (`’`) yazılabilir; pakette ikisi de `’` olur.
- Büyük harfe çevirme yalnızca App'te, dilin kültürüyle yapılır. `i` Türkçede `İ` olur.
- Sahte dil (`qps`) ilk arayüzden itibaren vardır: metni %40 uzatır, köşeli ayraç içine alır. Çevrilmemiş veya taşan metin hemen görünür.

**Sonuç.** Yazar iki dili yan yana yazar. İki metinden biri diğerinin çevirisi gibi okunuyorsa bu editör hatasıdır; derleyici bunu yakalayamaz.

**Nasıl doğrulanır.** `CNT-LOC-*` tanıları ve sahte dille alınmış ekran görüntüleri.

## TK-09. Kayıt, tekrar ve göç

**Dosyalar.** Godot'da `custom_user_dir_name = "TheCaptainsShare"`. Kök: Windows'ta `%APPDATA%\TheCaptainsShare`, macOS'ta `~/Library/Application Support/TheCaptainsShare`.

```text
profiles/<1-3>/profile.json         açılan seçenekler, istatistik        buluta gider
profiles/<1-3>/active/run.json      süren tur                            buluta gider
profiles/<1-3>/active/replay.json   süren turun komutları                buluta gider
profiles/<1-3>/active/rewind_<1-3>.json  geri dönüş noktaları (ayar açıksa)  buluta gider
profiles/<1-3>/archive/<sıra>.json  son 20 tur                           yerelde kalır
settings/settings.json              ekran, ses, tuş, erişilebilirlik     yerelde kalır
quarantine/  logs/  crash/          bozuk kayıt, günlük, çökme klasörü   yerelde kalır
```

**Kayıt zarfı.**

```csharp
public sealed record SaveEnvelope(
    int FormatVersion, string GameVersion, int RulesVersion, int ContentApiVersion,
    string ContentManifestHash, string RngAlgorithm, string RunId, long Revision,
    string SavedAtUtc, JsonObject Payload, string PayloadSha256);
```

Kurallar:

1. **Profil başına tek süren tur.** Üç profil vardır. Elle kayıt ve kayıt seçme ekranı yoktur; çıkıp dönmek serbesttir. Kuralların sahibi `difficulty.json` (`save`, `undo`, `rewind_assist`, `ironman`).
   - **Geri dönüş yardımı** varsayılan olarak kapalıdır. Açıksa App, bu sefere veya bu liman uğrağına ait son üç kayıt noktasını tutar. Geri dönmek komut değildir: App o durumu yükler, tekrar dosyasını o revizyonda keser ve arşive not düşer. Zar durumun parçası olduğu için aynı seçim yine aynı sonucu verir.
   - **Geri Dönüş Yok** (`ironman`) turunda geri dönüş ve zorluk düşürme kapalıdır.
   - **Limanda geri alma** çekirdekte yoktur. Alım, onarım ve ekipman ekranı bir taslak tutar; taslak kopya durumda denenir, komutlar oyuncu ekrandan çıkarken sırayla gönderilir.
2. **Ne zaman yazılır:** kabul edilen her komuttan sonra. Tek istisna savaş planlama komutlarıdır (`PlayCombatCard`, `WithdrawCombatCard`, `ReorderCombatQueue` ve sistem emirleri); bunlar rastgelelik tüketmez, tur işlenince yazılır. Vardiyanın sonucu görülür görülmez yazıldığı için, geri dönüş yardımı kapalıyken "bak, beğenmezsen çık" açığı yoktur.
3. **Nasıl yazılır:** geçici dosyaya yaz, diske boşalt, geri oku ve sağlama toplamını doğrula, eskiyi `.bak1`, ondan öncekini `.bak2` yap, yenisini yerine koy. Yazma arka planda yapılır; oyun beklemez.
4. **Okuma:** ana dosya bozuksa sırayla `.bak1` ve `.bak2` denenir. Hepsi bozuksa dosyalar `quarantine/` klasörüne taşınır ve oyuncuya söylenir. Hiçbir kayıt sessizce silinmez.
5. **Kayıt okurken** `AllowOutOfOrderMetadataProperties = true` gerekir, çünkü kanonik yazım tür alanını başa koymaz.

**Tekrar dosyası** bölümlerden oluşur. Her bölümde başlangıç durumu, kural sürümü, içerik özeti, komutlar ve her revizyonun zincir özeti vardır. `replay verify` ilk ayrılan revizyonu, komutu ve olay sırasını gösterir. `replay explain` bir değerin neden değiştiğini olaylardan okur.

**Göç.**

- `FormatVersion` göçleri saf ve sıralıdır: `N → N+1`. `JsonObject` üzerinde çalışır, C# tipine bağlı değildir. Doğrulanmadan eski dosyanın üstüne yazılmaz.
- Yayımlanan her biçimin örnek kaydı `tests/golden/saves/v<N>/` altında kalır.
- M3 test yapımına kadar kayıt uyumu sözü verilmez; o güne kadar biçim 1'dir ve eski kayıt reddedilir. M3 test yapımından sonra her değişiklik göç ister.
- **İçerik değişirse** süren tur yeni içerikle devam eder; şart, durumdaki bütün kimliklerin yeni pakette ya da takma ad tablosunda bulunmasıdır. Tekrar dosyasında yeni bölüm açılır. Şart sağlanmazsa kayıt "önceki sürümle aç" iletisiyle korunur, silinmez.
- `RulesVersion`, kural kodunun sonucu her değiştiğinde artar. Altın tekrarın özeti değişip sürüm artmadıysa CI kalır.

**Sonuç.** Her tur hata raporuna dönüşebilir. Bedeli, kural değişikliğinin her zaman görünür bir sürüm artışı istemesidir.

**Nasıl doğrulanır.** Kaydet → yükle → özet aynı. Dosyanın yarısını kesen, tek baytını bozan ve yazma anında süreci öldüren testler.

## TK-10. Godot bağdaştırıcısı ve arayüz durumu

**Karar.** Godot tarafı çekirdeği tek bir sınıf üzerinden görür:

```csharp
public sealed class GameSession
{
    public RunView View { get; }                         // oyuncunun bilmeye hakkı olan her şey
    public SubmitResult Submit(GameCommand command);     // kabul veya kodlu ret
    public CombatPreview PreviewTurn();                  // aynı çözücü, kopya durum, zar yok
    public event Action<PresentationBatch>? Resolved;    // sırayla oynatılacak olaylar
}
```

| Kimde | Ne durur |
|---|---|
| Çekirdek | Oyunun gerçeği |
| App projeksiyonu (`RunView`) | Metin anahtarları, gösterilecek sayılar, her komut için "açık mı, değilse hangi ret kodu" |
| Godot ekranı | Açık panel, seçili kart, imleç, kaydırma, animasyon kuyruğu |

- Ekran `GameState`'i göremez. Hangi değerin kesin, aralık, eğilim veya gizli olduğunu `difficulty.json` içindeki görünürlük tablosu söyler. Gizli bilgi projeksiyonda hiç bulunmaz; "gösterme" ricası yetmez.
- Düğme kapalıysa sebebi yazılır. Ekran kendi başına "param yetiyor mu" hesabı yapmaz.
- **Kapalı ile gizli ayrıdır.** Sağlanmayan koşulları arasında bir `flag.*` ya da `alive.*` koşulu bulunan seçenek projeksiyona hiç girmez; `needs_role` kişisi olmayan seçenek de girmez. Öbür kapalı seçeneklerin hepsi nedeniyle birlikte görünür. Gizli seçeneğin kimliğini gönderen komut `OPTION_NOT_AVAILABLE` alır.
- **Beş kişinin tehlikesi önceden yazar.** Savaş projeksiyonu, savaş şimdi bitse vurulacak kişiyi, eşiği ve bu savaştaki kaybı her an taşır. Uyarı satırı `politics.json` `named_crew_state.forecast` kuralıyla görünür (`combat.named_risk`, öldürecekse `combat.named_risk_again`).
- Önizleme aynı savaş çözücüsünü kopya durumda çalıştırır. Rastgelelik gerekecekse sonuç `unknown` olur; tahmin uydurulmaz.
- Sunum kuyruğu olayları sırayla oynatır. Komut kabul edildiği anda oyun durumu zaten sonuçtadır; animasyonu atlamak ya da hata vermesi sonucu değiştirmez. Kuyruk doluyken yeni komut alınmaz.
- Kurallar ana iş parçacığında çalışır; süreleri buna yeter (TK-14). Kayıt ve günlük arka plandadır. Godot'nun `GD.PushError` ve `GD.Print` çağrıları yalnızca ana iş parçacığından yapılır (godot #125795'teki kilitlenmeye karşı).
- **Çizim:** dünya 640×360 `SubViewport` içinde, en yakın komşu süzgeciyle, pencereye sığan en büyük tam kat büyütülür. Arayüz bunun üstünde, pencerenin kendi çözünürlüğündedir ve %100–200 arasında ayrıca ölçeklenir.
- **Çizici:** `Compatibility`. Godot belgeleri 2B ve tümleşik ekran kartları için bunu öneriyor.
- Sahne betikleri ince kalır: olay alır, `Submit` çağırır, `RunView` çizer. Kural içeren `if`, inceleme hatasıdır.

**Sonuç.** Ekranlar sahte `RunView` ile, oyun olmadan tasarlanabilir. Sanatçılar çekirdeği beklemez.

**Nasıl doğrulanır.** `game/` projesinde `GameState` adının geçmediğini denetleyen test. Her bekleyen karar için bir örnek `RunView` dosyası.

## TK-11. Günlük, çökme ve ölçüm

**Karar.**

- Günlük satır satır JSON'dur, yerelde kalır: en çok 5 dosya, her biri 2 MB. Kaptanın adı ve kullanıcı klasörünün yolu yazılmaz.
- Çökmede `crash/<zaman>/` klasörü oluşur: sürüm, son günlük, son kayıt, tekrar dosyası. Sonraki açılışta oyun iki dilde sorar: "Klasörü aç" veya "Kapat". Kendiliğinden gönderim yoktur.
- Steam'in çökme raporu kullanılmaz. Ana plan bunu yedek olarak anıyordu; resmî belge yalnızca 32 bit Windows uygulamalarını desteklediğini söylüyor, oyunumuz 64 bittir.
- 1.0'da ağ üzerinden ölçüm (telemetri) yoktur. Oyun testlerinde `ITelemetrySink` yerel bir dosyaya yazar; oyuncu onaylarsa dosyayı kendisi verir. Ölçülen her alan ana planın Bölüm 9.2'sindeki bir soruya bağlıdır.
- Ağ üzerinden bir hizmet eklenecekse yeni karar, gizlilik metni ve açık onay gerekir.

**Sonuç.** Çökmeleri göremeyiz, ancak bize gönderilirse biliriz. Buna karşılık sızacak veri ve bakılacak sunucu yoktur.

**Nasıl doğrulanır.** Zorla çökme komutu (yalnızca geliştirme yapımında) klasörü üretir; klasördeki tekrar dosyası CLI'da aynı durumu verir.

## TK-12. Derleme ve CI

**Karar.** GitHub Actions, üç iş akışı:

| Akış | Ne zaman | Ne yapar |
|---|---|---|
| `ci.yml` | Her PR ve `main` | Biçim, derleme, test, içerik denetimi, üç platform özeti, eski Python doğrulayıcıları |
| `nightly.yml` | Her gece (M2'den sonra) | 10.000 tohumla tam tur, denge raporu |
| `godot-export.yml` | Elle ve M3'ten sonra haftada bir | Mac'te Windows paketi üretir, Windows'ta açar |

`ci.yml` çalıştırıcıları `ubuntu-24.04`, `windows-2025`, `macos-26` (arm64). `latest` etiketi kullanılmaz; anlamı zamanla değişir. Eylemler tam commit özetiyle sabitlenir:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1        # v7.0.1
- uses: actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73    # v6.1.0
  with: { global-json-file: global.json }
- run: dotnet restore CaptainsShare.slnx --locked-mode
- run: dotnet format CaptainsShare.slnx --verify-no-changes
- run: dotnet build CaptainsShare.slnx -c Release --no-restore
- run: dotnet test --solution CaptainsShare.slnx -c Release --no-build
```

Kurallar:

- Windows işi testleri bir kez de Türkçe kültürle koşar (`--culture tr-TR`).
- Üç platform aynı altın turu oynar, zincir özetini dosyaya yazar; ayrı bir iş üçünü karşılaştırır. Farklıysa birleşme durur.
- `main` korumalıdır: `ci.yml` yeşil olmadan birleşme olmaz. Bu ayarı proje sahibi GitHub'da açar.
- Depo herkese açık kalır (proje sahibinin kararı, 26 Aralık 2026). Standart çalıştırıcılar bu yüzden ücretsizdir ve macOS işi her PR'da koşar.
- **Derleme özel dosyalara muhtaç değildir.** Lisanslı ses, ticari yazı tipi ve katmanlı çizim kaynağı depoda yoktur; depo dışındaki özel klasörde durur (`08` Bölüm 11.2). CI bu klasörü hiç görmez; oradaki her varlığın yerine yer tutucusunu koyar. Yerelde klasörün yolu `TCS_PRIVATE_ASSETS` ortam değişkeniyle verilir; `assets link` komutu dosyaları SHA-256 özetini doğrulayarak `game/assets_private/` altına kopyalar. Bu klasör `.gitignore` içindedir.
- Yer tutucuyla derlenen yapım, ana menüde ve günlükte "yer tutucu varlıklar" yazar. Sürüm yapımı (`--release`) tek bir yer tutucu kalmışsa durur.
- Açık depoda CI çıktısını GitHub hesabı olan herkes indirebilir. Bu yüzden özel varlık içeren paket GitHub'a yüklenmez: aynı betikle sahibin Mac'inde üretilir ve testçiye oradan verilir.
- Gizli bilgi (Steam hesabı, imza sertifikası) yalnızca GitHub gizli değişkenlerinde durur ve PR'lara açılmaz.
- `.godot/`, `bin/`, `obj/`, `game/assets_private/`, dışa aktarılan paketler ve Steam SDK dosyaları depoya girmez.

**Sonuç.** Mac'te çalışıp Windows'ta bozulan kod en geç PR'da görülür.

**Nasıl doğrulanır.** Bilerek bozulan bir PR ile kapının kırmızı olduğu bir kez gösterilir.

## TK-13. Steam sınırı

**Karar.** Oyun Steam olmadan tam çalışır. App yalnızca bir arayüz tanır:

```csharp
public interface IPlatformServices
{
    bool IsAvailable { get; }
    string? PreferredLanguage { get; }
    void UnlockAchievement(string achievementId);
    void SetPresence(string presenceKey);
    event Action<bool>? OverlayChanged;
}
```

- İki uygulaması vardır: `NullPlatform` (varsayılan) ve `SteamPlatform`. İkincisi yalnızca `game/Platform/Steam/` içindedir ve `STEAM` derleme sabitiyle eklenir.
- Kütüphane `Steamworks.NET.AnyCPU` 2026.165.3: MIT lisanslı, Steamworks SDK 1.65, Godot'yu açıkça destekliyor, `win-x64` ve `osx-arm64` denenmiş. NuGet'teki eski `Steamworks.NET` paketi 2024'ten beri güncellenmediği için kullanılmaz.
- Steam açılamazsa oyun günlüğe yazar ve `NullPlatform` ile sürer. Hata penceresi çıkmaz.
- `RestartAppIfNecessary` yalnızca mağaza yapımında çağrılır. `steam_appid.txt` geliştirmede kullanılır, pakete girmez; paket betiği bunu denetler.
- Bulut kaydı Steam Auto-Cloud ile yapılır, kod gerektirmez. Kök `WinAppDataRoaming`, macOS için `MacAppSupport` yönlendirmesi. Yalnızca `profile.json` dosyaları ve `active/` klasörleri gider.
- Başarımlar olayları dinler, kural değiştirmez, zorluk veya kalıcı güç vermez.
- Steam'e yükleme M5'ten önce kurulmaz. Steam varsayılan dalı otomatik yayına almaya zaten izin vermiyor; yayın hep elle onaylanır.

**Sonuç.** M1 ve M2'de Steam hesabı gerekmez.

**Nasıl doğrulanır.** M3-23 denemesi: Steam kapalıyken açılış, Steam açıkken test uygulaması (AppID 480) ile katman. Bulut ve gerçek AppID M5'te sınanır.

## TK-14. Başarım bütçesi

Bunlar **hedeftir, ölçüm değildir**. İlk ölçüm M2-42 ve M3-27'de yapılır.

| Ne | Bütçe | Nerede ölçülür |
|---|---|---|
| Komut işleme, ortanca / %99 | 2 ms / 10 ms | CLI, Release |
| Kanonik yazım ve özet | 3 ms | CLI |
| Kanonik durum boyutu, tur sonunda | en çok 256 KB | CLI |
| Savaş önizlemesi | 5 ms | CLI |
| Kayıt yazma (arka plan) | 50 ms | App testi |
| Bot ile tam tur | ortalama 100 ms | Tek çekirdek |
| 10.000 tur | 10 dakika | CI Linux çalıştırıcısı |
| İçerik derleme | 5 saniye | CLI |
| Kare süresi, en düşük bilgisayar, 1080p | 16,6 ms | Gerçek Windows |
| Bellek | 1 GB | Gerçek Windows |
| Açılıştan ana menüye | 10 saniye | Gerçek Windows |
| Kurulu boyut | 2 GB | Paket |

En düşük bilgisayar hedefi: Windows 10 64 bit, 4 çekirdek, Intel UHD 620 sınıfı tümleşik ekran kartı, 8 GB bellek.

**Karar.** Bütçe aşılmadan hızlandırma yapılmaz. Aşılırsa sıra şudur: önce toplu simülasyonda özet sıklığını azalt (her komut yerine her 50 revizyon ve tur sonu), sonra kanonik yazıcıyı ara nesnesiz yap, en son durum yapısına dokun. Ölçüm için `BenchmarkDotNet` ancak o gün eklenir.

## TK-15. Test stratejisi

| Katman | Ne sınar | Araç |
|---|---|---|
| Birim | Formül, denetleyici, göç | xUnit |
| Özellik | Sınırlar, kart ve para korunumu, ret saflığı, üçüncü kayıp yok | FsCheck, sabit tohumla |
| Altın | RNG, kanonik yazım, M0 örnekleri, tekrarlar, eski kayıtlar | `tests/golden/` |
| İçerik | Gerçek paketin temiz derlenmesi, bozuk örneklerin doğru kodu vermesi | xUnit + CLI |
| Senaryo | Akış belgesi Bölüm 29'daki 14 adım ve dört yan senaryo | CLI betikleri |
| Simülasyon | Savaş ölçütleri C1–C6 (omurga 9) ve tur ölçütleri R1–R9 (`run.json` `acceptance`) | Botlar |
| Platform | Windows, macOS, Linux aynı özet; Godot paketi açılıyor | CI |

**Eski örnekler nasıl gerileme testi olur.**

1. **Dondurma.** `tests/golden/m0/manifest.json` M0 örneklerinin SHA-256 özetini tutar. Dosya değişirse test kalır. Python doğrulayıcıları CI'da çalışmayı sürdürür.
2. **C# uyumu.** Aynı dosyalar yeni çekirdeğe verilir ve çıktı karşılaştırılır:

| Örnek | Sayı | Beklenen |
|---|---:|---|
| Savaş (`prototypes/combat/fixtures`) | 6 dosya, 7 savaş | Olaylar tür, adım, kaynak ve veri olarak birebir; tur sonu durumları birebir |
| Ekonomi | 10 | Kapanış bakiyeleri, lotlar, borçlar, tanı kodları birebir |
| Dert | 5 | Dert ve söz geçmişi birebir |
| Oy | 5 | Taban puan, sınıf, pay, sonuç birebir |
| Maddeler | `articles-contract.md` Bölüm 13'teki bütün dosya ve durumlar | Set, projeksiyon, olay ve ret kodu birebir |

3. **Eski sayı, aynı kod.** Örnekler kendi M0 paketleriyle çalışır: sistem koşulları boş, oy eşikleri ±3, kararsızda kaptan için en az +1. Oyunun paketi omurga 5.3'teki eşikleri kullanır. Fark yalnızca veridir. Eski `prototype.*` kimlikleri yalnızca bu test paketinde yaşar.

**`tools/foundation` simülatörleri nasıl gerileme testi olur.** Bu Python programları denge kararının kaynağıdır ama kendi rastgele sayılarını kullanır; bire bir aynı turu üretmeleri beklenmez. İki köprü kurulur:

- **Kesin köprü.** `combat_sim.py` programının `--trace` seçeneği insan okuması içindir. M2-11 yanına makine okur JSON çıktı ekler: çekiş sırası, her turun kuyruğu, tur sonu değerleri. C# aynı sırayı `draw_order` ile oynar; sonuç birebir aynı olmalıdır. Her düşman için en az iki iz.
- **İstatistik köprü.** Aynı bot kuralı, aynı içerik, 10.000 tohum. Kazanma ve batma oranları Python ile C# arasında en çok 3 puan ayrılabilir. Daha büyük fark, ikisinden birinin sözleşmeyi yanlış uyguladığını gösterir; hakem tasarım sözleşmesidir.

M2-41 geçince C# simülatörü yetkili olur, Python sürümü donar. O günden sonra denge sayısı yalnızca C# raporuyla değişir.

**Dürüstlük kuralı.** Bot sonucu "insanlar eğleniyor" ya da "oyun dengeli" demek değildir. Raporlar "bot" sözcüğünü başlıkta taşır. İnsan kanıtı M3 ve M4 kapılarında toplanır.

## 16. Kâğıtta kanıtlanamayanlar

Aşağıdakiler elle denenmeden doğru sayılmaz. Bu belge onları çözmüş gibi davranmaz.

| Deneme | Neden kâğıt yetmez | Geçti sayılması | Geçmezse | Paket |
|---|---|---|---|---|
| Mac'te üretilen Windows x64 paketi açılıyor mu | Godot'nun kaynak kodu bunu her sistemden `dotnet publish -r win-x64 --self-contained` ile yapıyor, ama belge Mac'ten Windows'a C# çıktısını ayrıca anlatmıyor | Paket temiz bir Windows'ta çekirdeği çağırıp beklenen özeti yazar | Windows paketi yalnızca Windows çalıştırıcısında üretilir | M1-04 |
| Godot 4.8 ekransız modu kararlı mı | Açık gerileme kaydı var | İçe aktarma ve dışa aktarma art arda 10 kez çıkış kodu 0 | TK-01'deki 4.7.2 kuralı | M1-04 |
| Üç platformda aynı özet | Tasarım bunu sağlamalı; kanıt çalışan koddur | CI karşılaştırması eşit | İlk ayrılan revizyon bulunup düzeltilir; M1 kapanmaz | M1-25 |
| Piksel dünya + net arayüz | Titreme ve bulanıklık gözle görülür | 1366×768, 1080p, 1440p ve 4K'da dünya tam kat, yazı net | Dünya ölçeği sabit 2/3/4 kat seçeneğine iner | M3-03 |
| Zayıf ekran kartında hız | Ölçülmeden bilinmez | TK-14'teki kare süresi | Önce ışık ve parçacık azaltılır | M3-27 |
| Kontrolcü odağı ve ekran okuyucu | Godot'nun desteği ekran ekran değişir | Liman ve savaş yalnızca kontrolcüyle biter; düğme adı okunur | Eksik bileşen elle yazılır | M3-05 |
| Steam kütüphanesi Godot paketinde yükleniyor mu | Yerel dosyanın doğru yere kopyalanması gerekir | Steam açık ve kapalıyken açılış | Dosya paket sonrası betikle eklenir | M3-23 |
| Gerçek bir Windows bilgisayarda oynanış | CI'da ekran kartı ve insan yok | Bir kişi baştan sona oynar | M3 kapanmaz | M3-26, M3-28 |
| İmzasız paketin Windows uyarısı | SmartScreen itibarı ancak yayımla oluşur | İmzalı paket uyarısız açılır | Sertifika türü değiştirilir | M5 |
| Bulut çakışması | İki gerçek bilgisayar ister | Yeni kayıt kaybolmaz | Oyun içi seçim ekranı | M5 |

## 17. Eski kodlama planı neden iptal

`docs/superpowers/plans/2026-07-12-foundation-watch-loop.md` uygulanmaz. Somut sebepler:

| Eski planda | Sorun | Buradaki karşılığı |
|---|---|---|
| Rastgele sayı üreteci motor nesnesinin içinde | Kayıtta yok; yüklenen tur farklı devam eder | TK-05: durumun parçası |
| `NextUInt64() % n` | Küçük sapma üretir | Reddetme yöntemi |
| Geçersiz komutta istisna fırlatma | Arayüz sebebi bilemez | TK-04: kodlu ret |
| `VoyagePhase` + boş kalabilen `CurrentEventId` | Geçersiz durum kurulabilir | TK-03: zorunlu bekleyen karar |
| `ResourceChanged` istenen miktarı yazıyor | Sınıra takılan değer yanlış raporlanır | Gerçek değişim yazılır |
| Her vardiyada bir olay kartı | Beş sonuç türü kuralına aykırı | Tempo planlayıcısı |
| Tek `CrewConfidence` sayısı | Dört sütun, güven ve dert modeline aykırı | Siyaset sözleşmesi |
| JSON doğrudan oyuna yükleniyor | Başvuru, zincir, dil denetimi yok | TK-07 |
| Kayıt, revizyon, özet yok | Sonradan eklemek bütün tipleri değiştirir | TK-06, TK-09 |
| `dotnet new sln` ile `.sln` | .NET 10 varsayılan olarak `.slnx` üretir | `CaptainsShare.slnx` |

Korunan fikirler: Godot'suz çekirdek, test önce, küçük adımlar.

## 18. Paket listesi nasıl okunur

`gelistirme-paketleri.csv` üç aşama içerir: M1 (25 paket), M2 (43 paket), M3 (28 paket).

- **Bir paket = bir oturum + bir inceleme.** Büyük görünen paket bölünür, sınırı aşan iş yeni paket olur.
- Boy: **S** birkaç dosya, **M** bir alt sistem, **L** bir oturumu dolduran en büyük iş.
- `depends_on` alanı `none` ise hemen başlanır; birden çok bağımlılık `|` ile ayrılır. İlk beş paket böyledir. M1-02, M1-03 ve M1-05 bugünkü Mac'te, kurulum yapmadan başlar. M1-01 için .NET SDK, M1-04 için ayrıca Godot kurulum onayı gerekir.
- Her paketin ölçütleri çalıştırılıp görülebilir. "İyi görünüyor" ölçüt değildir.
- Her pakette önce kalan test yazılır, sonra kod.
- Oyun ekranları (M3-08…M3-21) M2 kapanmadan başlamaz. Altyapı paketleri (M3-01…M3-07, M3-22…M3-25) M1 bitince M2 ile yan yana yürüyebilir.
- M4 ve sonrası bu listede yoktur; M3 kapısındaki insan testinden sonra yazılır.

## Kaynaklar

Sürüm bilgileri 26 Aralık 2026'da okundu.

- Godot sürüm arşivi: https://godotengine.org/download/archive/ · 4.8 geçiş kılavuzu: https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.8.html · destek politikası: https://docs.godotengine.org/en/stable/about/release_policy.html
- Godot C# gereksinimi: https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/c_sharp_basics.html · C# dışa aktarma kaynak kodu: https://github.com/godotengine/godot/blob/4.8-stable/modules/mono/editor/GodotTools/GodotTools/Export/ExportPlugin.cs
- Godot açık kayıtları: https://github.com/godotengine/godot/issues/126525 · https://github.com/godotengine/godot/issues/125795 · https://github.com/godotengine/godot/issues/125395
- .NET destek takvimi: https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core · SDK bantları: https://learn.microsoft.com/en-us/dotnet/core/porting/versioning-sdk-msbuild-vs · C# sürümleri: https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/configure-language-version
- Katı JSON: https://learn.microsoft.com/en-us/dotnet/core/whats-new/dotnet-10/libraries · çok biçimlilik: https://learn.microsoft.com/en-us/dotnet/standard/serialization/system-text-json/polymorphism
- PCG başvuru çıktısı: https://github.com/imneme/pcg-c/blob/master/test-high/expected/check-pcg32.out
- Steam sarmalayıcı: https://www.nuget.org/packages/Steamworks.NET.AnyCPU/ · bulut: https://partner.steamgames.com/doc/features/cloud · çökme raporu: https://partner.steamgames.com/doc/features/error_reporting
