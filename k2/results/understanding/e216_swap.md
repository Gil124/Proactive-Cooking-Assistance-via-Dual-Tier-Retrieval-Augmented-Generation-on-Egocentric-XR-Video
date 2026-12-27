# E216: swapping the observer (39 dev videos, a look every 2 s; objective)

GPU share = total look time ÷ total video time; the skip rule's share counts only the looks it keeps. The 4B rows are E197 and E204's runs.

| Observer | look | reuse | s / look | Action line | GPU share | F1 3 s | above chance 1 s | above chance 3 s | skip rule: GPU share | skip rule: above chance 3 s |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | one frame (E197 form) | yes | 1.83 | 100% | 93% | 0.172 | 0.058 | 0.095 |  |  |
| qwen35_4b_mlx4 | two frames + definitions (E204 form) | yes | 1.81 | 100% | 93% | 0.268 | 0.080 | 0.134 | 64% | 0.130 |
| qwen3vl_2b_mlx4 | one frame (E197 form) | no | 1.18 | 99% | 60% | 0.135 | 0.033 | 0.059 |  |  |
| qwen3vl_2b_mlx4 | two frames + definitions (E204 form) | no | 1.25 | 95% | 63% | 0.211 | 0.046 | 0.081 | 44% | 0.072 |
| gemma4_e2b_mlx4 | one frame (E197 form) | no | 1.16 | 100% | 58% | 0.274 | 0.020 | 0.024 |  |  |
| gemma4_e2b_mlx4 | two frames + definitions (E204 form) | no | 1.75 | 97% | 87% | 0.323 | 0.024 | 0.050 | 61% | 0.048 |

Per-video differences of F1 above chance (proposed look − simplest look, same observer):
- qwen35_4b_mlx4, τ 1 s: +0.022 (+0.012 … +0.033)
- qwen35_4b_mlx4, τ 3 s: +0.039 (+0.026 … +0.051)
- qwen3vl_2b_mlx4, τ 1 s: +0.013 (+0.004 … +0.023)
- qwen3vl_2b_mlx4, τ 3 s: +0.022 (+0.009 … +0.035)
- gemma4_e2b_mlx4, τ 1 s: +0.004 (-0.013 … +0.021)
- gemma4_e2b_mlx4, τ 3 s: +0.026 (+0.011 … +0.041)

Rule (EXPERIMENTS.md E216, fixed before): K2's proposed look carries over to an observer if proposed − simplest at 3 s has an interval above 0; the observer is a working plug-in if it ran by name only and ≥ 90 % of its looks have an Action line.
- qwen3vl_2b_mlx4: carries over: met
- gemma4_e2b_mlx4: carries over: met
