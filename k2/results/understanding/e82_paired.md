# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen359bmlx4bity − e76_plain_step@qwen359bmlx4bits | 41.0% | 44.0% | -3.0 | -5.9 … +0.1 | no |
| e76_plain_step@qwen359bmlx4bity − e76_plain_step | 41.0% | 50.4% | -9.4 | -13.6 … -5.3 | yes |
| e76_plain_step@qwen359bmlx4bity − e76_plain@qwen359bmlx4bity | 41.0% | 39.3% | +1.7 | -1.3 … +4.7 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82, fixed before): a difference is robust if its 95 % interval excludes 0.
