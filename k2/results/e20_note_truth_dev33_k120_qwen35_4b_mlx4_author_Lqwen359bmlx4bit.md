# E20 — are K2's notes true to the video? (dev33_k120, qwen35_4b_mlx4, author standard)

Judge `local:mlx-community/Qwen3.5-9B-MLX-4bit` sees 3 frames of each memory segment and K2's note, never the recipe or gold. Segment-level, unweighted.

| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |
|---|---|---|---|---|---|---|
| All sampled | 266 | 76% | 2% | 22% | 61% | 28% |
| During a gold step | 234 | 78% | 2% | 21% | 61% | 22% |
| Between gold steps | 32 | 62% | 3% | 34% | 62% | 67% |
| Judge: recipe activity | 173 | 79% | 1% | 21% | 61% | 0% |
| Judge: other kitchen activity | 67 | 64% | 3% | 33% | 52% | 100% |

**`now` questions** (pass 1 step judge): 0 with a sampled segment; scored 0 by the step judge: 0; of those, the note is **correct to the video** for 0 (0%), 0 of them during other kitchen activity.

