# E64 — paced live prototype on 16_3 (first 300 s)_3h

Encoders siglip2_so400m + dinov2_l14 + qwen3vl_emb2b (MPS) → lovo heads → late fusion → `other` × γ = 0.7 → online DAG tracker, one frame per wall-clock second; K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame every 4 s.

| Measure | Value | Rule |
|---|---|---|
| live vs offline step, same second | 100.0% of 300 s (time match ≤ 0.27 s) | ≥ 95 % |
| tracker update after its frame: median / p95 | 65.99 / 127.95 s | p95 ≤ 1.0 s |
| observer note after its frame: median / p95 (84 notes) | 66.14 / 130.02 s | p95 ≤ 4.0 s |
| steps called (live) | 19 of 300 s | – |

Rule (EXPERIMENTS.md E64, fixed before): not met.

First observer notes (for reading):

- 3 s (+5.0 s): {'food': 'none visible', 'action': 'holding laptop', 'thing': 'laptop: open on counter = new', 'item': 'laptop-1 (laptop
- 10 s (+6.2 s): {'food': 'green leafy vegetables, fresh and crisp, in a clear container.', 'action': 'taking vegetables from the fridge.
- 16 s (+8.1 s): {'food': 'green beans, fresh and whole, being held by hands.', 'action': 'holding, green beans.', 'thing': 'clear contai
- 23 s (+7.4 s): {'food': 'none visible', 'action': 'opening', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: opening\n
- 26 s (+8.6 s): {'food': 'none visible', 'action': 'none', 'thing': 'none', 'item': '', 'raw': 'Food: none visible\nAction: none\nThing:
