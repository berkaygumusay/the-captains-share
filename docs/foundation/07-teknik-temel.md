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
- İş 97 küçük pakete bölündü. İlk beşi ve çizim denetimi paketi (M1-26) başka hiçbir paketi beklemeden başlar.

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
  CaptainsShare.Cli/          content | battle | run | sim | replay | save | assets komutları; Bots/
tests/
  CaptainsShare.Core.Tests/   CaptainsShare.Content.Tests/   CaptainsShare.App.Tests/
  golden/                     rng/ canonical/ m0/ replays/ saves/
game/                         project.godot  CaptainsShare.Game.csproj  CaptainsShare.Game.sln
                              Adapter/ Screens/ Components/ Platform/Steam/ i18n/ assets/ assets_private/
prototypes/                   içerik kaynağı ve donmuş M0 kanıtı (yeri değişmez)
tools/                        Python doğrulayıcılar ve simülatörler
                              reference/ başvuru değerleri, katalog denetimi, M0 dondurma (M1-02, M1-03, M1-05)
art/records/                  çizim ve ses kaynak kayıtları (08 Bölüm 11.2)
spikes/                       denemeler (M1-04); hiçbir proje buraya başvurmaz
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
    string RunId,               // StartRun komutundan türetilir, formül aşağıda
    long Revision,              // kabul edilen her komutta tam 1 artar
    long NextEventSequence,
    RunCore Run,
    GamePhase Phase);

public sealed record RunCore(
    RunOptions Options,         // StartRun'ın taşıdığı her şey; sonradan yalnızca LowerDifficulty değiştirir
    CaptainState Captain, CalendarState Calendar, ShipState Ship, CompanyState Company,
    DeckState Deck, ArticlesState Articles, PoliticsState Politics, PressureState Pressure,
    WorldState World, ScheduleState Schedule, FlagState Flags, RngState Rng, HistoryState History);

public abstract record GamePhase { private protected GamePhase() { } }
public sealed record BootstrapPhase(string OriginTemplateId, int DecisionIndex, BootstrapDecision Pending) : GamePhase;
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

**RunId.** `RunId = "run_" + SHA-256("tcs-run-v1|" + kanonik StartRun)` özetinin ilk 16 hanesi. Kanonik `StartRun`, komutun `kind` alanını ve bütün parametrelerini taşır. Çalışmış örnek TK-06'dadır.

**Bekleyen kararlar.** Oyun yalnızca bu noktalarda durur. Her nokta aynı zamanda güvenli kayıt noktasıdır.

| Evre | Bekleyen karar | Kabul ettiği komutlar |
|---|---|---|
| Bootstrap | `CaptainDetailPending` | `ChooseCaptainDetail` |
| | `OriginOptionPending` | `ChooseOriginOption` |
| | `FoundingArticlesPending` | `AdoptStartingArticles` |
| Port | `PortAccountPending` | `SellCargo`, `AbandonPrize`, `TakeLoan`, `PayDebt`, `ChooseDivisionStance`, `FinishPortSales`, `AnswerConcealmentPrice` |
| | `ConcealmentPricePending` | `AnswerConcealmentPrice` |
| | `ArticlePositionPending` | `TakeArticlePosition` |
| | `PortActionPending` | Aşağıdaki liman komutları |
| | `CardOfferPending` | `ChooseCardOffer` |
| | `RecoveryPending` | `ChooseRecoveryOption` |
| | `DivisionStancePending` | `ChooseDivisionStance` (yalnızca hesap kapatmanın son bölüşmesinde) |
| | `PromiseSettlementPending` | `AnswerOpenPromise` |
| | `FinalExitPending` | `CommitFinalVoyage` |
| Voyage | `BeginWatchPending` | `BeginWatch`, `AnswerConcealmentPrice` |
| | `EventOptionPending` | `ChooseEventOption` |
| | `QuietCommandPending` | `UseCaptainCommand`, `ChangeCourse`, `InitiateCrewConversation`, `EndWatch`, `AnswerConcealmentPrice` |
| | `ContactOrderPending` | `ChooseContactOrder` |
| | `AftermathPending` | `ChooseAftermathOption` |
| | `PrizeDispositionPending` | `ChoosePrizeDisposition` |
| | `CardOfferPending`, `RecoveryPending`, `ConcealmentPricePending` | Limandakiyle aynı |
| Combat | `CombatPlanPending` | Savaş komutlarının tümü. Kısa kovalamaca da bu evredir (`BattleState.Mode = chase`) |
| Politics | `DialoguePending` | `ChooseDialogueOption` |
| | `PetitionPending` | `RespondToPetition` |
| | `ChallengePending` | `RespondToChallenge`, `CallCompanyVote` |
| Ended | yok | yok |

- **Liman komutları:** `RepairShip`, `BuySupply`, `RecruitCrew`, `TreatInjury`, `ServiceCombatDeck`, `InstallEquipment`, `UsePortService`, `GatherIntelligence`, `InitiateCrewConversation`, `ProposeArticle`, `ReplaceFlagship`, `TakeLoan`, `PayDebt`, `AbandonPrize`, `AnswerConcealmentPrice`, `RedrawProposal`, `ChooseVoyage`, `DepartPort`, `SettleAccounts`. Satış ve olağan bölüşme bu listede yoktur; ikisi yalnızca hesap masasında, yani `PortAccountPending` durumunda geçerlidir. `TakeLoan`, `PayDebt` ve `AbandonPrize` iki durumda da açıktır.
- **Savaş komutları:** `PlayCombatCard`, `WithdrawCombatCard`, `ReorderCombatQueue`, `AttemptEscape`, `OfferOrDemandSurrender`, `ConcedeBattle`, `CommitCombatTurn`.
- `AnswerConcealmentPrice` beş durumda yazılıdır, ama fiyat söylenmemişse `OPTION_NOT_AVAILABLE` ile kapalıdır. Tek istisna: hesap kapatılabiliyorken (`settlement.requires`) ve saklama kanıtı varken `PortActionPending` durumunda `pay` cevabı, fiyat söylenmemiş olsa da açıktır (`economy.json` `settlement_audit`). Kaptan son denetimin istediği güveni böyle kazanabilir.
- `LowerDifficulty` tur bitene kadar her evrede geçerlidir.

**Her kararın girişi ve çıkışı.** Her satırda, durum ne olursa olsun açık kalan en az bir cevap vardır. Bu yüzden hiçbir karar turu kilitleyemez.

| Karar | Ne zaman açılır | Cevaptan sonra | Hep açık olan cevap |
|---|---|---|---|
| `CaptainDetailPending` | `StartRun` kabulünde `name` ile; sonra sırayla `pronouns`, `portrait`, `ambition` | Sıradaki ayrıntı. Sonuncudan sonra şablonun `on_start` etkileri işler ve ilk köken kararı açılır | Her değer |
| `OriginOptionPending` | Köken şablonunun her kararı için bir kez, ardından kurucu seçim için bir kez (`origin.json` `election`) | Sıradaki karar. Şablonun son kararından sonra `on_complete` işler, seçimden sonra `FoundingArticlesPending` açılır | Koşulsuz seçenek |
| `FoundingArticlesPending` | Kurucu seçimden sonra | 1. liman uğrağı: `PortActionPending`. Kurucu seçim o uğrağın garantili sahnesi sayılır | Beş kurucu Madde |
| `PortAccountPending` | Varış bitince; satılacak lot, açık hesap ya da vadesi gelmiş borç veya alacak varsa | Satış, borç ve gemi bırakma aynı kararda kalır. `ChooseDivisionStance` ve `FinishPortSales` garantili sahneye geçer | Hesap %100 donatımla bölünebiliyorsa `by_the_book`, değilse `FinishPortSales` |
| `ConcealmentPricePending` | Rooke'un denetimi ilk kez bozulunca | Denetimin yapıldığı yer | `refuse` |
| `ArticlePositionPending` | Kaptanın ya da mürettebatın Madde teklifi masaya gelince | `PortActionPending` | `support`, `oppose` |
| `PortActionPending` | Mürettebatın teklifine bakıldıktan sonra; ayrıca limanda açılan her ara karardan dönüşte | Alışverişte ve kaptan işinde aynı karar; `ProposeArticle` `ArticlePositionPending`, konuşma `DialoguePending`, `SettleAccounts` hesap kapatmanın ilk kararı, `DepartPort` `BeginWatchPending` | `ChooseVoyage`, ardından `DepartPort`. Eksik şart ya satın alınabilir ya da çöküş açar, aşağıda |
| `CardOfferPending` | Tam savaş, zabit sahnesi, 4. ve 5. liman uğrağı; bir de 26 kartlık desteye yazılmış kart gelince (`progression.json` `deck.sources`) | Sıradaki teklif, yoksa teklifi doğuran yer | `decline` |
| `RecoveryPending` | Limanda: varışta tutuklanma, `DepartPort` gönderilince öbür çöküşler. Denizde: vardiyanın sonucu olarak; son seferde vardiyanın sonunda | Sıradaki açık çöküş; yoksa limanda `PortActionPending` (tutuklanmada varışın kalanı), denizde vardiyanın sonu | Koşulsuz çıkış |
| `DivisionStancePending` | Hesap kapatmanın 4. adımı, hesap bölünebiliyorsa | Hesap kapatmanın 5. adımı | `by_the_book` |
| `PromiseSettlementPending` | Hesap kapatmanın 6. adımı, her açık söz için bir kez | Sıradaki söz, yoksa 7. adım | `refuse` |
| `FinalExitPending` | Hesap kapatmanın 8. adımı | `FinalCharter` taşıyan `VoyagePhase`, `BeginWatchPending` | Koşulu tutan ve bedeli ödenebilen çıkış; hiçbiri yoksa koşulsuz `long_water` |
| `BeginWatchPending` | Kalkışta ve biten her vardiyadan sonra, sefer sürüyorsa | Seçilen vardiya sonucunun kararı; gözlemde yeniden `BeginWatchPending` | `BeginWatch` |
| `EventOptionPending` | Vardiyanın sonucu `authored_event` ise | Vardiyanın sonu | Koşulsuz seçenek |
| `QuietCommandPending` | Vardiyanın sonucu `quiet_command` ise | Vardiyanın sonu | `EndWatch` |
| `ContactOrderPending` | Temas görülünce; `shadow` ve avcıya `signal` emrinden sonra yeniden | `CombatPlanPending`, ya da temas bittiyse vardiyanın sonu | `voyage.json` `always_legal_order` |
| `CombatPlanPending` | Savaş ya da kovalamaca kurulunca ve süren her turun 5. adımında | Aynı karar, savaş sonrasının ilk açık adımı ya da `EndedPhase` | `CommitCombatTurn`, boş kuyruk da yasaldır |
| `AftermathPending` | Tam savaştan sonra, en az bir emir bir şey değiştirecekse | `PrizeDispositionPending`, `CardOfferPending` ya da vardiyanın sonu | Bir şey değiştiren emir |
| `PrizeDispositionPending` | Gemi alındıysa | `CardOfferPending` ya da vardiyanın sonu | `release` |
| `DialoguePending` | Sahne seçilince | Sahnenin açıldığı yer: vardiyanın sonu, limanın sıradaki adımı ya da hesap kapatma | Koşulsuz seçenek |
| `PetitionPending` | Dilekçe sırası gelince; hesap kapatmada her açık dert için bir kez | Aynı | `refuse` |
| `ChallengePending` | Oylama günü gelince | Oylama bitene kadar aynı karar; sonra sahnenin açıldığı yer ya da `EndedPhase` | `CallCompanyVote` |

**Limanda sıra.** Sahibi `voyage.json` `port.order` listesidir. Koddaki karşılığı:

1. Varış sonuçları (iç sırası aşağıda), Rooke'un denetimi, tutuklanma sınaması. Tutuklanma tuttuysa `flag.arrested` `true` olur ve `RecoveryPending` hemen açılır. Hangi çıkış seçilirse seçilsin bayrak aynı kabulde `false` olur; bu yüzden tutuklanma kalkışı da hesap kapatmayı da sonradan engellemez.
2. `PortAccountPending`. Satılacak bir şey, açık hesap ve vadesi gelen ödeme yoksa atlanır. Masa kapanınca ya da atlanınca, bu uğrakta bölüşme olmadıysa `fact.no_division` yazılır; ardından `company.voyages_without_division` sınıra ulaştıysa `grievance.empty_chest` açılır (`politics.json` `empty_chest_after_voyages_without_division`). Kurucu uğrakta sefer bitmediği için ikisi de yoktur.
3. Garantili sahne. `PoliticsPhase` içinde oynanır, bitince liman kaldığı yerden sürer. Ardından Rooke'un denetimi.
4. Mürettebatın Madde teklifi. Ardından, `PortContext.step` hâlâ `crew_proposal` iken:
   - **4b.** 4. ve 5. uğrakta şart tutuyorsa yakalama teklifi, `CardOfferPending` (`progression.json` `deck.sources`).
   - **4c.** Üç sefer önerisi çekilir, `VoyagesProposed` yazılır. İlk uğrakta bu, `ArticleSetFounded` olayından hemen sonradır.
5. `PortActionPending`.

**Uğrak sürerken öğrenilen iz.** 4c'den sonra `flag.lead_known` doğru olursa 1. öneri aynı kabulde iz sürme (`lead`) olarak yeniden yazılır: bölgesi, limanı, süresi ve etiketleri kalır, temas yüzdesi 100 olur, kademesi henüz çekilmediyse çekilir. `VoyagesProposed` yine yazılır, `redrawn_slot` 1 olur. 1. öneri seçiliyse seçim silinir.

**Tutuklanma dışındaki çöküş** (`recovery.json` `port_moment`) mürettebatın teklifinden sonra, kaptan `DepartPort` isteyip durum hâlâ sürüyorsa `RecoveryPending` olarak açılır. O ana kadar kaptan onarır, satın alır, adam toplar ya da borç alır.

`DepartPort` sırayla şunlara bakar:

1. Sefer seçilmemişse ret: `DEPARTURE_REQUIREMENT_MISSING`.
2. Açık bir çöküş varsa kabul. Kabulün tek işi ilk çöküşü `resolution_order` sırasıyla açmaktır.
3. Kalkış şartının bir parçası eksik ama bu limanda satın alınabiliyorsa ret: `DEPARTURE_REQUIREMENT_MISSING`, eksiklerin listesiyle.
4. Kalkış.

- **Eksik parça satın alınamıyorsa çöküştür.** Para yetmiyorsa, hizmet kapalıysa ya da sınırı dolduysa Gövde ve Arma eksiği `recovery.crippled`, bir vardiyaya yetmeyen Erzak `recovery.starving` açar. Kalkış şartının altındaki Tayfa her durumda `recovery.short_handed` açar. Böylece parası olan ama tersanesi kapalı limanda kalan kaptan kilitlenmez.
- Çöküşler bitince `PortActionPending` geri gelir, sefer seçimi durur. Kaptan yeni parayla alışveriş yapabilir, sonra yeniden `DepartPort` gönderir.
- Bir durum bir uğrakta bir kez açılır. Yalnızca kalkış şartını tutturmayan üç durum (`crippled`, `starving`, `short_handed`) yeniden açılabilir. "Barutsuz açıl" diyen kaptana aynı soru böylece ikinci kez sorulmaz.
- `work_it_off` çıkışı 2. öneriyi alacaklının işi olarak yeniden yazar. 2. öneri seçiliyse seçim silinir.

**Hesap ve bölüşme.** Hesabı neyin açtığı `economy.json` `share_blocks.account_rule`, ne zaman bölünebildiği `share_blocks.divisible_rule`, ödeme sırası `ledger_extension.payment_order` alanındadır. Kodun bilmesi gerekenler:

- **En çok bir açık hesap vardır.** Açık hesap yokken kumpanyaya giren ilk ganimet, yük ya da iş ücreti hesabı açar ve o andaki Madde görüntüsünü ve hak sahiplerini kilitler (`AccountOpened`). Bölüşmeye kadar gelen her şey aynı hesaba yazılır. Bölüşmeden sonra satılmamış yük ya da tekne kaldıysa aynı kabulde yeni hesap açılır. Ambarda duran donanım hesap açmaz; açık hesap yokken satılırsa hesabı o satış açar. Olayların küçük parası hesap açmaz.
- **Masraf** masa kapanırken ve hesap kapatmanın 2. adımında hesaplanır; kuralı `economy.json` `fees.rule` satırındadır. Yalnızca bu uğrağın gelirine bakar, bu yüzden önceki limandan açık kalmış hesabın eski geliri ikinci kez masraf ödemez. Okuduğu iki alan `PortContext.proceeds` ve `PortContext.tow_fees`; masraf ödenince ikisi de 0 olur. Demirleme yalnızca masa kapanırken alınır, 2. adımda alınmaz. Ödenemeyen kısım borç olmaz.
- **Bölünebilir hesap.** İki şart birlikte aranır: hesaba en az bir satış ya da ücret yazılmıştır; masraf, vadesi gelen borç, yaralı alacakları ve ihtiyat düşüldükten sonra donatım payı %0 iken kalan havuz, hesabın kendi görüntüsündeki toplam paya yeter. Vadesi gelen bir borç ya da alacak ödenemiyorsa hesap bölünemez. Havuzu toplam payın altına düşüren donatım yüzdesi kapalıdır. Ekran bunu her satıştan sonra yeniden hesaplar.
- **Hangi düğme açık.** Hesap %100 donatımla bölünebiliyorsa yalnızca `ChooseDivisionStance` ilerletir. Ancak daha düşük bir yüzdeyle bölünebiliyorsa `FinishPortSales` onun yanında açık kalır. Hiç bölünemiyorsa yalnızca `FinishPortSales` açıktır.
- **`FinishPortSales`** masraf, vadesi gelen borç ve yaralı alacaklarını aynı sırayla öder. İhtiyat ayrılmaz, bölüşme açılmaz, kalan para kasada durur. Hesap açık kalır ve bir sonraki limanda sürer.
- **Aşama sırası** yalnızca bir hesabın kendi kayıtları arasında denetlenir (`ledger_extension.journal_rule`). Kredi, erken borç ödemesi, sus payı, rüşvet, toparlanma bedeli, yazılmış etkiler, kaybedilen ya da bırakılan yük ve ganimet, bir faturayı ödemek için ihtiyattan alınan para ve donanımın bulunması, alınması, değişmesi, kaybı hesabın dışında yazılır. Bu yüzden kaptan satıştan önce de borç alabilir ve sonra yine satıp saklayabilir. Masrafı ve ödemeleri yazıldıktan sonra açık kalan hesap `gross_source` aşamasına döner; denizde alınan ganimet, sonraki ücret ve satış aynı hesaba baştan sırayla yazılır.

**Rooke'un fiyatı.** Susma kuralı (`economy.json` `concealment`) iki yerde sınanır: liman varışında satıştan önce ve her mürettebat sahnesinden, dilekçeden ve kaptanlık oylamasından sonra. İlk bozulduğunda `ConcealmentPriceNamed` yazılır ve oyun `ConcealmentPricePending` durumunda bekler. `refuse` hiçbir şeyi değiştirmez. Süre dolana kadar aynı komut `pay` cevabıyla `PortAccountPending`, `PortActionPending`, `BeginWatchPending` ve `QuietCommandPending` durumlarında da açıktır; kaptanın kendi hesap ekranındaki düğme budur. Vardiya ve kaptan işi harcamaz. Süre dolduğunda kural hâlâ bozuksa `fact.concealment_exposed` yazılır; denizde dolan süreye vardiya başında bakılır. Hesap kapatılırken yapılan son denetim ayrıdır: fiyat söylemez; kalırsa saklama hemen ortaya çıkar ve kesenin tamamı aynı kabulde ortak kasaya döner. Ödenmiş suskunluk o denetimi atlatmaz.

**Hesap kapatma.** Adımların ve sayıların sahibi `run.json` `settlement` bölümüdür. `SettleAccounts` ilk üç adımı tek kabulde yürütür; oyun sonra yalnızca soru olan adımlarda durur.

| Adım | Ne olur | Bekleyen karar |
|---:|---|---|
| 1 | Bütün lotlar satılır. Bu limanın almadığı tekne bırakılır, tayfası döner | — |
| 2 | Masraf, bütün borçlar ve bütün yaralı alacakları ödenir | — |
| 3 | Son saklama denetimi (`ConcealmentAudited`). Hemen ardından pay ile kese eşiğin altındaysa kapanış durur | — |
| 4 | Son bölüşme. `conceal` sunulmaz | `DivisionStancePending` |
| 5 | Denetimi geçen kese yasal paya katılır | — |
| 6 | Önce 3. adımı bekleyen öne çıkan yay, liman sahnesi olarak oynanır (`characters.json` `notes.arc_closing`). Sonra her açık dert, sonra her açık söz birer kez dinlenir. Bir söze bağlı dert dinlenmez, sözü sorulur | `DialoguePending`, `PetitionPending`, `PromiseSettlementPending` |
| 7 | Son sefer donatılır: önce ihtiyat, sonra kasa. Neyin hangi sırayla alındığı `run.json` `settlement.steps` satırındadır; limanın hizmet düzeyi yine sınırlar, soru sorulmaz | — |
| 8 | Çıkış seçilir ve onaylanır | `FinalExitPending` |

- **Durma.** 3. adımdan sonra eşik tutmuyorsa `SettlementHalted` yazılır ve oyun `PortActionPending` durumuna döner. Satılan ve ödenen öyle kalır. Eşik iki kez sınanır: komut gönderilince ve denetimden hemen sonra. Sonraki adımlarda pay ile keseyi eşiğin altına indirecek cevap kapalıdır (`below_threshold`): vazgeçilen pay ve ödül, paydan ödenen sahne seçeneği (6. adımın yay sahnesi), paydan ödenen dilekçe cevabı, ödenen söz. `by_the_book`, `refuse` ve sahnenin koşulsuz seçeneği hep açıktır. Payı eşiğin altına yalnızca çıkış bedeli indirebilir; kapanış o zaman da durmaz.
- 6. adımda bazı dilekçe cevapları kapalıdır: son bölüşmeden sonra yapılamayacak işler ve yeni söz. Listesi ve nedenleri `run.json` `settlement.closed_answers` içindedir; `refuse` hep açıktır.
- 6. adımda Rooke'un denetimi yapılmaz: kese ya 5. adımda paya katılmıştır ya da zaten ortaya çıkmıştır.
- **Son onay** o anki oy sayımını hep gösterir. Rakip kazanabiliyorsa `CommitFinalVoyage` kabulünde `ChallengeWarned` da yazılır (`run.json` `confidence_test.closing_warning`).

**Savaştan sonra sıra.** Savaş kapanınca oyun aynı vardiyada şu adımlardan geçer. Olmayan adım atlanır, vardiya harcanmaz.

1. Kayıplar ve olgular yazılır; iç sırası aşağıdaki tablonun "Savaş ya da kovalamaca sonu" satırındadır. Tam savaşta Tayfa kaybı `politics.json` `named_crew_state.hit` eşiğine ulaştıysa beş kişiden biri vurulur: `NamedCrewStateChanged`. Zar yoktur, komut da yoktur. Kaptan teslim olduysa şartlar 11. adımda işlemiştir; savaş sonrası yalnızca Barutu (`economy.json` `surrender_terms.powder_lost_percent`), son seferde ayrıca `run.json` `final_voyage.surrender` bedelini alır; başka hiçbir bedel ikinci kez işlemez.
2. `AftermathPending`: kaptan `voyage.json` `aftermath_orders` içindeki üç emirden birini verir. Vurulan kişinin metni aynı ekranın başındadır. Emirden sonra varsa Cerrah Sandığı işler, sonra yaralı alacakları açılır ve ölü sayısı yazılır. Ekran açılmadıysa bunlar hemen olur.
3. `PrizeDispositionPending`: gemi alındıysa `economy.json` `prize_disposition` içindeki dört karardan biri seçilir. `keep`, `strip` ve `scuttle` kararından sonra donanım zarı bir kez atılır (`progression.json` `equipment.sources`); çıkan parça ambara ganimet olarak konur, yük yeri tutmaz. `release` zar attırmaz.
4. `CardOfferPending`: kart teklifi.

