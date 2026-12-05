# E215: the proposed look live with E200's skip rule (4B, 39 dev videos; objective)

GPU share = total look time ÷ total video time (thinned arm: its looks' times).

| Arm | looks / video | GPU share | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|---|
| whenever free (E207) | 589 | 100% | 0.278 | 0.090 | 0.135 |
| skip rule live | 374 | 62% | 0.245 | 0.075 | 0.115 |
| every 4 s (E207 thinned) | 225 | 39% | 0.188 | 0.044 | 0.105 |
| K2 v3 (every 4 s, one frame, 3 s minimum) | 272 | 56% | 0.139 | 0.036 | 0.066 |

Per-video differences of F1 above chance:
- skip rule live − whenever free (E207), τ 1 s: -0.015 (-0.029 … +0.001)
- skip rule live − whenever free (E207), τ 3 s: -0.020 (-0.035 … -0.005)
- skip rule live − every 4 s (E207 thinned), τ 1 s: +0.031 (+0.018 … +0.046)
- skip rule live − every 4 s (E207 thinned), τ 3 s: +0.010 (-0.007 … +0.027)
- skip rule live − K2 v3 (every 4 s, one frame, 3 s minimum), τ 1 s: +0.039 (+0.028 … +0.052)
- skip rule live − K2 v3 (every 4 s, one frame, 3 s minimum), τ 3 s: +0.048 (+0.032 … +0.068)

Skip rule live: newest frame 0.26 s old when a look starts (median).

Rule (EXPERIMENTS.md E215, fixed before): the skip rule live is proposed as K2's schedule if its GPU share is ≤ 70 % (62%) and the lower end of skip − whenever free at 3 s is ≥ −0.02 (-0.035): not met.
