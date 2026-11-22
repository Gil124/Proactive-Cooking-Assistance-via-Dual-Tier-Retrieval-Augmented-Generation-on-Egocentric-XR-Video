# E102 — *now* by rule from the fine step log (E100c's: three heads, causal), no reader

161 *now* questions, 14 dev videos; scored by the 9B judge (model-judged). The rule answered 161, fell back to the reader on `e100c_fine` for 0. Objective companion: the rule's sub-step equals the gold one for 93 of 161 (57.8%).

| Answer | *now* (judged) |
|---|---|
| rule | 62.4% |
| reader on e100c_fine | 31.4% |
| reader on e93_live | 24.5% |

| Rule − reader on | difference | 95 % interval (videos resampled) | excludes 0 |
|---|---|---|---|
| e100c_fine | +31.1 | +22.3 … +40.7 | yes |
| e93_live | +37.9 | +25.8 … +49.1 | yes |

Rule (EXPERIMENTS.md E102, fixed before): adopt *now* by rule if rule − reader on `e100c_fine` ≥ +4 points with the interval excluding 0: met (+31.1, +22.3 … +40.7).
