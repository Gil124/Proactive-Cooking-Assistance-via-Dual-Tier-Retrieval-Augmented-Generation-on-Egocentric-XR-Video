# E223: Meta's V-JEPA 2 (Something-Something head) as K2's take / put specialist (39 dev videos; objective)

| Arm | entries | F1 3 s | above chance 1 s | above chance 3 s | take named during take | put named during put |
|---|---|---|---|---|---|---|
| E204 (two frames + definitions) | 8249 | 0.268 | 0.079 | 0.132 | 25.6% | 9.0% |
| + V-JEPA 2's take / put | 8873 | 0.366 | 0.113 | 0.172 | 33.6% | 26.8% |

How well the classifier separates looks during the action from all other looks (diagnostic; the 4B's own yes / no had 0.650 and 0.630, E221):
- take: AUROC 0.690; top label on 5.2% of looks (13.6% during the action)
- put: AUROC 0.732; top label on 11.2% of looks (28.6% during the action)

Per-video differences of F1 above chance (with V-JEPA 2 − E204):
- τ 1 s: +0.034 (+0.026 … +0.043), sign-flip p 0.000
- τ 3 s: +0.040 (+0.029 … +0.052), sign-flip p 0.000

Classifier: 0.65 s a clip, 32% of the GPU at a look every 2 s, on top of the 4B's.

Rule (EXPERIMENTS.md E223, fixed before): proposed if the difference at 3 s has an interval above 0: met.
