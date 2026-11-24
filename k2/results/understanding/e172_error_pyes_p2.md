# E172b — the error look scored by first-token P(yes), threshold chosen leaving the video out

94 *error* questions, 14 dev videos; 66 looked at over the live log's segment (E119's prompt and frames), the rest: the reader. Objective. Mean yes + no mass of the first token: 0.538; thresholds 0.067 … 0.356; AUROC of P(yes) on the looked-at questions 0.794.

| Answers | balanced accuracy |
|---|---|
| P(yes) ≥ leave-one-video-out threshold (E172b) | 61.7% |
| P(yes) ≥ 0.5 (reported, not tested) | 61.7% |
| the reply's first word, else no (E119's replies) | 61.7% |
| the reply as E119 scored it (unanswered = wrong; reported) | 47.9% |
| 9B reader on `e100c_fine` | 50.0% |

E172b − first word: +0.0 (-6.1 … +6.0; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E172b, fixed before; E172’s): P(yes) with a held-out threshold helps the error look if E172b − first word is ≥ +4 points with the interval excluding 0: not met.
