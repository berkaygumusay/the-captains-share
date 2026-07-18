# M0 Week 3 Articles System Contract Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close only M0 Track A item 5 by defining and verifying the Articles category, adoption, conflict/replacement, cooldown, enforcement, violation-evidence, and immutable consumer-projection contracts.

**Architecture:** Week 3 remains a headless design/data package. One authoritative five-category `ArticleSet` compiles deterministically into separate immutable economy and formal-vote projections while leaving every Week 1/2 fixture and verifier semantic unchanged. Markdown owns normative rules, JSON carries a closed ten-definition catalog and twelve fixture files containing exactly fourteen cases and twenty-two submitted inputs, and a Python-standard-library verifier recomputes ballots, complete-set conflicts, replacements, cooldowns, violation facts, and snapshot leases.

**Tech Stack:** Markdown, CSV, JSON, Python 3 standard library (`copy`, `json`, `pathlib`, `unittest`), `jq`, Git. No external Python package, C# solution, Godot project, UI, art, audio, Steam integration, network dependency, runtime AI, production content compiler, save/replay hash, or backend implementation.

## Global Constraints

- Exactly five categories exist in canonical order: `prize_and_common_stock`, `welfare_and_compensation`, `offices_and_votes`, `command_and_ship`, `conduct_and_discipline`.
- After bootstrap, exactly one immutable Article instance occupies each category. Repeal-to-empty and multiple active instances in a category reject.
- The catalog contains exactly ten prototype definitions, two per category. They are test evidence, not the 1.0 floor of 20 or target of 27 Articles.
- Definition, instance, Article-set revision, snapshot, transaction, vote, ballot, fact, and term-source IDs are distinct, stable, and opaque.
- There is no last-write-wins, load-order, textual-specificity, or priority winner. The complete prospective five-Article set validates or rejects atomically.
- The complete 10×10 conflict matrix is symmetric, uses `self` on its diagonal, and classifies every off-diagonal pair as `compatible` or `incompatible`.
- Each typed hook has one owning category and one active writer. No arbitrary JSON paths, expressions, scripts, or direct consumer-state mutation exist.
- Enforcement is exactly `hard_guard` or `breachable`. A hard-guard rejection changes no state, Article revision, Watch, pending work, event sequence, consumer state, or RNG.
- A breach requires a named authored violation action and emits one occurrence-specific `ArticleViolationRecorded` fact with an authored visibility rule. It never directly creates a grievance, schedules a challenge, resolves a vote, rewrites a snapshot, or sets a loss. Receipts and player exposure derive separately.
- Product invariants, ledger conservation/stage order, locked snapshots, electorate conservation, combat-danger deferral, combat queue/outcome order, and two-loss rules are always hard guards.
- Founding bootstrap atomically installs the five baseline Articles without a contingent vote, so bootstrap cannot soft-lock. Optional origin alternatives and every later Article change use the separate deterministic yes/no vote; that vote never calls the captaincy challenge resolver, consumes a margin/RNG stream, or emits `deposed_by_vote`.
- Every eligible ballot is `yes` or `no`; no abstention. Default passage requires `yes_weight > no_weight`; tie fails. A governance Article may be stricter, never weaker.
- Article electorate input reuses Week 2's disjoint named/cohort membership proof. There is exactly one ballot per eligible named voter and one aggregate ballot per eligible cohort; cohort weight is recomputed from its listed eligible members. No voter appears both named and in a cohort.
- The pre-proposal governance projection supplies electorate and threshold. A proposed governance Article never uses its own threshold to enact itself.
- Proposal phases are `eligible`, `drafted`, `debated`, `ballot_ready`, `passed`, `failed`, `withdrawn`; transitions are closed in rules JSON.
- `adoption` fills the baseline, `amendment` selects a complete same-lineage successor, and `replacement` selects a complete different-lineage definition. No partial patch exists.
- A resolved Article ballot, passed or failed, starts a three-completed-Watch category cooldown and creates exactly one new `ArticleSetRevisionV1`/`revision_id`. A failed valid ballot leaves the five Article instances unchanged but advances revision once because cooldown and `last_resolved_port_call_id` are authoritative revision state. A vote resolved at Watch 6 rejects at Watch 8 and is eligible at Watch 9. Invalid/rejected input never advances revision or starts cooldown.
- At most one Article ballot resolves per port call. An unresolved proposal or challenge at `challenge_pending`, `active`, `deferred_for_combat`, or `electorate_locked` blocks a new Article ballot.
- Sea events may unlock/schedule proposals, but debate/vote resolves only at origin bootstrap or port `CrewPolitics`; it cannot be a nested second Watch outcome.
- Ledger terms lock at prize-secure/open-account through division. Formal-vote terms lock on challenge activation through deferral/resume and resolution.
- Week 3 adds `ArticleSetSnapshotV1` and pure adapters; it does not add keys to, rename, merge, or reinterpret either Week 2 Article snapshot.
- The canonical Article-set snapshot, economy projection, and politics projection have separate opaque IDs in separate namespaces. Week 3 stores their explicit binding; it never assigns one ID to different structural content.
- Economy projection returns exactly `snapshot_id`, `source_article_id`, `reserve_rule`, ordered `claimants`, `vote_override`; `vote_override` is always null in Week 3.
- Politics projection returns exactly `id`, `electorate_rule`, `majority_rule`. Roster membership derives at the existing pre-lock boundary and is not Article content.
- Existing Week 2 `source_article_id` remains opaque compatibility provenance. Do not modify any Week 1/2 JSON fixture/rule or `tools/verify_m0_week2.py`.
- No hash/canonical-JSON algorithm is selected; structural equality, stable ordering, and opaque IDs remain authoritative until Track B.
- Only `sunk_in_combat` and `deposed_by_vote` end a run. Every Article fixture has `run_loss:false` and `loss_reason:null`.
- JSON booleans never count as integers. Weights are `1..64`, electorate `1..256`, share units `0..256`, basis points `0..10000`, severity `1..5`, and Watch/revision are nonnegative signed-64 values; overflow rejects before comparison.
- Malformed input returns sorted `[CODE] fixture=<id> transaction=<id> detail` diagnostics without traceback.
- Historical copy says “this company’s Articles,” not a universal Pirate Code. Categories are a game taxonomy and all M0 numeric values are fictional/tunable composites.
- Historical/sensitivity rules prohibit presenting pirate voting as modern democracy, ignoring coercion/violence or the Atlantic colonial/slave economy, using race/nationality/gender/enslavement as optimization traits, or presenting punishment as spectacle/reward.
- Week 3 closes only Track A item 5. M0, Track A 6–7, Tracks B–D, M1, backend, Godot, production Articles, balance, accessibility, usability, and human evidence remain incomplete.

## Public Interfaces

`tools/verify_m0_week3.py` must expose:

```python
def load_json(path: Path) -> tuple[object | None, list[str]]: ...
def verify_article_rules(path: Path) -> list[str]: ...
def verify_article_catalog(path: Path, rules: dict) -> list[str]: ...
def verify_conflict_matrix(path: Path, rules: dict, definitions: dict[str, dict]) -> list[str]: ...
def resolve_article_set(article_set: dict, definitions: dict[str, dict], matrix: dict) -> tuple[dict | None, list[str]]: ...
def resolve_article_transaction(fixture: dict, rules: dict, definitions: dict[str, dict], matrix: dict) -> tuple[dict | None, list[dict], list[str]]: ...
def project_economy_terms(snapshot: dict, context: dict) -> tuple[dict | None, list[str]]: ...
def project_formal_vote_terms(snapshot: dict, context: dict) -> tuple[dict | None, list[str]]: ...
def verify_article_fixture(path: Path, rules: dict, definitions: dict[str, dict], matrix: dict) -> list[str]: ...
def verify_repository(root: Path) -> list[str]: ...
```

