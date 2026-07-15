# Foundation and Headless Watch Loop Implementation Plan

> **Status: SUPERSEDED — DO NOT EXECUTE.** Technical review found that RNG ownership, command rejection, state modelling, content compilation, save/replay, and .NET 10 solution commands conflict with the upstream contracts. Replace this plan after Milestone M0 in `docs/production/game-development-master-plan.md` is approved.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish the professional C# repository foundation and deliver a deterministic, content-driven voyage watch loop that can be played from the terminal.

**Architecture:** The game rules live in a pure .NET core with no Godot, filesystem, network, or LLM dependencies. Infrastructure loads authored JSON content, while a thin CLI drives the core through explicit commands and renders returned domain events. Godot will consume the same core in a later, independently testable plan.

**Tech Stack:** Godot 4.7 .NET, .NET 10 LTS, C# 12, xUnit, System.Text.Json, GitHub Actions.

## Global Constraints

- Primary development platform: Apple Silicon macOS.
- Primary release and QA platform: Windows desktop; macOS is also supported.
- The core must remain playable without Godot, an LLM, or network access.
- All random decisions must use an explicit seed and a repository-owned deterministic PRNG.
- Runtime content uses stable string IDs; save-compatible state must never depend on array positions.
- Game rules may not read files, call APIs, render UI, or reference Godot types.
- This plan covers only foundation and the voyage watch loop; combat, crew politics, save/load, Godot UI, and LLM narration require separate plans.
- Use test-driven development and commit after every independently verifiable task.

---

## Target File Structure

```text
the-captains-share/
├── .github/workflows/ci.yml
├── Directory.Build.props
├── TheCaptainsShare.sln
├── content/events/
│   ├── spoiled-water.json
│   ├── sail-on-horizon.json
│   └── gun-deck-murmurs.json
├── docs/architecture.md
├── src/
│   ├── TheCaptainsShare.Core/
│   │   ├── Content/ContentCatalog.cs
│   │   ├── Content/VoyageDefinitions.cs
│   │   ├── Random/IDeterministicRandom.cs
│   │   ├── Random/XorShift64StarRandom.cs
│   │   ├── Runs/RunState.cs
│   │   ├── Voyage/GameEvent.cs
│   │   ├── Voyage/GameResult.cs
│   │   └── Voyage/VoyageEngine.cs
│   ├── TheCaptainsShare.Infrastructure/
│   │   └── Content/JsonContentLoader.cs
│   └── TheCaptainsShare.Cli/
│       ├── GameConsole.cs
│       └── Program.cs
└── tests/
    ├── TheCaptainsShare.Core.Tests/
    │   ├── ArchitectureTests.cs
    │   ├── Content/ContentCatalogTests.cs
    │   ├── Random/XorShift64StarRandomTests.cs
    │   └── Voyage/VoyageEngineTests.cs
    └── TheCaptainsShare.Infrastructure.Tests/
        └── Content/JsonContentLoaderTests.cs
```

## Task 1: Install and Verify the Toolchain

**Files:**
- No repository files are changed.

**Interfaces:**
- Produces: `dotnet` 10.0.x and `godot-mono` 4.7.x commands available on `PATH`.

- [ ] **Step 1: Install Godot .NET and its .NET SDK dependency**

Run:

```bash
brew install --cask godot-mono
```

Expected: Homebrew installs `godot-mono 4.7` and `dotnet-sdk 10.0.301` without errors.

- [ ] **Step 2: Verify the exact tool families**

Run:

```bash
dotnet --version
godot-mono --version
```

Expected: the first command starts with `10.0.` and the second starts with `4.7`.

- [ ] **Step 3: Verify the repository is clean before scaffolding**

Run:

```bash
git status --short --branch
```

Expected: `## main...origin/main` with no changed files other than this approved plan commit.

## Task 2: Scaffold the Solution and Enforce Boundaries

**Files:**
- Create: `TheCaptainsShare.sln`
- Create: `Directory.Build.props`
- Create: `src/TheCaptainsShare.Core/TheCaptainsShare.Core.csproj`
- Create: `src/TheCaptainsShare.Infrastructure/TheCaptainsShare.Infrastructure.csproj`
- Create: `src/TheCaptainsShare.Cli/TheCaptainsShare.Cli.csproj`
- Create: `tests/TheCaptainsShare.Core.Tests/TheCaptainsShare.Core.Tests.csproj`
- Create: `tests/TheCaptainsShare.Infrastructure.Tests/TheCaptainsShare.Infrastructure.Tests.csproj`
- Create: `tests/TheCaptainsShare.Core.Tests/ArchitectureTests.cs`
- Create: `docs/architecture.md`

**Interfaces:**
- Produces: a pure `TheCaptainsShare.Core` assembly, an infrastructure assembly that may depend on Core, and a CLI composition root that may depend on both.

- [ ] **Step 1: Create the solution and projects**

Run:

