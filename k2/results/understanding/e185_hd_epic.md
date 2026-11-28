# E185 — K2 on HD-EPIC (P03 + P04, development)

39 videos; 9879 narrated actions of the 11 verb classes the observer's verb list maps to (start times set by ≥ 3 annotators). Objective (no model judge).

| Observer | Schedule | looks / video | F1 1 s | F1 2 s | F1 3 s | F1 5 s | F1 10 s | recall / precision 3 s | F1 3 s, chance | action start → entry written, median (5 s hits) | s / look |
|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | every 2 s | 544 | 0.050 | 0.082 | 0.103 | 0.135 | 0.193 | 0.066 / 0.235 | 0.019 | +2.1 s | 2.34 |
| qwen35_4b_mlx4 | clock 4 s | 272 | 0.061 | 0.109 | 0.146 | 0.196 | 0.275 | 0.116 / 0.197 | 0.035 | +2.4 s | 2.34 |
| qwen35_4b_mlx4 | gate | 214 | 0.053 | 0.096 | 0.129 | 0.189 | 0.268 | 0.096 / 0.195 | 0.032 | +2.5 s | 2.34 |
| qwen35_2b_mlx4 | every 2 s | 544 | 0.046 | 0.079 | 0.101 | 0.132 | 0.182 | 0.070 / 0.175 | 0.019 | +1.2 s | 1.24 |
| qwen35_2b_mlx4 | clock 4 s | 272 | 0.045 | 0.086 | 0.115 | 0.158 | 0.220 | 0.095 / 0.147 | 0.029 | +1.4 s | 1.24 |
| qwen35_2b_mlx4 | gate | 214 | 0.037 | 0.073 | 0.099 | 0.145 | 0.209 | 0.075 / 0.145 | 0.024 | +1.6 s | 1.24 |

Per-video F1 at 3 s, paired differences (mean, 95 % interval, sign-flip p):

- 2B − 4B (clock 4 s): -0.029 (-0.040 … -0.019), p = 0.000
- gate − clock (4B): -0.018 (-0.029 … -0.006), p = 0.004
- every 2 s − clock (4B): -0.050 (-0.063 … -0.038), p = 0.000

Rules (EXPERIMENTS.md E185, fixed before):
- (a) the 2B replaces the 4B if the lower end of the 2B − 4B interval is ≥ −0.02 F1: not met.
- (b) the gate replaces the clock if gate − clock > 0 with an interval above 0: not met; the clock replaces the gate in the reverse case; otherwise the cheaper schedule (fewer looks) is kept.
