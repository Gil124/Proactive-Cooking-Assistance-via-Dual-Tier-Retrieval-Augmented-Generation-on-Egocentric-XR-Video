# E175 — *when* by a recipe-free matching rule on the ACTION log

42 usable author onsets; the rule answered from the log for 30, the reader for the rest. Objective, one annotator.

## Part B (26, primary): hits within τ s

| Answer | 1 s | 2 s | 3 s | 5 s | 10 s | median signed s |
|---|---|---|---|---|---|---|
| matching rule on the log (E175) | 1 | 1 | 2 | 5 | 6 | -7.3 |
| K2 v3 reader (dev38_clean bitsw) | 3 | 3 | 4 | 9 | 9 | +0.6 |

## All 42: hits within τ s

| Answer | 1 s | 2 s | 3 s | 5 s | 10 s | median signed s |
|---|---|---|---|---|---|---|
| matching rule on the log (E175) | 1 | 2 | 3 | 8 | 11 | -6.1 |
| K2 v3 reader (dev38_clean bitsw) | 5 | 6 | 8 | 14 | 16 | +0.6 |

Part B: 3 s 2 vs 4, 10 s 6 vs 9; videos win / loss / tie 0 / 3 / 10; sign-flip p = 0.250.

Rule (EXPERIMENTS.md E175, fixed before): the rule dates better than the reader if it has more hits at 3 and 10 s with p < 0.05: not met.
