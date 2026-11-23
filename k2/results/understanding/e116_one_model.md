# E116 — K2 v4 on one model: the 4B also reads

14 dev videos (618 questions); *now* by rule, judged by the 9B (model-judged); the rest objective.

| System | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| K2 v4, one model (4B) | 62.7% | 62.4% | 28.8% | 77.7% | 87.1% | 57.4% |
| K2 v4 (E110, 9B reader) | 62.9% | 62.4% | 27.9% | 79.5% | 87.1% | 57.4% |

| 4B − 9B | difference | 95 % interval (videos resampled) |
|---|---|---|
| understanding | -0.2 | -2.1 … +1.6 |
| objective w/o presence | -0.3 | -3.5 … +2.4 |

Rule (EXPERIMENTS.md E116, fixed before): K2 v4 can run on one model (the 4B) if the interval's lower end of 4B − 9B on understanding is above −3 points: met (-0.2, -2.1 … +1.6).
