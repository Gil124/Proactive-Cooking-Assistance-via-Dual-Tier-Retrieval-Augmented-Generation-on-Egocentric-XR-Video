# E91 — likelihood read for presence and error questions (9B, one question per call, full log)

AUROC of the 0–100 likelihood vs gold; balanced accuracy at the threshold chosen on the other 13 videos, against E84's yes/no answers on the same questions. 95 % intervals: 2,000 resamples of the 14 videos (seed 0).

| Memory | Type | AUROC (95 %) | balanced acc., likelihood LOVO | E84 yes/no | difference (95 %) | robust |
|---|---|---|---|---|---|---|
| e70_dense_step | presence | 0.49 (0.44 … 0.55) | 44.3% | 50.0% | -5.7 (-9.3 … -2.1) | yes |
| e70_dense_step | error | 0.59 (0.54 … 0.65) | 58.5% | 54.3% | +4.3 (-2.0 … +10.4) | no |
| dev38_clean | presence | 0.52 (0.48 … 0.56) | 52.1% | 53.6% | -1.4 (-3.6 … +0.0) | no |
| dev38_clean | error | 0.53 (0.48 … 0.60) | 48.9% | 55.3% | -6.4 (-13.0 … +0.0) | no |

Rule (EXPERIMENTS.md E91, fixed before): (i) presence signal if AUROC ≥ 0.65 with the interval's lower bound > 0.5 on e70_dense_step; (ii) adopt the likelihood read for presence if its LOVO balanced accuracy − E84's > 0 with the interval excluding 0. Error reported the same way.
