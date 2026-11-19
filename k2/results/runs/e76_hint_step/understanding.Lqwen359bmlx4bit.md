# Understanding — run e76_hint_step

K2's memory read by `local:mlx-community/Qwen3.5-9B-MLX-4bit` (text only, no video, no gold); 618 frozen questions from CaptainCook4D gold (`results/understanding/questions_dev.jsonl`, e379e5d2168b). Notes/15.

| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | Presence recall / false yes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen35_4b_mlx4 | **48%** (42%–54%) | 49% | 10% | 22% | 24 s | 65% | 62% | 53% | 21% | 27% | 79% (82% answered) | 24% (41% answered) | 8% | 44% / 20% |

Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). Per-video pages: `understanding/index.html`.
