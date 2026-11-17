# E31 — recall: gold steps that reach K2's memory

Covered = a memory line overlapping the step (±4 s) names its verb family / a food word / both. Chance = the same memory shifted 90–180 s. Lift = real − chance.

`@calls` = every note before merging into memory (what the observer saw).

| Run | Model | Steps | Verb | Food | Both | Either | Both, chance | Both, lift |
|---|---|---|---|---|---|---|---|---|
| dev38_clean | qwen35_4b_mlx4 | 233 | 75% | 59% | 45% | 89% | 19% | +26% |
| dev34 | qwen35_4b_mlx4 | 233 | 68% | 62% | 46% | 84% | 21% | +26% |
| dev34b | qwen35_4b_mlx4 | 233 | 70% | 61% | 46% | 85% | 19% | +27% |
