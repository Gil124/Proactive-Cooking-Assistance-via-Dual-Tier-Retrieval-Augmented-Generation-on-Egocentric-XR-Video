# FU9 — soft per-second evidence (eupe_vitb16, head e39)

Head argmax right on 22% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 22% | 72% | 12 / 63 (19%) |
| 0.25 | DAG online | 24% | 38% | 11 / 63 (17%) |
| 0.25 | DAG lag 32 s | 30% | 41% | 13 / 63 (21%) |
| 1.0 | DAG online | 29% | 40% | 15 / 63 (24%) |
| 1.0 | DAG lag 32 s | 37% | 45% | 19 / 63 (30%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 2.36 | 15% | 15% | 7 s | 4% (10 / 281) | – |
| 0.25 | DAG online | 0.74 | 6% | 6% | 18 s | 4% (4 / 90) | – |
| 0.25 | DAG lag 32 s | 0.44 | 0% | 6% | 36 s | 7% (4 / 60) | – |
| 0.25 | argmax 12-of-16 s, once per step | 2.36 | 4% | 4% | 20 s | 4% (10 / 277) | – |
| 0.25 | DAG online, once per step | 0.61 | 6% | 6% | 18 s | 5% (4 / 74) | – |
| 0.25 | DAG lag 32 s, once per step | 0.39 | 0% | 6% | 36 s | 8% (4 / 52) | – |

| 1.0 | DAG online | 1.97 | 15% | 16% | 8 s | 5% (12 / 229) | – |
| 1.0 | DAG lag 32 s | 1.92 | 9% | 19% | 31 s | 7% (15 / 226) | – |
| 1.0 | DAG online, once per step | 1.31 | 12% | 12% | 12 s | 5% (8 / 149) | – |
| 1.0 | DAG lag 32 s, once per step | 1.40 | 4% | 13% | 38 s | 6% (10 / 158) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
