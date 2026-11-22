# FU9 — soft per-second evidence (cradio4_so400m, head lovo)

Head argmax right on 56% of 2535 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 57.1% (277 / 485) | 22.8% (306 / 1341) | 39 / 63 (62%) |
| 0.25 | DAG online | 46.0% (223 / 485) | 7.3% (98 / 1341) | 24 / 63 (38%) |
| 0.25 | DAG lag 32 s | 53.6% (260 / 485) | 8.1% (109 / 1341) | 30 / 63 (48%) |
| 1.0 | DAG online | 46.4% (225 / 485) | 8.0% (107 / 1341) | 30 / 63 (48%) |
| 1.0 | DAG lag 32 s | 55.3% (268 / 485) | 9.7% (130 / 1341) | 32 / 63 (51%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 22% | 28% | 19 s | 41% (19 / 46) | – |
| 0.25 | DAG online | 0.17 | 9% | 12% | 16 s | 36% (8 / 22) | – |
| 0.25 | DAG lag 32 s | 0.13 | 1% | 15% | 40 s | 37% (10 / 27) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.61 | 22% | 28% | 21 s | 44% (40 / 91) | – |
| 0.25 | DAG online, once per step | 0.13 | 7% | 10% | 19 s | 36% (8 / 22) | – |
| 0.25 | DAG lag 32 s, once per step | 0.09 | 0% | 12% | 44 s | 36% (8 / 22) | – |

| 1.0 | DAG online | 0.26 | 16% | 22% | 4 s | 34% (15 / 44) | – |
| 1.0 | DAG lag 32 s | 0.35 | 6% | 21% | 34 s | 23% (14 / 62) | – |
| 1.0 | DAG online, once per step | 0.31 | 15% | 21% | 4 s | 38% (16 / 42) | – |
| 1.0 | DAG lag 32 s, once per step | 0.39 | 6% | 21% | 34 s | 23% (14 / 61) | – |

Cost: head training (all folds) 44 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
