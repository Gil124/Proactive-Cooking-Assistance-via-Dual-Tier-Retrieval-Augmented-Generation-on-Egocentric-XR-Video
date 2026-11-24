# E172 — the error look scored by first-token P(yes), threshold chosen leaving the video out

94 *error* questions, 14 dev videos; 66 looked at over the live log's segment (E108's prompt and frames), the rest: the reader. Objective. Mean yes + no mass of the first token: 0.764; thresholds 0.045 … 0.339; AUROC of P(yes) on the looked-at questions 0.720.

| Answers | balanced accuracy |
|---|---|
| P(yes) ≥ leave-one-video-out threshold (E172) | 59.6% |
| P(yes) ≥ 0.5 (reported, not tested) | 59.6% |
| the reply's first word, else no (E108's replies) | 58.5% |
| the reply as E108 scored it (unanswered = wrong; reported) | 57.4% |
| 9B reader on `e100c_fine` | 50.0% |

E172 − first word: +1.1 (-7.4 … +9.6; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E172, fixed before): P(yes) with a held-out threshold helps the error look if E172 − first word is ≥ +4 points with the interval excluding 0: not met.