All functions are pure over inputs and return fresh dictionaries. A single projection call validates only call-local IDs, roles, sources, and explicit bindings. Cross-call same-ID/different-content or same-ID/different-snapshot reuse is enforced by `verify_article_fixture` and `verify_repository`, which own a deterministic namespace-binding registry while replaying ordered cases; pure two-argument adapters retain no hidden history. CLI discovers only `prototypes/articles/fixtures/*.json`, sorts paths lexically, and exits 0 only when rules, catalog, matrix, twelve fixtures, Week 2 regression verification, and repository integration pass.

## Locked Schemas

`ArticleDefinitionV1` root:

```json
{
  "schema_version": 1,
  "id": "article.prize.equal_hands.v1",
  "definition_version": 1,
  "lineage_id": "article.lineage.prize_shares",
  "category": "prize_and_common_stock",
  "historical_posture": "fictional_composite",
  "capabilities_provided": [],
  "capabilities_required": [],
  "hooks": []
}
```

`historical_posture` is `sourced_detail`, `fictional_composite`, or `game_abstraction`. Hooks are a closed tagged union owned by category.

`ArticleSetRevisionV1` root:

```json
{
  "schema_version": 1,
  "article_set_id": "article_set.player_company",
  "revision": 3,
  "revision_id": "article_set_revision.player_company.003",
  "instances": [],
  "category_cooldowns": {
    "prize_and_common_stock": 9,
    "welfare_and_compensation": null,
    "offices_and_votes": null,
    "command_and_ship": null,
    "conduct_and_discipline": null
  },
  "last_resolved_port_call_id": "port_call.nassau.002"
}
```

`instances` contains five entries in category order. Each entry has `article_instance_id`, `article_definition_id`, `definition_version`, `category`, `adopted_watch`, and `adoption_transaction_id`. A cooldown value is the first eligible Watch.

`ArticleSetSnapshotV1` root:

```json
{
  "schema_version": 1,
  "snapshot_id": "article_snapshot.player_company.003",
  "article_set_id": "article_set.player_company",
  "article_set_revision": 3,
  "article_set_revision_id": "article_set_revision.player_company.003",
  "captured_watch": 6,
  "source_transaction_id": "article_transaction.replace.003",
  "ordered_article_instance_ids": [],
  "resolved_hooks": [],
  "term_sources": []
}
```

Every projected semantic term has exactly one source Article instance. Consumer projections never independently author same-ID/different-content values.

`resolved_hooks` is an ordered array of exact `ResolvedHookV1` records: `article_instance_id`, `article_definition_id`, `category`, `hook_kind`, nonnegative `hook_index`, and complete typed `payload`. Order is category order, instance ID, hook index. `term_sources` is an ordered array of exact `TermSourceV1` records, each with opaque `term_source_id`, `semantic_term_id`, `article_instance_id`, `article_definition_id`, and nonnegative `hook_index`, sorted by `semantic_term_id` Unicode code-point order. `term_source_id` values are unique, stable authored identities and are never parsed or derived by adapters. Required semantic term IDs cover reserve, claimant-role table, injury eligibility/schedule, adoption electorate/threshold, challenge electorate/majority, command authority, and discipline enforcement. Missing, duplicate-ID, duplicate-term, foreign, or unordered array records reject; JSON object-member order is never semantic.

`EconomyProjectionContextV1` carries distinct authored opaque `legacy_snapshot_id` and `legacy_source_article_id`, boundary occurrence ID, `ledger_account_id`, captured Watch, and `claimant_roster`. `claimant_roster` is an ordered array sorted by `claimant_id` Unicode code-point order; every exact record has `claimant_id`, `destination_account_id`, and `role`, where role is `ordinary|captain|quartermaster|other_officer`. Claimant IDs are nonempty opaque strings and unique. `destination_account_id` is exactly `crew.distributed_shares` or `captain.personal_share`; destinations intentionally repeat because Week 2 aggregates several claimant allocations into the same locked account. Captain role must target `captain.personal_share`; every other role must target `crew.distributed_shares`. Roles must have one authored units entry in the active prize hook, and Boolean/numeric inference is forbidden. The adapter copies claimant/account IDs and looks up share units only from the role table; it never invents roster membership, roles, destinations, or IDs.

`FormalVoteProjectionContextV1` carries authored opaque `legacy_projection_id`, boundary occurrence ID, `challenge_id`, and captured Watch. Adapters copy—not allocate or parse—these IDs and bind all of them explicitly to one Article-set snapshot. Per-term Article provenance remains only in `term_sources`; legacy `source_article_id` must never be resolved as a definition/instance/projection ID. Reusing one opaque ID across legacy identity roles in one call rejects. Binding one projection ID to two Article snapshots or two structural payloads rejects at ordered fixture/repository replay through the namespace-binding registry.

## Locked Prototype Catalog

| Definition ID | Category | Prototype rule `[T]` |
|---|---|---|
| `article.prize.equal_hands.v1` | prize/common stock | reserve 1000 basis points; role units ordinary 2, captain 4, quartermaster 4, other officer 3 |
| `article.prize.deep_chest.v1` | prize/common stock | reserve 2500 basis points; role units ordinary 2, captain 3, quartermaster 3, other officer 3 |
| `article.welfare.fixed_claims.v1` | welfare/compensation | treatment/incapacitation/permanent-loss eligibility/schedule 5/15/30; catalog-only M0 terms |
| `article.welfare.generous_claims.v1` | welfare/compensation | treatment/incapacitation/permanent-loss eligibility/schedule 8/20/40; catalog-only M0 terms |
| `article.governance.whole_company.v1` | offices/votes | eligible named+cohort electorate; Article strict yes; challenge strict challenger; no adoption margin |
| `article.governance.entrenched.v1` | offices/votes | same electorate; adoption passes iff `yes*3 >= eligible*2`; challenge strict challenger |
| `article.command.captains_danger.v1` | command/ship | captain has sole immediate-danger and ordinary attack/pursuit authority |
| `article.command.council_before_action.v1` | command/ship | captain keeps immediate danger; outside danger attack/pursuit/flagship change needs one eligible officer concurrence |
| `article.discipline.no_concealed_prize.v1` | conduct/discipline | concealment breach emits severity-3 public violation with typed restitution demand; Week 3 creates no obligation |
| `article.discipline.measured_punishment.v1` | conduct/discipline | irreversible punishment without quartermaster concurrence is a hard guard |

Baseline uses `equal_hands`, `fixed_claims`, `whole_company`, `captains_danger`, and `no_concealed_prize`. All ten have `historical_posture:fictional_composite`.

All ten locked definitions use empty `capabilities_provided` and `capabilities_required` arrays in M0. Capability validation remains closed and mutation-tested for later content. `council_before_action` checks eligible-officer availability as explicit runtime hook context; absence never selects a substitute by file order.

Prize definitions share lineage `article.lineage.prize_distribution`; welfare definitions share `article.lineage.welfare_claims`; governance definitions share `article.lineage.company_governance`. The two command definitions use distinct lineages `article.lineage.captain_command` and `article.lineage.council_command`; the two discipline definitions use `article.lineage.prize_honesty` and `article.lineage.measured_discipline`. Definition IDs are unique; lineage IDs intentionally repeat only inside one category. Same-lineage successor pairs are closed and directional in the catalog.

Welfare amounts are validated catalog terms only in Week 3. They do not create or project Week 2 obligations. Ledger obligation priority and compensation-before-reserve order remain unconditional system authority; a welfare hook attempting to write either rejects as foreign.

