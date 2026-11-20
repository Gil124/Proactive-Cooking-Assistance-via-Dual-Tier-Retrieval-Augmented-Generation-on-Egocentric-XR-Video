# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen354bmlx4bittj9 − e76_plain_step@qwen354bmlx4bitj9 | 0.3% | 45.1% | -44.8 | -50.1 … -39.4 | yes |
| e76_plain_step@qwen354bmlx4bittj9 − e76_plain_step | 0.3% | 50.4% | -50.1 | -54.4 … -45.9 | yes |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80, fixed before): a difference is robust if its 95 % interval excludes 0.
