# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair. Score: objective parts only (mean of when ±10 s, order, presence bal., error bal.).

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e70_dense_step@qwen354bmlx4bitsr − e70_dense_step@qwen359bmlx4bitsr | 46.1% | 47.0% | -0.9 | -4.7 … +2.9 | no |
| e70_dense_step@qwen354bmlx4bitsr − e70_dense_step@qwen359bmlx4bits | 46.1% | 48.1% | -2.0 | -5.8 … +1.7 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83 / E84 / E85 / E86, fixed before): a difference is robust if its 95 % interval excludes 0.
