# FU10a — Fusion with a K1-lite of the dataset's recipe (K2 v3 notes, dev38_clean)

Recipes: Scrambled Eggs 23 steps, Herb Omelet 15; 1372 recipe-step calls, 454 between steps, 933 on error steps (excluded).

| K1-lite level | recipe-step calls right | non-step calls given a step | steps right (plurality) |
|---|---|---|---|
| L1 steps | 10% | 41% | 13 / 134 (10%) |
| L2 + ingredients / utensils | 15% | 27% | 22 / 134 (16%) |
| L3 + order (beam, online) | 25% | 63% | 23 / 134 (17%) |

Same calls scored on K1's 7 classes (the K1-lite step mapped through `config/label_map.yaml`; FU3: K1 DAG online 25 % (arms B, D), lag 32 s 33 % (B) / 43 % (D)):

| K1-lite level | K1-class calls right |
|---|---|
| L1 steps | 12% (485 calls) |
| L2 + ingredients / utensils | 19% (485 calls) |
| L3 + order (beam, online) | 27% (485 calls) |

## Real dev errors (errors.csv) with the dataset's own task graph

Detector: L3 tracker, a step starts while a task-graph parent is not done (mass ≥ 0.5, 3 of 4 calls, once per step).

- Order errors: 14 / 76 with an alert within [−10, +60] s (18%).
- Missing steps: 2 / 18 with an alert on a step that requires the missing one.
- Alerts: 33 in 237 min (1.39 / 10 min); 13 near a real order error or on a child of a missing step (precision 39%).
- How many real order errors violate the task graph at all (gold sequence)?
  17 / 76 (gold step order vs the task graph's edges).
