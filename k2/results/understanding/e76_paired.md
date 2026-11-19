# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_hint_step − e76_plain_step | 47.9% | 50.4% | -2.5 | -7.8 … +2.3 | no |
| e76_plain_step − e70_trig_step | 50.4% | 47.5% | +2.9 | -1.3 … +7.4 | no |
| e76_hint − e76_plain | 43.0% | 40.4% | +2.6 | -1.4 … +6.5 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76, fixed before): a difference is robust if its 95 % interval excludes 0.
