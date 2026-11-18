# FU9 — soft per-second evidence (siglip2_so400m, head post:data/e44_post/siglip2_so400m_b)

Head argmax right on 57% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 58% | 100% | 41 / 63 (65%) |
| 0.25 | DAG online | 47% | 96% | 22 / 63 (35%) |
| 0.25 | DAG lag 32 s | 57% | 98% | 28 / 63 (44%) |
| 1.0 | DAG online | 58% | 99% | 28 / 63 (44%) |
| 1.0 | DAG lag 32 s | 65% | 99% | 33 / 63 (52%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 1.01 | 9% | 10% | 24 s | 6% (7 / 120) | – |
| 0.25 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.90 | 3% | 6% | 22 s | 2% (5 / 226) | – |
| 0.25 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 0.25 | DAG lag 32 s, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |

| 1.0 | DAG online | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 1.0 | DAG lag 32 s | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |
| 1.0 | DAG online, once per step | 0.00 | 0% | 0% | – | 0% (0 / 0) | – |
| 1.0 | DAG lag 32 s, once per step | 0.00 | 0% | 0% | – | 0% (0 / 1) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
