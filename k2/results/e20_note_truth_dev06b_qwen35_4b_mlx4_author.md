# E20 — are K2's notes true to the video? (dev06b, qwen35_4b_mlx4, author standard)

Judge `google/gemini-3.8-flash` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 56 | 43% | 36% | 21% | 34% | 20% |
| During a gold step | 50 | 42% | 36% | 22% | 32% | 18% |
| Between gold steps | 6 | 50% | 33% | 17% | 50% | 33% |
| Judge: recipe activity | 45 | 44% | 36% | 20% | 33% | 0% |
| Judge: other kitchen activity | 11 | 36% | 36% | 27% | 36% | 100% |

**`now` questions** (pass 1 step judge): 35 with a sampled segment; scored 0 by the step judge: 19; of those, the note is **correct to the video** for 6 (32%), 2 of them during other kitchen activity.

