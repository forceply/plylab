# Typed query missing-facts differential
Qualified exact source f98eb0e01189068bd0bfd2046f98fb17ec57e7c9, hosted [bounded smoke 52726578566](https://github.com/forceply/plylab/actions/runs/52726578566) job 163185258270. Strict OpenSpec and runner both passed. Extended scheduled-only job skipped on this branch. Storage 52726578683, multi-record CB 52726578591, rich CB 52726578559, scaffold 52726578622 and current cohort 52726578544 also succeeded at that exact source.

The independently authored eight-game PGN has two distinct missing rating representations, explicit unknown and absent. Native PgnVault 0.4.1, PlyByte 0.4.0 and ScidVault 0.3.1 returned identical ordered IDs and exact counts on eight paginated predicates each. In particular NOT(WhiteElo>=2400) returned only game 3, not either unknown game [4,6]; a compound position predicate also preserved three-valued logic. Each driver refused a mismatched cursor, pre-cancelled request and invalid leaf hidden in a true OR. The independent python-chess 1.11.2 oracle rejected a planted unknown-as-false bug.

Downloaded the complete hosted adversarial-smoke artifact, verified all 24 entries against its SHA256SUMS, reran the independent source-derived oracle against the native receipt and compared output byte-for-byte. Relevant actual files retained here. original-artifact-SHA256SUMS identifies the original full artifact, including other previously qualified files not copied here. No private data, mid-query cancellation, unsupported storage facts, cross-driver cursor interchange or performance claim.

Commands:
```sh
gh run download 52726578566 -R forceply/plylab -n adversarial-smoke -D /path/to/fresh-receipt
(cd /path/to/fresh-receipt && sha256sum -c SHA256SUMS)
python scripts/query_facts_oracle.py fixtures/cases/query-missing-facts-001.pgn /path/to/fresh-receipt/query-facts-native.json
```
