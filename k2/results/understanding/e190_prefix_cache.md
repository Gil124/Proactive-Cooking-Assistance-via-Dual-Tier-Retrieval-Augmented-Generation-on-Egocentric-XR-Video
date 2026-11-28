# E190: reuse the fixed part of the prompt between looks (4B, every 4 s, 448 × 448, HD-EPIC)

39 videos. Objective (timings and timed actions).

| Prompt | s / look (median) | F1 1 s | F1 3 s | F1 5 s |
|---|---|---|---|---|
| K2 v3 (item list first) | 2.34 | 0.059 | 0.139 | 0.187 |
| instructions first, reused, format restated | 1.82 | 0.055 | 0.139 | 0.187 |

Reuse check: 16 / 20 looks give identical text with and without the reuse.

Rule (EXPERIMENTS.md E190, fixed before): the reordered, reused prompt replaces K2 v3's if its median time per look is ≥ 25 % lower and the lower end of the per-video F1-at-3-s difference interval is ≥ −0.02.
- time -22%, F1 +0.005 (-0.007 … +0.017), p = 0.457: not met
