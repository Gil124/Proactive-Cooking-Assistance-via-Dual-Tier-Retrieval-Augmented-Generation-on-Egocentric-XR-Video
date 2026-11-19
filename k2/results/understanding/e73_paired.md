# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e70_dense_step − dev38_clean | 56.4% | 45.8% | +10.6 | +1.5 … +22.4 | yes |
| e70_dense_step − e71_dense_shift | 56.4% | 40.6% | +15.8 | +8.2 … +25.2 | yes |
| e70_trig_step − e66_trig | 47.5% | 38.4% | +9.1 | +1.7 … +17.6 | yes |
| e70_trig_step − e71_trig_shift | 47.5% | 43.0% | +4.5 | -0.7 … +8.9 | no |
| e70_trig_step − dev38_clean | 47.5% | 45.8% | +1.6 | -6.7 … +12.0 | no |
| e66_trig − e65_s25 | 38.4% | 35.8% | +2.6 | -6.1 … +11.2 | no |
| e65_s25 − dev38_clean | 35.8% | 45.8% | -10.0 | -20.7 … +2.6 | no |

Rule (EXPERIMENTS.md E73 / E74, fixed before): a difference is robust if its 95 % interval excludes 0.
