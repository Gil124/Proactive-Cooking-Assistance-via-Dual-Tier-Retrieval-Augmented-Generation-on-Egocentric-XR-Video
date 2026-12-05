# FU2 — matching K2 notes to K1 steps (fu22_4s, qwen35_4b_mlx4)

Calls on dev steps without an error annotation: 2368 (K1 steps 633, `other` 1155, between 580). τ per held-out video: 16_3 0.48, 16_40 0.50, 22_2 0.50, 22_31 0.50, 22_37 0.48, 22_137 0.50, 16_17 0.56, 16_10 0.48, 16_44 0.50, 22_13 0.48, 22_21 0.48, 22_26 0.50, 22_30 0.50, 22_41 0.50. B has ≥ 2 fitting classes on 420 calls. LLM answers cached: 0 distinct notes.

| Arm | precision of K1 labels | K1 labels given | coverage (K1-step calls right) | `other` recall | macro-F1 (8) | ECE |
|---|---|---|---|---|---|---|
| A whole note, one cosine (τ LOVO) | 12% | 680 | 13% | 80% | 0.24 | 0.49 |
| B per channel (verb code + food) | 55% | 321 | 28% | 95% | 0.36 | 0.34 |
| C = B + local LLM tie-break | 55% | 321 | 28% | 95% | 0.36 | – |
| D local LLM alone (reference) | 0% | 0 | 0% | 100% | 0.11 | – |

Error-annotated steps (1198 calls; gold = the intended step):

| Arm | precision | coverage |
|---|---|---|
| A | 10% | 12% |
| B | 54% | 34% |
| C | 54% | 34% |
| D | 0% | 0% |

Step level (K1 steps done right: the most frequent K1 label among the step's calls is the gold class; `other` steps: some K1 class on ≥ 2 calls):

| Arm | K1 steps right | K1 steps with no K1 label | `other` steps with a spurious class |
|---|---|---|---|
| A | 13 / 62 (21%) | 7 / 62 | 19 / 71 (27%) |
| B | 26 / 62 (42%) | 18 / 62 | 11 / 71 (15%) |
| C | 26 / 62 (42%) | 18 / 62 | 11 / 71 (15%) |
| D | 0 / 62 (0%) | 62 / 62 | 0 / 71 (0%) |

Confusions on calls without an error annotation (gold → predicted K1 class, top 12, arms B / D):

- B: other → cook 33, other → plate 25, plate → cook 14, other → heat_fat 13, other → eggs_into_pan 9, mix_eggs → cook 8, crack → plate 7, eggs_into_pan → cook 7, cook → mix_eggs 3, plate → eggs_into_pan 3, other → mix_eggs 3, season → crack 3
- D: 
