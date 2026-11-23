# E115 — latency of K2 v4's looks on the 16 GB Mac (4B, MLX)

One call at a time; frames already in memory; the first call of each kind dropped (warm-up).

| Call | n | median s | 90th pct s |
|---|---|---|---|
| error look (6 frames) | 19 | 2.5 | 2.5 |
| when look (3 frames) | 19 | 1.4 | 1.4 |

mlx peak memory 3.8 GB (the 4B only).

Rule (EXPERIMENTS.md E115, fixed before): the error look fits answering a question if its median is ≤ 10 s: met.
