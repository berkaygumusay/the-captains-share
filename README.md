# The Captain's Share

The Captain's Share is a single-player, card-driven pirate-company command roguelite set in a grounded fictional 1716–1718 Atlantic world. Combat, prize economy, and crew politics consume the same facts and resources.

The project is in pre-production: the foundations are written, no game code exists yet, and no person has played it.

## Where to start

The foundation documents and the work package list are in Turkish; data keys and identifiers are in English, and player texts are in both languages.

| Question | File |
|---|---|
| Where is the project now, what comes next? | [beyin/simdi.md](beyin/simdi.md) |
| Which file owns which rule? | [docs/foundation/00-omurga.md](docs/foundation/00-omurga.md) |
| What was decided, what is not wanted? | [beyin/kararlar.md](beyin/kararlar.md), [beyin/istenmeyenler.md](beyin/istenmeyenler.md) |
| In which order is it built? | [document 09](docs/foundation/09-uretim-ve-hazirlik.md), [package list](docs/foundation/gelistirme-paketleri.csv) |
| What does it look like? | [screen mock-ups](docs/foundation/arayuz-taslaklari.html), open in a browser |

The [product contract](docs/product/product-contract.md) and [scope boundaries](docs/product/scope-boundaries.md) govern feature acceptance and cuts.

## Project audit desk

Run `python3 tools/run_project_audit.py` to inspect the live project status at
`http://127.0.0.1:8765`. See the [project audit desk guide](docs/project-audit-desk.md)
for its read-only boundary, evidence actions, and troubleshooting.
