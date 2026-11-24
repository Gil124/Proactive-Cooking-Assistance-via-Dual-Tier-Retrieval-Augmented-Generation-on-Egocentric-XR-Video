# E173 — done vs annotated-missing recipe steps, the retrieved looks scored by first-token P(yes)

17 done steps and 18 annotated missing (E168's items); score = max P(yes) over the 5 retrieved windows; threshold chosen on the other videos (0.676 … 0.887). Objective (annotations). AUROC 0.725.

| Measure | value |
|---|---|
| done called done | 82% |
| missing called done | 44% |
| balanced accuracy, held-out threshold | 69.0% (44.0% … 84.6%; 95 % interval, videos resampled) |
| balanced accuracy, P(yes) ≥ 0.5 (reported) | 63.9% |

Rule (EXPERIMENTS.md E173, fixed before): P(yes) discriminates if the balanced accuracy is ≥ 70 % with the interval's lower end > 50 %: not met.
