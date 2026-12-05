# E214: E200's skip rule on the proposed look (E204's looks, 39 dev videos; objective)

| Arm | looks kept | GPU share | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|---|
| all looks (every 2 s) | 100% | 90% | 0.268 | 0.079 | 0.132 |
| skip rule (E200, G 4 s) | 70% | 63% | 0.255 | 0.081 | 0.132 |
| evenly, same number | 70% | 63% | 0.235 | 0.068 | 0.124 |
| every other look (every 4 s) | 50% | 45% | 0.214 | 0.054 | 0.114 |

Per-video differences of F1 above chance:
- skip rule (E200, G 4 s) − evenly, same number, τ 1 s: +0.013 (+0.007 … +0.018)
- skip rule (E200, G 4 s) − evenly, same number, τ 3 s: +0.008 (-0.002 … +0.018)
- skip rule (E200, G 4 s) − all looks (every 2 s), τ 1 s: +0.001 (-0.004 … +0.006)
- skip rule (E200, G 4 s) − all looks (every 2 s), τ 3 s: +0.000 (-0.008 … +0.009)
- skip rule (E200, G 4 s) − every other look (every 4 s), τ 1 s: +0.026 (+0.017 … +0.036)
- skip rule (E200, G 4 s) − every other look (every 4 s), τ 3 s: +0.018 (+0.008 … +0.029)

Rule (EXPERIMENTS.md E214, fixed before): the skip rule carries over to the proposed look if skip − evenly at 3 s has an interval above 0: not met.
