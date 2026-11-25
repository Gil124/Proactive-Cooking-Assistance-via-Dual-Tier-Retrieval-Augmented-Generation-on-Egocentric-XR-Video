# E68 — paced live prototype on 16_3 (first 100000 s)_deg_3h

Encoders siglip2_so400m + dinov2_l14 + qwen3vl_emb2b (MPS) → lovo heads → late fusion → `other` × γ = 0.7 → online DAG tracker, one frame per wall-clock second; K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame every 4 s.

| Measure | Value | Rule |
|---|---|---|
| live vs offline step, same second | 100.0% of 2469 s (time match ≤ 1.00 s) | ≥ 90 % |
| tracker update after its frame: median / p95 / max / last-60 s median | 449.79 / 848.62 / 898.23 / 881.60 s | p95 ≤ 1.5, max ≤ 5 s |
| observer note after its frame: median / p95 (563 notes) | 452.75 / 855.03 s | p95 ≤ 4.0 s |
| seconds on the pair while the observer ran | 0 of 2469 | – |
| steps called (live) | 329 of 2469 s | – |

Rule (EXPERIMENTS.md E68, fixed before): not met.

First observer notes (for reading):

- 3 s (+4.3 s): {'food': 'none visible', 'action': 'holding laptop', 'thing': 'laptop: open on counter = new', 'item': 'laptop-1 (laptop
- 6 s (+4.5 s): {'food': 'none visible', 'action': 'holding', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: holding\n
- 9 s (+7.0 s): {'food': 'butter stick: yellow, wrapped, in the fridge door = new', 'action': 'taking: butter stick', 'thing': 'butter s
- 16 s (+8.0 s): {'food': 'green beans, fresh and whole, being held by hands.', 'action': 'holding, green beans.', 'thing': 'plastic cont
- 23 s (+7.6 s): {'food': 'none visible', 'action': 'opening', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: opening\n
