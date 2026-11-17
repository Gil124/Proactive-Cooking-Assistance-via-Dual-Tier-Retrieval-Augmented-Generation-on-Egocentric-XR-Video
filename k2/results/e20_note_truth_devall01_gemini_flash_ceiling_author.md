# E20 — are K2's notes true to the video? (devall01, gemini_flash_ceiling, author standard)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 268 | 57% | 34% | 9% | 54% | 28% |
| During a gold step | 231 | 60% | 32% | 8% | 56% | 22% |
| Between gold steps | 37 | 41% | 43% | 16% | 43% | 62% |
| Judge: recipe activity | 194 | 63% | 28% | 8% | 59% | 0% |
| Judge: other kitchen activity | 74 | 41% | 47% | 12% | 43% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 93; of those, the note is **correct to the video** for 45 (48%), 9 of them during other kitchen activity.

