# E173c — done vs annotated-missing recipe steps, the retrieved looks scored by first-token P(yes)

17 done steps and 18 annotated missing (E168's items); score = max P(yes) over the 5 retrieved windows; threshold chosen on the other videos (0.500 … 0.806). Objective (annotations). AUROC 0.706.

| Measure | value |
|---|---|
| done called done | 65% |
| missing called done | 61% |
| balanced accuracy, held-out threshold | 51.8% (33.3% … 71.2%; 95 % interval, videos resampled) |
| balanced accuracy, P(yes) ≥ 0.5 (reported) | 69.4% |

Rule (EXPERIMENTS.md E173c, fixed before; E173’s): P(yes) discriminates if the balanced accuracy is ≥ 70 % with the interval's lower end > 50 %: not met.
