# E113 — errors looked at over the live log's segment, with 3 reference frames of the step done correctly

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 52%.

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E113 | 63.8% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 68.2% |
| Preparation Error | 42 | 59.5% |
| Technique Error | 22 | 72.7% |
| Temperature Error | 4 | 50.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +13.8 (+5.9 … +22.1); VLM − reader: +13.8 (+5.9 … +22.1); 95 % intervals, videos resampled.
E113 − E108 (4B, 6 frames), same windows: +6.4 (-1.6 … +16.4); E108 57.4%.
E107 (frames of the stated window) − E113: +3.2 (-8.2 … +15.4); E107 67.0%.

Rule (EXPERIMENTS.md E113, fixed before): a reference of the step done correctly helps if E113 − E108 is ≥ +5 points with the interval excluding 0: not met (+6.4, -1.6 … +16.4).
