# K2 run smoke06

Dataset: captaincook4d, 1 videos, 4.0 fps, gated: True, first all s.
Device: mps (macOS-26.6.2-arm64-arm-64bit-Mach-O), torch 2.14.1.

> **Development run.** Latency is not reportable: only CUDA runs on the RTX 5090 are (Notes/12, Q3).

## Gate (Q2)

| Frames dropped | Onset recall ±0.5 s | ±1 s | ±2 s | Longest gap |
|---|---|---|---|---|
| 15.7% | 100.0% | 100.0% | 100.0% | 2.2 s |

## K2 on its own (no K1)

Boundary recall: share of gold step starts with a K2 segment boundary nearby (action, food or scene track).

| Model | Tracks | Boundary recall ±2 s | ±5 s | ±10 s | Segments / min | Transitions / min |
|---|---|---|---|---|---|---|
| colour_floor | - | 0.0% | 0.0% | 0.0% | 0.0 | 0.0 |
| clip_l14 | scene | 7.1% | 42.9% | 57.1% | 2.1 | 2.0 |
| qwen3vl_8b_or | action, food | 0.0% | 7.1% | 21.4% | 1.9 | 1.0 |

## Step recognition: K2 + Fusion alignment (frame level, against CaptainCook4D steps mapped to K1)

Latency is where the model ran (column "Ran on"); none of it is K2 latency unless the run is on the 5090.

| Model | Ran on | Frames | Macro-F1 | Accuracy | Calls/s video | Calls | p50 ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| colour_floor | mps | - | - | - | 4 | 2757 | 0 | 1 |
| clip_l14 | mps | 2735 | 0.210 | 0.445 | 4 | 2757 | 80 | 83 |
| qwen3vl_8b_or | OpenRouter (Parasail) | 2108 | 0.055 | 0.157 | 0.25 | 198 | 1375 | 3543 |

## Egg state

Not scored: no egg-state gold yet. Egg label after Fusion alignment (share of frames) per gold step, as a sanity view: before `eggs_into_pan` the egg should be `unknown` or `liquid`; during `cook` it should move towards `coagulating` / `solid`.

**colour_floor**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 0% | 0% | 0% | 100% | 0% |
| crack | 0% | 0% | 0% | 100% | 0% |
| eggs_into_pan | 0% | 0% | 0% | 100% | 0% |
| heat_fat | 0% | 0% | 0% | 100% | 0% |
| mix_eggs | 0% | 0% | 0% | 100% | 0% |
| other | 0% | 0% | 0% | 100% | 0% |
| plate | 0% | 0% | 0% | 100% | 0% |
| season | 0% | 0% | 0% | 100% | 0% |

**clip_l14**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 43% | 0% | 30% | 1% | 26% |
| crack | 20% | 0% | 0% | 0% | 80% |
| eggs_into_pan | 0% | 0% | 0% | 0% | 100% |
| heat_fat | 8% | 0% | 0% | 0% | 92% |
| mix_eggs | 4% | 0% | 0% | 0% | 96% |
| other | 16% | 0% | 0% | 0% | 83% |
| plate | 0% | 0% | 7% | 0% | 93% |
| season | 8% | 0% | 0% | 6% | 86% |

**qwen3vl_8b_or**

| Gold step | liquid | coagulating | solid | scorched | unknown |
|---|---|---|---|---|---|
| cook | 0% | 0% | 0% | 10% | 90% |
| crack | 0% | 0% | 0% | 0% | 100% |
| eggs_into_pan | 0% | 0% | 0% | 0% | 100% |
| heat_fat | 0% | 0% | 0% | 0% | 100% |
| mix_eggs | 2% | 0% | 0% | 0% | 98% |
| other | 6% | 0% | 0% | 0% | 94% |
| plate | 0% | 0% | 0% | 0% | 100% |
| season | 0% | 0% | 0% | 0% | 100% |

