# FU17: ingredient omission alerts on HD-EPIC dev recipes, by K2 look (objective) (secondary: action-track memory entries only)

19 recipe captures (P03 / P04), 112 (capture, ingredient) pairs with an annotated add. Alert at the capture's end: "X was never named" (food, action or thing line). Edited log: looks within 5 s of X's add spans dropped.

| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | named within 5 s of an add | at random shifts |
|---|---|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 57% | 71 / 112 (63%) | 67 / 112 (60%) | 0.76 | 0.517 | 12% | 2% |
| live, one frame (E199) | 100% | 26 / 112 (23%) | 23 / 112 (21%) | 0.26 | 0.513 | 36% | 9% |
| live, two frames + definitions (E207) | 100% | 39 / 112 (35%) | 36 / 112 (32%) | 0.41 | 0.511 | 31% | 8% |

Per-capture differences (bootstrap 95 % interval; sign-flip p):
- E207 − K2 v3 (every 4 s), balanced accuracy: -0.006 (-0.022 … +0.011; p 0.564)
- E207 − K2 v3 (every 4 s), detection rate: -0.325 (-0.472 … -0.188; p 0.000)
- E207 − K2 v3 (every 4 s), false-alert rate: -0.314 (-0.462 … -0.173; p 0.000)
- E207 − live, one frame (E199), balanced accuracy: -0.002 (-0.010 … +0.005; p 1.000)
- E207 − live, one frame (E199), detection rate: +0.123 (+0.035 … +0.233; p 0.015)
- E207 − live, one frame (E199), false-alert rate: +0.127 (+0.040 … +0.236; p 0.008)

Rule (EXPERIMENTS.md FU17, fixed before): balanced accuracy E207 − K2 v3, interval above 0: not met.

Listed ingredients without an annotated add (reported, not tested): "never named" alert per arm:
- Red Lentils Squash Curry (P03_R01#0): spicy garlic & coconut paste, ginger lentil stock and dhal spice mix → alert, named, named
- Beef Stroganoff (P03_R02#0): stroganoff seasoning, mushroom stock and horseradish seasoning → alert, named, named
- Drip Coffee (P03_R03#0): water → alert, named, named
- Peas Pulao (P04_R06#0): star anise → alert, alert, alert
- Peas Pulao (P04_R06#0): cinnamon sticks → alert, alert, alert
- Peas Pulao (P04_R06#0): cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): black cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): bay leaves → alert, named, alert
