# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e70_dense_step@qwen359bmlx4bitsre − e70_dense_step@qwen359bmlx4bits | 44.5% | 47.2% | -2.6 | -4.7 … -0.1 | yes |
| e70_dense_step@qwen359bmlx4bitsre − e70_dense_step@qwen359bmlx4bitsr | 44.5% | 46.0% | -1.4 | -3.9 … +1.3 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83 / E84 / E85 / E86 / E87, fixed before): a difference is robust if its 95 % interval excludes 0.
