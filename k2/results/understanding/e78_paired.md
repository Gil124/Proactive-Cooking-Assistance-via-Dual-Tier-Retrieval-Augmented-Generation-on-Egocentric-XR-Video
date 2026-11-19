# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair. Score: objective parts only (mean of when ±10 s, order, presence bal., error bal.).

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen354bmlx4bit − e76_plain_step | 48.5% | 51.0% | -2.5 | -9.3 … +4.1 | no |
| e76_plain_step@qwen352b4bit − e76_plain_step | 26.5% | 51.0% | -24.5 | -32.4 … -17.2 | yes |
| e76_plain@qwen354bmlx4bit − e76_plain | 45.7% | 39.2% | +6.5 | -1.7 … +14.1 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78, fixed before): a difference is robust if its 95 % interval excludes 0.
