# E119 — errors looked at where the live fine step log puts the step (no annotated window) — paraphrased prompt

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 26%; the log lacked the step for 28 (the reader's answer).

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E119 | 47.9% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 45.5% |
| Preparation Error | 42 | 47.6% |
| Technique Error | 22 | 59.1% |
| Temperature Error | 4 | 0.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: -2.1 (-8.2 … +3.6); VLM − reader: -2.1 (-8.2 … +3.6); 95 % intervals, videos resampled.
E119 − E108 (4B, 6 frames), same windows: -9.6 (-19.5 … +0.0); E108 57.4%.
E107 (frames of the stated window) − E119: +19.1 (+9.8 … +29.2); E107 67.0%.

Rule (EXPERIMENTS.md E119, fixed before): the error look holds under another wording if E119 − reader is ≥ +5 points with the interval excluding 0: not met (-2.1, -8.2 … +3.6).
