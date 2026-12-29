## ADDED Requirements

### Requirement: Exact candidate and published artifact admission
The lab SHALL bind every integration lane to exact immutable package bytes, source/provenance identity and resolved dependency graph; candidate and published statuses SHALL be distinct.
#### Scenario: Registered artifact consumer
- **GIVEN** an explicit manifest of public Rust or npm packages and a compatible lane
- **WHEN** a clean consumer resolves and installs those exact versions
- **THEN** the checksums, npm SRI, package identities and dependency locks SHALL match the admitted manifest
- **AND** the actual package entry points SHALL execute without persistent Git/path/patch overrides or silently duplicated nominal identities
#### Scenario: Candidate or incompatible package family
- **GIVEN** an admitted clean candidate archive or published versions whose exact pins cannot coexist
- **WHEN** qualification is requested
- **THEN** candidate evidence SHALL remain separate from published installation, and compatible individual lanes SHALL be explicit; unresolved convergence SHALL be reported rather than patched
- **AND** a mismatched checksum, yanked version or unknown provenance SHALL fail closed

### Requirement: Portable golden fixtures and independent oracles
The lab SHALL define versioned deterministic portable expected outputs and independently qualified oracles with lawful provenance and bounded input.
#### Scenario: Oracle rejects a planted defect
- **GIVEN** an authored or lawfully admitted fixture with exact provenance and expected typed output
- **WHEN** a negative mutation changes a move word, tag/annotation attachment, query result, loss status or transaction record
- **THEN** independent checks SHALL reject it, preserve the smallest reproducible input/seed and record the owning layer
#### Scenario: Restricted or sensitive fixture
- **WHEN** input is private, proprietary, credential-bearing, unlicensed or contains restricted implementation material
- **THEN** the lab SHALL refuse admission, redistribution and production reuse; no silent fallback or unauthorized transfer SHALL occur

### Requirement: Canonical reusable corpus inventory and large-scale real data
The lab SHALL inventory all relevant shared public regression, test and benchmark fixtures across product repositories, preserve provenance and canonical deduplicated versioned fixtures, and establish actual large-scale real data tiers reusable by pinned library-local CI.
#### Scenario: Upstream fixture or difficult regression is discovered
- **WHEN** a relevant public shared case is identified in a product repo
- **THEN** exact origin commit/path/license/hash and expected output SHALL be admitted or refused with reason, semantic-distinct edge cases SHALL be retained, and focused owning unit tests SHALL remain upstream
- **AND** library CI SHALL be able to consume minimal pinned lawful fixture bundles without following moving HEAD or importing a private record
#### Scenario: Canonical large public corpus
- **GIVEN** admitted CC0 Lichess rated game sources and lawful additional public corpora
- **WHEN** the lab generates 25k/100k/1M and at least 10M actual real game tiers
- **THEN** deterministic selection, archive/derivation digests, source/record and ply counts and resource bounds SHALL be recorded
- **AND** giant corpora SHALL be acquired/derived by manifest or approved checksum-addressed storage, never committed to Git or presented as repeated synthetic games; 10M+ runs are scheduled or explicit dispatch on bounded suitable capacity

### Requirement: Cross-language chess rules and interchange correctness
The lab SHALL exercise actual published Rust and JS GigaChess and PgnVault native/WASM plus overlapping pure-JS contracts against independent expected chess/PGN semantics.
#### Scenario: Chess move and position identity
- **GIVEN** Standard and Chess960 starts plus legal and illegal castle, EP, promotion, pin/check/mate/stalemate/repetition and FEN/SAN/UCI cases
- **WHEN** the actual supported packages perform move generation and replay
- **THEN** exact expected legal moves, moves2, Board96/logical state and relevant typed errors SHALL agree at all specified observation points
#### Scenario: PGN fidelity and rejection
- **GIVEN** nested RAV, before/after/initial comments, brace/semicolon/UTF-8/CRLF/BOM/tag/NAG/null/FEN/setup cases and malformed/resource/cancellation cases
- **WHEN** supported resident/streaming/chunked/canonical/passthrough or WASM paths execute
- **THEN** original bytes or typed canonical roundtrip SHALL be exact as promised, explicit unsupported/unrepresentable input SHALL retain typed failure, and no dropped annotation or variation SHALL pass
- **AND** different intentional runtime capabilities SHALL be labeled with exact projection and excluded from unsupported claims

### Requirement: Typed database interoperability and transactional evidence
The lab SHALL exercise the ChessDB query/logical contract through supported PGN, CBVault, SCID and PlyByte adapters while preserving physical format ownership.
#### Scenario: Equivalent query and export projection
- **GIVEN** independent expected logical records including missing/unknown/unsupported facts, exact ply counts, annotations, positions and variations across admitted formats and profiles
- **WHEN** adapters run equivalent filters, sort/page/count/witness/opening queries and loss-aware export
- **THEN** supported results SHALL match exact order, semantics and coverage, and all unavoidable loss or unsupported operations SHALL be explicit rather than substituted or reported as zero
#### Scenario: Durable and read-only paths
- **GIVEN** transactional writable and read-only format capabilities, stale/corrupt inputs and injected failure/cancellation
- **WHEN** an admitted writer commits, mutates, reopens or fails, or a read-only handle is asked to write
- **THEN** actual durable semantics, source identity, atomicity and typed refusals SHALL match the advertised contract with no partial record publication or false durability

