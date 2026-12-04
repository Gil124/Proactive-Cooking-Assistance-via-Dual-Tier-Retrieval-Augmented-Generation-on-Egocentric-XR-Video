# E209: the 2B observer in K2's newest form, live, against the 4B (39 dev videos; objective)

Median look: 4B 1.81 s, 2B 0.98 s. GPU share = look time ÷ median spacing between looks.

| Arm | looks / video | GPU share | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|---|
| 4B whenever free (E207) | 589 | 100% | 0.278 | 0.090 | 0.134 |
| 2B whenever free | 1120 | 98% | 0.276 | 0.071 | 0.105 |
| 4B every 4 s | 225 | 36% | 0.188 | 0.044 | 0.105 |
| 2B every 2.2 s (same GPU share as 4B every 4 s) | 390 | 35% | 0.215 | 0.047 | 0.084 |
| 2B every 4 s | 252 | 23% | 0.174 | 0.035 | 0.070 |
| 4B every 8 s | 125 | 21% | 0.136 | 0.026 | 0.067 |

Per-video differences of F1 above chance (2B − 4B):
- 2B whenever free − 4B whenever free (E207), τ 1 s: -0.018 (-0.030 … -0.006)
- 2B whenever free − 4B whenever free (E207), τ 3 s: -0.029 (-0.043 … -0.017)
- 2B every 2.2 s (same GPU share as 4B every 4 s) − 4B every 4 s, τ 1 s: +0.003 (-0.009 … +0.015)
- 2B every 2.2 s (same GPU share as 4B every 4 s) − 4B every 4 s, τ 3 s: -0.020 (-0.043 … -0.002)
- 2B every 4 s − 4B every 4 s, τ 1 s: -0.009 (-0.020 … +0.002)
- 2B every 4 s − 4B every 4 s, τ 3 s: -0.035 (-0.056 … -0.017)

2B live: newest frame 0.14 s old when a look starts (median).

Rule (EXPERIMENTS.md E209, fixed before): (a) the 2B can replace the 4B when both run whenever free if the lower end of 2B − 4B at 3 s is ≥ −0.02: not met. (b) At the same GPU share as the 4B every 4 s, the 2B is better if its interval is above 0, no worse if the lower end is ≥ −0.02: worse.
