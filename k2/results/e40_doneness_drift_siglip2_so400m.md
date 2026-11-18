# E40 — doneness as drift since the pour (siglip2_so400m)

13 dev videos with a pour and a later cook step. Window 600 s, reference first 5 s, median 9 s, done = first time drift ≥ 90% of its window max.

| | median abs error (s) | mean abs error (s) |
|---|---|---|
| drift | 32 | 49 |
| baseline (pour + mean cook duration, leave one out) | 52 | 48 |

Spearman ρ(estimate, true cook end − pour) = 0.46 (p = 0.12). Rule (≤ 0.75 × baseline error and ρ ≥ 0.5): **not met**.

| video | cook step | true end − pour (s) | drift estimate (s) | baseline (s) | drift at true end / max |
|---|---|---|---|---|---|
| 16_3 | mixing-Keep mixing with a spatula for 3  | 235 | 96 | 114 | 0.39 |
| 16_40 | mixing-Keep mixing with a spatula for 3  | 176 | 208 | 119 | 0.48 |
| 22_2 | stir-stir gently with a wooden spoon so  | 152 | 153 | 121 | 1.00 |
| 22_31 | stir-stir gently with a wooden spoon so  | 104 | 104 | 125 | 1.00 |
| 22_37 | stir-stir gently with a wooden spoon so  | 130 | 27 | 123 | 0.48 |
| 16_17 | mixing-Keep mixing with a spatula for 3  | 163 | 186 | 120 | 0.39 |
| 16_10 | mixing-Keep mixing with a spatula for 3  | 76 | 122 | 128 | 0.35 |
| 16_44 | mixing-Keep mixing with a spatula for 3  | 173 | 41 | 119 | 0.71 |
| 22_13 | stir-stir gently with a wooden spoon so  | 95 | 58 | 126 | 0.90 |
| 22_21 | stir-stir gently with a wooden spoon so  | 76 | 90 | 128 | 0.63 |
| 22_26 | stir-stir gently with a wooden spoon so  | 124 | 94 | 124 | 0.45 |
| 22_30 | stir-stir gently with a wooden spoon so  | 31 | 43 | 131 | 0.49 |
| 22_41 | stir-stir gently with a wooden spoon so  | 71 | 7 | 128 | 0.70 |
