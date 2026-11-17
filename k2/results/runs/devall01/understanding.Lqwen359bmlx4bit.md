# Understanding — run devall01

K2's memory read by `local:mlx-community/Qwen3.5-9B-MLX-4bit` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini_flash_ceiling | **49%** (44%–53%) | 33% | 14% | 34% | 24 s | 73% | 67% | 57% | 26% | 19% | 80% (91% answered) | 24% (59% answered) | 14% | 47% / 13% |
| gemini_pro_ceiling | **48%** (41%–54%) | 30% | 19% | 27% | 18 s | 66% | 64% | 60% | 26% | 26% | 77% (86% answered) | 43% (44% answered) | 18% | 36% / 9% |
| qwen35_4b_mlx4 | **41%** (35%–48%) | 37% | 10% | 21% | 19 s | 51% | 56% | 53% | 15% | 39% | 70% (72% answered) | 32% (31% answered) | 10% | 29% / 16% |
| qwen35_2b_mlx4 | **41%** (36%–47%) | 32% | 8% | 16% | 23 s | 51% | 59% | 55% | 17% | 45% | 71% (71% answered) | 29% (28% answered) | 8% | 31% / 14% |
| qwen3vl_8b_or | **40%** (33%–47%) | 31% | 8% | 16% | 28 s | 40% | 63% | 57% | 21% | 35% | 76% (53% answered) | 27% (30% answered) | 8% | 29% / 3% |
| gemma4_26b_or | **39%** (32%–46%) | 31% | 9% | 17% | 24 s | 47% | 56% | 50% | 19% | 37% | 75% (63% answered) | 29% (32% answered) | 9% | 26% / 14% |
| qwen35_9b_or | **38%** (33%–44%) | 33% | 9% | 17% | 27 s | 44% | 55% | 50% | 19% | 46% | 69% (63% answered) | 27% (33% answered) | 9% | 23% / 13% |
| qwen36_27b_or | **38%** (33%–43%) | 24% | 7% | 15% | 21 s | 42% | 59% | 59% | 23% | 38% | 75% (56% answered) | 27% (27% answered) | 6% | 29% / 11% |
| gemma4_31b_or | **38%** (32%–44%) | 34% | 9% | 18% | 24 s | 36% | 58% | 52% | 15% | 30% | 68% (53% answered) | 29% (32% answered) | 9% | 20% / 4% |
| molmo2_8b_mlx4 | **33%** (27%–39%) | 19% | 6% | 10% | 30 s | 29% | 58% | 52% | 6% | 41% | 71% (40% answered) | 32% (20% answered) | 6% | 24% / 9% |
| gemma4_e4b_mlx4 | **29%** (24%–34%) | 20% | 4% | 8% | 29 s | 17% | 53% | 51% | 9% | 43% | 72% (16% answered) | 22% (16% answered) | 4% | 10% / 4% |
| gemma4_e2b_mlx4 | **27%** (23%–31%) | 12% | 1% | 5% | 43 s | 10% | 53% | 57% | 15% | 48% | 69% (14% answered) | 8% (12% answered) | 0% | 7% / 1% |

No words to read (not scored here): colour_floor, clip_l14, siglip2_so400m, dinov2_l14.

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
