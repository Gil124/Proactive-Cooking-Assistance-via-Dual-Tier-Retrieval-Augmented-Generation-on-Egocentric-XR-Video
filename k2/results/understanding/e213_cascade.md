# E213: the 2B first, the 4B when the 2B is unsure (39 dev videos, E204's grid, a look every 2 s; objective)

2B look 0.97 s, 4B look 1.81 s (E204). Compute is the GPU time per look against the 4B alone; the 4B answers are E204's at the same times (their item lists come from E204's own run: disclosed).

| Arm | compute vs 4B | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|
| 4B alone (E204) | 100% | 0.268 | 0.079 | 0.132 |
| 2B alone | 54% | 0.235 | 0.055 | 0.095 |
| cascade, 4B on the least sure 20% | 74% | 0.244 | 0.065 | 0.107 |
| cascade, 4B on the least sure 30% | 84% | 0.249 | 0.064 | 0.117 |
| cascade, 4B on the least sure 50% | 104% | 0.255 | 0.068 | 0.118 |
| cascade, 4B on a random 30 % (control) | 84% | 0.251 | 0.055 | 0.105 |

Per-video differences of F1 above chance at 3 s against the 4B alone:
- 2B alone: -0.037 (-0.055 … -0.019)
- cascade, 4B on the least sure 20%: -0.025 (-0.043 … -0.009)
- cascade, 4B on the least sure 30%: -0.015 (-0.030 … -0.001)
- cascade, 4B on the least sure 50%: -0.013 (-0.024 … -0.004)
- cascade, 4B on a random 30 % (control): -0.027 (-0.043 … -0.011)
- least sure 30 % − random 30 %: +0.012 (+0.004 … +0.020)

Rule (EXPERIMENTS.md E213, fixed before): the cascade with the 4B on the least sure 30 % is proposed if its compute is ≤ 85 % of the 4B's (84%) and the lower end of cascade − 4B at 3 s is ≥ −0.02 (-0.030): not met.
