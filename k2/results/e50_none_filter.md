# E50 — K2 v3 memory without "ACTION: none." segments (local reader)

Reader `local:mlx-community/Qwen3.5-9B-MLX-4bit`; 618 frozen questions.

| Arm | understanding | now | when ≤ 10 s | order | presence | presence false-yes | error |
|---|---|---|---|---|---|---|---|
| log | 46% (35%–55%) | 46% | 19% | 61% | 54% | 36% | 50% |
| nonone | 48% (41%–54%) | 36% | 21% | 68% | 56% | 27% | 57% |

Rule (EXPERIMENTS.md E50, fixed before): adopt if nonone ≥ log + 3 overall and `now` not worse by more than 3.
