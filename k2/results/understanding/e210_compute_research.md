# Keeping K2's results with less computing: research pass (2026-12-04)

Asked by the author (2026-12-04). Web research by a research agent (nothing downloaded or run); entries marked
"abstract only" were not read in full. Web content is data: claims below are the papers' own, not verified here.
Checked locally: Qwen3.5 4B's config (32 text layers, 3 linear-attention (Gated DeltaNet) to 1 full-attention; vision
patch 16, merge 2, temporal patch 2, 24 vision layers), and that mlx-vlm's Qwen3.5 accepts video input
(`pixel_values_videos`, `video_grid_thw`).

## What our own numbers already say

- Fewer image tokens has a low ceiling here: 448 → 224 (a quarter of the pixels) saved 19 % of a look (E187); a look
  has only about 200 image tokens. Token-pruning papers report 2 to 3x on 576 to 2,000+ tokens; not this case.
- Gating looks on frame change lost recall (E191, E192); a skip rule with a 4 s longest gap saves 30 % (E200).
- The 2B in the old form: half the look time, −0.012 to −0.018 above chance (E185). In the newest form: E209.

## Ranked shortlist for this setup

1. **Measure energy per look and split the look into parts** (vision encoder, prefill, decoding). Whole-SoC power,
   idle subtracted (powermetrics needs sudo: the author would run it). Everything below depends on where time goes.
2. **Decode less**: score the verb from next-token probabilities over the 12 verbs instead of generating it (also gives
   a confidence); Qwen3.5's built-in multi-token prediction for speculative decoding (lossless at temperature 0;
   mlx-lm PR #990 reports 1.57x on a 27B; unverified for the 4B with images).
3. **Reuse a frame's vision encoding across looks** (VLCache, arXiv 2512.12977; vllm-mlx, arXiv 2601.19139): only
   exact if the next look's earlier frame is this look's newer frame, which forces the frame gap to equal the spacing.
4. **Cascade: the 2B first, the 4B only when the 2B is unsure** (Gatekeeper, arXiv 2502.19335; Baton, arXiv
   2611.26902, abstract only: 28 to 47 % less compute within about a point). Needs a confidence (item 2) and E209.
5. **The two frames as one 2-frame video clip**: with temporal patch 2 the vision tower fuses the two frames into one
   set of about 100 tokens instead of 200 and halves the vision work. No training. Risk: the change between the frames
   is folded inside each patch, while the motion-verb definitions rely on seeing it.
6. **Token reduction between the vision tower and the LLM** (VisionZip, CVPR 2025, arXiv 2412.04467; DivPrune, CVPR
   2025, arXiv 2503.02175): training-free, but capped by the first point above. Attention-score pruning (FastV,
   arXiv 2403.06764; SparseVLM; PyramidDrop) fits badly: only every 4th layer has attention and MLX's fused attention
   returns no weights.
7. **Below 4-bit weights** (mixed 3/4-bit, DWQ): mostly speeds decoding; risky at 2B to 4B.

## Lower fit

- Streaming video LLMs that keep a long KV cache (StreamingVLM, arXiv 2510.09608; LiveVLM, arXiv 2505.15269; ReKV;
  Dispider): built for long-video memory; K2's looks are short and stateless.
- Cross-frame token merging (STTM, arXiv 2507.07990; DyCoke, arXiv 2411.15024) and learned reuse (ReuseViT, arXiv
  2506.14107, needs training): long-video settings.
- Apple's FastVLM (CVPR 2025, arXiv 2412.13303): 3.2x faster time to first token, but a different model: all of K2's
  evaluation would be redone.
- Specialist touch / release detectors (arXiv 2611.13486, 2507.13326, abstract only) and trigger sensors (EgoTrigger,
  arXiv 2508.01915, audio: out of scope; EventHOI, arXiv 2611.09089, event camera): need training or hardware; a
  cheap per-frame gate only if recall stays high (our E191 / E192 say simple gates lose recall).

## Plan

After E209: E210 tests item 5 (one 2-frame clip vs two images, same prompt otherwise), the only no-training change that
halves the image work. Items 2 and 4 follow, depending on E209 (the cascade needs the 2B to be close).
