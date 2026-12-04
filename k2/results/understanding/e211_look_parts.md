# E211: where the proposed look's time goes (4B, E204's form, 3 dev videos × 40 looks; objective, diagnostic)

Medians over 120 looks; shares of the median look (1.66 s).

| Part | time (share) |
|---|---|
| preparing the inputs (resize, processor, template) | 0.01 s (0 %) |
| vision encoder (two 320 frames) | 0.20 s (12 %) |
| reading the rest of the prompt (332 tokens after the reused instructions) | 0.85 s (51 %) |
| writing the answer (23 tokens, 38 per s) | 0.61 s (37 %) |
| the rest (item list, parsing, Python) | -0.01 s |

Rule (EXPERIMENTS.md E211, fixed before): the next less-compute test targets the largest part: writing → lossless speculative decoding or a shorter answer; vision → reusing a frame's encoding across looks; reading → fewer tokens read (shorter item list or fewer image tokens).
- largest part: read
