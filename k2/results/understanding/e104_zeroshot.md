# E104 — zero-shot fine step log (Qwen3-VL-Embedding text ↔ frame), no recordings of the recipe

111 *when* questions, 14 dev videos, the live memory's reader (`e93_live`, never unknown) as fallback and baseline. Objective.

| Step log | per-second accuracy (sub-step seconds) | log has the asked step | *when* by rule within 10 s | rule − reader (95 % interval) | *now* exact sub-step |
|---|---|---|---|---|---|
| zero-shot (E104) | 31.3% | 69 / 111 | 17.1% | +1.8 (-3.7 … +7.1) | 37.3% |
| trained, three heads (E100c) | 51.5% | 78 / 111 | 29.7% | +14.4 (+8.9 … +20.7) | 57.8% |
| reader only | – | – | 15.3% | – | – |

Rule (EXPERIMENTS.md E104, fixed before): a zero-shot log dates steps if its rule − reader ≥ +4 points with the interval excluding 0: not met.
