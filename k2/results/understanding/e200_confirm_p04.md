# E200 confirmation on P04 (18 videos): skip unchanged dense looks, longest gap 4 s (objective)

Looks kept: 70% of the dense looks. Against evenly dropping the same number of looks per video.

| Measure | skip with gap | even | per-video difference (95 % interval), p |
|---|---|---|---|
| F1 at 3 s | 0.145 | 0.133 | +0.012 (+0.002 … +0.023), p = 0.041 |
| actions ≥ 2 s seen | 88.8 % | 87.5 % | +0.013 (-0.022 … +0.043), p = 0.478 |
| actions seen early | 52.4 % | 48.9 % | +0.035 (+0.013 … +0.056), p = 0.008 |
| steps seen | 92.1 % | 92.5 % | -0.004 (-0.040 … +0.028), p = 0.936 |
| steps seen early | 70.9 % | 78.8 % | -0.079 (-0.159 … +0.001), p = 0.092 |

Rule (EXPERIMENTS.md E200, fixed before): F1 interval above 0, and lower ends ≥ −0.05 for steps seen and actions ≥ 2 s seen: met.
