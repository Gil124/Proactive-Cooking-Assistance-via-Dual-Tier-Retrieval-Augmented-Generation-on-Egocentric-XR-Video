# E20 — are K2's notes true to the video? (dev38_clean, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 268 | 83% | 2% | 15% | 77% | 24% |
| During a gold step | 237 | 84% | 2% | 14% | 79% | 20% |
| Between gold steps | 31 | 74% | 0% | 26% | 58% | 57% |
| Judge: recipe activity | 201 | 88% | 1% | 11% | 85% | 0% |
| Judge: other kitchen activity | 63 | 67% | 5% | 29% | 51% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

