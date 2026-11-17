# FU2 — matching K2 notes to K1 steps (dev38_clean, qwen35_4b_mlx4)

Calls on dev steps without an error annotation: 1826 (K1 steps 485, `other` 887, between 454). τ per held-out video: 16_3 0.52, 16_40 0.52, 22_2 0.52, 22_31 0.52, 22_37 0.52, 22_137 0.52, 16_17 0.38, 16_10 0.52, 16_44 0.52, 22_13 0.52, 22_21 0.58, 22_26 0.52, 22_30 0.52, 22_41 0.52. B has ≥ 2 fitting classes on 356 calls. LLM answers cached: 2069 distinct notes.

| Arm | precision of K1 labels | K1 labels given | coverage (K1-step calls right) | `other` recall | macro-F1 (8) | ECE |
|---|---|---|---|---|---|---|
| A whole note, one cosine (τ LOVO) | 15% | 474 | 14% | 83% | 0.22 | 0.44 |
| B per channel (verb code + food) | 41% | 273 | 23% | 93% | 0.31 | 0.47 |
| C = B + local LLM tie-break | 45% | 273 | 25% | 93% | 0.33 | – |
| D local LLM alone (reference) | 36% | 437 | 33% | 84% | 0.35 | – |

Error-annotated steps (933 calls; gold = the intended step):

| Arm | precision | coverage |
|---|---|---|
| A | 10% | 11% |
| B | 46% | 31% |
| C | 47% | 32% |
| D | 40% | 42% |

Step level (K1 steps done right: the most frequent K1 label among the step's calls is the gold class; `other` steps: some K1 class on ≥ 2 calls):

| Arm | K1 steps right | K1 steps with no K1 label | `other` steps with a spurious class |
|---|---|---|---|
| A | 14 / 63 (22%) | 10 / 63 | 17 / 71 (24%) |
| B | 25 / 63 (40%) | 11 / 63 | 6 / 71 (8%) |
| C | 27 / 63 (43%) | 11 / 63 | 6 / 71 (8%) |
| D | 36 / 63 (57%) | 7 / 63 | 15 / 71 (21%) |

Confusions on K1-step calls (gold → predicted, top 12 per arm B / D):

- B: other → heat_fat 32, other → cook 22, other → crack 14, other → plate 13, other → mix_eggs 8, plate → cook 8, other → eggs_into_pan 8, plate → eggs_into_pan 7, mix_eggs → cook 7, eggs_into_pan → cook 6, eggs_into_pan → mix_eggs 4, eggs_into_pan → plate 4
- D: other → cook 125, other → heat_fat 39, other → eggs_into_pan 15, plate → cook 15, other → mix_eggs 13, other → crack 10, other → plate 9, eggs_into_pan → mix_eggs 9, mix_eggs → cook 4, other → pan_to_heat 3, eggs_into_pan → cook 3, cook → heat_fat 3
