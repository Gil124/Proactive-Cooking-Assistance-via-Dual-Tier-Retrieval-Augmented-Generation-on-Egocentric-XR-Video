# FU29: parent step seen in two windows (second-highest window P(yes)), CaptainCook4D dev; truth objective

65 alerts (32 true), 230 min.

| Wording | FU16: true kept, false / 10 min, AUROC | FU29 | better | random non-highest window: draws with gain ≥ FU29's (of 500) | met |
|---|---|---|---|---|---|
| 1 | 26, 0.22, 0.933 | 26, 0.35, 0.933 | no |  | not met |
| 2 | 22, 0.26, 0.900 | 22, 0.22, 0.912 | no |  | not met |
| 3 | 26, 0.13, 0.934 | 24, 0.30, 0.956 | no |  | not met |

Rule (EXPERIMENTS.md FU29, fixed before): ≥ 2 of 3 wordings better than FU16 and beating random windows in ≥ 95 % of draws: not met (0 of 3).

Moments (23, FU21's definition):

| Arm | true kept | false / 10 min | AUROC | moments caught | by true alerts |
|---|---|---|---|---|---|
| FU19 (mean of three, highest window) | 27 | 0.30 | 0.937 | 10 / 23 | 7 |
| FU29 mean of three (second-highest) | 31 | 0.39 | 0.944 | 12 / 23 | 9 |
