# FU2 — matching K2 notes to K1 steps (fu22, qwen35_4b_mlx4)

Calls on dev steps without an error annotation: 4951 (K1 steps 1317, `other` 2390, between 1244). τ per held-out video: 16_3 0.48, 16_40 0.48, 22_2 0.48, 22_31 0.48, 22_37 0.48, 22_137 0.48, 16_17 0.60, 16_10 0.48, 16_44 0.48, 22_13 0.48, 22_21 0.48, 22_26 0.48, 22_30 0.48, 22_41 0.48. B has ≥ 2 fitting classes on 799 calls. LLM answers cached: 0 distinct notes.

| Arm | precision of K1 labels | K1 labels given | coverage (K1-step calls right) | `other` recall | macro-F1 (8) | ECE |
|---|---|---|---|---|---|---|
| A whole note, one cosine (τ LOVO) | 12% | 1365 | 13% | 81% | 0.23 | 0.48 |
| B per channel (verb code + food) | 57% | 622 | 27% | 95% | 0.36 | 0.32 |
| C = B + local LLM tie-break | 57% | 622 | 27% | 95% | 0.36 | – |
| D local LLM alone (reference) | 0% | 0 | 0% | 100% | 0.11 | – |

Error-annotated steps (2455 calls; gold = the intended step):

| Arm | precision | coverage |
|---|---|---|
| A | 10% | 12% |
| B | 54% | 31% |
| C | 54% | 31% |
| D | 0% | 0% |

Step level (K1 steps done right: the most frequent K1 label among the step's calls is the gold class; `other` steps: some K1 class on ≥ 2 calls):

| Arm | K1 steps right | K1 steps with no K1 label | `other` steps with a spurious class |
|---|---|---|---|
| A | 16 / 63 (25%) | 3 / 63 | 24 / 71 (34%) |
| B | 30 / 63 (48%) | 10 / 63 | 15 / 71 (21%) |
| C | 30 / 63 (48%) | 10 / 63 | 15 / 71 (21%) |
| D | 0 / 63 (0%) | 63 / 63 | 0 / 71 (0%) |

Confusions on calls without an error annotation (gold → predicted K1 class, top 12, arms B / D):

- B: other → cook 59, other → plate 56, plate → cook 24, other → heat_fat 21, other → eggs_into_pan 18, eggs_into_pan → cook 13, crack → plate 12, mix_eggs → cook 12, plate → eggs_into_pan 7, season → eggs_into_pan 6, cook → mix_eggs 5, other → mix_eggs 5
- D: 
