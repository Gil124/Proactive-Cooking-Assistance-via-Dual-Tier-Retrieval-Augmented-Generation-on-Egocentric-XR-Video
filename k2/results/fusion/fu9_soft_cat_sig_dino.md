# FU9 — soft per-second evidence (cat_sig_dino, head lovo)

Head argmax right on 53% of 2515 K1-step seconds (leave one video out).

## Tracking at FU2's call times (as FU3; FU3b best: DAG lag 32 s 43 % right, 18 % non-K1 given a step)

| β | Tracker | K1-step calls right | non-K1 calls given a K1 step | K1 steps right (plurality) |
|---|---|---|---|---|
| 0.25 | argmax | 54.0% (262 / 485) | 20.4% (274 / 1341) | 39 / 63 (62%) |
| 0.25 | DAG online | 47.2% (229 / 485) | 5.4% (73 / 1341) | 27 / 63 (43%) |
| 0.25 | DAG lag 32 s | 55.5% (269 / 485) | 6.1% (82 / 1341) | 35 / 63 (56%) |
| 1.0 | DAG online | 47.6% (231 / 485) | 6.3% (84 / 1341) | 29 / 63 (46%) |
| 1.0 | DAG lag 32 s | 58.1% (282 / 485) | 6.9% (92 / 1341) | 36 / 63 (57%) |

## Order / omission detection on FU4's synthetic deviations (13 K1-clean videos, per-second streams)

Rule: recall ≤ 60 s ≥ 0.5 at ≤ 1 false alert / 10 min and precision ≥ 0.7.

| β | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s | median delay | precision | rule |
|---|---|---|---|---|---|---|---|
| 0.25 | argmax 12-of-16 s | 0.31 | 27% | 36% | 19 s | 41% (24 / 58) | – |
| 0.25 | DAG online | 0.09 | 18% | 18% | 18 s | 55% (12 / 22) | – |
| 0.25 | DAG lag 32 s | 0.13 | 1% | 22% | 44 s | 45% (15 / 33) | – |
| 0.25 | argmax 12-of-16 s, once per step | 0.57 | 27% | 36% | 19 s | 56% (65 / 117) | – |
| 0.25 | DAG online, once per step | 0.09 | 18% | 18% | 18 s | 65% (13 / 20) | – |
| 0.25 | DAG lag 32 s, once per step | 0.13 | 1% | 22% | 44 s | 47% (15 / 32) | – |

| 1.0 | DAG online | 0.35 | 25% | 33% | 14 s | 33% (22 / 66) | – |
| 1.0 | DAG lag 32 s | 0.44 | 6% | 36% | 42 s | 30% (24 / 81) | – |
| 1.0 | DAG online, once per step | 0.26 | 19% | 24% | 14 s | 36% (18 / 50) | – |
| 1.0 | DAG lag 32 s, once per step | 0.44 | 4% | 28% | 44 s | 30% (21 / 69) | – |

Cost: head training (all folds) 22 s; detector per second of video median 0.0 ms (Mac CPU, includes the 32 s lag).
