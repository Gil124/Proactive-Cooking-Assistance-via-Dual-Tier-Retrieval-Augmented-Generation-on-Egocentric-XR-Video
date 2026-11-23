# E151 — the live reader's cut replies read for their choice

Replies whose JSON does not parse are read for `choice` / `answer` by a regular expression. Objective.

| Replies | questions | salvaged | live | batch | live − batch (95 % interval) |
|---|---|---|---|---|---|
| E147 (mlx-vlm decoding, 120 tokens) | 252 | 18 | 83.7% | 82.9% | +0.8 (-1.2 … +3.2) |
| E146 (my loop, 120 tokens) | 252 | 17 | 83.3% | 82.9% | +0.4 (-2.0 … +2.8) |

Rule (EXPERIMENTS.md E151, fixed before): on E147's replies, within ±3 points of the batch read: not met.
