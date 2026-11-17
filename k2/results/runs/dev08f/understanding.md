# Understanding — run dev08f

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **35%** (30%–41%) | 28% | 5% | 14% | 22 s | 30% | 61% | 52% | 9% | 25% | 79% (38% answered) | 19% (24% answered) |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Per-video pages: `understanding/index.html`.
