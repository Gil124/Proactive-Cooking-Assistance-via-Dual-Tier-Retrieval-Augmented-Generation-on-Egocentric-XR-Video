# E182 — observer models under the final K2 v3 setup

14 dev videos; local 9B reader, one question per call. *Now* is model-judged.

| Observer | understanding | now | when ±10 s | order | presence | error | s / look | − 4B (95 % interval) |
|---|---|---|---|---|---|---|---|---|
| Qwen3.5 4B (K2 v3, dev38_clean) | 45.0% | 34.5% | 8.1% | 75.9% | 53.6% | 53.2% | 2.54 | – |
| Qwen3.5 2B | 44.8% | 36.6% | 8.1% | 70.5% | 52.1% | 56.4% | 1.30 | -0.3 (-2.3 … +1.6) |

Rule (EXPERIMENTS.md E182, fixed before; the 8B arm dropped before it ran): the 2B replaces the 4B if it scores no more than 3 points lower (-0.3: yes). Otherwise the 4B stays.
