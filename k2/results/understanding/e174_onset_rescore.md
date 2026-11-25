# E174 — past K2 decisions re-scored against the author's step onsets

42 usable onsets (26 in Part B, unfiltered; primary). Objective against one annotator (AUTHOR_REVIEW.md §10). Exploratory: see EXPERIMENTS.md E174's disclosure.

## (a) *When* answers, Part B (26, primary): hits within τ s

| Answer | answered | 1 s | 2 s | 3 s | 5 s | 10 s | median signed s |
|---|---|---|---|---|---|---|---|
| dataset annotation (preparation start) | 26 / 26 | 2 | 3 | 3 | 6 | 14 | -9.1 |
| K2 v3 recipe-free, never-unknown (dev38_clean bitsw) | 17 / 26 | 3 | 3 | 4 | 9 | 9 | +0.6 |
| K2 v3 recipe-free, unknown allowed (dev38_clean bits) | 7 / 26 | 2 | 2 | 3 | 7 | 7 | +0.6 |
| live triggered memory (e93_live bitsw; Fusion schedule) | 17 / 26 | 0 | 2 | 2 | 3 | 5 | +1.4 |
| fine log in the memory (e100c_fine bitsw; Fusion) | 24 / 26 | 2 | 4 | 4 | 5 | 8 | -26.4 |
| K2 v4 by rule (log's first segment, else reader; Fusion) | 24 / 26 | 2 | 3 | 3 | 4 | 7 | -40.1 |
| E125 onset look (Fusion) | 24 / 26 | 2 | 3 | 3 | 4 | 7 | -40.1 |

## (a) *When* answers, All 42: hits within τ s

| Answer | answered | 1 s | 2 s | 3 s | 5 s | 10 s | median signed s |
|---|---|---|---|---|---|---|---|
| dataset annotation (preparation start) | 42 / 42 | 3 | 6 | 9 | 17 | 28 | -6.6 |
| K2 v3 recipe-free, never-unknown (dev38_clean bitsw) | 28 / 42 | 5 | 6 | 8 | 14 | 16 | +0.6 |
| K2 v3 recipe-free, unknown allowed (dev38_clean bits) | 11 / 42 | 3 | 3 | 5 | 9 | 10 | -0.7 |
| live triggered memory (e93_live bitsw; Fusion schedule) | 30 / 42 | 1 | 4 | 4 | 5 | 10 | +1.5 |
| fine log in the memory (e100c_fine bitsw; Fusion) | 40 / 42 | 5 | 8 | 10 | 13 | 17 | -5.1 |
| K2 v4 by rule (log's first segment, else reader; Fusion) | 40 / 42 | 6 | 8 | 10 | 14 | 19 | -5.0 |
| E125 onset look (Fusion) | 40 / 42 | 7 | 8 | 8 | 12 | 21 | -7.0 |

## Decisions (Part B; decided arm vs the alternative; paired by video, exact sign-flip)

| Decision | 3 s: decided / other | 10 s: decided / other | videos win / loss / tie (10 s) | sign-flip p (10 s) | reading |
|---|---|---|---|---|---|
| (1) K2 v4 *when* by rule (E100 / E106) | 3 / 4 | 7 / 9 | 1 / 2 / 10 | 0.750 | not supported |
| (2) never-unknown (E88) | 4 / 3 | 9 / 7 | 2 / 0 / 11 | 0.500 | not supported |
| (3) E125's onset look | 3 / 3 | 7 / 7 | 0 / 0 / 13 | 1.000 | not supported |

## (b) Gate: an event-driven forward within ±Δ s (all 42)

| Events | ±1 s | ±2 s | ±3 s |
|---|---|---|---|
| author onsets | 31 / 42 | 38 / 42 | 40 / 42 |
| annotated starts | 34 / 42 | 42 / 42 | 42 / 42 |
| random times (mean of 200 per onset) | 24.1 / 42 | 33.3 / 42 | 37.2 / 42 |

Lift at ±2 s over random: +11.2% (onset hit rate 90%, Wilson 78% … 96%; random 79%).

## (c) L1: the recipe-free ACTION log itself (no reader), all 42

33 onsets whose step verb is in the observer's list; 9 not observable by verb (1/2, Cook, Heat, Stop, Transfer).

| Match | 1 s | 2 s | 3 s | 5 s | 10 s | random times, 5 s |
|---|---|---|---|---|---|---|
| strict verb class | 6 / 33 | 9 / 33 | 13 / 33 | 17 / 33 | 22 / 33 | 2.9 / 33 |
| lenient (whisk = stir, add = pour) | 6 / 33 | 9 / 33 | 13 / 33 | 20 / 33 | 25 / 33 | 3.8 / 33 |

Strict, τ = 5 s: lift over random +42.9% (hit rate 52%, Wilson 35% … 67%; random 9%).

Rule (EXPERIMENTS.md E174, fixed before): decisions are supported / reversed / not supported as in the table; gate and L1 track onsets if the lift's interval excludes 0 (hit-rate interval above the random rate). Exploratory (one annotator, n = 26 / 42).
