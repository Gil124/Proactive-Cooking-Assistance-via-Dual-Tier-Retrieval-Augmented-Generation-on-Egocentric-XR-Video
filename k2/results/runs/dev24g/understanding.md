# Understanding — run dev24g

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **45%** (40%–52%), passes 46%/45%/44% | 30% | 18% | 30% | 25 s | 61% | 63% | 53% | 19% | 19% | 95% (64% answered) | 33% (54% answered) | 16% | 44% / 18% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