The one locked cross-category prototype incompatibility is `article.governance.entrenched.v1` × `article.command.captains_danger.v1`: an entrenched company-consent constitution cannot coexist with ordinary peacetime attack/pursuit authority held solely by the captain. Both matrix directions are `incompatible`; neither definition wins. All other cross-category pairs compose unless a declared capability is absent.

Locked adoption ballot inputs:

| Fixture | Ballot subjects `(weight:choice)` | Result |
|---|---|---|
| 001 | Mercer `1:Y`, Baptiste `1:Y`, Shaw `1:N`, deckhands cohort `5:Y`, specialists cohort `2:N` | eligible 10; yes 7/no 3; pass |
| 002 | Mercer `1:Y`, Baptiste `1:N`, Shaw `1:N`, deckhands cohort `6:Y`, specialists cohort `3:N` | eligible 12; yes 7/no 5; pass |
| 003 | Mercer `1:Y`, Baptiste `1:Y`, Shaw `1:N`, deckhands cohort `3:Y`, specialists cohort `4:N` | optional origin welfare amendment; eligible 10; yes 5/no 5; baseline stays complete |
| 004 | Mercer appears both named and inside deckhands; one dead named member submits a ballot | reject before tally |
| 007 | named/cohort proof totals 12 with yes weight 8 and no weight 4 | pass |

Every cohort record lists its unique eligible member IDs; the validator derives the displayed aggregate weight and rejects fixture-authored weight drift.

## File Map

| Path | Responsibility |
|---|---|
| `docs/superpowers/plans/2026-07-16-m0-week-3-articles.md` | Authoritative task sequence, locked values, interfaces, and gates |
| `docs/design/articles-contract.md` | Normative categories, identity, lifecycle, adoption, conflict, enforcement, projections, and sensitivity |
| `docs/research/research-register.csv` | Article-specific evidence and clearly separated game inference |
| `prototypes/articles/article-rules.json` | Closed vocabularies, bounds, thresholds, cooldown, hooks, projections, diagnostic order |
| `prototypes/articles/article-definitions.json` | Exact ten prototype definitions |
| `prototypes/articles/conflict-matrix.json` | Complete symmetric 10×10 classification and capability constraints |
| `prototypes/articles/fixtures/*.json` | Twelve fixture files with exactly fourteen cases and twenty-two ordered submitted inputs |
| `tools/verify_m0_week3.py` | Dependency-free Week 3 verifier/CLI |
| `tests/test_verify_m0_week3.py` | Rules, catalog, fixtures, mutation, integration, audit, bookkeeping, scope tests |
| `tests/test_verify_m0_week2.py` | Historical Week 2 gate assertions made milestone-local, with semantics otherwise unchanged |
| `docs/design/game-flow-spec.md` | Compact link and current status |
| `docs/design/economy-ledger-contract.md` | Additive adapter clarification; locked five-key shape unchanged |
| `docs/design/crew-politics-contract.md` | Additive governance lease and violation-normalization clarification |
| `docs/playtests/m0-week-3-articles-audit.md` | Independent manual audit of eight cases |
| `docs/production/m0-week-3-scorecard.md` | Exact evidence, approvals, claims, remaining work |
| `docs/production/decision-log.csv` | Week 3 decisions |
| `docs/production/dependency-register.csv` | `M0W3-01..06` chain |
| `docs/production/game-development-master-plan.md` | Track A item 5 closure and next package |

Explicitly unchanged: `tools/verify_m0_week2.py`, every Week 1/2 JSON fixture/rule, all combat artifacts, `docs/production/scope-register.csv`, and every backend/Godot/UI/art/audio/Steam/LLM/network path.

The exact changed-path allowlist is the plan path plus every File Map path and these twelve literal fixture paths: `001_starting_slate_exact_threshold_passes.json`, `002_amendment_strict_majority_passes.json`, `003_tied_vote_rejected_without_mutation.json`, `004_ineligible_duplicate_ballot_rejected.json`, `005_compatible_articles_coexist.json`, `006_conflicting_resulting_set_rejected_atomically.json`, `007_same_category_replacement_succeeds.json`, `008_amendment_cooldown_boundary.json`, `009_economy_terms_projection.json`, `010_politics_terms_projection.json`, `011_visible_violation_emits_evidence.json`, and `012_locked_snapshot_survives_later_amendment.json`, all under `prototypes/articles/fixtures/`. Repository tests compute `changed_paths - allowed_paths` and reject any nonempty result; a forbidden-directory scan is not a substitute.

Every fixture file root has exactly `schema_version`, `rules_version`, `id`, `purpose`, and `cases`. `cases` is a nonempty ordered array. Every case has exactly `id`, `before`, `submitted_inputs`, `expected_events`, `expected_after`, `expected_projections`, `run_loss`, and `loss_reason`; `submitted_inputs` is a nonempty ordered array applied sequentially. Every submitted input has exactly `id`, `command`, `payload`, `expected_acceptance`, `expected_diagnostics`, and `expected_event_ids`. `expected_acceptance` is a JSON Boolean. An accepted input has an empty diagnostic array; a rejected input has a nonempty already-sorted diagnostic array and an empty event-ID array, and leaves state, revision, Watch, pending work, RNG, and the case event sequence unchanged. `expected_event_ids` partitions the full `expected_events` records by input: IDs are unique, ordered, non-foreign, and their input-order concatenation equals the case event-ID order exactly. A resolved but losing Article ballot is an accepted command that emits its authored failure event; it is not an input rejection.

The repository contains exactly twelve files, fourteen unique case IDs, and twenty-two unique submitted-input IDs: eighteen accepted and four rejected. The four rejected commands are fixture 004's invalid electorate, fixture 006's incompatible prospective set, fixture 008's Watch-8 cooldown attempt, and fixture 012's active-challenge amendment attempt. Files 001 and 012 contain two cases each; file 008 contains one case with two inputs; files 002–007 and 009–011 contain one case each. File 012's ledger case contains four inputs (`open_account_a`, `pass_prize_amendment`, `open_account_b`, `divide_account_a`); its formal-vote case contains five (`activate_challenge`, `reject_amendment_attempt`, `defer_for_combat`, `resume_challenge`, `lock_and_resolve`). All other cases contain one input.

## Commit Isolation and Corrective-Commit Protocol

- Before Task 1, commit this pre-flight plan correction alone: stage only `docs/superpowers/plans/2026-07-16-m0-week-3-articles.md`, require that exact cached-path manifest, and commit `docs: harden M0 week three execution plan`. Task 1 begins only after that commit leaves the worktree/index clean.
- Every task starts from a clean index/worktree and records its base SHA before dispatch. Each task stages only the literal files named by its commit step; recursive directory staging is forbidden.
- Before every task commit, sort `git diff --cached --name-only` and compare it byte-for-byte with that task's literal staged-path manifest. Any missing, extra, or previously owned path aborts the commit.
- Review fixes discovered before a task's first commit remain in that task and are included only after re-review. A fix discovered after a task commit is a dedicated `fix:` corrective commit containing only literal affected source/test paths plus covering-test evidence; never amend, squash, or mix it into a later task's semantic commit.
- A Task 5 audit `REJECT` first produces dedicated source corrective commit(s), reruns the affected focused/full gates, then uses a fresh no-oral auditor. The eventual Task 5 commit contains only the audit artifact and its gate tests.
- Task 6 production/whole-branch findings that touch Tasks 1–5 produce dedicated corrective commit(s) before or after the closure-record commit as appropriate, with literal staging and covering tests. After every correction, rerun the complete Week 3 gate and obtain unconditional re-review.
- SDD reports and the ignored progress ledger are never staged. No task advances while its index is nonempty or Critical/Important review findings remain.

---

### Task 1: Contract, Research Authority, Rules Vocabulary, and Validator Core

