# E143 — a live reader for K2 v4: the log prefilled as it grows, questions answered from the cache (4B, MLX) — E147: answers by mlx-vlm's generate — E144 arm once_start: the whole log in one piece, start-time order

Videos 22_30, 22_41, 22_37, 22_26, 22_31, 22_21, 22_137, 22_13, 22_2, 16_44, 16_10, 16_40, 16_17, 16_3 (the longest dev logs); lines appended every 30 s once their segment closes; 252 order / presence questions answered at the end. One process, one model.

| Measure | value |
|---|---|
| 30 s appends | 14 |
| append time median / 90th pct / max | 7.04 / 13.98 / 17.78 s |
| head prefill (instructions, once) | 0.44 s |
| answer time median / 90th pct / max | 2.3 / 3.1 / 3.9 s |
| mlx peak memory | 4.0 GB |
| agreement with the batch read (choice) | 92% |
| accuracy: live / batch read | 78.2% / 82.9% |
| live − batch (95 % interval, videos resampled) | -4.8 (-8.3 … -1.2) |

Rule (EXPERIMENTS.md E143, fixed before): the live reader keeps up and answers in time if the 90th percentile of the 30 s appends is ≤ 30 s and the median answer is ≤ 10 s: met. (Agreement and accuracy are reported, not part of the rule: the line order and tokenisation at the joins differ from the batch read.)

Rule (EXPERIMENTS.md E148, fixed before): the live reader answers as well as the batch read if the interval of live − batch lies within ±3 points: not met; it is no worse if the interval's upper end is > 0: no.
