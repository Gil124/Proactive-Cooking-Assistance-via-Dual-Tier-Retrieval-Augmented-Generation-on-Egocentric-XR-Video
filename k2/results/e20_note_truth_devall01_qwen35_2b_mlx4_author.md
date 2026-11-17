# E20 — are K2's notes true to the video? (devall01, qwen35_2b_mlx4, author standard)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 263 | 38% | 32% | 30% | 52% | 26% |
| During a gold step | 228 | 39% | 32% | 29% | 52% | 23% |
| Between gold steps | 35 | 37% | 29% | 34% | 54% | 49% |
| Judge: recipe activity | 194 | 42% | 35% | 23% | 56% | 0% |
| Judge: other kitchen activity | 69 | 28% | 22% | 51% | 41% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 108; of those, the note is **correct to the video** for 34 (31%), 7 of them during other kitchen activity.

