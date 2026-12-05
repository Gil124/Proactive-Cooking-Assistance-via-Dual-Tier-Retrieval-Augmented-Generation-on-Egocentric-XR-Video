# FU25: the omission-alert look as a contrast (A: the missing step, B: what the fine log shows), CaptainCook4D dev

65 alerts (32 true), 230 min; truth objective (annotated starts).

| Wording | FU16: true kept, false / 10 min, AUROC | FU25: true kept, false / 10 min, AUROC | better |
|---|---|---|---|
| 1 | 26, 0.22, 0.933 | 24, 0.30, 0.842 | no |
| 2 | 22, 0.26, 0.900 | 23, 0.65, 0.756 | no |
| 3 | 26, 0.13, 0.934 | 20, 0.43, 0.803 | no |

Rule (EXPERIMENTS.md FU25, fixed before): in ≥ 2 of 3 wordings more true alerts kept at no more false alerts per 10 min than FU16's look: not met (0 of 3).

Reported (pre-registered): moments and the three-wording mean (23 moments, FU21's definition).

| Arm | true kept | false / 10 min | AUROC | moments caught | by true alerts |
|---|---|---|---|---|---|
| FU25 wording 1 | 24 | 0.30 | 0.842 | 10 / 23 | 7 |
| FU25 wording 2 | 23 | 0.65 | 0.756 | 10 / 23 | 8 |
| FU25 wording 3 | 20 | 0.43 | 0.803 | 8 / 23 | 6 |
| FU25 mean of three | 22 | 0.26 | 0.830 | 10 / 23 | 7 |
| FU19 (FU16 mean of three) | 27 | 0.30 | 0.937 | 10 / 23 | 7 |
