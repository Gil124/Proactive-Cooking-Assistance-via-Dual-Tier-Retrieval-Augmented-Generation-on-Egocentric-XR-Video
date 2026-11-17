# E20 — are K2's notes true to the video? (dev37d, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 264 | 88% | 1% | 11% | 74% | 27% |
| During a gold step | 226 | 88% | 0% | 12% | 73% | 24% |
| Between gold steps | 38 | 87% | 5% | 8% | 79% | 41% |
| Judge: recipe activity | 191 | 92% | 0% | 8% | 78% | 0% |
| Judge: other kitchen activity | 69 | 75% | 3% | 22% | 61% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

