# Scope Boundaries

**Status:** Locked 1.0 scope authority
**Product authority:** [Product Contract](product-contract.md)

Each boundary has a stable `SCOPE-P-###` identifier and an accepted decision link. Targets guide production planning; floors are the minimum release content counts. A proposal below a floor cannot pass its release gate without an accepted replacement decision.

The machine-readable target, floor, and replacement-only threshold defaults are
in [`scope-defaults.json`](../../prototypes/product/scope-defaults.json).

## Immutable Product Boundaries `[P]`

| Scope ID | Boundary | Decision link |
|---|---|---|
| `SCOPE-P-001` | Only `sunk_in_combat` and `deposed_by_vote` end a run as losses. | [`DEC-PRODUCT-002`](../production/decision-log.csv) |
| `SCOPE-P-002` | Version 1.0 has exactly one active flagship. | [`DEC-PRODUCT-003`](../production/decision-log.csv) |
| `SCOPE-P-003` | Version 1.0 has exactly five core political crew. | [`DEC-PRODUCT-005`](../production/decision-log.csv) |
| `SCOPE-P-004` | Meta-progression unlocks horizontal options rather than permanent power. | [`DEC-PRODUCT-005`](../production/decision-log.csv) |
| `SCOPE-P-005` | There is no permanent raw-stat meta grind. | [`DEC-PRODUCT-005`](../production/decision-log.csv) |
| `SCOPE-P-006` | Authored templates provide 100% narration coverage. | [`DEC-PRODUCT-004`](../production/decision-log.csv) |
| `SCOPE-P-007` | AI-assisted visuals are pre-generated, then receive human cleanup and recorded provenance. | [`DEC-ART-002`](../production/decision-log.csv) |
| `SCOPE-P-008` | Version 1.0 has no runtime-generated art, audio, localization, rules, or narrative. | [`DEC-ART-002`](../production/decision-log.csv) |

The complete game works offline. Runtime generation is not a fallback for missing authored coverage.

## Content Targets and Release Floors `[T/E]`

| Scope ID | Content | Target | Floor | Decision link |
|---|---|---:|---:|---|
| `SCOPE-P-009` | Regions | 3 | 2 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-010` | Ports | 6 | 4 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-011` | Voyage events | 144 | 108 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-012` | Event chains | 24 | 18 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-013` | Contacts | 20 | 16 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-014` | Combat cards | 108 | 84 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-015` | Enemies | 14 | 10 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-016` | Articles | 27 | 20 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-017` | Equipment | 32 | 24 | [`DEC-SCOPE-001`](../production/decision-log.csv) |
| `SCOPE-P-018` | Core crew | 5 | 5 | [`DEC-SCOPE-001`](../production/decision-log.csv) |

At 90% of a target, further additions in that category are replacement-only. A target may be cut toward its floor at a milestone gate; dropping below the floor requires an accepted decision that changes this contract.

Content-scope feasibility is an evaluation gate `[E]` at **M5 Content Alpha**.
The Game Director owns the gate and the Producer reviews it. M5 compares every
eligible content count with the JSON target and floor, confirms the 90%
replacement-only threshold, and records an accepted cut decision for any
category that cannot reach its target without exceeding the production budget.

## Keep, Cut, and Defer Rules

- **Keep:** The feature satisfies every acceptance criterion in the [Product Contract](product-contract.md), has measurable decision or platform value, and fits the relevant budget.
- **Cut:** The feature violates an immutable boundary, lacks a required owner/reviewer/gate/cut fallback, or produces no measurable decision across two consecutive milestone reviews.
- **Defer:** The feature has plausible post-1.0 value but is not required to meet a 1.0 floor or mandatory platform duty. Deferral must name what replaces its intended value for 1.0.

The machine-readable register at [scope-register.csv](../production/scope-register.csv) records these boundaries alongside previously accepted keep and defer entries.
