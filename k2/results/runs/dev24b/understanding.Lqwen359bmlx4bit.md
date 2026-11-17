# Understanding — run dev24b

K2's memory read by `local:mlx-community/Qwen3.5-9B-MLX-4bit` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini_flash_ceiling | **51%** (46%–55%) | 31% | 25% | 45% | 14 s | 71% | 64% | 62% | 28% | 21% | 74% (96% answered) | 39% (64% answered) | 25% | 50% / 23% |
| qwen3vl_8b_or | **46%** (41%–52%) | 32% | 15% | 29% | 23 s | 59% | 63% | 62% | 30% | 21% | 73% (81% answered) | 29% (52% answered) | 14% | 40% / 14% |
| qwen35_4b_mlx4 | **45%** (41%–50%) | 31% | 15% | 25% | 19 s | 62% | 58% | 61% | 36% | 29% | 72% (86% answered) | 36% (42% answered) | 15% | 34% / 19% |
| qwen35_2b_mlx4 | **39%** (32%–47%) | 23% | 10% | 24% | 23 s | 46% | 58% | 60% | 30% | 35% | 68% (69% answered) | 23% (43% answered) | 10% | 36% / 20% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
