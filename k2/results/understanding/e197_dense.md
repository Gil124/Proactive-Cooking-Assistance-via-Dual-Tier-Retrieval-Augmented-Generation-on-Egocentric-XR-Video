# E197: denser looks end to end (4B, 448, 39 HD-EPIC dev videos; objective)

| Arm | looks / video | s / look (median) | F1 1 s | F1 3 s | F1 5 s |
|---|---|---|---|---|---|
| K2 v3 (every 4 s, 3 s minimum) | 272 | 2.34 | 0.059 | 0.139 | 0.187 |
| dense (every 2 s, reused prompt, no minimum) | 544 | 1.83 | 0.087 | 0.172 | 0.219 |
| dense run, every other look (no minimum) | 272 | 1.83 | 0.057 | 0.140 | 0.186 |

Per-video F1 at 3 s, paired differences:
- dense (every 2 s, reused prompt, no minimum) − K2 v3 (every 4 s, 3 s minimum): +0.039 (+0.026 … +0.052), p = 0.000
- dense run, every other look (no minimum) − K2 v3 (every 4 s, 3 s minimum): +0.002 (-0.012 … +0.017), p = 0.782
- dense (every 2 s, reused prompt, no minimum) − dense run, every other look (no minimum): +0.037 (+0.025 … +0.049), p = 0.000

Rule (EXPERIMENTS.md E197, fixed before): dense replaces K2 v3's schedule if (a) dense − K2 v3 has an interval above 0: met; and (b) its median look time is ≤ 2.0 s, so it can keep up live on this laptop: 1.83 s, met.
