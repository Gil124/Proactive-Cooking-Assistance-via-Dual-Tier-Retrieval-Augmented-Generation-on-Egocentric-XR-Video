# E64 — paced live prototype on 16_3 (first 300 s)_3h_noobs

Encoders siglip2_so400m + dinov2_l14 + qwen3vl_emb2b (MPS) → lovo heads → late fusion → `other` × γ = 0.7 → online DAG tracker, one frame per wall-clock second; no observer.

| Measure | Value | Rule |
|---|---|---|
| live vs offline step, same second | 100.0% of 300 s (time match ≤ 0.27 s) | ≥ 95 % |
| tracker update after its frame: median / p95 | 0.87 / 0.89 s | p95 ≤ 1.0 s |
| observer note after its frame: median / p95 (0 notes) | nan / nan s | p95 ≤ 4.0 s |
| steps called (live) | 19 of 300 s | – |

Rule (EXPERIMENTS.md E64, fixed before): met.

First observer notes (for reading):

