# FU9 — soft per-second evidence (dinov2_l14_lowc, head lovo)

Head argmax right on 42% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 46.4% (225 / 485) | 32.7% (438 / 1341) | 31 / 63 (49%) |
| 0.25 | DAG online | 35.3% (171 / 485) | 9.3% (125 / 1341) | 18 / 63 (29%) |
| 0.25 | DAG lag 32 s | 41.4% (201 / 485) | 9.0% (121 / 1341) | 23 / 63 (37%) |
| 1.0 | DAG online | 35.3% (171 / 485) | 9.6% (129 / 1341) | 20 / 63 (32%) |
| 1.0 | DAG lag 32 s | 44.5% (216 / 485) | 11.1% (149 / 1341) | 25 / 63 (40%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.13 | 7% | 13% | 30 s | 41% (9 / 22) | – |
| 0.25 | DAG online | 0.04 | 6% | 18% | 32 s | 60% (12 / 20) | – |
| 0.25 | DAG lag 32 s | 0.04 | 0% | 13% | 51 s | 47% (9 / 19) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.40 | 6% | 12% | 30 s | 36% (22 / 61) | – |
| 0.25 | DAG online, once per step | 0.04 | 4% | 16% | 34 s | 79% (11 / 14) | – |
| 0.25 | DAG lag 32 s, once per step | 0.04 | 0% | 12% | 50 s | 57% (8 / 14) | – |

| 1.0 | DAG online | 0.18 | 12% | 13% | 4 s | 31% (9 / 29) | – |
| 1.0 | DAG lag 32 s | 0.26 | 3% | 15% | 47 s | 21% (10 / 48) | – |
| 1.0 | DAG online, once per step | 0.22 | 10% | 12% | 2 s | 39% (13 / 33) | – |
| 1.0 | DAG lag 32 s, once per step | 0.31 | 3% | 13% | 46 s | 23% (11 / 48) | – |

Cost: head training (all folds) 13 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