```bash
dotnet new sln -n TheCaptainsShare
dotnet new classlib -n TheCaptainsShare.Core -o src/TheCaptainsShare.Core --framework net10.0
dotnet new classlib -n TheCaptainsShare.Infrastructure -o src/TheCaptainsShare.Infrastructure --framework net10.0
dotnet new console -n TheCaptainsShare.Cli -o src/TheCaptainsShare.Cli --framework net10.0
dotnet new xunit -n TheCaptainsShare.Core.Tests -o tests/TheCaptainsShare.Core.Tests --framework net10.0
dotnet new xunit -n TheCaptainsShare.Infrastructure.Tests -o tests/TheCaptainsShare.Infrastructure.Tests --framework net10.0
dotnet sln TheCaptainsShare.sln add src/TheCaptainsShare.Core/TheCaptainsShare.Core.csproj src/TheCaptainsShare.Infrastructure/TheCaptainsShare.Infrastructure.csproj src/TheCaptainsShare.Cli/TheCaptainsShare.Cli.csproj tests/TheCaptainsShare.Core.Tests/TheCaptainsShare.Core.Tests.csproj tests/TheCaptainsShare.Infrastructure.Tests/TheCaptainsShare.Infrastructure.Tests.csproj
dotnet add src/TheCaptainsShare.Infrastructure reference src/TheCaptainsShare.Core
dotnet add src/TheCaptainsShare.Cli reference src/TheCaptainsShare.Core src/TheCaptainsShare.Infrastructure
dotnet add tests/TheCaptainsShare.Core.Tests reference src/TheCaptainsShare.Core
dotnet add tests/TheCaptainsShare.Infrastructure.Tests reference src/TheCaptainsShare.Core src/TheCaptainsShare.Infrastructure
rm src/TheCaptainsShare.Core/Class1.cs src/TheCaptainsShare.Infrastructure/Class1.cs tests/TheCaptainsShare.Core.Tests/UnitTest1.cs tests/TheCaptainsShare.Infrastructure.Tests/UnitTest1.cs
```

Expected: all five projects are listed by `dotnet sln TheCaptainsShare.sln list`.

- [ ] **Step 2: Add repository-wide compiler settings**

Create `Directory.Build.props`:

```xml
<Project>
  <PropertyGroup>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
    <LangVersion>12.0</LangVersion>
    <Deterministic>true</Deterministic>
  </PropertyGroup>
</Project>
```

- [ ] **Step 3: Write the failing architecture test**

Create `tests/TheCaptainsShare.Core.Tests/ArchitectureTests.cs`:

```csharp
using TheCaptainsShare.Core.Runs;

namespace TheCaptainsShare.Core.Tests;

public sealed class ArchitectureTests
{
    [Fact]
    public void Core_does_not_reference_presentation_or_infrastructure()
    {
        var forbiddenPrefixes = new[] { "Godot", "TheCaptainsShare.Infrastructure" };
        var references = typeof(RunState).Assembly.GetReferencedAssemblies();

        Assert.DoesNotContain(
            references,
            reference => forbiddenPrefixes.Any(prefix =>
                reference.Name?.StartsWith(prefix, StringComparison.Ordinal) == true));
    }
}
```

- [ ] **Step 4: Run the test and verify it fails because `RunState` does not exist**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter ArchitectureTests
```

Expected: build failure containing `TheCaptainsShare.Core.Runs` or `RunState` not found.

- [ ] **Step 5: Add the minimum type that establishes the Core assembly**

Create `src/TheCaptainsShare.Core/Runs/RunState.cs`:

```csharp
namespace TheCaptainsShare.Core.Runs;

public sealed record RunState(ulong Seed);
```

- [ ] **Step 6: Document the dependency rule**

Create `docs/architecture.md`:

```markdown
# Architecture

The Captain's Share is a game-first, AI-optional desktop game.

Dependencies point inward:

1. `TheCaptainsShare.Core` owns deterministic rules and state. It has no Godot, file, network, or LLM dependency.
2. `TheCaptainsShare.Infrastructure` implements filesystem and, later, provider adapters. It may reference Core.
3. `TheCaptainsShare.Cli` and the future Godot project are composition roots. They may reference Core and Infrastructure.
4. JSON content contains authored definitions with stable IDs. Runtime state contains IDs and values, not display text or asset paths.

The UI sends commands to Core and renders returned domain events. LLM providers may narrate validated events but never mutate game state.
```

- [ ] **Step 7: Run all tests**

Run:

```bash
dotnet test TheCaptainsShare.sln
```

Expected: all tests pass.

- [ ] **Step 8: Commit the foundation**

```bash
git add TheCaptainsShare.sln Directory.Build.props src tests docs/architecture.md
git commit -m "build: scaffold deterministic game core"
```

## Task 3: Add a Save-Friendly Deterministic Random Source

**Files:**
- Create: `src/TheCaptainsShare.Core/Random/IDeterministicRandom.cs`
- Create: `src/TheCaptainsShare.Core/Random/XorShift64StarRandom.cs`
- Create: `tests/TheCaptainsShare.Core.Tests/Random/XorShift64StarRandomTests.cs`

**Interfaces:**
- Produces: `IDeterministicRandom.NextInt(int exclusiveMax)` and a serializable `State` value.

- [ ] **Step 1: Write failing determinism tests**

Create `tests/TheCaptainsShare.Core.Tests/Random/XorShift64StarRandomTests.cs`:

```csharp
using TheCaptainsShare.Core.Random;

