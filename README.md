# PlyLab

**One independent laboratory for the ForcePly chess ecosystem.**

PlyLab is public engineering infrastructure for exact cross-library correctness, interoperability and reproducible performance comparisons. It is not a chess engine, database, application, published dependency or new production runtime.

The goal: every ForcePly library should work both independently and as part of a coherent ecosystem, with evidence from actual immutable registry packages rather than assumptions about adjacent versions. The lab also compares equivalent workflows against relevant independent libraries, reports unfavorable results and makes the raw evidence reproducible.

## What we are building

- **Shared fixtures & corpus:** consolidate relevant lawful cross-library regression cases with exact provenance and reusable pinned fixture bundles; 25k/100k/1M plus at least 10M actual Lichess games with manifest-based acquisition, not giant files in Git.
- **Correctness:** cross-language Board96/moves2 and legal replay, PGN interchange, native database drivers and queries, loss and error contracts, transactional durability, results/provider models, browser/WASM and accessible board behavior.
- **Performance:** full PGN → chess rules → logical records → storage/query/explorer → export workflows and independently equivalent competitor stacks, mutually equivalent workflows, exact corpus and artifact identity, paired timing, resource/storage metrics and disclosed limitations; independent competitors run only through authorized, license-compatible interfaces.
- **Competitive watch:** read-only version discovery and periodic exact current/prior/competitor stack checkpoints, historical trends and provenance-cleared upstream improvement recommendations.
- **Release admission:** separate candidate-archive and installed-registry gates, exact dependency graphs, deterministic reproducers, minimal cross-repository qualification, and transparent evidence.

The initial implementation proposal is [establish-ecosystem-correctness-harness](openspec/changes/establish-ecosystem-correctness-harness/proposal.md). The accompanying design, specification and task checklist define the intended gates; the initial scaffold validated OpenSpec and manifest integrity; the first previous-stack smoke is scoped below. The proposed full correctness and performance matrix is not yet implemented.

[Public registry observation](manifests/registry-observed-2026-12-29.json) is a starting package inventory, **not a compatibility or release sign-off**. Current released generations can deliberately require different dependency versions; PlyLab will qualify separate compatible lanes and report non-convergence rather than patching consumers or declaring one impossible universal lock.

## Run the initial checks

```sh
python3 scripts/verify_manifest.py manifests/registry-observed-2026-12-29.json
npx --yes @fission-ai/openspec@1.16.0 validate establish-ecosystem-correctness-harness --strict --no-interactive
# Verify the registry bytes and package metadata (network access required):
python3 scripts/verify_manifest.py manifests/registry-observed-2026-12-29.json --registry
```

## Contributing