### Requirement: Real multi-library end-to-end workflows
The lab SHALL verify combined public artifact flows and their stage-level and total performance, not infer application quality solely from isolated library microbenchmarks.
#### Scenario: PGN to native storage and back
- **WHEN** actual admitted packages parse PGN through PgnVault/GigaChess, project ChessDB logical records, build/reopen PlyByte storage, execute exact typed queries/opening explorer and export PGN
- **THEN** an independent oracle SHALL verify semantic facts, order, coverage, loss, and roundtrip at each boundary; whole and stage timing/resource metrics SHALL isolate any integration bottleneck
#### Scenario: Different formats and runtime boundaries
- **WHEN** admitted CBH/2CBH and SCID records are compared to equivalent PlyByte logical records, or JS/Rust/WASM packages exchange Board96/moves2/annotated PGN
- **THEN** supported common projections SHALL match independent expected results, unavailable fields and explicit loss SHALL remain visible, and different physical representations SHALL not be called byte-equivalent
- **AND** independent competitor stacks (such as SCID, current pgn-reader+Shakmaty or chessops) SHALL be compared only under equivalent lawful output contracts

### Requirement: Board UI and results provider contract coverage
The lab SHALL test actual published GigaBoard and PlyResults packages at supported integration boundaries and distinguish manual or experimental coverage.
#### Scenario: Board interaction and accessible names
- **WHEN** actual supported React/browser consumers exercise GigaBoard legal/illegal interactions, focus navigation, SSR and mobile/touch paths
- **THEN** asserted accessible square/piece names, focus recovery and user-visible event semantics SHALL match the contract
- **AND** unexecuted real-device AT speech SHALL be reported as unqualified, not inferred from automated checks
#### Scenario: Provider model and format capability
- **GIVEN** lawful authored provider fixtures with exact expected structure and invalid/incomplete cases
- **WHEN** PlyResults actual Rust/npm supported format/model APIs execute
- **THEN** parsed results, participants, rounds, ordering and explicit errors SHALL match expected contracts; experimental provider/format SHALL remain labeled and no live scraping SHALL be required

### Requirement: Independently reproducible fair competitive performance evidence
The lab SHALL maintain a performance layer separate from deterministic correctness; package/workload equivalence and output identity SHALL precede timing.
#### Scenario: Matched comparison
- **GIVEN** exact released package/comparator artifacts, lawful corpus, same validated output contract, worker strategy, resource and I/O mode
- **WHEN** bounded paired interleaved benchmark trials run
- **THEN** raw wall/internal timing, CPU/RSS, throughput, relevant storage/build/allocations, and justified statistics SHALL be preserved with exact environment and identities
- **AND** mismatched, unsupported or failed output SHALL be excluded from superiority claims, separately labeled optimal/asymmetric modes and unfavorable results SHALL remain visible
#### Scenario: No equivalent competitor path or restricted source
- **WHEN** a comparator has no equivalent capability or is license-restricted
- **THEN** the lab SHALL state not comparable, or execute an admitted independent black-box/public API process in a separate build/license boundary; no production source copying, dependency or fallback SHALL occur

### Requirement: Version discovery, prior-stack comparison and competitive trend
The lab SHALL maintain bounded read-only public version discovery and admission-reviewed periodic multi-library upgrade checkpoints with exact current/prior/competitor identities and immutable receipts.
#### Scenario: New package or competitor release observed
- **WHEN** scheduled discovery finds a different available released version
- **THEN** it SHALL record exact version/source/archive metadata and relevant provenance/capability changes and propose a reviewable manifest/lock update, without automatically importing source, changing production pins or qualifying floating latest
#### Scenario: Coordinated stack checkpoint
- **GIVEN** previous accepted ForcePly stack, current admitted compatible ForcePly stack and separately admitted current competitor versions
- **WHEN** a periodic manual/release-batch equivalent-workload checkpoint runs
- **THEN** exact architecture/build/input/harness/lock identities and paired outputs/timings SHALL be retained with historical trend and competitive catch-up, statistically meaningful effects separated from inconclusive noise or changed-contract lanes
- **AND** actionable findings SHALL identify the owning upstream layer, focused evaluated optimization or provenance-cleared permissive reuse/independent clean-room research; no restricted implementation source SHALL be read or imported, no automatic release or code changes

### Requirement: Bounded CI, truthful evidence and upstream remediation
The lab SHALL support fast deterministic PR smoke, bounded scheduled broader matrices, exact release-dispatch candidate/registry verification, and periodic scoped fuzz/performance campaigns, retaining machine-readable receipts and upstream defect ownership.
#### Scenario: CI scope and incomplete execution
- **WHEN** a PR, nightly, release or periodic workflow runs, or capacity prevents execution
- **THEN** the run SHALL adhere to declared time/corpus/resource scope and receipt status SHALL distinguish pass, fail, explicit unsupported, unqualified and infra-cancelled
- **AND** only actual execution and matching immutable evidence count for acceptance; failures SHALL not trigger automatic release or downstream patches
#### Scenario: Upstream defect and independent closure
- **GIVEN** a reproducible owned-library defect from the lab
- **WHEN** remediation occurs
- **THEN** the owning library SHALL receive the regression and fix, and the lab SHALL retest the actual published corrected package before closure; no permanent lab/consumer workaround SHALL hide it
