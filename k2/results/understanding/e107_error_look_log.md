# E108 — errors looked at where the live fine step log puts the step (no annotated window)

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 30%; the log lacked the step for 28 (the reader's answer).

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E108 | 57.4% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 63.6% |
| Preparation Error | 42 | 57.1% |
| Technique Error | 22 | 59.1% |
| Temperature Error | 4 | 25.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +7.4 (+2.8 … +12.0); VLM − reader: +7.4 (+2.8 … +12.0); 95 % intervals, videos resampled.
E107 (frames of the stated window) − E108: +9.6 (+1.7 … +19.0); E107 67.0%.

Rule (EXPERIMENTS.md E108, fixed before): the live log's windows let the VLM answer errors if E108 − reader is ≥ +5 points with the interval excluding 0: met.
