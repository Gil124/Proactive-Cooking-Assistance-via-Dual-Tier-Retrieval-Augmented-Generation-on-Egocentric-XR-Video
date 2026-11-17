# K2 run dev06c

Dataset: captaincook4d, 14 videos, 4.0 fps, gated: True, first all s.
Device: mps (macOS-26.6.2-arm64-arm-64bit-Mach-O), torch 2.14.1.

> **Development run.** Latency is not reportable: only CUDA runs on the RTX 5090 are (Notes/12, Q3).

## Gate (Q2)

| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | Longest gap |
|---|---|---|---|---|
| 86.7% | 51.9% | 91.0% | 100.0% | 3.2 s |

## K2 on its own (no K1)

Boundaries: starts of K2 segments (action, food or scene track). Recall: share of gold step starts with a K2 boundary within the tolerance. Precision: share of K2 boundaries with a gold step start within it. Chance: the model's own boundaries shifted at random within each video (200 shifts), same count and spacing. Recall alone rewards making many boundaries; compare F1 with its chance level.

| Model | Tracks | Boundaries / min | Recall ±2 s | ±5 s | ±10 s | Precision ±5 s | F1 ±5 s | Chance F1 ±5 s | Recall ±5 s chance |
|---|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | action, food | 4.6 | 26.9% | 59.4% | 87.2% | 14.9% | 0.24 | 0.24 | 62.7% |
| qwen35_4b_mlx4 | action, food | 4.4 | 39.7% | 68.5% | 90.9% | 17.5% | 0.28 | 0.24 | 61.0% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | Mac (MLX) | 47934 | 0.252 | 0.498 | 1 | 6197 | 954 | 1117 |
| qwen35_4b_mlx4 | Mac (MLX) | 47934 | 0.292 | 0.565 | 1 | 6197 | 1602 | 1812 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**qwen35_2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 10% | 0% | 37% | 12% | 41% |
| crack | 47% | 0% | 9% | 5% | 39% |
| eggs_into_pan | 32% | 0% | 12% | 0% | 56% |
| heat_fat | 19% | 0% | 4% | 0% | 77% |
| mix_eggs | 79% | 0% | 4% | 0% | 17% |
| other | 15% | 0% | 1% | 0% | 83% |
| plate | 17% | 0% | 20% | 2% | 62% |
| season | 26% | 0% | 3% | 0% | 71% |

**qwen35_4b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 16% | 0% | 47% | 0% | 37% |
| crack | 17% | 0% | 0% | 0% | 83% |
| eggs_into_pan | 49% | 0% | 4% | 0% | 48% |
| heat_fat | 18% | 0% | 0% | 0% | 82% |
| mix_eggs | 64% | 0% | 0% | 0% | 36% |
| other | 15% | 0% | 3% | 0% | 82% |
| plate | 1% | 0% | 30% | 0% | 69% |
| season | 20% | 0% | 0% | 0% | 80% |

