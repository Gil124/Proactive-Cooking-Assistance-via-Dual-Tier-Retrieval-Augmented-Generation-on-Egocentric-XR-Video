# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair. Score: objective parts only (mean of when ±10 s, order, presence bal., error bal.).

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen354bmlx4bittj9 − e76_plain_step@qwen354bmlx4bitj9 | 0.2% | 48.5% | -48.2 | -54.7 … -41.6 | yes |
| e76_plain_step@qwen354bmlx4bittj9 − e76_plain_step | 0.2% | 51.0% | -50.7 | -55.7 … -46.0 | yes |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80, fixed before): a difference is robust if its 95 % interval excludes 0.
