# E20 — are K2's notes true to the video? (devall01, qwen3vl_8b_or, author standard)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 259 | 29% | 45% | 26% | 15% | 31% |
| During a gold step | 218 | 31% | 45% | 24% | 15% | 26% |
| Between gold steps | 41 | 17% | 44% | 39% | 15% | 59% |
| Judge: recipe activity | 177 | 35% | 47% | 18% | 16% | 0% |
| Judge: other kitchen activity | 81 | 16% | 41% | 43% | 14% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 83; of those, the note is **correct to the video** for 16 (19%), 3 of them during other kitchen activity.

