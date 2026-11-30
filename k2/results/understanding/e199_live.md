# E199: looking whenever free, in real time, with the frame signals beside it (4B, 39 dev videos; objective)

| Arm | looks / video | s / look (median, p90) | F1 1 s | F1 3 s | F1 5 s |
|---|---|---|---|---|---|
| K2 v3 (every 4 s, 3 s minimum) | 272 | 2.34, 2.50 | 0.059 | 0.139 | 0.187 |
| E197 dense (2 s grid, no minimum) | 544 | 1.83, 2.09 | 0.087 | 0.172 | 0.219 |
| live (whenever free, signals beside, no minimum) | 584 | 1.83, 2.10 | 0.085 | 0.174 | 0.217 |

Per-video F1 at 3 s, paired differences:
- live (whenever free, signals beside, no minimum) − K2 v3 (every 4 s, 3 s minimum): +0.038 (+0.025 … +0.051), p = 0.000
- live (whenever free, signals beside, no minimum) − E197 dense (2 s grid, no minimum): -0.001 (-0.012 … +0.010), p = 0.876

Live: median gap between looks 1.75 s (p90 2.00); age of the frame when the look starts, median 0.13 s. Signals beside the observer: median 2.1 ms per frame (p99 8.2), 100.0% of frames done within one frame (0.25 s).

Rule (EXPERIMENTS.md E199, fixed before): (a) live − K2 v3 has an interval above 0: met; (b) median look time with the signals beside it ≤ 2.0 s (1.83 s) and the signals keep up (median ≤ 250 ms, ≥ 99 % of frames done within 0.25 s): met.
