# E143 — a live reader for K2 v4: the log prefilled as it grows, questions answered from the cache (4B, MLX)

Videos 16_3, 16_40, 16_17 (the longest dev logs); lines appended every 30 s once their segment closes; 54 order / presence questions answered at the end. One process, one model.

| Measure | value |
|---|---|
| 30 s appends | 188 |
| append time median / 90th pct / max | 0.25 / 0.49 / 0.96 s |
| head prefill (instructions, once) | 0.45 s |
| answer time median / 90th pct / max | 2.9 / 4.0 / 4.2 s |
| mlx peak memory | 3.8 GB |
| agreement with the batch read (choice) | 83% |
| accuracy: live / batch read | 74.1% / 85.2% |

Rule (EXPERIMENTS.md E143, fixed before): the live reader keeps up and answers in time if the 90th percentile of the 30 s appends is ≤ 30 s and the median answer is ≤ 10 s: met. (Agreement and accuracy are reported, not part of the rule: the line order and tokenisation at the joins differ from the batch read.)