**Files:**
- Create: `docs/design/articles-contract.md`
- Create: `prototypes/articles/article-rules.json`
- Create: `tools/verify_m0_week3.py`
- Create: `tests/test_verify_m0_week3.py`
- Modify: `docs/research/research-register.csv`

**Interfaces:**
- Consumes: product boundaries, flow Article list, and closed Week 2 projection shapes.
- Produces: `load_json`, `verify_article_rules`, stable diagnostics, source posture, and vocabularies used by Tasks 2–6.

- [ ] **Step 1: Write failing rules/malformed-input tests**

Create `ArticleRulesValidationTests`. Reject unknown/missing category, missing lifecycle transition, arbitrary hook path, foreign-category hook, unknown enforcement, Boolean integer, bounds violation, duplicate ID, missing projection schema, non-null `vote_override`, and wrong container type. Require one minimal closed rules object to pass. Assert exact prefixes including `[ARTICLE_CATEGORY_INVALID]`, `[ARTICLE_HOOK_INVALID]`, `[ARTICLE_ENFORCEMENT_INVALID]`, `[ARTICLE_INTEGER_INVALID]`, and `[ARTICLE_RULES_VERSION_MISMATCH]`.

- [ ] **Step 2: Run RED**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleRulesValidationTests -v
```

Expected: import failure because `tools/verify_m0_week3.py` does not exist.

- [ ] **Step 3: Write `articles-contract.md`**

Specify every Global Constraint, category ownership/exclusion, identities, category order, bootstrap completeness, lifecycle/surfaces, yes/no electorate and thresholds, pass/fail atomicity, cooldown, complete-set validation, matrix/capabilities, enforcement, violation fact fields, snapshot lease boundaries, structural equality, historical posture, explanation provenance, and rejection precedence. Rejected input changes no state/revision/Watch/pending/event/RNG.

- [ ] **Step 4: Add exact Article-specific research records**

Append these rows using the existing register header; commas inside fields remain CSV-quoted. They stay `planned` with blank `decision_id` until Task 6 accepts `DEC-HISTORY-001`:

| research_id | question | source_url | source_type | published_or_updated | accessed_at | finding | product_implication | owner | reviewer | status | decision_id |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `RES-HISTORY-002` | What subjects appear in near-contemporary reported pirate Articles? | `https://www.loc.gov/resource/rbc0001.2019gen31667/` | near-contemporary printed compilation | 1725 | 2026-07-16 | Reported company Articles include shares, conduct, discipline, and compensation, but the compilation's authorship and narrative reliability are disputed. | Use only as caveated inspiration; never treat one reported code or exact number as universal fact. | Game Director | Producer | planned | `""` |
| `RES-HISTORY-003` | What source caution and Atlantic setting apply to Golden Age piracy? | `https://www.rmg.co.uk/stories/maritime-history/pirates-history-golden-age-piracy` | official museum article | not_stated | 2026-07-16 | The era sits in Atlantic colonial trade, while contemporary reporting and later retellings exaggerated pirate stories. | Keep colonial violence visible and label five categories as a modern game taxonomy. | Game Director | Producer | planned | `""` |
| `RES-HISTORY-004` | How have scholars interpreted pirate shares, discipline, compensation, and self-enforcement? | `https://www.law.nyu.edu/sites/default/files/ECM_PRO_062706.pdf` | scholarly law/economics article | 2009 | 2026-07-16 | The analysis connects reported Articles to flat shares, compensation, discipline, voting, and self-enforcing organization. | Use the institutional tensions, not the paper's interpretation, as mechanical authority; prototype values remain tunable fiction. | Systems/Combat Designer | Game Director | planned | `""` |

In the actual CSV, `""` above is serialized as a zero-character final field after the last comma, not the two quote characters.

- [ ] **Step 5: Create closed `article-rules.json`**

Use versions 1; exact category order; lifecycle/transitions; surfaces `origin|port_crew_politics`; change kinds; stances; yes/no ballots; `strict_yes|two_thirds_yes`; cooldown 3; blocker stages; bounds; hook ownership; enforcement modes; event/fact shapes; exact projection schemas; diagnostic precedence; five occupied categories; exact ten definitions; complete matrix; `vote_override:null`; no RNG.

- [ ] **Step 6: Implement minimal verifier/CLI shell**

Implement strict key/type validation with `type(value) is int`, sorted diagnostics, and no tracebacks. Optional CLI repository root reports missing later artifacts as diagnostics rather than crashing.

- [ ] **Step 7: Run GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleRulesValidationTests -v
python3 -m json.tool prototypes/articles/article-rules.json >/dev/null
python3 -m py_compile tools/verify_m0_week3.py tests/test_verify_m0_week3.py
git diff --check
```

Expected: tests pass, JSON parses, Python compiles, whitespace clean.

- [ ] **Step 8: Independent review and commit**

Fresh Technical Director reviews closure, bounds, ordering, projection separation, rejection purity, diagnostics, and historical containment. Fix all Critical/Important findings and obtain unconditional re-review.

```bash
git add \
  docs/design/articles-contract.md \
  docs/research/research-register.csv \
  prototypes/articles/article-rules.json \
  tools/verify_m0_week3.py tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task1-staged.txt