namespace TheCaptainsShare.Core.Tests.Random;

public sealed class XorShift64StarRandomTests
{
    [Fact]
    public void Same_seed_produces_the_same_sequence()
    {
        var first = new XorShift64StarRandom(1716);
        var second = new XorShift64StarRandom(1716);

        var firstSequence = Enumerable.Range(0, 20).Select(_ => first.NextInt(100)).ToArray();
        var secondSequence = Enumerable.Range(0, 20).Select(_ => second.NextInt(100)).ToArray();

        Assert.Equal(firstSequence, secondSequence);
    }

    [Fact]
    public void State_can_resume_a_sequence()
    {
        var original = new XorShift64StarRandom(1716);
        _ = original.NextInt(100);
        var resumed = XorShift64StarRandom.FromState(original.State);

        Assert.Equal(original.NextInt(100), resumed.NextInt(100));
    }

    [Fact]
    public void NextInt_rejects_non_positive_bounds()
    {
        var random = new XorShift64StarRandom(1716);

        Assert.Throws<ArgumentOutOfRangeException>(() => random.NextInt(0));
    }
}
```

- [ ] **Step 2: Run tests and verify they fail**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter XorShift64StarRandomTests
```

Expected: build failure because the random types do not exist.

- [ ] **Step 3: Implement the random source contract**

Create `src/TheCaptainsShare.Core/Random/IDeterministicRandom.cs`:

```csharp
namespace TheCaptainsShare.Core.Random;

public interface IDeterministicRandom
{
    ulong State { get; }

    int NextInt(int exclusiveMax);
}
```

Create `src/TheCaptainsShare.Core/Random/XorShift64StarRandom.cs`:

```csharp
namespace TheCaptainsShare.Core.Random;

public sealed class XorShift64StarRandom : IDeterministicRandom
{
    private const ulong Multiplier = 2685821657736338717UL;
    private ulong _state;

    public XorShift64StarRandom(ulong seed)
    {
        _state = seed == 0 ? 0x9E3779B97F4A7C15UL : seed;
    }

    private XorShift64StarRandom(ulong state, bool _)
    {
        _state = state == 0 ? 0x9E3779B97F4A7C15UL : state;
    }

    public ulong State => _state;

    public static XorShift64StarRandom FromState(ulong state) => new(state, true);

    public int NextInt(int exclusiveMax)
    {
        if (exclusiveMax <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(exclusiveMax));
        }

        return (int)(NextUInt64() % (ulong)exclusiveMax);
    }

    private ulong NextUInt64()
    {
        var value = _state;
        value ^= value >> 12;
        value ^= value << 25;
        value ^= value >> 27;
        _state = value;
        return value * Multiplier;
    }
}
```

- [ ] **Step 4: Run the random tests**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter XorShift64StarRandomTests
```

Expected: three tests pass.

- [ ] **Step 5: Commit deterministic randomness**

```bash
git add src/TheCaptainsShare.Core/Random tests/TheCaptainsShare.Core.Tests/Random
git commit -m "feat: add deterministic run random source"
```

## Task 4: Define and Validate Voyage Content

**Files:**
- Create: `src/TheCaptainsShare.Core/Content/VoyageDefinitions.cs`
- Create: `src/TheCaptainsShare.Core/Content/ContentCatalog.cs`
- Create: `tests/TheCaptainsShare.Core.Tests/Content/ContentCatalogTests.cs`

**Interfaces:**
- Produces: `ContentCatalog.Events` and `ContentCatalog.GetEvent(string id)`.
- Consumes: authored `VoyageEventDefinition` values supplied by Infrastructure.

- [ ] **Step 1: Write failing catalog tests**

Create `tests/TheCaptainsShare.Core.Tests/Content/ContentCatalogTests.cs`:

```csharp
using TheCaptainsShare.Core.Content;

namespace TheCaptainsShare.Core.Tests.Content;

public sealed class ContentCatalogTests
{
    [Fact]
    public void Rejects_duplicate_event_ids()
    {
        var definition = Event("duplicate");

        var exception = Assert.Throws<ContentValidationException>(
            () => new ContentCatalog([definition, definition]));

        Assert.Contains("duplicate", exception.Message, StringComparison.Ordinal);
    }

    [Fact]
    public void Rejects_events_without_choices()
    {
        var definition = new VoyageEventDefinition("empty", "Empty", "Body", []);

        Assert.Throws<ContentValidationException>(() => new ContentCatalog([definition]));
    }

    private static VoyageEventDefinition Event(string id) => new(
        id,
        "Title",
        "Body",
        [new VoyageOptionDefinition("accept", "Accept", [])]);
}
```

- [ ] **Step 2: Run tests and verify they fail**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter ContentCatalogTests
```

Expected: build failure because the content types do not exist.

- [ ] **Step 3: Add typed definitions**

Create `src/TheCaptainsShare.Core/Content/VoyageDefinitions.cs`:

