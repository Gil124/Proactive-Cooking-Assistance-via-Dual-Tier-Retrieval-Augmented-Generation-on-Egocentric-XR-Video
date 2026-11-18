# FU9 — soft per-second evidence (dinov2_l14, head joint)

Head argmax right on 51% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 54% | 31% | 38 / 63 (60%) |
| 0.25 | DAG online | 47% | 8% | 26 / 63 (41%) |
| 0.25 | DAG lag 32 s | 56% | 8% | 34 / 63 (54%) |
| 1.0 | DAG online | 46% | 8% | 31 / 63 (49%) |
| 1.0 | DAG lag 32 s | 55% | 10% | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.40 | 30% | 33% | 16 s | 40% (22 / 55) | – |
| 0.25 | DAG online | 0.04 | 13% | 16% | 16 s | 61% (11 / 18) | – |
| 0.25 | DAG lag 32 s | 0.04 | 0% | 19% | 42 s | 52% (13 / 25) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.79 | 27% | 34% | 24 s | 45% (51 / 114) | – |
| 0.25 | DAG online, once per step | 0.04 | 13% | 16% | 19 s | 85% (11 / 13) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 0% | 18% | 41 s | 63% (12 / 19) | – |

| 1.0 | DAG online | 0.35 | 18% | 21% | 7 s | 32% (16 / 50) | – |
| 1.0 | DAG lag 32 s | 0.49 | 6% | 33% | 38 s | 31% (22 / 71) | – |
| 1.0 | DAG online, once per step | 0.35 | 19% | 21% | 7 s | 38% (18 / 47) | – |
| 1.0 | DAG lag 32 s, once per step | 0.49 | 6% | 33% | 38 s | 38% (27 / 71) | – |

Cost: head training (all folds) 21 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
