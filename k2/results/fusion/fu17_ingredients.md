# FU17: ingredient omission alerts on HD-EPIC dev recipes, by K2 look (objective)

19 recipe captures (P03 / P04), 112 (capture, ingredient) pairs with an annotated add. Alert at the capture's end: "X was never named" (food, action or thing line). Edited log: looks within 5 s of X's add spans dropped.

| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | named within 5 s of an add | at random shifts |
|---|---|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 57% | 31 / 112 (28%) | 28 / 112 (25%) | 0.32 | 0.510 | 34% | 14% |
| live, one frame (E199) | 100% | 19 / 112 (17%) | 18 / 112 (16%) | 0.20 | 0.503 | 46% | 19% |
| live, two frames + definitions (E207) | 100% | 26 / 112 (23%) | 24 / 112 (21%) | 0.27 | 0.505 | 46% | 17% |

Per-capture differences (bootstrap 95 % interval; sign-flip p):
- E207 − K2 v3 (every 4 s), balanced accuracy: -0.005 (-0.016 … +0.000; p 1.000)
- E207 − K2 v3 (every 4 s), detection rate: -0.017 (-0.102 … +0.068; p 0.706)
- E207 − K2 v3 (every 4 s), false-alert rate: -0.007 (-0.089 … +0.076; p 0.883)
- E207 − live, one frame (E199), balanced accuracy: +0.002 (-0.000 … +0.005; p 1.000)
- E207 − live, one frame (E199), detection rate: +0.078 (+0.012 … +0.164; p 0.063)
- E207 − live, one frame (E199), false-alert rate: +0.075 (+0.009 … +0.160; p 0.078)

Rule (EXPERIMENTS.md FU17, fixed before): balanced accuracy E207 − K2 v3, interval above 0: not met.

Listed ingredients without an annotated add (reported, not tested): "never named" alert per arm:
- Red Lentils Squash Curry (P03_R01#0): spicy garlic & coconut paste, ginger lentil stock and dhal spice mix → named, named, named
- Beef Stroganoff (P03_R02#0): stroganoff seasoning, mushroom stock and horseradish seasoning → named, named, named
- Drip Coffee (P03_R03#0): water → named, named, named
- Peas Pulao (P04_R06#0): star anise → alert, named, alert
- Peas Pulao (P04_R06#0): cinnamon sticks → alert, alert, alert
- Peas Pulao (P04_R06#0): cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): black cardamom → alert, alert, alert
- Peas Pulao (P04_R06#0): bay leaves → named, named, named
