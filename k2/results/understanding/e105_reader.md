# E105 — the live prototype's memories (fine log vs 7-phase) with the 4B reader

14 dev videos; objective parts without presence (when ±10 s, order, error); one question per call.

| Reader | Memory | objective w/o presence | when_10s | order | error |
|---|---|---|---|---|---|
| 4B | e100c_fine | 51.5% | 27.9% | 77.7% | 48.9% |
| 4B | e93_live | 43.7% | 18.0% | 65.2% | 47.9% |
| 9B | e100c_fine | 51.6% | 25.2% | 79.5% | 50.0% |
| 9B | e93_live | 44.0% | 15.3% | 67.9% | 48.9% |

| Comparison | difference | 95 % interval (videos resampled) |
|---|---|---|
| 4B: fine − 7-phase | +7.8 | +3.0 … +12.5 |
| 9B: fine − 7-phase | +7.5 | +2.4 … +12.5 |
| fine log: 4B − 9B | -0.0 | -3.8 … +3.6 |

Rule (EXPERIMENTS.md E105, fixed before): the live prototype's fine-log gain holds for the 4B reader if its fine − 7-phase on the objective parts without presence is > 0 with the interval excluding 0: met. Reported, no rule: fine log 4B − 9B (the cost of the smaller reader).
