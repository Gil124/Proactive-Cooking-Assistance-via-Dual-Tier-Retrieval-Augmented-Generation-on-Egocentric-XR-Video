# E143 — a live reader for K2 v4: the log prefilled as it grows, questions answered from the cache (4B, MLX) — E144 arm once_start: the whole log in one piece, start-time order

Videos 16_3, 16_40, 16_17 (the longest dev logs); lines appended every 30 s once their segment closes; 54 order / presence questions answered at the end. One process, one model.

| Measure | value |
|---|---|
| 30 s appends | 3 |
| append time median / 90th pct / max | 14.92 / 16.70 / 17.14 s |
| head prefill (instructions, once) | 0.50 s |
| answer time median / 90th pct / max | 2.7 / 3.8 / 4.0 s |
| mlx peak memory | 4.1 GB |
| agreement with the batch read (choice) | 89% |
| accuracy: live / batch read | 74.1% / 85.2% |

Rule (EXPERIMENTS.md E143, fixed before): the live reader keeps up and answers in time if the 90th percentile of the 30 s appends is ≤ 30 s and the median answer is ≤ 10 s: met. (Agreement and accuracy are reported, not part of the rule: the line order and tokenisation at the joins differ from the batch read.)
