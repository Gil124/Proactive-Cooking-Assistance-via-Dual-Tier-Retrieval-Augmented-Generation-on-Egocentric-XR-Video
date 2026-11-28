# E187 — smaller images per look (4B, every 4 s, HD-EPIC)

12 videos.

| Image | s / look (median) | F1 1 s | F1 3 s | F1 5 s |
|---|---|---|---|---|
| 448 × 448 | 2.33 | 0.066 | 0.148 | 0.193 |
| 320 × 320 | 2.00 | 0.062 | 0.143 | 0.192 |
| 224 × 224 | 1.88 | 0.051 | 0.131 | 0.181 |

Rule (EXPERIMENTS.md E187, fixed before): a smaller image replaces 448 × 448 if its time per look is ≥ 25 % lower and the lower end of its F1-at-3-s difference interval (per video) is ≥ −0.02:
- 320: time -14%, F1 -0.004 (-0.018 … +0.008), p = 0.564: not met
- 224: time -19%, F1 -0.010 (-0.023 … +0.005), p = 0.209: not met