```csharp
namespace TheCaptainsShare.Core.Content;

public enum VoyageEffectType
{
    Provisions,
    CrewConfidence,
    CaptainsShare
}

public sealed record VoyageEffect(VoyageEffectType Type, int Amount);

public sealed record VoyageOptionDefinition(
    string Id,
    string Text,
    VoyageEffect[] Effects);

public sealed record VoyageEventDefinition(
    string Id,
    string Title,
    string Body,
    VoyageOptionDefinition[] Options);
```

- [ ] **Step 4: Implement catalog validation**

Create `src/TheCaptainsShare.Core/Content/ContentCatalog.cs`:

```csharp
namespace TheCaptainsShare.Core.Content;

public sealed class ContentValidationException(string message) : Exception(message)
{
}

public sealed class ContentCatalog
{
    private readonly IReadOnlyDictionary<string, VoyageEventDefinition> _events;

    public ContentCatalog(IEnumerable<VoyageEventDefinition> events)
    {
        var definitions = events.ToArray();
        Validate(definitions);
        _events = definitions.ToDictionary(item => item.Id, StringComparer.Ordinal);
        Events = definitions.OrderBy(item => item.Id, StringComparer.Ordinal).ToArray();
    }

    public IReadOnlyList<VoyageEventDefinition> Events { get; }

    public VoyageEventDefinition GetEvent(string id) =>
        _events.TryGetValue(id, out var definition)
            ? definition
            : throw new KeyNotFoundException($"Unknown voyage event '{id}'.");

    private static void Validate(IReadOnlyList<VoyageEventDefinition> definitions)
    {
        if (definitions.Count == 0)
        {
            throw new ContentValidationException("At least one voyage event is required.");
        }

        var duplicate = definitions
            .GroupBy(item => item.Id, StringComparer.Ordinal)
            .FirstOrDefault(group => group.Count() > 1);

        if (duplicate is not null)
        {
            throw new ContentValidationException($"Duplicate voyage event id '{duplicate.Key}'.");
        }

        foreach (var definition in definitions)
        {
            if (string.IsNullOrWhiteSpace(definition.Id) || definition.Options.Length == 0)
            {
                throw new ContentValidationException(
                    $"Voyage event '{definition.Id}' requires a stable id and at least one option.");
            }

            if (definition.Options.Select(option => option.Id).Distinct(StringComparer.Ordinal).Count()
                != definition.Options.Length)
            {
                throw new ContentValidationException(
                    $"Voyage event '{definition.Id}' contains duplicate option ids.");
            }
        }
    }
}
```

- [ ] **Step 5: Run catalog tests**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter ContentCatalogTests
```

Expected: both tests pass.

- [ ] **Step 6: Commit the content model**

```bash
git add src/TheCaptainsShare.Core/Content tests/TheCaptainsShare.Core.Tests/Content
git commit -m "feat: define validated voyage content"
```

## Task 5: Load Authored JSON Content Through Infrastructure

**Files:**
- Create: `src/TheCaptainsShare.Infrastructure/Content/JsonContentLoader.cs`
- Create: `tests/TheCaptainsShare.Infrastructure.Tests/Content/JsonContentLoaderTests.cs`
- Create: `content/events/spoiled-water.json`
- Create: `content/events/sail-on-horizon.json`
- Create: `content/events/gun-deck-murmurs.json`

**Interfaces:**
- Consumes: a directory containing one `VoyageEventDefinition` per JSON file.
- Produces: a validated `ContentCatalog`.

- [ ] **Step 1: Write the failing loader test**

Create `tests/TheCaptainsShare.Infrastructure.Tests/Content/JsonContentLoaderTests.cs`:

```csharp
using TheCaptainsShare.Infrastructure.Content;

namespace TheCaptainsShare.Infrastructure.Tests.Content;

public sealed class JsonContentLoaderTests : IDisposable
{
    private readonly string _directory = Path.Combine(
        Path.GetTempPath(),
        $"captains-share-{Guid.NewGuid():N}");

    [Fact]
    public void Loads_snake_case_effects_from_json()
    {
        Directory.CreateDirectory(_directory);
        File.WriteAllText(
            Path.Combine(_directory, "event.json"),
            """
            {
              "id": "test-event",
              "title": "Test",
              "body": "A test event.",
              "options": [
                {
                  "id": "accept",
                  "text": "Accept",
                  "effects": [
                    { "type": "crew_confidence", "amount": 4 }
                  ]
                }
              ]
            }
            """);

        var catalog = new JsonContentLoader().LoadVoyageEvents(_directory);

        var effect = catalog.GetEvent("test-event").Options.Single().Effects.Single();
        Assert.Equal(4, effect.Amount);
    }

    public void Dispose()
    {
        if (Directory.Exists(_directory))
        {
            Directory.Delete(_directory, recursive: true);
        }
    }
}
```

- [ ] **Step 2: Run the test and verify it fails**

Run:

```bash
dotnet test tests/TheCaptainsShare.Infrastructure.Tests --filter JsonContentLoaderTests
```

Expected: build failure because `JsonContentLoader` does not exist.

- [ ] **Step 3: Implement ordered, validated JSON loading**

Create `src/TheCaptainsShare.Infrastructure/Content/JsonContentLoader.cs`:

```csharp
using System.Text.Json;
using System.Text.Json.Serialization;
using TheCaptainsShare.Core.Content;

