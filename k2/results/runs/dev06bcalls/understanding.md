# Understanding — run dev06bcalls

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **42%** (29%–53%) | 26% | 18% | 32% | 13 s | 57% | 56% | 51% | 21% | 29% | 94% (61% answered) | 36% (50% answered) |
| qwen35_2b_mlx4 | **41%** (28%–52%) | 30% | 14% | 32% | 17 s | 62% | 55% | 41% | 15% | 31% | 96% (65% answered) | 29% (50% answered) |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Per-video pages: `understanding/index.html`.
