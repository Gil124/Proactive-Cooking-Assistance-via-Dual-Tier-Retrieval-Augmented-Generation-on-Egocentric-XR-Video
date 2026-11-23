# E121 — errors looked at where the live fine step log puts the step (no annotated window) — paraphrased prompt

94 *error* questions, 14 dev videos (gold yes = the video's annotated error, no = another video's error of the same category, same window). Objective. The VLM answered yes to 36%; the log lacked the step for 28 (the reader's answer).

| Answers | balanced accuracy |
|---|---|
| 4B VLM, E121 | 56.4% |
| 9B reader on `e100c_fine` (memory) | 50.0% |

| Tag | n | VLM accuracy |
|---|---|---|
| Measurement Error | 22 | 54.5% |
| Preparation Error | 42 | 59.5% |
| Technique Error | 22 | 54.5% |
| Temperature Error | 4 | 25.0% |
| Timing Error | 4 | 75.0% |

VLM − chance: +6.4 (+1.3 … +12.0); VLM − reader: +6.4 (+1.3 … +12.0); 95 % intervals, videos resampled.
E121 − E108 (4B, 6 frames), same windows: -1.1 (-5.4 … +4.2); E108 57.4%.
E107 (frames of the stated window) − E121: +10.6 (+1.1 … +20.3); E107 67.0%.

Rule (EXPERIMENTS.md E121, fixed before): the error look holds under another wording if E121 − reader is ≥ +5 points with the interval excluding 0: met (+6.4, +1.3 … +12.0).
