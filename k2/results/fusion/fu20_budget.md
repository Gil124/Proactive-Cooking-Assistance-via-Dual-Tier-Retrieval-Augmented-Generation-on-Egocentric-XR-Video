# FU20: omission-alert look with a Learn-then-Test false-alert budget (CaptainCook4D dev; truth objective)

65 alerts (32 true), 230 min. Budget α = 0.25 false alerts / 10 min (1.5 per hour), bound at 90%, exact Poisson; per held-out video, fitted on the others.

| Score, threshold rule | true kept (of 32) | false / 10 min | false / hour | videos over budget | thresholds (range) |
|---|---|---|---|---|---|
| mean of the three wordings (FU19 score), budget (LTT) | 21 (66%) | 0.13 | 0.8 | 3 of 14 | 0.477 … 0.545 |
| mean of the three wordings (FU19 score), balanced acc. (FU16) | 27 (84%) | 0.30 | 1.8 | 7 of 14 | 0.225 … 0.364 |
| wording 1 alone, budget (LTT) | 22 (69%) | 0.13 | 0.8 | 3 of 14 | 0.329 … 0.518 |
| wording 1 alone, balanced acc. (FU16) | 26 (81%) | 0.22 | 1.3 | 5 of 14 | 0.239 … 0.312 |
| wording 2 alone, budget (LTT) | 20 (62%) | 0.13 | 0.8 | 3 of 14 | 0.495 … 0.552 |
| wording 2 alone, balanced acc. (FU16) | 22 (69%) | 0.26 | 1.6 | 6 of 14 | 0.407 … 0.550 |
| wording 3 alone, budget (LTT) | 20 (62%) | 0.09 | 0.5 | 2 of 14 | 0.358 … 0.516 |
| wording 3 alone, balanced acc. (FU16) | 26 (81%) | 0.13 | 0.8 | 3 of 14 | 0.341 … 0.361 |

Rule (EXPERIMENTS.md FU20, fixed before): three-wording mean with the budget threshold, false / 10 min ≤ 0.25 (0.13) and ≥ 75 % of true alerts kept (66%): not met.

Videos over budget: a single false alert in a short video exceeds 0.25 / 10 min; the bound is on the rate pooled over videos, not per video.
