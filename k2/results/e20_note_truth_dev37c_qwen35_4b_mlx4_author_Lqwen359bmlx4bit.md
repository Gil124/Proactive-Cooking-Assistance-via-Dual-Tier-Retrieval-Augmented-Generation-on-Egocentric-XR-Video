# E20 — are K2's notes true to the video? (dev37c, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 265 | 81% | 3% | 16% | 63% | 27% |
| During a gold step | 236 | 81% | 3% | 16% | 62% | 23% |
| Between gold steps | 29 | 79% | 0% | 21% | 66% | 55% |
| Judge: recipe activity | 187 | 89% | 2% | 9% | 65% | 0% |
| Judge: other kitchen activity | 68 | 56% | 6% | 38% | 51% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

