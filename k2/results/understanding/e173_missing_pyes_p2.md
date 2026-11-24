# E173b — done vs annotated-missing recipe steps, the retrieved looks scored by first-token P(yes)

17 done steps and 18 annotated missing (E168's items); score = max P(yes) over the 5 retrieved windows; threshold chosen on the other videos (0.602 … 0.624). Objective (annotations). AUROC 0.801.

| Measure | value |
|---|---|
| done called done | 88% |
| missing called done | 28% |
| balanced accuracy, held-out threshold | 80.2% (65.9% … 90.0%; 95 % interval, videos resampled) |
| balanced accuracy, P(yes) ≥ 0.5 (reported) | 60.8% |

Rule (EXPERIMENTS.md E173b, fixed before; E173’s): P(yes) discriminates if the balanced accuracy is ≥ 70 % with the interval's lower end > 50 %: met.
