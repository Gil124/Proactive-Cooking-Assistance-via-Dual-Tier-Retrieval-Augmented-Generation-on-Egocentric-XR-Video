# FU9 — soft per-second evidence (siglip2_so400m, head lovo)

Head argmax right on 53% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 52.4% (254 / 485) | 30.0% (402 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 50.1% (243 / 485) | 9.5% (128 / 1341) | 33 / 63 (52%) |
| 0.25 | DAG lag 32 s | 60.0% (291 / 485) | 10.2% (137 / 1341) | 39 / 63 (62%) |
| 1.0 | DAG online | 47.4% (230 / 485) | 9.0% (121 / 1341) | 31 / 63 (49%) |
| 1.0 | DAG lag 32 s | 60.6% (294 / 485) | 11.4% (153 / 1341) | 40 / 63 (63%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.26 | 13% | 21% | 24 s | 37% (14 / 38) | – |
| 0.25 | DAG online | 0.26 | 24% | 31% | 22 s | 46% (21 / 46) | – |
| 0.25 | DAG lag 32 s | 0.40 | 3% | 31% | 42 s | 34% (21 / 62) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.57 | 13% | 21% | 24 s | 45% (41 / 92) | – |
| 0.25 | DAG online, once per step | 0.22 | 22% | 30% | 22 s | 59% (20 / 34) | – |
| 0.25 | DAG lag 32 s, once per step | 0.22 | 3% | 31% | 42 s | 57% (21 / 37) | – |

| 1.0 | DAG online | 0.44 | 25% | 30% | 9 s | 34% (21 / 62) | – |
| 1.0 | DAG lag 32 s | 0.49 | 3% | 36% | 40 s | 33% (24 / 72) | – |
| 1.0 | DAG online, once per step | 0.26 | 18% | 18% | 7 s | 29% (12 / 41) | – |
| 1.0 | DAG lag 32 s, once per step | 0.22 | 1% | 25% | 40 s | 39% (17 / 44) | – |

Cost: head training (all folds) 14 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
