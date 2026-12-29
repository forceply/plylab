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

The initial implementation proposal is [establish-ecosystem-correctness-harness](openspec/changes/establish-ecosystem-correctness-harness/proposal.md). The accompanying design, specification and task checklist define the intended gates; **the initial scaffold validates OpenSpec and manifest integrity only**, not yet the proposed correctness or performance matrix.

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