namespace TheCaptainsShare.Infrastructure.Content;

public sealed class JsonContentLoader
{
    private static readonly JsonSerializerOptions Options = new()
    {
        PropertyNameCaseInsensitive = true,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        Converters = { new JsonStringEnumConverter(JsonNamingPolicy.SnakeCaseLower) }
    };

    public ContentCatalog LoadVoyageEvents(string directory)
    {
        if (!Directory.Exists(directory))
        {
            throw new DirectoryNotFoundException($"Voyage content directory not found: {directory}");
        }

        var definitions = Directory
            .EnumerateFiles(directory, "*.json", SearchOption.TopDirectoryOnly)
            .OrderBy(path => path, StringComparer.Ordinal)
            .Select(LoadDefinition)
            .ToArray();

        return new ContentCatalog(definitions);
    }

    private static VoyageEventDefinition LoadDefinition(string path)
    {
        try
        {
            var json = File.ReadAllText(path);
            return JsonSerializer.Deserialize<VoyageEventDefinition>(json, Options)
                ?? throw new ContentValidationException($"Content file '{path}' is empty.");
        }
        catch (JsonException exception)
        {
            throw new ContentValidationException(
                $"Invalid voyage content '{path}': {exception.Message}");
        }
    }
}
```

- [ ] **Step 4: Add three initial authored events**

Create `content/events/spoiled-water.json`:

```json
{
  "id": "spoiled-water",
  "title": "A Sour Cask",
  "body": "The opened water cask reeks of rot. Baptiste watches the thirsty hands gather.",
  "options": [
    {
      "id": "ration",
      "text": "Ration what remains.",
      "effects": [
        { "type": "provisions", "amount": -2 },
        { "type": "crew_confidence", "amount": -2 }
      ]
    },
    {
      "id": "replace",
      "text": "Open the officers' reserve.",
      "effects": [
        { "type": "provisions", "amount": -5 },
        { "type": "crew_confidence", "amount": 4 }
      ]
    }
  ]
}
```

Create `content/events/sail-on-horizon.json`:

```json
{
  "id": "sail-on-horizon",
  "title": "A Sail to Leeward",
  "body": "A pale square breaks the horizon. Shaw insists a fat merchantman would not run so close to Cuba.",
  "options": [
    {
      "id": "pursue",
      "text": "Crowd sail and investigate.",
      "effects": [
        { "type": "provisions", "amount": -2 },
        { "type": "crew_confidence", "amount": 2 }
      ]
    },
    {
      "id": "hold-course",
      "text": "Hold the present course.",
      "effects": [
        { "type": "crew_confidence", "amount": -1 }
      ]
    }
  ]
}
```

Create `content/events/gun-deck-murmurs.json`:

```json
{
  "id": "gun-deck-murmurs",
  "title": "Murmurs Below",
  "body": "The gun crews say prizes grow scarce whenever caution reaches the quarterdeck.",
  "options": [
    {
      "id": "hear-them",
      "text": "Let Mercer hear their grievance.",
      "effects": [
        { "type": "crew_confidence", "amount": 3 }
      ]
    },
    {
      "id": "silence-them",
      "text": "Order the deck cleared.",
      "effects": [
        { "type": "crew_confidence", "amount": -4 }
      ]
    }
  ]
}
```

- [ ] **Step 5: Run loader and catalog tests**

Run:

```bash
dotnet test tests/TheCaptainsShare.Infrastructure.Tests
dotnet test tests/TheCaptainsShare.Core.Tests --filter ContentCatalogTests
```

Expected: all selected tests pass.

- [ ] **Step 6: Commit the content pipeline**

```bash
git add src/TheCaptainsShare.Infrastructure content tests/TheCaptainsShare.Infrastructure.Tests
git commit -m "feat: load authored voyage events from json"
```

## Task 6: Implement the Deterministic Watch and Choice Engine

**Files:**
- Replace: `src/TheCaptainsShare.Core/Runs/RunState.cs`
- Create: `src/TheCaptainsShare.Core/Voyage/GameEvent.cs`
- Create: `src/TheCaptainsShare.Core/Voyage/GameResult.cs`
- Create: `src/TheCaptainsShare.Core/Voyage/VoyageEngine.cs`
- Create: `tests/TheCaptainsShare.Core.Tests/Voyage/VoyageEngineTests.cs`

**Interfaces:**
- Consumes: `RunState`, `ContentCatalog`, and `IDeterministicRandom`.
- Produces: `GameResult<RunState>` from `StartWatch` and `ChooseOption`.

- [ ] **Step 1: Write failing engine tests**

Create `tests/TheCaptainsShare.Core.Tests/Voyage/VoyageEngineTests.cs`:

```csharp
using TheCaptainsShare.Core.Content;
using TheCaptainsShare.Core.Random;
using TheCaptainsShare.Core.Runs;
using TheCaptainsShare.Core.Voyage;

namespace TheCaptainsShare.Core.Tests.Voyage;

