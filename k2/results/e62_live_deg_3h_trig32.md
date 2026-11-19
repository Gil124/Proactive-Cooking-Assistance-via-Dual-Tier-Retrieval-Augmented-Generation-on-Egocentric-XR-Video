# E68 — paced live prototype on 16_3 (first 300 s)_deg_3h_trig32

Encoders siglip2_so400m + dinov2_l14 + qwen3vl_emb2b (MPS) → lovo heads → late fusion → `other` × γ = 0.7 → online DAG tracker, one frame per wall-clock second; K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame at each tracker step change (≥ 3 s apart) or after 32 s without a call.

| Measure | Value | Rule |
|---|---|---|
| live vs offline step, same second | 99.3% of 300 s (time match ≤ 0.27 s) | ≥ 90 % |
| tracker update after its frame: median / p95 / max / last-60 s median | 0.86 / 1.15 / 1.71 / 0.86 s | p95 ≤ 1.5, max ≤ 5 s |
| observer note after its frame: median / p95 (13 notes, 5 at step changes) | 3.68 / 4.41 s | p95 ≤ 6.0 s |
| seconds on the pair while the observer ran | 41 of 300 | – |
| steps called (live) | 21 of 300 s | – |

Rule (EXPERIMENTS.md E68, fixed before): met.

First observer notes (for reading):

- 0 s (+4.0 s): {'food': 'none visible', 'action': 'holding laptop', 'thing': 'laptop: open, in hands = new', 'item': 'laptop-1 (laptop)
- 32 s (+3.7 s): {'food': 'none visible', 'action': 'holding', 'thing': 'wooden cutting board: rectangular, light brown = new', 'item': '
- 65 s (+4.3 s): {'food': 'green vegetable being sliced, small pieces on board = 1', 'action': 'cutting, vegetable', 'thing': 'wooden cut
- 98 s (+3.6 s): {'food': 'none visible', 'action': 'taking', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: taking\nTh
- 131 s (+3.6 s): {'food': 'none visible', 'action': 'holding', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: holding\n
