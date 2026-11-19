# E62 — paced live prototype on 16_3 (first 300 s)

Encoders SigLIP 2 + DINOv2 (MPS) → lovo heads → late fusion → `other` × γ = 0.7 → online DAG tracker, one frame per wall-clock second; K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame every 4 s.

| Measure | Value | Rule |
|---|---|---|
| live vs offline step, same second | 100.0% of 300 s (time match ≤ 0.27 s) | ≥ 95 % |
| tracker update after its frame: median / p95 | 0.69 / 1.34 s | p95 ≤ 1.0 s |
| observer note after its frame: median / p95 (74 notes) | 3.97 / 4.71 s | p95 ≤ 4.0 s |
| steps called (live) | 18 of 300 s | – |

Rule (EXPERIMENTS.md E62, fixed before): not met.

First observer notes (for reading):

- 3 s (+4.1 s): {'food': 'none visible', 'action': 'holding laptop', 'thing': 'laptop: open on counter = new', 'item': 'laptop-1 (laptop
- 8 s (+3.4 s): {'food': 'various items, including eggs, milk, and condiments, all neatly arranged.', 'action': 'opening', 'thing': 'ref
- 11 s (+4.4 s): {'food': 'green leafy vegetables, fresh and crisp, in a clear container.', 'action': 'taking', 'thing': 'clear container
- 15 s (+4.4 s): {'food': 'green leafy vegetables in a clear container, fresh and whole = 1', 'action': 'holding', 'thing': 'clear contai
- 19 s (+4.0 s): {'food': 'green leafy vegetables, fresh and crisp = new', 'action': 'taking', 'thing': 'clear container: holding vegetab
