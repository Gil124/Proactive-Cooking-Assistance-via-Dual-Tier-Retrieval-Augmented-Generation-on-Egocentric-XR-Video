# Understanding — run e75_live

K2's memory read by `local:mlx-community/Qwen3.5-9B-MLX-4bit` (text only, no video, no gold); 197 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, 8a7ef1d10935). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **47%** (35%–59%) | 50% | 9% | 34% | 16 s | 53% | 68% | 57% | 26% | 20% | 77% (69% answered) | 20% (47% answered) | 9% | 55% / 20% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
