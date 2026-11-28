# E189: reuse the fixed part of the prompt between looks (4B, every 4 s, 448 × 448, HD-EPIC)

12 videos. Objective (timings and timed actions).

| Prompt | s / look (median) | F1 1 s | F1 3 s | F1 5 s |
|---|---|---|---|---|
| K2 v3 (item list first) | 2.32 | 0.062 | 0.145 | 0.193 |
| instructions first, reused | 1.66 | 0.055 | 0.131 | 0.169 |

Reuse check: 16 / 20 looks give identical text with and without the reuse.

Rule (EXPERIMENTS.md E189, fixed before): the reordered, reused prompt replaces K2 v3's if its median time per look is ≥ 25 % lower and the lower end of the per-video F1-at-3-s difference interval is ≥ −0.02.
- time -28%, F1 -0.012 (-0.033 … +0.010), p = 0.310: not met