İkinci adım kısa kovalamacadan sonra gelmez; kovalamaca tam savaşa döndüyse gelir. Üçüncü adım ikisinde de gelir. Ganimetle giden tayfa savaş kurulurken düşülür: savaşın Tayfası, `ship.crew` eksi öbür gemilerdeki tayfadır ve o savaşın Tayfa üst sınırı da bu sayıdır. Savaş bitince giden tayfa geri eklenir.

**Mürettebatın Madde teklifi komut değildir.** Limanda bölüşme, garantili mürettebat sahnesi ve Rooke'un denetimi bittikten sonra, kaptan işleri açılmadan önce, sistem Maddeler sözleşmesi 5.3'teki koşula bir kez bakar. Koşul tutuyorsa `ArticleProposed` yazar ve oyun `ArticlePositionPending` durumunda bekler. Bu teklifte `TakeArticlePosition` yalnızca `support` ve `oppose` kabul eder; `withdraw` yalnızca kaptanın kendi teklifinde geçerlidir. Cevap verilmeden `PortActionPending` açılmaz.

Mürettebatın teklifi, kaydı bozuk ya da eski olduğu için oylanamıyorsa (sözleşme 5.1) `TakeArticlePosition` reddedilmez, kabul edilir. Oylama yapılmaz, kaptanın sözü yazılmaz ve bedeli ödenmez; tek olay `ArticleProposalWithdrawn` olur (`reason` değeri `ballot_refused`). Teklif kapanır, `PortActionPending` açılır. Olağan oyunda bu görülmez.

**Kaptanlık oylaması.** `ChallengeActivated` kişileri değil, yalnızca şartları kilitler: Madde görüntüsü, çoğunluk kuralı, pay. Son seferin güven sınavında açık kayıt yoktur; oylama gerekiyorsa aynı olay `politics.challenge` kaydını da açar. Oy verenlerin listesi ve ağırlıklar `CallCompanyVote` anında görevdeki kişilerden ve o günkü Tayfadan yeniden kurulup `ChallengeElectorateLocked` ile yazılır (`politics.json` `challenge.roster_rule`). Oylamayı savaş ertelediyse aradaki ölüm ve yaralanma bu yüzden sayıma yansır.

Gözlem vardiyası (`SystemicObservation`) karar istemez; `BeginWatch` içinde çözülür ve oyun yeniden `BeginWatchPending` durumuna gelir. Arayüz gözlemi olaylardan gösterir.

**Seferi bitiren çıkış** (`recovery.json` `ends_voyage_rule`). Denizde `ends_voyage` taşıyan toparlanma çıkışı seçilirse kalan vardiyalar oynanmaz ve gemi seferin kendi varış limanına girer. Son seferde çıkışın etkileri işler, sefer bitmez. Son seferin çöküşü bir vardiya sonucu değildir (öneri, sahibin onayını bekler: DEC-PACING-014): aynı vardiyanın sonunda sorulur, ne vardiya ne de `final_slots` sırası harcar. Son seferi yalnızca boşalan `final_slots` listesi bitirir, vardiya sayısı bitirmez. Son seferde teslim olan gemi son limanına döner; olağan varış işlenir.

**Kendiliğinden işleyen adımların iç sırası.** Aynı kabulde birçok kural çalışır. Olay sırası ve zar sayısı iki bilgisayarda aynı çıksın diye sıra burada sabittir. Kuralların kendisi `voyage.json`, `politics.json`, `pressure.json` ve `recovery.json` içindedir.

| An | Sıra |
|---|---|
| Liman varışı | 1 seferin ücreti (refakat, batık arama, geçiş) · 2 `ArrivedAtPort` · 3 Baskı, `calendar` · 4 geciken borç büyür: vadesi önceki bir uğrakta gelmiş her borç, kimlik sırasıyla · 5 istenmişse zorluk düşer · 6 Hazırlık, `port_rest_readiness` · 7 yaralılar döner · 8 değişmeyen sütun söner · 9 `fact.guns_stayed_cold` · 10 ikinci öne çıkan kişi (2. seferi kapatan uğrakta) · 11 gruplar kayar · 12 Rooke'un denetimi · 13 tutuklanma zarı, `ArrestTested`; tuttuysa `FlagChanged` |
| Limandan kalkış | 1 kalkış şartı ve çöküşler · 2 `kept_when` sınaması · 3 seferi uzatmanın bedeli · 4 rota biçiminin etkileri · 5 gözden kaybolma · 6 `fact.sailed_broken` · 7 meydan okuma şartları · 8 temas planı · 9 `DepartedPort`; `calendar.voyage` burada artar. Son seferde 1–8 yoktur; yerine çıkışın bedeli ve etkileri işler |
| Vardiya başı | 1 takvim ve rota · 2 erzak, açlık · 3 görevden uzak kişiler, dertler (her dertte önce sönme, sonra vade), sözler, sırası geldiyse grup kayması; en son, Rooke'un süresi dolduysa ve kural hâlâ bozuksa `fact.concealment_exposed` · 4 bekleyen tanıklıklar · 5 vardiyanın sonucu |
| Vardiya sonu | 1 olgular ve tepkiler · 2 `kept_when` sınaması · 3 siyaset sırası, meydan okuma şartları; son seferde uyarı yazılmaz · 4 son seferde açık çöküş varsa `RecoveryPending`; sonra `WatchCompleted` · 5 varış sınaması; son seferde `final_slots` boşsa açık her söz için `PromiseResolved` (`released`), sonra zafer |
| Savaş ya da kovalamaca sonu | 1 `CombatClosed`, gemi değerleri, giden tayfa geri · 2 zabit övgüsü · 3 teslimde Barut; son seferde ayrıca `run.json` `final_voyage.surrender` bedeli · 4 batan gemiden kurtarılan yük · 5 olgular, `conditions.json` sırasıyla; refakatte müşteri kaybedildiyse sonra `fact.poor_seamanship`; en son sözler, aşağıda · 6 Baskı kaynakları: kademe, `protected_target`, `pardon_broken`, `loose_witness`, teslimde `pressure_on_surrender` · 7 `ContactEnded` ve temasın `outcomes` etkileri · 8 beş kişiden birinin vurulması · 9 savaş sonrasının ilk açık adımı |
| Mürettebat sahnesi, dilekçe ya da kaptanlık oylaması sonu | 1 seçeneğin etkileri · 2 zabit kartı teklifi · 3 Rooke'un denetimi |
| Bir olgu | 1 `FactEmitted` · 2 sütunlar (Adalet, Talih, Cesaret, Denizcilik) · 3 güvenler, kimlik sırasıyla · 4 dert · 5 bu olgunun tuttuğu ya da bozduğu sözler · 6 Madde ihlali, ardından alındıları (önce tanıklar, sonra oyuncu) · 7 zorunlu meydan okuma, `ChallengeWarned`; süren bir meydan okuma varsa yalnızca o zorunlu olur, olay yazılmaz |

**Savaşın olguları ve sözler.** Bir savaşın olguları sözleri tek tek sınamaz. Savaş sonunun 5. adımındaki olguların hepsi yazıldıktan sonra her açık söz için, `politics.promises` sırasıyla, önce `broken_by_facts`, sonra `kept_by_facts` bir kez bakılır (`voyage.json` `promise_resolution`). Savaş dışındaki tek olguda da önce bozan, sonra tutan listeye bakılır. `kept_when` koşulu her vardiyanın ve her liman uğrağının sonunda sınanır; uğrağın sonu kalkıştır, hesap kapatılıyorsa `SettleAccounts` kabulünün başıdır.

**Tip kuralları.**

- İçerik kimliği `StableId` tipidir: küçük harf, rakam, alt çizgi, nokta. Çalışırken doğan kimlik `InstanceId` tipidir: `StableId`, `#` ve sayı. Karşılaştırma her zaman ordinal'dir.
- Sözlük benzeri alanlar `StableMap<T>` kullanır. `ImmutableSortedDictionary` doğrudan kullanılmaz; varsayılan sıralaması bilgisayarın diline bağlıdır.
- Para ve gövde gibi sayılar `int` veya `long`'dur, toplama denetimlidir (`checked`). Sınıra takılan değer sessizce taşmaz.
- İki durumun eşitliği C# kayıt eşitliğiyle değil, kanonik özetle karşılaştırılır. Dizi alanları kayıt eşitliğinde yanıltır.
- Ekranda görünen metin durumda tutulmaz; yalnızca kimlik ve parametre tutulur. Tek istisna oyuncunun yazdığı kaptan adıdır: en çok 24 karakter, App tarafından NFC biçimine çevrilmiş.

### Çalışırken doğan kimlikler

İki programcının aynı kimliği üretmesi gerekir; kimlik durum özetine girer. İki tür vardır.

| Tür | Biçim | Örnek |
|---|---|---|
| Desteye giren kart | `<kart kimliği>#<n>`. `n`, o kartın bu turda desteye kaçıncı girişi olduğudur; çıkan kartın numarası yeniden verilmez | `card.brace#2` |
| Geri kalan her şey | `<tür>#<s>`. `s`, onu doğuran olayın `Sequence` değeridir, altı haneye sıfırla tamamlanır | `lot#000412` |

- Türler: `lot`, `obligation`, `account`, `transaction`, `fact`, `receipt`, `belief`, `grievance`, `event`, `scene`, `contact`, `battle`, `offer`, `challenge`, `vote`, `proposal`, `article`, `revision`, `snapshot`, `term_source`, `terms`, `wound`, `scheduled`, `commitment`.
- Bir olay aynı türden birkaç şey doğurursa ikinciden başlayarak sona `.2`, `.3` eklenir.
- **Maddelerde** `transaction`, `revision` ve `snapshot` kimliği, o `transaction_id` değerini taşıyan ilk olayın sırasını alır: kuruluşta ilk `ArticleInstanceAdopted`, oylamada `ArticleBallotResolved`. Kuruluşun altı olayı tek işlemdir; bir oylamanın Madde olayları tek işlemdir; `ChallengeElectorateLocked` ile `ChallengeResolved` tek işlemdir. Öbür her Madde ve meydan okuma olayı kendi işlemidir. `article` kimliği kendi `ArticleInstanceAdopted` olayının sırasını alır; `ArticleBallotResolved` bu kimliği önceden yazar.
- **Görüntünün terimleri** `term_source#<görüntünün sırası>` olur; `semantic_term_id` sırasıyla ikinciden başlayarak `.2`…`.13` eklenir.
- **Kilitlenen projeksiyonlar.** `Account.projection` içindeki `snapshot_id` ile `Challenge.projection` içindeki `id`, `terms#<onu doğuran olayın sırası>` olur (`AccountOpened`, `ChallengeActivated`). `source_article_id` aynı kimliğin `.2` eklisidir. Yaralı projeksiyonu durumda durmaz, kimliği hiçbir olaya yazılmaz.
- **İhlal kaydı.** `PoliticalFactInstanceV2` kaydının `id` alanı, `ArticleViolationRecorded` olayındaki `fact_instance_id` değeridir: `fact#<o olayın sırası>`. `source_event_id` ile `causation_id`, ihlale yol açan olgunun `fact_instance_id` değerini yazar. `evidence_ids` saklamada `fact.prize_concealed` olgularının `fact_instance_id`, rüşvette defter kaydının `transaction_id` değerleridir.
- Söz ayrı kimlik almaz: aynı söz bir turda bir kez açık olabilir, kimliği içerikteki `promise.*` kimliğidir.
- Sıfırla tamamlama, kimlik sırasını doğuş sırasıyla aynı yapar. "Kimlik sırası" ve "en eski önce" diyen her kural bu yüzden aynı sonucu verir.
- Köken seçimi `RunStarted` olayının içinde yapıldığı için ilk olayın sıra numarası 1'dir.

### Durum alanları

Tablo durumun tamamıdır. Tabloda olmayan alan durumda da yoktur (M1-10 testi); yeni alan ancak buraya satırıyla birlikte eklenir. Kanonik JSON'daki yol, ilk sütunun önüne `run.` konarak okunur: `ship.hull` alanı `run.ship.hull` olur. Evre kayıtları `phase` altındadır.

**Nasıl okunur.** `?` boş kalabilir demektir ve boşken `null` yazılır. `[T]` sıralı dizi, `{id: T}` kimlik sırasıyla yazılan sözlüktür. `id` içerik kimliği, `iid` çalışırken doğan kimliktir. "Başlangıç" sütununda dosya adı varsa değer oradan okunur. "Yazan" sütunu alanı değiştiren komut ya da adımdır.

**Türetilen değer durumda tutulmaz:** Baskı aşaması, kademe eşiği, oy tahmini, hizmet düzeyi, kullanılan ambar yeri, ganimetle giden tayfa, borcun ve alacakların toplamı, uygun olaylar listesi. Hepsi her okunuşta aşağıdaki alanlardan hesaplanır.

**Kök**

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `schema_version` | int | 1 | Yalnızca göç |
| `rules_version` | int | Kod sabiti | Yalnızca yeni sürüm |
| `run_id` | string | `RunId` formülü | — |
| `revision` | int | 0 | Her kabul, +1 |
| `next_event_sequence` | int | 1 | Her olay, +1 |

