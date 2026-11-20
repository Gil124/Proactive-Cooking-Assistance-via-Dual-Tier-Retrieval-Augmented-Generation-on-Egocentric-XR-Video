# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen359bmlx4bits − e76_plain@qwen359bmlx4bits | 44.0% | 41.5% | +2.5 | -0.8 … +6.3 | no |
| e76_plain_step − e76_plain | 50.4% | 40.4% | +10.0 | +5.5 … +14.1 | yes |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79 / E80 / E81 / E82 / E83, fixed before): a difference is robust if its 95 % interval excludes 0.
