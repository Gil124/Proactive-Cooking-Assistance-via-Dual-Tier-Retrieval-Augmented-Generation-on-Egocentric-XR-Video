# FU9 — soft per-second evidence (dinov2_l14_cls_anc, head lovo)

Head argmax right on 47% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 49.5% (240 / 485) | 22.6% (303 / 1341) | 34 / 63 (54%) |
| 0.25 | DAG online | 37.7% (183 / 485) | 6.3% (84 / 1341) | 19 / 63 (30%) |
| 0.25 | DAG lag 32 s | 44.3% (215 / 485) | 5.9% (79 / 1341) | 27 / 63 (43%) |
| 1.0 | DAG online | 38.1% (185 / 485) | 6.8% (91 / 1341) | 23 / 63 (37%) |
| 1.0 | DAG lag 32 s | 47.0% (228 / 485) | 7.5% (101 / 1341) | 29 / 63 (46%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 21% | 31% | 24 s | 47% (21 / 45) | – |
| 0.25 | DAG online | 0.13 | 19% | 25% | 22 s | 53% (17 / 32) | – |
| 0.25 | DAG lag 32 s | 0.09 | 0% | 24% | 44 s | 53% (16 / 30) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.57 | 21% | 31% | 24 s | 52% (45 / 86) | – |
| 0.25 | DAG online, once per step | 0.09 | 19% | 25% | 23 s | 74% (17 / 23) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 0% | 24% | 44 s | 59% (16 / 27) | – |

| 1.0 | DAG online | 0.22 | 18% | 19% | 10 s | 44% (15 / 34) | – |
| 1.0 | DAG lag 32 s | 0.18 | 0% | 24% | 42 s | 42% (16 / 38) | – |
| 1.0 | DAG online, once per step | 0.22 | 19% | 19% | 10 s | 47% (16 / 34) | – |
| 1.0 | DAG lag 32 s, once per step | 0.18 | 0% | 24% | 42 s | 42% (16 / 38) | – |

Cost: head training (all folds) 30 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
