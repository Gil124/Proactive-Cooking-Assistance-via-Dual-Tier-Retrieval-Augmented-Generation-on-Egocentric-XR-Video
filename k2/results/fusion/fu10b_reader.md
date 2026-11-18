# FU10b — the reader with the recipe (K2 v3 log, local reader)

Reader `local:mlx-community/Qwen3.5-9B-MLX-4bit`; 618 standard questions + 99 recipe-error questions (58 real). K2 v3 standard run (no recipe questions): 46 %.

| Condition | understanding | now | when ≤ 10 s | order | presence | presence false-yes | error | recipe errors (balanced) | order err. yes / no right | missing yes / no right |
|---|---|---|---|---|---|---|---|---|---|---|
| log | 48% (41%–54%) | 42% | 20% | 66% | 56% | 29% | 55% | 48% | 72% / 18% | 94% / 15% |
| steps | 47% (41%–51%) | 49% | 15% | 66% | 49% | 26% | 54% | 45% | 55% / 25% | 94% / 15% |
| lists | 47% (38%–53%) | 48% | 10% | 71% | 51% | 23% | 53% | 54% | 62% / 54% | 78% / 15% |

Rule (EXPERIMENTS.md FU10b): the recipe helps if steps or lists ≥ log + 5 overall with presence false-yes not worse by more than 5 points; E29 screen ≥ 8 points reads as real.
