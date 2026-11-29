# E191: does a schedule look while things happen? (HD-EPIC, 39 dev videos, look times only)

Seen = a look inside the action; seen early = a look inside its first 3 s. Objective, no model.

| Unit | n | clock (every 4 s): seen / early | gate: seen / early | every 2 s: seen / early | clock, gate's budget: seen / early |
|---|---|---|---|---|---|
| actions, all | 9879 | 39 / 37 % | 34 / 29 % | 63 / 63 % | 32 / 28 % |
| actions < 2 s | 7413 | 26 / 26 % | 22 / 22 % | 51 / 51 % | 20 / 20 % |
| actions 2 to 5 s | 1785 | 73 / 67 % | 57 / 49 % | 100 / 100 % | 60 / 53 % |
| actions ≥ 5 s | 681 | 100 / 75 % | 99 / 56 % | 100 / 100 % | 100 / 59 % |
| recipe steps | 405 | 93 / 71 % | 92 / 52 % | 95 / 95 % | 90 / 52 % |

Looks per video (mean): clock (every 4 s) 272, gate 214, every 2 s 542, clock, gate's budget 215

Rule (EXPERIMENTS.md E191, fixed before), on actions ≥ 2 s (2 to 5 s and ≥ 5 s pooled) and recipe steps, share seen per video:
- (a) the gate places its looks better than evenly spaced ones if gate − (clock, gate's budget) has an interval above 0 on both units;
- (b) the gate's recall is high enough to stand in for the clock if gate − clock (every 4 s) has a lower end ≥ −0.05 on both units.
- actions ≥ 2 s: gate − clock, gate's budget -0.036 (-0.067 … -0.005), p = 0.031, 39 videos
- actions ≥ 2 s: gate − clock (every 4 s) -0.132 (-0.162 … -0.102), p = 0.000, 39 videos
- recipe steps: gate − clock, gate's budget +0.021 (-0.019 … +0.063), p = 0.351, 22 videos
- recipe steps: gate − clock (every 4 s) -0.017 (-0.045 … +0.009), p = 0.261, 22 videos
