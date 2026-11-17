# Understanding — run dev08d

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_9b_or | **38%** (28%–46%) | 31% | 10% | 20% | 24 s | 45% | 51% | 52% | 11% | 29% | 96% (46% answered) | 30% (33% answered) |
| qwen36_27b_or | **32%** (21%–42%) | 23% | 5% | 15% | 29 s | 39% | 54% | 41% | 11% | 37% | 86% (46% answered) | 18% (31% answered) |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Per-video pages: `understanding/index.html`.
