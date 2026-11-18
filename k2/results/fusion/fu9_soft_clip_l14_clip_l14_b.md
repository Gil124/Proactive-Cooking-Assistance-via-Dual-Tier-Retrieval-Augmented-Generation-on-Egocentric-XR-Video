# FU9 — soft per-second evidence (clip_l14, head post:data/e44_post/clip_l14_b)

Head argmax right on 45% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 47% | 100% | 34 / 63 (54%) |
| 0.25 | DAG online | 48% | 99% | 26 / 63 (41%) |
| 0.25 | DAG lag 32 s | 51% | 99% | 23 / 63 (37%) |
| 1.0 | DAG online | 43% | 99% | 25 / 63 (40%) |
| 1.0 | DAG lag 32 s | 51% | 99% | 27 / 63 (43%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.71 | 1% | 9% | 39 s | 8% (6 / 71) | – |
| 0.25 | DAG online | 1.15 | 12% | 19% | 29 s | 9% (13 / 138) | – |
| 0.25 | DAG lag 32 s | 1.50 | 3% | 18% | 34 s | 6% (12 / 187) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.06 | 1% | 1% | 20 s | 1% (1 / 102) | – |
| 0.25 | DAG online, once per step | 0.26 | 4% | 6% | 23 s | 14% (4 / 28) | – |
| 0.25 | DAG lag 32 s, once per step | 0.40 | 0% | 10% | 36 s | 17% (7 / 42) | – |

| 1.0 | DAG online | 1.76 | 18% | 19% | 8 s | 7% (14 / 198) | – |
| 1.0 | DAG lag 32 s | 2.51 | 16% | 36% | 32 s | 9% (25 / 294) | – |
| 1.0 | DAG online, once per step | 0.49 | 3% | 3% | 9 s | 4% (2 / 51) | – |
| 1.0 | DAG lag 32 s, once per step | 0.75 | 6% | 15% | 32 s | 11% (10 / 89) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
