# Understanding — run dev06c

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **42%** (36%–48%) | 27% | 14% | 23% | 25 s | 53% | 66% | 52% | 6% | 19% | 88% (60% answered) | 37% (37% answered) |
| qwen35_2b_mlx4 | **39%** (32%–45%) | 29% | 10% | 26% | 22 s | 47% | 57% | 53% | 6% | 26% | 91% (52% answered) | 22% (46% answered) |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Per-video pages: `understanding/index.html`.
