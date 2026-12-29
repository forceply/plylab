# Exact PR #2 benchmark confirmation and repeated measurements
Both additional bounded actual six-pair runs passed: [candidate push 52628263952](https://github.com/forceply/plylab/actions/runs/52628263952) at c161b3f3869af8fd5a93a8440d880d4e89c8c6ac and [PR synthetic merge 52628273302](https://github.com/forceply/plylab/actions/runs/52628273302) at 2c8366e6506ce11fa4cdccf18b84bbee6855602e. Both have exact tree 538ee8dbc05075867096f248ec45248c08cfa2e0, also canonical main merge d44f2c2255ffc93a9a12f1ef319a2f6508a83717. All 10 candidate and PR checks green. Original [primary qualification](../paired-25k-372f549/README.md) remains immutable.

Independently downloaded both ZIP archives, checked GitHub SHA256 metadata, every inner checksum, 24 additional actual trial hashes, 360 warm query sample sets, exact typed digest and canonical export bytes, source missing-rating 34/18 and independent complete normalized tree digest. Recomputed paired medians and log-ratio confidence intervals from raw. Do not pool unlike hosted hardware allocations.

| Matched stage | Candidate repeat | PR repeat |
|---|---:|---:|
| Canonical PGN write+flush | 420.340 → 368.016 ms, **1.146× [1.138,1.153]** | 260.529 → 222.686 ms, **1.216× [1.154,1.281]** |
| Entire qualification process | 5.000 → 4.975 s, 1.002× [.989,1.014] | 3.245 → 3.195 s, 1.013× [.994,1.033] |
| Warm count + first ordered IDs | 416 → 436 ns, .968× [.929,1.010] | 241 → 255.5 ns, .966× [.901,1.037] |
| Exact e4 page | 631.770 → 631.715 µs, .999× [.991,1.007] | 457.387 → 448.539 µs, 1.007× [.971,1.045] |
| Peak RSS | 326160 → 326170 KiB | 326184 → 326162 KiB |

The initial primary export 1.165× gain reproduced across both placements. Whole-process overall improvement and initial relative counted-page deficit were inconclusive across both additional placements. Report all three separately, retain adverse observations. No universal faster or zero-regression claims, no extrapolation to large datasets or alternative engine comparisons. These results qualify **benchmark reproducibility and scoped workflow evidence**, not package publication.
