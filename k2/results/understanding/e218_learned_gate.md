# E218: a learned gate in place of the hand-made skip rule (E204's looks, 39 dev videos; objective)

Trained on the observer's own verb changes (not on HD-EPIC's labels), on the other participant's videos.

| Arm | looks kept | GPU share | F1 3 s | above chance 1 s | above chance 3 s |
|---|---|---|---|---|---|
| learned gate (other participant's model) | 70% | 63% | 0.253 | 0.080 | 0.130 |
| hand rule (E200 / E214) | 70% | 63% | 0.255 | 0.081 | 0.132 |
| evenly, as many as the learned gate | 70% | 63% | 0.238 | 0.062 | 0.125 |
| all looks (every 2 s) | 100% | 90% | 0.268 | 0.079 | 0.133 |

Per-video differences of F1 above chance:
- learned − hand rule (E200 / E214), τ 1 s: -0.001 (-0.006 … +0.004)
- learned − hand rule (E200 / E214), τ 3 s: -0.002 (-0.009 … +0.004)
- learned − evenly, as many as the learned gate, τ 1 s: +0.018 (+0.009 … +0.028)
- learned − evenly, as many as the learned gate, τ 3 s: +0.005 (-0.003 … +0.014)
- learned − all looks (every 2 s), τ 1 s: +0.001 (-0.004 … +0.007)
- learned − all looks (every 2 s), τ 3 s: -0.003 (-0.009 … +0.003)

Weights (standardised features), per held-out participant:
- model used on P03: thumb change +0.05, flow mean -0.35, flow peak +0.27, lowest ssim -0.02, residual +0.20, hand +0.19, embedding distance +0.22, seconds since +0.00
- model used on P04: thumb change +0.27, flow mean -0.10, flow peak +0.10, lowest ssim +0.05, residual +0.02, hand +0.33, embedding distance +0.29, seconds since +0.00

Rule (EXPERIMENTS.md E218, fixed before): the learned gate replaces the hand rule if learned − hand rule at 3 s has an interval above 0 (-0.009) and it keeps no more looks than the hand rule + 5 points (70% vs 70%): not met.
