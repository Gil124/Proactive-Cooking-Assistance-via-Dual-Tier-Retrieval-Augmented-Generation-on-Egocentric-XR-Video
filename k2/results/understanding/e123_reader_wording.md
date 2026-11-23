# E123 — K2 v4's 9B reader under reworded instructions (live fine memory)

14 dev videos (618 questions); *now* in K2 v4 by rule (9B-judged); the reader alone's *now* is its own judge's. The rest objective.

| System | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| K2 v4, 9B, reworded | 64.5% | 62.4% | 29.7% | 86.6% | 87.1% | 56.4% |
| reader alone, 9B, reworded | 55.6% | 30.4% | 26.1% | 86.6% | 87.1% | 47.9% |
| K2 v4, 9B, original | 62.9% | 62.4% | 27.9% | 79.5% | 87.1% | 57.4% |
| reader alone, 9B, original | 54.6% | 31.4% | 25.2% | 79.5% | 87.1% | 50.0% |

| Reworded − original | measure | difference | 95 % interval (videos resampled) |
|---|---|---|---|
| K2 v4, 9B | understanding | +1.6 | +0.6 … +2.5 |
| K2 v4, 9B | objective w/o presence | +2.6 | +1.0 … +4.2 |
| reader alone, 9B | understanding | +1.0 | -0.4 … +2.3 |
| reader alone, 9B | objective w/o presence | +2.0 | -0.1 … +3.9 |

Rule (EXPERIMENTS.md E123, fixed before): K2 v4 is robust to the reader's wording if the interval of reworded − original on understanding lies within ±3 points: met (+1.6, +0.6 … +2.5).
