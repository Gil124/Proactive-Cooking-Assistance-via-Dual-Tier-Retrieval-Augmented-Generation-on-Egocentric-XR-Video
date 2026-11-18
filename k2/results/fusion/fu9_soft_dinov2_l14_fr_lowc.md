# FU9 — soft per-second evidence (dinov2_l14_fr_lowc, head lovo)

Head argmax right on 44% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 47.0% (228 / 485) | 23.3% (313 / 1341) | 33 / 63 (52%) |
| 0.25 | DAG online | 37.1% (180 / 485) | 6.1% (82 / 1341) | 20 / 63 (32%) |
| 0.25 | DAG lag 32 s | 44.5% (216 / 485) | 5.5% (74 / 1341) | 24 / 63 (38%) |
| 1.0 | DAG online | 38.1% (185 / 485) | 6.8% (91 / 1341) | 25 / 63 (40%) |
| 1.0 | DAG lag 32 s | 49.5% (240 / 485) | 8.1% (109 / 1341) | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.22 | 15% | 22% | 18 s | 50% (15 / 30) | – |
| 0.25 | DAG online | 0.18 | 19% | 24% | 20 s | 46% (16 / 35) | – |
| 0.25 | DAG lag 32 s | 0.18 | 0% | 18% | 40 s | 34% (12 / 35) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.53 | 15% | 22% | 18 s | 42% (31 / 73) | – |
| 0.25 | DAG online, once per step | 0.13 | 18% | 22% | 20 s | 58% (15 / 26) | – |
| 0.25 | DAG lag 32 s, once per step | 0.13 | 0% | 16% | 39 s | 42% (11 / 26) | – |

| 1.0 | DAG online | 0.31 | 21% | 24% | 10 s | 31% (16 / 52) | – |
| 1.0 | DAG lag 32 s | 0.40 | 7% | 27% | 38 s | 28% (18 / 65) | – |
| 1.0 | DAG online, once per step | 0.31 | 19% | 22% | 9 s | 31% (15 / 48) | – |
| 1.0 | DAG lag 32 s, once per step | 0.40 | 7% | 25% | 35 s | 27% (17 / 64) | – |

Cost: head training (all folds) 26 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