diff -u <(printf '%s\n' \
  docs/design/articles-contract.md \
  docs/research/research-register.csv \
  prototypes/articles/article-rules.json \
  tests/test_verify_m0_week3.py tools/verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task1-staged.txt
git commit -m "feat: define M0 Articles contract"
```

### Task 2: Prototype Catalog, Conflict Matrix, and Four Adoption Fixtures

**Files:**
- Create: `prototypes/articles/article-definitions.json`
- Create: `prototypes/articles/conflict-matrix.json`
- Create: `prototypes/articles/fixtures/001_starting_slate_exact_threshold_passes.json`
- Create: `prototypes/articles/fixtures/002_amendment_strict_majority_passes.json`
- Create: `prototypes/articles/fixtures/003_tied_vote_rejected_without_mutation.json`
- Create: `prototypes/articles/fixtures/004_ineligible_duplicate_ballot_rejected.json`
- Modify: `tools/verify_m0_week3.py`
- Modify: `tests/test_verify_m0_week3.py`

**Interfaces:**
- Consumes: Task 1 category/hook/identity/vote vocabularies.
- Produces: `verify_article_catalog`, `verify_conflict_matrix`, `resolve_article_set`, exact ten definitions, complete matrix, and four adoption transactions.

- [ ] **Step 1: Add failing catalog/matrix tests**

Create `ArticleCatalogValidationTests`. Require ten locked unique definition IDs, two per category, exact schema keys, lineages confined to one category, closed directional same-lineage successor pairs, owned hooks, known capabilities, one provider per singleton hook in every valid set, complete symmetric 10×10 matrix, `self` diagonal, and order-independent pair classification. Mutate a missing cell, asymmetric direction, cross-category lineage reuse, undeclared successor, foreign hook (including welfare writing ledger priority), duplicate provider, and unsatisfied capability.

- [ ] **Step 2: Add failing adoption fixture tests**

Create `ArticleAdoptionFixtureTests`. Lock exact fixtures 001–004. Recompute electorate/weights from accepted pre-vote roster, reject overlap/ineligible/duplicate membership before tally, derive yes/no totals and threshold from the pre-proposal governance Article, and compare full events/after state rather than fixture summaries. Add temporary valid cases proving `two_thirds_yes` passes exactly at 8/12 (`8*3 == 12*2`) and fails at 7/12.

- [ ] **Step 3: Run RED**

```bash
python3 -m unittest \
  tests.test_verify_m0_week3.ArticleCatalogValidationTests \
  tests.test_verify_m0_week3.ArticleAdoptionFixtureTests -v
```

Expected: missing catalog/matrix/fixture/function failures.

- [ ] **Step 4: Author the locked ten definitions**

Use the Locked Prototype Catalog verbatim. Hooks are typed, never expressions. Baseline and alternatives are explicit. Capabilities use semantic IDs such as `eligible_officer_concurrence`, never flavor IDs. Arrays are canonical and all definitions use version 1 plus fictional-composite posture.

- [ ] **Step 5: Author the complete conflict matrix**

Rows/columns use canonical definition-ID order. Same-category distinct definitions are incompatible. Cross-category cells are compatible unless an explicit prototype constraint says otherwise; incompatibility is symmetric with no winner. Store capability requirements separately. Enumerate all 40 cross-category variant pairs in both input orders and require identical resolution/diagnostic.

- [ ] **Step 6: Implement catalog, matrix, and set resolution**

Validate definitions/versions, five-category uniqueness/completeness, complete-set conflicts, capabilities, hook ownership/collisions, and bounds before resolving hooks. `resolve_article_set` returns `None` plus diagnostics on failure, never a partial constitution.

- [ ] **Step 7: Author fixtures 001–004**

Author the locked root/`cases` schema and exact repository totals above. Every case has ordered `submitted_inputs` with per-command outcomes, events, projections, and canonical non-loss fields. Lock:

1. `001`: subcase A installs the baseline five non-contingently at origin (`revision 0→1`) with five `ArticleInstanceAdopted` events plus `ArticleSetFounded`; subcase B offers the optional same-lineage welfare amendment, eligible 10, yes 7/no 3, and passes without ever exposing an incomplete constitution.
2. `002`: same-lineage amendment `equal_hands→deep_chest` at port; eligible 12; yes 7/no 5; revision increments once; only prize category changes.
3. `003`: optional origin same-lineage welfare amendment `fixed_claims→generous_claims`; eligible 10; yes 5/no 5; valid failed vote; the five baseline instances remain unchanged, revision increments exactly once for the new cooldown/port-call state, and the vote fact is the only event.
4. `004`: one named/cohort overlap plus one ineligible ballot; reject `[ARTICLE_ADOPTION_ELECTORATE_INVALID]` before tally; no event or mutation.

- [ ] **Step 8: Implement adoption resolution**

Bootstrap validates and atomically installs all five baseline instances without ballots, emitting five ordered `ArticleInstanceAdopted` events and one `ArticleSetFounded`. For optional/later changes, validate version/ID/revision/surface/Watch/blockers, copy current set, apply proposed change, validate complete copy, derive electorate, validate exactly one named/cohort ballot per eligible electorate entry, apply the old threshold, then commit. Passed change events are `ArticleBallotResolved`, `ArticleInstanceAdopted`, `ArticleSetChanged`; a valid failed ballot emits only `ArticleBallotResolved` while advancing revision exactly once for cooldown/port-call state; invalid input emits none and advances nothing.

- [ ] **Step 9: Run GREEN**

```bash
python3 -m unittest \
  tests.test_verify_m0_week3.ArticleRulesValidationTests \
  tests.test_verify_m0_week3.ArticleCatalogValidationTests \
  tests.test_verify_m0_week3.ArticleAdoptionFixtureTests -v
```

Expected: focused tests pass and assert exactly four currently present fixtures. Do not run the strict default CLI before all twelve fixtures and repository artifacts exist.

- [ ] **Step 10: Independent review and commit**

Fresh QA manually recomputes four electorates/tallies, matrix completeness, authority derivation, and state-preserving rejections. Fix all Critical/Important findings and obtain unconditional re-review.

```bash
git add \
  prototypes/articles/article-definitions.json \
  prototypes/articles/conflict-matrix.json \
  prototypes/articles/fixtures/001_starting_slate_exact_threshold_passes.json \
  prototypes/articles/fixtures/002_amendment_strict_majority_passes.json \
  prototypes/articles/fixtures/003_tied_vote_rejected_without_mutation.json \
  prototypes/articles/fixtures/004_ineligible_duplicate_ballot_rejected.json \
  tools/verify_m0_week3.py tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task2-staged.txt
diff -u <(printf '%s\n' \
  prototypes/articles/article-definitions.json \
  prototypes/articles/conflict-matrix.json \
  prototypes/articles/fixtures/001_starting_slate_exact_threshold_passes.json \
  prototypes/articles/fixtures/002_amendment_strict_majority_passes.json \
  prototypes/articles/fixtures/003_tied_vote_rejected_without_mutation.json \
  prototypes/articles/fixtures/004_ineligible_duplicate_ballot_rejected.json \
  tests/test_verify_m0_week3.py tools/verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task2-staged.txt
git commit -m "test: add Article adoption fixtures"
```

### Task 3: Complete-Set Conflicts, Atomic Replacement, and Cooldown

**Files:**
- Create: `prototypes/articles/fixtures/005_compatible_articles_coexist.json`
- Create: `prototypes/articles/fixtures/006_conflicting_resulting_set_rejected_atomically.json`
- Create: `prototypes/articles/fixtures/007_same_category_replacement_succeeds.json`
- Create: `prototypes/articles/fixtures/008_amendment_cooldown_boundary.json`
- Modify: `tools/verify_m0_week3.py`
- Modify: `tests/test_verify_m0_week3.py`

**Interfaces:**
- Consumes: Task 2 set/transaction resolvers.
- Produces: full prospective-set validation, exact replacement, cooldown/port-call enforcement, and eight cumulative fixtures.

- [ ] **Step 1: Write failing conflict/cooldown tests**

Create `ArticleConflictFixtureTests`. Require compatible pairs to compose identically under permutations; any resulting-set conflict rejects all changes; replacement names the exact old instance; wrong/missing target rejects; one pass increments once; a second ballot in one port call rejects; passed and failed valid votes each advance revision once and start cooldown; Watch before expiry rejects and exact expiry succeeds; events/diagnostics are stable.

- [ ] **Step 2: Run RED**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleConflictFixtureTests -v
```

Expected: fixtures 005–008 or boundary behavior absent.

- [ ] **Step 3: Author fixtures 005–008**

5. `005`: baseline five compose; permuted input yields identical snapshot/hooks/sources.
6. `006`: replacing `whole_company` with `entrenched` while `captains_danger` remains active creates the locked cross-category incompatibility; reject `[ARTICLE_SET_CONFLICT]`; no removal/addition/event/revision/cooldown change.
7. `007`: replace `captains_danger` with different-lineage `council_before_action`; vote passes 8–4; other four instance IDs unchanged; revision increments once; first eligible Watch is `resolved_watch+3`.
8. `008`: the `before` state authoritatively records an already-resolved failed vote at Watch 6 and first eligible Watch 9; it is setup, not a submitted command in this fixture. The case contains exactly two ordered `submitted_inputs`: the otherwise-identical Watch-8 attempt rejects `[ARTICLE_ADOPTION_COOLDOWN]` without mutation, then the Watch-9 attempt passes and advances the revision once.

- [ ] **Step 4: Complete implementation**

Validate complete prospective content before electorate/tally. Enforce exact removal, category/lineage rules, one-ballot-per-port, first-eligible Watch, stable ordering, and atomic events/state. Invalid rejection never starts cooldown or advances revision; a resolved valid pass or fail does both exactly once.

- [ ] **Step 5: Add mutation/permutation coverage**

Permute fixture 005 definitions, matrix rows, roster, and ballots in memory; outputs remain canonical. Make fixture 006 matrix asymmetric and require `[ARTICLE_CONFLICT_MATRIX_INVALID]` before transaction resolution.

- [ ] **Step 6: Run GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleConflictFixtureTests -v
```

Expected: focused tests pass and assert exactly eight currently present fixtures. The strict default CLI remains intentionally red until Task 4/6 completes the twelve-fixture repository package.

- [ ] **Step 7: Independent review and commit**

Fresh Systems/Combat Designer reviews full-set semantics, no-winner conflicts, replacement atomicity, exact cooldown, one ballot/port, and order independence. Fix all Critical/Important findings and obtain unconditional re-review.

```bash
git add \
  prototypes/articles/fixtures/005_compatible_articles_coexist.json \
  prototypes/articles/fixtures/006_conflicting_resulting_set_rejected_atomically.json \
  prototypes/articles/fixtures/007_same_category_replacement_succeeds.json \
  prototypes/articles/fixtures/008_amendment_cooldown_boundary.json \
  tools/verify_m0_week3.py tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task3-staged.txt
diff -u <(printf '%s\n' \
  prototypes/articles/fixtures/005_compatible_articles_coexist.json \
  prototypes/articles/fixtures/006_conflicting_resulting_set_rejected_atomically.json \
  prototypes/articles/fixtures/007_same_category_replacement_succeeds.json \
  prototypes/articles/fixtures/008_amendment_cooldown_boundary.json \
  tests/test_verify_m0_week3.py tools/verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task3-staged.txt
git commit -m "test: cover Article conflicts and cooldowns"
```

### Task 4: Typed Hooks, Violation Evidence, and Immutable Week 2 Projections

**Files:**
- Create: `prototypes/articles/fixtures/009_economy_terms_projection.json`
- Create: `prototypes/articles/fixtures/010_politics_terms_projection.json`
- Create: `prototypes/articles/fixtures/011_visible_violation_emits_evidence.json`
- Create: `prototypes/articles/fixtures/012_locked_snapshot_survives_later_amendment.json`
- Modify: `tools/verify_m0_week3.py`
- Modify: `tests/test_verify_m0_week3.py`
- Modify: `tests/test_verify_m0_week2.py`
- Modify: `docs/design/game-flow-spec.md`
- Modify: `docs/design/economy-ledger-contract.md`
- Modify: `docs/design/crew-politics-contract.md`

**Interfaces:**
- Consumes: snapshot schemas, canonical resolver, and locked Week 2 consumer contracts.
- Produces: both projection functions, violation normalization, snapshot leases, and twelve cumulative fixtures.

- [ ] **Step 1: Write failing integration tests**

Create `ArticleIntegrationFixtureTests`. Require exact projection keys/types/order; distinct authored legacy IDs and boundary bindings; call-local rejection of cross-role ID reuse; fixture/repository-registry rejection of same-ID/different-snapshot binding and same-ID/different-content within each projection namespace; unique ordered hook/term-source IDs; roster-expanded economy claimants from the exact context roster; no claimant/voter inference; `vote_override:null`; challenge/electorate binding; no roster in Article terms; old structural equality after amendment; occurrence idempotency; public and private/`record_only` visibility with separately derived receipts/player exposure; no violation fact for permitted/hard-rejected action; breach creates no direct grievance/challenge/vote/loss; two-thirds exact/one-below behavior; council concurrence present/absent; measured-punishment hard rejection with unchanged state/revision/Watch/events/RNG; Week 2 remains green.

- [ ] **Step 2: Run RED**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleIntegrationFixtureTests -v
```

Expected: missing fixtures/projection functions.

- [ ] **Step 3: Implement pure projections**

Economy projection consumes canonical snapshot plus `EconomyProjectionContextV1`, copies distinct authored IDs into legacy `snapshot_id` and opaque `source_article_id`, validates the exact ordered claimant roster, maps each authored role through the active role-unit table into the ordered claimant output, and fixes null override. Politics consumes `FormalVoteProjectionContextV1`, copies `legacy_projection_id` into legacy `id`, and returns rule terms rather than members. Contexts bind both ID roles, boundary occurrence, account/challenge authority, and Watch to the Article-set snapshot. Adapters reject zero/multiple writers, missing sources/context, call-local cross-role ID reuse, malformed/duplicate/unknown-role claimant records, or overflow; they never allocate, parse, or infer IDs/roster data. Ordered fixture/repository replay owns the cross-call namespace-binding registry and rejects duplicate projection IDs with different content or snapshot binding.

- [ ] **Step 4: Implement versioned violation normalization**

Define `ArticleViolationOccurrenceV1` with `source_system:"articles"`, occurrence ID, definition/instance/revision IDs, hook, authored action, actor, subject, Watch, severity, visibility rule, witness/evidence IDs, causation, and typed `restitution_demand` or null. Define one closed field-by-field Week 3 normalization into `PoliticalFactInstanceV2` plus a Week 3 source catalog admitting `articles`; validate V2 receipts separately. This overlay belongs only to `verify_m0_week3.py`, does not mutate/claim compatibility with `politics-rules.json` V1, and never instantiates a grievance. `restitution_demand` is evidence-only in Week 3; no ledger obligation is created or referenced.

- [ ] **Step 5: Author fixtures 009–012**

9. `009`: baseline projects 10% reserve and roster-expanded units into exact economy shape; every term has one source; repeat is structurally equal.
10. `010`: baseline projects named+cohort rule plus strict challenger; separate pre-lock roster conserves electorate; adoption vote remains distinct yes/no.
11. `011`: concealed-prize breach emits exactly one public severity-3 V1 occurrence and V2 normalized receipt with typed restitution demand; fixture ends before grievance/obligation creation and is non-loss. Mutation tests cover private and `record_only` delivery.
12. `012` has two independent subcases. Ledger lease: account A locks revision 1, no challenge is active, prize amendment creates revision 2, account A retains revision 1 and new account B gets revision 2. Formal-vote lease: challenge locks revision 2; an amendment attempt rejects while active; defer/resume/electorate lock/resolution all retain the same revision-2 politics projection.

- [ ] **Step 6: Reconcile docs additively**

Make Articles contract authoritative. Flow spec links and summarizes without duplicating. Ledger says Week 3 compiles into but does not enlarge the five-key shape. Politics says governance locks at activation, roster derives at pre-lock, violations normalize as occurrences, and Article vote cannot depose. Do not alter Week 2 JSON semantics.

- [ ] **Step 7: Refactor stale Week 2 gate assertions**

Only methods `test_flow_and_master_plan_close_week_two_without_closing_later_work`, `test_dependency_register_closes_only_week_two_and_remains_acyclic`, and `test_placeholder_scan_is_clean` may change. The first becomes a dated Week 2 scorecard/decision assertion. The dependency test continues to require the exact Week 2 rows/edges/statuses but stops comparing later-milestone rows byte-for-byte to merge-base; Week 3 owns validation of its new rows and the complete acyclic graph. The placeholder test becomes artifact-local to the Week 2 merge/evidence set. Add an AST/source-segment guard comparing the execution branch's merge-base copy with the working copy and require every other Week 2 test method body to remain byte-identical. Preserve all fixture counts, rule locks, arithmetic, normalization, snapshots, politics, and losses.

- [ ] **Step 8: Run cross-version GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week3.ArticleIntegrationFixtureTests -v
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/verify_m0_week2.py
```

Expected: all available tests pass, integration tests assert the exact twelve-file/fourteen-case/twenty-two-input artifact set, and Week 2 still reports 10/5/5. Do not run the strict Week 3 CLI until Task 6 creates the audit, scorecard, and register closure.

- [ ] **Step 9: Independent reviews and commit**

Fresh Technical Director checks exact adapter shapes, sources, leases, and no Week 2 semantic change. Separate politics/economy reviewer checks evidence-only fixture 011 and non-retroactive fixture 012. Fix Critical/Important findings and obtain unconditional re-reviews.

```bash
git add \
  docs/design/game-flow-spec.md \
  docs/design/economy-ledger-contract.md \
  docs/design/crew-politics-contract.md \
  prototypes/articles/fixtures/009_economy_terms_projection.json \
  prototypes/articles/fixtures/010_politics_terms_projection.json \
  prototypes/articles/fixtures/011_visible_violation_emits_evidence.json \
  prototypes/articles/fixtures/012_locked_snapshot_survives_later_amendment.json \
  tools/verify_m0_week3.py tests/test_verify_m0_week2.py tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task4-staged.txt
diff -u <(printf '%s\n' \
  docs/design/crew-politics-contract.md \
  docs/design/economy-ledger-contract.md \
  docs/design/game-flow-spec.md \
  prototypes/articles/fixtures/009_economy_terms_projection.json \
  prototypes/articles/fixtures/010_politics_terms_projection.json \
  prototypes/articles/fixtures/011_visible_violation_emits_evidence.json \
  prototypes/articles/fixtures/012_locked_snapshot_survives_later_amendment.json \
  tests/test_verify_m0_week2.py tests/test_verify_m0_week3.py tools/verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task4-staged.txt
git commit -m "feat: bind Articles to immutable consumer terms"
```

### Task 5: Independent No-Oral Articles Desk Audit

**Files:**
- Create: `docs/playtests/m0-week-3-articles-audit.md`
- Modify: `tests/test_verify_m0_week3.py`

**Interfaces:**
- Consumes: contract, rules, catalog, matrix, fixtures only. Auditor may not read verifier/tests.
- Produces: manual evidence for eight cases and one unconditional verdict; not human playtest/balance/usability evidence.

- [ ] **Step 1: Add failing audit-gate tests**

Create `DeskAuditGateTests` requiring auditor identity/type, input packet, explicit verifier exclusion, elapsed time, cases 001/003/006/008/009/010/011/012, initial state, manual tally/conflict/cooldown/projection calculation, ambiguity list, mismatch list, exactly one unconditional `APPROVE` or `REJECT`, and phrase “not a human playtest.”

- [ ] **Step 2: Run RED**

```bash
python3 -m unittest tests.test_verify_m0_week3.DeskAuditGateTests -v
```

Expected: failure because audit file is absent.

- [ ] **Step 3: Dispatch independent auditor**

Give only contract, rules, definitions, matrix, and twelve fixtures. Prohibit verifier/tests. Require manual: 001 7–3; 003 5–5/no mutation; 006 complete-set conflict; 008 Watch 8 reject/9 eligible; 009 five-key economy; 010 three-key politics/separate roster; 011 one evidence occurrence/no political transition; 012 old/new leases.

- [ ] **Step 4: Record and resolve verdict**

Write packet, duration, calculations, ambiguities, mismatches, unconditional verdict. On REJECT correct source contract/rules/fixtures, rerun covering tests, and use a fresh no-oral rerun until unconditional APPROVE.

- [ ] **Step 5: Run GREEN**

```bash
python3 -m unittest tests.test_verify_m0_week3.DeskAuditGateTests -v
```

Expected: pass with eight cases and unconditional approval.

- [ ] **Step 6: Independent review and commit**

Fresh Game Director reviews only audit evidence, causal legibility, prototype/production claims, and sensitivity wording; they must not call it human evidence.

```bash
git add docs/playtests/m0-week-3-articles-audit.md tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task5-staged.txt
diff -u <(printf '%s\n' \
  docs/playtests/m0-week-3-articles-audit.md \
  tests/test_verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task5-staged.txt
git commit -m "docs: audit M0 Articles fixtures"
```

### Task 6: Production Records, Scorecard, and Complete Week 3 Gate

**Files:**
- Create: `docs/production/m0-week-3-scorecard.md`
- Modify: `docs/production/decision-log.csv`
- Modify: `docs/production/dependency-register.csv`
- Modify: `docs/production/game-development-master-plan.md`
- Modify: `docs/research/research-register.csv`
- Modify: `tests/test_verify_m0_week3.py`

**Interfaces:**
- Consumes: Tasks 1–5 and unconditional reviews/audit.
- Produces: limited Week 3 closure, Track A item 5 complete, Crown Pressure/recovery next.

- [ ] **Step 1: Add failing repository gate tests**

Create `RepositoryGateTests` requiring exact ten definitions, twelve fixture files, fourteen unique case IDs, and twenty-two unique submitted-input IDs split eighteen accepted/four rejected; per-input diagnostic/event partition validity; zero Week 2/3 diagnostics; JSON parsing; exact CSV headers/raw widths/unique IDs; resolvable evidence/supersession; distinct owner/reviewer; acyclic dependency graph; exact M0W3-01..06 completion; unchanged Article 27/20 scope; checked scorecard/role approvals; unconditional audit; additive links; Track A 5 complete but 6–7/Tracks B–D/M0/M1/backend/Godot incomplete; placeholder/whitespace/allowlist/no-engine/no-network; unchanged Week 1/2 fixtures/rules/verifier semantics.

- [ ] **Step 2: Run RED**

```bash
python3 -m unittest tests.test_verify_m0_week3.RepositoryGateTests -v
```

Expected: production closure records absent.

- [ ] **Step 3: Append exact dependency chain**

| work_id | deliverable | owner | reviewer | depends_on | blocks | milestone | estimated_person_days | status | cut_fallback |
|---|---|---|---|---|---|---|---:|---|---|
| `M0W3-01` | Articles contract and rules | Systems/Combat Designer | Technical Director | `M0W2-01|M0W2-03` | `M0W3-02` | M0 | 1.25 | complete | Retain five categories, strict yes voting, and immutable consumer adapters only |
| `M0W3-02` | catalog matrix and adoption fixtures | Technical Director | QA reviewer | `M0W3-01` | `M0W3-03` | M0 | 1.50 | complete | Retain one baseline and one alternative per category with four adoption cases |
| `M0W3-03` | conflict replacement and cooldown fixtures | Systems/Combat Designer | QA reviewer | `M0W3-02` | `M0W3-04` | M0 | 1.00 | complete | Retain atomic replacement, one explicit conflict, and exact cooldown boundary |
| `M0W3-04` | hooks snapshots and violation integration | Technical Director | Systems/Combat Designer | `M0W3-03|M0W2-02|M0W2-05` | `M0W3-05` | M0 | 1.50 | complete | Retain economy/politics adapters and evidence-only violation overlay |
| `M0W3-05` | independent Articles desk audit | QA reviewer | Game Director | `M0W3-03|M0W3-04` | `M0W3-06` | M0 | 0.75 | complete | Retain eight no-oral manual cases |
| `M0W3-06` | Week 3 gate review | Producer | Game Director | `M0W3-05` | `none` | M0 | 0.50 | complete | Record rejection with failed check and owner |

All six become complete only after gates. Do not invent Week 4 dependency rows in this package; the master-plan status names Crown Pressure/recovery as next.

- [ ] **Step 4: Record accepted decisions**

Append these exact 11-column rows; the blank final cell means no genuine supersession:

| decision_id | status | category | title | decision | rule_class | owner | reviewer | source_artifact | approved_at | changes_decision_id |
|---|---|---|---|---|---|---|---|---|---|---|
| `DEC-ARTICLES-001` | accepted | articles | five-category Article identity | Exactly five ordered categories each hold one immutable active instance; definition, lineage, instance, set revision, and snapshot identities remain distinct. | `[P]` | Game Director | Technical Director | `docs/design/articles-contract.md` | 2026-07-16 | `""` |
| `DEC-ARTICLES-002` | accepted | articles | atomic complete-set conflict and replacement | Every proposal validates the complete prospective set; conflicts have no winner and failure leaves the old set unchanged. | `[P]` | Systems/Combat Designer | QA reviewer | `docs/design/articles-contract.md` | 2026-07-16 | `""` |
| `DEC-ARTICLES-003` | accepted | articles | distinct visible Article voting | Non-bootstrap changes use deterministic yes/no electorate conservation; strict yes is default and tie fails; no margin, RNG, or loss is permitted. | `[T]` | Systems/Combat Designer | Game Director | `prototypes/articles/article-rules.json` | 2026-07-16 | `""` |
| `DEC-ARTICLES-004` | accepted | articles | three-Watch category cooldown | A resolved pass or fail sets first eligibility three completed Watches later and only one Article ballot resolves per port call. | `[T]` | Game Director | QA reviewer | `prototypes/articles/article-rules.json` | 2026-07-16 | `""` |
| `DEC-ARTICLES-005` | accepted | articles | typed hooks and enforcement | Hooks are category-owned closed data; enforcement is hard guard or authored breach with no arbitrary mutation path. | `[P]` | Technical Director | Systems/Combat Designer | `docs/design/articles-contract.md` | 2026-07-16 | `""` |
| `DEC-ARTICLES-006` | accepted | articles | violation evidence isolation | Article violation emits versioned evidence with authored visibility but directly creates no grievance, challenge, vote, obligation, or loss. | `[P]` | Game Director | QA reviewer | `docs/design/articles-contract.md` | 2026-07-16 | `""` |
| `DEC-ARTICLES-007` | accepted | integration | immutable Article projections | One immutable Article-set snapshot compiles through separate context-bound economy and formal-vote adapters without changing Week 2 shapes. | `[P]` | Technical Director | Systems/Combat Designer | `docs/design/articles-contract.md` | 2026-07-16 | `""` |
| `DEC-HISTORY-001` | accepted | history | caveated fictional-composite Articles | Article mechanics use caveated sources and fictional/tunable values; they do not claim a universal democratic Pirate Code or historical authenticity. | `[P]` | Game Director | Producer | `docs/research/research-register.csv` | 2026-07-16 | `""` |
| `DEC-M0W3-001` | accepted | production | exact limited M0 Week 3 gate | Week 3 closes only M0W3-01..06 and Track A item 5; all named downstream work remains incomplete. | `[P]` | Producer | Game Director | `docs/production/m0-week-3-scorecard.md` | 2026-07-16 | `""` |

In the actual decision CSV, every `""` above is serialized as a zero-character final field after the last comma.

In the same commit, change `RES-HISTORY-002..004` from `planned` to `accepted` and set their `decision_id` to `DEC-HISTORY-001`; do not alter their source findings or implications.

- [ ] **Step 5: Update master plan precisely**

Mark Track A item 5 `Complete — Week 3`; keep 6–7 and Tracks B–D incomplete. Name Crown Pressure/recovery next, deny M1/backend/Godot authorization, and remove the duplicated final M0 sentence while touching the section.

- [ ] **Step 6: Write scorecard**

Check category/catalog/matrix, atomic adoption/replacement, electorate/tally, tie/cooldown/port, enforcement, violation isolation, projections, old leases, Week 2 regression, two losses, research posture, governance, audit, and scope. Record explicit checked evidence for `10 definitions / 12 fixture files / 14 cases / 22 submitted inputs / 18 accepted / 4 rejected`. Record unconditional Game Director, Systems/Combat Designer, Technical Director, QA, Producer approvals without self-approval. Deny production-floor, human, balance, accessibility, and comprehension claims.

- [ ] **Step 7: Run complete GREEN gate**

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/verify_m0_week2.py
python3 tools/verify_m0_week3.py
find prototypes -name '*.json' -print0 | xargs -0 -n1 jq -e . >/dev/null
test "$(find prototypes/articles/fixtures -maxdepth 1 -name '*.json' | wc -l | tr -d ' ')" = 12
test "$(jq '.definitions | length' prototypes/articles/article-definitions.json)" = 10
test "$(jq -s '[.[].cases[]] | length' prototypes/articles/fixtures/*.json)" = 14
test "$(jq -s '[.[].cases[].submitted_inputs[]] | length' prototypes/articles/fixtures/*.json)" = 22
test "$(jq -s '[.[].cases[].submitted_inputs[] | select(.expected_acceptance == true)] | length' prototypes/articles/fixtures/*.json)" = 18
test "$(jq -s '[.[].cases[].submitted_inputs[] | select(.expected_acceptance == false)] | length' prototypes/articles/fixtures/*.json)" = 4
! rg -n '^\s*- \[ \]' docs/production/m0-week-3-scorecard.md
! rg -n -i 'TBD|TODO|implement later|placeholder' \
  docs/design/articles-contract.md \
  docs/production/m0-week-3-scorecard.md \
  prototypes/articles \
  tools/verify_m0_week3.py
python3 -m py_compile tools/verify_m0_week2.py tools/verify_m0_week3.py tests/test_verify_m0_week2.py tests/test_verify_m0_week3.py
git diff --check
git diff --name-only "$(git merge-base main HEAD)"...HEAD > /tmp/m0-week3-changed-paths.txt
python3 -m unittest tests.test_verify_m0_week3.RepositoryGateTests.test_changed_paths_match_exact_allowlist -v
```

Expected: all tests/verifiers pass; default Week 3 CLI reports exactly `12 article fixture files, 14 cases, 22 submitted inputs (18 accepted, 4 rejected)`; counts are 10/12/14/22 with the 18/4 outcome split; scorecard, placeholder, JSON, compile, whitespace, and scope gates pass.

- [ ] **Step 8: Independent production and whole-branch review**

Fresh Producer reviews bookkeeping, claims, allowlist, historical records, remaining work. Separate whole-branch reviewer checks plan compliance, semantics, fixtures, cross-version compatibility, audit, scope. Fix all Critical/Important findings and obtain unconditional re-review.

- [ ] **Step 9: Commit Task 6**

```bash
git add docs/production/m0-week-3-scorecard.md docs/production/decision-log.csv docs/production/dependency-register.csv docs/production/game-development-master-plan.md docs/research/research-register.csv tests/test_verify_m0_week3.py
git diff --cached --name-only | LC_ALL=C sort > /tmp/m0w3-task6-staged.txt
diff -u <(printf '%s\n' \
  docs/production/decision-log.csv \
  docs/production/dependency-register.csv \
  docs/production/game-development-master-plan.md \
  docs/production/m0-week-3-scorecard.md \
  docs/research/research-register.csv \
  tests/test_verify_m0_week3.py | LC_ALL=C sort) \
  /tmp/m0w3-task6-staged.txt
git commit -m "docs: close M0 week three Articles gate"
```

## Final Verification and Completion Claim

After the final correction commit, rerun Task 6 Step 7, then:

```bash
test -z "$(git status --porcelain)"
git log --oneline "$(git merge-base main HEAD)"..HEAD
```

Permitted claim:

> M0 Week 3 Articles categories, adoption, conflict/replacement, cooldown, enforcement, violation-evidence, and typed consumer-projection contracts are complete. Track A item 5 is complete. Week 1 and Week 2 remain complete.

Required non-completion statement:

> M0 remains incomplete. Crown Pressure/recovery and difficulty/accessibility remain incomplete. Tracks B–D remain incomplete. Backend and Godot have not begun and are not authorized. This does not complete M1, the headless run, vertical slice, production Article set, balance, historical authenticity, accessibility, usability, or human comprehension evidence.

## Execution Protocol

At execution time use `superpowers:using-git-worktrees` for isolated branch `codex/m0-week3-articles`, then `superpowers:subagent-driven-development`: one fresh implementer per task plus plan-compliance and semantic reviewers. Record task base/head/verdicts in ignored SDD bookkeeping. Do not advance while Critical/Important findings remain.
