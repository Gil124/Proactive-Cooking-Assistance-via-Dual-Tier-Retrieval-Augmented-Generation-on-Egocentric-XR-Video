# Understanding — run dev08e

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_9b_or | **39%** (35%–43%) | 34% | 5% | 15% | 38 s | 44% | 61% | 50% | 2% | 21% | 89% (49% answered) | 14% (32% answered) |
| qwen36_27b_or | **38%** (35%–41%) | 35% | 5% | 15% | 30 s | 38% | 65% | 49% | 2% | 23% | 91% (41% answered) | 18% (30% answered) |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Per-video pages: `understanding/index.html`.
