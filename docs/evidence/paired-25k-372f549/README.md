# Independent 25K paired current/previous released-cohort receipt
Exact runtime benchmark suite [372f549](https://github.com/forceply/plylab/tree/372f549b42a6a2940a0619fbec57a49c10e2cd90), actual [run 52626794576](https://github.com/forceply/plylab/actions/runs/52626794576) succeeded. Downloaded artifact ZIP SHA256 b0671a927b2df7f78ad97957d9eee78f31add720f20ff7917dc80c540c1c5d1a matches GitHub metadata; every original inner SHA256SUMS verified. Independently recomputed 12 trial identities, ordered 6 alternating AB/BA pairs, 180 warm sample sets, stage medians and paired log-ratio Student-t 95% intervals; independently computed per-block nearest-rank p95 (15 samples each). All raw results retained. No platform extrapolation.
## Matched outputs
25000 actual CC0 public games, 1,658,987 plies, exact input SHA faedd63d0ab81187c32216e5095e1d9f448fdd4af98931d76db8c7e2b3ad16ea. All 12 trials full typed Game digest 4b897ea6b67cf51db2049a118111b1938ae0b8fc81d323e0901bd8646a0bc62a; exact ordered counted page, position and opening outputs; canonical PGN export each 19,038,498 bytes, SHA 11e7a7ddd5a53bef4fd65128bff2c0b68a30d5f699070dd795cd6774b8d41271. Independent python-chess source and both first exports complete tree equality (canonical projection SHA 4aa28f9e549ed2de72f919ee77d44f46febe537fa3cc9a0bf5147ba3e80f053f); later export bytes identical. Only the specifically verified 34 BlackElo and 18 WhiteElo literal '?' source tags normalize to missing, per both owning published PgnVault APIs; see [original independent diagnostic](../paired-25k-rating-normalization/README.md). Independent negative tests reject numeric ratings (including 0), unrelated '?' tags, scores, moves and annotations.
## Practical measured results
Previous = PlyByte 0.3.0 / PgnVault 0.3.2 / GigaChess 0.6.0. Current = PlyByte 0.4.0 / PgnVault 0.4.1 / GigaChess 0.6.1. Both: current ChessDB 0.5.0. Single x64 hosted runner, same release builds and workload. Median across six trials; speedup is paired geometric previous/current, not ratio of medians. Interval crossing 1 is inconclusive.

| Stage | Previous | Current | Paired speedup [95% CI] |
|---|---:|---:|---:|
| Entire qualification process | 4.400s | 4.174s | 1.047 [0.888,1.235] |
| Compact create and import | 850.89ms | 646.74ms | 1.203 [0.585,2.473] |
| Separate Balanced index build | 1557.05ms | 1558.75ms | 1.004 [0.987,1.021] |
| Full owned read + digest | 361.64ms | 358.47ms | 1.013 [1.003,1.022] |
| Canonical PGN write + flush | 336.08ms | 287.46ms | 1.165 [1.142,1.188] |
| Explicit file fsync | 59.95ms | 57.83ms | 1.048 [0.635,1.731] |
| Warm count + first page IDs | 356ns | 385ns | 0.913 [0.870,0.958] |
| Warm exact e4 page | 511.72µs | 509.09µs | 1.009 [0.992,1.026] |
| Opening prepare | 950.43µs | 953.15µs | 0.996 [0.989,1.003] |
| Ordinary opening rows | 3.925ms | 4.109ms | 0.957 [0.895,1.022] |
| Ordinary opening statistics | 5.028ms | 5.377ms | 0.944 [0.865,1.031] |
| Peak RSS | 326178KiB | 326136KiB | 1.000 [0.9997,1.0005] |
| Physical .pbyte bytes | 23,658,496 | 23,658,496 | 1.000 |

Full process includes explicit admission, independent-output preparation and checksum work rather than app UI latency; individual timings separate CPU and storage, OS page cache uncontrolled. Export write+flush has confirmed ~1.165x speedup; file fsync and overall process improvement inconclusive. Owned read+digest modest confirmed improvement; warm counted ID page has confirmed ~29ns adverse median, negligible in absolute terms here, not silently waived. Query p95 per-block median counted page 1.653→2.229µs, paired .763 [ .496,1.173 ] inconclusive; e4 523.282→520.323µs paired .967 [.871,1.073]; prepared count .551→.717µs paired .790 [.595,1.050]; prepared stats 3.431→3.415ms paired1.003 [.952,1.055]. No universal speed or zero-regression claim. One actual 25K corpus only. Larger 100K, 1M and 10M workflows remain separate; no data files committed. This proves the paired harness is reproducible and meaningful, not overall package release acceptance.
