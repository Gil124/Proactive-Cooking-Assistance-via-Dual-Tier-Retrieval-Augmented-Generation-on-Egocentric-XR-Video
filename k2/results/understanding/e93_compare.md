# E93 — live prototype memory vs offline simulation, all 14 dev videos, leak-free protocol

14 videos (618 questions); 9B reader, one question per call, `when` with E88's "never unknown".

| Memory | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| live prototype (E93) | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |
| offline sparse + steps (E70) | 44.3% | 32.0% | 21.6% | 67.0% | 52.9% | 47.9% |

Live − offline: -1.9 points, 95 % interval -3.9 … -0.1 (10000 paired resamples of the videos, seed 0).

| Video | live | offline | difference | live timing (E68 rule) |
|---|---|---|---|---|
| 22_30 | 33.0% | 33.5% | -0.5 | not met |
| 22_41 | 59.0% | 56.6% | +2.4 | met |
| 22_37 | 45.3% | 51.2% | -5.8 | met |
| 22_26 | 42.2% | 44.7% | -2.5 | not met |
| 22_31 | 47.8% | 51.5% | -3.7 | met |
| 22_21 | 47.3% | 50.0% | -2.7 | met |
| 22_137 | 40.0% | 37.9% | +2.1 | met |
| 22_13 | 53.5% | 47.5% | +6.0 | met |
| 22_2 | 43.2% | 53.2% | -10.0 | met |
| 16_44 | 30.8% | 34.2% | -3.3 | met |
| 16_10 | 30.8% | 35.0% | -4.2 | met |
| 16_40 | 42.0% | 40.3% | +1.7 | met |
| 16_17 | 36.0% | 43.8% | -7.7 | met |
| 16_3 | 35.8% | 34.4% | +1.5 | met |

Rule (EXPERIMENTS.md E93, fixed before): (i) live ≥ offline − 8 points pooled: met (-1.9); (ii) robustly so if the interval's lower bound ≥ −8: yes (-3.9).
