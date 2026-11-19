# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e74_trig_lag − e70_trig_step | 45.9% | 47.5% | -1.6 | -6.2 … +3.1 | no |
| e74_dense_lag − e70_dense_step | 54.4% | 56.4% | -2.0 | -4.9 … +0.4 | no |
| e74_trig_lag − dev38_clean | 45.9% | 45.8% | +0.1 | -8.7 … +11.6 | no |

Rule (EXPERIMENTS.md E73 / E74, fixed before): a difference is robust if its 95 % interval excludes 0.
