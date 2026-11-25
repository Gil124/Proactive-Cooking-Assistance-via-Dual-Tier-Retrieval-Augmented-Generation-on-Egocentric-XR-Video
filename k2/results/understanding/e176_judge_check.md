# E176 — the *now* judges against the author's E102 ticks

78 author-labelled answers (39 clips × rule and reader; unsure clips left out). Right by the judge = score ≥ 1 (strict: = 2). Objective comparison with one annotator.

| Judge | scored | agreement (≥ 1) | κ (≥ 1) | agreement (= 2) | κ (= 2) | judge says right / author says right |
|---|---|---|---|---|---|---|
| 9B (E102; reader's family) | 78 | 79% | 0.59 | 90% | 0.79 | 40 / 30 |
| 4B (E102b; reader's family) | 77 | 62% | 0.30 | 86% | 0.70 | 53 / 30 |
| Gemma 4 E4B (other family; E176) | 78 | 76% | 0.51 | 82% | 0.61 | 39 / 30 |

## *Now* on all 161 under each judge (score / 2, as E102)

| Judge | rule | reader | rule − reader (95 % interval, videos resampled) |
|---|---|---|---|
| 9B (E102; reader's family) | 62.4% | 31.4% | +31.1 (+22.3 … +40.7) |
| 4B (E102b; reader's family) | 66.8% | 43.5% | +23.3 (+13.5 … +33.6) |
| Gemma 4 E4B (other family; E176) | 58.1% | 20.8% | +37.3 (+29.1 … +46.0) |

## Prediction-powered estimate (judge: Gemma 4 E4B (other family; E176); reported, not tested)

- rule: judge 59.6%; author on the 39 51.3%; PPI 54.5% (the review page's sample, not a uniform draw of the 161).
- reader on e100c_fine: judge 30.4%; author on the 39 25.6%; PPI 12.5% (the review page's sample, not a uniform draw of the 161).

Rule (EXPERIMENTS.md E176, fixed before): the other-family judge replaces the 9B for *now* if its κ (≥ 1) is at least the 9B's and ≥ 0.40: 0.51 vs 0.59: not met.
