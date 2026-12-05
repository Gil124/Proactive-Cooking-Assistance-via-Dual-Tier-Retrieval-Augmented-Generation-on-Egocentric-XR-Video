# FU19: the omission-alert look as a prompt ensemble (FU16's stored P(yes); CaptainCook4D dev; objective truth)

65 alerts (32 true), 230 min of video; raw detector 1.43 false / 10 min. Threshold held out by video (FU16).

| Arm | kept | true kept (of 32) | false / 10 min | precision | AUROC | FU13's rule |
|---|---|---|---|---|---|---|
| wording 1 alone (FU16) | 31 | 26 (81%) | 0.22 | 84% | 0.933 | met |
| wording 2 alone (FU16b) | 28 | 22 (69%) | 0.26 | 79% | 0.900 | not met |
| wording 3 alone (FU16c) | 29 | 26 (81%) | 0.13 | 90% | 0.934 | met |
| mean of the three wordings (FU19) | 34 | 27 (84%) | 0.30 | 79% | 0.937 | met |
| B: Batch-Calibrated mean logit (reported) | 37 | 29 (91%) | 0.35 | 78% | 0.938 | met |
| pair 1+2 | 34 | 27 (84%) | 0.30 | 79% | 0.932 | met |
| pair 1+3 | 30 | 26 (81%) | 0.17 | 87% | 0.936 | met |
| pair 2+3 | 40 | 29 (91%) | 0.48 | 72% | 0.934 | met |

Rule (EXPERIMENTS.md FU19, fixed before): the three-wording mean meets FU13's rule and ≥ 2 of 3 pairs do: met.
