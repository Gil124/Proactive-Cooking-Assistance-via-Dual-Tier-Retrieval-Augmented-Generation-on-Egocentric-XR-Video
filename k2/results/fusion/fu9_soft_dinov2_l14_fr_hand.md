# FU9 — soft per-second evidence (dinov2_l14_fr_hand, head lovo)

Head argmax right on 49% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 50.9% (247 / 485) | 22.5% (302 / 1341) | 34 / 63 (54%) |
| 0.25 | DAG online | 41.6% (202 / 485) | 5.3% (71 / 1341) | 22 / 63 (35%) |
| 0.25 | DAG lag 32 s | 49.5% (240 / 485) | 5.2% (70 / 1341) | 29 / 63 (46%) |
| 1.0 | DAG online | 42.1% (204 / 485) | 6.5% (87 / 1341) | 24 / 63 (38%) |
| 1.0 | DAG lag 32 s | 55.5% (269 / 485) | 7.5% (101 / 1341) | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.26 | 22% | 25% | 16 s | 40% (17 / 43) | – |
| 0.25 | DAG online | 0.09 | 16% | 22% | 19 s | 56% (15 / 27) | – |
| 0.25 | DAG lag 32 s | 0.09 | 0% | 21% | 40 s | 50% (14 / 28) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.57 | 22% | 25% | 16 s | 42% (41 / 97) | – |
| 0.25 | DAG online, once per step | 0.09 | 16% | 22% | 19 s | 75% (15 / 20) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 0% | 21% | 40 s | 61% (14 / 23) | – |

| 1.0 | DAG online | 0.44 | 25% | 27% | 11 s | 28% (18 / 65) | – |
| 1.0 | DAG lag 32 s | 0.31 | 6% | 33% | 40 s | 39% (22 / 56) | – |
| 1.0 | DAG online, once per step | 0.44 | 25% | 27% | 11 s | 29% (18 / 63) | – |
| 1.0 | DAG lag 32 s, once per step | 0.31 | 6% | 33% | 40 s | 40% (22 / 55) | – |

Cost: head training (all folds) 27 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
