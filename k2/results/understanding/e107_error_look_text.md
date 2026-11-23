# E107b — text-only control: the 4B asked the same error questions with no frames

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 3%.

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E107b | 51.1% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 50.0% |
| Preparation Error | 42 | 52.4% |
| Technique Error | 22 | 50.0% |
| Temperature Error | 4 | 50.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +1.1 (-2.6 … +5.0); VLM − reader: +1.1 (-2.6 … +5.0); 95 % intervals, videos resampled.
E107 (frames of the stated window) − E107b: +16.0 (+11.9 … +20.4); E107 67.0%.

Rule (EXPERIMENTS.md E107b, fixed before): E107's score comes from the frames if E107 − text-only is ≥ +5 points with the interval excluding 0: met.
