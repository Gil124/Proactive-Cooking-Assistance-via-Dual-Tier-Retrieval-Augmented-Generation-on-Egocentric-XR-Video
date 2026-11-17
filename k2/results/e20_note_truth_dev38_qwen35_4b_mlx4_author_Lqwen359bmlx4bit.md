# E20 — are K2's notes true to the video? (dev38, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 268 | 84% | 2% | 13% | 77% | 26% |
| During a gold step | 235 | 86% | 3% | 11% | 80% | 21% |
| Between gold steps | 33 | 70% | 0% | 30% | 55% | 56% |
| Judge: recipe activity | 195 | 90% | 1% | 9% | 87% | 0% |
| Judge: other kitchen activity | 67 | 66% | 7% | 27% | 48% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

