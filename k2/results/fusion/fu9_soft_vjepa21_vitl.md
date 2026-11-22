# FU9 — soft per-second evidence (vjepa21_vitl, head lovo)

Head argmax right on 39% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 42.5% (206 / 485) | 41.1% (551 / 1341) | 35 / 63 (56%) |
| 0.25 | DAG online | 32.2% (156 / 485) | 16.7% (224 / 1341) | 16 / 63 (25%) |
| 0.25 | DAG lag 32 s | 38.6% (187 / 485) | 19.2% (258 / 1341) | 22 / 63 (35%) |
| 1.0 | DAG online | 33.4% (162 / 485) | 17.4% (234 / 1341) | 19 / 63 (30%) |
| 1.0 | DAG lag 32 s | 40.8% (198 / 485) | 20.4% (274 / 1341) | 21 / 63 (33%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.52 | 15% | 19% | 14 s | 16% (13 / 81) | – |
| 0.25 | DAG online | 0.26 | 15% | 18% | 26 s | 43% (15 / 35) | – |
| 0.25 | DAG lag 32 s | 0.31 | 7% | 18% | 34 s | 30% (12 / 40) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.92 | 16% | 19% | 16 s | 31% (37 / 118) | – |
| 0.25 | DAG online, once per step | 0.17 | 10% | 12% | 27 s | 33% (8 / 24) | – |
| 0.25 | DAG lag 32 s, once per step | 0.17 | 7% | 18% | 34 s | 48% (12 / 25) | – |

| 1.0 | DAG online | 1.00 | 22% | 30% | 7 s | 19% (23 / 120) | – |
| 1.0 | DAG lag 32 s | 0.79 | 13% | 31% | 34 s | 22% (21 / 97) | – |
| 1.0 | DAG online, once per step | 0.44 | 12% | 18% | 13 s | 23% (12 / 52) | – |
| 1.0 | DAG lag 32 s, once per step | 0.44 | 7% | 24% | 36 s | 29% (16 / 56) | – |

Cost: head training (all folds) 19 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
