# FU4 — order / omission detector on synthetic K1 deviations

13 K1-clean dev videos (all but 22_41); θ = 0.5, cooldown 60 s, lag 32 s; tracker as FU3 (leave-one-video-out). Recall window [−10, +30] / [−10, +60] s.

| Labels | Detector | false alerts / 10 min (unedited) | recall ≤ 30 s | recall ≤ 60 s (95 % CI over videos) | median time to alert | precision (edited) |
|---|---|---|---|---|---|---|
| B per channel | raw | 2.20 | 54% | 60% (40%–79%) | 4 s | 22% (44 / 200) |
| B per channel | raw 3-of-4 | 0.84 | 34% | 42% (25%–60%) | 14 s | 33% (28 / 85) |
| B per channel | DAG online | 0.00 | 0% | 1% (0%–5%) | 40 s | 100% (1 / 1) |
| B per channel | DAG lag 32 s | 0.00 | 0% | 1% (0%–5%) | 40 s | 100% (1 / 1) |
| D local LLM | raw | 1.01 | 28% | 31% (20%–44%) | 8 s | 16% (21 / 133) |
| D local LLM | raw 3-of-4 | 0.23 | 18% | 19% (12%–26%) | 16 s | 34% (13 / 38) |
| D local LLM | DAG online | 0.00 | 0% | 0% | – | – |
| D local LLM | DAG lag 32 s | 0.00 | 0% | 0% | – | – |
| oracle (gold) | raw | 0.06 | 99% | 99% (95%–100%) | 0 s | 83% (91 / 110) |
| oracle (gold) | raw 3-of-4 | 0.06 | 87% | 87% (78%–94%) | 8 s | 62% (58 / 93) |
| oracle (gold) | DAG online | 0.06 | 66% | 67% (57%–78%) | 4 s | 87% (45 / 52) |
| oracle (gold) | DAG lag 32 s | 0.06 | 1% | 61% (51%–72%) | 32 s | 77% (41 / 53) |

Edited streams per arm: 67 (delete 46, swap 21); unedited: 178 min.
