# E203: two frames per look, 1 s apart, same image budget (4B, 39 dev videos, a look every 2 s; objective)

| Arm | s / look (median) | F1 3 s | above chance 1 s | above chance 3 s | looks during take / put naming it | looks during an action naming its class |
|---|---|---|---|---|---|---|
| one frame at 448 (E197 dense) | 1.83 | 0.172 | 0.058 | 0.095 | 5.5% | 37.4% |
| two frames at 320, 1 s apart | 1.82 | 0.189 | 0.062 | 0.104 | 7.2% | 37.4% |

Per-video differences of F1 above chance (two frames − one frame):
- τ 1 s: +0.004 (-0.005 … +0.014)
- τ 3 s: +0.009 (-0.001 … +0.018)

Rule (EXPERIMENTS.md E203, fixed before): (a) above chance at 3 s, interval above 0: not met; (b) median look ≤ 2.0 s (1.82 s): met.
