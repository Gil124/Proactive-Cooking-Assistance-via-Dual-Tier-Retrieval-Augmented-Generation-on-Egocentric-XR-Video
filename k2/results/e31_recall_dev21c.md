# E31 — recall: gold steps that reach K2's memory

Covered = a memory line overlapping the step (±4 s) names its verb family / a food word / both. Chance = the same memory shifted 90–180 s. Lift = real − chance.

`@calls` = every note before merging into memory (what the observer saw).

| Run | Model | Steps | Verb | Food | Both | Either | Both, chance | Both, lift |
|---|---|---|---|---|---|---|---|---|
| dev21c | qwen35_4b_mlx4 | 233 | 45% | 59% | 26% | 77% | 10% | +16% |
| dev37a | qwen35_4b_mlx4 | 233 | 64% | 60% | 41% | 83% | 15% | +26% |
| dev37a_cl1 | qwen35_4b_mlx4 | 233 | 68% | 61% | 44% | 85% | 16% | +28% |
| dev37a_cl2 | qwen35_4b_mlx4 | 233 | 68% | 60% | 43% | 85% | 15% | +27% |
