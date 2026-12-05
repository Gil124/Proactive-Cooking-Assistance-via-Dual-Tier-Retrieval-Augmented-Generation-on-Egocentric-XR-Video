# AG03: does the light model's boundary score find a pause to speak in?

HD-EPIC dev (P03, P04), 39 videos, 1394 ready times; EUPE ViT-B/16 at 1 fps, E15's rule (w = 2 s, z = 3); 1.3 boundaries per minute (median per video).

| Policy | free at delivery | coarse breakpoint | median wait (s) |
|---|---|---|---|
| P0 immediately | 19.8% | 8.8% | 0.0 |
| P3 wait for a light-model boundary | 23.5% | 9.4% | 15.0 |
| C3 P3's waits shuffled | 19.4% | 7.9% | 15.0 |

P3 − P0 +3.7% [+0.8%, +6.2%]; P3 − C3 +4.1% [+2.2%, +6.4%].

Rule (Notes/26 AG03, fixed before running; AG02's): not met.
