# E107 — the annotated errors, looked at directly: 4B VLM on 6 frames of the question's window

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 35%.

| Answers | balanced accuracy |
|---|---|
| 4B VLM, 6 frames of the window (E107) | 67.0% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 63.6% |
| Preparation Error | 42 | 71.4% |
| Technique Error | 22 | 72.7% |
| Temperature Error | 4 | 50.0% |
| Timing Error | 4 | 25.0% |

VLM − chance: +17.0 (+11.3 … +23.9); VLM − reader: +17.0 (+11.3 … +23.9); 95 % intervals, videos resampled.

Rule (EXPERIMENTS.md E107, fixed before): the errors are visible to the local VLM if its balanced accuracy − 50 % is ≥ +5 points with the interval excluding 0: met.
