# E188: where a look's time goes (4B, HD-EPIC, every 4 s)

3 videos × 30 looks per image size. Medians; shares are of the median wall time.

| Image | wall s | prompt tokens | reading s (share) | answer tokens | writing s (share) | rest s (share) |
|---|---|---|---|---|---|---|
| 448 × 448 | 1.88 | 511 | 1.44 (77 %) | 14 | 0.33 (18 %) | 0.02 (1 %) |
| 224 × 224 | 1.29 | 352 | 0.95 (74 %) | 13 | 0.31 (24 %) | 0.02 (1 %) |

Rule (EXPERIMENTS.md E188, fixed before), 448 × 448: if writing the answer is ≥ 50 % of a look, the next speed test is a shorter answer; if reading is ≥ 50 %, caching the fixed text of the prompt; otherwise both.
- median writing share 19 %: prompt caching
