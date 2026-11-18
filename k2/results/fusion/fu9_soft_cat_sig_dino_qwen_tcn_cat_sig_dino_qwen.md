# FU9 — soft per-second evidence (cat_sig_dino_qwen, head post:data/e44_post/tcn_cat_sig_dino_qwen)

Head argmax right on 63% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 63.1% (306 / 485) | 14.0% (188 / 1341) | 43 / 63 (68%) |
| 0.25 | DAG online | 48.2% (234 / 485) | 9.8% (132 / 1341) | 26 / 63 (41%) |
| 0.25 | DAG lag 32 s | 57.7% (280 / 485) | 10.5% (141 / 1341) | 37 / 63 (59%) |
| 1.0 | DAG online | 51.5% (250 / 485) | 9.6% (129 / 1341) | 33 / 63 (52%) |
| 1.0 | DAG lag 32 s | 57.5% (279 / 485) | 10.9% (146 / 1341) | 37 / 63 (59%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.66 | 46% | 49% | 15 s | 30% (33 / 109) | – |
| 0.25 | DAG online | 0.18 | 21% | 24% | 15 s | 48% (16 / 33) | – |
| 0.25 | DAG lag 32 s | 0.18 | 3% | 27% | 36 s | 50% (18 / 36) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.88 | 46% | 49% | 15 s | 46% (71 / 153) | – |
| 0.25 | DAG online, once per step | 0.18 | 21% | 24% | 15 s | 53% (18 / 34) | – |
| 0.25 | DAG lag 32 s, once per step | 0.18 | 3% | 25% | 36 s | 53% (19 / 36) | – |

| 1.0 | DAG online | 0.26 | 28% | 34% | 8 s | 40% (23 / 58) | – |
| 1.0 | DAG lag 32 s | 0.35 | 3% | 31% | 34 s | 30% (21 / 70) | – |
| 1.0 | DAG online, once per step | 0.22 | 28% | 34% | 8 s | 57% (25 / 44) | – |
| 1.0 | DAG lag 32 s, once per step | 0.35 | 3% | 31% | 34 s | 39% (23 / 59) | – |

Cost: head training (all folds) 0 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