**`options`** (`RunOptions`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `options.seed` | hex16 | `StartRun` | — |
| `options.difficulty_id` | id | `StartRun` | Liman varışı, düşürme istenmişse |
| `options.lower_difficulty_requested` | bool | `false` | `LowerDifficulty` yazar, liman varışı siler |
| `options.oath_order` | int 0–4 | `StartRun` | Liman varışı, düşürme istenmişse 0 olur |
| `options.ironman` | bool | `StartRun` | — |
| `options.unlocked_ids` | [id] | `StartRun` | — |
| `options.first_run` | bool | `StartRun` | — |
| `options.previous_origin_id` | id? | `StartRun` | — |
| `options.seen_events.previous_run`, `.two_or_three_runs_ago`, `.ever` | [id] | `StartRun` | — |
| `options.seen_scenes.previous_run`, `.ever` | [id] | `StartRun` | — |
| `options.previous_lead_ids` | [id] | `StartRun` | — |

**`captain`** (`CaptainState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `captain.background_id` | id | `StartRun` | — |
| `captain.name` | string? | `null` | `ChooseCaptainDetail` |
| `captain.pronouns` | `they`, `she`, `he`? | `null` | `ChooseCaptainDetail` |
| `captain.portrait_id` | id? | `null` | `ChooseCaptainDetail` |
| `captain.ambition_id` | id? | `null` | `ChooseCaptainDetail` |

**`calendar`** (`CalendarState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `calendar.voyage` | int | 0 | Kalkış, +1. Süren ya da son biten seferin sırasıdır |
| `calendar.voyages_completed` | int | 0 | Liman varışı, +1. Teslimle dönülen son sefer sayılmaz |
| `calendar.watch` | int | 0 | `BeginWatch`, +1 |
| `calendar.port_calls` | int | 0 | Liman uğrağı açılınca, +1; Nassau'daki ilk uğrak 1'dir |

**`ship`** (`ShipState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `ship.hull`, `ship.rigging`, `ship.readiness`, `ship.powder` | int | `economy.json` `opening`, sonra köken | Savaş sonu, onarım, alım, buyruk, emir, etkiler, varış (Hazırlık) |
| `ship.provisions` | int | Aynı | Vardiya, `BuySupply`, etkiler |
| `ship.crew` | int | Aynı | Savaş sonu, `RecruitCrew`, `TreatInjury`, varışta dönenler, açlık, etkiler. Ganimetteki tayfa bu sayının içindedir |
| `ship.maximum.hull`, `.rigging`, `.crew`, `.readiness`, `.powder`, `.provisions`, `.cargo_capacity_units` | int | `economy.json` `ship_limits` | `InstallEquipment`, `ReplaceFlagship` |
| `ship.equipment.battery`, `.sails`, `.hull`, `.cabin` | id? | `null` | `InstallEquipment` |
| `ship.wounded` | [Wound] | [] | Savaş sonu, `injury` etkisi; varış ve `TreatInjury` siler |
| `Wound.wound_id` | iid | — | Kaydı doğuran olay |
| `Wound.grade` | `treatment`, `incapacitation` | — | Aynı; `aftermath.tend_wounded` hafifletir |
| `Wound.returns_at_port_call` | int | uğrak + `return_to_duty_port_calls` | Aynı |
| `ship.recruits_until_port_call` | int? | `null` | `RecruitCrew` ve adam toplayan çıkışlar sıradaki uğrağı yazar. Dolana kadar "yeni katılan var" sayılır |
| `ship.starving_watches` | int | 0 | Vardiya: Erzak 0 ise +1, değilse 0 |
| `ship.last_hunger_watch` | int? | `null` | `fact.hunger` yazılınca |

**`company`** (`CompanyState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `company.accounts` | {id: int} | `opening`; kalan hesaplar 0 | Yalnızca `LedgerTransactionPosted`. Anahtarlar: defterin `persisted` hesapları ve `captain.concealed_hoard` |
| `company.lots` | [AssetLot] | [] | Ganimet, yük, donanım bulma; satış, kayıp ve bırakma siler |
| `AssetLot.lot_id` | iid | — | Kaydı doğuran olay |
| `AssetLot.lot_kind` | `cargo`, `prize_vessel`, `equipment`, `coin`, `valuables`, `supplies` | — | Aynı |
| `AssetLot.holder_account_id`, `.status` | id | `ship.*` hesabı, `held` | Defter kaydı. Donanım lotu ambarda da takılıyken de `ship.installed_equipment` hesabındadır; takılınca `status` `installed` olur, yerine yenisi takılınca lot silinir |
| `AssetLot.quantity`, `.capacity_units`, `.appraised_value` | int | — | Kısmi satış azaltır |
| `AssetLot.source_prize_id`, `.source_fact_instance_id` | iid? | — | — |
| `AssetLot.cargo_class`, `.enemy_id`, `.equipment_id` | id? | — | — |
| `AssetLot.tier` | kademe? | — | — |
| `AssetLot.tow_fee`, `.prize_crew_hands` | int | tekne dışında 0 | — |
| `company.obligations` | [Obligation] | `economy.json` `opening.debt` | Borç, alacak ve ödemeler; kapanan silinir |
| `Obligation.obligation_id` | iid | — | Kaydı doğuran olay |
| `Obligation.obligation_kind` | `debt`, `injury_claim` | — | — |
| `Obligation.claimant_id` | id | — | — |
| `Obligation.due_port_call` | int | Borçta uğrak + kredi vadesi; yaralı alacağında, denizde de limanda da `calendar.port_calls` + 1 | Uğrak sayısı buna ulaşınca vadesi gelmiştir |
| `Obligation.original_amount`, `.paid_amount`, `.remaining_amount` | int | — | Ödeme; geciken borcun büyümesi |
| `Obligation.wound_id` | iid? | — | — |
| `company.account` | Account? | `null` | `AccountOpened` yazar, `AccountDivided` siler |
| `Account.account_id`, `.article_snapshot_id` | iid | — | Hesap açılınca kilitlenir |
| `Account.opened_watch`, `.article_set_revision` | int | — | Aynı |
| `Account.projection` | beş alanlı kayıt | Maddeler sözleşmesi 9.1 | Aynı |
| `Account.booked` | int | 0 | Hesaba yazılan satış ve ücret sayısı |
| `Account.gross_proceeds` | int | 0 | Hesaba yazılan satış ve ücretin toplamı. `conceal` bunu okur; liman masrafı okumaz, o `PortContext.proceeds` alanına bakar |
| `company.concealment.evidence` | int | 0 | `conceal` +1; ortaya çıkınca 0 |
| `company.concealment.fact_instance_ids` | [iid] | [] | Aynı |
| `company.concealment.payments_made` | int | 0 | `AnswerConcealmentPrice` `pay` |
| `company.concealment.silenced` | bool | `false` | Ödeme `true`, yeni saklama `false` |
| `company.concealment.grace_until_watch` | int? | `null` | Fiyat söylenince vardiya + `grace_watches`; defteri tutan görevde değilken her vardiya +1. Vardiya sayısı buna ulaşınca dolar. Ödeme, saklamanın ortaya çıkması ve kuralın yeniden tuttuğu denetim `null` yapar (`economy.json` `warning.reset_rule`) |
| `company.concealment.grace_port_passed` | bool | `false` | Fiyattan sonraki ilk varış. Süre, ikisi de dolunca biter. Yukarıdaki üç durumda yeniden `false` olur |
| `company.voyages_without_division` | int | 0 | Hesap masası kapanınca ya da atlanınca: bölüşme olduysa 0, olmadıysa +1. Kurucu uğrak sayılmaz |

**`deck`** (`DeckState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `deck.cards` | [DeckCard] | `cards.json` `decks.starter`, dosya sırası, kopyalar art arda; sonra geçmişin kart değişikliği | Kart olayları; yeni kart sona eklenir |
| `DeckCard.card_instance_id` | iid | — | — |
| `DeckCard.definition_id` | id | — | — |
| `DeckCard.upgraded` | bool | `false` | `ServiceCombatDeck` |
| `DeckCard.linked_equipment_id` | id? | `null` | `InstallEquipment` |
| `deck.copies_made` | {id: int} | başlangıç destesi | `CardAdded` |
| `deck.training` | int | `progression.json` `training.start` | Reddedilen teklif, talim işleri, `ServiceCombatDeck` |
| `deck.offers_without_uncommon` | int | 0 | `CardOffered` |
| `deck.officer_cards_offered` | [id] | [] | Zabit sahnesi |

**`articles`** (`ArticlesState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `articles.article_set_id` | string | `article_set.player_company` | — |
| `articles.revision` | int | 0, kuruluşta 1 | Kuruluş ve her sonuçlanan oylama |
| `articles.revision_id` | iid? | `null` | Aynı |
| `articles.instances` | [ArticleInstance], bölüm sırasıyla beş | [] | Kuruluş, geçen oylama |
| `ArticleInstance.article_instance_id`, `.definition_id`, `.adopted_watch` | iid, id, int | — | — |
| `articles.last_ballot_watch_by_category` | {id: int} | {} | Sonuçlanan oylama |
| `articles.last_ballot_port_call` | int? | `null` | Aynı |
| `articles.proposal` | ArticleProposal? | `null` | Yedi alanı Maddeler sözleşmesi 5'tedir |
| `articles.snapshots` | [ArticleSetSnapshotV1] | [] | Son görüntü ile açık hesabın ve süren meydan okumanın kilitlediği görüntüler; ötekiler silinir |
| `articles.crew_proposals_made` | int | 0 | Mürettebatın `ArticleProposed` olayı |
| `articles.last_breach_watch` | int? | `null` | `ArticleViolationRecorded` |

**`politics`** (`PoliticsState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `politics.pillars.fairness`, `.fortune`, `.courage`, `.seamanship` | int −5…5 | `politics.json` `pillars`, zorluk ve geçmiş | Olgular, `pillar` etkisi, sönme |
| `politics.pillars_changed` | [id] | [] | Sütun değişince eklenir, varışta boşalır |
| `politics.trust` | {id: int −5…5}, beş kişi ve üç grup | `trust_start`, zorluk ve geçmiş | Olgular, `trust` etkisi, kayma, söz, dert |
| `politics.crew` | {id: CrewMember} | beş kişi | — |
| `CrewMember.state` | `healthy`, `incapacitated`, `dead` | `healthy` | Savaş sonu; vardiya başında dönüş |
| `CrewMember.hits` | int | 0 | Savaş sonu |
| `CrewMember.returns_at_watch` | int? | `null` | Aynı |
| `CrewMember.arc_step` | int 0–3 | 0 | Yay sahnesinin sonu |
| `CrewMember.scenes_played` | int | 0 | Her sahne |
| `CrewMember.last_scene_watch` | int? | `null` | Aynı |
| `politics.lead_ids` | [id], en çok iki | [] | Köken birinciyi, 2. seferi kapatan varış ikinciyi; aynı kabulde `flag.arc_lead_*` da yazılır |
| `politics.last_speaker_id` | id? | `null` | Her sahne |
| `politics.grievances` | [Grievance] | [] | `grievance` etkisi, olgular; kapanan silinir |
| `Grievance.grievance_id`, `.definition_id`, `.owner_id` | iid, id, id | — | Sahip görevden düşünce grup yazılır |
| `Grievance.severity` | int 1–5 | — | Tekrar, vade, sönme, cevap |
| `Grievance.stage` | sözleşmedeki aşamalar | `forming` | Dilekçe, cevap |
| `Grievance.created_watch`, `.deadline_watch`, `.last_cause_watch` | int | — | — |
| `Grievance.frozen_by_promise_id` | id? | `null` | Dilekçeye söz verilince. Dolu iken vade işlemez; söz bozulunca dert eski vadesiyle sürer, geçmişse sıradaki vade sınamasında kaçmış sayılır. Dertler sözlerden önce sınandığı için bu, sonraki vardiyanın başıdır |
| `Grievance.heard_at_severity` | int | 0 | Cevap ya da ret: dilekçenin geldiği andaki şiddet. Retin +1'i sonra işler |
| `Grievance.known_to_player` | bool | `false` | Dilekçe ya da `forming_grievance` gözlemi. O ana kadar ekran yalnızca bir işaret gösterir (`06` Bölüm 4) |
| `Grievance.fact_instance_ids` | [iid] | — | Aynı sebebin her tekrarı |
| `Grievance.pending_resolution_id` | ad? | `null` | `RespondToPetition`: ikinci yarısı sonraki bölüşmede işleyen cevap (`restore_and_waive`). Bölüşme, tutum ne olursa olsun siler |
| `politics.promises` | [Promise], en çok iki | [] | Seçenek, dilekçe cevabı, son hamle; sonuçlanınca silinir |
| `Promise.promise_id`, `.beneficiary_id`, `.source_id` | id | — | — |
| `Promise.made_watch`, `.deadline_watch` | int | — | — |
| `Promise.grievance_id`, `.resolution_id` | iid?, ad? | `null` | Dilekçeye verilen sözde bağlı dert ve çözüm kimliği |
| `politics.promise_history` | {id: {`kept`: int, `broken`: int}} | {} | `PromiseResolved` |
| `politics.challenge` | Challenge? | `null` | Uyarı yazar; son seferin güven sınavında oylama gerekiyorsa kaydı o anda `ChallengeActivated` açar ve aynı kabulde şartları kilitler; geri çekilme ve oylama siler. Son onayda yazılan uyarı (`closing_warning`) kayıt açmaz, alan `null` kalır |
| `Challenge.challenge_id`, `.challenger_id`, `.cause_grievance_id` | iid, id, iid? | — | Oy günü rakip yeniden seçilebilir |
| `Challenge.forced` | bool | — | `fact.surrendered_again`. Zaten süren bir meydan okuma varsa yenisi açılmaz, onun bu alanı `true` olur: rakip artık geri çekilemez (`politics.json` `challenge.forced_rule`) |
| `Challenge.stage` | `challenge_pending`, `active`, `deferred_for_combat`, `electorate_locked` | `challenge_pending` | Akış |
| `Challenge.warned_watch`, `.earliest_vote_watch` | int | — | Olağan uyarıda `earliest_vote_watch` = `warned_watch` + `warning_watches`. Güven sınavında açılan kayıtta ikisi de o vardiyadır |
| `Challenge.article_snapshot_id`, `.projection` | iid?, üç alanlı kayıt? | `null` | Etkinleşme |
| `Challenge.last_actions` | [{`last_action_id`, `target_id`}] | [] | `RespondToChallenge` |
| `Challenge.score_bonuses` | {id: int} | {} | Aynı |
| `politics.term_number`, `politics.challenges_in_term` | int | 1, 0 | Dönem `politics.json` `challenge.term_voyages` dolunca döner; sonuçlanan oylama |
| `politics.last_challenge_watch` | int? | `null` | Sonuçlanan oylama |
| `politics.facts` | [FactInstance] | [] | Her `FactEmitted`; yalnızca `fact.*` olgular |
| `FactInstance.fact_instance_id`, `.fact_id`, `.watch`, `.visibility`, `.witness_ids`, `.source_id`, `.beneficiary_id` | iid, id, int, ad, [id], id, id? | — | — |
| `politics.article_violations` | [PoliticalFactInstanceV2] | [] | `ArticleViolationRecorded`. Alanları Maddeler sözleşmesi 8.3'tedir |
| `politics.receipts` | [Receipt] | [] | `FactObserved`. `public` olgu için alındı yazılmaz: gemideki herkes aynı anda öğrenir. Tek istisna Madde ihlalidir: `public` olsa da her tanık ve oyuncu birer alındı alır (Maddeler sözleşmesi 8.3) |
| `Receipt.receipt_id`, `.fact_instance_id`, `.observer_id`, `.channel`, `.delivery_watch`, `.source_id`, `.source_receipt_id`, `.player_visible`, `.fidelity`, `.claim`, `.canonical_evidence` | siyaset sözleşmesindeki tipler | — | `claim` söylenti ve Madde ihlali dışında `null`dır |
| `politics.beliefs` | [BeliefRecord] | [] | `BeliefChanged`. 1.0 içeriği inanç yazmaz; alan sözleşmenin kaydı içindir |

`debt`, `fear` ve `closeness` ilişkileri durumda tutulmaz; `politics.json` `unused_relationship_fields` gereği 0 sayılır.

**`pressure`** (`PressureState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `pressure.value` | int 0–20 | `pressure.json` `start`, zorluk, geçmiş | `PressureChanged` |
| `pressure.loose_witnesses` | int | 0 | Kaçan ya da salınan gemi +1; susturma −1; uğrak bitince 0 |
| `pressure.extra_voyages` | int | 0 | Hesap kapatılabilirken yapılan her kalkış |
| `pressure.pardon_used` | bool | `false` | `port_action.seek_pardon` |

**`world`** (`WorldState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `world.last_port_id` | id | `port.nassau` | Liman varışı |
| `world.known_demand_port_ids` | [id] | [] | Varış, 3. düzey haber, `port_market` gözlemi |

**`schedule`** (`ScheduleState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `schedule.bag` | {id: int}, dört tür | `voyage.json` `watch_scheduler.bag` | `BeginWatch` |
| `schedule.bag_debt` | {id: int} | 0 | Pulsuz gelen zorunlu sonuç |
| `schedule.locked_next_outcome` | id? | `null` | `next_watch_sign` gözlemi, sıradaki türü torbadan çektiyse yazar; o vardiyayı öncelikli bir iş zaten belirliyorsa ve son seferde alan `null` kalır. Sıradaki vardiya siler. Pulu kilitlenirken torbadan düşmüştür, ikinci kez düşmez; o vardiyayı öncelik sırasında üstte duran bir iş alırsa kilit düşer, pul torbaya döner |
| `schedule.items` | [ScheduledItem] | [] | `schedule` etkisi, yay adımı, Harrow'un dönüşü; gelen ya da düşen silinir |
| `ScheduledItem.scheduled_id`, `.scheduled_kind`, `.content_id` | iid, ad, id | — | — |
| `ScheduledItem.source_id`, `.chain_id` | id, id? | — | — |
| `ScheduledItem.earliest_watch`, `.latest_watch` | int | — | `after_watches`, `schedule_window_watches`. Oyunun kendisinin sıraladığı sonraki yay adımında, içerik başka sayı yazmadıysa, 3 vardiya (`voyage.json` `crew_scene_selector.spacing`) |
| `schedule.chains` | {id: {`step`: int, `opened_voyage`: int}} | {} | Yalnızca açık zincirler |

**`flags`** (`FlagState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `flags.values` | {id: bool ya da int} | {} | `FlagChanged`. Yazılmamış bayrak `false` okunur |

İçeriğin yalnızca okuduğu, oyunun kendisinin yazdığı bayrakların tam listesi `SCHEMA.md` 3.3'tedir. Bunlardan `flag.purse_hidden`, tam olarak `captain.concealed_hoard` 0'dan büyükken `true` olur: keseyi 0'dan çıkaran ya da 0'a indiren `LedgerTransactionPosted` olayının hemen ardından `FlagChanged` yazılır (`cause_kind` `concealment`).

**`rng`** (`RngState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `rng.world`, `rng.event_selection`, `rng.crew`, `rng.loot` | {`state`: hex16, `inc`: hex16, `draws`: int} | TK-05 türetmesi | Zar çeken kabul |
| `rng.combat` | aynı ve `battle_number`: int | `battle_number` 0 iken üçü 0 | Savaş kurulunca yeniden türetilir |

**`history`** (`HistoryState`)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `history.events_seen` | {id: {`count`: int, `last_watch`: int}} | {} | `EventDrawn` |
| `history.event_families` | [id], gelme sırasıyla | [] | Aynı |
| `history.scenes_played`, `history.contacts_met` | [id] | [] | Sahne ve temas |
| `history.observations_used` | [id] | [] | `ObservationReported` |
| `history.observation_kind_watch` | {id: int} | {} | Aynı |
| `history.echo_flags_waiting` | [id] | [] | `flag.echo_*` ilk kez `true` olunca; gözlem siler |
| `history.recovery_exits_used` | {id: int} | {} | `ChooseRecoveryOption` |
| `history.battles_fought` | int | 0 | Tam savaş bitince |
| `history.last_battle_escaped` | bool | `false` | Aynı |
| `history.surrenders` | int | 0 | Aynı |
| `history.cold_voyages` | int | 0 | Varış |
| `history.dead` | int | 0 | `DeathsRecorded` |
| `history.stances_used` | {id: int} | {} | `AccountDivided` |
| `history.promises_resolved` | [{`promise_id`, `beneficiary_id`, `result`, `watch`}] | [] | `PromiseResolved` |
| `history.votes` | [VoteRecord] | [] | `VoteResolved`; alanları o olayın yüküdür |

**Evre kayıtları** (`phase` altında; her evre ayrıca `kind` ve `pending` taşır)

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `BootstrapPhase.origin_template_id` | id | `StartRun` çekilişi | — |
| `BootstrapPhase.decision_index` | int | 0 | `ChooseOriginOption` |
| `PortContext.port_id` | id | Varış | — |
| `PortContext.step` | `arrival`, `account`, `scene`, `crew_proposal`, `actions`, `settlement` | `arrival` | Limanın sırası. Ara karardan nereye dönüleceğini bu alan söyler. `crew_proposal` 4, 4b ve 4c'yi kapsar: Madde cevabından sonra 4b'den, yakalama teklifinin cevabından sonra 4c'den sürer |
| `PortContext.captain_actions_left` | int | `port.captain_actions`; geçiş seferinden sonra +1 | Kaptan işleri, `stay_a_day` |
| `PortContext.services_used` | {id: int} | {} | Satış, onarım, alım, tayfa, tedavi |
| `PortContext.actions_done` | {id: int} | {} | Kaptan işleri |
| `PortContext.free_treatments_left` | int | Baptiste görevdeyse `port_action.treat_wounded` içindeki bedelsiz sayı, değilse 0 | `TreatInjury` |
| `PortContext.points_repaired` | int | 0 | `RepairShip`, karina |
| `PortContext.divided` | bool | `false` | `AccountDivided` |
| `PortContext.proceeds` | int | 0 | Bu uğrağın geliri: varıştaki iş ücreti, `SellCargo` ve hesap kapatmanın satışları. Masraf ödenince 0 |
| `PortContext.tow_fees` | int | 0 | Bu uğrakta satılan teknelerin `AssetLot.tow_fee` toplamı. Masraf ödenince 0 |
| `PortContext.removals_done` | int | 0 | `ServiceCombatDeck` |
| `PortContext.armourer_offers` | [id] | [] | `port_action.armourer` |
| `PortContext.proposals` | [VoyageProposal], üç | [] | `VoyagesProposed` |
| `VoyageProposal.slot`, `.objective_id`, `.region_id`, `.destination_port_id` | int, id, id, id | — | — |
| `VoyageProposal.base_watches`, `.contact_percent` | int | — | — |
| `VoyageProposal.tags` | [ad] | — | — |
| `VoyageProposal.variants` | [ad] | — | 1. seferde kapalı duran biçim de listededir (`first_voyage`) |
| `VoyageProposal.fixed_tier`, `.fixed_income` | ad?, int? | `null` | İlk gereken anda çekilip kilitlenir: haber, `lead`, gözlem, temas, sefer sonu |
| `PortContext.redraw_used` | bool | `false` | `RedrawProposal` |
| `PortContext.chosen_voyage` | {`slot`: int, `variant`: ad}? | `null` | `ChooseVoyage` |
| `PortContext.recoveries_answered` | [id] | [] | `ChooseRecoveryOption` |
| `PortContext.settlement` | Settlement? | `null` | `SettleAccounts` |
| `Settlement.step` | int 1–8 | 1 | Hesap kapatmanın adımları |
| `Settlement.scenes_left`, `.grievances_left`, `.promises_left` | [id ya da iid] | [] | 6. adım |
| `VoyageContext.charter` | `OrdinaryCharter` ya da `FinalCharter` (`exit_plan_id`: ad, `commitment_id`: iid) | Kalkış, `CommitFinalVoyage` | — |
| `VoyageContext.objective_id`, `.region_id`, `.origin_port_id`, `.destination_port_id` | id | Seçilen öneri | — |
| `VoyageContext.variant` | ad | Seçilen öneri | — |
| `VoyageContext.tags` | [ad], kimlik sırasıyla | Öneri ve rota biçimi | `command.change_heading` |
| `VoyageContext.watches_planned`, `.watches_done` | int | Kalkış, 0 | Buyruklar; her vardiya. Son seferi bitirmez, onu `final_slots` bitirir |
| `VoyageContext.lay_low` | bool | `DepartPort` | — |
| `VoyageContext.fixed_tier` | ad? | Seçilen önerinin `fixed_tier` değeri | Kalkışta kopyalanır; `command.search_for_sail` eklediği temasın `tier` alanına bunu yazar |
| `VoyageContext.planned_contact` | PlannedContact? | Kalkış | Temas gelince silinir |
| `PlannedContact.tier`, `.contact_id`, `.value_place` | ad?, id?, int? | `null` | İlk gereken anda çekilir |
| `PlannedContact.start_level`, `.start_position` | int | 1, 0 | `shadow_lane`, `lead` |
| `PlannedContact.forced_next` | bool | `false` | `command.search_for_sail` |
| `VoyageContext.patrol_contact` | PlannedContact? | Kalkışta 5. aşama ise `tier` değeri `patrol` olan kayıt, değilse `null` | Devriye gelince silinir; `contact_ahead` gözlemi, `command.search_for_sail` ve `command.shadow_lane` bu kayda da yazar |
| `VoyageContext.contacts_happened` | int | 0 | Temas |
| `VoyageContext.outcomes` | [ad] | [] | Her vardiya; süzgeçler okur |
| `VoyageContext.commands_used` | [id] | [] | Buyruklar |
| `VoyageContext.next_event_family` | id? | `null` | `search_coast`, batık arama |
| `VoyageContext.income` | int? | `null` | Ücretli işin çekilen geliri |
| `VoyageContext.fee_lost`, `.battle_or_prize`, `.short_rations_written` | bool | `false` | Temas sonucu; vardiya |
| `VoyageContext.final_slots` | [ad] | `voyage.json` `final_voyage.slots` | Yalnızca son seferde dolu; her vardiya baştaki sırayı alır |
| `VoyageContext.opening_fire_pending` | bool | Son seferde `true` | İlk avcı ya da son avın peşine düşmek |
| `VoyageContext.opening_fire` | {`hull`, `rigging`: int}? | `CommitFinalVoyage`, çıkışın Baskı etkisinden sonraki aşama ve o günkü zorlukla; olağan seferde `null` | Bir daha değişmez: Baskı ilk avcıdan önce oynasa da bu sayılar uygulanır |
| `VoyageContext.final_prize_value` | int | 0 | Son seferde alınan ve gemide kalan ganimet; `final_score` okur |
| `ContactContext.contact_instance_id`, `.contact_id`, `.enemy_id` | iid, id? (yalın temasta `null`), id | Temas görülünce | — |
| `ContactContext.tier`, `.stance`, `.source` | ad | Aynı | — |
| `ContactContext.identification_level` | int 1–2 | `PlannedContact` | `shadow` |
| `ContactContext.start_position` | int | Aynı | `signal` |
| `ContactContext.shadow_used`, `.signal_used` | bool | `false` | Emirler |
| `ContactContext.appraised_value` | int? | `null` | 2. düzeyde, en geç gemi alınınca ya da batınca |
| `AftermathContext.contact` | ContactContext | Savaş | — |
| `AftermathContext.record` | `conditions.json` `aftermath.state_paths` alanlarının tümü | Savaş | — |
| `AftermathContext.wound_ids`, `.permanent_losses` | [iid], int | Savaş | Emir |
| `AftermathContext.hit_crew_id` | id? | Savaş | — |
| `AftermathContext.prize` | {`value`, `vessel_value`, `cargo_value`, `cargo_units`, `units_that_fit`: int; `cargo_class`, `band`: ad}? | Savaş | Ganimet kararı siler |
| `PoliticsContext.slot` | `port_guaranteed`, `watch`, `meet_officer`, `settlement`, `final` | Sahne seçilince | — |
| `PoliticsContext.scene_id`, `.scene_instance_id` | id?, iid? | Aynı | — |
| `PhaseReturn.kind`, `.context` | `port` ya da `voyage`; o evrenin kaydı | Geçişte | — |
| `RunOutcome.result`, `.loss_reason` | `victory`, `loss`; `sunk_in_combat`, `deposed_by_vote`? | Tur bitince | — |

**Bekleyen kararların alanları.** `pending` kaydı `kind` alanında kararın adını, yanında yalnızca şunları taşır. Bağlam zaten evrenin kendi kaydındadır.

| Karar | Alanlar |
|---|---|
| `CaptainDetailPending` | `detail_id`: ad |
| `OriginOptionPending` | `event_instance_id`: iid; `decision_id`: ad |
| `FoundingArticlesPending` | `definition_ids`: [id] |
| `PortAccountPending`, `PortActionPending`, `DivisionStancePending`, `BeginWatchPending`, `QuietCommandPending`, `CombatPlanPending` | yok |
| `ConcealmentPricePending` | `price`, `trust_needed`: int |
| `ArticlePositionPending` | `proposal_id`: iid |
| `CardOfferPending` | `offer_id`: iid; `source`: ad; `card_ids`: [id]; `removal`: `none`, `allowed`, `required`; `aftermath`: AftermathContext? |
| `RecoveryPending` | `recovery_id`, `scene_id`: id; `place`: `port`, `sea` |
| `PromiseSettlementPending` | `promise_id`: id |
| `FinalExitPending` | `exit_plan_ids`: [ad]; `requirements_waived`: bool (hiçbir çıkış tutmadığı için `long_water` koşulsuz açıldıysa) |
| `EventOptionPending` | `event_instance_id`: iid; `event_id`: id; `participants`: {rol: id}; `values`: {ad: int ya da id} |
| `ContactOrderPending` | `contact`: ContactContext |
| `AftermathPending`, `PrizeDispositionPending` | `aftermath`: AftermathContext |
| `DialoguePending` | `scene_instance_id`: iid |
| `PetitionPending` | `grievance_id`: iid |
| `ChallengePending` | `challenge_id`: iid |

**`BattleState`**

Kural kitabı bölüm 3'teki alanların kayıttaki adlarıdır. Üst sınırlar kurulumda alınır.

| Alan | Tip | Başlangıç | Yazan |
|---|---|---|---|
| `battle_id`, `battle_number` | iid, int | Kurulum | — |
| `mode`, `role` | `battle`, `chase`; `pursue`, `evade`? | Temas emri | — |
| `contact` | ContactContext | Temas | — |
| `turn`, `step` | int | 1, 5 | Tur; karar anında adım hep 5'tir |
| `player.hull`, `.rigging`, `.crew`, `.readiness`, `.powder` ve her birinin `_max` alanı | int | `ship.*`; Tayfada ganimettekiler düşülür | Etkiler |
| `player.command`, `player.command_max` | int | 0, 3 | 3. adım, işleme |
| `player.escape_progress`, `player.sunk` | int, bool | 0, `false` | Etkiler |
| `player.control`, `player.disposition` | {`controller`, `status`}, ad | `player`, `free`; `engaged` | Teslim, ele geçirme |
| `enemy.profile_id` | id | Temas | — |
| `enemy.hull`, `.rigging`, `.crew`, `.resolve` ve her birinin `_max` alanı | int | Düşman profili; Gövdede zorluk ve yemin, yukarı yuvarlanır | Etkiler |
| `enemy.escape_progress`, `enemy.sunk`, `enemy.control`, `enemy.disposition` | oyuncudaki gibi | 0; doğrudan saldırılan avda 1 | Etkiler |
| `enemy.intent_id`, `enemy.intent_cursor` | id, int | Seçim kuralı | 13. adım |
| `enemy.branch_last_turn` | {id: int} | {} | Huy seçilince |
| `combat.range`, `combat.position` | ad, int −3…3 | Profil, temas emri, donanım | Etkiler |
| `combat.prize_integrity`, `combat.prize_integrity_max` | int | Profil | Etkiler |
| `combat.pending_surrender_offer`, `combat.accepted_surrender` | kural kitabı 11'deki kayıt? | `null` | Teslim akışı |
| `zones.deck`, `.hand`, `.queue`, `.discard`, `.exhaust` | [iid] | Desteden kurulur ve karılır | Kart olayları. `deck` dizisinin 0. sırası üstteki karttır |
| `zones.set_aside` | [iid] | Görevde olmayan zabitin kartı | — |
| `queue_origins` | {iid: int} | {} | Kartın eldeki eski yeri |
| `planning_system_order`, `committed_system_order` | kural kitabı 7'deki kayıt? | `null` | Planlama, işleme |
| `paid_costs` | [{`instance_id`, `command`, `powder`}] | [] | İşleme; 13. adım boşaltır |
| `conditions` | [{`condition_id`, `turns_left`: int}] | [] | `apply_condition`, `clear_condition` |
| `prevention_pools` | [{`source_id`, `instance_id`, `pool_kind`, `targets`, `remaining`, `priority`}] | [] | Etkiler |
| `turn_limits.command_refresh`, `.hand_size`, `.player_escape_cap`, `.enemy_escape_cap` | int | 2. adım | Yalnızca 2. adım; tur boyunca sabit |
| `turn_limits.player_escape_gained`, `.enemy_escape_gained` | int | 0 | Kart ve niyet kaynaklı Kaçış |
| `turn_limits.forbidden_tags` | [ad] | 2. adım | Aynı |
| `reshuffle_epoch` | int | 1 | Her yeniden karıştırma |
| `officers_played` | [id], son çözülen sonda | [] | Zabit kartı |
| `facts` | [`FactEmitted` yükü] | [] | `emit_fact`, `capture_ship` |
| `marks.enemy_was_hurt`, `.sink_risk_revealed`, `.powder_reached_zero`, `.parted_at_nightfall` | bool | `false` | Etkiler, 1. ve 13. adım |

**`RunSummary`** (tur bitince bir kez yazılır, sonra değişmez)

| Alan | Tip | Kaynak |
|---|---|---|
| `result`, `loss_reason`, `exit_plan_id` | ad, ad?, ad? | `RunOutcome`, `FinalCharter` |
| `captain_share`, `threshold` | int | Hesap, eşik formülü |
| `final_score` | int? | `run.json` `final_voyage.final_score`; son seferde ganimet alınmadıysa `null` |
| `voyages_completed`, `watches`, `dead`, `surrenders` | int | `calendar`, `history` |
| `difficulty_id`, `ironman`, `ambition_id`, `ambition_plain` | id, bool, id, bool | `options`, `captain`. `ambition_plain`, hayalin ek şartı tutmadan tam eşikle kapatılan turdur |
| `last_battle` | {`enemy_id`, `hull_at_start`, `opening_fire_hull`, `forecast_lets_rival_win`}? | Son savaş; yalnızca batan turda dolu |
| `last_vote_id` | iid? | `history.votes` |

### Durum yolları

Koşullarda ve etkilerde geçen yollar bu tabloyla alana bağlanır. Başka yol tanınmaz.

| Yol | Okuduğu alan | Not |
|---|---|---|
| `ship.hull`, `ship.rigging`, `ship.crew`, `ship.readiness`, `ship.powder`, `ship.provisions` | Aynı adlı alan | Savaş sürerken içerik okunmaz |
| `company.cash` | `company.accounts` → `company.cash` | |
| `company.reserve` | `company.accounts` → `company.common_reserve` | |
| `company.debt` | `company.obligations`, `obligation_kind` `debt` olanların kalan toplamı | |
| `captain.share` | `captain.personal_share` + `captain.concealed_hoard` | Bedeli de ikisi öder, önce kese (`economy.json` `effect_postings`) |
| `cargo_capacity_units` | `ship.maximum.cargo_capacity_units` | Yalnızca donanımın `maximum` etkisinde |
| `pressure.value`, `pressure.stage` | `pressure.value` | Aşama `pressure.json` aralığından türetilir |
| `pillar.<ad>` | `politics.pillars` | |
| `trust.<kimlik>`, `trust.<officer>` | `politics.trust` | `<officer>`, kartın `officer` alanındaki kişidir |
| `alive.<crew.*>` | `politics.crew` → `state` | Yalnızca `healthy` iken doğru |
| `flag.<ad>` | `flags.values` | |
| `run.voyage`, `run.watch` | `calendar.voyage`, `calendar.watch` | 0 iken 1 okunur |
| `route.region` | `VoyageContext.region_id`; limanda limanın bölgesi | |
| `route.tag` | `VoyageContext.tags`; limanda boş küme | |
| `player.*`, `enemy.*`, `combat.*` | `BattleState` | `combat.turn` = `turn`; `combat.environment_id` 1.0'da `null` |
| `aftermath.*` | `AftermathContext.record` | |

`difficulty.json` yeminlerindeki `change.target` durum yolu değildir. Dört yeminin her biri kendi kimliğiyle bir işleyiciye bağlıdır (TK-07).

**Sonuç.** Yeni evre eklemek pahalıdır, çünkü derleyici bütün `switch` ifadelerini sorar. Bu istenen davranıştır.

**Nasıl doğrulanır.** Test, her `GamePhase` ve karar tipi için en az bir geçerli komut üretir: karar tablosunun son sütunundaki cevap, 1.000 rastgele durumda kabul edilir. İkinci bir test "Durum alanları" tablosunu tiplerle karşılaştırır. `InvariantChecker` her kabulden sonra sınırları, defteri, kart bölgelerini ve evre-karar uyumunu denetler; testlerde ve CLI'da hep açıktır.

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
    string CorrelationId,       // "voyage_3.watch_2.naval_contact", "port_4.account", "bootstrap"
    EventVisibility Visibility, // public | witnesses_only | private | record_only
    int SchemaVersion, GameEvent Payload);
```

Kurallar:

1. **Ret hiçbir şeyi değiştirmez.** Durum, revizyon, olay sırası ve rastgele sayı aynı kalır. Ret istisna (exception) değildir; kodlu bir cevaptır.
2. **Kabul revizyonu tam bir artırır.** Çok adımlı iş (örneğin 13 adımlı savaş turu) tek kabuldür ve bir sonraki bekleyen karara kadar gider.
3. **Olay gerçekleşeni yazar.** İstenen −5, uygulanan −3 ise olayda ikisi de vardır ama `actual_delta` −3'tür.
4. Rastgelelik yalnızca kabul edilen geçişin içinde tüketilir.
5. Yanlış `ExpectedRevision`, `COMMAND_STALE_REVISION` ile reddedilir. Çift tıklama iki kez uygulanmaz.
6. `LegalCommands.Enumerate(state, content)` o anda geçerli bütün komutları listeler. Arayüzün açık düğmeleri, botlar ve "kilitlenme yok" testi aynı listeyi kullanır. Sayı alan komut tek satırdır ve `{en az, en çok, adım}` taşır; sıralama ve serbest metin alan komut yalnızca açık veya kapalı olarak listelenir. Botlar aralıktan kendi değerini seçer, `Handle` yine denetler. Kapalı satır ret kodunu ve parametrelerini taşır.
7. Çekirdekte beklenmeyen istisna bir hatadır: App eski durumu korur, çökme klasörü yazar, oyuncuyu son kayda döndürür.
8. Turu yarıda bırakmak oyun komutu değildir ve üçüncü kayıp sayılmaz. Oyuncu bunu her an duraklat panelinden yapar; 7. seferin sonundan başlayarak liman ekranı da sunar (TK-10). App turu "bırakıldı" diye arşivler. Hangi turun sayfa vereceği `progression.json` `between_runs.abandoned_run` içindedir.
9. **Çekirdek profili okumaz.** Profilden gelen her şey `StartRun` içindedir, bu yüzden tekrar dosyası profilsiz de aynı turu verir. App bu alanları `profile.json` dosyasından doldurur, listeleri kimlik sırasına koyar.

### Komutların tam listesi

Kaynak: **24** = `game-flow-spec.md` Bölüm 24. **K** = savaş kural kitabı 7.2. **A** = akış belgesinin anlattığı ama komut vermediği adım. **O** = omurgadaki ya da temel belgelerdeki yeni karar. Her komut TK-03 tablosundaki kararlarda geçerlidir. `?` taşıyan parametre her kullanımda yazılmaz; ne zaman yazılacağı yanındadır.

| Komut | Kaynak | Parametreler ve yasal değerleri | Aşama |
|---|---|---|---|
| `StartRun` | 24 | `seed` (hex16), `difficulty_id` (`calm`, `normal`, `hard`), `oath_order` (0–4; 0'dan büyükse zorluk `hard`), `ironman` (bool), `background_id` (`background.*`), `unlocked_ids[]`, `first_run` (bool: yeni profilin ilk turu ve öğretici açık), `previous_origin_id` (kimlik ya da `null`), `seen_events` (`previous_run[]`, `two_or_three_runs_ago[]`, `ever[]`), `seen_scenes` (`previous_run[]`, `ever[]`), `previous_lead_ids[]` | M2 |
| `LowerDifficulty` | `difficulty.json` | yok (yalnızca `calm`; sonraki liman uğrağında etkir) | M2 |
| `ChooseCaptainDetail` | 24 | `detail_id` (sırayla `name`, `pronouns`, `portrait`, `ambition`); `name?` (yalnızca ilkinde, 1–24 karakter) ya da `value_id?` (öbür üçünde). `pronouns`: `they`, `she`, `he`. `portrait`: `body_a`–`body_f` (tarifleri `02` Bölüm 9). `ambition`: açık bir `ambition.*` | M2 |
| `ChooseOriginOption` | 24 | `event_instance_id` (bekleyen), `option_id` | M2 |
| `AdoptStartingArticles` | 24 | `definition_ids[5]` (beş kurucu Madde, bölüm sırasıyla; başka liste `ARTICLE_ADOPTION_SET_INVALID` ile reddedilir) | M2 |
| `SellCargo` | 24 | `lot_id` (yük, ambardaki donanım, değerli eşya ya da ganimet gemisi). Liman yükün tamamını alamıyorsa alabildiği kadar birim satılır, kalan aynı lotta durur. Donanımın alıcı sınırı yoktur: her limanda `equipment_prices` `sell` fiyatına satılır | M2 |
| `AbandonPrize` | O | `prize_id` (satılmamış `prize_vessel` lotunun `lot_id` değeri) | M2 |
| `ChooseDivisionStance` | O 6.3 | `stance_id` (`by_the_book`, `waive_half`, `waive_all`, `reward_one`, `conceal`), `outfitting_percent` (0–125), `reserve_draw` (0 ile `reserve.voluntary_draw_rule` tavanı arası), `planned_action_ids[]` (`outfitting_hold.planned_actions` alt kümesi; hesap kapatmanın son bölüşmesinde boş), `beneficiary_id?` (yalnızca `reward_one`: görevdeki bir `crew.*`) | M2 |
| `FinishPortSales` | [denetim R6-M1](../playtests/m0-week-3-articles-audit.md) | yok | M2 |
| `AnswerConcealmentPrice` | O 6.3 | `answer` (`pay`, `refuse`), `payer?` (`personal_share`, `hoard`; yalnızca `pay` ile ve orada zorunlu) | M2 |
| `TakeLoan` | A §7.3 | `amount` (`economy.json` `loans.amounts`) | M2 |
| `PayDebt` | A §7.1 | `obligation_id` (`obligation_kind` `debt`), `amount` (1 ile kalan borç arası) | M2 |
| `RepairShip` | 24 | `target` (`hull`, `rigging`), `points` (1 ile eksik puan arası) | M2 |
| `BuySupply` | 24 | `supply` (`provisions`, `powder`), `units` (1 ile boş yer arası) | M2 |
| `RecruitCrew` | 24 | `count` (1 ile boş yer arası; boş yer = `ship.maximum.crew` − `ship.crew` − `ship.wounded` içindeki yaralı sayısı, çünkü dönecek yaralının yeri tutulur) | M2 |
| `TreatInjury` | 24 | `grade` (yalnızca `incapacitation`), `count` (1 ile o derecedeki yaralı sayısı arası) | M2 |
| `ServiceCombatDeck` | A §12.5 | `action` (`upgrade`, `remove`), `card_instance_id` (destedeki kart) — talim puanı harcar | M2 |
| `InstallEquipment` | 24 | `equipment_id`, `source` (`stock`: ambardaki ganimet, `purchase`: silahçının bu uğraktaki teklifi), `remove_card_instance_id?` (yalnızca 26 kartlık desteye bağlı kart gelecekse ve orada zorunlu). Alım ve takma tek işlemdir | M2 |
| `UsePortService` | A §7.2, O 8 | `port_action_id` (aşağıdaki eşleme tablosunda), `payer?` (`company`, `captain`; yalnızca `bribe_official` ve `silence_witness` ile ve orada zorunlu) | M2 |
| `GatherIntelligence` | 24 | `proposal_slot` (1–3: hangi önerinin okunacağı; liman tanıdıklarıyla görüşme de budur) | M2 |
| `ProposeArticle` | 24 | `change_kind` (`amendment`, `replacement`), `definition_id` (`article.*`), `replaced_article_instance_id?` (yerine geçeceği yürürlükteki Madde; yalnızca `replacement` ile ve orada zorunlu, `amendment` ile yazılmaz) | M2 |
| `TakeArticlePosition` | A §15 | `position` (`support`, `oppose`, `withdraw`; mürettebatın teklifinde `withdraw`, `ARTICLE_POSITION_INVALID` ile reddedilir) | M2 |
| `RedrawProposal` | O | `slot` (1–3) | M2 |
| `ChooseVoyage` | O | `proposal_slot` (1–3), `variant` (`direct`, `fast`, `cautious`, `concealed`, `opportunistic`; önerinin kendi listesinden) | M2 |
| `DepartPort` | 24 | `lie_low` (bool) | M2 |
| `ReplaceFlagship` | A §7.2 | `prize_lot_id` (`flagship_change.eligible_enemies` içindeki satılmamış gemi) | M4 |
| `SettleAccounts` | 21.2 | yok | M2 |
| `AnswerOpenPromise` | O | `promise_id` (bekleyen), `answer` (`pay`, `refuse`) | M2 |
| `CommitFinalVoyage` | 24 | `exit_plan_id` (`pardon_list`, `another_name`, `long_water`, `unmarked_shore`), `destination_id` (o çıkışın `destination_ports` listesinden) | M2 |
| `ChooseRecoveryOption` | O 8 | `recovery_id` (bekleyen `recovery.*`), `option_id` (o yerdeki çıkış) | M2 |
| `ChooseCardOffer` | A §12.5 | `offer_id` (bekleyen), `card_id` (tekliftekilerden) veya `decline`, `remove_card_instance_id?` (26 kartta zorunlu, 22–25 kartta isteğe bağlı, altında yazılmaz) | M2 |
| `BeginWatch` | 24 | yok | M2 |
| `EndWatch` | A §9.3 | yok | M2 |
| `ChooseEventOption` | 24 | `event_instance_id` (bekleyen), `option_id` | M2 |
| `UseCaptainCommand` | 24 | `command_id` (aşağıdaki eşleme tablosunda), `target_id?` (yalnızca `command.answer_grievance` ile: bilinen açık derdin kimliği) | M2 |
| `ChangeCourse` | 24 | `command_id` (`command.press_on`, `command.change_heading`), `remove_tag?` (yalnızca `change_heading` ile: `navy_patrol` ya da `storm`) | M2 |
| `InitiateCrewConversation` | 24 | `crew_id` (görevdeki `crew.*`) | M2 |
| `ChooseContactOrder` | A §11 | `order` (`avoid`, `shadow`, `signal`, `pursue`, `engage`, `buy_off`), `payer?` (`company`, `captain`; yalnızca `buy_off` ile ve orada zorunlu) | M2 |
| `PlayCombatCard` | 24 | `instance_id` (eldeki kart), `queue_index` (0 ile kuyruk boyu arası) | M2 |
| `WithdrawCombatCard` | K | `instance_id` (kuyruktaki kart) | M2 |
| `ReorderCombatQueue` | K | `ordered_instance_ids[]` (kuyruğun aynı üyeleri) | M2 |
| `AttemptEscape` | 24 | `source_id` (elde duran, `escape` etiketli kart) | M2 |
| `OfferOrDemandSurrender` | 24 | `mode` (`offer`, `demand`, `accept_enemy_offer`, `reject_pending`; `withdraw`: `planning_system_order` alanındaki emri, `ConcedeBattle` dâhil, tur işlenene kadar geri alır), `offer_id?` (`accept_enemy_offer` ve `reject_pending` kiplerinde zorunlu), `terms?` ve `fallback?` (oyun yazmaz, kural kitabı 11'deki iki hazır şart kullanılır; yalnızca M0 örnekleri yazar) | M2 |
| `ConcedeBattle` | 24 | yok | M2 |
| `CommitCombatTurn` | 24 | yok | M2 |
| `ChooseAftermathOption` | A §13 | `option_id` (`aftermath.tend_wounded`, `aftermath.stop_leaks`, `aftermath.clear_and_reload`) | M2 |
| `ChoosePrizeDisposition` | 24 | `disposition` (`strip`, `keep`, `release`, `scuttle`) | M2 |
| `ChooseDialogueOption` | 24 | `scene_instance_id` (bekleyen), `option_id` | M2 |
| `RespondToPetition` | 24 | `grievance_id` (bekleyen), `resolution_id` (derdin tanımındaki bir `resolutions[].id` ya da sabit `refuse`) | M2 |
| `RespondToChallenge` | 24 | `last_action_id` (`politics.json` `last_actions.options`), `target_id?` (`settle_a_grievance`: dert, `give_your_word`: görevdeki `crew.*`, `buy_a_mess`: `cohort.*`; öbürlerinde yazılmaz) | M2 |
| `CallCompanyVote` | 24 | yok (son hamleler bitti, oy verilsin) | M2 |

**Eski komut adları.** Akış belgesindeki `ChooseObjective` ve `ChooseRoute` tek komuttur: `ChooseVoyage`. Öneri hedefi, bölgeyi ve limanı birlikte taşır, geriye yalnızca rota biçimi kalır. `MakePromise` komut değildir. **Söz ayrı komut değildir; seçenek, dilekçe cevabı ya da son hamle verir:** `ChooseEventOption`, `ChooseDialogueOption`, `ChooseOriginOption`, `RespondToPetition`, `RespondToChallenge`. `contracts/commands.json` üç eski adı bu karşılıklarla eşler.

**Aynı iş iki kapıdan yapılmaz.** `prototypes/foundation/voyage.json` içindeki liman işleri ve sessiz vardiya buyrukları şu komutlara bağlanır; başka komutla denenirse `VALUE_OUT_OF_RANGE` döner.

| İçerikteki iş | Komut |
|---|---|
| `port_action.sell` | `SellCargo` |
| `port_action.divide` | `ChooseDivisionStance` |
| `port_action.repair`, `buy_stores`, `buy_powder`, `recruit`, `treat_wounded` | `RepairShip`, `BuySupply` (`provisions`), `BuySupply` (`powder`), `RecruitCrew`, `TreatInjury` |
| `port_action.spend_training` | `ServiceCombatDeck` |
| `port_action.intelligence`, `propose_article` | `GatherIntelligence`, `ProposeArticle` |
| `port_action.meet_officer`, `command.send_for_officer` | `InitiateCrewConversation` |
| `port_action.armourer`, `careen`, `shore_drill`, `shore_leave`, `bribe_official`, `silence_witness`, `seek_pardon`, `stay_a_day` | `UsePortService` |
| `command.end_watch` | `EndWatch` |
| `command.press_on`, `command.change_heading` | `ChangeCourse` |
| Diğer bütün `command.*` | `UseCaptainCommand` |

### Komut ne zaman açık, ne yazar

Her komutta önce ortak denetim yapılır: revizyon, turun bitmediği, bekleyen karar, kimlikler, parametrenin yasal değeri. Sonra satırdaki kodlar soldan sağa sınanır; tutmayan ilk kod döner. Olaylar da yazıldığı sırayla çıkar; "varsa" denen olay ancak gerçekleştiyse yazılır. "Etkiler", içerikteki etki listesinin olaylarıdır (aşağıdaki "Etki hangi olayı yazar" tablosu).

| Komut | Kendi ret kodları | Kabulün olayları, sırayla |
|---|---|---|
| `StartRun` | `OPTION_NOT_AVAILABLE` (`locked`) | `RunStarted` |
| `LowerDifficulty` | `OPTION_NOT_AVAILABLE` (`no_way_back`, `already_lowest`) | `DifficultyLowered` |
| `ChooseCaptainDetail` | `OPTION_NOT_AVAILABLE` (`locked`) | `CaptainDetailChosen`; sonuncuda şablonun `on_start` etkileri |
| `ChooseOriginOption` | `OPTION_NOT_AVAILABLE` (`condition`) | `OptionChosen`, etkiler; şablonun sonunda `on_complete` etkileri, seçimin sonunda `OriginResolved` |
| `AdoptStartingArticles` | `ARTICLE_ADOPTION_SET_INVALID` | Beş `ArticleInstanceAdopted`, `ArticleSetFounded`, `VoyagesProposed` |
| `SellCargo` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED` | Gerekiyorsa `AccountOpened`; `LedgerTransactionPosted` (`liquidate`), `CargoSold` |
| `AbandonPrize` | — | `LedgerTransactionPosted` (`liquidate` × `loss`), `PrizeAbandoned` |
| `ChooseDivisionStance` | `OPTION_NOT_AVAILABLE` (`account_not_divisible`, tutumun kendi nedenleri, `pool_too_small`, hesap kapatırken `below_threshold`) | `DivisionStanceChosen`; `conceal` ise defter kaydı, `FactEmitted`, `FactObserved`; defter kayıtları (masraf, borç, alacak, ihtiyat, havuz, bölüşme, `captain_grant`), `AccountDivided`, `CaptainsShareChanged`, olgular, tutumun güven ve dert etkileri, `pending_resolution_id` taşıyan derdin ikinci indirimi, satılmamış yük ya da tekne kaldıysa `AccountOpened`; olağan limanda garantili sahnenin olayları |
| `FinishPortSales` | `OPTION_NOT_AVAILABLE` (`account_divisible`) | Defter kayıtları (masraf, borç, alacak), yaralı olguları, `PortSalesFinished`, `fact.no_division` ve varsa derdi; garantili sahnenin olayları |
| `AnswerConcealmentPrice` | `OPTION_NOT_AVAILABLE` (`nothing_to_answer`), `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_SHARE` | `ConcealmentPriceAnswered`; ödendiyse `LedgerTransactionPosted` (`fees_and_debts` × `personal_spend`), pay azaldıysa `CaptainsShareChanged`, `RelationshipChanged` |
| `TakeLoan` | `OPTION_NOT_AVAILABLE` (`debt_limit`) | `LedgerTransactionPosted`, `LoanTaken`, `CompanyDebtChanged` |
| `PayDebt` | `INSUFFICIENT_CASH` | `LedgerTransactionPosted`, `DebtPaid`, `CompanyDebtChanged` |
| `RepairShip` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_CASH` | `LedgerTransactionPosted`, `ServicePurchased`, `HullChanged` ya da `RiggingChanged`; olgu ve dert varsa onlar |
| `BuySupply` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_CASH` | `LedgerTransactionPosted`, `SupplyBought` |
| `RecruitCrew` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_CASH` | `LedgerTransactionPosted`, `CrewRecruited`, `CrewCountChanged` |
| `TreatInjury` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_CASH` | Para gittiyse `LedgerTransactionPosted`; `InjuryTreated`, `CrewCountChanged` |
| `ServiceCombatDeck` | `OPTION_NOT_AVAILABLE` (`card_linked`, `card_already_upgraded`, `deck_too_small`), `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_SUPPLY` | `TrainingChanged`, `CardUpgraded` ya da `CardRemoved` |
| `InstallEquipment` | `OPTION_NOT_AVAILABLE` (`not_offered`), `CAPACITY_EXCEEDED`, `INSUFFICIENT_CASH` | Alımda bedelin `LedgerTransactionPosted` kaydı, sonra yeni parçanınki; ambardan takılan parça kayıt yazmaz. Yuva doluysa eski parçanın `LedgerTransactionPosted` kaydı, `EquipmentRemoved`, `CardRemoved`; çıkarılan kart varsa `CardRemoved`; `EquipmentInstalled`, bağlı kart varsa `CardAdded`. Kayıtların hesapları `economy.json` `ledger_extension.equipment_postings` içindedir; hepsi hesabın dışındadır |
| `UsePortService` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`no_captain_actions`, `condition`, `no_witness`, `stage_too_high`, `too_early`), `INSUFFICIENT_CASH`, `INSUFFICIENT_SHARE` | `CaptainActionsChanged`, bedel varsa `LedgerTransactionPosted`, `ServicePurchased`; sonra işin kendi olayları: silahçıda `EquipmentOffered`, karinada `HullChanged` ve `RiggingChanged`, talimde `TrainingChanged`, rüşvet ve susturmada `PressureChanged`, afta ayrıca `FlagChanged`; olgular |
| `GatherIntelligence` | `SERVICE_CLOSED`, `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`no_captain_actions`), `INSUFFICIENT_CASH` | `CaptainActionsChanged`, `LedgerTransactionPosted`, `ServicePurchased`, `IntelligenceGained`, iz varsa `FlagChanged` ve 1. öneri için `VoyagesProposed` |
| `ProposeArticle` | `OPTION_NOT_AVAILABLE` (`no_captain_actions`, `locked`), sonra Maddeler sözleşmesi 11'deki kodlar | `CaptainActionsChanged`, `ArticleProposed` |
| `TakeArticlePosition` | `ARTICLE_POSITION_INVALID`, `ARTICLE_*` | `ArticleBallotResolved`, geçtiyse `ArticleInstanceAdopted` ve `ArticleSetChanged`, sözün bedeli; ya da `ArticleProposalWithdrawn` |
| `RedrawProposal` | `OPTION_NOT_AVAILABLE` (`no_chart_case`), `SERVICE_LIMIT_REACHED` | `VoyagesProposed` |
| `ChooseVoyage` | `OPTION_NOT_AVAILABLE` (`first_voyage`, `condition`) | `VoyagePlanned` |
| `DepartPort` | `DEPARTURE_REQUIREMENT_MISSING`, `SERVICE_CLOSED`, `OPTION_NOT_AVAILABLE` (`first_voyage`, `hunt_cannot_hide`) | Çöküş varsa yalnızca `RecoveryOpened`. Yoksa `kept_when` ile tutulan söz varsa `PromiseResolved` ve olgusu, uzatma bedeli, rota etkileri, `PressureChanged`, olgular, uyarı varsa `ChallengeWarned`, rakip geri çekildiyse `ChallengeStoodDown`, `DepartedPort` |
| `ReplaceFlagship` | `OPTION_NOT_AVAILABLE` (`no_captain_actions`, `arc_unfinished`), `ARTICLE_HARD_GUARD`, `SERVICE_LIMIT_REACHED`, `INSUFFICIENT_CASH` | `CaptainActionsChanged`, `LedgerTransactionPosted`, `FlagshipReplaced`, `HullChanged`, `RiggingChanged`, `FlagChanged` |
| `SettleAccounts` | `SETTLEMENT_REQUIREMENT_MISSING` | `kept_when` ile tutulan söz varsa `PromiseResolved` ve olgusu; `SettlementOpened`, satışlar (gerekiyorsa önce `AccountOpened`), bırakılan gemiler, defter kayıtları, `ConcealmentAudited`; kaldıysa olgu ve dert; eşik tutmadıysa `SettlementHalted` |
| `AnswerOpenPromise` | `INSUFFICIENT_SHARE`, `OPTION_NOT_AVAILABLE` (`below_threshold`) | Ödendiyse `LedgerTransactionPosted`, `CaptainsShareChanged`; `PromiseResolved`, olgu |
| `CommitFinalVoyage` | `OPTION_NOT_AVAILABLE` (`condition`), `INSUFFICIENT_SHARE` | `FinalVoyageCommitted`, bedel varsa `LedgerTransactionPosted` ve `CaptainsShareChanged`, `PressureChanged`, `RelationshipChanged`, `HullChanged`; rakip kazanabiliyorsa `ChallengeWarned`; `DepartedPort` |
| `ChooseRecoveryOption` | `OPTION_NOT_AVAILABLE` (`condition`) | `RecoveryResolved`, etkiler, tutuklanmada `FlagChanged` (`flag.arrested`), tekrar bedeli varsa `PillarChanged`; sırada çöküş varsa `RecoveryOpened` |
| `ChooseCardOffer` | `OPTION_NOT_AVAILABLE` (`deck_full`, `card_linked`) | `CardOfferAnswered`; alındıysa çıkarılan için `CardRemoved`, sonra `CardAdded`; reddedildiyse `TrainingChanged` (yazılmış kartın reddinde yok) |
| `BeginWatch` | — | `WatchStarted`, `TimeAdvanced`, `SupplyConsumed`, açlık ve süren durumların olayları, `WatchOutcomeSelected`; sonra seçilen sonucun ilk olayı: `EventDrawn`, `ContactSighted`, `DialogueStarted`, `PetitionRaised`, `ChallengeActivated`, `RecoveryOpened` ya da `ObservationReported`. Oylama günü rakip geri çekildiyse `ChallengeStoodDown` yazılır, ardından aynı vardiyanın dilekçesi ya da sahnesi gelir |
| `EndWatch` | — | `CaptainCommandUsed`, etkiler, vardiya sonu |
| `ChooseEventOption` | `OPTION_NOT_AVAILABLE` (`hidden`, `condition`, `promises_full`), `ARTICLE_HARD_GUARD` | `OptionChosen`, etkiler, tuttuysa riskin etkileri; zincir olayları; vardiya sonu |
| `UseCaptainCommand` | `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`final_voyage`, `condition`, `contact_already_met`, `no_known_grievance`) | `CaptainCommandUsed`, etkiler, `system` satırlarının işi; vardiya sonu |
| `ChangeCourse` | `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`first_voyage`, `final_voyage`, `condition`, `last_watch`, `longest_voyage`, `no_such_tag`) | `CaptainCommandUsed`, etkiler, `RouteProgressed`; vardiya sonu |
| `InitiateCrewConversation` | `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`no_captain_actions`, `person_off_duty`, `nothing_to_say`) | Denizde `CaptainCommandUsed`, `CrewPoliticsScheduled`; limanda `CaptainActionsChanged`, `DialogueStarted` |
| `ChooseContactOrder` | `OPTION_NOT_AVAILABLE` (`wrong_stance`, `already_used`, `final_voyage`, `stage_too_high`, `not_a_patrol`), `ARTICLE_HARD_GUARD`, `INSUFFICIENT_CASH`, `INSUFFICIENT_SHARE` | `ContactOrderChosen`; `buy_off`: `LedgerTransactionPosted`, kaptan ödediyse `CaptainsShareChanged`; `shadow`: `ReadinessChanged`, `ContactIdentified`; savaş açan emir: `CombatStarted` ve ilk turun 1–4. adımı; temas bittiyse `ContactEnded`, olgular, vardiya sonu |
| `PlayCombatCard`, `AttemptEscape` | Aşağıdaki `COMBAT_*` kodları | `CardQueued` |
| `WithdrawCombatCard` | — | `CardWithdrawn` |
| `ReorderCombatQueue` | `COMBAT_QUEUE_MEMBERSHIP` | `QueueReordered` |
| `OfferOrDemandSurrender` | `COMBAT_ORDER_EXCLUSIVE`, `COMBAT_OFFER_SLOT_OCCUPIED`, `COMBAT_OFFER_WRONG_PROPOSER`, `COMBAT_OFFER_WRONG_RESULT`, `COMBAT_OFFER_EXPIRED`; `withdraw` kipinde yalnızca `OPTION_NOT_AVAILABLE` (`nothing_planned`) | `SystemOrderPlanned`; `withdraw` kipinde `SystemOrderWithdrawn` |
| `ConcedeBattle` | `COMBAT_ORDER_EXCLUSIVE`, `COMBAT_OFFER_WRONG_RESULT` | `SystemOrderPlanned` |
| `CommitCombatTurn` | `PlayCombatCard` ile aynı kodlar, bütün kuyruk için | Kural kitabı 8'in 6–13. adımları; savaş sürüyorsa sonraki turun 1–4. adımı; bittiyse `CombatClosed` ve savaş sonrası |
| `ChooseAftermathOption` | `OPTION_NOT_AVAILABLE` (`no_effect`) | `AftermathOrderGiven`, etkileri, `InjuryRecorded`, `DeathsRecorded` |
| `ChoosePrizeDisposition` | `OPTION_NOT_AVAILABLE` (`too_few_hands`, `no_room`) | `PrizeDisposed`, gerekiyorsa `AccountOpened`, defter kaydı, `PrizeSecured` ya da `CargoLoaded`, varsa `PressureChanged` ve `FactEmitted`, varsa `EquipmentFound`; teklif varsa `CardOffered` |
| `ChooseDialogueOption` | `OPTION_NOT_AVAILABLE` (`hidden`, `condition`, `promises_full`, hesap kapatırken `below_threshold`), `ARTICLE_HARD_GUARD` | `DialogueOptionChosen`, etkiler; zabit kartı varsa `CardOffered`; Rooke'un denetimi |
| `RespondToPetition` | `INSUFFICIENT_CASH`, `INSUFFICIENT_SHARE`, `OPTION_NOT_AVAILABLE` (`promises_full`, `nothing_hidden`, `no_more_divisions`, `no_new_promises`, `below_threshold`) | `PetitionAnswered`, defter kaydı, `PromiseMade`, `RelationshipChanged`, `GrievanceStageChanged` |
| `RespondToChallenge` | `SERVICE_LIMIT_REACHED`, `OPTION_NOT_AVAILABLE` (`already_used`, `condition`, `promises_full`, `clerk_away`, `cannot_be_bought`, `person_off_duty`), `INSUFFICIENT_SHARE` | `LastActionUsed`, defter kaydı, söz, dert ya da olgu |
| `CallCompanyVote` | — | `ChallengeElectorateLocked`, `VoteResolved`, `ChallengeResolved`; kaptan kazandıysa olgu ve dert, kaybettiyse `RunEnded` |

**Rüşveti kim öder.** `UsePortService` ve `ChooseContactOrder` içindeki `payer`, bedelin tamamının ortak kasadan mı (`company`) yoksa Kaptanın Payından mı (`captain`) çıkacağını yazar. Kasadan ödenen rüşvet `fact.bribe_from_chest` olgusunu üretir; kaptanın kendi parasıyla ödediği rüşvet hiçbir olgu üretmez. Kaynakların kapalı listesi Maddeler sözleşmesi 8.1'dedir. `payer` zorunlu olduğu yerde yoksa ya da başka bir emirde veya işte yazılmışsa komut `VALUE_OUT_OF_RANGE` ile reddedilir. Af her zaman kaptanın kendi payından ödenir (`pressure.json` `seek_pardon`); orada `payer` yazılmaz.

**Ganimet kararı.** Dört değerin ne yaptığı `economy.json` `prize_disposition` içindedir, anlatımı `04` Bölüm 2.7'dedir.

| `disposition` | Yük | Tekne | Çekme gideri | Giden tayfa | Yazdığı | Ne zaman kapalı |
|---|---|---|---|---|---|---|
| `keep` | sığdığı kadar | bizde | var | `prize_crew_hands` | — | Gemide 16'dan az kişi kalacaksa |
| `strip` | sığdığı kadar | bırakılır | yok | yok | `loose_witness` Baskı kaynağı (yumuşak hedefte yok) | Ambara tek birim sığmıyorsa |
| `scuttle` | sığdığı kadar | yakılır | yok | yok | `fact.prize_burned` | Ambara tek birim sığmıyorsa |
| `release` | bırakılır | bırakılır | yok | yok | `fact.captives_released`, `prize_released` Baskı düşüşü | Hiçbir zaman |

Kapalı karar `OPTION_NOT_AVAILABLE` ile, nedeniyle reddedilir. Götürülen gemi satılmadıkça her uğrakta `AbandonPrize` ile bırakılabilir; tayfası hemen döner, çekme gideri ödenmez (`prize_disposition.abandon`).

**Madde için ayrı komut yoktur.** Maddeler kendiliğinden çalışır: engel seçeneği kapatır, ihlali sistem yazar. Eski `InvokeArticle` komutu kaldırıldı, çünkü hiçbir Madde oyuncunun çağıracağı bir iş tanımlamaz.

**Bölüşme sırası.** Oyuncu `PortAccountPending` durumunda istediği yükleri satar; hesap bu sırada açıktır ve masraf, borç, pay henüz işlenmemiştir. `ChooseDivisionStance` ile tutumunu seçince defterin kalan bütün adımları (masraf, borç, tazminat, ihtiyat, donatım, pay) tek kabulde yürür. "Sakla" tutumu bu yüzden aynı bölüşmenin masraflarından önce kaydedilir. `reserve_draw` 0'dan başlar; ihtiyattan ne kadarının faturaya sayılacağını oyun kaptan adına seçmez. `planned_action_ids` yalnızca faturayı büyütür: kayıt yazmaz, kaptan işi harcamaz, kimseyi bağlamaz.

**Kaptanın kendi parası.** Kaptandan çıkan bedel önce keseden, sonra paydan ödenir (`economy.json` `effect_postings`). Yazılmış etkiler, dilekçe cevapları, son hamleler, af ve çıkış bedeli böyledir; `INSUFFICIENT_SHARE` de ikisinin toplamına bakar. `payer` taşıyan komutlar ayrıdır: bedel tek kaynaktan çıkar, `captain` ve `personal_share` yalnızca `captain.personal_share` hesabıdır. `AnswerOpenPromise` de yalnızca o hesaptan alır.

**Rooke'a kim öder.** `AnswerConcealmentPrice` içindeki `payer`, bedelin tamamının Kaptanın Payından mı (`personal_share`) yoksa saklanan keseden mi (`hoard`) çıkacağını yazar. Seçilen kaynak bedeli karşılamıyorsa komut `INSUFFICIENT_SHARE` ile, turdaki ödeme hakkı bittiyse `SERVICE_LIMIT_REACHED` ile reddedilir. Rooke'un güveni `hush_money.trust_with_rooke` kadar artar.

**Turun başlaması.** `StartRun` önceki bir durum istemez. `GameEngine.Start(StartRun, content)` bir `Accepted(Next, Events)` döndürür: durumun revizyonu 0'dır, olayların sıra numarası 1'den başlar, `CommandId` değeri `RunId + ":start"` olur. Diğer bütün komutlar `Handle` üzerinden geçer. Köken şablonu bu komutun içinde çekilir; ilk turda çekiliş yapılmaz, `event.origin_short_count` gelir.

### Olayların tam listesi

Savaş, Madde ve meydan okuma olaylarının adları donmuş M0 örneklerinden gelir; böylece eski örnekler birebir karşılaştırılabilir. Bölüm 25'teki üç savaş adı bunlara eşlenir: `CardPlayed` = `CardMoved` (`from: queue`), `ShipSunk` = `SunkLatched`, `ShipSurrendered` = `OutcomeSelected` (`player_surrender` veya `enemy_surrender`). Bölüm 25'teki diğer adlar aynen kalır.

| Aile | Olaylar |
|---|---|
| Tur | `RunStarted`, `DifficultyLowered`, `CaptainDetailChosen`, `OriginResolved`, `SettlementOpened`, `SettlementHalted`, `FinalVoyageCommitted`, `RunEnded` |
| Dünya | `TimeAdvanced`, `PressureChanged`, `PressureStageChanged`, `PortAccessChanged`, `ArrestTested` |
| Sefer | `VoyagesProposed`, `VoyagePlanned`, `DepartedPort`, `WatchStarted`, `WatchOutcomeSelected`, `EventDrawn`, `OptionChosen`, `CaptainCommandUsed`, `CaptainActionsChanged`, `ObservationReported`, `ContactSighted`, `ContactIdentified`, `ContactOrderChosen`, `ContactEnded`, `RouteProgressed`, `WatchCompleted`, `ArrivedAtPort` |
| Gemi | `HullChanged`, `RiggingChanged`, `CrewCountChanged`, `ReadinessChanged`, `PowderChanged`, `ProvisionsChanged`, `SupplyConsumed`, `SupplyBought`, `EquipmentOffered`, `EquipmentFound`, `EquipmentInstalled`, `EquipmentRemoved`, `InjuryRecorded`, `InjuryTreated`, `DeathsRecorded`, `CrewRecruited`, `FlagshipReplaced`, `AftermathOrderGiven` |
| Deste | `CardOffered`, `CardOfferAnswered`, `CardAdded`, `CardRemoved`, `CardUpgraded`, `TrainingChanged` |
| Savaş | `CombatStarted`, `EnemyIntentRevealed`, `SystemConditionApplied`, `CombatConditionApplied`, `CombatConditionEnded`, `ResourceSet`, `CardDrawn`, `CardsReshuffled`, `CardQueued`, `CardWithdrawn`, `QueueReordered`, `CommitAccepted`, `DamageApplied`, `ValueChanged`, `PositionChanged`, `RangeChanged`, `CardMoved`, `CombatEffectSkipped`, `CombatCardSuppressedBySinking`, `PreventionPoolCreated`, `PreventionPoolConsumed`, `PreventionPoolExpired`, `EnemyIntentFallbackResolved`, `EnemyIntentSuppressed`, `SystemOrderPlanned`, `SystemOrderWithdrawn`, `SystemOrderCommitted`, `SurrenderOfferCreated`, `SurrenderOfferExpired`, `SurrenderOfferRejected`, `ControlChanged`, `DispositionChanged`, `ShipDispositionChanged`, `InventoryTransferred`, `CompanyDebtChanged`, `FactEmitted`, `SunkLatched`, `OutcomeSelected`, `TurnAdvanced`, `CombatClosed` |
| Ekonomi | `AccountOpened`, `PrizeSecured`, `PrizeDisposed`, `PrizeAbandoned`, `CargoLoaded`, `WageEarned`, `CargoSold`, `LedgerTransactionPosted`, `DivisionStanceChosen`, `AccountDivided`, `PortSalesFinished`, `ConcealmentPriceNamed`, `ConcealmentPriceAnswered`, `ConcealmentAudited`, `CaptainsShareChanged`, `LoanTaken`, `DebtPaid`, `ServicePurchased`, `IntelligenceGained` |
| Maddeler | `ArticleSetFounded`, `ArticleProposed`, `ArticleProposalWithdrawn`, `ArticleBallotResolved`, `ArticleInstanceAdopted`, `ArticleSetChanged`, `ArticleViolationRecorded` |
| Mürettebat | `NamedCrewStateChanged`, `FactObserved`, `BeliefChanged`, `PillarChanged`, `RelationshipChanged`, `CohortDrifted`, `GrievanceAdded`, `GrievanceStageChanged`, `PromiseMade`, `PromiseResolved`, `PetitionRaised`, `PetitionAnswered`, `CrewPoliticsScheduled`, `DialogueStarted`, `DialogueOptionChosen`, `ChallengeWarned`, `ChallengeActivated`, `ChallengeStoodDown`, `ChallengeDeferredForCombat`, `ChallengeResumed`, `ChallengeElectorateLocked`, `ChallengeResolved`, `LastActionUsed`, `VoteResolved`, `SupportCounted` |
| İçerik | `ContentScheduled`, `ContentDropped`, `EventChainStarted`, `EventChainAdvanced`, `EventChainEnded`, `EventCooldownApplied`, `FlagChanged` |
| Toparlanma | `RecoveryOpened`, `RecoveryResolved` |

Makine okur hâli `contracts/` altındaki üç dosyadır (paket M1-03). Kod ile bu dosyalar ayrılırsa test kalır.

### Olay yükleri

Zarftaki alanlar (`Sequence`, `Revision`, `CommandId`, `CausationSequence`, `CorrelationId`, `Visibility`, `SchemaVersion`) her olayda vardır ve aşağıda tekrarlanmaz. Yükün tür alanı `kind`, olayın adıdır. Yazım biçimi "Durum alanları" bölümündekiyle aynıdır; `null` olan alan da yazılır.

**Ortak biçimler.** Tabloda adı geçen biçimin bütün alanları yükte bulunur.

| Biçim | Alanlar |
|---|---|
| *Değişim* | `target` (durum yolu), `before`, `requested_delta`, `actual_delta`, `after`: int; `cause_kind`: ad; `cause_id`: id ya da iid |
| *Savaş* | `turn`, `step`: int; `source_id`: id?; `instance_id`: iid? |
| *Madde* | `watch`: int; `revision_id`: iid; `article_instance_id`: iid?; `transaction_id`: iid. Sözleşme 5'teki `sequence` zarftan gelir; `event_id` oyunda ayrı bir alan değildir, olayı `Sequence` tanır |
| *Zar* | `rng`: {`stream`: ad, `draws_before`: int, `draws_after`: int}?. Zar çekilmediyse `null` |

`cause_kind` kapalı listedir: `event_option`, `event_risk`, `scene_option`, `origin_option`, `background`, `difficulty`, `fact`, `combat`, `contact`, `aftermath_order`, `prize_disposition`, `captain_command`, `port_service`, `port_action`, `equipment`, `division_stance`, `ledger`, `concealment`, `promise`, `grievance`, `petition`, `last_action`, `article`, `challenge`, `pressure_source`, `pressure_sink`, `voyage_variant`, `recovery_exit`, `final_exit`, `opening_fire`, `watch`, `arrival`, `decay`, `drift`. "Neden değişti?" ekranı `cause_kind` ve `cause_id` alanlarını okur, metin üretmez.

**Görünürlük.** Sütunda bir şey yazmıyorsa `public`tir.

| Değer | Kim bilir |
|---|---|
| `public` | Bütün kumpanya ve oyuncu |
| `witnesses_only` | Olayda adı yazan tanıklar ve oyuncu |
| `private` | Yalnızca oyuncu; mürettebat bilmez |
| `record_only` | Kimse; yalnızca kayıtta durur. App bu olayı sunum kuyruğuna koymaz |
| *olgununki* | `FactEmitted` yükündeki görünürlükle aynı |

Bir değerin ekranda kesin mi aralık mı görüneceğini görünürlük değil, `difficulty.json` tablosu söyler (TK-10).

**Tur ve dünya**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `RunStarted` | `run_id`: string; `difficulty_id`, `background_id`, `origin_template_id`: id; `oath_order`: int; `ironman`, `first_run`: bool; *Zar* | |
| `DifficultyLowered` | `from`, `to`: id; `effective_at_port_call`: int | `private` |
| `CaptainDetailChosen` | `detail_id`: ad; `value_id`: id?; `name`: string? | |
| `OriginResolved` | `origin_template_id`: id; `lead_id`: id; `harrow_flag`: id | |
| `SettlementOpened` | `threshold`, `captain_share`, `hoard`: int; `lot_ids_sold`, `prize_ids_abandoned`: [iid] | |
| `SettlementHalted` | `threshold`, `captain_share`, `hoard`: int | |
| `FinalVoyageCommitted` | `exit_plan_id`: ad; `destination_port_id`: id; `watches`, `hunters`, `share_cost`: int; `opening_fire`: {`hull`, `rigging`: int}; `slots`: [ad]; `count`: {`for_captain`, `against`, `undecided`: int}. `hunters` ve `opening_fire`, çıkışın kendi Baskı etkisinden sonraki aşamanındır | |
| `RunEnded` | `result`: ad; `loss_reason`: ad?; `summary`: RunSummary | |
| `TimeAdvanced` | `watch`, `voyage`, `watches_done`, `watches_planned`: int | |
| `PressureChanged` | *Değişim*. `cause_id` `pressure.json` `sources` ya da `sinks` kimliğidir | |
| `PressureStageChanged` | `before`, `after`: int; `stage_id`: ad | |
| `PortAccessChanged` | `port_id`: id; `services`: [{`service_id`: ad, `before`, `after`: int}]. Aşama değişince düzeyi oynayan her liman için bir olay | |
| `ArrestTested` | `percent`: int; `arrested`: bool; *Zar* | |

**Sefer**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `VoyagesProposed` | `proposals`: [VoyageProposal]; `redrawn_slot`: int?; *Zar* | |
| `VoyagePlanned` | `slot`: int; `variant`: ad; `objective_id`, `region_id`, `destination_port_id`: id; `watches`, `contact_percent`: int; `tags`: [ad] | |
| `DepartedPort` | `voyage`: int; `port_id`, `destination_port_id`: id; `lay_low`: bool; *Zar* | |
| `WatchStarted` | `voyage`, `watch`: int | |
| `WatchOutcomeSelected` | `outcome`: ad; `forced_by`: ad? (`watch_scheduler.priority` kimliği); `bag_after`: {ad: int}; *Zar* | |
| `EventDrawn` | `event_id`: id; `event_instance_id`: iid; `participants`: {rol: id}; `fallback_used`: ad?; *Zar* | |
| `OptionChosen` | `event_instance_id`: iid; `content_id`: id; `option_id`: ad; `risk_percent`: int?; `risk_hit`: bool?; *Zar* | |
| `CaptainCommandUsed` | `command_id`: id; `target_id`: iid?; `removed_tag`: ad?; *Zar* | |
| `CaptainActionsChanged` | `before`, `after`: int; `port_action_id`: id | |
| `ObservationReported` | `observation_id`: id; `reveals`: ad; `values`: {ad: int ya da id}; *Zar* | |
| `ContactSighted` | `contact_instance_id`: iid; `contact_id`: id? (yalın temasta `null`); `enemy_id`: id; `tier`, `stance`, `source`: ad; `identification_level`: int; *Zar*. `enemy_id` ekrana 2. düzeyde çıkar | |
| `ContactIdentified` | `contact_instance_id`: iid; `level`, `appraised_value`: int; *Zar*. Gemi 1. düzeydeyken alındıysa ya da battıysa savaş bitince yazılır | |
| `ContactOrderChosen` | `contact_instance_id`: iid; `order`: ad; `payer`: ad?; `price`: int?; `consenting_officer_ids`: [id] | |
| `ContactEnded` | `contact_instance_id`: iid; `ending`: `declined`, `parley`, `bought_off`, `taken`, `sunk`, `enemy_escaped`, `player_escaped`, `player_surrendered` | |
| `RouteProgressed` | `watches_planned_before`, `watches_planned_after`: int; `tags_added`, `tags_removed`: [ad]; `cause_kind`: ad; `cause_id`: id | |
| `WatchCompleted` | `watch`: int; `outcome`: ad | |
| `ArrivedAtPort` | `port_id`: id; `port_call`, `voyage`: int; `reason`: `voyage_done`, `voyage_cut_short`, `struck_on_final_voyage` | |

**Gemi ve deste**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `HullChanged`, `RiggingChanged`, `CrewCountChanged`, `ReadinessChanged`, `PowderChanged`, `ProvisionsChanged` | *Değişim*. Savaş içindeki değişim bu olayları yazmaz; savaş bitince gemiye yazılan fark bir kez yazılır | |
| `SupplyConsumed` | *Değişim*, `watches_left`: int. Yalnızca vardiyanın erzağı | |
| `SupplyBought` | *Değişim*, `price`: int | |
| `EquipmentOffered` | `equipment_ids`: [id]; `service_level`: int; *Zar* | |
| `EquipmentFound` | `equipment_id`: id?; `lot_id`: iid?; `percent`: int; *Zar*. Zar tutmadıysa iki kimlik de `null` olur | |
| `EquipmentInstalled`, `EquipmentRemoved` | `equipment_id`: id; `lot_id`: iid; `slot`: ad; `source`: ad?; `price`: int; `maximum_changes`: [{`target`: yol, `before`, `after`: int}] | |
| `InjuryRecorded` | `wounds`: [{`wound_id`: iid?, `grade`: ad, `returns_at_port_call`: int?, `obligation_id`: iid?, `claim`: int}]; `crew_lost`: int; `cause_kind`: ad; `cause_id`: id ya da iid. Bir savaş ya da etki için tek olay | |
| `InjuryTreated` | `wound_ids`: [iid]; `free`, `paid`: int | |
| `DeathsRecorded` | `count`, `dead_after`: int; `cause_kind`: ad; `cause_id`: id ya da iid. Kural `economy.json` `dead_rule` | |
| `CrewRecruited` | `count`, `price`: int | |
| `FlagshipReplaced` | `enemy_id`: id; `lot_id`: iid; `maximum_changes`: [{`target`, `before`, `after`}] | |
| `AftermathOrderGiven` | `order_id`: id; `wound_id`: iid?; `grade_before`, `grade_after`: ad? | |
| `CardOffered` | `offer_id`: iid; `source`: ad (`deck.sources` kimliği); `card_ids`: [id]; `removal`: `none`, `allowed`, `required`; *Zar* | |
| `CardOfferAnswered` | `offer_id`: iid; `card_id`: id? (`null` ise reddedildi) | |
| `CardAdded`, `CardRemoved` | `card_instance_id`: iid; `definition_id`: id; `deck_size_after`: int; `cause_kind`: ad; `cause_id`: id ya da iid | |
| `CardUpgraded` | `card_instance_id`: iid; `definition_id`: id | |
| `TrainingChanged` | *Değişim* | |

**Savaş.** Aşağıdaki her olay *Savaş* biçimini de taşır. Alan adları donmuş M0 örneklerindeki `data` alanlarının aynısıdır; M0 uyum testi yükü `data` nesnesiyle karşılaştırır. Örnekte bulunmayan alan karşılaştırılmaz. Örneklerdeki `stable_boundary` alanı yüke girmez: testin kendisi, komutun durduğu son olaya bakarak üretir.

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `CombatStarted` | `battle_id`: iid; `battle_number`: int; `mode`: ad; `role`: ad?; `enemy_id`: id; `contact_instance_id`: iid; `range`: ad; `position`: int; `player`, `enemy`: BattleState'teki değerler; `set_aside`: [iid]; *Zar* | |
| `EnemyIntentRevealed` | `target_system`: yol; `dynamic_requirements_met_at_reveal`, `predicted_player_sink`: bool; `branch_id`: id?; `next_hit_crew_id`: id? | |
| `SystemConditionApplied` | `condition_id`: id; `state`: yol; `value`, `threshold`: int | |
| `CombatConditionApplied`, `CombatConditionEnded` | `condition_id`: id; `turns_before`, `turns_after`: int; `reason`: ad? (`expired`, `cleared`, `used`) | |
| `ResourceSet` | `target`: yol; `before`, `requested`, `actual`, `after`: int | |
| `CardDrawn` | `from`, `to`: ad; `hand_index`: int | |
| `CardsReshuffled` | `epoch`: int; `cards`: [iid]; *Zar*. Ekran yalnızca kart sayısını gösterir | |
| `CardQueued` | `from`, `to`: ad; `queue_index`: int | |
| `CardWithdrawn` | `from`, `to`: ad; `hand_index`: int | |
| `QueueReordered` | `before`, `after`: [iid] | |
| `CommitAccepted` | `command_before`, `command_paid`, `command_after`, `powder_before`, `powder_paid`, `powder_after`: int; `paid_cards`: [{`instance_id`, `command`, `powder`}]; `locked_queue`: [iid]; `revision_before`, `revision_after`: int | |
| `DamageApplied` | `target`: yol; `before`, `requested_damage`, `prevented`, `actual_damage`, `after`: int | |
| `ValueChanged` | `target`: yol; `before`, `requested_delta`, `actual_delta`, `after`: int; `source_start_range`: ad?; `position_at_resolution`: int? | |
| `PositionChanged` | `before`, `requested_delta`, `actual_delta`, `after`: int | |
| `RangeChanged` | `before`, `after`, `direction`: ad; `requested_steps`, `actual_steps`, `prevented_steps`: int; `forced`: bool | |
| `CardMoved` | `from`, `to`: ad; `queue_index`: int?; `reason`: ad? (`hand_cleanup`, `terminal_hand_cleanup`) | |
| `CombatEffectSkipped` | `effect_index`: int; `failed_requirement`: string | |
| `CombatCardSuppressedBySinking` | `destination`: ad | |
| `PreventionPoolCreated` | `pool_kind`: ad; `targets`: [yol]; `value`, `priority`: int; `duration`, `consumption`: ad | |
| `PreventionPoolConsumed` | `pool_kind`: ad; `remaining_before`, `consumed`, `remaining_after`: int | |
| `PreventionPoolExpired` | `remaining_before`, `remaining_after`: int; `reason`: ad | |
| `EnemyIntentFallbackResolved` | `failed_requirement`: string; `capture_does_not_suppress_intent`: bool | |
| `EnemyIntentSuppressed` | `reason`: ad | |
| `SystemOrderPlanned` | `order_kind`: ad; `offer_id`: id?; `revision_before`, `revision_after`: int | |
| `SystemOrderWithdrawn` | `order_kind`: ad; `offer_id`: id?; `revision_before`, `revision_after`: int. M0 örneklerinde yoktur | |
| `SystemOrderCommitted` | `order_kind`: ad; `offer_id`: id?; `command_paid`, `powder_paid`, `revision_before`, `revision_after`: int; `pending_offer_cleared`: bool | |
| `SurrenderOfferCreated` | `offer_id`: id; `proposer`, `recipient`: ad; `created_turn`, `expires_turn`, `expires_step`: int | |
| `SurrenderOfferExpired`, `SurrenderOfferRejected` | `offer_id`: id; `created_turn`, `expired_turn`: int | |
| `ControlChanged` | `ship`, `controller_before`, `status_before`, `controller_after`, `status_after`: ad | |
| `DispositionChanged`, `ShipDispositionChanged` | `ship`, `before`, `after`: ad | |
| `InventoryTransferred` | `asset`, `from`, `to`: ad; `value`: int | |
| `CompanyDebtChanged` | `before`, `requested`, `actual`, `after`: int; `cause_kind`: ad; `cause_id`: id ya da iid. Savaş dışında *Savaş* alanları `null` olur | |
| `FactEmitted` | `fact_id`: id; `fact_instance_id`: iid?; `actor`, `subject`: id; `severity`: int?; `interpretation`: ad?; `visibility`: ad; `witness_ids`: [id]; `beneficiary_id`: id?. Savaşın `combat.fact.*` olgusunda `fact_instance_id` `null`, içeriğin `fact.*` olgusunda `severity` ve `interpretation` `null` olur | *olgununki* |
| `SunkLatched` | `ship`: ad; `before`, `after`: bool | |
| `OutcomeSelected` | `outcome`: ad; `winning_priority`: int; `later_true_predicates_ignored`: [ad]; `run_loss`: bool | |
| `TurnAdvanced` | `before`, `after`: int; `next_intent`: id; `next_cursor`: int | `record_only` |
| `CombatClosed` | `outcome`: ad; `run_loss`: bool; `record`: `aftermath.*` alanları | |

`kind` tür alanının adı olduğu için M0'daki `kind` ve `type` veri alanları burada `pool_kind`, `asset` ve `order_kind` adını alır (TK-06). Durumdaki lot, borç ve takvim kaydı da bu yüzden `lot_kind`, `obligation_kind` ve `scheduled_kind` yazar. M0 testi adları eşler. `later_predicates_ignored` de `later_true_predicates_ignored` ile aynı alandır.

**Ekonomi**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `AccountOpened` | `account_id`, `article_snapshot_id`: iid; `article_set_revision`: int; `opened_by`: `prize`, `cargo`, `wage`, `equipment`, `left_unsold`; `projection`: beş alanlı kayıt | |
| `PrizeSecured` | `lot_id`, `account_id`: iid; `enemy_id`: id; `tier`, `band`: ad; `vessel_value`, `tow_fee`, `prize_crew_hands`: int | |
| `PrizeDisposed` | `contact_instance_id`: iid; `disposition`: ad; `prize_value`, `vessel_value`, `cargo_value`, `units_taken`, `units_left`: int | |
| `PrizeAbandoned` | `lot_id`: iid; `value_lost`, `hands_back`: int; `asked`: bool. Hesap kapatmada sorulmadan bırakılan gemide `asked` `false` olur | |
| `CargoLoaded` | `lot_id`, `account_id`: iid; `cargo_class`: ad; `units`, `value`, `units_left_behind`: int; `cause_kind`: ad; `cause_id`: id ya da iid; *Zar*. Batan düşmanın ve `cargo` etkisinin sınıfı ile birimi `economy.json` `cargo_defaults` içindedir | |
| `WageEarned` | `account_id`: iid; `objective_id`: id; `amount`: int; *Zar* | |
| `CargoSold` | `lot_id`, `account_id`: iid; `units`, `units_left`, `appraised_value`, `proceeds`, `demand_percent`, `stage_percent`, `region_percent`: int. Donanımda üç yüzde de 100 yazılır | |
| `LedgerTransactionPosted` | `transaction_id`: iid; `account_id`: iid?; `stage`, `transaction_kind`: ad; `postings`: [{`ledger_account_id`: id, `delta`: int}]; `cause_kind`: ad; `cause_id`: id ya da iid. `account_id` `null` ise kayıt hesabın dışındadır | `conceal`, kesenin hareketleri ve `personal_spend` için `private`, öbürleri `public` |
| `DivisionStanceChosen` | `account_id`: iid; `stance_id`: ad; `outfitting_percent`, `outfitting_bill`, `reserve_draw`: int; `planned_action_ids`: [id]; `beneficiary_id`: id? | `private` |
| `AccountDivided` | `account_id`: iid; `pool`, `total_units`, `unit_value`, `remainder`: int; `allocations`: [{`claimant_id`: id, `share_units`, `amount`: int}]; `captain_given_up`: int | |
| `PortSalesFinished` | `account_id`: iid?; `paid`: {`fees`, `debts`, `claims`: int}; `unpaid`: {`debts`, `claims`: int}; `cash_after`: int | |
| `ConcealmentPriceNamed` | `evidence`, `price`, `trust_needed`, `trust_now`, `grace_until_watch`, `payments_left`: int | `private` |
| `ConcealmentPriceAnswered` | `answer`: ad; `payer`: ad?; `price`: int? | `private` |
| `ConcealmentAudited` | `evidence`, `trust_needed`, `trust_now`: int; `passed`: bool | `private` |
| `CaptainsShareChanged` | *Değişim*. Hedef `captain.personal_share`; kese bu olaya girmez | |
| `LoanTaken` | `obligation_id`: iid; `amount`, `owed`, `due_port_call`: int | |
| `DebtPaid` | `obligation_id`: iid; `amount`, `remaining`: int | |
| `ServicePurchased` | `service_id`: ad; `port_action_id`: id; `units`, `price`: int; `payer`: ad | Kaptan ödediyse `private`, değilse `public` |
| `IntelligenceGained` | `service_level`, `slot`: int; `fixed_tier`: ad?; `fixed_income`: int?; `demand_port_ids`: [id]; *Zar* | `private` |

**Maddeler.** Her olay *Madde* biçimini de taşır. Alanların anlamı Maddeler sözleşmesi 5 ve 8.3'tedir.

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `ArticleSetFounded`, `ArticleInstanceAdopted`, `ArticleSetChanged` | Yalnızca *Madde* alanları | |
| `ArticleProposed` | `proposal_id`: iid; `proposer_id`: id; `change_kind`: ad; `proposed_definition_id`: id | |
| `ArticleProposalWithdrawn` | `proposal_id`: iid; `reason`: `captain_withdrew`, `port_departure`, `ballot_refused` | |
| `ArticleBallotResolved` | `proposal_id`, `vote_id`: iid; `proposed_definition_id`: id; `captain_position`, `majority_rule`, `outcome`: ad; `eligible_weight`, `yes_weight`, `no_weight`: int; `ballots`: [{`voter_id`: id, `weight`, `leaning_new`, `leaning_old`, `captain_effect`, `score`: int, `ballot`: ad}] | |
| `ArticleViolationRecorded` | `fact_instance_id`: iid; `violation`: `PoliticalFactInstanceV2` | İhlalin `visibility_rule` değeri |

**Mürettebat**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `NamedCrewStateChanged` | `crew_id`: id; `from`, `to`: ad; `returns_at_watch`: int? | |
| `FactObserved` | `fact_instance_id`, `receipt_id`: iid; `observer_id`, `source_id`: id; `channel`: ad; `delivery_watch`, `fidelity`: int; `source_receipt_id`: iid?; `player_visible`: bool. `public` olguda yazılmaz, `public` Madde ihlalinde yazılır | *olgununki*; Madde ihlalinde `player_visible` `false` ise `record_only` |
| `BeliefChanged` | `belief_id`: iid; `observer_id`: id; `proposition`: string; `confidence_before`, `confidence_after`: int; `stance_before`, `stance_after`: ad?; `supporting_receipt_ids`: [iid] | *olgununki* |
| `PillarChanged` | *Değişim* | |
| `RelationshipChanged` | *Değişim*. Hedef `trust.<kimlik>` | |
| `CohortDrifted` | *Değişim*, `toward_id`: id; `toward_trust`: int | |
| `GrievanceAdded` | `grievance_id`: iid; `definition_id`, `owner_id`: id; `severity`, `deadline_watch`: int; `fact_instance_id`: iid; `known_to_player`: bool | `known_to_player` ise `public`, değilse `record_only` |
| `GrievanceStageChanged` | `grievance_id`: iid; `stage_before`, `stage_after`: ad; `severity_before`, `severity_after`, `deadline_watch`: int; `owner_before`, `owner_after`: id; `cause_kind`: ad; `cause_id`: id ya da iid. Şiddet, vade ve sahip değişimi de bu olaydır; kapanan dertte `stage_after` `resolved` ya da `withdrawn` olur | `known_to_player` ise `public`, değilse `record_only` |
| `PromiseMade` | `promise_id`, `beneficiary_id`, `source_id`: id; `deadline_watch`: int; `grievance_id`: iid? | |
| `PromiseResolved` | `promise_id`, `beneficiary_id`: id; `result`: `kept`, `broken`, `released`; `cause_kind`: ad; `cause_id`: id ya da iid | |
| `PetitionRaised` | `grievance_id`: iid; `definition_id`, `presenter_id`: id; `severity`: int | |
| `PetitionAnswered` | `grievance_id`: iid; `resolution_id`: ad; `refused`: bool | |
| `CrewPoliticsScheduled` | `scheduled_id`: iid; `work`: `scene`, `petition`, `vote`; `content_id`: id?; `earliest_watch`, `latest_watch`: int; *Zar* | `private` |
| `DialogueStarted` | `scene_id`: id; `scene_instance_id`: iid; `speaker_id`: id; `other_ids`: [id]; `slot`: ad; *Zar* | |
| `DialogueOptionChosen` | `scene_instance_id`: iid; `scene_id`: id; `option_id`: ad; `intent`: ad; `outcome_id`: ad? (3. yay adımının sonucu) | |
| `ChallengeWarned` | `challenge_id`: iid?; `challenger_id`: id; `cause_grievance_id`: iid?; `earliest_vote_watch`: int?; `count`: {`for_captain`, `against`, `undecided`: int}. Son onayda yazılan uyarıda `challenge_id` ve `earliest_vote_watch` `null` olur | |
| `ChallengeActivated` | *Madde*; `challenge_id`: iid; `challenger_id`: id; `article_snapshot_id`: iid | |
| `ChallengeStoodDown` | `challenge_id`: iid; `count`: {`for_captain`, `against`, `undecided`: int} | |
| `ChallengeDeferredForCombat`, `ChallengeResumed` | *Madde*; `challenge_id`: iid | |
| `ChallengeElectorateLocked` | *Madde*; `challenge_id`: iid; `voters`: [{`voter_id`: id, `weight`: int}]; `excluded`: [{`crew_id`: id, `reason`: ad}]; `eligible_weight`: int | |
| `ChallengeResolved` | *Madde*; `challenge_id`: iid; `challenger_weight`: int; `outcome`: `captain_retained`, `deposed_by_vote` | |
| `LastActionUsed` | `challenge_id`: iid; `last_action_id`: ad; `target_id`: id ya da iid?; `bonuses`: {id: int}; `price`: int | |
| `VoteResolved` | `vote_id`, `challenge_id`: iid; `ballots`: [{`voter_id`: id, `weight`, `trust`, `pillars`, `grievances`, `promises`, `bonus`, `score`: int, `class`: `captain`, `challenger`, `undecided`, `margin`: int?, `side`: ad}]; `for_captain`, `against`: int; *Zar* | |
| `SupportCounted` | `challenger_id`: id; `count`: {`for_captain`, `against`, `undecided`: int}; `vote_follows`: bool. Son seferin güven sınavında, oylama olmasa da yazılır | |

**İçerik ve toparlanma**

| Olay | Alanlar | Görünürlük |
|---|---|---|
| `ContentScheduled` | `scheduled_id`: iid; `scheduled_kind`: ad; `content_id`, `source_id`: id; `earliest_watch`, `latest_watch`: int | `record_only` |
| `ContentDropped` | `scheduled_id`: iid; `content_id`: id; `reason`: `condition`, `person_missing`, `chain_closed`, `account_closed` | `record_only` |
| `EventChainStarted`, `EventChainAdvanced` | `chain_id`: id; `step`: int; `content_id`: id | `record_only` |
| `EventChainEnded` | `chain_id`: id; `ending`: `finished`, `ended_by_option`, `broken` | `broken` ise `public`, değilse `record_only` |
| `EventCooldownApplied` | `event_id`: id; `count`, `open_again_at_watch`: int? | `record_only` |
| `FlagChanged` | `flag_id`: id; `before`, `after`: bool ya da int; `cause_kind`: ad; `cause_id`: id ya da iid | `record_only`; `flag.lead_known`, `flag.pardon_held` ve `flag.arrested` için `private` |
| `RecoveryOpened` | `recovery_id`, `scene_id`: id; `place`: ad; `exit_ids`: [ad]; *Zar* | |
| `RecoveryResolved` | `recovery_id`: id; `exit_id`: ad; `previous_uses`, `fortune_cost`: int; `ends_voyage`: bool | |

### Etki hangi olayı yazar

Bir etki ya aşağıdaki olayları yazar ya da seçenek baştan kapalıdır. Yarım uygulanan etki yoktur.

| `op` | Olay |
|---|---|
| `resource`, `ship.*` | O değerin `…Changed` olayı; Erzakta `ProvisionsChanged` |
| `resource`, `company.cash`, `company.reserve` | `LedgerTransactionPosted` |
| `resource`, `company.debt` | `LedgerTransactionPosted`, `CompanyDebtChanged` |
| `resource`, `captain.share` | `LedgerTransactionPosted`, pay değiştiyse `CaptainsShareChanged` |
| `pillar` | `PillarChanged`, 2 ve üstünde kişiler için `RelationshipChanged` |
| `trust` | `RelationshipChanged`. Kişi görevde değilse olay yazılmaz |
| `pressure` | `PressureChanged`, aşama değiştiyse `PressureStageChanged` ve `PortAccessChanged` |
| `promise`, `resolve_promise` | `PromiseMade`, `PromiseResolved` |
| `grievance`, `resolve_grievance` | `GrievanceAdded` ya da birleştiyse `GrievanceStageChanged`. Kanıtsız dert açılmaz (DEC-POLITICS-002): aynı seçenek ya da risk derdi açan bir olgu yazmıyorsa önce sütun, güven ve söz oynatmayan bir `FactEmitted` yazılır. `fact_id` değeri o seçeneğin, riskin ya da kökenin kimliğidir ve `politics.json` içinde aranmaz; kayıt `politics.facts` içine girmez, yalnız derdin `fact_instance_ids` alanında durur |
| `fact` | `FactEmitted` ve olgunun `politics.json` satırındaki sonuçlar |
| `flag` | `FlagChanged`; limanda `flag.lead_known` doğru olduysa ardından `VoyagesProposed` (TK-03) |
| `schedule` | `ContentScheduled` |
| `card` | `CardAdded` ya da `CardRemoved`; deste 26 ise `CardOffered` |
| `injury` | `InjuryRecorded`, `CrewCountChanged` |
| `cargo` | Gerekiyorsa `AccountOpened`; `LedgerTransactionPosted`, `CargoLoaded`. `cargo_class` yazılmamışsa `ship_stores` |
| Seçeneğin ya da riskin `deaths` alanı | `DeathsRecorded` |

### Ret kodları

Büyük harf ve alt çizgi. Savaşta kural kitabının, Maddelerde sözleşmenin kodları aynen kullanılır. Maddeler sözleşmesi 11'in bir adımı birden çok hata bulursa `Rejected` tek kod taşır: metne göre ilk olanı. Birden çok çatışan çiftte bu, Madde kimliklerinin sırasında ilk gelen çifttir.

**Bir düğmenin yol açabileceği her kodun iki dilde metni vardır.** Metinler bu iki tablodadır, Maddelerinki `article-rules.json` `player_messages` içindedir. Kodun metni yoksa derleme durur; App testi, `LegalCommands` listesindeki her kapalı satırın metnini bulur. Bir düğmenin yol açamayacağı kodlar (`ARTICLE_*` içinde cümlesi olmayanlar, defterin tanı kodları, `COMBAT_INVALID_SURRENDER_TERMS`, `COMBAT_FIXTURE_DRAW_EXHAUSTED`) oyuncuya gösterilmez; çıkarlarsa bu bir hatadır ve kural 7 işler.

| Kod | Parametreler | TR | EN |
|---|---|---|---|
| `COMMAND_STALE_REVISION` | `expected`, `actual` | Bu arada bir şey değişti. Yeniden seç. | Things have moved on. Choose again. |
| `RUN_ENDED` | — | Bu tur bitti. | This run is over. |
| `COMMAND_WRONG_PHASE` | `pending` | Bunun sırası şimdi değil. | This is not the moment for that. |
| `COMMAND_UNKNOWN_ID` | `parameter`, `id` | Bu seçenek artık yok. | That choice is no longer there. |
| `VALUE_OUT_OF_RANGE` | `parameter`, `min`, `max` | En az {min}, en çok {max} olabilir. | It can be {min} at the least and {max} at the most. |
| `OPTION_NOT_AVAILABLE` | `reason` ve nedenin kendi parametreleri | Nedenin metni, aşağıdaki tabloda | Nedenin metni, aşağıdaki tabloda |
| `SERVICE_CLOSED` | `service_id` | Bu limanda bu iş yapılmıyor. | Nobody does that in this port. |
| `SERVICE_LIMIT_REACHED` (`scope` `port_call`) | `limit` | Bu limanda daha fazlası olmaz. Sınır: {limit}. | This port will do no more. The limit is {limit}. |
| `SERVICE_LIMIT_REACHED` (`scope` `voyage`) | `limit` | Bu seferde bir daha yapılamaz. | It can't be done again on this voyage. |
| `SERVICE_LIMIT_REACHED` (`scope` `run`) | `limit` | Bu turda bir daha yapılamaz. | It can't be done again in this run. |
| `SERVICE_LIMIT_REACHED` (`scope` `vote`) | `limit` | İki hamleni de kullandın. Sıra oyda. | Both your moves are spent. It is time for the vote. |
| `INSUFFICIENT_CASH` | `needed`, `available` | Kasada {needed} sekizlik gerekir. Eldeki: {available}. | The chest needs {needed} pieces of eight. It holds {available}. |
| `INSUFFICIENT_SHARE` | `needed`, `available` | Kendi kesenden {needed} sekizlik gerekir. Eldeki: {available}. | It takes {needed} pieces of eight of your own. You have {available}. |
| `INSUFFICIENT_SUPPLY` | `state`, `needed`, `available` | {state}: {needed} gerekir. Eldeki: {available}. | {state}: {needed} needed, {available} in hand. |
| `CAPACITY_EXCEEDED` | `needed`, `limit` | Yer kalmadı. Sınır: {limit}. | There is no room. The limit is {limit}. |
| `DEPARTURE_REQUIREMENT_MISSING` | `missing[]`: `voyage`, `crew`, `hull`, `rigging`, `provisions` | Kalkmadan önce gereken: {missing}. | Needed before you sail: {missing}. |
| `SETTLEMENT_REQUIREMENT_MISSING` | `missing[]`: `share`, `voyages`, `obligations`, `challenge`, `departure`, `ambition` | Hesabı kapatmak için eksik: {missing}. | Still needed to settle accounts: {missing}. |
| `COMBAT_CARD_NOT_IN_HAND` | `instance_id` | Bu kart elinde değil. | That card is not in your hand. |
| `COMBAT_CARD_WRONG_RANGE` | `range`, `legal_ranges` | Bu mesafede oynanmaz. Gereken: {legal_ranges}. | Not at this range. It needs {legal_ranges}. |
| `COMBAT_CARD_REQUIREMENT` | `state`, `operator`, `value`, `actual` | Koşul tutmuyor. {state}: gereken {value}, şimdiki {actual}. | The condition is not met. {state}: {value} needed, {actual} now. |
| `COMBAT_NOT_ENOUGH_COMMAND` | `needed`, `left` | Komuta yetmiyor. Gereken {needed}, kalan {left}. | Not enough Command. {needed} needed, {left} left. |
| `COMBAT_NOT_ENOUGH_POWDER` | `needed`, `left` | Barut yetmiyor. Gereken {needed}, kalan {left}. | Not enough Powder. {needed} needed, {left} left. |
| `COMBAT_CARD_FORBIDDEN_BY_CONDITION` | `condition_id` | {condition} sürerken oynanmaz. | It can't be played while {condition} lasts. |
| `COMBAT_ORDER_EXCLUSIVE` (`other` `cards`) | `other` | Bu emir tek başına verilir. Önce kuyruğu boşalt. | This order stands alone. Clear the queue first. |
| `COMBAT_ORDER_EXCLUSIVE` (`other` `surrender_order`) | `other` | Teslim emri hazır, yanına kart konmaz. Önce emri geri al. | An order of surrender is set, and no card goes beside it. Take the order back first. |
| `COMBAT_NOT_AN_ESCAPE_CARD` | `definition_id` | Bu kart kaçış sağlamaz. | That card is no help in getting away. |
| `COMBAT_QUEUE_MEMBERSHIP` | — | Kuyruk değişmiş. Yeniden sırala. | The queue has changed. Put it in order again. |
| `COMBAT_OFFER_SLOT_OCCUPIED` | `offer_id` | Masada bir teslim teklifi var. Önce onu cevapla. | There is an offer of surrender on the table. Answer that first. |
| `COMBAT_OFFER_WRONG_PROPOSER` | `offer_id` | Bu teklifi sen yaptın; cevabı karşıdan gelir. | The offer is yours. The answer is theirs. |
| `COMBAT_OFFER_WRONG_RESULT` | `offer_id` | Masadaki teklif bunu söylemiyor. | That is not what the offer says. |
| `COMBAT_OFFER_EXPIRED` | `offer_id` | Teklifin süresi doldu. | The offer has lapsed. |

**Kartın sırası.** `PlayCombatCard` ve `CommitCombatTurn` bir kart için kodları tablodaki sırayla sınar ve ilk tutmayanı döndürür: elde mi, mesafe, koşul, Komuta, Barut, yasaklayan durum, tek başına verilen emir. `AttemptEscape` eldeki karttan hemen sonra `escape` etiketine bakar, sonra aynı sırayı izler. İşlemede kuyruktaki ilk sorunlu kartın kodu döner.

**`OPTION_NOT_AVAILABLE` nedenleri.** Kod her zaman `reason` taşır; kapalı liste budur.

| `reason` | Parametreler | TR | EN |
|---|---|---|---|
| `condition` | `state`, `operator`, `value`, `actual` | {state}: gereken {value}, şimdiki {actual}. | {state}: {value} needed, {actual} now. |
| `hidden` | — | Bu seçenek artık yok. | That choice is no longer there. |
| `locked` | `unlock_id` | Bu daha açılmadı. | This has not been unlocked yet. |
| `no_way_back` | — | “Geri Dönüş Yok” turunda zorluk değişmez. | In a “No Way Back” run the difficulty stays as it is. |
| `already_lowest` | — | Bundan kolayı yok. | It does not get easier than this. |
| `no_captain_actions` | — | Bu limandaki kaptan işlerin bitti. | You have no captain actions left in this port. |
| `account_not_divisible` | `pool`, `needed` | Bölünecek para yetmiyor: {pool}. En az {needed} gerekir. | There is too little to divide: {pool}. It takes at least {needed}. |
| `account_divisible` | — | Bu hesap bölünebilir. Önce tayfanın payını ver. | This account can be divided. The crew's shares come first. |
| `pool_too_small` | `pool`, `needed` | Bu kadarını tutarsan tayfaya {pool} kalır. En az {needed} gerekir. | Hold back that much and {pool} is left for the crew. It takes at least {needed}. |
| `crisis_only` | — | Bunu senden isteyen yok. | Nobody is asking that of you. |
| `allocation_too_small` | `needed`, `available` | Vereceğin kadar payın yok. En az {needed} gerekir, payın {available}. | You have too little to give. It takes a share of at least {needed}, and yours is {available}. |
| `proceeds_too_small` | `needed`, `available` | {available} sekizlik hesaptan kese çıkmaz. En az {needed} gerekir. | No purse can vanish from an account of {available}. It takes at least {needed}. |
| `clerk_away` | — | Defteri tutan kâtip görevde değil. | The clerk who keeps the books is not on duty. |
| `mercer_counts` | — | Artık her bölüşme bir kere de herkesin önünde sayılıyor. | Every division is counted in the open now. |
| `settling` | — | Hesap kapanırken kese saklanmaz. | You can't hide a purse while the account is being closed. |
| `nothing_to_answer` | — | Rooke senden bir şey istemedi. | Rooke has asked you for nothing. |
| `nothing_hidden` | — | Geri verecek kese kalmadı. | There is no purse left to give back. |
| `no_more_divisions` | — | Hesap kapanıyor, başka bölüşme yok. | The account is closing, and there will be no other division. |
| `no_new_promises` | — | Hesap kapanırken yeni söz verilmez. | No new promise can be given while the account is closing. |
| `below_threshold` | — | Payın eşiğin altına iner. | Your share would fall below the threshold. |
| `debt_limit` | `limit`, `total` | Bu borçla toplam {total} olur. Kimse {limit} üstünü vermez. | That would bring your debt to {total}. Nobody lends beyond {limit}. |
| `card_linked` | `equipment_id` | Bu kart bir donanıma bağlı. Donanım çıkmadan kart çıkmaz. | This card belongs to a fitting. It leaves when the fitting does. |
| `card_already_upgraded` | — | Bu kart zaten geliştirildi. | That card has already been improved. |
| `deck_too_small` | `minimum` | Destede en az {minimum} kart kalmalı. | At least {minimum} cards must stay in the deck. |
| `deck_full` | `limit` | Destede {limit} kart var. Önce birini çıkar. | The deck holds {limit} cards. Take one out first. |
| `not_offered` | — | Bu parça burada satılmıyor. | Nobody here is selling that. |
| `no_witness` | — | Susturulacak tanık yok. | There is no witness to silence. |
| `stage_too_high` | `stage` | Kraliyet artık bunu dinlemez. Baskı aşaması: {stage}. | The Crown is past listening. Pressure stage: {stage}. |
| `too_early` | `voyage` | Af ilanı daha gelmedi. En erken {voyage}. sefer. | The proclamation has not come yet. Voyage {voyage} at the earliest. |
| `no_chart_case` | — | Bunun için Harita Sandığı gerekir. | You need the Chart Case for that. |
| `first_voyage` | — | İlk sefer hep dört vardiya sürer. | The first voyage always lasts four Watches. |
| `hunt_cannot_hide` | — | Ava çıkan gemi gözden kaybolamaz. | A ship on the hunt can't lie low. |
| `arc_unfinished` | — | Cole bu gemiyi bırakmaz, daha değil. | Cole won't leave this ship. Not yet. |
| `last_watch` | — | Seferin son vardiyası bu. Kısaltacak yol kalmadı. | This is the last Watch of the voyage. There is nothing left to shorten. |
| `longest_voyage` | `limit` | Sefer {limit} vardiyadan uzun sürmez. | No voyage lasts longer than {limit} Watches. |
| `no_such_tag` | `tag` | Bu yolda öyle bir tehlike yok. | There is no such danger on this course. |
| `contact_already_met` | — | Bu seferin gemisi çoktan geçti. | This voyage's ship has come and gone. |
| `no_known_grievance` | — | Bildiğin açık bir dert yok. | You know of no open grievance. |
| `person_off_duty` | `crew_id` | {name} görevde değil. | {name} is not on duty. |
| `nothing_to_say` | `crew_id` | {name}: şimdilik söyleyeceği bir şey yok. | {name} has nothing to say for now. |
| `promises_full` | `limit` | Tutulmamış iki sözün var. Üçüncüsüne kimse inanmaz. | You have two promises to keep. Nobody would believe a third. |
| `wrong_stance` | `stance` | Bu gemiye bu emir verilmez. | That order does not fit this ship. |
| `already_used` | — | Bunu bir kez yaptın. | You have done that once. |
| `final_voyage` | — | Son seferde bu yol kapalı. | That way is closed on the final voyage. |
| `not_a_patrol` | — | Bu gemi parayla dönmez. | Money won't turn this one away. |
| `no_effect` | — | Bu emir şu an hiçbir şeyi değiştirmez. | That order would change nothing now. |
| `too_few_hands` | — | O gemiye ayıracak adam yok. | There are no hands to spare for her. |
| `no_room` | — | Ambarda yer yok, alınacak bir şey kalmıyor. | The hold is full. There is nothing you could take. |
| `cannot_be_bought` | — | Bu dert parayla kapanmaz. | That grievance is not for sale. |
| `nothing_planned` | — | Geri alınacak bir emir yok. | There is no order to take back. |

- `{state}`, `{condition}`, `{missing}`, `{legal_ranges}` ve `{name}` parametredeki kimliğin adıdır; adı App bulur (TK-08). `{missing}` virgülle ayrılmış listedir ve her eksik için gereken sayıyı da yazar.
- `mercer_counts`, `too_few_hands` ve `no_room` metinleri `economy.json`, `no_more_divisions`, `no_new_promises` ve `below_threshold` metinleri `run.json`, `first_voyage` metni `voyage.json` `first_voyage_closed` içindekilerin aynısıdır; `CNT-DUP` ayrılmalarını yakalar.
- `SETTLEMENT_REQUIREMENT_MISSING` içindeki `missing[]` değerleri `run.json` `settlement.requires[].id` alanlarıdır, aynı sırayla.
- `hidden` ve `COMMAND_UNKNOWN_ID` ekranda düğme olarak görünmez; yalnızca eski bir ekrandan gelen komutun cevabıdır.

**Sonuç.** Arayüz, bot, test ve tekrar aynı kapıdan girer; gizli yol yoktur.

**Nasıl doğrulanır.** `check_contracts.py` bu bölümün tablolarını `contracts/` ile karşılaştırır: her olayın yükü, her komutun yasal değerleri ve kodları, bir düğmenin yol açabileceği her kodun iki dilde metni vardır, öbürleri `player_visible: false` taşır. Özellik testleri rastgele geçerli ve geçersiz komut dizileri üretir: ret sonrası kanonik özet aynı kalır, kabul sonrası revizyon tam bir artar.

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
| `world` | 0 | Köken şablonu, sefer önerileri ve yeniden çekme, etiketler, temas planı, devriye sınaması, kademe, tutuklanma, ücretli işin geliri, silahçının teklifi |
| `event_selection` | 0 | Vardiya torbası, olay mı temas mı sınaması, olay, temas, gözlem ve toparlanma sahnesi seçimi, yelken arama, son seferin hafif vardiyası, katılımcı bağlama, seçenek riski |
| `combat` | turdaki savaş sırası (1, 2, 3…) | Kuruluş karıştırması, yeniden karıştırma, izinli niyet varyantı |
| `crew` | 0 | Mürettebat sahnesi seçimi, kararsız oyların payı |
| `loot` | 0 | Ganimetin aralıktaki yeri, ganimetten çıkan donanım, kart teklifleri |

Tabloda olmayan zar yoktur. Beş kişiden kimin vurulduğu, Madde oyları, yaraların dağılımı ve düşmanın niyeti zarsızdır.

Savaş akışı her savaşta yeniden kurulur; ilk savaşın uzun sürmesi ikinci savaşın karıştırmasını değiştirmez. Görsel süs (`cosmetic`) çekirdeğin dışındadır, Godot'nun kendi rastgeleliğini kullanır ve durumda yer almaz.

**Kullanım kuralları.**

- `Bounded(n)`: resmî reddetme yöntemi. `eşik = (2^32 − n) mod n`; eşikten küçük çekim atılır, sonra `mod n`. `n = 1` de bir çekim tüketir.
- Karıştırma: sondan başa Fisher–Yates; `i = n−1 … 1`, `j = Bounded(i+1)`, yer değiştir.
- Ağırlıklı seçim: adaylar kimliğe göre sıralanır, tam sayı ağırlıklar toplanır, tek `Bounded(toplam)` çekilir. Sıfır ağırlıklı aday listeye girmez. Vardiya torbası kimliğe göre sıralanmaz, `voyage.json` `watch_scheduler.draw_order` sırasıyla sayılır.
- Yüzde: `Bounded(100) < p`.
- Oy payı: `Bounded(3) − 1`; kararsız oylar oy kimliği sırasıyla çekilir.
- Her kullanım, olay kaydında akış adını ve önceki/sonraki çekim sayısını yazar (`rng` alanı).
- Beraberlik hiçbir zaman zarla bozulmaz; kimlik sırası karar verir. Bir kural kendi sırasını yazıyorsa o geçerlidir. Mürettebatın Madde teklifinde eşit farkı `article-definitions.json` içindeki `definitions` dizisinin sırası bozar (Maddeler sözleşmesi 5.3); derleyici bu sırayı saklar.
- Karıştırmadan önceki sıra bellidir: savaş kurulurken `deck.cards` sırası, yeniden karıştırmada kartların ıskartaya giriş sırası. Karışan listenin 0. sırası destenin üstüdür.
- "Eşit çekilir" denen seçim, kimlik sırasına konmuş liste üzerinde `Bounded(n)` ile yapılır. Listede tek aday varsa yine bir çekim tüketir.
- Yüzde 0 ve 100 de çekilir; sınama yalnızca kural o adımı atladığında yapılmaz.

**Tek komuttaki çekim sırası.** Bir kabulde birkaç zar varsa kuralların yazıldığı sırayla çekilir. Aynı akıştan birden çok zar isteyen anlar:

| An | Akış | Sıra |
|---|---|---|
| Sefer önerileri | `world` | 1, 2 ve 3. öneri için sırayla: hedef (yalnızca 2.), bölge, varış limanı, etiket sayısı, etiketler, `navy_patrol`, `protected` (yalnızca av), kademe (yalnızca `lead`) |
| Yeniden çekme | `world` | Yalnızca o önerinin satırı |
| Kalkış | `world` | Temas planı |
| Kademe ve gelir | `world` | İlk gereken anda: devriye sınaması, sonra kademe. Gelir en geç sefer sonunda |
| Vardiyanın başı | `event_selection` | Torba, olay mı temas mı, sonra içerik: olay, temas, gözlem metni ya da toparlanma sahnesi; katılımcı |
| Seçenek | `event_selection` | Risk, etkilerden önce |
| Ganimet | `loot` | Gemi 2. düzeyde tanınınca, 1. düzeydeyken alındıysa ya da battıysa savaş bitince aralıktaki yeri; ganimet kararından sonra donanım yüzdesi, tutarsa hangi parça |
| Kart teklifi | `loot` | 1, 2 ve 3. yer için sırayla: seyreklik yüzdesi, kart |
| Oylama | `crew` | Kararsız oylar, oy kimliği sırasıyla |

Öneri güvenceleri (`route_generation.guarantees`) yeni zar attırmaz: çekilmiş önerinin yalnızca varış limanını ya da hedefini değiştirir.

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
durum_özeti   = SHA-256(kanonik durum)
komut_özeti   = SHA-256(kanonik komut, zarfsız)
olaylar_özeti = SHA-256(kanonik EventRecord dizisi, zarf alanlarıyla)
zincir[0]     = SHA-256("tcs-chain-v1|" + komut_özeti[StartRun] + "|" + olaylar_özeti[0] + "|" + durum_özeti[0])
zincir[r]     = SHA-256("tcs-chain-v1|" + zincir[r−1] + "|" + komut_özeti[r] + "|" + olaylar_özeti[r] + "|" + durum_özeti[r])
```

Bütün özetler küçük harf hex metindir. Zincir durumun içinde tutulmaz, tekrar dosyasındadır. Komut kanonik yazılırken yazılmayan `?` parametreleri `null` olur; `seed` 16 haneli hex metindir.

| Girdi | SHA-256 |
|---|---|
| `{}` | `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a` |
| `{"B":true,"a":-2,"a_1":null,"b":1}` | `2386b398d42ae70139d540d1dda5f8dc91c838710ad568e458a1cc512e20d5f3` |
| `{"max":9223372036854775807,"min":-9223372036854775808}` | `161a1dcda7bae00f28f0ba32675f218fd4977065d2aa0439cf451c6d066dbbfb` |
| `{"list":[3,1,2],"name":"K\u00e2\u011f\u0131thane \"Kaptan\"\n"}` | `3db85e3a26a78d9b64f84f8e9a0bfb4ce7994585ea07aee91ebe2e689f19e021` |
| Zincirin başı: komut `{"kind":"StartRun"}`, olaylar `[]`, durum `{"revision":0}` | `zincir[0] = d4a1b1959bc71ebcd09a388c17bdf8596416c09976499ceaa6bdb7979d602774` |
| Ardından: komut `{"kind":"BeginWatch"}`, olaylar `[]`, durum `{"revision":1}` | `zincir[1] = bdeb8ba3a816489222ad2659e1cdfb195a66c65470812e935443f41efc8caa50` |

Zincir satırlarında komut ve durum yalnızca formülü göstermek için kısaltılmıştır. Gerçek komutla `RunId` örneği, tohum 1716, Açık Deniz, Sığlık Kılavuzu, yeni profil:

```json
{"background_id":"background.banks_pilot","difficulty_id":"normal","first_run":true,"ironman":false,"kind":"StartRun","oath_order":0,"previous_lead_ids":[],"previous_origin_id":null,"seed":"00000000000006b4","seen_events":{"ever":[],"previous_run":[],"two_or_three_runs_ago":[]},"seen_scenes":{"ever":[],"previous_run":[]},"unlocked_ids":[]}
```

Bu metnin özeti `d822ea8969d9e17d58b95fbf28c3d4e2e4b5c7990b261759bc3b3df244847c58`, `RunId` değeri `run_72593a7836ae306a` olur. Dört değer de Python'un standart `json` ve `hashlib` modülleriyle hesaplandı; aynı betik, formül değişmeden önceki örnek değeri de aynen üretti. M1-02 bunları `tests/golden/canonical/` altına yazar.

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
| `prototypes/foundation/content/glossary.json` | Sözlük: terim kimliği (`term.*`), iki dilde ad, metinde aranacak sözcük başları (`match`), iki dilde en çok 25 sözcüklük açıklama. Biçimi `SCHEMA.md` 18'dedir |
| `prototypes/foundation/content/names.json` | Ad hâlleri tablosu. Bugün yoktur; TK-08'deki tabloyla M1-20'de açılır |
| `prototypes/articles/article-*.json`, `conflict-matrix.json` | Maddeler |
| `prototypes/economy/ledger-rules.json` | Defterin hesapları ve yasal kayıt tablosu (ekonomi dosyası bunu genişletir) |

Yıldızlı satırlarda dosyanın adı değil, içindeki liste adı (`events`, `chains`, `crew_scenes`…) türü belirler. Yeni bir `events_….json` dosyası koda dokunmadan eklenir. Alanların tam listesi `prototypes/foundation/content/SCHEMA.md` içindedir. Ekipman ve kaptan geçmişleri `progression.json` dosyasındadır, `content/` altında değildir.

**Metnin ikinci hâli.** Okuyucu katı olduğu için şu alanlar tiplerde açıkça tanımlanır; başka `…_if_…` alanı bilinmeyen alandır:

| Dosya | Alan | Tutan hâl |
|---|---|---|
| `characters.json`, yay sonucu | `text_if_tarrant_truth_out`, `text_if_page_41_told` | Aynı adlı bayrak `true` |
| `characters.json`, Cole'un `unmended` sonucu | `text_if_scarf_shown` | Aynı adlı bayrak `true` |
| `characters.json`, Shaw'un `stands` ve `rival` sonuçları | `text_if_shaw_deafness_known` | Aynı adlı bayrak `true` |
| `characters.json`, yay sonucu | `text_if_shaw_absent` | Kişi ölü veya ağır yaralı |
| `characters.json`, yay | `if_lost_if_cole_absent`, `if_lost_if_mercer_absent` | Aynı |
| `ports.json`, düşürülme sonu | `text_if_mercer_absent` | Mercer ölü veya ağır yaralı, ya da rakip Mercer'ın kendisi |
| `origin.json`, seçenek ve onun `promise` etkisi | `text_first_run`, ikisinde birlikte | `options.first_run` `true` |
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

**Açıklama mı, kural mı.** Veri dosyalarındaki İngilizce cümleler iki türdür ve kod ikisini tek bir işaretten ayırır:

- **Yanında `handler` anahtarı olan cümle kuraldır.** `"handler": "<kimlik>"`, etkisi kapalı sözlüğe sığmayan kaydın kodda bir **özel işleyicisi** olduğunu söyler. Kod cümleyi yorumlamaz, kimliğe bakar. İşleyicinin testi aynı pakette yazılır.
- **Bir `handler` durduğu nesnenin bütün kural cümlelerini kapsar**, alttaki nesnelerinkiler dâhil. Alttaki nesnenin kendi `handler` anahtarı varsa orası onundur. Dosyanın kökünde tek başına duran cümlenin nesnesi yoktur; onun kimliği kökteki `handlers` tablosundadır: alan adı → kimlik.
- **`when` cümlesi taşıyan kayıtta kimlik kaydın kendi `id` alanıdır.** Olgular (`fact.*`) ve Baskı kaynakları böyledir; ayrıca `handler` yazılmaz. M2 kapanırken her olgunun kodda bir yazanı vardır ya da kaydında `written_by: content_only` yazar.
- **Hiçbir `handler` kapsamında olmayan her İngilizce cümle `[DocOnly]`dir** (`note`, `explained_in`, `mechanics`, adı `_note` ya da `_owner` ile biten alanlar…). Tipte böyle işaretlenir, pakete girmez, kod tarafından okunmaz. Açıklamayı düzeltmek paket özetini değiştirmez.
- Donanımda ve geçmişlerde `op: rule` etkisinin `id` alanı, yeminde ve `accessibility.json` ayarında kaydın `id` alanı işleyici kimliğinin kendisidir.

Kodda bir **işleyici kayıt listesi** durur: kimlik, onu yazacak paket, yazıldı mı. Derleyici, pakette geçen ama listede bulunmayan kimlikte `CNT-HANDLER-001` verir. M2 kapanırken M1 ve M2 paketlerinin satırlarında yazılmamış kimlik kalamaz. Böylece unutulmuş bir kural sessizce etkisiz kalamaz.

Listenin bugünkü hâli aşağıdadır. `tools/verify_foundation.py` dosyalardaki her kimliğin burada tam bir kez geçtiğini, `handler` kapsamında olmayan her İngilizce cümlenin de açıklama alanında durduğunu denetler.

| Paket | İşleyiciler |
|---|---|
| M1-07 | `money.round_down` |
| M1-13 | `route_generation.tag_condition` |
| M1-22 | `save_rules.save` |
| M2-09 | `chase_mode.caught` |
| M2-12 | `ledger_extension.journal` |
| M2-13 | `loans.terms`, `fees.port_bill`, `port_fee_percent_of_normal` |
| M2-15 | `reserve.voluntary_draw`, `outfitting_hold.bill`, `division_stances.by_the_book`, `division_stances.waive_half`, `division_stances.waive_all`, `division_stances.reward_one`, `division_stances.conceal`, `division_stances.grievance_relief`, `concealment.silence`, `concealment.price`, `concealment.hush_money`, `concealment.exposure`, `echo.short_count` |
| M2-19 | `pillars.decay`, `pillars.trust`, `pillars.baptiste_courage`, `cohorts.drift` |
| M2-20 | `grievances.escalation`, `grievances.decay`, `grievances.repeat`, `promises.lifecycle`, `promises.resolution`, `echo.broken_word` |
| M2-21 | `vote.count`, `vote.forecast` |
| M2-22 | `challenge.conditions`, `challenge.no_named_challenger`, `last_actions.stand_on_the_record`, `last_actions.settle_a_grievance`, `last_actions.give_your_word`, `last_actions.open_the_books`, `last_actions.buy_a_mess` |
| M2-23 | `ledger_extension.effect_postings`, `cargo_defaults.load` |
| M2-24 | `grievances.petition`, `coward_command.take_a_prize`, `struck_colours.take_a_prize`, `unfit_captain.hold_the_vote`, `unpaid_wounds.pay_the_claims`, `concealed_prize.restore_and_waive`, `empty_stores.fill_the_stores`, `empty_stores.extra_ration`, `neglected_ship.repair_the_ship`, `neglected_ship.give_cole_a_watch`, `empty_chest.divide_a_prize`, `overlong_cruise.settle_accounts`, `overlong_cruise.waive_the_next_share`, `passed_over.reward_them_too`, `crew_scene_selector.select`, `crew_scene_selector.port_scene`, `crew_scene_selector.step_3_hold` |
| M2-25 | `origin.start`, `difficulty_levels.enemy_hull`, `oath.stout_hulls`, `oath.long_memory`, `oath.short_patience`, `oath.deep_pockets` |
| M2-26 | `port_prices.total_bill`, `port_prices.arrival_rest`, `share_blocks.account`, `prize_disposition.abandon`, `port_call.order`, `service_levels.limits`, `port_action.treat_wounded` |
| M2-27 | `port_action.spend_training`, `port_action.careen`, `port_action.intelligence`, `port_action.armourer`, `port_action.shore_drill`, `port_action.meet_officer`, `port_action.bribe_official`, `port_action.seek_pardon`, `port_action.propose_article`, `port_action.stay_a_day`, `training.spend`, `deck_rules.limits`, `deck_rules.source_officer`, `deck_rules.source_equipment`, `deck_rules.source_event`, `deck_rules.source_port_4_catch_up`, `deck_rules.source_port_5_catch_up`, `fittings.install`, `fittings.source_armourer`, `fittings.source_event`, `redraw_proposal` |
| M2-28 | `route_generation.propose`, `route_variants.offer`, `route_variants.fast`, `route_variants.direct`, `route_variants.cautious`, `route_variants.concealed`, `route_variants.opportunistic`, `objectives.hunt`, `objectives.lead`, `objectives.escort`, `objectives.salvage`, `objectives.travel`, `objectives.errand`, `departure_choices.lie_low`, `concealed_always_available`, `salvage_income_bonus` |
| M2-29 | `consumption.per_watch`, `watch_scheduler.watch_order`, `watch_scheduler.draw`, `watch_scheduler.contact_plan`, `first_run.voyage_1` |
| M2-30 | `event_selector.select`, `event_selector.harrow_return`, `event_selector.participant_names`, `chains.run` |
| M2-31 | `captain_commands.choose`, `command.repair_at_sea`, `command.search_for_sail`, `command.shadow_lane`, `command.search_coast`, `command.press_on`, `command.change_heading`, `command.drill_guns`, `command.send_for_officer`, `command.answer_grievance`, `observations.select`, `observations.echo_mark`, `observations.echo_remark`, `observations.forming_grievance`, `observations.cohort_drift`, `observations.ship_threshold`, `observations.stores_margin`, `observations.contact_ahead`, `observations.port_market`, `observations.port_watch`, `observations.clerk_silence`, `observations.echo_of_choice`, `observations.next_watch_sign`, `sea_repair_bonus` |
| M2-32 | `contact_tiers.draw`, `contact_flow.run`, `contact_flow.avoid`, `contact_flow.shadow`, `contact_flow.signal`, `contact_flow.pursue`, `contact_flow.engage`, `contact_flow.buy_off`, `patrol_choice.orders`, `patrol_chase_position` |
| M2-33 | `combat_aftermath.record`, `appraisal.value`, `appraisal.captain_name`, `appraisal.condition`, `injury_compensation.casualties`, `surrender_terms.apply`, `aftermath_orders.choose`, `aftermath.tend_wounded`, `aftermath.stop_leaks`, `prize_disposition.choose`, `deck_rules.offer`, `deck_rules.source_full_combat`, `fittings.source_prize`, `free_treatment`, `hidden_cargo`, `echo.spent_lives` |
| M2-34 | `farming_brake.departure`, `arrest.test`, `sinks.bribe_official`, `sinks.lie_low`, `sinks.silence_witness`, `sinks.seek_pardon`, `sinks.prize_released`, `service_levels.pressure_shift`, `service_levels.refuge`, `pressure_on_surrender` |
| M2-35 | `recovery_flow.open`, `recovery_flow.order`, `recovery_flow.port_moment`, `recovery_flow.sea_moment`, `recovery_flow.ends_voyage`, `recovery_flow.line`, `recovery_flow.repeat_cost`, `recovery_flow.floors`, `recovery_flow.trigger_penniless`, `recovery_flow.trigger_no_powder`, `recovery_flow.trigger_crippled` |
| M2-36 | `victory.threshold`, `settlement.run`, `settlement.requires_share`, `settlement.requires_voyages`, `settlement.requires_obligations`, `settlement.requires_challenge`, `settlement.requires_departure`, `settlement.requires_ambition`, `settlement.step_liquidate`, `settlement.step_clear`, `settlement.step_audit`, `settlement.step_divide`, `settlement.step_own`, `settlement.step_answer`, `settlement.step_outfit`, `settlement.step_commit`, `final_voyage.run`, `final_voyage.slots`, `final_voyage.temptation`, `final_voyage.final_score`, `final_voyage.confidence_test`, `final_voyage.surrender`, `objectives.final` |
| M2-37 | `difficulty_levels.unlock_hard`, `log_pages.earn`, `log_pages.abandoned_run`, `oaths.unlock`, `memory.promise`, `memory.division`, `memory.harrow_echo`, `memory.crew_stance`, `memory.the_dead`, `ending.crew_lines`, `ending.sunk_in_combat`, `ending.deposed_by_vote` |
| M2-38 | `difficulty_levels.lower`, `save_rules.rewind`, `save_rules.ironman` |
| M2-43 | `named_crew_state.states`, `named_crew_state.hit`, `named_crew_state.first_hit`, `named_crew_state.next_hit`, `named_crew_state.forecast`, `grievances.owner_unavailable` |
| M3-02 | `visibility.levels` |
| M3-09 | `save_rules.undo` |
| M3-11 | `event_art.layers` |
| M3-21 | `first_run.tutorial` |
| M4 | `flagship_change.replace` |

**Pakete girmeyen bölümler.** `run.json` içindeki `simulation` ve `acceptance`, `recovery.json` içindeki `proof`, `voyage.json` içindeki `text_time_budget` oyun içeriği değildir. Tipe çevrilmeden atlanır, bu yüzden içlerindeki ondalık sayı hata sayılmaz. `combat/outcomes.json` savaş simülatörünün ürettiği özet tablodur; oyun onu okumaz, çünkü savaşı kendisi oynatır.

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

- **Terim metinde işaretlenmez.** Derleyici her metinde, `glossary.json` içindeki `match` başlarıyla sözcük başından eşleşen terimleri bulur ve kimlik sırasıyla o metnin anahtarının yanına listeler; Türkçe ekler bu yüzden sorun olmaz. Büyük küçük harf ayrılmaz, küçültme o dilin kültürüyle yapılır. F1 ya da sol tetik, ekrandaki metinlerin terim listesini açar. `accessibility.glossary_hints` açıkken App, aynı başlarla bulunan sözcüklerin altını çizer. Adı, açıklaması ya da `match` listesi boş terim `CNT-LOC` verir.
- Kaptanın adı serbest metindir; Türkçe metin onu ek gerektirmeyecek biçimde kurar.
- Kesme işareti dosyada düz (`'`) ya da eğik (`’`) yazılabilir; pakette ikisi de `’` olur.
- Büyük harfe çevirme yalnızca App'te, dilin kültürüyle yapılır. `i` Türkçede `İ` olur.
- Sahte dil (`qps`) ilk arayüzden itibaren vardır: metni %40 uzatır, köşeli ayraç içine alır. Çevrilmemiş veya taşan metin hemen görünür.

**Sonuç.** Yazar iki dili yan yana yazar. İki metinden biri diğerinin çevirisi gibi okunuyorsa bu editör hatasıdır; derleyici bunu yakalayamaz.

**Nasıl doğrulanır.** `CNT-LOC-*` tanıları ve sahte dille alınmış ekran görüntüleri.

## TK-09. Kayıt, tekrar ve göç

**Dosyalar.** Godot'da `custom_user_dir_name = "TheCaptainsShare"`. Kök: Windows'ta `%APPDATA%\TheCaptainsShare`, macOS'ta `~/Library/Application Support/TheCaptainsShare`.

```text
profiles/<1-3>/profile.json         açılanlar, istatistik, son turlarda  buluta gider
                                    görülen olay ve sahneler
profiles/<1-3>/active/run.json      süren tur                            buluta gider
profiles/<1-3>/active/replay.json   süren turun komutları                buluta gider
profiles/<1-3>/active/rewind_<1-3>.json  geri dönüş noktaları (ayar açıksa)  buluta gider
profiles/<1-3>/archive/<sıra>.json  son 20 tur                           yerelde kalır
settings/settings.json              ekran, ses, tuş, erişilebilirlik,    yerelde kalır
                                    içerik notunun "bir daha gösterme" işareti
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
   - **Geri dönüş yardımı** varsayılan olarak kapalıdır. Açıksa App, bu sefere veya bu liman uğrağına ait son üç kayıt noktasını tutar; kalkışın, varışın, oylama sonucunun ve tur sonunun gerisine dönülmez. Geri dönmek komut değildir: App o durumu yükler, tekrar dosyasını o revizyonda keser ve arşive not düşer. Zar durumun parçası olduğu için aynı seçim yine aynı sonucu verir.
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

**Karar.** Godot tarafı süren turu tek bir sınıf üzerinden görür:

```csharp
public sealed class GameSession
{
    public RunView View { get; }                         // oyuncunun bilmeye hakkı olan her şey
    public SubmitResult Submit(GameCommand command);     // kabul veya kodlu ret
    public CombatPreview PreviewTurn();                  // aynı çözücü, kopya durum, zar yok
    public event Action<PresentationBatch>? Resolved;    // sırayla oynatılacak olaylar
    public RunLogView Log { get; }                       // turun bütün değişimleri, sebebiyle, yeniden eskiye
    public ImmutableArray<RewindPoint> RewindPoints { get; }  // en çok üç; yardım kapalıysa ya da ironman turunda boş
    public void RewindTo(RewindPoint point);
    public int PagesIfAbandoned { get; }                 // progression.json between_runs
    public void Abandon();                               // turu "bırakıldı" diye arşivler, oturum biter
    public void Close();                                 // ana menüye döner; tur kayıtta bekler
}
```

Tur dışındaki düğmeler ikinci bir App sınıfına gider:

```csharp
public sealed class GameApp
{
    public ProfileView Profile { get; }                  // seçili yuva: süren turun yeri, sayfalar, açılanlar, son 20 tur ve tohumları
    public ProfileView SelectProfile(int slot);          // 1–3
    public GameSession? Continue();                      // süren tur yoksa null
    public GameSession StartRun(NewRunOptions options);  // options.Seed boşsa tohumu App üretir
    public SettingsStore Settings { get; }               // settings.json
    public GlossaryView Glossary { get; }                // paketin sözlüğü
}
```

**Hangi düğmenin arkasında hangi çağrı var.** Düğmelerin yeri, sırası ve metni `08` Bölüm 13'tedir.

| Düğme | Çağrı | Ne zaman kapalı ya da yok |
|---|---|---|
| Duraklat: Devam et | Yok, panel kapanır | — |
| Duraklat ve ana menü: Ayarlar | `GameApp.Settings` | — |
| Duraklat: Sözlük | `GameApp.Glossary` | — |
| Duraklat: Tur günlüğü; "Neden değişti?" penceresinde Bütün kayıt | `GameSession.Log` | — |
| Duraklat: Son karara dön | `GameSession.RewindPoints`, `RewindTo` | Geri dönüş yardımı kapalıysa ya da ironman turunda düğme yoktur |
| Duraklat: Sakin Sular'a geç | `Submit(new LowerDifficulty())`, onaydan sonra | `no_way_back`, `already_lowest`; nedeni yazar |
| Duraklat: Turu bırak; 7. seferin sonundan başlayarak liman ekranında da | Onay kutusu `PagesIfAbandoned` yazar, onay `Abandon` çağırır | Hiçbir zaman: bekleyen karar ne olursa olsun açıktır |
| Duraklat: Ana menü | `GameSession.Close` | — |
| Ana menü: Devam et | `GameApp.Continue` | Süren tur yoksa |
| Ana menü: Yeni tur | `GameApp.StartRun`. Seçili yuvada süren tur varsa önce Turu bırak onayı açılır; tur ancak o onaydan sonra arşivlenir ve Yeni tur ekranı gelir | — |
| Ana menü: Seyir defteri, Profil | `GameApp.Profile`, `SelectProfile` | — |
| Özet: Aynı tohumla oyna | Yeni tur ekranını, tohum alanı dolu olarak açar | — |

**Tohum.** Yeni tur ekranındaki tohum alanı isteğe bağlıdır. Boşsa App 64 bitlik tohumu işletim sisteminin rastgele baytlarından üretir (`ISeedSource`; testte sabit). Yazılan tohum tam 16 onaltılık hanedir, büyük harf küçültülür; başka yazı tur başlamadan, nedeniyle reddedilir. Tohum özet ekranında ve seyir defterinde `options.seed` alanından yazılır.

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
- **Çizim:** dünya her zaman 864×408 boyunda bir `SubViewport` içinde çizilir; ortadaki 640×360 güvenli alandır. Büyütme katı `S = max(1, floor(min(genişlik/640, yükseklik/360)))`, pencerenin fiziksel pikseliyle hesaplanır. Dünya en yakın komşu süzgeciyle S kat büyür ve ortalanır; pencereye sığmayan kenar kırpılır, artan yer `tar` rengi olur. Ölçülerin ve pencere tablosunun sahibi `08` Bölüm 4.1'dir. Arayüz bunun üstünde, pencerenin kendi çözünürlüğündedir ve %100–200 arasında ayrıca ölçeklenir.
- **Kişi portresi arayüz öğesidir.** Büst dünya tuvalinde değil, arayüz katmanındadır; yeri ve katı `08` Bölüm 4.1'dedir. Hangi yüzün görüneceğini satırın `expression` alanı seçer.
- **Çizici:** `Compatibility`. Godot belgeleri 2B ve tümleşik ekran kartları için bunu öneriyor.
- **Özetteki altı an App'te seçilir.** Kuralın sahibi `08` Bölüm 13'tür; çekirdek ağırlık hesaplamaz. `MomentSelector` turun olaylarını tekrar dosyasından yeniden üretir, `CommandId` değerine göre kümeler. İlk an köken, son an turu bitiren olaydır. Aradaki dördü için puan kesirsiz hesaplanır: `|pay değişimi| + 5 × |sütun değişimleri| + 5 × |güven değişimleri| + kayıp Gövde`. Eşitlikte sonraki küme seçilir; satırlar zaman sırasıyla dizilir. App bu altı anı `RunSummary` ile birlikte özet görünümüne ve arşive koyar.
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
- Başarımlar olayları dinler, kural değiştirmez, zorluk veya kalıcı güç vermez. Listeleri henüz yoktur; olup olmayacaklarına M5'te karar verilir, o güne kadar `UnlockAchievement` çağrılmaz.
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
| Maddeler | `articles-contract.md` Bölüm 13'teki bütün dosya ve durumlar | Set, projeksiyon, olay ve ret kodu, aşağıdaki karşılaştırma kuralıyla birebir |

**Madde örnekleri nasıl karşılaştırılır.** Her girdinin oyundaki karşılığı Maddeler sözleşmesi 13'teki tablodadır. Oy listesi ve oylar örneklerde girdidir; test bunları `TakeArticlePosition` komutuna değil, çekirdeğin iç oylama işlevine verir.

- **Olaylar.** Yalnızca Madde ve meydan okuma olayları karşılaştırılır; oyunun aralarına yazdığı öbür olaylar atlanır. Örnekte bulunmayan alan ve `event_id` karşılaştırılmaz. `sequence` değerinin kendisi değil, verdiği sıra karşılaştırılır.
- **Kimlikler.** İçerik kimliği harfiyen, çalışırken doğan kimlik bire bir eşlenerek karşılaştırılır: örnekteki aynı kimlik oyunda hep aynı kimliğe, ayrı kimlik ayrı kimliğe denk gelir.
- **Adımın beklenen sonucu.** Girdinin içindeki `expected_projection`, `expected_fact`, `expected_receipts`, `expected_player_exposure`, `expected_action_id` ve `expected_agreeing_officers`, çekirdeğin o adımda döndürdüğü sonuçla alan alan karşılaştırılır. Yaralı projeksiyonu durumda durmadığı için yalnızca burada sınanır. `expected_projections` satırları aynı projeksiyonların kimliğini ve okuduğu görüntüyü yazar. `project_economy_terms`, `project_injury_terms` ve `project_formal_vote_terms` yalnızca projeksiyonu hesaplayan işlevi çağırır: hesap açmaz, meydan okumayı etkinleştirmez, olay yazmaz.
- **Durum.** Aşağıdaki tablo her alanın karşılığını yazar.

| Örnekte | Oyunda |
|---|---|
| `watch` | `calendar.watch` |
| `article_set` | `articles` içindeki `article_set_id`, `revision`, `revision_id` ve `instances`. `article_definition_id` burada `definition_id` olur; `definition_version` ve `category` tanımdan, `adoption_transaction_id` kabul olayının `transaction_id` alanından okunur |
| `category_cooldowns` | `last_ballot_watch_by_category` + `cooldown_completed_watches`; oylanmamış bölümde `null` |
| `last_resolved_port_call_id` | `last_ballot_port_call` alanındaki uğrağın kimliği |
| `article_proposal` | `articles.proposal`. Kaptanın sözünden sonraki `ballot_ready` aşaması oyunda kaydedilmez (sözleşme 13) |
| `article_snapshots`, `current_article_snapshot_id` | `articles.snapshots` ve son görüntü. Oyunun sildiği eski görüntü aranmaz |
| `economy_leases` | `company.account` içindeki `article_snapshot_id`, `article_set_revision` ve `projection`. `divided` `true` ise hesap silinmiştir; `context` girdidir |
| `formal_vote_leases`, `challenge_stage`, `challenge_id` | `politics.challenge` içindeki `article_snapshot_id`, `projection` ve `stage`; oylama bitince kayıt `null` olur. `article_set_revision` kilitli görüntüden okunur, `pre_lock_roster` içinden yalnızca oy verenlerin kimliği, ağırlığı (grupta üyelerin toplamı) ve dışarıda kalanlar, sıraya bakılmadan, liste kuran işlevin sonucuyla karşılaştırılır; öbür alanları M0 biçimidir. `eligible_weight` ve `outcome` olaylarla karşılaştırılır; `context` girdidir |
| `political_facts_v2`, `observation_receipts_v2` | `politics.article_violations`, `politics.receipts`. Alındının `id` alanı oyunda `receipt_id` olur |
| `player_exposure_fact_ids` | Kaptanın alındı aldığı ihlallerin kimlikleri |
| `grievances`, `ledger_obligations`, `pending_challenges`, `resolved_votes` | İhlali yazan işlev bunların hiçbirine dokunmaz (sözleşme 8.3) |
| `run_loss`, `loss_reason` | `RunOutcome`. Hiçbir Madde örneği turu bitirmez |
| `rng_cursor`, `pending_work` | `rng.*.draws` değişmez; ertelenmiş iş doğmaz |
| `event_sequence`, girdideki `expected_revision` | İlki sayaçtır, karşılaştırılmaz. İkincisi girdidir |
| `surface`, `port_call_id`, `ballot_basis`, `crew_proposal_basis`, `crew_status`, `crew_trust`, 010'daki `pre_lock_roster` ve `article_adoption_vote_resolver`, 011'deki `article_violation_occurrences` | Girdidir: test durumu bunlardan kurar. Kişinin `wounded`, `missing` ve `departed` hâli oyunun durumunda yoktur, iç işlevler onları da tanır (sözleşme 6.1) |

3. **Eski sayı, aynı kod.** Örnekler kendi M0 paketleriyle çalışır: sistem koşulları boş, oy eşikleri ±3, kararsızda kaptan için en az +1. Maddelerin M0 paketi `tests/golden/m0/articles/` altındaki üç dosyadır (M1-05): yaşayan bir Madde sayısı değişince örnekler değişmez, Python doğrulayıcısı da örnekleri bu kopyayla oynatır. Oyunun paketi omurga 5.3'teki eşikleri kullanır. Fark yalnızca veridir. Eski `prototype.*` kimlikleri yalnızca bu test paketinde yaşar.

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

`gelistirme-paketleri.csv` üç aşama içerir: M1 (26 paket), M2 (43 paket), M3 (28 paket).

- **Bir paket = bir oturum + bir inceleme.** Büyük görünen paket bölünür, sınırı aşan iş yeni paket olur.
- Boy: **S** birkaç dosya, **M** bir alt sistem, **L** bir oturumu dolduran en büyük iş.
- `depends_on` alanı `none` ise hemen başlanır; birden çok bağımlılık `|` ile ayrılır. İlk beş paket ve M1-26 böyledir. M1-02, M1-03, M1-05 ve M1-26 bugünkü Mac'te, kurulum yapmadan başlar. M1-01 için .NET SDK, M1-04 için ayrıca Godot kurulum onayı gerekir.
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
