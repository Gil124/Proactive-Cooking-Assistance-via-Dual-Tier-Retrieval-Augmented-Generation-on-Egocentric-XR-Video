# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e70_dense_step@qwen359bmlx4bitsr − e70_dense_step@qwen359bmlx4bits | 46.0% | 47.2% | -1.2 | -3.6 … +1.3 | no |
| dev38_clean@qwen359bmlx4bitsr − dev38_clean@qwen359bmlx4bits | 45.0% | 45.0% | -0.0 | -2.1 … +2.2 | no |
| e70_dense_step@qwen359bmlx4bitsr − dev38_clean@qwen359bmlx4bitsr | 46.0% | 45.0% | +1.0 | -1.4 … +3.4 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83 / E84 / E85, fixed before): a difference is robust if its 95 % interval excludes 0.
