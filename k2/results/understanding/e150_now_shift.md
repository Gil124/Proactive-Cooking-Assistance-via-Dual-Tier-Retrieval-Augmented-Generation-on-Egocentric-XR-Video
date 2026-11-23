# E150 — *now* by rule, the fine log read 4 s after the asked time (the trailing average's delay)

161 *now* questions, 14 dev videos; scored by the 9B judge (model-judged). The shift changed 15 answers; fell back to the reader for 0. Objective companion: exact sub-step 99 / 161 (61.5%) vs E102's rule 93 / 161 (57.8%).

| Answer | *now* (judged) |
|---|---|
| rule at t + 4 s (E150) | 66.8% |
| rule at t (E102, stored) | 62.4% |

Shift − E102: +4.3 (95 % interval, videos resampled: +0.0 … +9.0).

Rule (EXPERIMENTS.md E150, fixed before): adopt the shift if shift − E102 ≥ +4 points with the interval excluding 0 and the exact sub-step share not lower: not met.
