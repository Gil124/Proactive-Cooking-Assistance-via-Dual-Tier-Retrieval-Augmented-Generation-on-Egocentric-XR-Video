# 20 — K2: anchoring things in 3D space (possibility, 2026-11-13)

Raised by the author after the E21 audit. **Status: idea with evidence for it; not an
experiment yet.** Outside the PIC's commitments (optional extra, `k2-scope-no-extra-burden`).

## Why it is worth considering

K2's registry (E21, `Notes/19`) links sightings of one thing by **name, colour and material**.
The author's audit (`k2/AUTHOR_REVIEW.md` §7) found **88 %** of later sightings correct, and the
errors have one shape:

- **Every wrong link is a look-alike storage thing**: drawers (×3), containers (×2), a bottle,
  a bag, a plate. Names and colours cannot tell two white drawers apart; **where they are** can.
  A drawer is a fixture: its 3D position identifies it almost perfectly.
- **3 of 4 duplicates** are the same pan / spoon / laptop coming back after 6–17 min. Position
  would say "this pan is where pan-1 was".
- Food, pans, boards, bowls, spoons were never linked wrongly: 3D is a fix for one class, not a
  replacement for the names.

## What the literature has (kitchens)

| Work | What it does | Result | Fit |
|---|---|---|---|
| Lift, Match, Keep (Plizzari et al., 3DV 2025) [T48] | Lift each 2D sighting to 3D world coordinates; match by appearance + 3D position + hand interaction; keep tracks out of view | EPIC-KITCHENS, 100 long videos: 57 % of objects located after 120 s vs 33 % (3D baseline), 17 % (2D tracker) | Closest to K2's registry; ours is the name-based version |
| HD-EPIC (CVPR 2025) [T58, T63] | 9 kitchens as 3D digital twins (413 fixtures), ~20K object movements, "object itinerary" questions | Best model (Gemini Pro) ≈ 38 % on the VQA | Identity and location ground truth for an outside check |
| MASt3R-SLAM, VGGT [T64] | Camera pose + depth from a single RGB video | — | 3D for a camera with no depth (Ray-Ban) |

Nobody evaluates a *small* real-time VLM + registry with 3D position; that comparison would be
new.

## Is hardware needed? Not necessarily

| Route | What | Needs | Cost |
|---|---|---|---|
| **1. Recorded data (first)** | CaptainCook4D also recorded HoloLens 2 depth and head pose | Check the public release has them for our dev videos | No hardware; offline |
| 2. Software on the GPU | Monocular SLAM / depth on the head-camera video | IST RTX 5090 for real time (too heavy for the Mac M4) | No new device |
| 3. A device with pose + depth | Project Aria, HoloLens 2, Quest 3 expose head pose / depth; **Ray-Ban Meta does not** | New hardware (Aria via Meta's research programme) | Highest |

## Expected effect, honestly

- On the **understanding score: probably small**; none of the 618 questions asks "is this the
  same drawer?".
- On **what Fusion needs** ("where did I put the salt?", "which pan has the eggs?"): potentially
  large. That needs a "where is X" question set (HD-EPIC's itinerary questions, or our own from
  the registry) before it can be shown.

## Pilot result (2026-11-13, EXPERIMENTS E28)

- **Data exists without new hardware**: head pose for 11 of 14 dev videos (all of 22_137 and 16_44,
  which hold 7 of the 8 wrong links); depth too, but 2.1 GB per video.
- **Alignment needs care**: the release's "sync" pose is 1–2 s off the GoPro and drifts; estimated
  per 2-min window from head rotation vs image motion (r = 0.57–0.81).
- **Position separates fixtures, not carried things.** Wrong links: gaze points 1.66 m apart
  (median); right links of non-storage things 0.21 m; but right links of a milk bottle or a bag
  carried across the kitchen are also 1.3–1.9 m apart. So a 3D veto only for fixtures (drawers,
  cupboards, shelves, fridge): it catches both drawer errors on the pilot and breaks nothing, but
  2 videos are too few to adopt. Carried things need what LMK uses: hand interaction (a position
  holds until the hand moves the object).

## Next steps, in order

1. ~~**E21c**~~ (done): rules without 3D removed every drawer error and 7 of 11 wrong links;
   the 4 left are carried look-alike containers, which position does not separate either.
2. ~~**Check CaptainCook4D's release**~~ (done): pose for 11 / 14 dev videos.
3. Parked; only if drawer / fixture errors come back on more videos: **E28 position veto**, 3D position used only to
   *veto* a storage-thing link (> ~0.5 m apart → different thing), never to replace names;
   scored with the same audit page.
4. If it helps: route 2 (monocular 3D on the 5090) to bring it to the Ray-Ban stream; HD-EPIC
   associations [T63] as the outside identity check.
5. In the thesis: cite LMK and HD-EPIC as the 3D extension of the registry, with the
   name-based 88 % as the baseline.
