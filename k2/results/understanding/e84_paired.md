# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e70_dense_step@qwen359bmlx4bits − dev38_clean@qwen359bmlx4bits | 47.2% | 45.0% | +2.1 | -0.4 … +4.8 | no |
| e70_dense_step − dev38_clean | 56.4% | 45.8% | +10.6 | +1.5 … +22.4 | yes |
| dev38_clean@qwen359bmlx4bits − dev38_clean | 45.0% | 45.8% | -0.8 | -9.2 … +9.6 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83 / E84, fixed before): a difference is robust if its 95 % interval excludes 0.
