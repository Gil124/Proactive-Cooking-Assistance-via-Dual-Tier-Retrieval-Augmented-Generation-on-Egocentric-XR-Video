# E110 — K2 v4 candidate plus the error check by looking (E108's answers)

14 dev videos (618 questions); *now* judged by the 9B (model-judged), the rest objective.

| Answers | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| v4 + error look | 62.9% | 62.4% | 27.9% | 79.5% | 87.1% | 57.4% |
| v4 | 61.4% | 62.4% | 27.9% | 79.5% | 87.1% | 50.0% |
| e93_live | 42.3% | 24.5% | 15.3% | 67.9% | 55.0% | 48.9% |

| A − B | measure | difference | 95 % interval (videos resampled) |
|---|---|---|---|
| v4 + error look − v4 | understanding | +1.5 | +0.6 … +2.4 |
| v4 + error look − v4 | objective w/o presence | +2.5 | +0.9 … +4.0 |
| v4 + error look − e93_live | understanding | +20.6 | +15.5 … +24.6 |
| v4 + error look − e93_live | objective w/o presence | +10.9 | +5.5 … +16.0 |

Rule (EXPERIMENTS.md E110, fixed before): add the error check to K2 v4 if (v4 + error look) − v4 on understanding is > 0 with the interval excluding 0: met (+1.5, +0.6 … +2.4).
