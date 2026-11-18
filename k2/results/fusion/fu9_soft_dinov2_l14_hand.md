# FU9 — soft per-second evidence (dinov2_l14_hand, head lovo)

Head argmax right on 50% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 49.7% (241 / 485) | 31.2% (418 / 1341) | 36 / 63 (57%) |
| 0.25 | DAG online | 44.3% (215 / 485) | 8.1% (109 / 1341) | 21 / 63 (33%) |
| 0.25 | DAG lag 32 s | 51.8% (251 / 485) | 8.6% (115 / 1341) | 33 / 63 (52%) |
| 1.0 | DAG online | 42.5% (206 / 485) | 8.1% (108 / 1341) | 28 / 63 (44%) |
| 1.0 | DAG lag 32 s | 53.8% (261 / 485) | 9.8% (132 / 1341) | 35 / 63 (56%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.13 | 12% | 12% | 20 s | 35% (8 / 23) | – |
| 0.25 | DAG online | 0.09 | 9% | 15% | 25 s | 53% (10 / 19) | – |
| 0.25 | DAG lag 32 s | 0.09 | 0% | 18% | 44 s | 46% (12 / 26) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.13 | 12% | 12% | 20 s | 52% (21 / 40) | – |
| 0.25 | DAG online, once per step | 0.09 | 9% | 15% | 25 s | 59% (10 / 17) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 0% | 18% | 44 s | 50% (12 / 24) | – |

| 1.0 | DAG online | 0.22 | 12% | 13% | 15 s | 27% (9 / 33) | – |
| 1.0 | DAG lag 32 s | 0.31 | 6% | 24% | 44 s | 32% (16 / 50) | – |
| 1.0 | DAG online, once per step | 0.22 | 13% | 13% | 15 s | 43% (12 / 28) | – |
| 1.0 | DAG lag 32 s, once per step | 0.35 | 6% | 24% | 44 s | 39% (20 / 51) | – |

Cost: head training (all folds) 13 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
