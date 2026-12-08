# E221: yes / no questions about taking and putting in each look (4B, 39 dev videos; objective)

| Arm | s / look | F1 3 s | above chance 1 s | above chance 3 s | take named during take | put named during put |
|---|---|---|---|---|---|---|
| E204 (two frames + definitions) | 1.81 | 0.268 | 0.079 | 0.132 | 25.6% | 9.0% |
| + Took / Put lines, verb as answered | 2.13 | 0.187 | 0.063 | 0.104 | 11.2% | 4.8% |
| + Took / Put lines, verb overridden by one yes | 2.13 | 0.327 | 0.062 | 0.105 | 23.6% | 29.5% |

How well P(yes) separates looks during the action from all other looks (AUROC; diagnostic):
- took: AUROC 0.650; yes on 15.7% of looks (26.8% during the action)
- put: AUROC 0.630; yes on 20.9% of looks (33.0% during the action)

Per-video differences of F1 above chance against E204:
- + Took / Put lines, verb as answered, τ 1 s: -0.016 (-0.029 … -0.003)
- + Took / Put lines, verb as answered, τ 3 s: -0.027 (-0.039 … -0.016)
- + Took / Put lines, verb overridden by one yes, τ 1 s: -0.017 (-0.031 … -0.004)
- + Took / Put lines, verb overridden by one yes, τ 3 s: -0.027 (-0.047 … -0.008)

Rule (EXPERIMENTS.md E221, fixed before): the yes / no lines are proposed if the overridden verb − E204 at 3 s has an interval above 0: not met. Compute is reported, not limited.
