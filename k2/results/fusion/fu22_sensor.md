# FU22: K2's newest look on CaptainCook4D dev as a recipe-step sensor (fu22; FU2 arm B labels; objective)

FU6b's requirement for word-based recipe alerts: s ≤ 0.25, q ≤ 0.04.

| Log | videos | calls | silent s | wrong w | spurious q |
|---|---|---|---|---|---|
| K2 v3 (dev38_clean), all | 14 | 2759 | 0.637 | 0.358 | 0.072 |
| K2 v3 (dev38_clean), K1-clean (no 22_41) | 13 | 2663 | 0.644 | 0.357 | 0.069 |
| newest look (E207 live), all | 14 | 7406 | 0.653 | 0.230 | 0.045 |
| newest look (E207 live), K1-clean (no 22_41) | 13 | 7152 | 0.665 | 0.235 | 0.043 |

Per-video differences, newest − K2 v3 (bootstrap 95 %):
- s: +0.084 (-0.010 … +0.212), 12 videos
- w: -0.113 (-0.175 … -0.045), 10 videos
- q: -0.061 (-0.098 … -0.028), 14 videos

FU4's detectors (13 K1-clean videos, synthetic deletions and swaps; FU4 assumes one call per 4 s, so the newest look's log is cut to the first look in each 4 s; recall within 60 s / false alerts per 10 min / precision; FU4's rule: ≥ 50 % / ≤ 1 / ≥ 70 %):

| Log | Detector | recall | false / 10 min | precision |
|---|---|---|---|---|
| K2 v3 (dev38_clean) | raw | 60% | 2.20 | 22% |
| K2 v3 (dev38_clean) | raw 3-of-4 | 42% | 0.84 | 33% |
| K2 v3 (dev38_clean) | raw 3-of-4, parent seen twice | 52% | 1.30 | 28% |
| newest look, 4 s grid | raw | 57% | 2.01 | 16% |
| newest look, 4 s grid | raw 3-of-4 | 46% | 0.70 | 32% |
| newest look, 4 s grid | raw 3-of-4, parent seen twice | 63% | 1.05 | 32% |

Rule (EXPERIMENTS.md FU22, fixed before): s falls (interval below 0) and q does not rise (upper end ≤ +0.01): not met.
