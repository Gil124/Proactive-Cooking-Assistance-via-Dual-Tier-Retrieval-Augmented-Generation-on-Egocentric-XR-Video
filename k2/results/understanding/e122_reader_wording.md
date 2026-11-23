# E122 — K2 v4's reader under reworded instructions (4B, live fine memory)

14 dev videos (618 questions); *now* in K2 v4 by rule (9B-judged); the reader alone's *now* is its own judge's. The rest objective.

| System | understanding | now | when_10s | order | presence | error |
|---|---|---|---|---|---|---|
| K2 v4, 4B, reworded | 61.6% | 62.4% | 28.8% | 73.2% | 87.1% | 56.4% |
| reader alone, 4B, reworded | 59.3% | 55.6% | 31.5% | 73.2% | 87.1% | 48.9% |
| K2 v4, 4B, original | 62.7% | 62.4% | 28.8% | 77.7% | 87.1% | 57.4% |
| reader alone, 4B, original | 58.8% | 52.2% | 27.9% | 77.7% | 87.1% | 48.9% |

| Reworded − original | measure | difference | 95 % interval (videos resampled) |
|---|---|---|---|
| K2 v4, 4B | understanding | -1.1 | -2.3 … +0.0 |
| K2 v4, 4B | objective w/o presence | -1.8 | -3.9 … +0.0 |
| reader alone, 4B | understanding | +0.5 | -1.2 … +2.2 |
| reader alone, 4B | objective w/o presence | -0.3 | -3.3 … +2.6 |

Rule (EXPERIMENTS.md E122, fixed before): K2 v4 is robust to the reader's wording if the interval of reworded − original on understanding lies within ±3 points: met (-1.1, -2.3 … +0.0).
