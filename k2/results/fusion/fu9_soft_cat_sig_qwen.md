# FU9 — soft per-second evidence (cat_sig_qwen, head lovo)

Head argmax right on 52% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 54.2% (263 / 485) | 20.0% (268 / 1341) | 37 / 63 (59%) |
| 0.25 | DAG online | 42.5% (206 / 485) | 5.5% (74 / 1341) | 22 / 63 (35%) |
| 0.25 | DAG lag 32 s | 50.7% (246 / 485) | 6.3% (85 / 1341) | 27 / 63 (43%) |
| 1.0 | DAG online | 42.5% (206 / 485) | 6.8% (91 / 1341) | 26 / 63 (41%) |
| 1.0 | DAG lag 32 s | 55.1% (267 / 485) | 8.0% (107 / 1341) | 34 / 63 (54%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 27% | 33% | 18 s | 41% (22 / 54) | – |
| 0.25 | DAG online | 0.13 | 16% | 19% | 14 s | 46% (13 / 28) | – |
| 0.25 | DAG lag 32 s | 0.22 | 3% | 19% | 39 s | 33% (13 / 39) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.62 | 27% | 33% | 18 s | 66% (71 / 108) | – |
| 0.25 | DAG online, once per step | 0.13 | 16% | 19% | 14 s | 52% (13 / 25) | – |
| 0.25 | DAG lag 32 s, once per step | 0.18 | 3% | 19% | 39 s | 43% (13 / 30) | – |

| 1.0 | DAG online | 0.26 | 22% | 30% | 12 s | 38% (20 / 52) | – |
| 1.0 | DAG lag 32 s | 0.31 | 0% | 24% | 38 s | 27% (16 / 59) | – |
| 1.0 | DAG online, once per step | 0.26 | 19% | 25% | 11 s | 40% (18 / 45) | – |
| 1.0 | DAG lag 32 s, once per step | 0.31 | 0% | 21% | 38 s | 26% (14 / 54) | – |

Cost: head training (all folds) 40 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
