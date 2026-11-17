# E20 — are K2's notes true to the video? (dev34, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 268 | 85% | 3% | 12% | 83% | 24% |
| During a gold step | 234 | 87% | 2% | 11% | 83% | 22% |
| Between gold steps | 34 | 74% | 9% | 18% | 82% | 42% |
| Judge: recipe activity | 198 | 89% | 2% | 10% | 87% | 0% |
| Judge: other kitchen activity | 64 | 73% | 6% | 20% | 67% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