public sealed class VoyageEngineTests
{
    private static readonly ContentCatalog Catalog = new(
    [
        new VoyageEventDefinition(
            "event-a",
            "Event A",
            "Body",
            [
                new VoyageOptionDefinition(
                    "accept",
                    "Accept",
                    [
                        new VoyageEffect(VoyageEffectType.Provisions, -3),
                        new VoyageEffect(VoyageEffectType.CrewConfidence, 5)
                    ])
            ])
    ]);

    [Fact]
    public void StartWatch_draws_an_event_and_advances_the_watch()
    {
        var state = RunState.Create(1716);
        var engine = new VoyageEngine(Catalog, new XorShift64StarRandom(1716));

        var result = engine.StartWatch(state);

        Assert.Equal(1, result.State.Watch);
        Assert.Equal(VoyagePhase.AwaitingChoice, result.State.Phase);
        Assert.Equal("event-a", result.State.CurrentEventId);
        Assert.Contains(result.Events, item => item is VoyageEventDrawn);
    }

    [Fact]
    public void ChooseOption_applies_effects_and_returns_to_ready()
    {
        var engine = new VoyageEngine(Catalog, new XorShift64StarRandom(1716));
        var awaitingChoice = engine.StartWatch(RunState.Create(1716)).State;

        var result = engine.ChooseOption(awaitingChoice, "accept");

        Assert.Equal(17, result.State.Resources.Provisions);
        Assert.Equal(65, result.State.Resources.CrewConfidence);
        Assert.Equal(VoyagePhase.Ready, result.State.Phase);
        Assert.Null(result.State.CurrentEventId);
    }

    [Fact]
    public void Crew_confidence_is_clamped_between_zero_and_one_hundred()
    {
        var state = RunState.Create(1716) with
        {
            Resources = new RunResources(20, 99, 0)
        };
        var engine = new VoyageEngine(Catalog, new XorShift64StarRandom(1716));

        var result = engine.ChooseOption(engine.StartWatch(state).State, "accept");

        Assert.Equal(100, result.State.Resources.CrewConfidence);
    }
}
```

- [ ] **Step 2: Run tests and verify they fail**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests --filter VoyageEngineTests
```

Expected: build failure because the expanded run and voyage types do not exist.

- [ ] **Step 3: Expand run state**

Replace `src/TheCaptainsShare.Core/Runs/RunState.cs`:

```csharp
namespace TheCaptainsShare.Core.Runs;

public enum VoyagePhase
{
    Ready,
    AwaitingChoice
}

public sealed record RunResources(
    int Provisions,
    int CrewConfidence,
    int CaptainsShare);

public sealed record RunState(
    ulong Seed,
    int Watch,
    RunResources Resources,
    VoyagePhase Phase,
    string? CurrentEventId)
{
    public static RunState Create(ulong seed) => new(
        seed,
        Watch: 0,
        new RunResources(Provisions: 20, CrewConfidence: 60, CaptainsShare: 0),
        VoyagePhase.Ready,
        CurrentEventId: null);
}
```

- [ ] **Step 4: Add domain events and result type**

Create `src/TheCaptainsShare.Core/Voyage/GameEvent.cs`:

```csharp
using TheCaptainsShare.Core.Content;

namespace TheCaptainsShare.Core.Voyage;

public abstract record GameEvent;

public sealed record WatchStarted(int Watch) : GameEvent;

public sealed record VoyageEventDrawn(string EventId) : GameEvent;

public sealed record VoyageOptionChosen(string EventId, string OptionId) : GameEvent;

public sealed record ResourceChanged(VoyageEffectType Type, int Amount) : GameEvent;
```

Create `src/TheCaptainsShare.Core/Voyage/GameResult.cs`:

```csharp
namespace TheCaptainsShare.Core.Voyage;

public sealed record GameResult<TState>(TState State, IReadOnlyList<GameEvent> Events);
```

- [ ] **Step 5: Implement the voyage engine**

Create `src/TheCaptainsShare.Core/Voyage/VoyageEngine.cs`:

