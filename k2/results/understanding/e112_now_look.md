# E112 — *now* by looking: the 4B picks the sub-step from the recipe's list (4 frames up to the asked time)

161 *now* questions, 14 dev videos. Objective: the answer is exactly the annotated sub-step. The VLM chose "none of these" for 64%.

| Answer | exact sub-step |
|---|---|
| 4B look (E112) | 12.4% |
| fine log by rule (E102) | 57.8% |

Look − rule: -45.3 (-53.5 … -37.1; 95 % interval, videos resampled).

Rule (EXPERIMENTS.md E112, fixed before): looking beats the log for *now* if look − rule on the exact share is ≥ +4 points with the interval excluding 0: not met.
