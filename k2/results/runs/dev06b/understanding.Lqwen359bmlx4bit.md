# Understanding — run dev06b

K2's memory read by `local:mlx-community/Qwen3.5-9B-MLX-4bit` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | **41%** (36%–47%) | 33% | 7% | 16% | 20 s | 44% | 55% | 66% | 36% | 43% | 67% (65% answered) | 29% (25% answered) | 7% | 21% / 11% |
| qwen35_4b_mlx4 | **34%** (23%–44%) | 27% | 7% | 16% | 26 s | 48% | 41% | 46% | 19% | 51% | 73% (66% answered) | 24% (30% answered) | 7% | 21% / 39% |
| gemma4_e4b_mlx4 | **28%** (24%–33%) | 22% | 3% | 7% | 24 s | 14% | 48% | 54% | 9% | 56% | 84% (17% answered) | 25% (11% answered) | 3% | 7% / 11% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
