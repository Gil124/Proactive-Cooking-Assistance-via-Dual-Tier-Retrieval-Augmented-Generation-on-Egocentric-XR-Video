# E20 — are K2's notes true to the video? (dev37a_cl2, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 266 | 85% | 3% | 11% | 61% | 27% |
| During a gold step | 228 | 87% | 4% | 10% | 60% | 25% |
| Between gold steps | 38 | 76% | 3% | 21% | 68% | 42% |
| Judge: recipe activity | 186 | 89% | 2% | 9% | 61% | 0% |
| Judge: other kitchen activity | 70 | 76% | 4% | 20% | 57% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