Read [AGENTS.md](AGENTS.md), the [shared ForcePly ADRs](https://github.com/forceply/.github/tree/main/docs/adr), and the [evidence policy](docs/evidence-policy.md). Submit small, independently reproducible cases with lawful source/provenance, exact versions, expected output and an owning-library defect classification. No private data, proprietary corpora, secrets, restricted source or production fallback code belongs here. Public competitor adapters must respect their independent licenses; make no general claim from a mismatched workload.

[ForcePly](https://forceply.com) · [GitHub organization](https://github.com/forceply)

MIT licensed infrastructure. Third-party artifacts and fixtures retain their own documented terms; no redistribution rights are implied.

### Implementation checkpoint: first actual previous-stack smoke

The active implementation branch adds a pinned registry-only **previous coherent native subset** (GigaChess 0.6.0, ChessDB/Exec 0.5.0, PgnVault 0.3.2, PlyByte 0.3.0). It imports three authored annotated games into Balanced storage, closes and reopens, checks exact typed records and pages/metadata/position/opening explorer, exports PGN, verifies native typed roundtrip and separately reparses input/export against manually authored expected trees via pinned python-chess 1.11.2. It is not an assertion about the newer full stack. External legacy `miniz_oxide` duplicate is reported; there is no duplicate ForcePly nominal identity in this lane.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/verify_fixtures.py
python3 scripts/corpus.py scale-10m   # plan only; no download
python3 scripts/corpus.py smoke-25k --acquire --scratch /path/to/external-scratch
scripts/run_previous_smoke.sh /path/to/fresh-external-receipt
python3 scripts/discover_versions.py --output /path/to/reviewable-observations.json
```

These commands require the stated Python 3.11+ / Rust 1.97.1 toolchains, `zstd`, and public registry access as applicable. Corpus acquisition 25k was tested against the actual CC0 rated PGN archive, complete 121,332-source count and exact derived hash. The separate 10M plan pins Jan2017 10,680,708 source games and requires at least 27.13 GB free under its conservative caps; the derived 10M digest and actual 10M resource performance remain unqualified until capacity-authorized acquisition/verification. No large corpus is stored in Git.

The public candidate inventory in `fixtures/inventory/` records exact source commits and paths across nine repositories, not file-by-file reuse approval. The authored shared fixture is independently expected/qualified in the small lane; two upstream synthetic PgnVault fixtures have source-only admission with MIT notice, pending independent expected outputs; additional public cases require provenance and contract review. The scheduled version discovery reports metadata proposals only, never edits packages or copies source. That initial convergence plan is preserved as a historical observation; the separate current cohort below uses the subsequently published versions.

### Current exact installed-registry integration checkpoint

The separately versioned [current cohort](manifests/registry-current-2026-12-29.json) and [scoped integration runner](docs/current-cohort-checkpoint.md) exercise actual current Rust and npm packages across the shared rich PGN flow, Board96, native and portable CBH/2CBH, fresh SI4 mainline projection, PlyResults and GigaBoard SSR/browser semantics. [Current scoped hosted qualification](docs/evidence/current-cohort-70654ce/README.md) passed both actual Linux architecture jobs, plus Chromium/WebKit on x64; this is not complete matrix or performance admission. Previous observations and the previous native cohort remain immutable.

### Paired 25K released-cohort performance checkpoint

The [paired 25K native evidence](docs/evidence/paired-25k-372f549/README.md) records six alternating previous/current trials on actual public CC0 games, full independently checked canonical typed/PGN parity, separate import/index/query/export/resource stages, all raw samples and adverse cells. This is a single Linux x64 workflow comparison, not universal performance or larger-corpus admission. To repeat deliberately use the **Paired native 25K published cohorts** workflow dispatch. The initial header-normalization diagnosis and planted negative checks are retained.

### Adversarial differential lane

The [adversarial proposal](openspec/changes/expand-adversarial-differential-lanes/proposal.md)
adds deterministic complete legal transitions (Rust/JS plus separate
python-chess oracle), rich typed PGN native/WASM trees and strict rejection,
and independent ordered query/explorer comparisons across PgnVault, PlyByte
and ScidVault. A bounded weekly/explicit extended lane adds independently
built official Scid SI4 import/export and comparable warmed legal-set
diagnostic timings. This is scoped synthetic correctness coverage, not
a replacement for the existing 25K paired or 10M corpus qualification.

[Hosted differential qualification](docs/evidence/adversarial-f1d7da8/README.md) passed 614 positions and 18,802 complete legal transitions, eight rich PGNs, and independent official SI4 creation/reopen. The receipt preserves scoped diagnostic timing and all qualification boundaries.

[Multi-record ChessBase reader differential](docs/evidence/cbvault-multi-4535ee4/README.md) qualifies CBVault native/WASM annotation fidelity, raw-slot classification and truncation on generated fixtures; separate oschess CLI agrees on every tested ordinary active CBH/2CBH game. This is scoped correctness, not a speed or full-format claim.

[Rich ChessBase reader differential](docs/evidence/cbvault-rich-b0529b4/README.md) independently checks variation annotations, Chess960 and revision5/6 quotations. CBVault native/WASM matched all fixtures; an independent oschess export omitted two quoted metadata fields in the versioned fixture. Exact scope and raw outputs are retained.

[Rich storage roundtrip differential](docs/evidence/rich-storage-9d94e67/README.md) qualifies eight annotated and nonstandard games from durable PgnVault through all three PlyByte profiles, reopen and re-export with complete typed identity and independent semantic checks. All 24 profile records passed.

[Typed query missing-facts differential](docs/evidence/query-facts-f98eb0e/README.md) verifies three-valued Boolean predicates, ordered pagination and cursor/cancellation/invalid-leaf refusal across three exact published native drivers.

### Partial tournament observation differential

The [partial-room qualification](openspec/changes/qualify-partial-room-observations/proposal.md) exercises exact published PlyResults native and npm WASM with fictional, independently expected team/individual standings, mixed board colors, incomplete and final matches, identifier scope, duplicate/quarantine conservation and resource refusal. Run `lanes/room-partial/run.sh /path/to/fresh-receipt` with Rust 1.97.1, Node 24 and Python 3.11+. This is experimental caller-supplied projection coverage only, not live Chess.com provider qualification or official standings.

[Hosted exact evidence](docs/evidence/partial-room-7af9d27/README.md) passed all eight authored cases and independent planted wrong-result checks.

### Consolidated differential qualification

These independent lanes complement the existing shared-rule, PGN, query and storage checks. Their test data and result scopes are intentionally distinct; no aggregate product speed claim follows.

| Lane | Lawful source / independent reference | Independently qualified scope |
| --- | --- | --- |
| [Partial tournament observations](docs/evidence/partial-room-7af9d27/README.md) | Original MIT fictional rooms; hand-computed score and conservation expectations | 8 cases, 35 source occurrences in analyzed cases; exact published Rust/Node WASM outputs and 4 planted wrong-result rejections. No live-provider or official standings claim. |
| [Opening transpositions](docs/evidence/opening-transpositions-a4759dd/README.md) | Exact CC0 [Lichess opening definitions](lanes/opening-transpositions/data/README.md); isolated pinned python-chess oracle | 3,865 lines, 37,700 plies, 41,565 Board96 roundtrips, 590 intermediate transposition groups, 14 exact query witnesses across five native paths, 5 planted negative controls. Fictional standard-mainline projection, not played games. |
| [Exhaustive Chess960](docs/evidence/chess960-a88a3fc/README.md) | Attributed immutable MIT cozy-chess SFEN starts; mathematical regeneration and isolated python-chess oracle | All 960 starts, 2,540 positions, 46,694 complete legal transitions, 168 typed PGN records, equivalent castling-right encodings; exact Rust/JS/WASM on Linux x64 and ARM64. No claim of all possible Chess960 positions. |
| [Official SI4/SI5 cross-format query](docs/evidence/scid-cross-format-eedc0e8/README.md) | Original MIT synthetic Standard PGN; independently built pinned official Scid via public commands and isolated python-chess oracle | 12 records, 3,112 exact decoded move words per format, 17 ordered predicates across missing facts and 0/1023/1024/1025-ply count boundaries, first-position openings and typed refusals; planted modulo alias rejected. No SI5 writer or capacity claim. |

The [integration acceptance proposal](openspec/changes/consolidate-independent-differential-lanes/proposal.md) preserves each separate exact qualification, provenance record and scope, and requires same-revision combined workflow qualification before integration. The original three-lane receipt is historical; the expanded four-lane matrix is required before main review.

[Exact combined qualification evidence](docs/evidence/combined-differential-e46155e/README.md): all three lane workflows and all six triggered shared regression workflows passed on the same combined revision.

[Expanded exact four-lane qualification](docs/evidence/combined-differential-324020d/README.md): all four independent lanes and all six triggered shared regression workflows passed on one new combined revision. Original three-lane and fourth standalone evidence remain immutable.

[Owner-approved canonical main qualification](docs/evidence/main-differential-e48f71e/README.md): all ten exact main workflows passed after merge, with independent artifact checks.
