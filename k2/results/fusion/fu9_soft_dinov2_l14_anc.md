# FU9 — soft per-second evidence (dinov2_l14_anc, head lovo)

Head argmax right on 45% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 43.9% (213 / 485) | 31.7% (425 / 1341) | 31 / 63 (49%) |
| 0.25 | DAG online | 38.4% (186 / 485) | 8.3% (111 / 1341) | 28 / 63 (44%) |
| 0.25 | DAG lag 32 s | 48.2% (234 / 485) | 9.0% (121 / 1341) | 30 / 63 (48%) |
| 1.0 | DAG online | 39.6% (192 / 485) | 9.1% (122 / 1341) | 23 / 63 (37%) |
| 1.0 | DAG lag 32 s | 48.7% (236 / 485) | 11.2% (150 / 1341) | 30 / 63 (48%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.13 | 12% | 21% | 24 s | 67% (14 / 21) | – |
| 0.25 | DAG online | 0.09 | 7% | 15% | 34 s | 67% (10 / 15) | – |
| 0.25 | DAG lag 32 s | 0.04 | 0% | 13% | 44 s | 60% (9 / 15) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.35 | 12% | 21% | 24 s | 70% (37 / 53) | – |
| 0.25 | DAG online, once per step | 0.09 | 7% | 15% | 34 s | 67% (10 / 15) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 0% | 13% | 44 s | 60% (9 / 15) | – |

| 1.0 | DAG online | 0.31 | 16% | 19% | 8 s | 28% (13 / 46) | – |
| 1.0 | DAG lag 32 s | 0.13 | 0% | 19% | 43 s | 37% (13 / 35) | – |
| 1.0 | DAG online, once per step | 0.26 | 16% | 19% | 8 s | 35% (13 / 37) | – |
| 1.0 | DAG lag 32 s, once per step | 0.13 | 0% | 18% | 43 s | 40% (12 / 30) | – |

Cost: head training (all folds) 15 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
