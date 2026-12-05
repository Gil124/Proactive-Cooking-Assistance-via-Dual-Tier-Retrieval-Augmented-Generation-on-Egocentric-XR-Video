# FU21: omission alerts scored by critical moment and by distinct missed step (CaptainCook4D dev; truth objective)

23 critical moments (a gold step starts while a task-graph parent has no gold start yet; AG01's definition); caught by an alert in [m − 10, m + 60] s. 230 min.

| Arm | alerts | moments caught | distinct missing steps named by true alerts | false / 10 min |
|---|---|---|---|---|
| raw (FU12) | 65 | 15 / 23 | 39 | 1.43 |
| wording 1 (FU16) | 31 | 8 / 23 | 34 | 0.22 |
| wording 2 (FU16b) | 28 | 9 / 23 | 29 | 0.26 |
| wording 3 (FU16c) | 29 | 9 / 23 | 33 | 0.13 |
| mean of the three wordings (FU19) | 34 | 10 / 23 | 34 | 0.30 |

Moments raw catches and the three-wording mean loses (each raw alert in the window: its parents' max P(yes) over the windows; the parent's first gold start):

- 16_40, moment 638 s ("Whisk the egg mixture in the bowl"), alert 656 s, keep 0.17: "Slowly pour the whisked eggs into the pan" P 0.83, first gold start 1378 s
- 16_40, moment 1233 s ("Cook for 1 minute, mixing everything"), alert 1287 s, keep 0.24: "Add 1/8 tsp of turmeric to the pan" P 0.80, first gold start 1578 s, "Add tomatoes to the pan" P 0.76, first gold start 699 s
- 16_44, moment 635 s ("Add chilli to the pan"), alert 654 s, keep 0.13: "Add 1/3 tsp salt to the pan" P 0.87, first gold start 246 s
- 16_44, moment 745 s ("Whisk the egg mixture in the bowl"), alert 795 s, keep 0.18: "Add 1/3 tsp salt to the pan" P 0.82, first gold start 246 s
- 22_13, moment 682 s ("Put tomatoes on a serving plate"), alert 714 s, keep 0.20: "Stop stirring when it's nearly cooked to allow it to set into an omelette" P 0.80, first gold start 758 s

Rule (EXPERIMENTS.md FU21, fixed before): the three-wording mean catches ≥ 80 % of the moments raw catches (10 of 15): not met.

Exploratory, after the rule (disclosed): moments caught only by *true* alerts (the alert names a step with no gold start yet), since a wrong alert can fall in a moment's window by timing: raw (FU12) 10; wording 1 (FU16) 6; wording 2 (FU16b) 6; wording 3 (FU16c) 7; mean of the three wordings (FU19) 7.
