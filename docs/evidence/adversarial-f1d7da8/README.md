# Independent adversarial differential qualification

**PASS**, exact source revision `f1d7da8ecc06a68cc95a5b71ecde75bb75e31bdc`. Hosted [adversarial 52632683699](https://github.com/forceply/plylab/actions/runs/52632683699) both jobs green: smoke 162874731803, extended 162874731336. Existing [current cohort 52632683705](https://github.com/forceply/plylab/actions/runs/52632683705) and [scaffold/previous cohort 52632683637](https://github.com/forceply/plylab/actions/runs/52632683637) also passed all jobs.

The complete raw outputs are in the hosted artifacts. This directory retains selected machine-readable results and the complete original SHA256SUMS manifests (these describe the original artifact contents, including files not copied here). The original downloaded artifact SHA256SUMS were independently verified in full. Raw Rust and JS rules observations were compared exactly outside the producing CI; transitions, query and timing summaries, malformed and planted controls were checked directly.

| Coverage | Smoke | Extended |
|---|---:|---:|
| Positions | 54 | 614 |
| Complete legal transitions | 1,346 | 18,802 |
| Rich native/WASM PGN games | 8 | 8 |
| Malformed native PGN cases rejected | 9 | 9 |
| Planted negative controls rejected | 3 | 3 |
| Cross-driver query source games | 8 | 8 |
| Official Scid independent source and reopen | Not run | 8/8 each |

Every legal transition agreed with the independent pinned Python API oracle for canonical UCI, SAN, moves2, resulting position, en-passant, clocks and check. Native and JS Board96 and FEN representations agreed exactly. Rich PGN common tree/NAG/start/result projections were independently checked, with separate direct source-grounded before/after/initial attachment assertions. Native strict malformed cases all rejected and 161-byte raw passthrough preserved BOM/CRLF/gaps/fake headers exactly.

All three native drivers agreed with independent reference ordinal IDs, exact page totals, metadata and transposition/position query results and opening continuation counts; an unsupported SI4 unfinished-score distinction was rejected before publishing a destination. The extended job separately built official Scid at commit `4a0d935680980ef135db089d7292bac18f76b1ca` through the public executable/Tcl boundary, created SI4 independently, queried it through ScidVault and independently exported both the official and ScidVault-created SI4. Eight games on both directions matched the source semantic projection. No restricted implementation code or bundled database was copied, read for implementation, linked to ForcePly or redistributed.

## Equivalent warm legal UCI generation diagnostic

614 positions, every full ordered legal set equal across all three engines; output digest `04b5d05e1b09046feb2f91a482fe8f466f597b678a26a6068074123b901b6aa1`. Seven warmed in-process timing samples per engine (raw retained). Medians: GigaChess Rust 0.865 ms; GigaChess JS 3.320 ms; python-chess 22.347 ms. Board setup, startup, SAN, Board96 and serialization were excluded equally. These are unpaired single-run diagnostic absolute times, separate language runtimes, not proof of universal superiority, or statistically significant release gains. No comparison of mismatched database operations.

No production correctness defect was discovered in this scoped lane. Codec/resource cancellation, complete history/repetition, all physical driver format revisions, broad independent competitor query benchmarks and real-device AT remain separate qualification work. Existing 25K/10M qualification is unaffected.
