# FU9 — soft per-second evidence (eupe_vitb16, head lovo)

Head argmax right on 48% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 49% | 39% | 32 / 63 (51%) |
| 0.25 | DAG online | 42% | 11% | 19 / 63 (30%) |
| 0.25 | DAG lag 32 s | 49% | 13% | 26 / 63 (41%) |
| 1.0 | DAG online | 40% | 12% | 21 / 63 (33%) |
| 1.0 | DAG lag 32 s | 50% | 16% | 28 / 63 (44%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.17 | 10% | 16% | 25 s | 37% (11 / 30) | – |
| 0.25 | DAG online | 0.13 | 10% | 18% | 29 s | 46% (12 / 26) | – |
| 0.25 | DAG lag 32 s | 0.22 | 3% | 15% | 39 s | 27% (10 / 37) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.35 | 10% | 16% | 25 s | 47% (27 / 58) | – |
| 0.25 | DAG online, once per step | 0.09 | 9% | 16% | 29 s | 69% (11 / 16) | – |
| 0.25 | DAG lag 32 s, once per step | 0.13 | 3% | 13% | 39 s | 43% (9 / 21) | – |

| 1.0 | DAG online | 0.48 | 12% | 18% | 13 s | 20% (12 / 60) | – |
| 1.0 | DAG lag 32 s | 0.39 | 1% | 18% | 46 s | 21% (12 / 56) | – |
| 1.0 | DAG online, once per step | 0.39 | 9% | 15% | 22 s | 22% (10 / 45) | – |
| 1.0 | DAG lag 32 s, once per step | 0.26 | 1% | 15% | 42 s | 26% (10 / 38) | – |

Cost: head training (all folds) 12 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
