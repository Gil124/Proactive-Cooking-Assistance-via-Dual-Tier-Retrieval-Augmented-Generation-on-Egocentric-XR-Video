# E207: the proposed look live, whenever the observer is free (4B, 39 dev videos; objective)

| Arm | looks / video | s / look (median, p90) | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|---|
| K2 v3 (every 4 s, 3 s minimum) | 272 | 2.34, 2.50 | 0.139 | 0.035 | 0.067 |
| live, one frame (E199) | 584 | 1.83, 2.10 | 0.174 | 0.055 | 0.092 |
| live, two frames + definitions | 589 | 1.81, 2.08 | 0.278 | 0.088 | 0.135 |

Per-video differences of F1 above chance:
- live, two frames + definitions − K2 v3 (every 4 s, 3 s minimum), τ 1 s: +0.053 (+0.039 … +0.066)
- live, two frames + definitions − K2 v3 (every 4 s, 3 s minimum), τ 3 s: +0.068 (+0.052 … +0.085)
- live, two frames + definitions − live, one frame (E199), τ 1 s: +0.033 (+0.020 … +0.046)
- live, two frames + definitions − live, one frame (E199), τ 3 s: +0.044 (+0.031 … +0.057)

Live: median frame age when a look starts 0.13 s; gap between the two frames, median 1.00 s.

Rule (EXPERIMENTS.md E207, fixed before): against E199 at 3 s, interval above 0; median look ≤ 2.0 s (1.81 s); median frame age ≤ 0.25 s: met.
