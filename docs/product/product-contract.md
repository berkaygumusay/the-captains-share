# Product Contract

**Status:** Locked pre-production authority
**Rule class:** `[P]` unless a rule is explicitly identified as tunable `[T]` or an evaluation gate `[E]`

This contract is the authority for deciding whether a proposed feature belongs in *The Captain's Share*. Scope limits and content budgets are defined in [Scope Boundaries](scope-boundaries.md).

## Product Thesis

The Captain's Share is a single-player, card-driven pirate-company command
roguelite set in a grounded fictional 1716–1718 Atlantic world. Every voyage
forces the captain to trade profit, ship survival, and political legitimacy.
Combat, prize economy, and crew politics consume the same facts and resources.

Authority: [`DEC-PRODUCT-001`](../production/decision-log.csv).

## Target Player

The target player is a strategy- and narrative-minded single-player roguelite
player who wants to captain a company rather than directly pilot an action
ship. They are comfortable reading compact card rules, comparing visible
material and political consequences, and accepting irreversible setbacks when
the causal evidence is auditable. They do not need prior naval-history
knowledge, free-text roleplay, or hidden-system mastery to make an informed
decision. This target-player definition is a product rule `[P]` under
[`DEC-PRODUCT-001`](../production/decision-log.csv).

## Pillars

1. Every voyage has an irreversible material–political tradeoff.
2. Combat changes prize, ship, crew, and political credit/debt.
3. Deposition is forecast through visible evidence and escalating grievances.
4. The account is auditable from gross prize to Captain's Share.
5. The complete game works offline and without runtime AI.

These pillars are product rules `[P]` under [`DEC-PRODUCT-001`](../production/decision-log.csv), with the offline and runtime-AI requirement additionally governed by [`DEC-PRODUCT-004`](../production/decision-log.csv).

## Anti-Pillars

1. Not a cargo-market simulator.
2. Not a combat-only deckbuilder.
3. Not an LLM/free-text sandbox.
4. Not a consequence-free pirate power fantasy.
5. Not a hidden-randomness mutiny game.

The anti-pillars are rejection tests, not alternate positioning. A feature that materially moves the product toward an anti-pillar must be cut or deferred unless an accepted decision changes this contract.

## Feature Acceptance Contract

A feature is accepted only when all of the following are true:

1. It strengthens a visible captain decision or fulfills a mandatory platform duty.
2. It fits every immutable boundary and the applicable target and release floor in [Scope Boundaries](scope-boundaries.md).
3. Its proposal declares its impact on save/replay behavior, accessibility, localization, and content production.
4. It names an owner, a different reviewer, a milestone gate, and a cut fallback.

A feature that produces no measurable decision across two consecutive milestone reviews is cut or deferred. Once any content category reaches 90% of its target budget, additions to that category are replacement-only.

## Decision Authority

| Decision | Authority used by this contract |
|---|---|
| [`DEC-PRODUCT-001`](../production/decision-log.csv) | Integrated pirate-company command fantasy and shared consequences |
| [`DEC-PRODUCT-002`](../production/decision-log.csv) | Exactly two run-ending losses |
| [`DEC-PRODUCT-003`](../production/decision-log.csv) | Exactly one active flagship |
| [`DEC-PRODUCT-004`](../production/decision-log.csv) | Complete authored/template narration and no required runtime LLM |
| [`DEC-PACING-001`](../production/decision-log.csv) | 75–110 minute successful-run target across 5–7 voyages, validated at the M4 successful-run median gate `[T/E]` |
| [`DEC-ART-001`](../production/decision-log.csv) | Approved pre-generated visual pipeline and no runtime visual AI |

Changes to a product rule require a new accepted entry in the decision log that identifies the decision it changes.
