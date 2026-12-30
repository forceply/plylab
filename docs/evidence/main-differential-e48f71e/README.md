# Owner-approved canonical main qualification

Canonical main was fast-forwarded from 0e45d1343bf108a4916a48a9b16777f2b4a4d25d to **e48f71e04f9dd588140d57d0eec1e9467fe4e215** after owner approval. This preserves all independent normal merge histories, exact four-lane qualified source 324020d5d5afc2629ec03979bac71131a7e6cae9 and durable integration receipt 0c73e182932711e7e3865f000a08612012774b2f as ancestors. The only change from that receipt to canonical main was the owner-review OpenSpec task text; no tests, workflow steps, package identities, fixtures or runtime changed. No force push or unrelated publication.

All ten exact main workflows passed, including all four required new lanes:

- [Partial tournament observations 52788464108](https://github.com/forceply/plylab/actions/runs/52788464108)
- [CC0 opening transpositions 52788464156](https://github.com/forceply/plylab/actions/runs/52788464156)
- [Exhaustive Chess960 52788464267](https://github.com/forceply/plylab/actions/runs/52788464267), actual x64 and ARM64 both
- [Official SI4/SI5 typed query 52788464140](https://github.com/forceply/plylab/actions/runs/52788464140)

All six shared guards: [scaffold 52788464119](https://github.com/forceply/plylab/actions/runs/52788464119), [current cohort 52788464107](https://github.com/forceply/plylab/actions/runs/52788464107), [adversarial 52788464077](https://github.com/forceply/plylab/actions/runs/52788464077), [rich storage 52788464176](https://github.com/forceply/plylab/actions/runs/52788464176), [CBVault multi 52788464248](https://github.com/forceply/plylab/actions/runs/52788464248), [CBVault rich 52788464159](https://github.com/forceply/plylab/actions/runs/52788464159). Exact job-level outcomes in workflow-results.json; intentionally out-of-scope extended jobs remain skipped, not passed.

## Independent exact artifact requalification

All five actual canonical-main ZIP artifacts downloaded directly, their sizes and outer SHA256 verified, every internal raw checksum verified, exact source e48f71e in all five environment receipts. All four partial-room and five opening semantic payloads byte-identical to their independent original raw evidence. Both Chess960 architecture results each ten complete semantic files byte-identical, with full native/JS deep equality independently repeated. Official SI4/SI5 source, both official exports, native, oracle, generation and pinned Scid revision exactly match independently qualified original receipt; rebuilt executable and physical family hash receipts also matched. Separate pinned Python verification of the newly downloaded official Scid output was rerun locally and reproduced exact oracle JSON. All payload identities retained here; unchanged raw payloads stored once in their original lane evidence directories. See [expanded combined qualification](../combined-differential-324020d/README.md) for scope, data provenance, exact metrics and reproduction.

This is the post-main receipt-only successor. Named OpenSpec changes remain active because the preserved lane CI workflows validate them by exact name; archival would alter live CI requirements and is not needed for this acceptance. No test or workflow changes were made to attach this receipt. No library publication, timing claim, SI5 writer claim or live-provider qualification.
