# E61 — live encoder pair and K2's observer on one Mac GPU (16_3, first 300 s)

| Arm | observer call ms: median / p95 (calls) | encoders ms per 1 fps frame: median / p95 | frames > 1 s late |
|---|---|---|---|
| observer alone | 2155 / 2622 (57) | – | – |
| encoders alone | – | 330 / 341 | 0% |
| both at once | 3005 / 3742 (57) | 437 / 1045 | 0% |

Observer median call time +39% when shared; encoder p95 1045 ms when shared.
Rule (EXPERIMENTS.md E61, fixed before): share if encoder p95 ≤ 1000 ms and observer rise ≤ 25 % → not met.
