# FU9 — soft per-second evidence (cat_sig_dino_qwen, head lovo)

Head argmax right on 54% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 57.1% (277 / 485) | 17.3% (232 / 1341) | 41 / 63 (65%) |
| 0.25 | DAG online | 45.6% (221 / 485) | 5.4% (73 / 1341) | 22 / 63 (35%) |
| 0.25 | DAG lag 32 s | 54.4% (264 / 485) | 6.0% (81 / 1341) | 29 / 63 (46%) |
| 1.0 | DAG online | 48.0% (233 / 485) | 6.0% (80 / 1341) | 31 / 63 (49%) |
| 1.0 | DAG lag 32 s | 61.2% (297 / 485) | 7.4% (99 / 1341) | 39 / 63 (62%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.35 | 24% | 24% | 16 s | 29% (16 / 55) | – |
| 0.25 | DAG online | 0.18 | 21% | 24% | 12 s | 38% (16 / 42) | – |
| 0.25 | DAG lag 32 s | 0.18 | 3% | 27% | 38 s | 39% (18 / 46) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.62 | 25% | 25% | 16 s | 50% (48 / 96) | – |
| 0.25 | DAG online, once per step | 0.13 | 21% | 21% | 12 s | 48% (15 / 31) | – |
| 0.25 | DAG lag 32 s, once per step | 0.13 | 3% | 24% | 38 s | 53% (17 / 32) | – |

| 1.0 | DAG online | 0.31 | 19% | 25% | 10 s | 28% (17 / 61) | – |
| 1.0 | DAG lag 32 s | 0.26 | 1% | 25% | 37 s | 30% (17 / 56) | – |
| 1.0 | DAG online, once per step | 0.26 | 16% | 21% | 10 s | 30% (15 / 50) | – |
| 1.0 | DAG lag 32 s, once per step | 0.22 | 1% | 22% | 38 s | 37% (17 / 46) | – |

Cost: head training (all folds) 41 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
