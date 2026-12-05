# FU26: omission alerts wait for their trigger to last k s, with FU19's look (CaptainCook4D dev; truth objective)

65 raw alerts (32 true at k = 0), 230 min; FU21's 23 critical moments. Chosen k per held-out video: 16_10 0, 16_17 0, 16_3 0, 16_40 0, 16_44 0, 22_13 0, 22_137 0, 22_2 0, 22_21 0, 22_26 0, 22_30 0, 22_31 0, 22_37 0, 22_41 0.

| Arm | kept | true | false / 10 min | precision | moments by true alerts (of 23) | median delay (s) |
|---|---|---|---|---|---|---|
| FU19 (k = 0, look only) | 34 | 27 | 0.30 | 79% | 7 | 0 |
| FU26 (k and look, held out) | 34 | 27 | 0.30 | 79% | 7 | 0 |
| fixed k = 3, FU19's look threshold (reported) | 34 | 27 | 0.30 | 79% | 7 | 3 |
| fixed k = 6, FU19's look threshold (reported) | 28 | 22 | 0.26 | 79% | 5 | 6 |
| fixed k = 12, FU19's look threshold (reported) | 11 | 6 | 0.22 | 55% | 3 | 12 |

Rule (EXPERIMENTS.md FU26, fixed before): fewer false alerts at ≥ as many true, or more true at ≤ false, against FU19: not met.
