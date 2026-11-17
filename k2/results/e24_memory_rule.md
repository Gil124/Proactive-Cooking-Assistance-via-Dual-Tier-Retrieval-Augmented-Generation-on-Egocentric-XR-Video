# E24 — memory rule arms on devall01's notes (no new VLM calls)

Change delay: gold step start → first new memory entry in [−2, +30] s (median; % of all gold steps within 5 s; chance = the same test at random times; lift = the difference). Quiet new: new entries per minute in the middle of gold steps > 40 s, > 10 s from any boundary (proxy for changing when nothing happens).

| Arm | Compare | Below | Merge < s | Model | Delay | ≤ 5 s | Chance ≤ 5 s | Lift | Entries / min | Short action | Quiet new / min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a | first | 0.50 | 6 | gemini_flash_ceiling | 3.7 s | 60% | 44% | +16% | 4.14 | 1% | 3.62 |
| a | first | 0.50 | 6 | qwen35_4b_mlx4 | 3.1 s | 64% | 48% | +16% | 4.29 | 1% | 3.84 |
| a | first | 0.50 | 6 | qwen3vl_8b_or | 5.7 s | 46% | 34% | +12% | 3.04 | 1% | 2.83 |
| a | first | 0.50 | 6 | qwen35_2b_mlx4 | 3.0 s | 66% | 46% | +19% | 4.46 | 0% | 4.29 |
| b | first | 0.50 | 3 | gemini_flash_ceiling | 0.6 s | 91% | 69% | +22% | 8.18 | 59% | 6.75 |
| b | first | 0.50 | 3 | qwen35_4b_mlx4 | 0.4 s | 90% | 73% | +17% | 8.65 | 59% | 7.53 |
| b | first | 0.50 | 3 | qwen3vl_8b_or | 0.6 s | 90% | 66% | +24% | 7.81 | 66% | 6.37 |
| b | first | 0.50 | 3 | qwen35_2b_mlx4 | 0.5 s | 91% | 73% | +18% | 9.32 | 60% | 8.28 |
| c | first | 0.50 | 0 | gemini_flash_ceiling | 0.6 s | 91% | 69% | +22% | 8.21 | 59% | 6.75 |
| c | first | 0.50 | 0 | qwen35_4b_mlx4 | 0.4 s | 90% | 73% | +17% | 8.67 | 59% | 7.53 |
| c | first | 0.50 | 0 | qwen3vl_8b_or | 0.6 s | 90% | 66% | +24% | 7.83 | 66% | 6.37 |
| c | first | 0.50 | 0 | qwen35_2b_mlx4 | 0.5 s | 91% | 73% | +18% | 9.35 | 60% | 8.28 |
| d | previous | 0.50 | 6 | gemini_flash_ceiling | 4.0 s | 56% | 42% | +14% | 3.80 | 1% | 3.26 |
| d | previous | 0.50 | 6 | qwen35_4b_mlx4 | 3.1 s | 64% | 45% | +20% | 4.12 | 1% | 3.57 |
| d | previous | 0.50 | 6 | qwen3vl_8b_or | 6.0 s | 45% | 33% | +12% | 2.94 | 1% | 2.73 |
| d | previous | 0.50 | 6 | qwen35_2b_mlx4 | 3.0 s | 64% | 47% | +17% | 4.33 | 0% | 4.08 |
| e | previous | 0.50 | 3 | gemini_flash_ceiling | 0.6 s | 87% | 66% | +21% | 7.73 | 60% | 6.32 |
| e | previous | 0.50 | 3 | qwen35_4b_mlx4 | 0.4 s | 89% | 70% | +19% | 8.42 | 60% | 7.30 |
| e | previous | 0.50 | 3 | qwen3vl_8b_or | 0.6 s | 88% | 65% | +24% | 7.63 | 66% | 6.20 |
| e | previous | 0.50 | 3 | qwen35_2b_mlx4 | 0.5 s | 89% | 73% | +15% | 9.02 | 60% | 7.88 |
| f | first | 0.60 | 3 | gemini_flash_ceiling | 0.3 s | 96% | 77% | +19% | 9.71 | 68% | 8.36 |
| f | first | 0.60 | 3 | qwen35_4b_mlx4 | 0.2 s | 95% | 79% | +16% | 10.22 | 68% | 9.12 |
| f | first | 0.60 | 3 | qwen3vl_8b_or | 0.4 s | 92% | 75% | +18% | 9.15 | 72% | 7.78 |
| f | first | 0.60 | 3 | qwen35_2b_mlx4 | 0.4 s | 94% | 84% | +9% | 10.86 | 69% | 9.78 |

Sanity (devall01 as stored): gemini_flash_ceiling 3.7 s, 4.14/min; qwen35_4b_mlx4 3.1 s, 4.29/min; qwen3vl_8b_or 5.7 s, 3.04/min; qwen35_2b_mlx4 3.0 s, 4.46/min
