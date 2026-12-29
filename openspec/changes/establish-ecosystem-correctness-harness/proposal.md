## Why

ForcePly's separately maintained native and browser libraries share chess rules, Board96/moves2, PGN interchange and logical database semantics. A green library suite alone does not prove that published artifacts interoperate, that data survives actual cross-library operations, or that a performance comparison does equivalent work. Past release findings include silent semantic discrepancy risks, dependency version split, malformed PGN boundaries and unsupported capability confusion. We need an independent public lab that can find such errors, send them to the owning upstream library, and measure real ecosystem workflows against strong independent alternatives.

## What Changes

- Establish PlyLab as a public **test-only** integration correctness and comparative performance infrastructure repository. Record immutable published release manifests and separate candidate-archive manifests, nominal identity, independently qualified compatibility lanes and actual consumer behavior. A package family observation is not integration qualification.
- Inventory and admit relevant public shared test cases, regression fixtures and benchmark datasets from all ForcePly product repos; consolidate duplicate fixtures into reusable immutable versioned manifests without moving fast owning unit tests or crossing private boundaries. Establish a canonical corpus/catalog with lawful real sources, including a reproducibly acquired **at least 10 million actual Lichess games**, and bounded acquisition/storage/derivation rather than giant Git files.
- Define shared public/synthetic golden corpora, exact Board96/moves2 and typed game/query/PGN contracts across native Rust, JavaScript/TypeScript and the actual npm WASM binding, plus GigaBoard and PlyResults appropriate public models.
- Instantiate independent oracle, differential, adverse, fuzz/property and minimized-regression gates. Exercise actual crate/npm install, cross-package APIs, all supported format generations, typed losses, transaction/snapshot/reopen behavior and equivalent results through different drivers without pretending physical formats are identical.
- Qualify true combined-library workflows (PGN → GigaChess → ChessDB → PlyByte typed storage/query/opening explorer → PGN export → independent semantic reparse; CBH/2CBH and SCID projections into equivalent logical records; Rust/JS/WASM crossing boundaries), with integration bottlenecks isolated by stage and exact output.
- Establish a **separate** performance qualification layer measuring same-output workflow-level ingestion, replay, read/write/export, index construction, queries, opening exploration and application-facing APIs when relevant; compare lawful independent current competitors using precise package/workload identities, paired statistics and practical resources. Reuse upstream microbenchmarks and existing qualified public benchmark evidence rather than duplicate it.
- Provide reproducible commands, receipts, bounded PR/nightly/release/periodic fuzz workflows, explicit missing evidence, reports and upstream handoffs. Periodic coordinated multi-library upgrade checkpoints compare the current compatible released stack to the prior accepted stack and newly released independent competitors. Scheduled read-only discovery proposes exact immutable version/lock updates for review; never auto-import source or benchmark floating latest. Retain historical trends and recommend focused owning-layer optimization, provenance-cleared permissive reuse or separate independent clean-room research only after material equal-workload evidence. No automatic release or consumer migration.

## Non-goals

- No chess engine, PGN parser, database storage/format, app feature, public package, shared runtime dependency or substitute for library-owned tests. No production patches or workarounds; follow [ADR-001](https://github.com/forceply/.github/blob/main/docs/adr/001-single-pgn-implementation.md) and [ADR-006](https://github.com/forceply/.github/blob/main/docs/adr/006-native-upstream-first-and-versioning.md).
- No private or proprietary ChessBase corpus, BlindBase data or source, private research, credentials, restricted comparator implementation source or unlicensed redistribution. No external live account access or provider scraping as a test requirement.
- No all-platform/all-version Cartesian explosion, per-PR million-game suite, unconditional performance acceptance policy or claim of universal fastest implementation. No coverage claim for hardware not executed or experimental provider/format not admitted.

## Capabilities

### New Capabilities
- `plylab-ecosystem-quality`: independent versioned integration contracts, fixture and oracle governance, separate reproducible performance evidence, actual release admission and bounded CI.

## Impact

Public test infrastructure covers GigaChess Rust and JS, ChessDB/Exec, PgnVault Rust and npm, CBVault, ScidVault, PlyByte, GigaBoard, and PlyResults Rust/JS where their published APIs overlap. CBVault may still be hosted outside the organization; canonical package registry identity determines admission. Existing upstream suites and release workflows remain owners. Incompatible currently published generations stay in separately labeled lock lanes; the lab must never force a Git/path patch to combine them. Initial scaffold is only OpenSpec and manifest sanity; full integration harness is subsequent implementation work.
