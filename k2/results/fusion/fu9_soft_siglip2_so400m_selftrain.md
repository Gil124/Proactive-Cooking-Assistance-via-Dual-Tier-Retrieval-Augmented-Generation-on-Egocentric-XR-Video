# FU9 — soft per-second evidence (siglip2_so400m, head selftrain)

Head argmax right on 61% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 61.0% (296 / 485) | 21.0% (282 / 1341) | 40 / 63 (63%) |
| 0.25 | DAG online | 53.6% (260 / 485) | 10.4% (140 / 1341) | 33 / 63 (52%) |
| 0.25 | DAG lag 32 s | 59.4% (288 / 485) | 11.3% (151 / 1341) | 36 / 63 (57%) |
| 1.0 | DAG online | 53.8% (261 / 485) | 10.2% (137 / 1341) | 32 / 63 (51%) |
| 1.0 | DAG lag 32 s | 58.4% (283 / 485) | 11.6% (155 / 1341) | 36 / 63 (57%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.62 | 42% | 46% | 15 s | 33% (31 / 95) | – |
| 0.25 | DAG online | 0.35 | 33% | 37% | 11 s | 36% (26 / 72) | – |
| 0.25 | DAG lag 32 s | 0.35 | 9% | 34% | 34 s | 32% (24 / 75) | – |
| 0.25 | argmax 12-of-16 s, once per step | 1.10 | 43% | 48% | 16 s | 38% (63 / 168) | – |
| 0.25 | DAG online, once per step | 0.22 | 27% | 31% | 11 s | 51% (21 / 41) | – |
| 0.25 | DAG lag 32 s, once per step | 0.22 | 7% | 27% | 34 s | 42% (18 / 43) | – |

| 1.0 | DAG online | 0.53 | 31% | 36% | 7 s | 33% (27 / 81) | – |
| 1.0 | DAG lag 32 s | 0.53 | 9% | 33% | 34 s | 27% (22 / 82) | – |
| 1.0 | DAG online, once per step | 0.40 | 22% | 25% | 6 s | 29% (17 / 58) | – |
| 1.0 | DAG lag 32 s, once per step | 0.40 | 9% | 28% | 34 s | 32% (19 / 59) | – |

Cost: head training (all folds) 40 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
