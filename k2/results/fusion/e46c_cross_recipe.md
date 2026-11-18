# E46c — train on one egg recipe, test on the other (siglip2_so400m)

| Train → test | head | per-second argmax, K1-step seconds | balanced over the 7 steps |
|---|---|---|---|
| 16 → 22 | logistic (FU9) | 26.6% (478 / 1797) | 26.1% |
| 16 → 22 | TCN (E46) | 40.8% (734 / 1797) | 34.7% |
| 22 → 16 | logistic (FU9) | 42.4% (1032 / 2435) | 32.4% |
| 22 → 16 | TCN (E46) | 46.6% (1134 / 2435) | 34.5% |

Rule (EXPERIMENTS.md E46c, fixed before): the TCN's gain is not only recipe timing if, in both directions, TCN per-second argmax ≥ logistic + 5 points (E46 within-recipe: + 9).
