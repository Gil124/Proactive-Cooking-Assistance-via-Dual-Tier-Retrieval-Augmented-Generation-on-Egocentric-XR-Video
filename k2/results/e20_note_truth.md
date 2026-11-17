# E20 — are K2's notes true to the video? (dev06b, Qwen3.5 4B)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 262 | 17% | 59% | 24% | 39% | 30% |
| During a gold step | 222 | 19% | 59% | 23% | 39% | 26% |
| Between gold steps | 40 | 5% | 60% | 35% | 35% | 52% |
| Judge: recipe activity | 184 | 20% | 65% | 15% | 40% | 0% |
| Judge: other kitchen activity | 78 | 9% | 45% | 46% | 35% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 79; of those, the note is **correct to the video** for 9 (11%), 1 of them during other kitchen activity.

