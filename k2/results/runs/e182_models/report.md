# K2 run e182_models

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
| qwen35_2b_mlx4 | action, food, items | 6.9 | 58.0% | 87.7% | 98.2% | 17.7% | 0.29 | 0.25 | 75.1% |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| qwen35_2b_mlx4 | Mac (MLX) | 47934 | 0.248 | 0.548 | 0.25 | 2759 | 1303 | 1568 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**qwen35_2b_mlx4**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 21% | 0% | 34% | 0% | 44% |
| crack | 36% | 0% | 0% | 3% | 61% |
| eggs_into_pan | 55% | 0% | 7% | 0% | 39% |
| heat_fat | 36% | 0% | 0% | 0% | 64% |
| mix_eggs | 57% | 0% | 2% | 0% | 41% |
| other | 17% | 0% | 0% | 0% | 83% |
| plate | 26% | 0% | 23% | 3% | 48% |
| season | 29% | 0% | 0% | 0% | 71% |

