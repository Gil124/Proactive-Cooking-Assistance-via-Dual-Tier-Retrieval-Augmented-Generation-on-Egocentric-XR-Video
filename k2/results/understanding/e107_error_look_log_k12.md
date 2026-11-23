# E111 — errors looked at where the live fine step log puts the step (no annotated window)

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 27%; the log lacked the step for 28 (the reader's answer).

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E111 | 55.3% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 50.0% |
| Preparation Error | 42 | 59.5% |
| Technique Error | 22 | 54.5% |
| Temperature Error | 4 | 50.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +5.3 (-1.6 … +12.0); VLM − reader: +5.3 (-1.6 … +12.0); 95 % intervals, videos resampled.
E111 − E108 (4B, 6 frames), same windows: -2.1 (-7.3 … +2.8); E108 57.4%.
E107 (frames of the stated window) − E111: +11.7 (+3.1 … +20.3); E107 67.0%.

Rule (EXPERIMENTS.md E111, fixed before): more frames help if E111 − E108 is ≥ +5 points with the interval excluding 0: not met (-2.1, -7.3 … +2.8).
