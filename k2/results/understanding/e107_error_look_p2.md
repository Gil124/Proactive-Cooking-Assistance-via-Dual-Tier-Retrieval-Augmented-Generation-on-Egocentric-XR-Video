# E120 — the annotated errors, looked at directly: 4B VLM on 6 frames of the question's window — paraphrased prompt

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 51%.

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E120 | 67.0% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 68.2% |
| Preparation Error | 42 | 64.3% |
| Technique Error | 22 | 77.3% |
| Temperature Error | 4 | 50.0% |
| Timing Error | 4 | 50.0% |

VLM − chance: +17.0 (+9.1 … +25.0); VLM − reader: +17.0 (+9.1 … +25.0); 95 % intervals, videos resampled.
E107 (frames of the stated window) − E120: +0.0 (-7.4 … +9.6); E107 67.0%.

Rule (EXPERIMENTS.md E120, fixed before): the errors stay visible under another wording if E120's balanced accuracy − 50 % is ≥ +5 points with the interval excluding 0: met (+17.0, +9.1 … +25.0).