```csharp
using TheCaptainsShare.Core.Content;
using TheCaptainsShare.Core.Random;
using TheCaptainsShare.Core.Runs;

namespace TheCaptainsShare.Core.Voyage;

public sealed class VoyageEngine(
    ContentCatalog catalog,
    IDeterministicRandom random)
{
    public GameResult<RunState> StartWatch(RunState state)
    {
        if (state.Phase != VoyagePhase.Ready)
        {
            throw new InvalidOperationException("A watch cannot start while a choice is pending.");
        }

        var definition = catalog.Events[random.NextInt(catalog.Events.Count)];
        var nextState = state with
        {
            Watch = state.Watch + 1,
            Phase = VoyagePhase.AwaitingChoice,
            CurrentEventId = definition.Id
        };

        return new GameResult<RunState>(
            nextState,
            [new WatchStarted(nextState.Watch), new VoyageEventDrawn(definition.Id)]);
    }

    public GameResult<RunState> ChooseOption(RunState state, string optionId)
    {
        if (state.Phase != VoyagePhase.AwaitingChoice || state.CurrentEventId is null)
        {
            throw new InvalidOperationException("There is no voyage choice to resolve.");
        }

        var definition = catalog.GetEvent(state.CurrentEventId);
        var option = definition.Options.SingleOrDefault(item => item.Id == optionId)
            ?? throw new ArgumentException(
                $"Unknown option '{optionId}' for event '{definition.Id}'.",
                nameof(optionId));

        var resources = option.Effects.Aggregate(state.Resources, ApplyEffect);
        var nextState = state with
        {
            Resources = resources,
            Phase = VoyagePhase.Ready,
            CurrentEventId = null
        };

        var events = new List<GameEvent>
        {
            new VoyageOptionChosen(definition.Id, option.Id)
        };
        events.AddRange(option.Effects.Select(effect => new ResourceChanged(effect.Type, effect.Amount)));

        return new GameResult<RunState>(nextState, events);
    }

    private static RunResources ApplyEffect(RunResources resources, VoyageEffect effect) =>
        effect.Type switch
        {
            VoyageEffectType.Provisions => resources with
            {
                Provisions = Math.Max(0, resources.Provisions + effect.Amount)
            },
            VoyageEffectType.CrewConfidence => resources with
            {
                CrewConfidence = Math.Clamp(resources.CrewConfidence + effect.Amount, 0, 100)
            },
            VoyageEffectType.CaptainsShare => resources with
            {
                CaptainsShare = Math.Max(0, resources.CaptainsShare + effect.Amount)
            },
            _ => throw new ArgumentOutOfRangeException(nameof(effect))
        };
}
```

- [ ] **Step 6: Run core tests**

Run:

```bash
dotnet test tests/TheCaptainsShare.Core.Tests
```

Expected: all core tests pass.

- [ ] **Step 7: Commit the watch engine**

```bash
git add src/TheCaptainsShare.Core/Runs src/TheCaptainsShare.Core/Voyage tests/TheCaptainsShare.Core.Tests
git commit -m "feat: resolve deterministic voyage watches"
```

## Task 7: Make the Watch Loop Playable in the Terminal

**Files:**
- Modify: `src/TheCaptainsShare.Cli/TheCaptainsShare.Cli.csproj`
- Replace: `src/TheCaptainsShare.Cli/Program.cs`
- Create: `src/TheCaptainsShare.Cli/GameConsole.cs`

**Interfaces:**
- Consumes: `JsonContentLoader`, `VoyageEngine`, and console input.
- Produces: an interactive terminal loop and a non-interactive `--validate-content` command.

- [ ] **Step 1: Copy authored content into CLI builds**

Add this item group inside `src/TheCaptainsShare.Cli/TheCaptainsShare.Cli.csproj`:

```xml
<ItemGroup>
  <Content Include="../../content/**/*">
    <Link>content/%(RecursiveDir)%(Filename)%(Extension)</Link>
    <CopyToOutputDirectory>PreserveNewest</CopyToOutputDirectory>
  </Content>
</ItemGroup>
```

- [ ] **Step 2: Add the console renderer and input loop**

Create `src/TheCaptainsShare.Cli/GameConsole.cs`:

```csharp
using TheCaptainsShare.Core.Content;
using TheCaptainsShare.Core.Random;
using TheCaptainsShare.Core.Runs;
using TheCaptainsShare.Core.Voyage;

namespace TheCaptainsShare.Cli;

public sealed class GameConsole(
    ContentCatalog catalog,
    TextReader input,
    TextWriter output)
{
    public void Run(ulong seed)
    {
        var state = RunState.Create(seed);
        var random = new XorShift64StarRandom(seed);
        var engine = new VoyageEngine(catalog, random);

        output.WriteLine($"The Captain's Share — seed {seed}");

        while (true)
        {
            var watch = engine.StartWatch(state);
            state = watch.State;
            var definition = catalog.GetEvent(state.CurrentEventId!);

            output.WriteLine();
            output.WriteLine($"Watch {state.Watch}: {definition.Title}");
            output.WriteLine(definition.Body);

            for (var index = 0; index < definition.Options.Length; index++)
            {
                output.WriteLine($"{index + 1}. {definition.Options[index].Text}");
            }

            var selection = ReadSelection(definition.Options.Length);
            if (selection is null)
            {
                return;
            }

            state = engine.ChooseOption(state, definition.Options[selection.Value - 1].Id).State;
            output.WriteLine(
                $"Provisions {state.Resources.Provisions} | "
                + $"Confidence {state.Resources.CrewConfidence} | "
                + $"Captain's Share {state.Resources.CaptainsShare}");
        }
    }

    private int? ReadSelection(int optionCount)
    {
        while (true)
        {
            output.Write("Choose an option, or q to quit: ");
            var command = input.ReadLine();
            if (string.Equals(command, "q", StringComparison.OrdinalIgnoreCase))
            {
                return null;
            }

            if (int.TryParse(command, out var selection)
                && selection >= 1
                && selection <= optionCount)
            {
                return selection;
            }

            output.WriteLine("Invalid choice; enter one of the displayed numbers.");
        }
    }
}
```

- [ ] **Step 3: Add the composition root and content validation mode**

Replace `src/TheCaptainsShare.Cli/Program.cs`:

