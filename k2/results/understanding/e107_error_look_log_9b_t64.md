# E109b — errors looked at where the live fine step log puts the step (no annotated window)

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 18%; the log lacked the step for 28 (the reader's answer).

| Answers | balanced accuracy |
|---|---|
| 9B VLM, E109b | 42.6% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 27.3% |
| Preparation Error | 42 | 45.2% |
| Technique Error | 22 | 54.5% |
| Temperature Error | 4 | 0.0% |
| Timing Error | 4 | 75.0% |

VLM − chance: -7.4 (-13.7 … +1.3); VLM − reader: -7.4 (-13.7 … +1.3); 95 % intervals, videos resampled.
E109b − E108 (4B, 6 frames), same windows: -14.9 (-24.0 … -3.7); E108 57.4%.
E107 (frames of the stated window) − E109b: +24.5 (+13.5 … +34.5); E107 67.0%.

Rule (EXPERIMENTS.md E109b, fixed before): the 9B looks better than the 4B if E109b − E108 is ≥ +5 points with the interval excluding 0: not met (-14.9, -24.0 … -3.7).
