# E73 — paired video bootstrap of the memory differences (local 9B reader, 618 dev questions)

10000 resamples of the 14 dev videos (seed 0), the same draws for both runs of a pair.

| A − B | A | B | difference | 95 % interval | robust (excludes 0) |
|---|---|---|---|---|---|
| e76_plain_step@qwen354bmlx4bitj9 − e76_plain_step | 45.1% | 50.4% | -5.3 | -11.2 … +0.4 | no |
| e76_plain_step@qwen352b4bitj9 − e76_plain_step | 22.5% | 50.4% | -27.8 | -34.9 … -21.5 | yes |
| e76_plain@qwen354bmlx4bitj9 − e76_plain | 42.0% | 40.4% | +1.6 | -5.8 … +8.1 | no |
| e76_plain_step@qwen359bmlx4bitj9 − e76_plain_step | 50.4% | 50.4% | +0.0 | +0.0 … +0.0 | no |

Rule (EXPERIMENTS.md E73 / E74 / E76 / E77 / E78 / E79, fixed before): a difference is robust if its 95 % interval excludes 0.
