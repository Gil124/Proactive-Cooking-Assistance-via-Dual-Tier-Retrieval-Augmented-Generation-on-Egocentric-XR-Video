# E117 — errors looked at over the live log's segment, with 3 reference frames of the step done correctly

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 55%.

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E117 | 63.8% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 59.1% |
| Preparation Error | 42 | 66.7% |
| Technique Error | 22 | 72.7% |
| Temperature Error | 4 | 25.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +13.8 (+5.0 … +23.9); VLM − reader: +13.8 (+5.0 … +23.9); 95 % intervals, videos resampled.
E117 − E108 (4B, 6 frames), same windows: +6.4 (-2.8 … +16.7); E108 57.4%.
E107 (frames of the stated window) − E117: +3.2 (-9.6 … +15.8); E107 67.0%.

Rule (EXPERIMENTS.md E117, fixed before): a reference of the step done correctly helps if E117 − E108 is ≥ +5 points with the interval excluding 0: not met (+6.4, -2.8 … +16.7).
