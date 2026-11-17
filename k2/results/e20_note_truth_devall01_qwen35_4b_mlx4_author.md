# E20 — are K2's notes true to the video? (devall01, qwen35_4b_mlx4, author standard)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 263 | 42% | 31% | 27% | 41% | 26% |
| During a gold step | 234 | 44% | 31% | 25% | 42% | 21% |
| Between gold steps | 29 | 28% | 28% | 45% | 34% | 62% |
| Judge: recipe activity | 195 | 48% | 32% | 19% | 45% | 0% |
| Judge: other kitchen activity | 68 | 25% | 26% | 49% | 29% | 100% |

**`now` questions** (pass 1 step judge): 161 with a sampled segment; scored 0 by the step judge: 76; of those, the note is **correct to the video** for 30 (39%), 4 of them during other kitchen activity.

