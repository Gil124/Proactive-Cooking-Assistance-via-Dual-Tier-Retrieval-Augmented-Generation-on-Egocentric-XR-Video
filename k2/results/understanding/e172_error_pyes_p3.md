# E172c — the error look scored by first-token P(yes), threshold chosen leaving the video out

94 *error* questions, 14 dev videos; 66 looked at over the live log's segment (E121's prompt and frames), the rest: the reader. Objective. Mean yes + no mass of the first token: 0.996; thresholds 0.182 … 0.202; AUROC of P(yes) on the looked-at questions 0.671.

| Answers | balanced accuracy |
|---|---|
| P(yes) ≥ leave-one-video-out threshold (E172c) | 62.8% |
| P(yes) ≥ 0.5 (reported, not tested) | 56.4% |
| the reply's first word, else no (E121's replies) | 56.4% |
| the reply as E121 scored it (unanswered = wrong; reported) | 56.4% |
| 9B reader on `e100c_fine` | 50.0% |

E172c − first word: +6.4 (+0.0 … +12.7; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E172c, fixed before; E172’s): P(yes) with a held-out threshold helps the error look if E172c − first word is ≥ +4 points with the interval excluding 0: not met.
