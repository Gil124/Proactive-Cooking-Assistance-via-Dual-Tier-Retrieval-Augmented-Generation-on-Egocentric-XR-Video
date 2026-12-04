# E210: the two frames as one 2-frame clip (4B, 39 dev videos, a look every 2 s; objective)

| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|
| two images (E204) | 1.81 | 0.268 | 0.079 | 0.132 |
| one 2-frame clip | 1.50 | 0.200 | 0.033 | 0.083 |
| one frame (E197) | 1.83 | 0.172 | 0.059 | 0.097 |

Per-video differences of F1 above chance:
- one 2-frame clip − two images (E204), τ 1 s: -0.046 (-0.058 … -0.035)
- one 2-frame clip − two images (E204), τ 3 s: -0.049 (-0.063 … -0.034)
- one 2-frame clip − one frame (E197), τ 1 s: -0.026 (-0.034 … -0.017)
- one 2-frame clip − one frame (E197), τ 3 s: -0.014 (-0.024 … -0.004)

Rule (EXPERIMENTS.md E210, fixed before): the clip replaces two images if a look is ≥ 15 % faster (17%) and the lower end of clip − two images at 3 s is ≥ −0.02: not met.
