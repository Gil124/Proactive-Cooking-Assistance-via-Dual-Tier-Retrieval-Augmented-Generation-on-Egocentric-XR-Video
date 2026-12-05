# FU17: ingredient omission alerts on HD-EPIC dev recipes, by K2 look (objective) (FU18: evidence = an action line with a transfer verb naming X)

19 recipe captures (P03 / P04), 112 (capture, ingredient) pairs with an annotated add. Alert at the capture's end: "X was never named" (food, action or thing line). Edited log: looks within 5 s of X's add spans dropped.

| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | named within 5 s of an add | at random shifts |
|---|---|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 57% | 87 / 112 (78%) | 82 / 112 (73%) | 0.92 | 0.519 | 11% | 1% |
| live, one frame (E199) | 100% | 48 / 112 (43%) | 42 / 112 (38%) | 0.47 | 0.522 | 30% | 5% |
| live, two frames + definitions (E207) | 100% | 53 / 112 (47%) | 46 / 112 (41%) | 0.52 | 0.522 | 32% | 5% |

Per-capture differences (bootstrap 95 % interval; sign-flip p):
- E207 − K2 v3 (every 4 s), balanced accuracy: +0.003 (-0.014 … +0.021; p 0.749)
- E207 − K2 v3 (every 4 s), detection rate: -0.401 (-0.551 … -0.261; p 0.000)
- E207 − K2 v3 (every 4 s), false-alert rate: -0.408 (-0.556 … -0.265; p 0.000)
- E207 − live, one frame (E199), balanced accuracy: -0.000 (-0.012 … +0.010; p 1.000)
- E207 − live, one frame (E199), detection rate: -0.062 (-0.238 … +0.083; p 0.482)
- E207 − live, one frame (E199), false-alert rate: -0.062 (-0.238 … +0.078; p 0.481)

E207 balanced accuracy 0.522 (0.507 … 0.541).

Rule (EXPERIMENTS.md FU18, fixed before): (a) E207 interval above 0.5 (yes); (b) E207 − K2 v3 interval above 0 (no): not met.

Listed ingredients without an annotated add (reported, not tested): "never named" alert per arm:
- Red Lentils Squash Curry (P03_R01#0): spicy garlic & coconut paste, ginger lentil stock and dhal spice mix → alert, named, named
- Beef Stroganoff (P03_R02#0): stroganoff seasoning, mushroom stock and horseradish seasoning → alert, named, named
- Drip Coffee (P03_R03#0): water → alert, named, named
- Peas Pulao (P04_R06#0): star anise → alert, alert, alert
- Peas Pulao (P04_R06#0): cinnamon sticks → alert, alert, alert
- Peas Pulao (P04_R06#0): cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): black cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): bay leaves → alert, alert, alert
