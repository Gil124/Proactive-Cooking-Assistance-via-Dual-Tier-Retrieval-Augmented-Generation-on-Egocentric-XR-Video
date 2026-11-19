# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step − e77_step | 50.4% | 29.1% | +21.3 | +15.8 … +27.4 | yes |
| e76_plain_step − e77_step_action | 50.4% | 43.4% | +7.0 | +2.1 … +13.2 | yes |
| e76_plain_step − e77_step_food_items | 50.4% | 45.6% | +4.8 | -1.1 … +11.5 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78, fixed before): a difference is robust if its 95 % interval excludes 0.
