# Understanding — run dev06b

K2's memory read by `deepseek/deepseek-v4-pro` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **44%** (37%–50%) | 33% | 14% | 23% | 29 s | 58% | 61% | 53% | 9% | 19% | 87% (67% answered) | 30% (45% answered) | 13% | 41% / 19% |
| qwen35_2b_mlx4 | **38%** (28%–46%) | 30% | 14% | 25% | 19 s | 45% | 54% | 48% | 11% | 29% | 91% (49% answered) | 33% (41% answered) | 14% | 29% / 21% |
| gemma4_e4b_mlx4 | **21%** (12%–30%) | 21% | 4% | 9% | 24 s | 15% | 36% | 31% | 2% | 52% | 77% (20% answered) | 25% (14% answered) | 4% | 10% / 39% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