```csharp
using TheCaptainsShare.Cli;
using TheCaptainsShare.Infrastructure.Content;

var contentDirectory = Path.Combine(AppContext.BaseDirectory, "content", "events");
var loader = new JsonContentLoader();
var catalog = loader.LoadVoyageEvents(contentDirectory);

if (args.Contains("--validate-content", StringComparer.Ordinal))
{
    Console.WriteLine($"Validated {catalog.Events.Count} voyage events.");
    return;
}

var seed = ReadSeed(args);
new GameConsole(catalog, Console.In, Console.Out).Run(seed);

static ulong ReadSeed(string[] arguments)
{
    var seedIndex = Array.IndexOf(arguments, "--seed");
    if (seedIndex >= 0
        && seedIndex + 1 < arguments.Length
        && ulong.TryParse(arguments[seedIndex + 1], out var seed))
    {
        return seed;
    }

    return (ulong)DateTimeOffset.UtcNow.ToUnixTimeSeconds();
}
```

- [ ] **Step 4: Build and validate authored content**

Run:

```bash
dotnet run --project src/TheCaptainsShare.Cli -- --validate-content
```

Expected: `Validated 3 voyage events.`

- [ ] **Step 5: Play two watches with a fixed seed**

Run:

```bash
dotnet run --project src/TheCaptainsShare.Cli -- --seed 1716
```

Expected: a voyage event appears, a numbered option changes resources, and `q` exits cleanly.

- [ ] **Step 6: Verify fixed-seed reproducibility manually**

Run the previous command twice and make the same choices.

Expected: event order and resulting resource values match exactly.

- [ ] **Step 7: Commit the playable CLI**

```bash
git add src/TheCaptainsShare.Cli
git commit -m "feat: add playable headless watch loop"
```

## Task 8: Add Cross-Platform Continuous Integration

**Files:**
- Create: `.github/workflows/ci.yml`

**Interfaces:**
- Consumes: the solution and CLI validation command.
- Produces: Windows and macOS build, test, and content-validation checks.

- [ ] **Step 1: Add the CI workflow**

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    strategy:
      matrix:
        os: [macos-14, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: 10.0.x
      - run: dotnet restore TheCaptainsShare.sln
      - run: dotnet build TheCaptainsShare.sln --no-restore --configuration Release
      - run: dotnet test TheCaptainsShare.sln --no-build --configuration Release
      - run: dotnet run --project src/TheCaptainsShare.Cli --configuration Release --no-build -- --validate-content
```

- [ ] **Step 2: Run the same release checks locally**

Run:

```bash
dotnet restore TheCaptainsShare.sln
dotnet build TheCaptainsShare.sln --no-restore --configuration Release
dotnet test TheCaptainsShare.sln --no-build --configuration Release
dotnet run --project src/TheCaptainsShare.Cli --configuration Release --no-build -- --validate-content
```

Expected: build succeeds, all tests pass, and three events validate.

- [ ] **Step 3: Commit CI**

```bash
git add .github/workflows/ci.yml
git commit -m "ci: verify core on macos and windows"
```

## Task 9: Final Verification and Documentation Handoff

**Files:**
- Modify: `README.md`

**Interfaces:**
- Consumes: all deliverables in this plan.
- Produces: reproducible setup and play commands for the next contributor.

- [ ] **Step 1: Replace README with verified setup instructions**

Use this content while retaining the repository title:

````markdown
# The Captain's Share

A game-first, AI-optional pirate roguelite set during the Golden Age of Piracy.

## Requirements

- Godot 4.7 .NET
- .NET 10 SDK

## Verify

```bash
dotnet test TheCaptainsShare.sln
dotnet run --project src/TheCaptainsShare.Cli -- --validate-content
```

## Play the headless prototype

```bash
dotnet run --project src/TheCaptainsShare.Cli -- --seed 1716
```

The same seed and choices produce the same event sequence and state.
````

- [ ] **Step 2: Run the complete verification suite**

Run:

```bash
dotnet format TheCaptainsShare.sln --verify-no-changes
dotnet build TheCaptainsShare.sln --configuration Release
dotnet test TheCaptainsShare.sln --configuration Release
dotnet run --project src/TheCaptainsShare.Cli --configuration Release -- --validate-content
git status --short
```

Expected: formatting, build, and tests succeed; three events validate; only the intended README change is uncommitted.

- [ ] **Step 3: Commit the verified foundation**

```bash
git add README.md
git commit -m "docs: document headless prototype workflow"
```

- [ ] **Step 4: Confirm final repository state**

Run:

```bash
git status --short --branch
git log --oneline -8
```

Expected: clean working tree with the foundation commits visible. Do not push unless the user explicitly requests it.

## Out of Scope and Follow-Up Plans

Create separate implementation plans, in this order, after this plan passes review:

1. Card-based naval combat vertical slice.
2. Crew utility agents, legitimacy pillars, grievances, and mutiny escalation.
3. Save snapshots, schema versioning, and deterministic replay fixtures.
4. Godot 2D presentation shell with placeholder art.
5. Captain's Share economy, route map, and `Settle Accounts` ending.
6. Optional template/API/local narration providers.
7. Pixel-art production pipeline, accessibility, audio, and platform packaging.
