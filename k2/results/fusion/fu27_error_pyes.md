# FU27: unprompted error alerts by first-token P(yes), threshold held out by video (CaptainCook4D dev; objective)

413 finished steps of the live fine log, 63 with an annotated visual error (E118's items). E118 (text replies, wording 1): balanced 48.5 %.

| Wording | AUROC | permutation p | balanced (held out) | − 50 (95 % interval, videos resampled) | said yes | precision | rule |
|---|---|---|---|---|---|---|---|
| 1 | 0.528 | 0.5597 | 55.2% | +5.2 (-3.2 … +16.0) | 88 | 21.6% | not met |
| 2 | 0.523 | 0.1549 | 52.4% | +2.4 (-2.8 … +12.3) | 101 | 17.8% | not met |
| 3 | 0.559 | 0.0665 | 52.6% | +2.6 (-6.2 … +12.6) | 152 | 17.1% | not met |

Rule (EXPERIMENTS.md FU27, fixed before): per wording, held-out balanced − 50 ≥ +5 points and AUROC above chance (permutation p < 0.05, labels shuffled within video); met in ≥ 2 of 3 wordings: not met (0 of 3). The video-resampled interval is reported only: a stub of random scores passed it (it cannot see that a fixed score is a fluke).
