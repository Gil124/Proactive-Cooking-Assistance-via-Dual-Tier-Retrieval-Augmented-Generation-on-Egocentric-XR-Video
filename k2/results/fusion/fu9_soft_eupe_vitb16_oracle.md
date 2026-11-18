# FU9 — soft per-second evidence (eupe_vitb16, head oracle)

Head argmax right on 100% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 99% | 1% | 63 / 63 (100%) |
| 0.25 | DAG online | 91% | 2% | 59 / 63 (94%) |
| 0.25 | DAG lag 32 s | 97% | 1% | 61 / 63 (97%) |
| 1.0 | DAG online | 96% | 1% | 60 / 63 (95%) |
| 1.0 | DAG lag 32 s | 97% | 1% | 61 / 63 (97%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 90% | 90% | 11 s | 49% (60 / 123) | – |
| 0.25 | DAG online | 0.04 | 52% | 54% | 6 s | 84% (36 / 43) | met |
| 0.25 | DAG lag 32 s | 0.04 | 1% | 51% | 32 s | 73% (35 / 48) | met |
| 0.25 | argmax 12-of-16 s, once per step | 0.26 | 91% | 91% | 11 s | 69% (109 / 157) | – |
| 0.25 | DAG online, once per step | 0.04 | 54% | 55% | 6 s | 95% (37 / 39) | met |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 1% | 51% | 32 s | 80% (35 / 44) | met |

| 1.0 | DAG online | 0.04 | 93% | 93% | 1 s | 57% (62 / 108) | – |
| 1.0 | DAG lag 32 s | 0.04 | 1% | 91% | 32 s | 61% (62 / 102) | – |
| 1.0 | DAG online, once per step | 0.04 | 93% | 93% | 1 s | 91% (72 / 79) | met |
| 1.0 | DAG lag 32 s, once per step | 0.04 | 1% | 91% | 32 s | 93% (68 / 73) | met |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
