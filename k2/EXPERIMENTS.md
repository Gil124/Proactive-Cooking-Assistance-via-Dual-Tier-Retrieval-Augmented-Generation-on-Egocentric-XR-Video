# K2 experiment log

Every experiment gets an entry: the question, the exact setup, the command, the key numbers,
the decision taken, and where the full results are. Aborted and superseded experiments stay
in the log. Add the entry in the same commit as the results.

- Full reports and run metadata: `results/runs/{run_id}/` (written by `k2 eval`), gate
  comparisons `results/gate_eval/`, analyses `results/analysis/`, figures `results/figures/`
  (`uv run --with matplotlib python scripts/figures.py`). Raw per-frame outputs and
  videos stay in `data/runs/{run_id}/` (git-ignored, reproducible from the command).
- Author's own review of the models (rankings, notes, labels, and where they differ from these
  metrics): [`AUTHOR_REVIEW.md`](AUTHOR_REVIEW.md). Read it beside every model result. Outside benchmarks compared with ours: `../Notes/18-k2-external-benchmarks.md`.
- Protocol: [`../Notes/12-k2-evaluation.md`](../Notes/12-k2-evaluation.md). Dataset rationale:
  [`../Notes/14-k2-dataset-choice.md`](../Notes/14-k2-dataset-choice.md).
- Unless stated: CaptainCook4D egg recordings, `config/splits.yaml` (dev 14 videos / test 19,
  by cook), Mac M4 16 GB development machine. **No latency here is K2 latency**: that is
  measured on the RTX 5090 only (Notes/12, Q3).

Template:

```
## Exx — title (date, status: planned | running | done | aborted | superseded)
Question · Setup (split, fps, gate, models, where they ran, config hashes) · Command ·
Results (key numbers) · Decision · Artifacts
```

## How the experiments fit together

The PIC's design splits **when to look** (the gate) from **what is happening** (the model).
The experiments test each part alone, then together:

| Exp | When to look | What is happening | Question |
|---|---|---|---|
| E03 | gate (depth + settle + heartbeat) | — (no model) | Does a cheap mechanism find key moments? |
| E04 | fixed clock (VLM every 4 s; encoders every frame, PIC gate ≈ ungated) | each candidate | Baseline: what does each model see, how good are its descriptions? |
| E05 | gate (offline replay) | encoders | Quality lost when encoders see only the gate's frames? |
| E06 | gate (+ slower heartbeat) | VLMs | The PIC design: does calling at key moments beat the clock? |

In E04 the models do not detect moments: K2 memory breaks a segment when a description
changes, and boundary recall measures how close those breaks are to gold step starts. On a
4 s clock a break can come up to 4 s late however good the model is; E06 removes that limit.

## Findings so far (2026-10-27, dev only)

> **Reading note (2026-11-11).** K2 is evaluated on understanding what is happening (entity
> states, events, memory of what happened when), not on step recognition
> (`Notes/15-k2-understanding.md`). Step macro-F1 and boundary F1 below are diagnostics; they
> do not choose the model. The primary scores need the egg-state annotation.

Solid (E03):
1. The PIC gate as written does not filter head-mounted video (forwards ~95 %).
2. Depth score + settle + one shared 3 s heartbeat (E03b): 87 % of frames dropped, 93 % of
   step starts within 2 s (79 % within 1 s), longest unseen stretch while cooking 3.2 s. The
   heartbeat costs frames only (90 → 87 % dropped), not recall. Dev operating point; confirm
   on test.

E04 (all 14 models, dev):
3. Change is easier than identity, but K2's boundaries are only modestly better than chance
   (F1 ±5 s 0.25–0.31 vs chance 0.21–0.24): recall alone (51–75 % at ±5 s) overstated it.
4. Boundary timing is also bound by the 4 s call clock → E06.
5. Size buys little: Qwen3.5 4B 4-bit on the Mac matches Qwen3.6 27B (step F1 0.30 vs 0.29;
   boundary F1 0.30 vs 0.31); only Gemini Flash is clearly ahead on recognition (0.35).
6. Gemma 4 E4B (PIC model) is weakest on recognition among the small VLMs (0.18 vs 0.30) and
   barely above chance on boundaries (+0.02); it often answers without field labels — check
   its videos (E07) before concluding.
7. Low recognition looks like an alignment / context limit more than perception (K2 says
   "stirring vegetables", the stand-in maps it to `cook`): argues for Fusion with K1 context.

Weak spots:
8. Egg doneness: no model describes an intermediate state; Gemma E4B says "liquid" for 43 % of
   `cook` frames; SigLIP text alignment says `scorched` almost everywhere; colour floor useless
   on the centre crop. Needs egg-state gold; possibly a doneness question in K2's own words.
9. Encoders are cheap scene-change detectors (CLIP 52 % at ±5 s) but cannot read the egg
   zero-shot; a probe needs egg-state gold.

Figures: `results/figures/e03_*.png` (view stability, gate trade-off and variants, recall by
timing tolerance), `e04_*.png` (boundary F1 vs chance, step recognition, egg state during
`cook`).

Not concludable yet: latency (5090), test split, own recordings, Gemini 3.1 Pro (7/14).

Next: E06 and egg-state annotation first; shortlist Qwen3.5 2B / 4B with Gemma 4 E4B for the
5090 latency runs.

---

## E00 — Pipeline smoke tests (2026-10-25, done)

**Question.** Does the benchmark run end to end (fetch → gate → model → render → eval)?

**Setup.** Single dev videos, 10–60 s, runs `smoke01`–`smoke05`, `smoke07` (deleted after
checking; findings below are the record).

**Results and fixes.**
- Gate as written in the PIC (SSIM < 0.9 or depth peak) forwarded 467 of 480 frames on a
  60 s clip: SSIM barely filters head-mounted video (followed up in E03).
- YAML read the video id `16_3` as the integer 163: all ids in `splits.yaml` quoted; the
  runner now refuses unquoted ids.
- Gemma 4 E2B (bf16, PyTorch MPS) runs on the Mac: ~2.4 s per call after an ~80 s warm-up.
- Gemma 4 E4B (MLX 4-bit) answers the two-line prompt without the `Food:`/`Action:` labels:
  the parser now falls back to line order; the raw answer is always kept.
- OpenRouter: every candidate returned a parseable answer; Gemma 4 31B answers in a sentence.
- Colour floor on the centre crop calls a wooden board `scorched`: expected without a
  localiser; kept as the floor.

## E01 — First dev runs with K1 labels inside K2 (2026-10-25, aborted)

**Question.** Quality of the minimum set on dev when models label frames with K1's
vocabulary (egg states, action classes).

**Setup.** `devmac01` (floor, CLIP, SigLIP 2, Gemma 4 E2B; Mac), `devapi01` (7 OpenRouter
VLMs), 4 fps, VLMs one call per 4 s, PIC gate.

**Why aborted.** Author decision: K2 must not know K1 (`Notes/04` §4.5 revision). Prompts
listed K1 label names (`coagulating`, `finish_off_heat`), which off-the-shelf models were
never trained on, and placed mapping inside K2. Runs stopped; partial outputs (Qwen3-VL, 647
calls; CLIP, part of one video) deleted. Superseded by E04.

## E02 — K2 observer design check (2026-10-25, done)

**Question.** With K2 as an observer (own words / embeddings, no K1) and Fusion aligning to
K1, does the chain work and what does it show?

**Setup.** Run `smoke06`: video 22_13 (Herb Omelet, dev), full length (13.6 min), 4 fps, PIC
gate; colour floor and CLIP ViT-L/14 on the Mac, Qwen3-VL 8B via OpenRouter (Parasail), one
call per 4 s.

```bash
uv run k2 run --model colour_floor --model clip_l14 --model qwen3vl_8b_or --videos 22_13 \
  --fps 4 --vlm-rate 0.25 --run smoke06
uv run k2 eval --run smoke06
```

**Results** (`results/runs/smoke06/report.md`).
- K2 descriptions are informative ("green scrambled eggs, slightly browned, creamy texture"),
  but Qwen3-VL at 360p often calls the cilantro omelette "green chopped veggies": a K2
  perception limit.
- Fusion's stand-in alignment maps "slightly browned" to `scorched` too readily: a Fusion
  limit, now visible separately from K2.
- VLM action boundaries arrive 6–11 s after the gold step starts at one call per 4 s
  (boundary recall ±2 / 5 / 10 s: 0 / 7 / 21 %); CLIP scene track 7 / 43 % at ±2 / 5 s.
- Step recognition after alignment (one video, not a result): CLIP macro-F1 0.21, Qwen3-VL
  0.06 — stirring vegetables is aligned to `cook`, since K2 does not know the recipe.

**Decisions (dev settings).** K2 memory: text segments break below cosine 0.50 (0.70 split on
rewording), minimum segment 6 s; encoder segments use a relative rule (0.15 below the running
median of consecutive cosines) because similarity scales differ between encoders. Fusion
smoothing k = 2. Fixed two bugs: unnamed embedding segments merged into one; Fusion dropped
the action when a VLM omitted it.

## E03 — Key moments: what the gate should forward (2026-10-25, done)

**Question.** Does the PIC gate (YETI's SSIM + StreamRAG's depth score) select key moments on
head-mounted video, and does "the view settles after head movement" (author's hypothesis
after reading YETI) help?

**Setup.** Dev split, 14 videos, 4 fps, cached gate signals (DINOv2-small `[CLS]` for the
depth score, grey 160 px SSIM). Key moments = CaptainCook4D step starts (231 in dev).

```bash
uv run python scripts/view_stability.py dev
uv run k2 gate-eval --split dev --sweep
```

**Results.**
- View stability (`results/analysis/view_stability_dev.md`): median consecutive SSIM 0.50;
  0.32 at step starts (head moves between tasks), 0.60 while stirring at the pan, 0.64 while
  whisking.
- YETI drops frames with SSIM ≥ 0.9 ("the user is not doing anything") and uses a *pause in
  object-count change* to decide when to **intervene**; the PIC's sentence "low-SSIM frames are
  redundant" is reversed (erratum in `Notes/04` §4.4).
- Gate variants (`results/gate_eval/dev.md`; event recall excludes heartbeat frames):

| Gate | Dropped | Event recall ±1 / 2 / 3 s | Median delay | Missed (10 s) | Longest gap while cooking |
|---|---|---|---|---|---|
| PIC: SSIM + depth | 5 % | 100 / 100 / 100 % | 0.0 s | 0 % | 8.5 s |
| Depth score only | 94 % | 70 / 85 / 91 % | 0.7 s | 6 % | 94.3 s |
| Settle only (best of sweep) | 91 % | 45 / 72 / 86 % | 1.3 s | 2 % | 27.2 s |
| Depth + settle | 90 % | 79 / 93 / 97 % | 0.6 s | 0 % | 26.3 s |
| Depth + settle + 3 s heartbeat (two heartbeats; bug, see E03b) | 80 % | 77 / 91 / 95 % | 0.6 s | 1 % | 3.2 s |
| **Depth + settle + one shared 3 s heartbeat (E03b)** | **87 %** | **79 / 93 / 97 %** | **0.6 s** | **0.4 %** | **3.2 s** |

**Decisions.**
- Gate = depth score + settle + 3 s heartbeat (`config/gate.yaml` `mode: depth_settle`), dev
  operating point; confirm on test.
- "When to look" (gate, K2) is separated from "when to speak" (intervention policy): YETI's
  pause signal goes to the policy for `D_t = 1` timing (`Notes/04` §4.9 revision).
- Heartbeat is required: slow changes (egg setting) produce no key moment. (Its apparent cost
  in recall here was a bug: see E03b.) Longest gap 3.24 s, not 3.0: the heartbeat fires on the
  first frame ≥ 3 s after the last forward, and 4 fps frames are 0.23–0.27 s apart. Whether a
  slower heartbeat (5–10 s) is enough is a question for E06 / the egg-state gold: how fast can
  the egg change unseen?
- Caveats: step starts stand in for egg-state changes until those are annotated; 4 fps, not 8.

## E03b — One shared heartbeat (2026-10-26, done)

**Question.** Why did adding the 3 s heartbeat to depth + settle lower event recall (±2 s
93 → 91 %)? Raised by the author from `e03_gate_tradeoff.png`.

**Finding: implementation bug, not a trade-off.** The union ran each detector with its own
heartbeat. Isolated on dev (scratch script, same cached signals):

| Variant | Dropped | Recall ±2 s | Longest cook gap |
|---|---|---|---|
| No heartbeat | 90.4 % | 92.7 % | 26.3 s |
| Two heartbeats (as in E03) | 80.1 % | 90.6 % | 3.24 s |
| Fix label precedence only | 80.1 % | 91.4 % | 3.24 s |
| Heartbeat in depth branch only (settle reference untouched) | 85.2 % | 92.3 % | 3.24 s |
| **One shared heartbeat after the union** | **86.7 %** | **92.7 %** | **3.24 s** |

Three effects: (1) the two heartbeats ran on separate clocks, so twice the heartbeat frames;
(2) when one branch said `heartbeat` and the other `settle` on the same frame, `d or r` kept
`heartbeat`, hiding a real event; (3) heartbeat frames became the settle gate's "is this view
new?" reference, suppressing later settle events.

**Fix.** `gate.union_reasons`: detectors run without heartbeats, any event wins, then one
heartbeat on the combined stream. Used by `gate_reasons` (`depth_settle`) and `k2 gate-eval`
(`union`); test added (17/17). `k2 gate-eval` now reports event recall at ±0.5 / 1 / 1.5 / 2
/ 3 / 5 s.

**Results** (`results/gate_eval/dev.md`, `results/figures/e03_recall_by_tolerance.png`): the
operating point is now 87 % dropped, event recall 45 / 79 / 88 / 93 / 97 / 99 % at ±0.5 / 1 /
1.5 / 2 / 3 / 5 s, median delay 0.6 s, longest gap while cooking 3.24 s. With and without the
heartbeat the recall curve is identical: the heartbeat costs only frames (90.4 → 86.7 %).

**Consequences.** `devds01` (six models from E04's incident) ran under the E03 two-heartbeat
gate (80 % dropped), not this one; E05 / E06 use the corrected gate. `Notes/04` §4.4 and
`Notes/12` Q2 numbers updated.

## E04 — Dev quality of the candidates, K2 observer design (2026-10-25 → 27, done)

**Question.** Q1 quality on (nearly) all frames: what does each candidate see (K2 alone), and
how well does it map to K1 after alignment (K2 + Fusion)?

**Setup.** Dev split, 4 fps, **PIC gate** (`mode: pic`, `max_gap_s: 2.0`; started before E03's
decision: forwards ~95 % of frames), VLMs **one call per 4 s of video** (fixed clock).

| Run | Models | Where |
|---|---|---|
| `devmac02` | colour floor, CLIP ViT-L/14, SigLIP 2 So400m, DINOv2 ViT-L/14 | Mac, PyTorch MPS |
| `devapi02` | Qwen3-VL 8B, Qwen3.5 9B, Gemma 4 26B-A4B, Gemma 4 31B, Qwen3.6 27B, Gemini 3.8 Flash, Gemini 3.1 Pro | OpenRouter (provider per call in meta); resumed once after rate limits |
| `devmlx02` | Gemma 4 E4B, Gemma 4 E2B, Qwen3.5 4B, Qwen3.5 2B, Molmo2 8B | Mac, MLX 4-bit |

```bash
uv run k2 run --model colour_floor --model clip_l14 --model siglip2_so400m --model dinov2_l14 \
  --fps 4 --run devmac02
uv run k2 run --model qwen3vl_8b_or ... --fps 4 --vlm-rate 0.25 --run devapi02 --resume
uv run k2 run --model gemma4_e4b_mlx4 ... --fps 4 --vlm-rate 0.25 --run devmlx02
uv run k2 merge --runs devmac02,devapi02,devmlx02 --into devall01
uv run k2 eval --run devall01 && uv run k2 render --run devall01
```

**Incidents.** `devmac02` stopped at the first SigLIP 2 frame after CLIP finished (14/14):
transformers 5.20 returns a model output from `get_image_features`, not a tensor. Fixed in
`models/encoders.py` (`_features`), resumed with `--resume` (floor and CLIP kept); crash log
`data/runs/devmac02.crash1.log`.
- `devmlx02` finished Gemma 4 E4B (14/14), then ran out of GPU memory at the first Gemma 4 E2B
  call while SigLIP 2 shared the 16 GB of unified memory (Metal `kIOGPUCommandBufferCallback
  ErrorOutOfMemory`; log `data/runs/devmlx02.crash1.log`). With the GPU to itself SigLIP 2 then
  ran all 14 videos in under an hour. MLX resumed with `--resume` only after `devmac02`
  finished; MLX's buffer cache is now cleared between models. **Rule for Mac runs: one GPU job
  at a time.**
- `devapi02` finished six of seven OpenRouter models (14/14 each; Qwen3-VL 2 failed calls of
  2,894, the others none). Gemini 3.1 Pro stopped after 7 of 14 videos: HTTP 403, the API
  key's monthly limit ($25) was reached (resets 2026-11-01). Six models are complete; Gemini
  Pro is pending the author's decision (raise the limit or keep 7 videos). Log
  `data/runs/devapi02.crash2.log`.

- **Gate mix-up on resume (found at the first `devall01` eval, 2026-10-26).** `--resume` kept
  the run's stored metadata (PIC gate) but recomputed gate decisions from the current
  `gate.yaml` (`depth_settle`, changed by E03 while E04 ran). SigLIP 2, DINOv2, Gemma 4 E2B,
  Qwen3.5 4B, Qwen3.5 2B and Molmo2 were therefore run on 20 % of frames instead of 96 %, while
  `meta.json` said PIC. Visible in the call counts (SigLIP 2 11,333 vs CLIP 54,126; MLX 2,952
  vs 3,501 VLM calls). The `devall01` report was deleted, not used.
  - Fix: a run always uses the gate stored in its `meta.json` (`bench.py`; warning when
    `gate.yaml` differs); old mode name `ssim_or_depth` accepted as `pic`; test added. Checked:
    recomputed decisions equal CLIP's recorded forwards on 16_3 and 22_41.
  - The six models' outputs were moved to run **`devds01`** (gate `depth_settle`, 3 s
    heartbeat): kept as data for E05 / E06, not part of E04.
  - The six models are being rerun under the PIC gate into `devmac02` / `devmlx02`
    (sequential, one GPU job; ~10–12 h).

**Results** (`results/runs/devall01/report.md`; figures `results/figures/e04_*.png`). All 14
models under the PIC gate; Gemini 3.1 Pro excluded (7 / 14 videos, API budget). Boundary
precision, F1 and a chance level were added to `k2 eval` before scoring (chance = the model's
own boundaries shifted at random within each video, 200 shifts).

| Model | Ran on | Boundary F1 ±5 s | Chance | Recall ±5 s | Step macro-F1 |
|---|---|---|---|---|---|
| CLIP ViT-L/14 | Mac | 0.30 | 0.22 | 52 % | 0.23 |
| SigLIP 2 So400m | Mac | 0.30 | 0.21 | 47 % | 0.18 |
| DINOv2 ViT-L/14 | Mac | 0.17 | 0.21 | 28 % | – |
| Qwen3-VL 8B | OpenRouter | 0.25 | 0.23 | 51 % | 0.28 |
| Qwen3.5 9B | OpenRouter | 0.30 | 0.24 | 73 % | 0.28 |
| Gemma 4 26B-A4B | OpenRouter | 0.27 | 0.24 | 61 % | 0.26 |
| Gemma 4 31B | OpenRouter | 0.28 | 0.24 | 69 % | 0.28 |
| Qwen3.6 27B | OpenRouter | 0.31 | 0.24 | 70 % | 0.29 |
| Gemini 3.8 Flash | OpenRouter | 0.30 | 0.24 | 72 % | 0.35 |
| Gemma 4 E4B 4-bit | Mac MLX | 0.26 | 0.24 | 70 % | 0.18 |
| Gemma 4 E2B 4-bit | Mac MLX | 0.29 | 0.24 | 71 % | 0.15 |
| Qwen3.5 4B 4-bit | Mac MLX | 0.30 | 0.24 | 74 % | 0.30 |
| Qwen3.5 2B 4-bit | Mac MLX | 0.29 | 0.24 | 75 % | 0.26 |
| Molmo2 8B 4-bit | Mac MLX | 0.26 | 0.23 | 61 % | 0.26 |

- **Boundaries beat chance only modestly** (+0.02 to +0.09 F1). Boundary precision is 12–22 %:
  most K2 boundaries are not at step starts. Part of this is expected (K2 also marks changes
  inside a step; gold steps are coarse), but recall alone overstated detection: Gemma 4 E4B's
  70 % recall is 63 % at chance. Encoders (CLIP, SigLIP 2) have the largest margin; DINOv2's
  scene track is below chance with the current segmentation rule.
- **Step recognition** (K2 + stand-in alignment): Gemini Flash 0.35; Qwen3.5 4B on the Mac
  0.30, level with Qwen3.6 27B (0.29). Gemma 4 E4B / E2B lowest (0.18 / 0.15).
- **Egg during `cook`**: no model says "setting" more than 12 % of frames; Gemma 4 E2B leaves
  93 % `unknown`; SigLIP 2's text alignment says `scorched` for 88 %.

**Decision (dev, provisional).** Shortlist for E06 and the 5090: Qwen3.5 4B and 2B (best small
VLMs), Gemma 4 E4B (PIC model, kept as the reference), CLIP (cheap scene track). The
segmentation rule in K2 memory (text similarity on a 4 s clock) is a bottleneck in itself:
E06 (calls at key moments) and a review of the rule come before more model comparisons.

**Artifacts.** `results/runs/devall01/`; videos in `data/runs/devall01/videos/`.

## E06 — VLM at key moments vs on a clock (2026-11-11 → 12, done)

**Question.** Does calling the VLM at the gate's key moments (E03b gate) instead of every 4 s
make K2's record more timely and its understanding better, at what call cost?

**Setup.** Dev, 4 fps, gate `depth_settle` + one shared 3 s heartbeat (E03b). Arms:
A = E04 (`devall01`, PIC gate ≈ ungated, clock 0.25 calls/s); B = `dev06b`: calls on gate
forwards, at most one per 4 s (same budget as A); C = `dev06c`: calls on every gate forward
(≤ 1/s, ~0.5/s). Models: Qwen3.5 2B and 4B, Gemma 4 E4B (B only, slowest), MLX 4-bit on the
Mac, one GPU job at a time. Scored by the understanding evaluation (E08) and boundary F1.

```bash
uv run k2 run --model qwen35_2b_mlx4 --model qwen35_4b_mlx4 --model gemma4_e4b_mlx4 \
  --fps 4 --vlm-rate 0.25 --run dev06b
uv run k2 run --model qwen35_2b_mlx4 --model qwen35_4b_mlx4 --fps 4 --run dev06c
```

**Result, arm B vs A (`dev06b` vs `devall01`, 2026-11-12).** Same three MLX models, same
call cap (0.25/s); B calls on gate forwards and makes 2 759 calls per model vs 3 501 for A
(−21 %). Reports: `results/runs/dev06b/understanding.md`, `data/runs/dev06b/eval/report.md`.

| Model | Understanding A → B (CI of B) | Now | When ±10 s | Order when answered (answered) | Presence recall / false yes | Unknown | Boundary F1 ±5 s (chance) |
|---|---|---|---|---|---|---|---|
| Qwen3.5 4B | 37 → **44 %** (37–50) | 33 → 33 % | 10 → 14 % | 80 % (49 %) → 87 % (67 %) | 29/13 → 41/19 % | 28 → 19 % | 0.30 → 0.28 (0.24) |
| Qwen3.5 2B | 25 → **38 %** (28–46) | 20 → 30 % | 4 → 14 % | 85 % (37 %) → 91 % (49 %) | 27/40 → 29/21 % | 51 → 29 % | 0.29 → 0.26 (0.24) |
| Gemma 4 E4B | 27 → 21 % (12–30) | 29 → 21 % | 7 → 4 % | 94 % (14 %) → 77 % (20 %) | 13/17 → 10/39 % | 40 → 52 % | 0.26 → 0.27 (0.24) |

Reading:
1. **For both Qwen models, gate-scheduled calls give a better record with fewer calls.**
   +7 and +13 points; coverage is what moves (more order questions answerable, "unknown"
   down by 9–22 points, error false yes down to 2–15 %). Calls land on the first steady view
   after a movement (E03), which the model describes more concretely than an arbitrary frame.
   The 4B point estimate (44 %) is above every model in E08 result 1, Gemini Flash (41 %)
   included, though the CIs overlap: the best K2 so far is a 4-bit 4B model on the Mac.
2. **Boundary F1 does not change** (within 0.03, still ~0.03–0.06 above chance). When K2
   *notices* change is still set by text-change segmentation, not by when the VLM is called.
   Understanding improves through better content, not better boundaries; segmentation stays
   the open problem (E08 result 2, item 2).
3. **Gemma 4 E4B gets worse**, abstaining on half the questions; its logs are sparse at the
   steady views (to check on the pages). Model families respond differently to the schedule:
   pick the schedule and the model together.

**Result, arm C (`dev06c`, every gate forward, no cap, 2026-11-12).** 6 197 calls per model
(2.2 × arm B, ~0.55 calls/s).

| Model | A (clock) | B (gate, ≤ 0.25/s) | C (gate, no cap) | C: presence recall / false yes | C: unknown | C: boundary F1 ±5 s (chance) |
|---|---|---|---|---|---|---|
| Qwen3.5 4B | 37 % | **44 %** (37–50) | 42 % (36–48) | 41 / 10 % | 19 % | 0.28 (0.24) |
| Qwen3.5 2B | 25 % | 38 % (28–46) | 39 % (32–45) | 37 / 23 % | 26 % | 0.24 (0.24) |

Reading: **more calls do not help.** C equals B within a point or two at 2.2 × the calls;
boundary F1 is unchanged (2B at chance). The gain comes from *where* the calls land (steady
views after movement), not from how many. **Consequence for hardware (H1–H3):** K2 needs
about 0.25 VLM calls/s, i.e. one 4B-class call every 4 s plus the per-frame gate; the latency
budget per call is ~4 s minus the gate, not the 1 s that arm C would need.

**E06 conclusion:** schedule VLM calls on gate forwards, capped at 0.25/s (arm B).

## E08 — Does K2 understand what is happening? (2026-11-11 → 12; results 1–2 and runs 3–4 done)

**Question.** Scored the way Notes/15 defines K2: can K2's memory alone say what is happening,
when things happened, in what order, whether something happened, and whether an annotated
mistake is visible?

**Method** (`src/k2_bench/understanding.py`, `k2 understand`).
- Questions generated once from CaptainCook4D gold with seed 0 and frozen in
  `results/understanding/questions_dev.jsonl` (618 on dev): `now` 161 (what is happening at
  the midpoint of a step ≥ 8 s; judged 0 / 1 / 2), `when` 111 (start of a unique step;
  correct within 10 s), `order` 112 (two steps ≥ 20 s apart; chance 50 %), `presence` 140
  (70 real steps / 70 decoys from other egg videos), `error` 94 (47 annotated visual errors —
  technique, preparation, temperature, timing, measurement — / 47 same-category decoys from
  other videos). Decoys that near-duplicate a real step or error (content-word Jaccard ≥ 0.6)
  are excluded.
- Reader: `deepseek/deepseek-v4-pro` (not a candidate family), temperature 0, reasoning
  medium; sees only K2's memory as a time-stamped FOOD / ACTION log, never video, gold or K1.
  The same model judges `now` answers against the gold description (no log shown).
- Understanding = mean of now, when ±10 s, order, presence (balanced), error (balanced).
- Human view: `results/runs/{run}/understanding/` — per video: grid video, timeline of gold
  steps / errors / each model's memory, a panel showing every model's memory at the current
  moment, every question with every model's answer, and a ranking form (JSON download for
  `data/review/`).
- Models with no words (colour floor, encoders) are not scored here.

**Changes made on dev before the full run (recorded, not hidden).** (1) The first question
set had decoys that near-duplicated real steps ("Crack one egg in a bowl" vs "… the bowl"):
similarity guard added and the set regenerated; no answers had been scored. (2) The reader
answered "unknown" to yes/no questions whenever the log had no mention; since K2's memory is
meant to be complete, the prompt now says to answer "no" when the log shows no sign (seen on
one video, 16_40, for one model). (3) DeepSeek V4 Pro returned empty replies without room to
reason: reasoning set to medium, 24k tokens.

**Result 1 — arm "E04 setting" (`devall01`, 2026-11-12).** 12 VLMs, PIC gate, VLM on a 4 s
clock (as in E04). Full table: `results/runs/devall01/understanding.md`; per-video pages:
`results/runs/devall01/understanding/index.html`. CI = 95 % bootstrap over the 14 videos.

| Model | Understanding (CI) | Now | When ±10 s | Order | Presence recall / false yes | Error recall / false yes | Unknown | Order when answered | When ±10 s when answered |
|---|---|---|---|---|---|---|---|---|---|
| Gemini 3 Flash (API ceiling) | **41 %** (31–50) | 27 % | 13 % | 56 % | 41 / 23 % | 17 / 13 % | 25 % | 86 % (65 % answered) | 29 % |
| Qwen3-VL 8B | **40 %** (34–46) | 32 % | 13 % | 41 % | 26 / 4 % | 6 / 0 % | 21 % | 84 % (49 %) | 35 % |
| Qwen3.5 4B, MLX 4-bit (Mac) | **37 %** (28–44) | 33 % | 10 % | 39 % | 29 / 13 % | 2 / 13 % | 28 % | 80 % (49 %) | 35 % |
| Gemini 3.1 Pro (API ceiling) | **36 %** (24–47) | 24 % | 16 % | 47 % | 33 / 27 % | 4 / 28 % | 34 % | 87 % (54 %) | 41 % |
| Gemma 4 26B | **36 %** (26–45) | 22 % | 10 % | 43 % | 33 / 17 % | 4 / 15 % | 30 % | 84 % (51 %) | 31 % |
| Qwen3.5 9B | 33 % (25–41) | 31 % | 6 % | 29 % | 27 / 16 % | 4 / 15 % | 30 % | 86 % (33 %) | 21 % |
| Qwen3.6 27B | 30 % (18–42) | 22 % | 11 % | 36 % | 27 / 33 % | 9 / 38 % | 44 % | 93 % (38 %) | 35 % |
| Molmo2 8B, MLX | 29 % (22–35) | 24 % | 2 % | 19 % | 20 / 10 % | 2 / 13 % | 33 % | 75 % (25 %) | 9 % |
| Gemma 4 E2B, MLX | 28 % (23–33) | 20 % | 5 % | 18 % | 11 / 16 % | 4 / 0 % | 36 % | 87 % (21 %) | 25 % |
| Gemma 4 31B | 28 % (18–38) | 24 % | 5 % | 24 % | 29 / 26 % | 2 / 34 % | 42 % | 87 % (28 %) | 23 % |
| Gemma 4 E4B, MLX | 27 % (19–34) | 29 % | 7 % | 13 % | 13 / 17 % | 2 / 26 % | 40 % | 94 % (14 %) | 44 % |
| Qwen3.5 2B, MLX | 25 % (14–36) | 20 % | 4 % | 31 % | 27 / 40 % | 2 / 51 % | 51 % | 85 % (37 %) | 17 % |

Reading (dev only; the top five CIs overlap, so no single winner):
1. **Coverage, not correctness, separates models.** When K2's record contains both steps, the
   order is right 75–94 % of the time for every model; the order score is low because 35–86 %
   of order questions find one of the two steps missing. Presence recall is 11–41 %: most
   steps never reach the memory in a recognisable form. Same finding as ProactEgoMem [T7]:
   detection is the bottleneck.
2. **Timing is coarse even when present.** When answered, start times are within 10 s only
   9–44 % of the time (median error 17–41 s). The 4 s clock plus text-change segmentation
   blurs the start; E06 (VLM on gate events) targets this.
3. **API "ceilings" are not ceilings here.** Gemini 3.1 Pro (36 %) does not beat Gemini Flash
   (41 %) or the local Qwen3.5 4B (37 %). The record format and when it is written limit K2,
   not the describer's strength. A 4-bit 4B model on a 16 GB Mac is in the top group.
4. **Error events are at chance.** Error recall 2–17 %; several models say yes to decoy errors
   (false yes up to 51 %). Many annotated errors are quantities ("3 tbsp instead of 2") that a
   12-word visual log cannot hold. Consistent with [T28] (egocentric assistants near random on
   CaptainCook4D error detection). Per-category breakdown still to do (TODO); the error layer
   stays pre-registered as is.
5. **"Unknown" tracks quality.** The weakest models abstain most (40–51 %): their logs are
   sparse or vague. Over-confident false yes rises in the same models (Qwen3.6 27B, Qwen3.5 2B,
   Gemma 4 31B), so their presence/error balanced scores fall to or below 50 %.

Implication for the K2 design: rank later variants by coverage (presence recall, answered
rates) as well as by the overall score; the levers are *when* records are written (E06) and
*what* each record lists (E08 variants, entities), not a bigger model.

**Result 2 — record format: default vs entities (`dev08d`, `dev08e`, 2026-11-12).** Qwen3.5 9B
and Qwen3.6 27B (OpenRouter), E03b gate (depth + settle + one 3 s heartbeat), VLM at gate
events capped at 0.25 calls/s (2 759 calls per model vs 3 501 on the 4 s clock). Only the
prompt differs: `default` = FOOD / ACTION lines; `entities` = up to 4 "item: its state" in
the model's own words, plus ACTION. Reports: `results/runs/dev08{d,e}/understanding.md`.

| Run | Model | Understanding (CI) | Now | When ±10 s (median err.) | Order when answered | Presence recall / false yes | Error recall / false yes | Unknown |
|---|---|---|---|---|---|---|---|---|
| devall01 (clock, PIC gate) | Qwen3.5 9B | 33 % (25–41) | 31 % | 6 % (25 s) | 86 % | 27 / 16 % | 4 / 15 % | 30 % |
| dev08d default | Qwen3.5 9B | 38 % (28–46) | 31 % | 10 % (24 s) | 96 % | 20 / 19 % | 11 / 6 % | 29 % |
| dev08e entities | Qwen3.5 9B | **39 %** (35–43) | 34 % | 5 % (38 s) | 89 % | 33 / 11 % | 2 / 2 % | 21 % |
| devall01 (clock, PIC gate) | Qwen3.6 27B | 30 % (18–42) | 22 % | 11 % (23 s) | 93 % | 27 / 33 % | 9 / 38 % | 44 % |
| dev08d default | Qwen3.6 27B | 32 % (21–42) | 23 % | 5 % (29 s) | 86 % | 34 / 27 % | 11 / 28 % | 37 % |
| dev08e entities | Qwen3.6 27B | **38 %** (35–41) | 35 % | 5 % (30 s) | 91 % | 37 / 7 % | 2 / 4 % | 23 % |

Reading (two models, dev; differences inside the CIs except where noted):
1. **Entities improve "what".** Now +3 / +12 points, presence balanced 51→61 % and 54→65 %,
   presence false yes falls to 7–11 %, "unknown" falls to 21–23 %. Listing the things in use
   gives the reader concrete nouns to match and fewer vague lines to over-read. Variance across
   videos also drops (CI widths 8 and 6 points vs 18–21).
2. **Entities hurt "when".** When ±10 s 5 % for both, median error up to 30–38 s. Segment counts
   are similar (items 397–444 vs food 384–574), so it is not fewer records. Hypothesis (not
   tested): items stay listed long before and after they are acted on ("egg: in bowl"), so the
   reader dates a step from the first mention of its object rather than the action. Next: read
   start times from the ACTION track only, or mark which item changed.
   Measured: memory segments are long in both formats (median 15–20 s, mean 21–37 s; one
   segment merges up to ~10 VLM calls), so the log cannot date anything finer than its
   segment start. This caps `when ±10 s` for every run so far, not only `entities`.
3. **Errors go to zero recall with entities** (2 %), but false yes also nearly vanishes: the
   reader no longer guesses. Errors stay outside what K2 can see (E08 result 1, item 4).
4. **Gate events at 0.25 calls/s are not worse than the 4 s clock** with 21 % fewer calls
   (devall01 → dev08d: 33→38 %, 30→32 %). Confounded with the gate change; E06 is the clean test.

*Withdrawn 2026-11-12 after run 3 (`dev08f`): entities hurts the 4B model.* Decision proposal (for the author): adopt the `entities` format as K2's default record and fix
the timing with an explicit change marker per item (one SES transition per item change), to be
tested as `entities` v2. No K1 vocabulary is involved.

**Error layer by category (all scored runs pooled: devall01, dev06b/c, dev08d/e; 2026-11-12).**
Real errors per category on dev: preparation 21, technique 11, measurement 11, temperature 2,
timing 2 (n below = model × question answers).

| Category | Recall (real error said "yes") | Decoy said "yes" |
|---|---|---|
| Technique (e.g. "slice onion instead of chop") | 10 % (n = 197) | 3 % |
| Preparation (e.g. "cherry tomato instead of a tomato") | 9 % (n = 364) | 1 % |
| Timing (e.g. "didn't cook the tomatoes until they soften") | 6 % (n = 33) | 12 % |
| Measurement (e.g. "3 tbsp oil instead of 2") | 2 % (n = 211) | 0 % |
| Temperature (e.g. "low heat instead of medium") | 0 % (n = 36) | 3 % |

Reading: the hits are all errors that K2 *records as a plain fact* — the log says "slicing
onion" or "cherry tomato", and the reader matches it to the error text. Quantities and heat
settings are almost never in the log. So K2 can supply the evidence for an error only when it
writes the concrete object, action, count or setting; deciding that it *is* an error needs
the recipe (K1) and belongs to Fusion. Implication for the K2 record: write counts ("third
clove"), amounts when visible, and the heat dial when seen — facts, not judgements.

**Run 3 — combined best so far (`dev08f`, 2026-11-12, done): does not combine.** Qwen3.5 4B
MLX 4-bit, E03b gate, calls on gate forwards ≤ 0.25/s (E06 arm B), `entities` prompt.

| Qwen3.5 4B MLX | Understanding (CI) | Now | When ±10 s | Order when answered (answered) | Presence recall / false yes | Error recall / false yes | Unknown | Boundary F1 ±5 s (chance) |
|---|---|---|---|---|---|---|---|---|
| `dev06b` default | **44 %** (37–50) | 33 % | 14 % | 87 % (67 %) | 41 / 19 % | 9 / 2 % | 19 % | 0.28 (0.24) |
| `dev08f` entities | 35 % (30–41) | 28 % | 5 % | 79 % (38 %) | 30 / 7 % | 9 / 4 % | 25 % | 0.27 (0.22) |

Reading: on the 4B model the `entities` format **loses 9 points**: fewer steps recorded
(presence recall 41 → 30 %, order answerable 67 → 38 %) and the same timing loss as on the
larger models (when ±10 s 14 → 5 %). The precision gain holds (false yes 19 → 7 %). Format
failures are small (8 % of calls with an empty ACTION, 18 % echo the literal "item:") and do
not explain the loss; the outputs show vaguer items ("food: in bowl", "utensil: in holder"):
with 96 tokens the 4B model spends its words listing generic objects instead of saying what
is done to which food. **The record format must be chosen per model**; for the 4B model the
default FOOD / ACTION format stays. The result-2 proposal to adopt `entities` as K2's
default is **withdrawn**.

**Run 4 — is segmentation the timing bottleneck? (`dev06bcalls`, 2026-11-12, done).** A K2
memory segment keeps only the text of its *first* observation (`memory._segments`), so later
observations inside a 15–20 s segment never reach the reader. Reader-log variant `calls`
(`K2_READER_LOG=calls`, `understanding.calls_text`): the reader sees every observation with
its own time range (consecutive repeats dropped), same prompt and format. Same VLM outputs as
`dev06b`, no new VLM calls; answers cached as `{video}.understanding.calls.json`. Log ~4 ×
longer (16_10: 386 vs 92 lines).

| Model (dev06b outputs) | Log | Understanding (CI) | Now | When ±10 s / ±30 s | Median error | Order | Presence recall / false yes | Error recall / false yes | Unknown |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5 4B | segments | **44 %** (37–50) | 33 % | 14 / 23 % | 29 s | 58 % | 41 / 19 % | 9 / 2 % | 19 % |
| Qwen3.5 4B | calls | 42 % (29–53) | 26 % | 18 / 32 % | **13 s** | 57 % | 43 / 31 % | 21 / 19 % | 29 % |
| Qwen3.5 2B | segments | 38 % (28–46) | 30 % | 14 / 25 % | 19 s | 45 % | 29 / 21 % | 11 / 15 % | 29 % |
| Qwen3.5 2B | calls | 41 % (28–52) | 30 % | 14 / 32 % | 17 s | **62 %** | 44 / 34 % | 15 / 32 % | 31 % |

Reading: **segmentation is part of the timing problem, but the raw log is not the fix.**
- Timing improves: median start error 29 → 13 s for the 4B, ±30 s 23–25 → 32 % for both;
  order for the 2B 45 → 62 %. Information that segmentation threw away is real.
- But the longer log makes the reader say "yes" more easily: presence false yes 19–21 → 31–34 %,
  error false yes up to 32 %, and the 4B's `now` drops 33 → 26 % (more, noisier lines near
  each moment). Overall score unchanged within the CIs, and the CIs widen.
- Implication for K2's memory: keep **each observation's time** (or the times at which the
  wording changed) inside a segment, but not every repeated description; i.e. the segment
  should carry its evidence times, and new text only when something actually changed (D4).
  The reader prompt is not changed (pre-registered).

## E13–E17 — Fixing detection and timing (2026-11-12, running, pre-registered)

**Why.** E04–E08 locate K2's losses *after* the gate (E06: with no call cap, 87 % of step
starts get a VLM call within 1 s, yet understanding does not rise). Five measured problems:

| # | Problem | Evidence |
|---|---|---|
| P1 | A segment starts only when the *wording* changes; real changes in similar words are merged, rewording looks like change | Boundary F1 0.24–0.30 vs chance 0.22–0.24 (E04, E06) |
| P2 | A segment keeps only its first text; start times are coarse | Segments 15–20 s median; when ±10 s 5–14 %; `calls` log halves median error but adds noise (E08 run 4) |
| P3 | Coverage: most steps never reach the memory recognisably | Presence recall 11–44 % (E08) |
| P4 | The call cap takes the first forwarded frame after 4 s, whatever the reason | 43 % of arm-B calls land on heartbeat frames; moments inside the wait are skipped (E06) |
| P5 | Amounts, counts, heat settings are not written, so most errors leave no evidence | Error recall: measurement 2 %, temperature 0 % (E08 by category) |

**Fixed for every arm** (so results are comparable with `dev06b`, the best so far, 44 %):
dev split, 4 fps, gate E03b (depth + settle + one 3 s heartbeat), Qwen3.5 4B MLX 4-bit on the
Mac (one GPU job at a time), reader/judge and the 618 frozen questions of E08, reader log
`segments` unless stated. Test split untouched.

**Primary metrics** (decided before running): understanding (CI), when ±10 s, median start
error, streaming onset recall (answer within −5 / +10 s of the true start, EgoSDQES [T38]),
presence recall and false yes. Diagnostics: boundary F1 vs chance, calls per minute, share of
calls on gate event frames. A change counts as an improvement only if the understanding CI
does not overlap `dev06b`'s *or* timing improves (when ±10 s, median error, onset recall) with
understanding and presence false yes not worse by more than 3 points.

| Exp | Fixes | Change (one at a time) | Literature | Run |
|---|---|---|---|---|
| **E13** | P4 | **Event-priority schedule.** Same 0.25 calls/s cap, but after the cooldown only a gate *event* frame is called; a heartbeat frame is called only if nothing was called for 8 s | ColorTrigger [T37] (trigger + credit budget); A1 two speeds | `dev13`: default prompt. Compare `dev06b` |
| **E14** | P1, P2 | **Change-aware observer.** The VLM sees its previous note and answers `Changed: yes/no`, then FOOD / ACTION. K2 starts a segment on `yes` (no wording threshold) and dates it with K2's own clock; the VLM never writes times | Streaming dense captioning [T33] (previous captions as context); time-output study [T36] (small models are good at discrete answers, bad at writing times); OSCaR [T24] | `dev14`: E13 schedule. Compare `dev13` |
| **E14c** | P1 + cap | E14 without the cap: is the cap a blocker once the memory is change-aware? | E06 arm C | `dev14c`: every gate forward. Compare `dev14` |
| **E15** | P1 | **Vision boundaries, no VLM.** Offline on stored image embeddings: windowed similarity with local minima (StreamForest) and prediction-error with an adaptive threshold (On-GEBD). Scored by boundary F1 vs chance, against E04's encoder rule and the VLM text rule | StreamForest [T39], On-GEBD [T29], VidParse [T30] (DINOv2 self-similarity) | Script on `devmac02` CLIP / SigLIP / DINOv2 embeddings; no new compute |
| **E16** | P2 | **Onset refinement.** At each change (E14), ask the VLM about the buffered frame halfway back to the previous call ("has this already started?"), once or twice (binary search), and move the start | TimeRefine [T35]; hierarchical event memory [T34] | After E14; ≤ 2 extra calls per change |
| **E17** | P5 | **Facts prompt.** FOOD / ACTION plus counts, amounts and the heat dial *when visible* ("third egg", "dial at 4"), still no judgements | Error breakdown (E08); K2 records facts, Fusion judges | After E14, on the winning observer |
| **E18** | P3 | **Keyframe memory + retrieval at question time** (Astra-style recall, made affordable). K2 keeps the gated keyframes and their embeddings beside the text log; for each question the few relevant frames are fetched (SigLIP 2 text-image similarity, or the log's time window) and a local VLM answers from frames + log | Project Astra [T42], Gemini 1.5 long-context video recall [T43], Live API limits [T44]; `Notes/17` D10 | After E14; answerer Qwen3.5 4B (local) |
| **E15e** | P1 | **Better light models for the boundary signal**: V-JEPA 2.1 (trained to predict what comes next: its prediction error is the "surprise") and C-RADIOv4 (one backbone for gate, boundaries, retrieval) vs CLIP / SigLIP 2 / DINOv2 under E15's rule | `Notes/17` D11 (unverified candidates) | Needs new embeddings on dev frames: after the Mac runs, or on the 5090 |

Also added before these runs: a **gate chance level** (gate event frames shifted at random
within each video, 200 shifts), so E03's recall is read against what its forwarding rate gives
by itself.

Order: gate chance + E15 (offline, free) → E13 → E14 → E14c → E16 → E17. Each MLX run of the
4B on dev takes about 1–2.5 h; each understanding score about $0.50 (budget 2026-11-12:
$23.80 left).

**Gate chance level (done 2026-11-12, `scripts/gate_chance.py`).** E03b gate event frames
(heartbeat excluded), shifted circularly at random within each video (200 shifts), 233 dev
step starts:

| Window | Gate event recall | Chance (same frames, shifted) | Margin |
|---|---|---|---|
| ±0.5 s | 45 % | 35 % | +10 |
| ±1 s | 79 % | 58 % | +21 |
| ±2 s | 93 % | 79 % | +14 |
| ±5 s | 99 % | 95 % | +4 |

Reading: the gate's skill is at ±1–2 s (+14 to +21 points over its own forwarding rate); at
±5 s nearly any frame stream at ~0.4 frames/s would "catch" a step start. E03's ±5 s figure
(99 %) says the right frame was *available*, not that the gate found it. Report gate recall
with this chance level from now on.

**E14 prompt, set on one smoke clip before the runs (recorded, not hidden).** `smoke14`:
16_10, first 90 s, Qwen3.5 4B MLX, `--schedule events`. (1) With `Changed:` as the first line
the 4B copied the two-line format of its previous note and dropped the flag in 4 / 10 answers:
moved to the last line, "exactly three lines, in this order", previous note on one line.
(2) Then 0 / 16 missing, but "yes" whenever the wording changed (12 / 16), i.e. no information
beyond a text change: the question now says yes only for a new activity, a different food or
object, or a visible change in the food, and no for "continuing … even if you describe it
differently". (3) Final: 8 / 16 yes; rewordings ("holding the refrigerator door open",
variants of "cutting") answered no; the boundary after the chilli step lands at 84 s vs gold
76 s (the call gap). Runs `dev13`, `dev14`, `dev14c` started 2026-11-12
(`scripts/run_e13_e14.sh`).

**E15 result — vision boundaries without a VLM (done 2026-11-12).** `scripts/e15_vision_boundaries.py`
on `devmac02` embeddings (CLIP at ~4 fps; SigLIP 2 and DINOv2 only on depth + settle gate
frames, E04 incident); full table `results/e15_vision_boundaries.md`. Best per encoder, F1 vs
chance (own boundaries shifted at random):

| Encoder | Rule | Boundaries / min | F1 ±2 s (chance) | F1 ±5 s (chance) | Margin ±5 s |
|---|---|---|---|---|---|
| CLIP ViT-L/14 | E04 rule | 2.3 | 0.16 (0.09) | 0.30 (0.21) | +0.09 |
| CLIP ViT-L/14 | prediction error, w = 2 s, z = 3 | 2.4 | 0.20 (0.09) | 0.37 (0.21) | **+0.16** |
| SigLIP 2 So400m | E04 rule | 2.0 | 0.15 (0.09) | 0.30 (0.21) | +0.09 |
| SigLIP 2 So400m | prediction error, w = 2 s, z = 3 | 2.3 | 0.21 (0.09) | 0.39 (0.21) | **+0.18** |
| DINOv2 ViT-L/14 | E04 rule | 2.1 | 0.06 (0.09) | 0.17 (0.21) | −0.04 |
| DINOv2 ViT-L/14 | prediction error, w = 2 s, z = 3 | 2.4 | 0.20 (0.09) | 0.36 (0.21) | **+0.15** |
| *VLM text rule (best, E04/E06)* | *wording change* | *4.4* | – | *0.30 (0.24)* | *+0.06* |

Reading:
1. **The On-GEBD-style rule (prediction error against the past 2–4 s, z-score against the past
   60 s) doubles the margin over chance** of E04's rule (+0.15 to +0.18 vs +0.09) and is about
   3 × the VLM's wording rule (+0.06), with fewer boundaries per minute (1.8–2.4 vs 4.4).
2. **Robust, not a lucky setting:** all eight prediction-error settings give +0.13 to +0.18 for
   every encoder; the similarity-minimum rule (StreamForest-style) gives +0.07 to +0.12.
3. **DINOv2 was not a bad encoder, the rule was:** −0.04 → +0.15 with the new rule.
4. It works on the gate's forwarded frames (SigLIP 2, DINOv2 were embedded only there), so the
   light model can run on gated frames only.
5. Caveat: grid chosen and scored on dev (optimistic); the margin holds over the whole grid.

**Consequence for K2's design:** the light model should decide *when* (boundaries from
embedding prediction error), the VLM *what* (description at and after each boundary): the
two-speed split of StreamMind / ColorTrigger. Next, **E15b** (free except the reader): rebuild
`dev06b`'s Qwen3.5 4B memory with segments cut at CLIP prediction-error boundaries (w = 2 s,
z = 3, chosen before scoring understanding) and score understanding, against `dev06b` (44 %).

**E15b result — memory cut only at vision boundaries: worse (2026-11-12).** `dev15b`
(`scripts/e15b_build.py`): dev06b's Qwen3.5 4B notes, segments cut at CLIP prediction-error
boundaries (w = 2 s, z = 3), text = first note at or after each cut.

| Qwen3.5 4B notes | Boundary F1 ±5 s (chance) | Understanding (CI) | Now | When ±10 s (median) | Order | Presence recall / false yes | Unknown |
|---|---|---|---|---|---|---|---|
| `dev06b` (text decides) | 0.28 (0.24) | **44 %** (37–50) | 33 % | 14 % (29 s) | 58 % | 41 / 19 % | 19 % |
| `dev15b` (vision decides) | **0.37 (0.21)** | 33 % (26–41) | 16 % | 9 % (43 s) | 32 % | 29 / 7 % | 29 % |

Reading: **better boundaries, worse understanding.** The cuts are closer to the true step
starts, but (1) 20 % fewer segments (1 040 vs 1 309) and every note between two cuts is
dropped, (2) the note kept is the first one after a vision change, which tends to be taken
mid-movement ("reaching for…") rather than on the settled view the text rule keeps. So
boundary F1 is **not** a proxy for understanding (as Notes/15 argued), and the light model
cannot replace the VLM's change detection; at most it can date it. Follow-ups, rules fixed
before scoring: **E15c** keep dev06b's segments, move each start back to a vision boundary
within 4 s (one call gap; 243 of 1 281 starts move; boundary F1 0.28, unchanged); **E15d**
cut at the union of text changes and vision boundaries (F1 ±5 s 0.31 vs chance 0.25,
5.6 boundaries / min).

| Qwen3.5 4B notes | Understanding (CI) | Now | When ±10 s (median) | Onset −5/+10 s | Order | Presence recall / false yes | Unknown |
|---|---|---|---|---|---|---|---|
| `dev06b` text decides | **44 %** (37–50) | 33 % | 14 % (29 s) | – | 58 % | 41 / 19 % | 19 % |
| `dev15b` vision decides | 33 % (26–41) | 16 % | 9 % (43 s) | 8 % | 32 % | 29 / 7 % | 29 % |
| `dev15c` text decides, vision dates | 37 % (27–46) | 29 % | 12 % (30 s) | 10 % | 54 % | 31 / 23 % | 28 % |
| `dev15d` union of cuts | 41 % (31–49) | 29 % | 11 % (31 s) | 10 % | 54 % | 37 / 19 % | 25 % |

Reading: no variant beats `dev06b`; snapping starts to vision boundaries does not improve
timing (median 29 → 30 s). **But `dev15c` has the same segments and texts as `dev06b`
(only 19 % of starts moved by ≤ 4 s) and still scores 7 points lower**, which is too large
for that change: the reader itself may not be repeatable (DeepSeek V4 Pro with reasoning,
temperature 0 does not guarantee identical answers). **Test-retest `dev06r`** (exact copy of
dev06b's memory, re-scored) running before any of these differences is interpreted.

**Reader test-retest (`dev06r`, 2026-11-12): the reader is not repeatable.** Identical memory
(same log, byte for byte), same reader, prompt and settings, scored twice:

| | Understanding (CI) | Now | When ±10 s | Order | Presence (bal.) | Error (bal.) | Unknown |
|---|---|---|---|---|---|---|---|
| `dev06b` | 44 % (37–50) | 33 % | 14 % | 58 % | 61 % | 53 % | 19 % |
| `dev06r` (same memory) | 42 % (36–47) | 36 % | 12 % | 46 % | 67 % | 48 % | 19 % |
| Same score per question | | 80 % | 89 % | **71 %** | 87 % | 93 % | |

Reading:
1. The overall score moved 2 points with nothing changed; the components move much more
   (order −12, presence +6, error −5). Order questions are the least stable (29 % of them
   flip).
2. **Interpretation rule from now on** (also applied to past results): differences in
   understanding below ~5 points, and in single components below ~12 points, are not read as
   real from one reader pass. Past results re-read: E06 arm B vs C (44 vs 42 %) = **equal**;
   E15d (41 %) = **equal** to dev06b; E15c (37 %) and the order drops in E15 are uncertain;
   still clear: entities on the 4B (35 %), E15b (33 %), clock vs gate in E06 (37 vs 44 %, and
   2B 25 vs 38 %), the E08 model ranking's ends.
3. Fix for decisions: score the runs that decide a design choice with **3 reader passes and
   average** (≈ $1.50 per model-run instead of $0.50), and report the spread between passes
   next to the video-resampled CI.

**3-pass baseline (`dev06b` Qwen3.5 4B, 2026-11-12):** understanding **42 %** (CI 37–50 %),
passes **44 / 42 / 39 %**: a 5-point spread from the reader alone. Averages: now 33 %, when
±10 s 13 % (median 26 s), onset −5/+10 s 12 %, order 53 %, presence recall / false yes
39 / 15 %, unknown 20 %. Saved as `results/runs/dev06b/understanding_4b_3pass.{json,md}`
(the run's main report keeps all three models, pass 1). **This 42 % is the reference for
E13–E18**, each scored with 3 passes.

**E13 / E14 / E14c runs done (2026-11-12 15:13); one reader pass each, 3-pass scoring
queued.** Qwen3.5 4B MLX, dev, 4 fps, E03b gate. Calls and boundaries from `k2 eval`, the
share of calls on gate event frames from the gate files.

| | `dev06b` (cap) | `dev13` (events) | `dev14` (events + change) | `dev14c` (change, no cap) |
|---|---|---|---|---|
| Calls / min | 11.6 | 10.1 | 10.1 | 19.9 |
| Calls on gate event frames | 57 % | **88 %** | 88 % | 96 % |
| Boundary F1 ±5 s (chance) | 0.28 (0.24) | 0.31 (0.24) | 0.32 (0.23) | **0.36** (0.23) |
| Boundary recall ±2 s | 38 % | 42 % | 37 % | **56 %** |
| Understanding, pass 1 (CI) | 44 % (3-pass 42 %) | 38 % (30–45) | 41 % (35–46) | 39 % (32–47) |
| When ±10 s / median error | 13 % / 26 s (3-pass) | 8 % / 32 s | 12 % / 27 s | 12 % / 27 s |
| Onset −5/+10 s | 12 % | 6 % | 12 % | 12 % |
| Presence recall / false yes | 39 / 15 % | 33 / 11 % | 39 / 6 % | 37 / 11 % |
| Error recall | 5 % | 2 % | 9 % | 9 % |

Provisional reading (pass 1 only, so the interpretation rule applies): (1) E13 does what it
was built for, with 88 % of calls on event frames instead of 57 %, at the same budget, but
the memory does not get better from it. (2) E14's change flag gives the cleanest boundaries
so far from a VLM run, and the fewest false yes (6 %). (3) Taking the cap off (E14c) doubles
the calls and gives the best boundaries (F1 0.36, close to E15's vision rule 0.37–0.39),
with no gain in understanding. None of the three differs from the 42 % baseline by more than
the reader's own spread; decision waits for the 3-pass averages.

**E13 / E14 / E14c, 3 reader passes (2026-11-12, done). None beats the baseline.**

| | `dev06b` (reference) | `dev13` events | `dev14` events + change | `dev14c` change, no cap |
|---|---|---|---|---|
| Understanding (CI), passes | **42 %** (37–50), 44/42/39 | 36 % (30–45), 38/29/42 | 39 % (35–46), 41/35/41 | 39 % (32–47), 39/33/43 |
| Now | 33 % | 30 % | 25 % | 27 % |
| When ±10 s / median error | 13 % / 26 s | 8 % / 31 s | 11 % / **22 s** | 13 % / 26 s |
| Onset −5/+10 s | 12 % | 8 % | 11 % | 13 % |
| Order | 53 % | 43 % | 44 % | 46 % |
| Presence recall / false yes | 39 / 15 % | 29 / 16 % | 34 / **11 %** | 38 / 16 % |
| Error events (bal.) / recall | 48 % / 5 % | 45 % / 3 % | 54 % / 9 % | 48 % / 9 % |
| Boundary F1 ±5 s (chance) | 0.28 (0.24) | 0.31 (0.24) | 0.32 (0.23) | 0.36 (0.23) |

Decision under the pre-registered rule: **no improvement**. No CI clears `dev06b`'s; timing
does not improve on all three counts in any arm (E14's median error 22 s vs 26 s is the only
gain, while when ±10 s and onset are equal). E13 is if anything worse: it calls the right frames
(88 % on events vs 57 %) and loses `now` / order / presence a little, probably because the
heartbeat frames it drops were giving steady coverage of long steps. Reading:
1. **Which frames are called is not what limits K2's memory.** Three ways of placing the
   calls better (E06 arm C, E13, E14c) and one way of cutting segments better (E14) all
   improve boundary F1 and leave understanding where it was.
2. **E14's change flag is worth keeping as a diagnostic, not a default**: fewer false
   "present" answers and a lower median error, at no cost, but within noise.
3. What remains open is what the memory *says* (E17, facts) and whether looking again at
   kept frames when asked helps (E18).
Defaults stay: `cap` schedule, default observer.

**E15e run 1 and E18s run 1: invalid, fixed, re-queued (2026-11-12).**
- E15e embedded only the gate's forwarded frames (≈ 1 every 2.2 s, irregular). E15's rule needs
  a steady stream: on those frames CLIP / SigLIP 2 / DINOv2 reach a margin of only +0.09 to
  +0.10, against +0.16 to +0.18 for the same encoders on a uniform 1 fps stream (checked
  offline on `devmac02`, 4 fps → 1 fps: CLIP 0.32 (chance 0.16), SigLIP 2 0.34 (0.17),
  DINOv2 0.33 (0.17)). **Design consequence: the light model must run on a steady low-rate
  stream, not only on gate frames.** Run 2 (`--uniform`) embeds every encoder at 1 fps.
- The four new loaders failed: C-RADIOv4 needs a size that is a multiple of its step (910 →
  912, now snapped); EUPE ships `.pt`, not `.pth`; the V-JEPA 2 hub code points its
  checkpoint URL at `localhost:8300` (upstream bug, 2026-11), so the official file
  (`dl.fbaipublicfiles.com/vjepa2/`, 5.1 GB) is fetched first.
- E18s crashed in retrieval (SigLIP 2 text side: questions longer than 64 tokens; now
  truncated) before writing any look lines; the queue then scored `dev18s` anyway, which made
  it a fourth reading of `dev06b` (44 %, passes 46/44/43; kept as extra test-retest data in
  `data/runs/invalid/`). E19 lost the same three loaders.
- Re-run queued in `scripts/queue_fixes_e15e_e18.sh` after E18g.

**E15e run 2 result (1 fps, 2026-11-12/13).** V-JEPA 2.1 ViT-L (4-frame clips): F1 0.32 (chance 0.17),
+0.15, 371 ms — a video model trained to predict is *not* better than image encoders here. F1 ±5 s (chance), Mac MPS ms
per frame: CLIP 0.32 (0.16) 141 ms; SigLIP 2 0.34 (0.17) 240 ms; DINOv2-L 0.33 (0.17) 86 ms; EUPE
ViT-S 0.31 (0.17) 12 ms; **EUPE ViT-B 0.35 (0.18) 28 ms**; C-RADIOv4 0.36 (0.18) 762 ms. Margins
+0.14 to +0.18. Pre-registered rule (smallest within 0.02 of the best margin): **EUPE ViT-B**
(+0.17 vs +0.18, 86M, 27× faster than C-RADIOv4). CLIP / SigLIP / DINOv2 reuse `devmac02`
embeddings subsampled to 1 fps.

**E19 result (CPU, 2026-11-13; `results/e19_cpu_cost.md`).** Median ms per frame on the Mac CPU (4 threads,
phone-class stand-in): DINOv2-small (today's gate) 17, EUPE ViT-S 19, **EUPE ViT-B 51**, CLIP ViT-L 159,
C-RADIOv4 1492. At 1 frame / s the chosen light model uses ~5 % of one CPU second: the gate and the
boundary signal could run on the phone or glasses and send only key frames (H4 supported, to
confirm on a real device).

## E15e, E18, E19 — Light-model bake-off, look-again memory, on-device cost (2026-11-12, planned, pre-registered)

**Why.** From the author's resources library (`Notes/17` D11), checked 2026-11-12: four
candidates exist with public weights. E15 showed the light model decides *when* well; E08 showed
coverage (P3) is K2's largest loss; Astra (D10) recalls by looking at kept frames again.

| Candidate | Checked | Weights, licence | Role tested |
|---|---|---|---|
| V-JEPA 2.1 ViT-L/16 (Meta FAIR, arXiv:2603.14482) | paper, README | `torch.hub facebookresearch/vjepa2: vjepa2_1_vit_large_384` (300M, distilled from ViT-G); weight licence not stated (code MIT) | boundaries from a *video* model trained to predict |
| C-RADIOv4-SO400M (NVIDIA, arXiv:2601.17237) | model card | `nvidia/C-RADIOv4-SO400M`, NVIDIA Open Model License (commercial OK) | one backbone for boundaries (and later gate, retrieval) |
| EUPE ViT-S/16, ViT-B/16 (Meta, arXiv:2603.22387) | model card | `facebook/eupe` + repo, FAIR non-commercial research licence | edge-sized light model (20M / 86M) |
| EmbeddingGemma 2 (Google DeepMind, 2026-10) | model card | `google/embeddinggemma-2`, Apache 2.0, 740M (440M text + image) | text-to-frame retrieval (E18) |

Licences matter only beyond the thesis (non-commercial weights are fine for research).

**E15e — which light model marks *when* best, at what cost?** Same rule and scoring as E15
(prediction error w = 2 s, z = 3; F1 ±2 / ±5 s vs shifted chance), fixed before running. All
encoders re-embedded on the **same frames: the E03b gate's forwarded frames** (`dev06b/gate`,
~13 % of 4 fps), so cost is per forwarded frame. Encoders: CLIP ViT-L/14, SigLIP 2 So400m,
DINOv2 ViT-L/14 (E15 references, re-embedded on these frames), C-RADIOv4-SO400M, EUPE ViT-S
and ViT-B, V-JEPA 2.1 ViT-L (input: the 4 frames of the last second at 4 fps, mean of output
tokens). Also reported: ms per frame on the Mac (MPS, indicative), parameters. Decision rule:
the smallest model within 0.02 F1 of the best margin is the candidate for K2's light model
(and goes to H1 on the 5090).

**E18 — look again at kept frames when asked (Astra-style recall, local).** K2 keeps the gate's
forwarded frames. For each question: `now` questions (they name a time) fetch the 3 kept frames
nearest that time; other questions fetch the top 3 kept frames by text-to-frame similarity
(query = the question text, as a user would ask it; frames ≥ 10 s apart). Each fetched frame is
described once by the K2 VLM (Qwen3.5 4B MLX) with a generic prompt that does *not* see the
question ("what is the person doing, with which food or object, at most 15 words"), and those
lines are added to K2's log as `[mm:ss] ACTION (looked again): …`. Reader, prompt, questions:
unchanged (3 passes). Arms: **E18s** retrieval by SigLIP 2; **E18g** retrieval by EmbeddingGemma 2.
Base memory: `dev06b` Qwen3.5 4B (3-pass reference 42 %). Primary: understanding, presence
recall and false yes (looking again may also make the reader say yes to decoys), when ±10 s,
onset. Cost reported: frames described per video, storage of kept frames.

**E19 — can the light model run on the glasses / phone?** CPU-only timing (Mac CPU as a stand-in
for a phone-class chip, indicative only) of EUPE ViT-S, DINOv2-small (today's gate) and
C-RADIOv4-SO400M per frame at the gate's input size, plus E15e's F1. Answers whether the
gate + boundary detector could run on the device and only key frames be sent (H4).

**Not planned now:** TULIP (weights link not confirmed), OccamToken / test-time registers
(after H1), streaming VLM serving (literature search pending; H1–H3).

Order: after `dev13 → dev14 → dev14c` free the GPU: E15e embeddings → E15e scoring → E19
timing → E18 (frame descriptions on the Mac, then reader).

## E20 — Are K2's notes true to the video, whatever the recipe says? (2026-11-12, done; judge not yet validated)

**Why (author, reviewing `dev06b` pages).** The models look better than the score: they note
things the person really does that are not recipe steps (fetching from the fridge, rinsing a
tomato), and the step gold grades those as wrong. K2's job is what is happening, not only steps.

**Method** (`scripts/e20_note_truth.py`). `dev06b` Qwen3.5 4B memory. Sample: the ACTION segment
under each of the 161 `now` questions plus 8 random ACTION segments per video (seed 0): 262
segments. Gemini 3.8 Flash (OpenRouter, public dataset) sees 3 frames of each segment (15 /
50 / 85 % of its span) and K2's note, never the recipe or gold, and answers: what is happening;
action note correct / partly / wrong; food note likewise; activity recipe / kitchen / unclear.
Cost ≈ $0.30. Output `results/e20_note_truth.md`, frames `results/e20/frames/`.

| Segments | n | Action correct | partly | wrong | Food correct | Other kitchen activity |
|---|---|---|---|---|---|---|
| All sampled | 262 | 17 % | 59 % | 24 % | 39 % | 30 % |
| During a gold step | 222 | 19 % | 59 % | 23 % | 39 % | 26 % |
| Between gold steps | 40 | 5 % | 60 % | 35 % | 35 % | 52 % |
| Judge: recipe activity | 184 | 20 % | 65 % | 15 % | 40 % | – |
| Judge: other kitchen activity | 78 | 9 % | 45 % | 46 % | 35 % | – |

`now` questions scored 0 by the step judge (79): K2's note is correct to the video for 9 (11 %),
partly for 49 (62 %), wrong for 21 (27 %).

**Reading** (one judge, not yet checked by the author):
1. **The author's point holds for the data:** 30 % of sampled K2 time is non-recipe kitchen
   activity, a quarter of it *inside* gold step spans (a CaptainCook4D step includes fetching
   and washing), so step gold cannot credit it. Example: `16_3` 01:30, gold "Chop 1 tsp
   cilantro", K2 "reaching into the refrigerator", which is what the frames show.
2. **But fully true notes are rare (17 %); most are partly true (59 %).** A segment keeps its
   first note for its whole span (median 17 s) while the person does several things; the judge
   sees the span. So the step-only score under-credits K2, but by less than "the notes are right":
   about 1 in 9 red `now` cells is a fully correct note, about 6 in 10 are partly correct.
3. **K2 is weakest exactly on non-recipe activity** (46 % wrong vs 15 % on recipe work): vague
   notes like "holding something small in hands" while washing hands and taking a utensil.
4. Implications: (a) K2 needs its own truth metric next to the step questions: E20's note
   truth, validated by the author; (b) the segment should keep what changes inside it, not only
   its first note (ties to `calls` log, E08 run 4); (c) the observer prompt should name
   non-recipe kitchen actions as worth recording (fetching, fridge, washing, utensils).

**Author check (done 2026-11-12, 56 segments of `16_3`, `16_40`, `22_2`;
`results/e20/author_labels.json`).** The author marks K2's action note correct 61 %, partly
32 %, wrong 7 %; the judge on the same segments 11 / 73 / 16 %. Exact agreement 24 / 56; on
"true or partly true vs wrong" 51 / 56 (91 %). The disagreement is one direction (26 of 32: author
correct, judge partly): the judge asks whether the note covers the whole 17 s span, the author
whether what it says is true. On non-recipe activity the author marks 7 of 11 correct, 1 wrong.
**Reading:** by the author's standard **K2's notes are true or partly true 93 % of the time and
fully correct 61 %**; the step-only score and the strict judge both under-rate the observer. The
weakness is *completeness and continuity* (a note is true for a moment and then stands for a
span; vague nouns), not seeing wrongly. Judge to be re-prompted to the author's standard ("is
what the note says true of these frames?") before E20 becomes a standing metric.

**E20b — judge re-prompted to the author's standard (2026-11-12).** `--standard author`: "is what
the note says true of these frames? judge only what it claims, not what it leaves out". On the
author's 56 segments: correct 43 % / partly 36 % / wrong 21 % (author 61 / 32 / 7 %, original
judge 11 / 73 / 16 %); exact agreement 27 / 56 (original 24), true-vs-wrong 48 / 56 (86 %, original
91 %). Closer on "correct", stricter on "wrong": **not a substitute for the author**; used only to
compare models with each other under one judge (`results/e20_note_truth_devall01_*_author.md`).

**E20b per model (`devall01`, same 4 s clock, judge at the author's standard, ~263 segments each;
cost ≈ $1.2).** Action note true / partly / false: **Gemini Flash 57 / 34 / 9 %**, Qwen3.5 4B 42 / 31 /
27 %, Qwen3.5 2B 38 / 32 / 30 %, Qwen3-VL 8B 29 / 45 / 26 %; food note true 54 / 41 / 52 / 15 %;
false during non-recipe activity 12 / 49 / 51 / 43 %. Agrees with the author's blind review (Flash
first, fewest false). The 8B's low food truth and many "partly" follow from its long memory
entries (E24: the merge rule holds its changes back), e.g. food "none visible" 0:00–7:43 on 22_137.

Author ranking on `16_17` (`results/runs/dev06b/author/ranking_dev06b_16_17.json`): Qwen3.5 4B
> Qwen3.5 2B > Gemma 4 E4B. 4B: "good recognition of what's happening, sometimes fails, can be a
bit slow to detect something is different, but otherwise it actually works really good"; 2B
"fast but makes more errors"; Gemma E4B "slower and makes an amount of errors". Agrees with E06.

Author ranking on `devall01` `22_137` (focused page: 4B vs Qwen3-VL 8B vs Gemini Flash, same 4 s
clock; `results/runs/devall01/author/`): **Flash > Qwen3-VL 8B > Qwen3.5 4B**. Flash "more general
descriptions but really fast and seems right most of the time"; 8B "really slow but really
accurate description"; 4B "faster than the 8B, but makes way more mistakes". Chosen as the
video where the 4B trails most (20 / 25 / 52 %), so it is the worst case for the 4B, not a
typical one; `16_44` (8B ahead) and `22_26` (4B ahead) still to rank. "Fast / slow" (author, confirmed): how
soon a model's memory registers that the action or food is now different, not inference time
(all three were called on the same clock). **Measured (change delay):** for each of the 219 dev
gold step starts, the first new memory entry (action or food) from −2 to +30 s after it.
`devall01`: Qwen3.5 4B median **3.1 s** (64 % within 5 s), Gemini Flash 3.5 s (62 %), Qwen3-VL 8B
**5.9 s (46 %)**, Qwen3.5 2B 2.8 s, Gemma E4B 3.7 s; `dev06b` (gate): 4B 3.2 s (65 %). This
matches the author's "really slow" for the 8B. Likely cause: the 8B words consecutive frames
more alike ("chopping green herbs on cutting board"), so K2's wording threshold merges more (2.4
action entries / min vs 2.7–2.8); E14's change flag removes that dependence. Caveat: with an
entry every ≈ 22 s, about a third of "within 5 s" can happen by chance, so read the
differences, not the levels. Side by side the 4B is vaguer ("holding a small object" vs "green
measuring spoon") and sometimes names the wrong food ("stirring the eggs" while tomatoes cook).

## E22 — Qwen3-VL 8B on the Mac under the gate (planned, pre-registered 2026-11-12)

**Why.** The author ranks Qwen3-VL 8B above the 4B for accuracy on `22_137`, and it was 40 % vs
37 % on the 4 s clock (E08). It has only run on OpenRouter, so it was never tested in K2's real
setting (gate + cap, local). An 8B at 4-bit is ≈ 5 GB and fits the Mac.
**Run.** `dev22`: Qwen3-VL 8B MLX 4-bit (`mlx-community`), same as `dev06b` arm B (E03b gate,
`cap` 0.25 calls/s, default observer), 3 reader passes, E20 note truth, change delay (median s from a real change to a new memory
entry; the author's "slow"); record seconds per call.
**Decision.** Replace the 4B only if understanding or note truth is clearly better (interpretation
rule) *and* the call time keeps up with 0.25 calls/s on the Mac / fits the 5090 budget.

## E21 — Anchored memory: name things once, refer back (pre-registered 2026-11-12; arm B adopted provisionally 2026-11-13)

**Why (author).** "If the model could anchor information it could easily remember stuff like:
here is the bowl of mixed eggs we previously saw." Today each call describes from scratch ("a
bowl of yellow liquid"), so the memory cannot say that the bowl at 12:00 is the eggs whisked at
04:00, and the reader cannot follow an object through time (order, when, presence).

**Design (revised 2026-11-12 after the literature, `Notes/17` D12, [T45]–[T53]).** In every
system that keeps identity stable the language model never owns it; small models fail at free
entity tracking (that is why `entities` hurt the 4B). So:
1. **The VLM only picks or proposes.** Each call sees a numbered menu of known things,
   `[1] bowl-1 · whisked eggs (04:00)`, and adds one line `REF: <n> | NEW: <noun> | NONE` to
   FOOD / ACTION. K2's code, not the model, creates, renames and updates entries
   (ReflectWorld-MM [T45]; VideoAgent's yes/no confirmation [T47]).
2. **Bounded registry.** Entries `id, noun, short state, last seen`; score ×0.75 per call, +1
   when referenced; top 4 shown in full, up to 8 by name; retired after ≈ 3 min unseen (kept in
   the long-term log, not the prompt) (FOLIO [T46], ReflectWorld-MM [T45]).
3. **Deterministic matcher before trusting NEW**: normalised head noun + alias table +
   category; a colour or container conflict blocks a merge (FOLIO [T46]).
4. **Arm b (fallback signal, not a judge): encoder re-ID of the container** (bowl, pan, board:
   food changes appearance, VOST [T51]): open-vocabulary box (YOLO-World / OWLv2), DINOv2 crop
   embedding, never-in-the-same-frame rule; confirms or suggests a REF, never overrides one
   (≈ 50 % mAP expected [T52]).

**Arms.** `dev21`: Qwen3.5 4B, `cap` schedule, default observer + menu (items 1–3). `dev21b`:
plus encoder re-ID (item 4), only if `dev21` is not worse. Compare `dev06b`.
**Metrics.** Downstream: understanding (3 passes), order and when (object continuity should
help most), presence false yes, change delay, E20 note truth. Anchoring itself, on 3 annotated
dev videos (the author's review videos; physical objects labelled by hand): correct REF vs wrong
merge vs missed link, names per physical object, % correct anchors > 2 min after first sighting
(FOLIO's audit, OSNOM [T48]). Baseline for anchoring: the old free `entities` variant (dev08f).
**Decision.** Keep the registry if understanding is not worse and order / when or the
author's review improve, with wrong merges ≤ 10 %.

**E21 implementation (2026-11-13).** `src/k2_bench/anchor.py` (Registry: menu, decay, retire,
head-noun matcher with alias table and colour / material conflict; `parse_thing`), observer
variant `anchor` in `config/k2_observe.yaml` (FOOD / ACTION + `Thing: <n> <state> | new <noun>:
<state> | none`, 80 tokens), wired in `models/vlm.py` (registry per video, menu filled with the
video time K2 passes before each call; runs sequentially) and `memory.py` (an `items` track:
`<id>: <state>`, new segment when the item or its state changes; the reader sees ITEMS lines,
reader prompt unchanged). Evaluation: `scripts/e21_anchor_audit.py` replays the registry
(deterministic) for anchoring statistics and writes the author audit page
(`results/runs/dev21/anchor/review.html`: per item, first sighting vs later sightings, "same
thing / different / can't tell", duplicates). Queue `scripts/queue_overnight.sh`: smoke21 (2 min of
22_137; the full run starts only if ≥ 70 % of calls give a Thing line) → E23 → `dev21` (4B, dev06b
setting, 3 passes, audit) → `dense01`.

**E21 smoke 1 (`smoke21`, 2 min of 22_137) → prompt revised before the full run (2026-11-13).** With the
example "`2 now in the pan`" the 4B (a) copied it with an empty list ("2 now in the laptop") and
(b) kept pointing at item 1 ("1 now in the hand") while the action moved from a bag of greens to
cutting herbs: the sticky pointer the literature warns about. Fixes: the Thing line is now *name
first, number last* (`<what it is>: <state> = <n | new>`, no example number), and the code
**vetoes a pointer whose name has a different head noun** (the claim becomes a NEW proposal
through the matcher; a generic entry such as "object" is renamed when a specific name arrives).
Unit-checked (`anchor.py`). Smoke 2 (`smoke21b`, 3 min) then `dev21` in `scripts/queue_overnight2.sh`
after E23 (the first queue was stopped after starting E23).

**E21 smoke 2 (`smoke21b`, 3 min of 22_137) → failed, prompt revised again (2026-11-13).** The
instruction written as `<what it is>: <how it looks …> = <number or new>` was copied word for word in
14 of 35 calls (the parse check passed because the copy parses; `dev21` had started and was stopped
after ~5 min). Fixes: a worked example on its own line (`Thing: glass jar: half full of oil, on the
counter = new`, a thing absent from CaptainCook4D), an empty list reads "(nothing yet: anything you
see now is new)", and the parser now rejects copies of the instruction or the example
(`TEMPLATE` in `anchor.py`) and strips `< >`.

**E21 smoke 3 (`smoke21c`) → format works; a new failure, echo (2026-11-13).** 34 / 35 calls gave
a real answer; 22 menu pointers, 0 vetoed, 9 NEW, 2 merged by the matcher. Identities look right
early (laptop, white bowl, measuring spoons, purple cloth, plastic bag of greens, cutting board).
But from 01:48 the 4B wrote `plastic bag: full of green herbs, on the cutting board = 1` 13 calls in
a row, while its own Action line moved to "holding a green measuring spoon" and "holding a blue
container": **it echoes the menu's first line**, state included, so the item's state stops
tracking change (echo 33 % of consecutive calls, frozen while the action changed 30 %). It also
pointed a *small blue* container at the *white* one, and named "hand" and "refrigerator shelf" as
things. Registry fixes (code only, apply to replays): a pointer is vetoed on a colour or material
conflict as well as a head-noun one (colour and material checked separately; states' words count);
"hand" lines are `none`. Two arms on all of dev (`scripts/queue_overnight4.sh`):

| Arm | Run | Menu | Code |
|---|---|---|---|
| A | `dev21` | `[1] plastic bag: full of green herbs, … (seen 4 s ago)` | registry as of smoke 2 (the run had started; its live items are kept, the audit's replay with the new code agrees on 94 % of smoke-3 calls) |
| B | `dev21n` | `[1] plastic bag (seen 4 s ago)`: names only, the state must be described afresh | colour veto, hands = none |

No API to choose: `scripts/e21_anchor_audit.py` gives echo and *frozen* (same Thing line while the
Action changed) per arm (`results/e21_anchor_{run}.json`); the arm with frozen lower by > 5 points
(else A) is read with 2 passes (budget: the OpenRouter key had $4.05 left on 2026-11-13). The other
arm stays for the author's audit.

**E21 arm A result, no API (`dev21`, all 14 dev videos, 2,759 calls; `results/e21_anchor_dev21.md`).**
The format holds at scale: 0 % unparsed, 1 % bad pointers; 59 % of calls point at the menu, 13 %
say none, 14 % propose a NEW thing that the matcher merges into a known one, 14 % create a thing.
11 % of pointers are vetoed by the current code (name, colour or material disagree). 13–61 things
per video (4–9 sightings each); **15–38 % of things are seen again more than 2 min after they
were first named**, which is what the memory could not do before. Echo 26 %, frozen 20 % (smoke 3:
33 / 30 %). What it looks like (stored items, 16_44): `pan-2 (pan)` 65 sightings over 8 min, "with
food, on the stove" → "with scrambled eggs and onions, on the stove"; 22_26: `cutting-board-1`
"light wood, in hands" (00:10) → "with chopped herbs, on the counter" (05:41) across a 2 min gap;
`bowl-1 (white bowl)` "in hand, empty" → "tilted, holding egg". Failures seen: (a) **renaming a
vague entry merges two things**: `item-1 (small white food item)` was renamed "cutting board" and
then carried 56 sightings; `hand-3` became "knife" (fix after `dev21n`: rename only a fresh vague
entry, ≤ 2 sightings, else treat as new); (b) "hand" and "refrigerator shelf" as things (hands = none
in the current code); (c) a few duplicates (`tablet-1` / `tablet-2`, `drawer-1` / `drawer-2`) after
the 3 min retirement. The replay with the current code agrees with the stored items on 77 % of
calls, so the **audit page is built from the stored items** (what the run kept) and the table's
counts describe the current code. Author audit page: `results/runs/dev21/anchor/review.html`
(47 things on 22_137, 16_44, 22_26).

**E21 arm B result, no API (`dev21n`, names-only menu; `results/e21_anchor_dev21n.md`).** Showing
only the names removes the echo: **echo 26 → 4 %, frozen 20 → 3 %**, pointers 59 → 69 % of calls,
vetoed 11 → 2 %, matcher merges 14 → 5 % (the model now finds the thing in the list itself), none
13 → 10 %, 0 % unparsed, replay = live (100 %). Things seen again > 2 min later 12–40 % per video
(similar to A). States now change along an item (16_44): `onion-1` "purple, in hand" → "being
sliced, on cutting board" → "sliced, on the cutting board"; `bowl-3` "white, holding raw egg" →
"white with yellow liquid"; `cutting-board-1` 57 sightings over 14 min, "wooden" → "with chopped
green onions" → "with chopped herbs and chicken"; the small food item that arm A merged into the
cutting board stays its own entry. **Arm B is the anchoring design**; it is the arm read (2 passes).
Reading from the smoke (echo) to the fix: a small VLM shown its own previous state repeats it; a
list of names keeps the identity task and leaves the description to the image.

**E21 arm B, understanding (2 passes, 618 questions; `results/runs/dev21n/understanding.md`).**
**46 %** (41–51 %; passes 46 / 47) vs **42 %** for the same 4B and setting without items (`dev06b`,
3 passes). +4 is inside the 5-point noise, but every component moves the same way: now 33 → 36 %,
when ±30 s 25 → 35 %, median timing error 26 → 19 s, order 53 → 61 %, presence 62 → 67 %, false
"yes, it happened" 15 → 10 %, says unknown 20 → 14 %. Cost: one more line per call (80 tokens
budget vs 64), same calls. **Decision: anchored items (arm B) are adopted, provisionally**: they
add per-thing identity and state chains (what the PIC's SES per entity needs) with no loss and a
consistent gain. Still open: the author's audit (`results/runs/dev21n/anchor/review.html`; is it
the same object?), combined with the E24 3 s memory rule (not read: API budget), and the E21 arm b
supporting signal (encoder re-ID of containers) only if the audit shows wrong links.

**E21 author audit (2026-11-13, `AUTHOR_REVIEW.md` §7).** 88 % of later sightings are the same
physical thing (78 / 89); 39 / 47 things always right. All 8 wrong links are look-alike storage
things (drawers, containers, bottle, bag, plate); 4 duplicates, 3 of them after 6–17 min unseen.
**E21c** (`dev21c`, `anchor_names2`, `scripts/queue_e21c.sh`, GPU only): arm B + retired non-storage
things can be revived by the matcher + storage things link only with a shared colour / material or
within 10 s. Judged without API: duplicates and storage links on the same 3 videos (a second
author audit if the counts move). An image check (encoder re-ID) is only for the storage class.

**E21c result (2026-11-13, no API).** Same calls as arm B (2,759); echo 4 %, frozen 2 % (3 %),
menu references 66 % (69 %), vetoed 5 % (2 %), matcher merges 8 % (5 %).
- **Duplicates**: extra ids of a non-storage head that already has one, all dev: **97 → 18**
  (424 vs 432 ids). The 3 same-name duplicates in the author's audit are gone: laptop-1/2/3 →
  laptop-1 (22_137), pan-1/2 → pan-1 and spoon-1/2 → spoon-1 (16_44). bulb-1 vs item-1 remains
  (different names; no rule can join them).
- **Storage links after > 10 s unseen**: **135 → 63** (290 → 224 storage links).
- **Against the author's labels** (`scripts/e21c_counterfactual.py`: replay dev21n, ask at each
  labelled sighting whether the storage rule keeps it): **7 of 11 wrong links blocked**, 4 of 78
  right links blocked (they become a new id, a duplicate, which is the cheaper error). Links
  kept: 74 / 78 right = **95 %** (88 % before). All 3 drawer errors are blocked. The 4 wrong
  links left are carried things with the same colour or no colour (a white container, a small
  blue container, a bottle 5 s later, a plastic bag): neither words nor position (E28) separate
  them; only appearance or hand contact would.
- **Decision (provisional)**: `anchor_names2` replaces `anchor_names`. Understanding of `dev21c`
  (anchoring + 3 s rule) is read after the API reset; E28's fixtures veto is not needed for now
  (no drawer errors left on the audited videos).
- **Not yet checked**: whether the joins made by reviving are right (two different spoons could now
  share an id). Audit page for that: `results/runs/dev21c/anchor/review.html` (38 things).

## E18g result — look again, EmbeddingGemma 2 retrieval (2026-11-12, done): worse

`dev18g`: `dev06b`'s 4B memory plus 1051 kept frames looked at again (3 per question, retrieved by
EmbeddingGemma 2 text→image; `now` by time), each described by the 4B with a generic prompt.
3 passes: **38 %** (passes 45 / 31 / 39 %) vs 42 %; presence false yes **29 %** vs 15 %, when
±10 s 14 % (median 22 s) vs 13 % (26 s), now 32 % vs 33 %. Reading: the extra lines are
retrieved for the question's words, so they often describe a similar-looking but different
moment, and the reader takes them as evidence ("yes, it happened"); timing gains are small. A
31–45 % pass spread also says the reader finds this log harder to use consistently. E18s
(SigLIP 2 retrieval) re-run queued; decision on E18 waits for it.

## E18s result — look again, SigLIP 2 retrieval (2026-11-12, done): no change

`dev18s`: same as E18g but with frames retrieved by SigLIP 2 text→image (1090 frames looked at
again). 3 passes: **45 %** (32–49 %; passes 42 / 47 / 45 %) vs 42 %: +3 points, inside the
5-point noise rule. Now 35 % vs 33 %, when ±10 s 15 % vs 13 %, presence false yes 20 % vs 15 %.
Reading: SigLIP retrieval does less harm than EmbeddingGemma (false yes 20 % vs 29 %) but the
extra calls (about 1 per question, about 1.6 s each on the Mac) buy nothing measurable.
**Decision: E18 closed, not adopted.** Looking again at frames when asked is not where K2's
gap is; the memory written live is what limits it (E21, E22, E23).

## E24 — Is "slow to update" the model or K2's memory rule? (pre-registered 2026-11-12; adopted 2026-11-13)

**Why (author's blind review).** The author's strongest criterion is whether a model updates
when the activity changes, and the 8B lost the start of 22_137 for "not changing the
description". Its raw notes did change: every 4 s call at 0:04–0:20 says something different
("stirring contents in the pan", "reaching for utensils", "mixing ingredients in a bowl", "sorting
measuring spoons"), but the memory kept "typing on laptop" from 0:00 to 0:24. The memory rule
(`config/k2_memory.yaml`) starts a segment only when a note's MiniLM cosine to the segment's
*first* note drops below 0.50, and merges any segment shorter than 6 s into the previous one. On a
4 s clock a change seen by one call is always merged, so a change must persist for two calls
(8 s) to appear. The review pages and change delay show the memory, not the raw notes, so the
author has been judging model + rule. The 8B has the fewest action segments (563 vs 645–668 for
the others, same 3501 calls), consistent with its wording being more uniform and so merged more.
**Design.** Memory-only rebuild of `devall01` (no new VLM calls): arms `min_segment_s` 6 (now) / 3
/ 0, threshold 0.50 vs 0.60, and cosine to the previous note instead of the first. Per arm and
model (Flash, 4B, 8B, 2B): change delay, false changes (a new segment where the gold has no step
change and the author would say "nothing happened"; proxy: segments < 8 s inside one gold step),
understanding (3 passes, reader cost only), then a blind moment page of the best arm vs now.
**Decision.** Adopt the rule that lowers change delay without raising understanding false yes or
the proxy false-change rate by more than 5 points; if the 8B's gap to the 4B in delay closes, the
author's "8B is slow" is the rule, not the model (record in `AUTHOR_REVIEW.md`).

**E24 offline result (2026-11-12, no API).** `scripts/e24_memory_rule.py`,
`results/e24_memory_rule.md`; arm a reproduces `devall01` exactly. Change delay now has a chance
baseline: the same "new entry within 5 s" test at random times (a jumpy memory passes it by
luck), lift = real − chance.

| Arm (rule) | Flash | 4B | 8B | 2B | Entries / min |
|---|---|---|---|---|---|
| a: first, 0.50, merge < 6 s (now) | 3.7 s, lift +16 | 3.1 s, +16 | **5.7 s, +12** | 3.0 s, +19 | 3.0–4.5 |
| b: first, 0.50, merge < 3 s | 0.6 s, +22 | 0.4 s, +17 | **0.6 s, +24** | 0.5 s, +18 | 7.8–9.3 |
| d: previous, 0.50, merge < 6 s | 4.0 s, +14 | 3.1 s, +20 | 6.0 s, +12 | 3.0 s, +17 | 2.9–4.3 |
| f: first, 0.60, merge < 3 s | 0.3 s, +19 | 0.2 s, +16 | 0.4 s, +18 | 0.4 s, +9 | 9.2–10.9 |

(c, no merge, equals b on a 4 s clock; e ≈ b.) Reading: **the current rule is what makes the 8B
look slow.** Its notes change as often as the others', but its wording is more uniform, so the
6 s merge and the similarity test hold more of its changes back: worst lift under the current
rule (+12), best without the merge (+24); Flash also gains (+16 → +22), the Qwen3.5 models do not.
The cost is a memory twice as jumpy (entries per minute and changes in the middle of long steps
both double), which the reader may read as "it happened" (`dev06bcalls`: raw log raised false
yes 19 → 31 %). Understanding for arm b (one pass, 4B and 8B) is running; the decision waits for
it and for a blind moment page of a vs b.

**E24 result on the real K2 setting (`dev24g`, 2026-11-13).** `dev06b`'s Qwen3.5 4B notes (gate + cap),
memory rebuilt with merge < 3 s, 3 passes: **45 %** (CI 40–52; passes 46 / 45 / 44) vs 42 % (44 / 42 /
39). When ±10 s 18 vs 13 %, onset −5/+10 s 16 vs 12 %, median error 25 vs 26 s, order 61 vs 53 %,
presence false yes 18 vs 15 %, unknown 19 vs 20 %. Clock arm `dev24b`, 3 passes: **4B 48 %** (40–53; 47 / 47 / 50; false yes 8 %) vs 37 %, **8B 44 %**
(45 / 45 / 44) vs 40 %. With the looser rule the 4 s clock (48 %) equals the gate (45 %): part of
E06's gate gain was the old rule hiding one-call changes on the clock; E06's "decided" schedule is
reopened as provisional (the gate still saves 21 % of calls). **Decision (pre-registered E13–E17 rule: timing better on all
three counts, understanding and false yes not worse by more than 3): improvement; merge < 3 s
adopted provisionally**, pending the author's blind page old vs new rule (stability: "nothing
happened, none changed" must still hold). `config/k2_memory.yaml` keeps 6 s until then, so runs in
flight stay comparable; every memory can be rebuilt with either rule at no cost.

**E22 dropped (2026-11-12).** Not run: in the author's blind review the API 8B ties the 4B
(1.89 vs 1.94), its slower updating is mostly the memory rule (E24), and it is heavier; the author
prefers efficient models. The size question is answered by `devall01` and E23.

**E24 author blind page (2026-11-13, `AUTHOR_REVIEW.md` §6).** New rule (3 s) ranked better: mean
rank 1.17 vs 1.56, won 15 / 18 clips (all 9 random ones) vs 8 / 18; 3 clips with a false note
(one-call errors the old rule hid), all at key moments. **Decision: `min_segment_s` 6 → 3 s,
adopted** (`config/k2_memory.yaml`; runs from `dev21c` on; old memories are not rebuilt).

## E23 — Can a lighter model beat the heavier ones? (pre-registered 2026-11-12; screen done 2026-11-13)

**Why (author).** Light models are the most interesting: can one match or beat heavier ones?
Already tested: Qwen3.5 2B / 4B, Gemma 4 E2B / E4B, Molmo 2 8B. Six untested light VLMs with MLX
weights (mlx-vlm 0.7.10 supports all six):

| Id | Model | Why |
|---|---|---|
| `qwen3vl_4b_mlx4` | Qwen3-VL 4B Instruct, 4-bit | The 8B's family (author: most accurate) at the 4B's size: does the precision survive? |
| `qwen3vl_2b_mlx4` | Qwen3-VL 2B, 4-bit | Same family, half again |
| `lfm25vl_16b_mlx4` | Liquid LFM2.5-VL 1.6B, 4-bit | Built for on-device latency |
| `minicpmv47_1b_mlx8` | MiniCPM-V 4.7 1B, 8-bit | Smallest serious VLM |
| `smolvlm2_22b_mlx` | SmolVLM2 2.2B (bf16) | Trained on video |
| `ministral3_3b_mlx4` | Ministral 3 3B, 4-bit | A different family (Mistral) |

**Screen** (`dev23`, `scripts/queue_e23.sh`, after E22): `dev06b` arm-B setting (E03b gate, cap
0.25 calls/s, default observer) on the author's three review videos (`22_137`, `16_44`, `22_26`),
2 reader passes; compare with the 4B and 8B on the same videos. Metrics: understanding on those
videos, change delay, seconds per call, presence false yes. Three videos give wide intervals, so
the screen only promotes: the best one or two go to a full dev run (3 passes, E20 note truth) and
to a three-model page (challenger vs 4B vs 8B) for the author.

**E23 screen result (2026-11-13, `dev23`, 2 passes; `scripts/subset_understanding.py` puts `dev06b`'s
models on the same three videos from cached answers, no API).** Same setting, same 6 s memory rule:

| Model | Size | Understanding (3 videos) | Passes | Now | Order | Presence | False yes | s / call (Mac) |
|---|---|---|---|---|---|---|---|---|
| **Qwen3.5 4B** (incumbent, dev06b) | 4B | **44 %** | 52 / 37 | 43 % | 48 % | 68 % | 0 % | 1.63 |
| Qwen3.5 2B (dev06b) | 2B | 44 % | 44 | 32 % | 62 % | 60 % | 7 % | 0.97 |
| MiniCPM-V 4.7 1B, 8-bit | 1B | 42 % | 42 / 42 | 38 % | 40 % | 72 % | 0 % | 0.93 |
| Qwen3-VL 2B | 2B | 41 % | 41 / 42 | 31 % | 50 % | 63 % | 10 % | **0.65** |
| Qwen3-VL 4B | 4B | 40 % | 40 / 39 | 34 % | 33 % | 70 % | 3 % | 1.38 |
| SmolVLM2 2.2B (video-trained) | 2.2B | 29 % | 29 / 29 | 19 % | 15 % | 60 % | 0 % | 4.12 |
| LFM2.5-VL 1.6B | 1.6B | 28 % | 24 / 32 | 25 % | 19 % | 52 % | 17 % | 0.59 |
| Ministral 3 3B | 3B | 26 % | 27 / 26 | 28 % | 0 % | 52 % | 0 % | 2.80 |

Reading. **No light model beats the 4B**; three (MiniCPM-V 1B, Qwen3-VL 2B, Qwen3-VL 4B) are within
the 5-point noise of it, three are far behind (≤ 29 %: SmolVLM2 despite video training, LFM2.5,
Ministral 3, which never gives orderable answers). These three videos flatter small models:
Qwen3.5 2B scores 44 % here but 38 % on all of dev, so a challenger at 41–42 % here is likely
below the 4B on dev. **Qwen3-VL 4B is no better than Qwen3.5 4B** on our task; VSAS-Bench found
Qwen3-VL 4B ≥ its 8B asynchronously (Notes/18), consistent with "bigger is not better", but it
does not rank Qwen3-VL above Qwen3.5. **Decision: the 4B stays the observer.** Promotion (the
pre-registered "best one or two"): MiniCPM-V 4.7 1B, the smallest model in the top group (a
quarter of the 4B's parameters, 0.93 s / call), runs on all of dev overnight (`dev23f`, GPU only);
it is read after the monthly API reset and gets a 3-model page if it holds within 5 points.
Qwen3-VL 2B (fastest of the group, 0.65 s) is the reserve.
## E26 — Ask for non-recipe kitchen actions (pre-registered 2026-11-13)

**Why.** E20b: the local models' action notes are false 43–51 % of the time during non-recipe
kitchen activity (fetching, fridge, washing, devices), Gemini Flash 12 %; the author values
non-recipe actions ("only one that referenced the refrigerator") and naming the object in hand.
**Change (one variable).** Variant `kitchen`: only the Action sentence differs ("Name the object in
their hands. Count everything they do, also fetching or putting away things, opening the fridge
or a drawer, washing, or using a phone, tablet or laptop."). Food line unchanged (whether food off
the pan belongs in K2 is the author's open E17 question). `dev26`: Qwen3.5 4B, `dev06b` setting.
**Metrics.** Understanding (3 passes) vs 42 %, E20b note truth at the author's standard (overall
and non-recipe false rate), change delay. **Decision.** Adopt if non-recipe false falls by ≥ 10
points with understanding not worse by more than 3.

**E26 result, understanding (`dev26`, 1 pass; budget).** **44 %** (39–50 %) vs 42 % (`dev06b`,
3 passes): the understanding half of the rule holds (not worse by > 3). Now 33 → 28 % (the gold
for "now" is recipe steps, so naming the fridge or the phone is not credited), when ±10 s 13 → 17 %,
order 53 → 54 %, presence 62 → 66 %, false "yes" 15 → 6 %. Note truth (the deciding half) waits
for the API reset. Not adopted yet; if adopted, it combines with `anchor_names` (Action line only).
**Local reader (2026-11-15, E29 screen):** dev26 39 % vs dev06b 40 %: a tie, the understanding
half holds again. The deciding half (non-recipe false rate) now uses the local judge (validated
in E31): dev06b vs dev26, `scripts/queue_weekend7.sh`.
**Note truth (local judge, 2026-11-16):** dev06b vs dev26, action wrong 19 vs 19 % overall; during
non-recipe activity **40 → 30 %** (50 / 57 segments), food correct 66 → 71 %. The pre-registered
rule (non-recipe false −10 points, understanding not worse by > 3) is met, exactly at the line.
**Decision: not adopted on its own, superseded by E37a**: the adopted `verb_list` observer
already names the non-recipe actions (taking, putting, opening, washing are in its list) and cut
non-recipe false further (35 → 22 %) against its own baseline. A combined Action sentence is not
worth a run: the two prompts ask for the same thing.

## Dense notes — schedule experiments without new VLM runs (planned 2026-11-13)

`dense01`: Qwen3.5 4B called every second, ungated, all dev (≈ 14 k calls, ≈ 6–7 h on the Mac).
`scripts/dense_select.py --template RUN --out NAME` gives each call of a template run the dense
note nearest in time (≤ 0.5 s), so any schedule (clock, gate + cap, events, no cap, future
ones) is a selection, then memory + reader only. First check: template `dev06b` vs the real
`dev06b` (the approximation error), then schedules not yet tried (e.g. 1 call / 2 s, light-model
boundaries as triggers).

## E27 — Free calling, re-read with the 3 s memory rule (2026-11-13; offline result: no gain)

**Why (author).** Calling the VLM at every gate moment (E06 arm C, `dev06c`, 6 197 calls, one every
~2.3 s: 42 %; E14c, `dev14c`: 39 %) never beat the cap (42 %), but both were read with the 6 s merge
rule, which E24 showed hides one-call changes: the extra calls' changes were mostly erased. The
cap with the 3 s rule scores 45 % (`dev24g`). **Plan.** Rebuild `dev06c` memory with 3 s (no GPU,
no API), compare change delay and entries with `dev24g`; read 2 passes after the API reset; a
blind page if it beats 45 %. Expected: small gain at best (more calls also bring more one-call
errors, author's blind page §6).

**E27 offline result (2026-11-13, `scripts/schedule_explore.py`, `results/schedule_explore.md`; dense
notes, no VLM calls, no API).** Dense method validated: substituting dense notes into dev06b's
schedule reproduces the real run (delay 3.5 vs 3.4 s, lift +16 vs +16 %, 4.40 vs 4.45 entries / min;
only 39 % of notes word for word, the memory behaves the same). Lift over chance across schedules,
3 s rule: gate + cap +19 % (2 759 calls), every gate moment +19 % (6 197), 4 s clock +18 % (3 501),
2 s clock +16 % (7 024), every second +21 % (14 050). **Five times the calls buy ≈ 2 points of lift
and a jumpier memory** (7.3 → 9.3 entries / min; quiet-step changes 6.2 → 8.1 / min). Prediction:
free calling does not beat the cap on the score either; reading it (~$2) is dropped unless the
author wants it. MiniCPM-V 1B (`dev23f`, 3 s rule): lift +14 % vs +19 % for the 4B, 0.94 vs 1.63 s
/ call. **Scored locally (2026-11-15, E29 screen): MiniCPM-V 1B 29 % vs the 4B on the same gate +
3 s rule (dev24g) 47 %** (now 21 vs 35 %, presence 44 vs 64 %, error 35 vs 63 %, false yes 36 vs
19 %, "unknown" 53 vs 28 %); an 18-point gap, far beyond the screen's 8. **Decision: the 4B stays
the observer; the 1B is out** (Notes/19).

## E28 — 3D position veto for storage things (idea 2026-11-13, `Notes/20`)

Only if E21c leaves storage-thing errors (drawers, containers, bottles, bags) and CaptainCook4D's
HoloLens 2 depth / head pose are released for the dev videos: veto a storage link when the two
sightings are > ~0.5 m apart in 3D. Scored with the same author audit page.

**E28 pilot (2026-11-13, no API, no new runs).** Data: CaptainCook4D HoloLens 2 `sync` streams
(downloader metadata, `data/vendor/cc4d_downloader`): head pose for 11 / 14 dev videos, depth for
11 (22_26 depth without pose; 16_10, 22_30 GoPro only). Fetched camera pose + spatial for 22_137 and
16_44 (35–57 MB each; pickles loaded with an allow-list, `src/k2_bench/hololens.py`).
(1) **Alignment** (`scripts/e28_align.py`, `results/e28_align.json`): head rotation speed vs GoPro
image motion correlate r = 0.57–0.81 in every 2 min window, but "sync" is off by +2.0 s (22_137) and
+1.5 → 0 s drifting (16_44): offsets must be estimated per window. 22_137's last minute has no pose.
(2) **Position vs the author's audit** (gaze point = head + 0.6 m along the camera's forward axis,
first sighting vs later sighting, 57 audited links with pose):

| Links | n | Head moved (median) | Gaze point moved (median) |
|---|---|---|---|
| Same thing, not storage | 39 | 0.17 m | 0.21 m |
| Same thing, storage | 10 | 0.78 m | 1.13 m |
| Different (wrong links) | 8 | 1.18 m | 1.66 m |

Wrong links are far apart (6 / 8 > 1.1 m), but so are right links of carried things (milk bottle
1.85 m, plastic bag 1.35 m): **position identifies fixtures, not carried things**, which is why LMK
[T48] trusts a position only until a hand moves the object. Narrow rule if pursued: veto a link for
fixture heads (drawer, cupboard, cabinet, shelf, fridge) when gaze points are > ~1 m apart; on the
pilot it catches both drawer errors and breaks no right link (2 videos, 18 storage links: too few
to adopt). Not pursued further until E21c's counts are in.

## Planned

- **E05 — Gated replay (encoders).** Re-score E04's encoder observations as if only the frames
  forwarded by the E03 gate had been processed (no new compute): what quality is lost at 87 %
  of frames dropped?
- **E07 — Manual review** of E04's videos (`k2 review`), ratings in `data/review/ratings.jsonl`.
- **E08 — What K2 stores** (record format, segmentation rule), scored on memory questions and
  error events. **E09** two speeds vs one; **E10** primary egg-state Q1; **H1–H5** 5090
  runtime and minimum hardware; **E11** own recordings; **E12** test once. Plan and order:
  `../Notes/16-k2-next-experiments.md`.

## E29 — A local reader for the understanding score (2026-11-14 → 15, done: screen only)

**Why.** The DeepSeek V4 Pro reader costs API money (≈ $1 left this month) and blocked three
decisions (dev21c, dev23f, dev26). Author: "why can't this be done locally?" (`AUTHOR_REVIEW.md` §8).
**Why a local reader can be checked.** Four of the five question types are scored by code
against CaptainCook4D gold (when, order, presence, error); a reader is right there exactly when
it reads the log right. Only `now` needs a judge (the same local model).
**Setup.** `K2_READER=local:<hf id>` in `src/k2_bench/understanding.py` swaps in an MLX model,
thinking off; answers cached as `{vid}.understanding.L<name>.json`, summaries
`results/runs/{run}/understanding.L<name>.json`, so DeepSeek's files are never touched.
**Smoke (22_137, dev06b 4B memory, 39 questions).**

| Reader | Time / video | Answers parsed | Code-scored answers as DeepSeek |
|---|---|---|---|
| Qwen3.5 4B (thinking off) | 87 s | 39 / 39 | 10 / 26 (mostly "unknown") |
| Qwen3.5 9B (thinking off) | 93 s | 39 / 39 | 20 / 26 |
| Qwen3.5 9B (thinking on) | 627 s | 0 (ran past 12k tokens) | – |

**Run.** 9B on 7 scored runs, ≈ 3 min / video (`scripts/queue_e29.sh`); comparison
`scripts/e29_compare.py` → `results/e29_local_reader.md`: rank agreement (Spearman / Kendall),
per-question agreement, mean difference. Pre-registered rule: adopt the local reader for
decisions if Spearman ≥ 0.8 over the run-models and the code-scored answers agree on ≥ 75 %;
otherwise it is a relative check only and DeepSeek stays the reference after the reset.
**Early (11 videos, dev06b 2B):** understanding 37 % DeepSeek vs 40 % local; code-scored answers
equal on 67 % (order 51 %, presence 73 %, error 78 %); 4 / 942 questions unanswered.

**Result (2026-11-15, 20 run-models, 12,360 questions; `results/e29_local_reader.md`).**
Parse fix first: two videos had `\'` in the JSON and one looped; a tolerant parser
(`parse_json_list`, re-parse of cached raw output with `scripts/e29_reparse.py`) brought missing
answers to 137 / 12,360 (1 %). dev18g is left out: DeepSeek scored it with "look again" on, the
local reader without.

| Check | Result | Rule |
|---|---|---|
| Rank agreement over 20 run-models | Spearman ρ = 0.77, Kendall τ = 0.58 | ≥ 0.80 → **fails, narrowly** |
| Code-scored answers scored the same | 73 % (order 63 %, presence 78 %, error 80 %) | ≥ 75 % → **fails** |
| Mean score | DeepSeek 35.1 %, local 39.2 % (mean gap 5.0 points) | – |
| Pairs of run-models put in the same order | 79 % all; 88 % when DeepSeek's gap ≥ 5 points; 91 % ≥ 8; 94 % ≥ 10 | – |

The local reader is **lenient** (more "error happened: no", fewer false "yes", more abstaining)
and **compresses** differences: the weak runs gain most (devall01 Qwen3.5 2B 25 → 41 %, Gemini
Pro 36 → 48 %), the 4B / 2B order on dev06b reverses (44 / 38 → 40 / 41). On error questions it is
closer to gold than DeepSeek (dev06b 2B: 66 % vs 48 %); on "when" it is worse (±10 s 7 % vs 14 %).
**Decision (pre-registered rule).** Not adopted as the reference. Used as a **screen** for the
weekend arms: a local difference ≥ 8 points is read as real (≥ 91 % of such pairs keep
DeepSeek's order), 5–8 points as a lean, < 5 as nothing; decisions that rest on smaller gaps wait
for DeepSeek after the monthly reset. Always compare arms scored by the same reader (never local
vs DeepSeek numbers). Not tried: smaller question batches, 9B 8-bit; kept for later if the
screen proves too coarse.

## E30 — Identity questions from the author's audit (2026-11-14 → 15, done)

**Why.** The 618 questions barely ask whether a thing is the same one as before, which is what
anchoring is for. **Questions** (`scripts/e30_identity.py`, frozen in
`results/understanding/questions_identity_dev.jsonl`): 93 on 22_137 / 16_44 / 22_26, "Is the
<thing> at mm:ss the same physical object as the <thing> at mm:ss?"; gold = the author's
judgement (89 audited later sightings: 78 same, 11 different; 4 duplicates: same). Gold is
physical identity, so every run on those videos can be asked. Score: balanced accuracy, recall
of "same" and of "different" (only 11: read as a direction, not a decision). Runs: dev06b and
dev24b (no items) vs dev21n, dev21c (anchoring).

**Result (2026-11-15, local reader, `results/e30_identity.md`).**

| Run | Balanced accuracy | "Same" recall | "Different" recall (11) | Unknown |
|---|---|---|---|---|
| dev06b (no items) | 17 % | 34 % | 0 % | 69 % |
| dev24b (no items, 8B) | 0 % | 0 % | 0 % | 100 % |
| dev21n (anchoring) | 51 % | 94 % | 9 % | 0 % |
| **dev21c (anchoring, `anchor_names2`)** | **74 %** | 93 % | 55 % | 2 % |

**Reading.** Without item ids the memory cannot answer identity at all (the reader abstains);
anchoring makes it answerable, and E21c's link rules turn "everything is the same" (dev21n says
"same" to 10 / 11 different pairs) into 6 / 11 right. **Caveats:** the questions use dev21n's
nouns and times and the "different" pairs are dev21n's wrong links, which E21c was built to
block, so dev21c's 55 % is partly by construction and dev21n's 9 % is the floor by construction;
the "same" recall (93–94 %) is the fair part. 11 "different" pairs is a direction, not a
decision. Local reader (E29: screen only); the gaps here are ≫ 8 points.

## E31 — Precision or recall: which one limits K2? (2026-11-14, recall done; precision queued)

**Recall** (`scripts/e31_recall.py` → `results/e31_recall.md`, no model): a gold step [s, e] is
covered when a memory line overlapping [s − 4 s, e + 4 s] names its verb family (chop ~ cut,
slice, dice, mince; add ~ pour, put, transfer, scoop …) and / or a food word of the step. Chance
= the same memory shifted 90–180 s; lift = real − chance. 233 steps on the 14 dev videos.

| Run (memory) | Verb | Food | Both | Either | Both, chance | Lift |
|---|---|---|---|---|---|---|
| dev06b 4B (gate, 6 s rule) | 40 % | 45 % | 23 % | 63 % | 8 % | +15 |
| dev24g 4B (gate, 3 s rule) | 45 % | 53 % | 27 % | 71 % | 12 % | +15 |
| dev21c 4B (anchoring, 3 s) | 45 % | 59 % | 26 % | 77 % | 10 % | +16 |
| dev06b 2B | 43 % | 51 % | 28 % | 65 % | 9 % | +19 |
| dev24b Qwen3-VL 8B (clock, 3 s) | 60 % | 48 % | 31 % | 78 % | 14 % | +17 |
| devall01 Gemini Flash | 48 % | 57 % | 34 % | 71 % | 11 % | +24 |
| dev23f MiniCPM-V 1B | 51 % | 54 % | 27 % | 77 % | 17 % | +10 |
| **dev06b 4B, every note before merging** | 53 % | 59 % | 33 % | 79 % | 14 % | +19 |
| dev21c 4B, every note before merging | 53 % | 61 % | 34 % | 80 % | 15 % | +20 |
| dense01 4B, a note every second | 71 % | 69 % | 52 % | 89 % | 28 % | +23 |

**Reading.** (1) Recall is the larger problem: the memory names the step's action and food
together for about a quarter of the steps (Gemini Flash a third), while the author's precision
is 61 % strict / 93 % lenient. (2) The verb is what is missing: ACTION lines say "holding a
tomato", "holding a knife and tomato" during *Chop tomato*: one frame shows the hold, not the
motion. (3) **The memory loses a third of what the observer saw**: every note before merging
covers 33–34 % of steps, the memory 23–26 %, because a segment keeps only its first note and
merged short segments lose their words. → E36. (4) Calling every second adds recall, but much
of it is chance (28 %): lift +23 vs +19 (cf. E27). Matching is lexical, so absolute recall is a
lower bound; comparisons between runs use the same matcher.
**Precision.** First the local vision judge (Qwen3.5 9B MLX, 3 frames at half resolution,
author's standard) on the author's 56 labelled segments (2026-11-15,
`results/e20_note_truth_dev06b_qwen35_4b_mlx4_author_Lqwen359bmlx4bit.md`):

| Judge | correct / partly / wrong | Exact agreement | True-or-partly vs wrong | Author's 4 wrong caught | Judge "wrong" the author calls wrong |
|---|---|---|---|---|---|
| Author | 34 / 18 / 4 | – | – | – | – |
| Gemini Flash, strict (E20) | 6 / 41 / 9 | 24 / 56 | 51 / 56 (91 %) | 4 / 4 | 4 / 9 |
| Gemini Flash, author's standard (E20b) | 24 / 20 / 12 | 27 / 56 | 48 / 56 (86 %) | 4 / 4 | 4 / 12 |
| **Qwen3.5 9B local, author's standard** | 45 / 2 / 9 | **33 / 56** | 49 / 56 (88 %) | 3 / 4 | 3 / 9 |

The local judge agrees with the author at least as well as the API judge (more exact matches,
same true-vs-wrong), but rarely says "partly" and two thirds of its "wrong" are notes the author
accepts. **Decision:** adopted as the judge for *relative* note precision between runs (same
judge, same sampling); its absolute "wrong" rate (16 % here vs the author's 7 %) over-counts
false notes about twofold. Per-run precision for dev21c / dev24g, their claims memories (E36),
E33 and E37 queued (`scripts/queue_weekend6.sh`) → F1 and F0.5.

## E36 — Memory keeps every distinct claim, not only the first note (2026-11-14 → 16, adopted)

**Change** (`src/k2_bench/memory.py`, `segment_text: claims`, default still `first`): a segment's
text is its first note plus up to 2 later notes that differ from those kept (MiniLM cosine
< 0.8), including notes of short segments merged into it: "holding a pan over an oven / then:
reaching into oven / then: holding the handle of the pan." Rebuilt offline
(`scripts/rebuild_memory.py`, runs `dev24g_cl`, `dev21c_cl`).

| Memory | Verb | Food | Both | Either | Lift (both) |
|---|---|---|---|---|---|
| dev24g (first note) | 45 % | 53 % | 27 % | 71 % | +15 |
| **dev24g_cl (claims)** | 52 % | 59 % | 33 % | 78 % | +20 |
| dev21c (first note) | 45 % | 59 % | 26 % | 77 % | +16 |
| **dev21c_cl (claims)** | 52 % | 61 % | 33 % | 80 % | +21 |

Recall returns to the level of the raw notes (33–34 %) with no extra calls. **Open:** whether
the extra claims cost precision (local judge) and whether the reader uses them (local
understanding, `scripts/queue_weekend3.sh`). Not adopted until both are in.
**Understanding, local reader (2026-11-15, screen only, E29):** dev24g 47 % vs dev24g_cl 47 % (a
tie); claims help timing (±30 s 24 → 32 %, median error 27 → 24 s, answered "when" 43 → 54 %) and
presence recall (47 → 51 %, false yes 19 → 21 %), cost a little order (60 → 56 %). dev21c 43 % vs
**dev21c_cl 50 %** (+7: a lean by E29's screen), from presence (54 → 66 %; recall 33 → 59 %, false
yes 24 → 26 %), error events (52 → 64 %) and order (55 → 63 %); "now" 42 → 40 %. Both pairs: claims
never worse beyond noise, better on presence. **Precision (local judge, same 267 segments):**
action wrong 25 % (first note) vs **22 %** (claims), correct 74 → 77 %; food correct 66 → 63 %. dev24g pair (266 segments): wrong 18 → 17 %, correct 78 → 80 %, food 71 → 70 %.
**Decision (2026-11-16): adopted** (`config/k2_memory.yaml` `segment_text: claims`): recall
+7 points, understanding equal or better, precision not worse.

## E32a — Self-consistency filter for claims (2026-11-16, done: not adopted)

**Why.** The claims memory (E36) adds later notes to a segment; a claim seen once is the likelier
hallucination (self-consistency: statements a model repeats across samples are more often true,
SelfCheckGPT [T87]; temporal k-of-n admission, `Notes/21` §4). **Change** (`memory.py`,
`claims_min_support`, default 1 = off): a later claim is kept only if ≥ k notes of the segment
(itself included) are within cosine 0.7 of it. Offline rebuilds of dev21c: `dev21c_cl2` (k = 2),
`dev21c_cl3` (k = 3).

| Memory | Verb | Food | Both | Either | Lift |
|---|---|---|---|---|---|
| dev21c (first note) | 45 % | 59 % | 26 % | 77 % | +16 |
| dev21c_cl (all distinct claims) | 52 % | 61 % | 33 % | 80 % | +21 |
| dev21c_cl2 (claims seen ≥ 2×) | 49 % | 61 % | 33 % | 78 % | +22 |
| dev21c_cl3 (claims seen ≥ 3×) | 48 % | 60 % | 30 % | 78 % | +19 |

k = 2 keeps the claims' recall (lift +22). Precision (local judge, same segments as dev21c_cl since
segmentation is unchanged) queued: `scripts/queue_weekend8.sh`. Adopt k = 2 if the judge's
"wrong" share falls with recall (both) within 2 points.
**Precision (local judge, same 267 segments, 2026-11-16):** action wrong 22 % (all claims), 21 %
(k = 2), 23 % (k = 3); food correct 63 / 64 / 64 %. The filter changes the text of 64 (k = 2) and 90
(k = 3) segments, and their verdicts flip both ways (correct → wrong as often as wrong → correct):
judge noise, not an effect. **Decision: not adopted** (`claims_min_support: 1` stays). Reading:
the extra claims are not where the false notes are; a false note is usually the segment's
*first* note, repeated by later calls, so a repetition filter cannot catch it. That points the
remaining precision work at per-call checks (token confidence [T69], a second look [T71]), not
at memory filters.

## E32b — Does the observer's own token confidence flag false notes? (2026-11-16, done: no)

**Why.** E32a: false notes are usually a segment's first note, so memory filters cannot catch
them; the check must be per call. The cheapest per-call signal is the model's own confidence:
low token probability marks hallucinated content in VLMs [T69] (a hidden-state probe is the
stronger version, kept for later). **Change** (`src/k2_bench/models/vlm.py`, `K2_CONF=1`, MLX
only, off by default): greedy decoding as before via `stream_generate`, plus per line (Food,
Action, Thing) the mean and minimum chosen-token log-probability and the top-1 − top-2 margin,
stored in `obs.measures`. **Run** `dev32b` = the adopted K2 (`verb_list` + claims memory) on all
of dev; doubles as a **replication** of `dev37a_cl1` (same config, a new run: run-to-run noise
of recall, precision and understanding). **Analysis** (`scripts/e32b_confidence.py`): AUROC of
each signal for the local judge's "wrong" verdicts; the precision of a filter that drops the
least confident 10–30 % of notes. **Rule (pre-registered):** worth building into K2 as an
"unsure" flag if AUROC ≥ 0.65 for the Action line; adopt as a filter only if dropping 20 % cuts
judged "wrong" among kept notes by ≥ 5 points. `scripts/queue_weekend10.sh` (smoke first).


**Replication (2026-11-16):** `dev32b` (same config as `dev37a`, confidence logged through
`stream_generate`) reproduces `dev37a` **word for word in all 2,759 calls**; recall is identical
(+28 lift, 44 % both named). At temperature 0 on the same Mac the observer is deterministic, so
run-to-run noise is zero and the confidence logging changes nothing. The "< 5 points is noise" rule
is reader noise (DeepSeek passes), not observer noise; observer variance would only appear across
machines or quantisations (the 5090 runs). Cost: ~2.1 s per call instead of ~1.6 s (streaming).
Queue bug: zsh read `$R:q…` as the `:q` modifier; recall rerun by hand, script fixed.

**Reader determinism:** local understanding of `dev32b` is identical to `dev37a_cl1`'s to the
digit (46 %, every column): the local reader is deterministic too.

**Result (2026-11-16): no signal; not adopted.** 266 judged segments, each matched to the call at
its start (`results/e32b_confidence_dev32b.md`):

| Line | AUROC mean log-prob | min log-prob | top-1 − top-2 margin | wrong / right |
|---|---|---|---|---|
| Action | 0.45 | 0.47 | 0.39 | 27 / 239 |
| Food | 0.26 | 0.26 | 0.25 | 111 / 155 |
| Food, without "none visible" notes | 0.46 | – | – | 19 / 118 |

Dropping the 20 % least confident action notes leaves 10 % wrong among the rest (unchanged). By the
rule set beforehand (flag at AUROC ≥ 0.65) there is no flag and no filter. The 4B is as sure of its
false notes as of its true ones: it misreads what it sees rather than guessing, the failure that
token confidence cannot catch (SelfCheckGPT also finds token-probability baselines weaker than
consistency across samples [T87]; here E32a's consistency check failed too, see above). The food line's inverted AUROC is a single artefact:
**92 of the 111 food notes judged wrong say "none visible"**, written with high confidence.
I checked two strips by eye: one is plainly false ("none visible" while a tomato is cut on the
board), one is strict (herbs and eggs in view, the person at the laptop). The cause is the prompt:
the food line asks only about "the food in the pan or bowl" and says to write "none visible"
otherwise, a leftover from the egg-doneness phase. "None visible" is 38–46 % of all food notes in
every run since dev06b. → **E38**.

## E38 — A food line not limited to the pan or bowl (2026-11-16, done: adopted)

Found by E32b. Variant `food_any` = `verb_list` with the food line changed to "name the food the
hands are working with, or else the food in the pan or bowl, and how it looks (colour, texture,
how cut or cooked). Write none visible only if no food can be seen at all." Nothing else changes.
Run `dev38` on all of dev, claims memory, compared with `dev37a_cl1` (K2 v2).

Rule (set before): adopt if local judge food correct rises ≥ 5 points over 57 % and action wrong
does not rise by more than 3 points (10 %), recall lift is not more than 2 points lower (+28) and
local understanding is not ≥ 5 points lower (46 %). Also reported: the share of "none visible".
Caveat: the judge has not been checked against the author on food (the 56 labels are on actions).
`scripts/queue_weekend12.sh` (after E36b).

**Result (2026-11-16): adopted.** All of dev, claims memory, vs K2 v2 (`dev37a_cl1`):

| | K2 v2 | E38 `dev38` | Rule |
|---|---|---|---|
| Food notes "none visible" (all calls) | 46 % | **20 %** | – |
| Food correct (local judge, entry level) | 57 % | **77 %** | ≥ +5 ✔ |
| Action wrong | 10 % | 13 % | ≤ +3 ✔ (at the limit) |
| Recall lift (verb / food / both named) | +28 (68 / 61 / 44 %) | +26 (75 / 60 / 45 %) | ≥ −2 ✔ |
| Understanding (local reader) | 46 % | **48 %** (40–56 %) | ≥ −5 ✔ |
| Now (what is happening) | 34 % | **50 %** | – |

Where the food gain comes from: "none visible" judged wrong 92 → 30 entries; named food stays as
true while there is more of it (wrong 19 / 137 → 26 / 214 named entries). The `now` questions
gain most (+16): the food the hands hold is what a "what is happening" question asks about.
Anchoring unchanged (Thing line parsed 86 vs 89 %, `= new` 15 vs 14 %). Side effect: 28 % of food
lines end in the Thing line's registry pointer ("fresh and crisp = 3"; 2.5 % before), now stripped
when memory is built (`memory._clean`, E38b re-scores `dev38_clean`). Caveat: the judge's food
verdicts are not checked against the author (the 56 labels are on actions); I read four named food
notes and their judge descriptions, all plausible. (`results/e20_note_truth_dev38_…`,
`results/runs/dev38/understanding.Lqwen359bmlx4bit.md`, `data/runs/e38_recall.log`)

**K2 v3 = `food_any` observer + `anchor_names2` + claims memory (+ pointer strip).**

**E38b (pointer strip, `dev38_clean`, offline rebuild):** recall lift +26 (unchanged), local
understanding 46 % (35–55 %) vs 48 %: within the local reader's noise. Judge: food correct 77 %
(same), action wrong 15 vs 13 % (only the food text changed: judge noise). Nothing measurable;
the strip is **kept** because the memory text is cleaner for Fusion and the reader.

## E37d — Four moments in one image: does the 4B read the verb from motion? (2026-11-16, done: not adopted)

The adopted observer (`food_any`) sees one frame, so "holding a tomato" is all it can say while
chopping (E31). IG-VLM [T83] tiles video frames into one grid image and gets zero-shot video QA
from an image VLM at one image's token cost. Variant `grid4`: the frames nearest t − 3, t − 2,
t − 1 and t s, each at half size, in a 2×2 grid of one frame's size (`vlm._tile`, runner
`bench._with_history`); the prompt says the grid is in reading order, bottom right = now, use the
earlier moments for the action, describe food and thing as they are now. Everything else as
`food_any`. Run `dev37d`, all of dev, vs `dev38_clean`.

Rule (set before): adopt if the verb is named for ≥ 5 points more steps (75 %) **or** action wrong
falls by ≥ 3 points (13 %), with food correct not more than 5 points lower (77 %), recall lift not
lower by more than 2 (+26) and local understanding not ≥ 5 points lower. Also reported: seconds per
call. Risk: half-size tiles lose the food detail that E38 just gained.
`scripts/queue_weekend14.sh` (after E38b).

**Result (2026-11-16): not adopted.** All of dev, vs `dev38_clean`:

| | `dev38_clean` | `dev37d` (grid) | Rule |
|---|---|---|---|
| Verb / food / both named | 75 / 59 / 45 % | 62 / 52 / 36 % | verb ≥ +5 ✘ |
| Recall lift | +26 | **+16** | ≥ −2 ✘ |
| Action wrong (local judge) | 15 % | **11 %** | ≤ −3 ✔ |
| Food correct | 77 % | 74 % | ≥ −5 ✔ |
| "holding" share of calls | 27 % | 18 % | – |
| Median s / call | 2.5 | 2.6 | – |

The grid does show motion: "holding" falls, cutting / stirring rise, and fewer action notes are
wrong. But it loses brief actions: per verb family, steps named fall for add 74 → 61 of 93,
heat 13 → 0 of 37, crack 12 → 8 of 14, while cut (42) and mix (21–22) are unchanged. Four moments
over 3 s favour the dominant, ongoing motion (cutting, stirring) and lose a one-second pour or
crack; half-size tiles also cost some food (59 → 52 % named). The "or" condition is met, but the
recall loss is five times the limit. A shorter span (t − 1 s … t) or two frames side by side may
keep brief actions; not run, because E37b's verb head showed the 4-frame gain is small too
(`results/e37_verb_head.md`). Cost per call almost unchanged (one image's tokens, as [T83] says).
Local understanding 47 % (42–53 %) vs 46 %: no different overall, but *when* questions within
±10 s fall 19 → 11 % and ±30 s 32 → 17 %, the same loss of brief, datable actions seen in recall.
(`data/runs/e37d_recall.log`, `results/e20_note_truth_dev37d_…`,
`results/runs/dev37d/understanding.Lqwen359bmlx4bit.md`)

## E34 — Does anchoring make the notes more true? (2026-11-16, done: no, it costs food truth)

The author's idea (AUTHOR_REVIEW §8): once K2 knows "this is bowl-1", the description can be held
to what bowl-1 is. Measured as: the adopted observer (`food_any`, menu of known things + Thing
line) against the same prompt with no menu and no Thing line (`food_noanchor`); run `dev34`, all of
dev, vs `dev38_clean`. Read: local judge food correct and action wrong, recall lift, local
understanding, identity questions (E30, expected near 0 without items).

Rule (set before): this is a question, not an adoption; anchoring stays for identity either way.
"Anchoring makes notes truer" if food correct or action wrong is ≥ 5 points better with it;
"costs truth" if ≥ 5 points worse (then the menu should move out of the observer and into code,
E35); otherwise no effect on truth. Note the earlier evidence: E21 (menu with states) made the 4B
echo old states (frozen 20 %), names-only menu 3 %.
`scripts/queue_weekend15.sh` (after E37d).

**Result (2026-11-17): the menu costs food truth.** All of dev:

| | With anchoring (`dev38_clean`) | Without (`dev34`) |
|---|---|---|
| Food correct (local judge) | 77 % | **83 %** |
| Food wrong: "none visible" / named food | 29 / 28 | 20 / 20 |
| Action wrong | 15 % | 12 % |
| Verb / food / both named; recall lift | 75 / 59 / 45 %; +26 | 68 / 62 / 46 %; +26 |
| Understanding (local reader) | 46 % | **51 %** (47–55 %) |
| Words per food note | 8.5 | 7.4 |

By the rule, anchoring "costs truth" (food +6 points better without it; action +3, understanding
+5, a lean on the local screen). Several of the wrong food notes with anchoring describe a known
thing that is not being handled ("chopped green herbs on cutting board" while the person opens a
drawer): the menu pulls the description towards things seen earlier, the opposite of the author's
hope. Caveat: different runs → different segments; at n = 268 a 6-point gap is about 1.7 standard
errors. Anchoring stays for identity; the follow-up moves identity out of the prompt (E34b).

### E30b — identity scored by code, without the reader (2026-11-17)

E30's reader-scored identity fell from 84 % (`dev37a_cl1`) to 46–50 % (`dev38`, `dev38_clean`).
Reading the answers: 4 of `dev37a_cl1`'s 10 correct "different" answers were "no bottle / plate is
mentioned", and `dev38`'s registry gave different ids (drawer-2 vs drawer-1) yet the reader answered
"unknown". With 11 "different" questions the reader's habits decide the score. `scripts/
e30b_identity_code.py` answers from the items track: noun-matched ids within ±4 s of both times;
same id → same, both present with no shared id → different, else unknown
(`results/e30b_identity_code.md`):

| Run | Balanced (answered) | Same recall | Different recall | Unknown |
|---|---|---|---|---|
| dev21n (the audited run, links look-alikes) | 48 % | 95 % | **0 / 11** | 1 % |
| dev21c (`anchor_names2`) | 92 % | 84 % | 8 / 11 | 12 % |
| dev37a_cl1 (verb list) | 77 % | 54 % | 6 / 11 | 39 % |
| dev38 / dev38_clean (food_any) | 90 % | 49 % | 6 / 11 | 47 % |
| dev34 (no anchoring) | – | 0 % | 0 / 11 | 100 % |

Validation: the audited run gets 0 / 11 "different" right, as the author's audit found. **E38 does
not hurt identity** (90 vs 77 % on answered questions). What changed since the verb list (E37a) is
coverage: its Thing line names drawers and bottles less often (unknown 12 → 39–47 %). At ±8 s the
order is the same (dev21c 86, dev38 83, dev37a_cl1 71 %). E30b replaces E30 as the identity measure.

## E34b — Thing line without the menu: code owns identity (2026-11-17, done: not adopted)

Variant `thing_nomenu`: `food_any`'s Food and Action lines, a Thing line that only names the thing
("blue bowl: plastic, on the counter"), no menu. Every Thing goes through the registry's
deterministic matcher (same head noun after aliases, no colour / material conflict, storage things
only with a shared attribute or within 10 s). Run `dev34b`, all of dev.
Rule (set before): adopt over `food_any` if food correct is ≥ 4 points above `dev38_clean` (77 %),
action wrong not higher, recall lift not lower by > 2, understanding not ≥ 5 lower, and E30b
identity not worse (balanced on answered ≥ 80 %, different ≥ 6 / 11). `scripts/queue_weekend16.sh`.

**Result (2026-11-17): not adopted, it fails on food truth and on identity.** All of dev:

| | Menu + Thing (`dev38_clean`, K2 v3) | No menu, no Thing (`dev34`) | Thing, no menu (`dev34b`) |
|---|---|---|---|
| Food correct (local judge, n = 269) | 77 % | 83 % | 77 % (rule: ≥ 81 %) |
| Action wrong | 15 % | 12 % | 12 % |
| Verb / food / both named; recall lift | 75 / 59 / 45 %; +26 | 68 / 62 / 46 %; +26 | 70 / 61 / 46 %; **+27** |
| E30b identity, balanced on answered | 90 % | – | **71 %** (rule: ≥ 80 %) |
| E30b "different" right | 6 / 11 | 0 / 11 | **3 / 11** (rule: ≥ 6) |
| E30b unknown | 47 % | 100 % | 40 % |
| Understanding (local reader) | 46 % | 51 % | 46 % (37–55 %) |

Two readings. (1) The food cost is the **Thing line**, not the menu: asking for a Thing at all
brings food truth back to 77 %, with or without the list; the observer's attention goes to the
thing it must name. (2) The menu does **real identity work**: without it the code matcher links
look-alikes by name (same head noun, no colour stated) and gets 3 / 11 "different" right instead of
6 / 11. Identity cannot move entirely into code with the current matcher; it needs appearance
(E35). K2 v3 stays. Judge: `results/e20_note_truth_dev34b_*Lqwen*.md`; identity:
`results/e30b_identity_code.md`; recall: `data/runs/e34b_recall.log`.
## E44 — Multimodal retrieval of K1 steps: the frame against the step text (pre-registered 2026-11-18)

**Why.** Author (2026-11-18, from the PIC research): "for k1 we use a multimodal encoder to create
embeddings that represent it, so when receiving the output from the model in k2 we can compare to which
of the steps the embedding is closer, RAG-like". The *text* version (K2's note vs K1's phrases, one
cosine) was FU2 arm A: precision 15 %, coverage 14 % — the notes reuse K1's verbs on non-K1 steps. The
*cross-modal* version was planned in `Notes/13` ("step recognition … zero-shot action prompts on the same
CLIP / SigLIP 2") and never run: K1's step phrases and the frame in one image-text space, nearest step
per second, no K2 words and **no training on the recipe** (E39 / FU9b showed trained heads do not move to
unseen recipes; a text query does by construction). E04 found SigLIP 2 zero-shot useless for egg
*state*; steps are coarser (hands, bowl vs pan), so the question is open.

**Design.** `scripts/fusion/e44_retrieval.py`. Encoders: SigLIP 2 So400m and CLIP ViT-L/14 (the two with a
text tower; 1 fps dev frames in `data/emb1/`). K1 text = FU2's phrases (`k1/data/k1/graph.final.json`
action phrase + variants, node → class by FU2's table), template "a photo of someone {phrase}."; class
score = max cosine over its phrases. Arms: **(a) zero-shot**: softmax over the 7 dev K1 classes of
cosine × the encoder's fixed logit scale (CLIP 100, SigLIP 10; not tuned) plus one `other` logit b fitted
leave-one-video-out (grid, per-second accuracy on the other 13 videos); **(b) prototypes**
("multimodal K1": each class also has example frames): class centroid of the other 13 videos' frames,
same softmax; **(c)** mean of (a) and (b) logits. Posteriors → FU9's tracker unchanged (`fu9_soft.py`
head `post:`; β = 1, DAG lag 32 s and online), same measures and FU4 synthetic detection.
**Rules (fixed before).** (a) is a *usable recipe-agnostic step sensor* if DAG lag 32 s K1-step calls
right ≥ 43 % (FU3b, K2's words + LLM matcher) with non-K1 calls given a step ≤ 23 %. (b) / (c) are
compared with FU9's trained heads (DINOv2 56 %, EUPE 50 %); (c) is adopted over (b) only if ≥ + 3 points.
Expected: (a) not met (E04), but by how much is the useful number for K1's design.

**Run note (before any tracker result).** The pre-registered `other` fit (plain per-second accuracy)
is degenerate: 70 % of dev seconds are `other`, so every fold picks "always other" (K1-step seconds
right 0–11 %). Refit on **balanced accuracy** (the criterion FU9's class-balanced heads use) — a
post-hoc correction, both runs kept in the log (`data/runs/e44_*`).

**Result (2026-11-18, `scripts/fusion/e44_retrieval.py`, `results/fusion/e44_retrieval_{siglip2_so400m,clip_l14}.md`,
tracker `results/fusion/fu9_soft_{enc}_{enc}_{a,b,c}.md`). Rule (a) not met; (b) / (c) not usable.**

| Encoder, arm | top-1 of the 7 K1 classes on K1-step seconds (chance 14 %) | DAG lag 32 s K1-step calls right | non-K1 given a step |
|---|---|---|---|
| SigLIP 2, (a) zero-shot text | **35 %** | 21 % | 38 % |
| SigLIP 2, (b) prototypes | **62 %** | **65 %** | 99 % |
| SigLIP 2, (c) mean | 59 % | 64 % | 96 % |
| CLIP L/14, (a) | 31 % | 16 % | 17 % |
| CLIP L/14, (b) | 50 % | 51 % | 99 % |
| Rule / FU3b words / FU9 DINOv2 head | – | ≥ 43 % / 43 % / 56 % | ≤ 23 % / 18 % / 8–11 % |

Readings. (1) The cross-modal query carries real step signal with no training (35 % of 7 vs 14 %
chance; K2's words through MiniLM, FU2 arm A, 14 % coverage) but too little to track. (2) Frame
prototypes ("K1 with example frames") are the best step *discriminator* so far (SigLIP 62 % per
second, 65 % tracked — FU9's trained DINOv2 head 56 %), **but the design has no model of `other`**:
one constant logit cannot say "nothing of the recipe", so 96–99 % of non-K1 time gets a K1 step and
detection is unusable. That is a flaw in the design, not a finding about the encoder → E44b.

### E44b — retrieval with a learned "nothing of the recipe" (pre-registered 2026-11-18, before running)

Same as E44, but `other` gets its own frame prototypes: k-means (k = 8, seed 0) of the training videos'
`other` seconds (between steps and non-K1 steps; leave-one-video-out), `other` logit = max cosine over
the 8 × scale; no fitted constant. Arms **(a′)** K1 step text + `other` prototypes (the K1 side stays text;
the background model can be learned offline from any kitchen video), **(b′)** step prototypes + `other`
prototypes. SigLIP 2 and CLIP. Same tracker and rule as E44: usable if DAG lag 32 s K1-step calls right
≥ 43 % with non-K1 given a step ≤ 23 %; (b′) also against FU9's DINOv2 head (56 %, 8–11 %).
Then **E44c** (author, 2026-11-18: "maybe better to use the encoder of the model we use?"; refined
before running, after E44b): two encoders, 1 fps dev frames, after FU10b frees the GPU.
(1) **Qwen3.5 4B's own vision tower** (K2's observer; mean-pooled merged patch features via mlx-vlm):
FU9's trained head (the arm that worked in E44b) and (b′). Practical point: the observer already
encodes the frame it is called on, so a head on these features would need no second image encoder on
the device. (2) **Qwen3-VL-Embedding-2B** [T183] (same family, trained for image–text retrieval): arms
(a) zero-shot text, (b′), FU9 head. *Rules:* as E44 for (a); a trained head on (1) or (2) is *as good as
SigLIP 2* if DAG lag 32 s right ≥ 61 % − 3 with non-K1 given a step ≤ 11 % + 3 (FU9 head on SigLIP 2).

**E44b result (2026-11-18, same files, section "E44b"; tracker `fu9_soft_{enc}_{enc}_{a2,b2}.md`). Not met.**
(a′) never names a step (0 % of K1-step seconds, SigLIP and CLIP): text–frame cosines (SigLIP ≈ 0.12,
the fitted logits above) sit far below frame–frame ones (≈ 0.7) — the image–text *modality gap*
[T182] — so one softmax cannot mix a text query with image prototypes. (b′) per second: SigLIP 47 % of
K1-step seconds and 78 % of `other` seconds right (balanced 45 %), but tracked (β = 1, lag 32 s) only
**15 %** right at 1 % false steps (CLIP 20 % / 5 %): softmaxed cosines are not calibrated likelihoods, so
the tracker stays in `other`.

**Reference, not pre-registered for this encoder:** FU9's trained head (logistic, class-balanced,
leave-one-video-out) on the same SigLIP 2 features (`results/fusion/fu9_soft_siglip2_so400m.md`):
argmax 53 % of K1-step seconds, **DAG lag 32 s 61 % right, 11 % non-K1 given a step** (FU9 DINOv2 56 % / 8–11 %,
EUPE 50 %; FU9's rule ≥ 53 % / ≤ 23 % would be met). Detection still not (best recall ≤ 60 s 25 %).
Exploratory: SigLIP 2 was a listed FU9 encoder but not its primary; no adoption without the author's
blind check (`fu9_review.html` covers DINOv2).

**Reading for K1 (author's RAG idea).** Build the K1 index offline, as the author proposes, but from
*example frames*, not step text, and put a small calibrated head over it (a trained logistic per class
= FU9) instead of nearest-neighbour cosines: text queries carry a little signal (35 % of 7), frame
prototypes discriminate well (62 %), and only the trained head also models "nothing of the recipe".
For an unseen recipe this needs example frames of its steps (E39: verbs alone do not transfer).

**E44c (1) result (2026-11-18, `scripts/e44c_qwen_embed.py` → `data/emb1/qwen35_4b_vis/`, `queue_week4.sh`;
`results/fusion/fu9_soft_qwen35_4b_vis.md`, `e44_retrieval_qwen35_4b_vis.md`, `fu9_soft_qwen35_4b_vis_qwen35_4b_vis_b2.md`).
Not met, narrowly.** Qwen3.5 4B's own vision tower (mean-pooled merged patches, 2560-d), 1 fps, 14 dev videos:

| Features, arm | per-second argmax right on K1-step seconds | DAG lag 32 s K1-step calls right (β = 1) | non-K1 given a step |
|---|---|---|---|
| Qwen3.5 vision, FU9 head | 51 % | **55 %** (β = 0.25: 50 %) | **7 %** (5 %) |
| Qwen3.5 vision, (b) prototypes | 54 % | – | – |
| Qwen3.5 vision, (b′) + `other` prototypes | 36 % | 0 % (tracker never leaves `other`) | 0 % |
| SigLIP 2, FU9 head (reference) / rule | 53 % | 61 % / ≥ 58 % | 11 % / ≤ 14 % |

Readings. (1) The observer's own encoder is 3 points short of "as good as SigLIP 2" on right calls but
gives the fewest false steps of any tracker so far (7 %; DINOv2 8–11 %). Per-second it is level with
SigLIP (51 vs 53 %). (2) (b′) collapses as with SigLIP / CLIP (E44b: uncalibrated cosines). (3) Cost:
vision tower 244 ms per frame on the Mac (median). The "no second encoder" point holds only at the
observer's call times (≈ every 4 s after the gate); a 1 fps head needs ~3 extra tower passes per call,
≈ 0.7 s of the 4 s cycle — affordable, but not free. Not adopted; (2) Qwen3-VL-Embedding-2B next.

**E44c (2) set-up (fixed before running).** Loaded through sentence-transformers' own modules as the
model repo's `modules.json` lists (last-token pooling, L2 norm; the repo's `scripts/` wrapper is read, not
run), fp16 on MPS, default image resolution (≤ 1.31 MP). Frames with the default prompt
("Represent the user's input."); K1 phrases with the instruction "Retrieve the video frame that shows this
cooking step." (the model card recommends a task instruction on the query side); logit scale 10 as SigLIP.
Arms (a), (b), (b′) via `e44_retrieval.py qwen3vl_emb2b`, FU9 head via `fu9_soft.py qwen3vl_emb2b`; rules as above.
Smoke (`data/runs/e44c2_smoke.log`, 10 frames, 640 × 360): 2048-d unit vectors, **≈ 530 ms per frame** on MPS (2.2 × the Qwen3.5 tower). Full run `queue_week5.sh`.

**E44c (2) result (2026-11-18, `queue_week5.sh`; `results/fusion/e44_retrieval_qwen3vl_emb2b.md`,
`fu9_soft_qwen3vl_emb2b{,_qwen3vl_emb2b_a,_qwen3vl_emb2b_b2}.md`; full run 549 ms per frame median).**
Tracker counts now printed exactly (`fu9_soft.py`, calls right / 485, non-K1 given a step / 1341):

| Qwen3-VL-Embedding-2B, arm | top-1 of 7 / per-second | DAG lag 32 s right (β = 1) | non-K1 given a step | Rule | Verdict |
|---|---|---|---|---|---|
| (a) zero-shot text | **44 %** of 7 (SigLIP 35 %) | 31 % | 28 % | ≥ 43 % / ≤ 23 % | not met |
| (b) prototypes | 65 % of 7 | – | – | – | (no `other` model, as E44) |
| (b′) prototypes + `other` prototypes | 51 % / 78 % `other` | **47.8 %** (232) | **2.5 %** (34) | ≥ 43 % / ≤ 23 % (E44b) | **met** |
| FU9 head | 56 % | 57.5 % (279) | 8.8 % (118) | ≥ 57.6 % / ≤ 14.4 % (SigLIP 2 60.6 / 11.4 − / + 3) | **not met** (by 1 call) |

(The rounded table first read 58 % for the head — the exact count is below the bar; recorded as not met.)
Detection on FU4's synthetic deviations still not met for any arm (best recall ≤ 60 s 24 %).

Readings. (1) The **author's RAG design works with a retrieval-trained encoder**: an offline index of
example frames per K1 step plus frames of "nothing of the recipe", matched by cosine, no trained
classifier, tracks the step better than K2's words + LLM matcher (FU3b 43 % right, 18 % false) with
the fewest false steps of any tracker (2.5 %). With SigLIP 2 / CLIP the same arm stayed in `other`
(15 / 20 %, E44b): the retrieval-trained embedding's cosines are well enough spread to act as
likelihoods. (2) Zero-shot text is the best so far (44 % of 7) but still not trackable — the modality
gap again. (3) A trained head on this encoder is level with SigLIP 2 (57.5 vs 60.6 %), not better.
(4) Cost 549 ms per frame — 1 fps fits the 4 s cycle only beside the observer if both share the GPU
for ≈ 2.2 s of every 4 s; not yet checked as a live pipeline.
**Claimed gain → blind author check** `results/fusion/e44c_review.html` (41 clips where the (b′) tracker
and the word tracker disagree; the dataset's annotation as third option; built by
`scripts/fusion/fu9_review.py qwen3vl_emb2b post:data/e44_post/qwen3vl_emb2b_b2 e44c_review`). Not adopted
before that check.

## E44d — Retrieval and trained head together (pre-registered 2026-11-18, before running; CPU)

**Why.** On Qwen3-VL-Embedding-2B the two E44c arms sit at opposite corners: the trained head names
more steps (57.5 % right, 8.8 % false), the retrieval index (b′) makes fewest false steps (47.8 %, 2.5 %).
FU6b: alerts need a sensor that is both right more often and rarely false. **Design.** Per second,
the normalised geometric mean of the two posteriors (equal weights, fixed; `fu9_soft.py qwen3vl_emb2b
ens:data/e44_post/qwen3vl_emb2b_b2`), same tracker and measures. **Rule (fixed before).** Useful if
DAG lag 32 s (β = 1) right ≥ 55 % with non-K1 given a step ≤ 5 % (a corner neither arm reaches); FU4's
detection rule reported as always.

**Result (2026-11-18, `results/fusion/fu9_soft_qwen3vl_emb2b_ens_qwen3vl_emb2b_b2.md`). Not met.** DAG lag 32 s:
56.9 % right (276 / 485), **7.2 %** false (97 / 1341) — between the two arms, not in the corner (≤ 5 %).
Detection: the closest any sensor has come to FU4's rule — DAG online, once per step: recall ≤ 60 s **36 %**,
precision 66 %, 0.17 false alerts / 10 min (rule ≥ 50 %, ≥ 70 %, ≤ 1); previous best 33 % (FU9 DINOv2, precision 29 %).
(First run overwrote the (b′) results file, both named after the posterior folder; restored from git,
`fu9_soft.py` now names ensemble outputs `_ens_`.)

## FU11 — Was the prerequisite actually seen? A duration check for order / omission alerts (pre-registered 2026-11-18, before running; CPU)

**Why.** Every sensor so far misses FU4's detection rule (best E44d: 36 % recall ≤ 60 s, precision 66 %).
The DAG tracker can pay the small start cost δ and pass through a deleted parent step in a second or
two, so "a step started before its parents were done" rarely fires. Literature (search 2026-11-18):
PrISM-Observer reasons about step durations and flags forgotten steps [T100]; GTG2Vid drops steps by a
cost tied to the step's best evidence [T96]; AMNAR tolerates single mislabels [T102]; with predicted steps
every published online detector loses most of its precision (DTGL 75.9 → 53.5 F1 [T90], PREGO [T88]).
**Detector `dur`** (`fu9_soft.py`, env `FU11=1`): child onset = first second the online DAG marginal of
step c reaches θ = 0.5; at that second, for each parent p of c (K1 REQUIRES), evidence seconds
E_p = Σ_{t ≤ onset} P_head[t, p] (the per-second posterior, not the tracker, so a hallucinated pass
through p does not count); alert if any E_p < ρ · d̄_p, d̄_p the parent's mean duration on the training
videos (leave one video out). Once per step by construction. **Primary (fixed before):** ρ = 0.3, β = 1,
E44d's ensemble posteriors (Qwen3-VL-Embedding-2B); also reported: ρ = 0.15 / 0.5, the trained head
alone and FU9 DINOv2. **Rule:** FU4's (recall ≤ 60 s ≥ 50 %, ≤ 1 false alert / 10 min, precision ≥ 70 %).
Synthetic deviations as FU4 (deletions and swaps on 13 K1-clean videos); only the primary decides.

**Result (2026-11-18, `results/fusion/fu9_soft_{qwen3vl_emb2b_ens_qwen3vl_emb2b_b2,qwen3vl_emb2b,dinov2_l14}_fu11.md`). Not met.**

| Sensor | ρ = 0.15 recall ≤ 60 s / precision | **ρ = 0.3** | ρ = 0.5 | false alerts / 10 min at ρ = 0.3 |
|---|---|---|---|---|
| E44d ensemble (**primary**) | 6 % / 67 % | **25 % / 63 %** | 34 % / 52 % | 0.17 |
| Qwen3-VL head | 18 % / 65 % | 30 % / 41 % | 48 % / 43 % | 0.39 |
| FU9 DINOv2 head | 12 % / 41 % | 21 % / 35 % | 39 % / 38 % | 0.35 |

The duration check alerts sooner (median 6–9 s after the child starts, vs 12–38 s) but trades recall for
precision along the same curve as the DAG detector; the primary is below E44d's own DAG online detector
(36 % / 66 %). Reading: the misses are not the tracker passing through a deleted step cheaply — the
parent's *evidence* is also there, because the head fires the parent's class on look-alike seconds
(crack ↔ mix, heat ↔ cook share pan and bowl views). Checked on the primary
(`scratchpad` diagnostic, numbers here): of 46 deletions, the deleted parent still has ≥ ρ · d̄ evidence
in 31 (median 25 evidence-seconds vs a 15 s bar), the child's class fires before the edit in 11, and the
child never becomes confident in 8; of 21 swaps, 13 have the parent's evidence above the bar. The limit is the per-second sensor, as T90 found for
predicted steps; the alert rule is not the bottleneck.


## E175 — *When* by a recipe-free rule on the log: the step's verb class and nouns matched to the ACTION entries (pre-registered 2026-11-25, before running; CPU)

**Why.** E174: the recipe-free ACTION log has an entry of the step's verb class within 5 s of 17 of 33 onsets, but the
9B reader dates only 9 of 26 (Part B). If the loss is the reader mapping the step's words to the log, a plain matching
rule should date more of them (an L2-style check of the reader).
**Design** (`scripts/e175_when_match.py`; no model). For each *when* question: the step text's verb class (E174's
classes) and its nouns (words of ≥ 3 letters, no numbers or stop words); among `dev38_clean`'s ACTION entries of that
class, the one sharing the most nouns with the step (ties: the earliest); its start is the answer. No class entry, or a
step verb outside the classes: the K2 v3 reader's answer (`bitsw`). Recipe-free: it uses the question's words and
generic verb classes, no step list. Scored as E174 against the author's onsets (Part B primary).
**Rule (fixed before).** The rule dates better than the reader if it has more hits at both 3 and 10 s on Part B with
sign-flip p < 0.05 at 10 s (E174's reading); otherwise not shown.
**Disclosure.** E174's L1 counts (entries near onsets) are known; which entry this rule picks is not.

**Result (2026-11-25, `results/understanding/e175_when_match.md`): not met.** The rule answered from the log for 30 of 42
(the reader for the rest). Part B: within 3 s 2 vs the reader's 4, within 10 s 6 vs 9 (median signed −7.3 s vs +0.6 s);
videos 0 / 3 / 10, p = 0.25. All 42: 11 vs 16 within 10 s. The log has several entries of the same verb class per step
(cutting, stirring), and the best noun match is often an earlier one: the reader chooses better than this rule. So
E174's L1 hit (an entry near the onset) does not mean the log alone dates the step; the choice among similar entries is
the open part, for the recipe-free log as for the fine log.

## E214: E200's skip rule on the proposed look (pre-registered 2026-12-05, before running; CPU)

**Why.** The author: less computing. E209 to E213: no lighter model or lighter look keeps the result; looking less often
does save GPU. E200 (one frame): skipping looks whose view barely changed, with a look at least every 4 s, beat dropping
looks evenly (frozen on P03, confirmed on P04).
**Design** (`scripts/e214_skip_new_look.py`). E200's frozen rule unchanged (thumbnail change, 50 % target, G 4 s) on
E204's looks (two frames + definitions, every 2 s), all 39 dev videos; against evenly dropping the same number of looks
per video. Reported: all looks, every other look, GPU share (kept looks × median look ÷ video length), 1 s.
**Rule (fixed before).** The skip rule carries over to the proposed look if skip − evenly in F1 above chance at 3 s has
an interval above 0.
**Result (2026-12-05): not met at 3 s; met at 1 s (descriptive).** `results/understanding/e214_skip_new_look.md`,
objective. The rule keeps 70 % of the looks (GPU share 63 % against 90 % for every look on the 2 s grid). Above chance at
3 s: all looks 0.132, skip rule 0.132, evenly the same number 0.124, every other look 0.114. Skip − evenly +0.008
(−0.002 … +0.018) at 3 s, +0.013 (+0.007 … +0.018) at 1 s. Not registered, descriptive: skip − all looks +0.000
(−0.008 … +0.009); skip − every other look +0.018 (+0.008 … +0.029). On the proposed look the skip rule keeps the full
score with 30 % fewer looks; E215 tests it live.

## Observer-bottleneck programme (author 2026-12-05)

**Why (author).** "Research and experiment until we have fixed that bottleneck; the focus here is fixing everything
around K2. If the bottleneck becomes computing or having a better model, that's okay; it must be clear that that's the
biggest bottleneck for sure and that the rest we have worked on to the maximum possible." The bottleneck (E201, E208's
audit of E207): the schedule loses 0 % of the actions, memory 8 to 13 %, the observer 60 to 75 %; take and put are
78 % of the actions and are named during them on 26 % and 9 % of the looks (E204). Compute is reported for every arm
but no longer limits a rule (author: accuracy first; the lighter option is reported beside it).
**Plan, in this order on the GPU** (each pre-registered below; smoke tests first in `queue_week134.sh`, which replaces
`queue_week132.sh` / `queue_week133.sh` before either started any work):
E218 (CPU, learned gate), E219 (CPU, E208's 14 finished videos), E217 (look back), E221 (yes / no questions), E220
(hand zoom), E216 (swap the observer), then E222 (the closing audit). A met fix is combined with the next ones (the
next experiment's baseline becomes the best form so far) and needs 2 of 3 wordings before adoption.
Smoke tests (2026-12-05, `queue_week134.sh`, 120 s of P03-20240216-084005): E217 48 kept looks per arm, 1.64 / 1.69 s; E221 61 looks, 1.98 s, both answers read on 100 %; E220 61 looks, 2.31 s. E221 and E220 stay against E204 as written (they run on the full 2 s grid, E217 on the skip rule's looks); met fixes are then combined in one run before E222 (pre-registered when known). Queue: `queue_week140.sh` (E217, E221, E220, E216), after the other sessions' jobs.

## E226: The 4B and V-JEPA 2 live on one GPU (pre-registered 2026-12-27, before running; GPU ≈ 13 h)

**Why.** E223 and E225 are met on saved looks every 2 s, where the classifier's time was free. Live, both share one GPU,
so there are fewer looks. This asks whether the gain survives that.
**Design** (`scripts/e226_live_vjepa.py`, `queue_week145.sh`). E207's live loop. After each 4B look at t, V-JEPA 2 reads
E223's clip (t − 2 s to t + 1.75 s, ready when the 4B's look ends), E223's rule corrects the verb, then the next look
starts. All 39 dev videos, on the wall clock, both models in one process. Smoke: 120 s, speed and form only.
**Rule (fixed before).** Met if (4B + V-JEPA 2 live − E207's 4B alone live) in F1 above chance at 3 s has a per-video
interval above 0. Reported: the same run without the correction, 1 s, GPU share, delay from frame to answer. If met, it is
proposed with E225, and still needs the author's blind page before it is claimed.

## E225: Does V-JEPA 2's gain hold with other wordings and observers? (pre-registered 2026-12-27, before scoring; CPU)

**Why.** E223 is met with one wording and one observer. Adoption needs 2 of 3 wordings, and the observer must stay
swappable. V-JEPA 2 never sees the prompt, so its saved labels can be joined to looks already saved.
**Design** (`scripts/e225_vjepa_carryover.py`). E223's labels and its rule unchanged, on E205's two other wordings and
E216's two other observers (newest look), each against its own looks alone, all at the same look times.
**Rule (fixed before).** The wording check is met if at least one of the two other wordings has a per-video interval above
0 at 3 s (with E223, 2 of 3). The swap check is met if both other observers do. Neither replaces the live form or the
author's blind page: E223's clip looks 1.75 s past the look, and the classifier and the 4B together need about 2.5 s a look.
**Result (2026-12-27): both checks met.** `results/understanding/e225_vjepa_carryover.md`, objective, above chance at 3 s:

| Looks | alone | + V-JEPA 2 | difference |
|---|---|---|---|
| wording 2 | 0.141 | 0.167 | +0.025 (+0.017 … +0.034) |
| wording 3 | 0.131 | 0.170 | +0.039 (+0.030 … +0.047) |
| Qwen3-VL 2B | 0.080 | 0.144 | +0.063 (+0.050 … +0.079) |
| Gemma 4 E2B | 0.050 | 0.078 | +0.027 (+0.019 … +0.035) |

With E223, 3 of 3 wordings. The 2B with V-JEPA 2 scores 0.144, about the 4B alone (0.132; not a planned comparison).
Scoring took 2.8 min of CPU during E224's smoke, so that smoke's speed is overlapped.

## E224: A 27B Qwen squeezed to 2 bits as the observer (pre-registered 2026-12-27, before running; GPU ≤ 18 h)

**Why.** E222 showed the observer is the biggest bottleneck, but the only bigger model tried (the 9B) was no better. The
author asked about newer Qwen models. Qwen3.8 27B exists as Ternary Bonsai 2.5 (2-bit, 8.6 GB, Apache 2.0), which the
installed mlx-vlm supports without outside code. It is a stronger check of "a bigger model fixes it" on this Mac.
**Design.** `scripts/e224_27b_observer.py`: E222's 9B arm with only the model name changed (E204's form: two 320 px frames
1 s apart, verb definitions, a look every 2 s), first 10 dev videos, against the 4B's saved looks on the same videos.
**Gate.** A 120 s smoke of the first video. The full run starts only if the model loads, the median look is ≤ 10 s and at
most half the looks have no action. If the gate fails, that is the result: not usable on 16 GB.
**Rule.** A stronger model helps if 27B − 4B in F1 above chance at 3 s has a per-video interval above 0. Take / put named
and seconds a look are reported beside it. Whatever the result, it is a ceiling check and not an adoption: a look slower
than 2 s cannot run live at this schedule.
**Limits fixed now.** Size, model generation (3.8 against 3.5) and compression (2 against 4 bits) change together, so a
failure does not show that the uncompressed 27B would fail. Queued as `queue_week144.sh` after `queue_week143`.
**Smoke (2026-12-27): gate passed narrowly.** 61 looks, median 9.90 s (limit 10), every look with an action, peak 10.9 GB of
memory. E225's CPU scoring overlapped 2.8 min of it. Full run started 16:39, about 17 h. Report PDFs built during its first minutes.
**Stopped 2026-12-27 19:48, no result yet.** After 2 of 10 videos (10.00 and 10.28 s a look) the Mac's GPU driver stopped a
computation for taking too long ("GPU Timeout Error") in the third video. That is itself a sign the model is at this Mac's
limit. No score was read. Change before resuming: each look is saved at once and the run resumes after a crash (up to 20
restarts, counted in the log); model, prompt, looks, videos and rule unchanged. The rest (≈ 15 h) runs after E226
(`queue_week146.sh`). If the restarts run out, E224 is recorded as not completed on 16 GB.

## E223: Meta's V-JEPA 2 as K2's take / put specialist (pre-registered 2026-12-27, before running; GPU ≈ 4 h)

**Why.** E222: the observer loses most actions, but a larger VLM of the same family does not name takes and puts better
overall; E221: the 4B's own yes / no places them poorly (AUROC 0.650 / 0.630). Something-Something v2 is made of short
clips of hands labelled by motion, and Meta publishes a video classifier trained on it (V-JEPA 2 ViT-L, 376 M
parameters, MIT license; found in the 2026-12-27 review of Meta's releases, `Notes/27`).
**Design** (`scripts/e223_vjepa_motion.py`). At each of E204's looks, 16 frames at 4 fps centred on the look (2 s before
to 1.75 s after: a live version answers 1.75 s later), the whole view at 256 × 256. Take = the head's labels starting
"Picking" or "Taking"; put = those starting "Putting". K2's rule, no threshold: if the 4B's verb is neither taking nor
putting and the classifier's top label is a take (put), the verb becomes taking (putting) with the same object. The
ready-made head is used as published: nothing is trained or tuned on HD-EPIC. All 39 dev videos, same memory rule.
Diagnostics: AUROC during takes / puts, take / put named, share of the GPU.
**Rule (fixed before).** Proposed if (with V-JEPA 2 − E204) in F1 above chance at 3 s has a per-video interval above 0.
A met result still needs the live form before adoption. The smoke test reads speed and output form only, no score.
**Result (2026-12-27): met; proposed, not adopted.** `results/understanding/e223_vjepa_motion.md`, objective.

| Arm | F1 3 s | above chance 1 s | above chance 3 s | take named | put named |
|---|---|---|---|---|---|
| E204 | 0.268 | 0.079 | 0.132 | 25.6 % | 9.0 % |
| + V-JEPA 2 | 0.366 | 0.113 | 0.172 | 33.6 % | 26.8 % |

With V-JEPA 2 − E204: +0.040 at 3 s (+0.029 … +0.052, sign-flip p < 0.001), +0.034 at 1 s (+0.026 … +0.043). First fix for
take / put that is met, after E217, E220 and E221. AUROC during the action: take 0.690, put 0.732 (the 4B's own yes / no:
0.650, 0.630). Cost: 0.65 s a clip, 32 % of the GPU at a look every 2 s, on top of the 4B's. Caveats: most takes and puts
are still not named; perfect verbs reach 0.417 (E222), so about 14 % of that gap is closed; the clip sees 1.75 s past the
look, which the 4B does not, so part of the gain may come from the extra video and not from the model; not yet live.

## E222: Closing audit: what still limits K2 after the programme (pre-registered 2026-12-05; GPU ≈ 6 h + CPU)

**Design.** (a) E201's stage-by-stage audit of the best form after E217 to E221 (and E216). (b) A ceiling for the model:
Qwen3.5 9B (MLX 4-bit, cached) in the same best form on the first 10 dev videos, against the 4B on the same 10.
(c) A ceiling for the rest: the memory and scoring fed perfect verbs at the looks (the narrated class at each look)
on the same schedule, which bounds what any observer could reach with K2's schedule and memory.
**Details fixed 2026-12-05 (`scripts/e222_closing_audit.py`, before any of the programme's results).** (b) `qwen35_9b_mlx4` (mlx-community/Qwen3.5-9B-MLX-4bit, cached) on the first 10 dev videos in E204's form unless a later fix is met, in which case the form is extended before (b) runs and the change is recorded here. (c) Perfect verbs: at each look, the narrated action under it (start ≤ look ≤ max(end, start + 0.5 s)) gives its class's observer verb ("other" when no action is under the look); the object words are the observer's own; same memory rule (no minimum) and scoring.
**Reading (fixed before).** The observer is "the biggest bottleneck for sure" if (c) − best form is larger than
every loss left in the schedule and memory stages of (a); it is model-bound (not prompt-bound) if the 9B's gain on
take / put (b) is larger than the last met pipeline fix's gain. Both are reported with intervals.
**Before running (2026-12-07, after E217, E220 and E221; E216 still running).** No fix of the programme was met, so no
combination run is needed and (b) runs in E204's form, unchanged. "The last met pipeline fix" is therefore E204 (the
verb definitions, +0.032 F1 above chance at 3 s over two frames); the model-bound reading compares the 9B − 4B difference
in F1 above chance at 3 s on the 10 videos (with its interval) against +0.032, and reports take / put named for both.
Queued as `queue_week142.sh` after `queue_week140` (a 120 s smoke of the 9B first; a smoke failure stops the 9B arm).
**Result (run 2026-12-09, recorded 2026-12-27): the observer is the biggest bottleneck (met); model-bound: not met.**
`results/understanding/e222_closing_audit.md`, objective.

| Stage that loses an action | E204's form | perfect verbs at the same looks |
|---|---|---|
| schedule | 0.0 % | 0.0 % |
| observer | 61.6 % | 26.9 % |
| memory | 12.7 % | 24.0 % |
| hit | 25.8 % | 49.0 % |

(1) Perfect verbs raise F1 above chance at 3 s from 0.133 to 0.417 (+0.283, +0.257 … +0.309; raw F1 0.268 to 0.644), more
than the 12.7 % left in memory and the 0 % in the schedule: the observer is the biggest bottleneck. (2) The 9B (4-bit,
3.16 s a look) on the first 10 videos is not better: 0.144 against 0.170 (−0.026, −0.058 … +0.002), against the +0.032
needed. It names more puts (33.4 % vs 11.0 %) and fewer takes (14.5 % vs 31.1 %). So the loss is in the observer's step,
but "a bigger model fixes it" is not shown: only one larger model, of the same family, at 4 bits, on 10 videos, was
tried. This corrects E221's reading ("the loss is in the model"). (3) With perfect verbs, memory becomes the next limit
(24.0 % of actions), and 26.9 % have no matching look because one look names one action. F1 differences and shares of
actions are different units; the comparison follows the rule as written.

## E221: Two yes / no questions about taking and putting in each look (pre-registered 2026-12-05, before running; GPU ≈ 12 h)

**Why.** VLMs answer a direct question better than they pick one verb from a list (E107: a direct question about errors,
+17 points). **Design** (`scripts/e221_probes.py`). E204's look with two answer lines after Thing: "Took: yes or no: did a
hand pick something up or take something out between the two views?" and "Put: yes or no: did a hand set something
down or put something in between the two views?"; P(yes) from the answer token's probabilities. K2's rule, fixed, no
threshold tuned: if the Action verb is neither taking nor putting and exactly one answer is yes (P > 0.5), the verb
becomes taking / putting with the same object. All 39 dev videos, a look every 2 s. Diagnostic: AUROC of P(yes) for
looks during takes / puts. **Rule (fixed before).** Proposed if the overridden verb − E204 in F1 above chance at 3 s has
a per-video interval above 0.
**Result (2026-12-07): not met.** `results/understanding/e221_probes.md`, objective; 2.13 s a look against 1.81.

| Arm | F1 3 s | chance 3 s | above chance 3 s | take named during take | put named during put |
|---|---|---|---|---|---|
| E204 | 0.281 | 0.149 | 0.132 | 25.6 % | 9.0 % |
| + Took / Put lines, verb as answered | 0.197 | 0.093 | 0.104 | 11.2 % | 4.8 % |
| + Took / Put lines, verb overridden by one yes | 0.324 | 0.220 | 0.105 | 23.6 % | 29.5 % |

(F1 and chance here are per-video means; the score file's F1 column pools videos.) Overridden − E204 at 3 s −0.027
(−0.047 … −0.008, sign-flip p 0.009); as answered −0.027 (−0.039 … −0.016, p < 0.001); at 1 s both about −0.017.
P(yes) separates looks during the action only weakly (AUROC took 0.650, put 0.630; yes on 27 / 33 % of looks during
the action and 16 / 21 % of all looks). Reading: the direct questions triple puts named during puts (9 → 30 %) and raise
raw F1, but the yeses are spread over the video, so chance rises more (0.149 → 0.220) and F1 above chance falls. The
extra lines also make the verb itself worse (takes named 26 → 11 % as answered). The 4B cannot tell when a take or put
happens between two views well enough for a direct question to help: evidence the loss is in the model, not the
prompt's form. (Sign-flip p computed after the score from the same per-video values; the rule is the interval.)

## E220: The two views plus the same views zoomed on the hand zone (pre-registered 2026-12-05, before running; GPU ≈ 14 h)

**Why.** At 320 px the object in the hand is small. Dexterous Focus (arXiv 2506.00827): a hand-focused crop beats the
full egocentric view on fine-grained keysteps, and both together beat either. **Design** (`scripts/e220_hand_zoom.py`).
No hand detector: E194's fixed hand zone (lower 50 %, middle 60 %), cut from the 448 frame before resizing (a real
zoom), 320 px wide. Four images per look (1 s ago, zoomed, now, zoomed), about twice E204's image tokens; everything
else as E204. **Rule (fixed before).** Proposed if zoomed − E204 in F1 above chance at 3 s has a per-video interval
above 0.
**Result (2026-12-07): not met.** `results/understanding/e220_hand_zoom.md`, objective. 2.47 s a look against 1.81
(GPU share 125 % against 93 % at a look every 2 s: too slow to keep that pace live). Above chance at 3 s 0.125 against
0.132 (zoomed − E204 −0.007, −0.019 … +0.005, sign-flip p 0.27); at 1 s +0.001 (−0.010 … +0.012). Take named during
takes 24.6 % vs 25.6 %, put during puts 6.9 % vs 9.0 %. Reading: a sharper view of the hands does not help the 4B name
takes and puts; with E217 and E221, three changes around the observer (what it compares, how it is asked, how close it
looks) leave the take / put loss where it was. (Sign-flip p computed after the score from the same per-video values.)

## E219: E208's finished 14 videos scored (exploratory; CPU)

E208 (a Hands line: what the hands hold in each view) was aborted on speed alone (2.20 s per look, rule ≤ 2.0 s) after 14
of 39 videos; its accuracy was never scored. Speed no longer limits a rule (author 2026-12-05), so its 14 videos are
scored against E204 on the same 14, as an exploratory peek (disclosed; 14 videos cannot meet a rule). If the hands'
take / put is above E204 there, E208 is finished on the other 25 videos and scored under its rule without the speed part.
**Result (2026-12-05): E208 is not finished.** `results/understanding/e219_e208_partial.md`, objective, 14 videos.
Above chance at 3 s: E204 0.147, the Hands line with the verb alone 0.134 (−0.012, −0.038 … +0.012), with the hands'
take / put added 0.119 (−0.028, −0.046 … −0.010). Raw F1 rises (0.283 → 0.392) because the hands' take / put adds about
170 events per video, but chance rises more: the events are not placed better than random ones. At 1 s +0.018
(−0.008 … +0.044). The Hands line (what each hand holds, read as a before / after change) does not fix take / put.

## E218: A learned gate in place of the hand-made skip rule (pre-registered 2026-12-05, before running; CPU, minutes)

**Why (author, 2026-12-05).** Research systems put a small learned model in front of the big one (StreamBridge's
activation model, Dispider, StreamMind); K2's skip rule uses one hand-picked signal. Does learning the gate matter?
**Design** (`scripts/e218_learned_gate.py`, at the end of `queue_week134.sh`'s smoke tests, once E215 has ended; its few minutes of CPU
run after the smoke tests, with no GPU job measured). A logistic regression on cheap signals K2 already computes (thumbnail change
since the last kept look, mean and peak optical flow, lowest SSIM, residual, hand score, embedding distance, seconds
since the last kept look) predicts whether the 4B's verb (first word of the Action line) differs from the previous
look's. Labels are the observer's own answers in E204's run, never HD-EPIC's annotations. Trained on one participant's
videos, used on the other's (P03 → P04, P04 → P03). E200's budget mechanism is unchanged (running median over the last
300 ticks, first 20 kept, a look at least every 4 s). Re-scores E204's looks (item lists from E204's own run:
disclosed, as E214). Against the hand rule, evenly dropping as many looks, and all looks.
**Rule (fixed before).** The learned gate replaces the hand rule if learned − hand rule in F1 above chance at 3 s has a
per-video interval above 0 and it keeps no more than 5 points more of the looks than the hand rule.
**Result (2026-12-05): not met.** `results/understanding/e218_learned_gate.md`, objective. The learned gate keeps
70 % of the looks (GPU share 63 %), as the hand rule does, and scores the same: above chance at 3 s 0.130 against 0.132
(learned − hand −0.002, −0.009 … +0.004; at 1 s −0.001). Both match all looks (0.133) and beat evenly dropping at 1 s
(learned − evenly +0.018, +0.009 … +0.028). The weights differ between the two participants' models (P03's leans on
flow, P04's on the hand zone and the thumbnail), so there is no single learned signal to carry. Reading: learning the
gate does not matter for K2; the hand rule stays (one signal, no training).

## E217: After skipped looks, compare now with the last look, not with 1 s ago (pre-registered 2026-12-05, before running; GPU, ≈ 15 h)

**Why (author, 2026-12-05).** Research systems keep a buffer and look back at it (ReKV, StreamBridge). With the skip
rule, a look after skipped ticks still sees only "1 s ago" and "now", so a take or put in the skipped seconds can fall
between looks; take and put are 78 % of the actions and the observer's largest loss (E201). K2's live loop already
keeps the recent frames.
**Design** (`scripts/e217_look_back.py`; first in the observer-bottleneck programme). The 4B on only the skip rule's kept looks on
E204's grid (frozen rule, G 4 s; about 70 % of the looks), E204's form, two arms differing only in the earlier image:
`ago1` the frame 1 s before (as now), `back` the frame of the previous kept look (2 to 4 s before). Both prompts say
"the view a moment ago" instead of "1 second ago", so the text is the same in both. Each arm builds its own item list.
Also reported: take and put named during takes and puts.
**Rule (fixed before).** Looking back is proposed if the per-video difference in F1 above chance at 3 s (back − ago1)
has an interval above 0. A met result then needs 2 of 3 wordings and the live form before adoption.
**Result (2026-12-06): not met.** `results/understanding/e217_look_back.md`, objective; 14 882 looks per arm, 1.80 s each.
Above chance at 3 s: look back 0.116, 1 s before 0.122 (back − ago1 −0.006, −0.019 … +0.006, sign-flip p 0.351); at 1 s
look back is worse (−0.013, −0.025 … −0.002, p 0.036). Take named during takes 22.7 % vs 24.1 %, put during puts 8.5 % vs
8.8 %. Reading: the takes and puts the skip rule's gaps hide are not recovered by comparing with the last look; a wider
gap between the two views blurs the motion the definitions describe. Two views 1 s apart stay. (Sign-flip p computed
after the score from the same per-video values, beside the interval; the rule is the interval.)

## E216: Swapping the observer (pre-registered 2026-12-05, before running; GPU, ≈ 20 to 30 h)

**Why (author, 2026-12-05).** The thesis is not about the best model: "everything else around the model in K2 is more
important", and people must be able to change the observer easily. So the test is whether K2 works, and whether its
newest look still helps, when the observer is changed by name only. Candidates at or below the 4B's compute that held
level with the 4B in E23 and are already downloaded: Qwen3-VL 2B (older family, the fastest, 0.65 s / call in E23)
and Gemma 4 E2B (another maker; out of memory in E04, never tried at 320 px). No new small model has come out
(Qwen4 is 35B-A3B only; this week's Gemma models are medical).
**Design** (`scripts/e216_swap.py`; order changed 2026-12-05: after E220 in the observer-bottleneck programme, with its reuse check in `queue_week134.sh`'s smoke tests). For each observer, the same code with only
the model name changed: K2's simplest look (E197 form: one 448 frame, a look every 2 s) and the proposed look (E204
form: two 320 frames 1 s apart + the motion-verb definitions, a look every 2 s), all 39 dev videos, merge rule with no
minimum. Known limit, found while writing this: the instruction reuse (E189) calls Qwen-specific position code, so it
is not model-free. `check` runs the first 20 looks of the first dev video in the proposed look with and without the
reuse; the reuse is kept for a model only if ≥ 95 % of answers are the same, else the model reads the whole prompt
(generic, slower); the same choice holds for both looks. Stop tokens are generic (the tokenizer's end tokens).
**Reuse check (2026-12-05, `queue_week134.sh`).** Qwen3-VL 2B: the reuse gives the same answer on 10 % of 20 looks; Gemma 4 E2B on 0 %. Both observers read the whole prompt (no reuse); their plain answers are well formed. K2's instruction reuse is tied to Qwen3.5, so swapped observers pay its time back (a finding about swappability, reported with E216).
E216 also reports, on CPU, E200's frozen skip rule (G 4 s) on each observer's proposed-look rows, with its GPU share.
The 4B's rows are E197 and E204's runs. Metrics: F1 above chance at 1 and 3 s, median look time, GPU share, share of
looks with an Action line.
**Rule (fixed before).** (a) Plug-in: an observer works in K2 if it ran by name only and ≥ 90 % of its looks have an
Action line. (b) Carries over: K2's proposed look carries over to an observer if the per-video difference in F1
above chance at 3 s (proposed − simplest, same observer) has an interval above 0. No model is adopted from this
test: the 4B stays (E209, E213); this is evidence that K2 does not depend on one model.
**Result (run 2026-12-07 to 09, recorded 2026-12-27): met for both observers, (a) and (b).** `results/understanding/e216_swap.md`,
objective, 39 videos.

| Observer | F1 above chance at 3 s, simplest look | proposed look | difference | Action line | s / look |
|---|---|---|---|---|---|
| Qwen3.5 4B (reference) | 0.095 | 0.134 | +0.039 (+0.026 … +0.051) | 100 % | 1.81 |
| Qwen3-VL 2B | 0.059 | 0.081 | +0.022 (+0.009 … +0.035) | 95 % | 1.25 |
| Gemma 4 E2B | 0.024 | 0.050 | +0.026 (+0.011 … +0.041) | 97 % | 1.75 |

K2's newest look helps every observer tried, changed by name only. Raw F1 alone would mislead: Gemma has the highest
(0.323) and the lowest above chance. The 4B stays. Limit: the instruction reuse works only for Qwen3.5.

## E215: The proposed look live with E200's skip rule (pre-registered 2026-12-05, before running; GPU, ≈ 11 h)

**Why.** The author: less computing. E214: the skip rule keeps the proposed look's score with 30 % fewer looks, re-scored
on a fixed 2 s grid. Live, the GPU stays idle on skipped ticks, which is the saving the author asked for.
**Design** (`scripts/e215_live_skip.py`, `data/runs/queue_week131.sh`). E207's live form (the video on the wall clock at
4 fps, two 320 frames, the definitions, the instructions reused, no minimum) on a 2 s clock: at each tick the newest
frame's 32 × 32 grey thumbnail is compared with the last looked-at one, and E200's frozen rule (50 % target, a look at
least every 4 s) decides whether to look; if not, the GPU stays idle until the next tick. All 39 dev videos. GPU share
= total look time ÷ video time. Against E207 (whenever free), E207 thinned to every 4 s, and K2 v3. Smoke test (90 s):
37 looks, 1.65 s each, GPU share 64 %.
**Rule (fixed before).** The skip rule live is proposed as K2's schedule if its GPU share is ≤ 70 % and the lower end of
the per-video difference in F1 above chance at 3 s (skip live − E207 whenever free) is ≥ −0.02.
**Disclosure (2026-12-05, before scoring).** Other sessions ran CPU work on the Mac during this live run: the Fusion session's FU17 to FU21 (light, about 15:25 to 16:10 WET) and FU23 (MiniLM embeddings of about 50k lines, the heaviest, about 16:19 to 16:45 WET); the Agent session's AG01 / AG02 CPU scoring (times not logged). The P04 videos finished between 15:34 and 16:53 (165333, 170520, 172534, 173337, 175337, 181030, 20240415-175615) overlap these windows; their look times and GPU share may be inflated, and the result reports them separately.
**Result (2026-12-05): not met (narrowly).** `results/understanding/e215_live_skip.md`, objective. Live, the skip rule
uses 62 % of the GPU (374 looks per video against 589 whenever free; the newest frame 0.26 s old when a look starts).
Above chance at 3 s: whenever free 0.135, skip rule 0.115, every 4 s (E207 thinned) 0.105, K2 v3 0.066. Skip − whenever
free −0.020 (−0.035 … −0.005) at 3 s, −0.015 (−0.029 … +0.001) at 1 s: the lower end misses the −0.02 bar. Not
registered, descriptive: skip − every 4 s +0.010 (−0.007 … +0.027) at 3 s and +0.031 (+0.018 … +0.046) at 1 s; skip −
K2 v3 +0.048 (+0.032 … +0.068). Live, the skip rule loses a little of what it kept on the fixed grid (E214: +0.000 against
all looks): whenever free looks every 1.8 s, denser than the grid's 2 s, so skipping costs more there. CPU overlap
(disclosed above): the seven overlapped videos used 64 % of the GPU (median look 1.93 s) against 62 % (1.75 s) for the
other 32; the conclusion does not depend on them. Reading: the skip rule is the lighter option (about 60 % of the GPU,
+0.048 over K2 v3, between whenever free and every 4 s), not a free saving; whenever free stays the proposal, with the
skip rule reported as its lighter setting.

## E213: A cascade: the 2B looks first, the 4B only when the 2B is unsure (pre-registered 2026-12-04, before running; GPU, ≈ 6 h)

**Why.** The author: keep the results with less computing. E209: the 2B alone scores lower (−0.029 above chance). E211:
half of a look is reading, which only a smaller model shortens. Research pass, item 4 (Gatekeeper, arXiv 2502.19335):
call the larger model only where the smaller one is unsure.
**Design** (`scripts/e213_cascade.py`, `data/runs/queue_week130.sh`). The 2B in E204's form on E204's grid (two 320
frames 1 s apart, the definitions, the instructions reused, a look every 2 s, no minimum), all 39 dev videos, keeping
each answer token's log probability. Confidence of a look: the lowest token log probability on the Action line (no
Action line: least sure). The cascade is simulated on the same looks: in each video the least sure fraction q of the
2B's looks take E204's 4B answer at the same time. Approximation, disclosed: the 4B's answers come from its own run, so
its item list was built from its own looks, not the cascade's. Compute = (2B look + q × 4B look) ÷ 4B look, from the
median look times. Arms: 4B alone (E204), 2B alone, q = 20 / 30 / 50 %, and a control giving the 4B a random 30 %.
q is fixed in advance, not tuned.
**Rule (fixed before).** The cascade with q = 30 % is proposed if its compute is ≤ 85 % of the 4B's and the lower end of
the per-video difference in F1 above chance at 3 s (cascade − 4B alone) is ≥ −0.02. Reported: the other q, the random
control (does the confidence pick the right looks?), 1 s.
**Result (2026-12-05): not met, narrowly; the 4B alone stays.** `results/understanding/e213_cascade.md`, objective. 2B
look 0.97 s, 4B 1.81 s. Above chance at 3 s: 4B alone 0.132; 2B alone 0.095 (54 % of the compute; −0.037, −0.055 …
−0.019); cascade with the 4B on the least sure 30 % 0.117 at 84 % of the compute (−0.015, −0.030 … −0.001: the lower end
misses −0.02); least sure 20 % 0.107 (74 %), 50 % 0.118 (104 %, more than the 4B alone). The confidence does pick the
looks that need the 4B: least sure 30 % against a random 30 % +0.012 (+0.004 … +0.020). Raw F1 at 3 s 0.249 against
0.268. Saving 16 % of the GPU for about −0.015 is a poor trade next to looking less often with the 4B (every 4 s:
about 36 % of the GPU, E209).

## E212: The 4B writes its answer with its own multi-token-prediction head (pre-registered 2026-12-04, before running; GPU, ≈ 1.5 h)

**Why.** E211: writing the answer is 37 % of the proposed look (23 tokens at 38 per s), reading 51 %, the vision encoder
12 %. Qwen3.5 ships a multi-token-prediction (MTP) layer that drafts the next tokens; the model checks the drafts in one
pass and keeps only those it would have written itself, so at temperature 0 the answer should not change (research pass,
item 2). mlx-vlm 0.7.10 supports it for Qwen3.5. The mlx-community 4-bit weights drop the MTP layer, so it is taken from
the original checkpoint (`python -m mlx_vlm.split_mtp --model Qwen/Qwen3.5-4B --output data/models/qwen35_4b_mtp`;
model weights only, not committed); the 4-bit observer is unchanged.
**Design** (`scripts/e212_mtp.py`). E204's form (two 320 frames 1 s apart, the definitions, the instructions reused, a
look every 2 s) on the first 300 s of the first 6 dev videos. Each look is answered both ways from the same inputs and
the same reused instructions, the order alternating look by look; the plain answer feeds the item list. Timed from
handing the inputs to the model to the last answer token (vision, reading and writing; synchronised before). Nothing
else on the GPU or heavy on the CPU while it runs.
**Rule (fixed before).** The MTP head is proposed as a pure speed change if ≥ 99 % of answers are identical character
for character and the per-video time saved (bootstrap over the 6 videos) has a lower end ≥ 10 %. If answers differ on
more than 1 %, it is not a pure speed change and would need its own quality test.
Peek disclosed: a smoke test before the run (first 40 s of the first video, 20 looks) gave 75 % identical answers (some
differ in content, not only blank lines) and 1.54 against 1.63 s; the run goes ahead as registered.
**Result (2026-12-04): not met; the plain decoding stays.** `results/understanding/e212_mtp.md`, objective, 826 looks.
Identical answers 80.9 % (83.3 % ignoring blank lines; same Action line 92.4 %, descriptive); time saved 5.2 %
(4.8 … 5.6 %), reading + writing 1.61 against 1.70 s. With 4-bit weights, checking the drafts in one pass does not give
exactly the numbers of writing one token at a time, so greedy answers drift (other places and states, not only blank
lines), and with about 23 answer tokens there is little writing to save. Not lossless here; not worth a quality test
for 5 %.

## E211: Where the proposed look's time goes (pre-registered 2026-12-04, before running; GPU, ≈ 10 min)

**Why.** The author: keep the results with less computing. E209 (the 2B) and E210 (the clip) both lost quality. E188's
split (reading 77 %) predates reusing the instructions and the two-frame look, so the next target is unknown.
**Design** (`scripts/e211_look_parts.py`). The 4B in E204's form (two 320 frames 1 s apart, the definitions, the
instructions reused) on the first 40 looks (every 2 s) of the first 3 dev videos; the first look of each video, which
also computes the reused instructions, is left out. Each look is split into preparing the inputs, the vision encoder
(timed inside and synchronised), reading the rest of the prompt (to the first answer token) and writing the answer.
Timing only: no other GPU or heavy CPU work while it runs.
**Rule (fixed before).** Diagnostic. The next less-compute test targets the largest of vision, reading and writing:
writing → lossless speculative decoding or a shorter answer; vision → reusing a frame's encoding across looks; reading →
fewer tokens read.
**Result (2026-12-04): reading is the largest part, writing next.** `results/understanding/e211_look_parts.md`,
objective, 120 looks. Median look 1.66 s: preparing the inputs 0.01 s (0 %), vision encoder 0.20 s (12 %), reading 332
tokens after the reused instructions (about 200 of them image tokens) 0.85 s (51 %), writing 23 answer tokens 0.61 s
(37 %, 38 tokens per s). Deviation from the rule, disclosed: the rule points at reading, but the ways to read fewer
tokens have been tried and lost quality or saved too little (smaller images E187, the clip E210; the item list is
already capped), while writing has a saving that should leave the answers unchanged (speculative decoding with the
model's own MTP head). E212 therefore targets writing; reading stays open.

## E210: The two frames as one 2-frame video clip (pre-registered 2026-12-04, before running; GPU, ≈ 9 h)

**Why.** The author (2026-12-04): keep the results with less computing. E209: the 2B does not (−0.029 above chance
whenever free, −0.020 at equal GPU share). Research pass (`results/understanding/e210_compute_research.md`): Qwen3.5's
vision tower has a temporal patch of 2 (checked in its config), so two frames given as one clip are encoded together:
about 100 image tokens instead of 200 and half the vision work, with no training.
**Design** (`scripts/e210_clip.py`, `data/runs/queue_week128.sh`). E204 exactly (frames 1 s apart at 320, the motion-verb
definitions, a look every 2 s, instructions reused, no minimum), but the two frames go in as one 2-frame video through
mlx-vlm's video path (`pixel_values_videos`, the video grid passed to the position index). The prompt says "a short clip
of two views: the view 1 second ago, then the view now" instead of "two images". All 39 dev videos. Smoke test (120 s):
1.33 s per look (two images: 1.64 s on the same 120 s).
**Rule (fixed before).** The clip replaces the two images if its median look is ≥ 15 % faster than E204's and the lower
end of the per-video difference in F1 above chance at 3 s (clip − E204) is ≥ −0.02. Reported: against one frame (E197),
at 1 s, raw F1.
**Result (2026-12-04): not met; the two images stay.** `results/understanding/e210_clip.md`, objective. The clip is 17 %
faster (1.50 against 1.81 s per look) but loses most of the gain: above chance at 3 s 0.083 against 0.132 (−0.049,
−0.063 … −0.034), and below one frame at 448 (0.097; −0.014, −0.024 … −0.004); raw F1 at 3 s 0.200 against 0.268. Fusing
the two frames inside the vision encoder hides the change the motion-verb definitions ask about, as feared.

## E209: The 2B observer in K2's newest form, live, against the 4B (pre-registered 2026-12-04, before running; GPU, ≈ 11 h)

**Why.** The author (2026-12-04): "do the full comparison of the 2B in end version of k2 … see if 2B parameter model
could be a benefit … keep the good results but use less computing power". E185 tested the 2B with the old prompt only
(−0.018 above chance every 2 s, −0.012 every 4 s, re-scored 2026-12-04; looks 1.24 vs 2.34 s).
**Design** (`scripts/e209_2b_live.py`, `data/runs/queue_week127.sh`). E207's form with Qwen3.5 2B MLX 4-bit: live
whenever free, two frames at 320 1 s apart, E204's definitions, the instructions reused, no minimum; all 39 dev videos.
Against E207 (the 4B, same form). Compute is the GPU share (median look time ÷ median spacing between looks); lighter
schedules are made by thinning each live run (keep a look when ≥ G s have passed since the last kept one; the item list
the model saw came from all looks, as E197's subsampling: disclosed). The equal-compute spacing for the 2B is
4 s × (2B look ÷ 4B look), computed from the runs. Smoke test (120 s): 2B 0.91 s per look, newest frame 0.13 s old.
**Rule (fixed before).** (a) The 2B can replace the 4B when both run whenever free if the lower end of the per-video
2B − 4B difference in F1 above chance at 3 s is ≥ −0.02 (E185's margin). (b) At the 4B-every-4-s GPU share, the 2B is
better if its interval is above 0, no worse if its lower end is ≥ −0.02, else worse. Reported: 2B every 4 s, 4B every
8 s, at 1 s, raw F1.
**Result (2026-12-04): (a) not met, (b) worse; the 4B stays.** `results/understanding/e209_2b_live.md`, objective. 2B
look 0.91 s against 1.81 s; live, 1,120 looks per video against 589, newest frame 0.14 s old. Above chance at 3 s: 4B
whenever free 0.134, 2B whenever free 0.105 (−0.029, −0.043 … −0.017); at the 4B-every-4-s GPU share (about 35 %), 4B
every 4 s 0.105, 2B every 2.2 s 0.084 (−0.020, −0.043 … −0.002); 2B every 4 s 0.070, 4B every 8 s 0.067. Raw F1 at 3 s
4B / 2B whenever free 0.278 / 0.276: the 2B's raw score matches, but more of it is chance (twice the looks). At 1 s the
equal-share difference is +0.003 (−0.009 … +0.015). Thinning live runs leaves gaps of about 5 s for "every 4 s" (the
next look after 4 s), so the 4B every 4 s here (0.105) is below E204 subsampled (0.117).

## E208: The observer first says what the hands hold in each view (pre-registered 2026-12-03, before running; GPU, ≈ 11 h)

**Why.** The stage audit of E207's live run (`results/understanding/e208_audit_e207.md`, CPU, run before designing
this: disclosed): the observer still loses 60 % of the actions (memory 13 %, schedule 0 %); puts are named on 8 % of
the looks during them, and called "holding" (825 looks) or "taking" (573) more often than "putting" (211).
**Design** (`scripts/e208_hands_line.py`, `data/runs/queue_week126.sh`). E204's prompt (two frames at 320, 1 s apart,
the definitions) with a first answer line: "Hands: what the hands hold in the first view, then in the second view, in
at most 10 words, for example: Hands: nothing; then a knife". Read as (before; now): empty before and an object now
adds an event "taking X"; an object before and empty now adds "putting X" (as E202, but within one look). A look every
2 s, no minimum, all 39 dev videos. Smoke test (120 s): 1.90 s per look; the line read on 61 of 61 looks.
**Rule (fixed before).** Met if the per-video difference in F1 above chance at 3 s (the verb and the hands' take / put −
E204) has an interval above 0 and the median look is ≤ 2.0 s. Reported: the verb alone with the Hands line, at 1 s.
**Aborted (2026-12-04) after 14 of 39 videos.** The median look was 2.20 s over 8,562 looks, so the fixed ≤ 2.0 s part of
the rule could not be met; the GPU went to E209 at the author's request. Accuracy was not scored. The extra answer line
costs about 0.4 s per look.

## E207: The proposed look live, whenever the observer is free (pre-registered 2026-12-03, before running; GPU, ≈ 11 h)

**Why.** E204 to E206 tested two frames + the motion-verb definitions on a 2 s grid. K2 would run live, as E199: the
video plays on the wall clock and each look takes the newest frame when the last look ends.
**Design** (`scripts/e207_live_defs.py`, `data/runs/queue_week125.sh`). E199's live loop with E204's prompt: a camera
thread plays the video at 4 fps and keeps the last second of frames at 320 px; each look sees the frame 1 s (4 frames)
before the newest and the newest. Merge rule with no minimum. All 39 dev videos. No frame signals beside it (E199
measured them: 2 ms per frame).
**Rule (fixed before).** Met if the per-video difference in F1 above chance at 3 s (this − E199 live) has an interval
above 0, the median look is ≤ 2.0 s and the median age of the newest frame when a look starts is ≤ 0.25 s. Reported:
against K2 v3, at 1 s, raw F1.
**Result (2026-12-03): met.** `results/understanding/e207_live_defs.md`, objective. Live, 589 looks per video, 1.81 s per
look (p90 2.08), newest frame 0.13 s old when a look starts, the two frames 1.00 s apart. Above chance at 3 s: K2 v3
0.067, live one frame (E199) 0.092, live two frames + definitions 0.135; against E199 +0.044 (+0.031 … +0.057), against
K2 v3 +0.068 (+0.052 … +0.085); at 1 s +0.033 and +0.053, intervals above 0. Raw F1 at 3 s 0.278 (K2 v3 0.139). The
first video's looks overlapped a report PDF build (CPU; disclosed). Audit of this run (CPU): observer 60 %, memory 13 %,
schedule 0 %, hit 27 % (`results/understanding/e208_audit_e207.md`).

## E206: Is the second frame needed, or only the verb definitions? (pre-registered 2026-12-02, before running; GPU, ≈ 11 h)

**Why.** E205 adopted the motion-verb definitions (3 of 3 wordings met), but always with two frames per look. If the
sentence alone does the work, one frame at 448 is simpler and keeps the full image detail.
**Design** (`scripts/e206_one_frame_defs.py`, `data/runs/queue_week124.sh`). E197's dense run (one frame at 448, E190's
cached2 prompt, a look every 2 s, no minimum) plus E204's sentence in a one-image form: "Taking means a hand is picking
something up or out; putting means a hand is setting something down or in; holding means the hands keep the same thing
still." All 39 dev videos. Smoke test (120 s): 1.65 s per look.
**Rule (fixed before).** The second frame is needed if the per-video difference in F1 above chance at 3 s (E204 − one
frame + definitions) has an interval above 0; otherwise not shown. Reported: one frame + definitions − one frame (E197),
at 1 s, raw F1, s per look. Later experiments use E204's wording (the first one fixed), not the best of the three.
**Result (2026-12-03): the second frame is needed.** `results/understanding/e206_one_frame_defs.md`, objective. Above
chance at 3 s: one frame 0.095, one frame + definitions 0.110, two frames + definitions (E204) 0.137. E204 − one frame +
definitions +0.027 (+0.012 … +0.042), at 1 s +0.014 (+0.003 … +0.024). The definitions alone help a little (+0.014,
+0.007 … +0.023); two frames alone (E203) +0.009. Together +0.041: the parts help each other. Raw F1 at 3 s 0.172 /
0.218 / 0.268. 1.83 s per look.

## E205: Two rewordings of the motion-verb definitions (pre-registered 2026-12-01, before running; GPU, ≈ 22 h)

**Why.** E204 met: defining taking, putting and holding by the change between the two views lifts F1 above chance at
3 s by +0.032 (+0.024 … +0.041) over E203. Adoption needs 2 of 3 wordings.
**Design** (`scripts/e205_rewordings.py`, `data/runs/queue_week123.sh`). The same sentence slot after the verb list, in
two other wordings written before any of their looks:
2. "Look at what changed from the first view to the second: say taking if a hand has just lifted or removed an object,
   putting if a hand has just placed or released an object, and holding only if the same object stays in the hand
   without moving."
3. "Taking, putting and holding differ by motion across the two views: an object going from a surface or container into
   a hand is taking; an object going from a hand onto a surface or into a container is putting; an object in a hand in
   both views, not moving, is holding."
Nothing else changes. All 39 dev videos each. Smoke test (120 s): 1.64 and 1.65 s per look.
**Rule (fixed before).** A wording is met if its per-video difference in F1 above chance at 3 s against E203 has an
interval above 0 and its median look is ≤ 2.0 s. Adoption of "two frames + motion-verb definitions" as the proposed
observer prompt: E204 and at least one of these two met. Reported: at 1 s, raw F1, against E204.
**Result (2026-12-02): met; adopted as a proposal.** `results/understanding/e205_rewordings.md`, objective. Above chance
at 3 s against E203 (0.103): wording 1 (E204) +0.031 (+0.023 … +0.040), wording 2 +0.042 (+0.026 … +0.057), wording 3
+0.028 (+0.018 … +0.039); at 1 s all three intervals above 0. Raw F1 at 3 s 0.268 / 0.339 / 0.279 (E203 0.189). Median
look 1.80 to 1.81 s. 3 of 3 wordings met. Wording 2 scores highest, but picking it would be choosing on the dev set;
E204's wording stays the reference.

## E204: The motion verbs defined by what changes between the two views (pre-registered 2026-12-01, before running; GPU, ≈ 11 h)

**Why.** E203: two frames give the observer the motion, but it keeps saying "holding" during takes and puts and never
"putting" (counted on the dev runs before designing this: disclosed). The verb list names taking, putting and holding
without saying how they differ.
**Design** (`scripts/e204_verb_defs.py`, `data/runs/queue_week122.sh`). E203's prompt plus one sentence after the verb
list: "Compare the two views: taking means a hand picks something up or out between them; putting means a hand sets
something down or in; holding means the hands keep the same thing still in both." General definitions of the observer's
own verbs; nothing else changes. All 39 dev videos. Smoke test (120 s): 1.64 s per look.
**Rule (fixed before).** Met if the per-video difference in F1 above chance at 3 s (definitions − E203) has an interval
above 0, and the median look is ≤ 2.0 s. Reported: against one frame (E197), at 1 s, take / put named during them.
Adoption needs 2 of 3 wordings: if met, two rewordings follow.
**Result (2026-12-01): met.** `results/understanding/e204_verb_defs.md`, objective. Above chance at 3 s: one frame
0.095, two frames 0.104, two frames + definitions 0.137; definitions − E203 +0.032 (+0.024 … +0.041), at 1 s +0.018
(+0.008 … +0.027); against one frame +0.041 (+0.028 … +0.054). Raw F1 at 3 s 0.268 (E203 0.189, E197 0.172). Median
look 1.81 s. Take named during takes 25.6 % (11.4 % without definitions), put during puts 9.0 % (2.5 %); any class
during its action 41.0 % (37.4 %). One sentence of definitions, not more frames, made the motion usable. Rewordings: E205.

## E203: Two frames per look, 1 s apart, at the same image budget (pre-registered 2026-11-30, before running; GPU, ≈ 11 h)

**Why.** E201: the observer loses 75 % of the actions. Take and put (78 % of them) are named on 10 % and 0 % of the looks
made during them: one frame shows a hand holding, not taking or putting. E202's look-to-look rule added nothing above
chance. A look that sees motion may name them.
**Design** (`scripts/e203_two_frames.py`, `data/runs/queue_week121.sh`). Each look sees the frame 1 s earlier and the
frame now, each 320 × 320 (about 100 image tokens each, against 196 for one 448 frame), with one sentence in the prompt
saying so ("the view 1 second ago", "the view now"); verb list and everything else unchanged: E190's cached2 prompt with
the instructions reused, a look every 2 s, merge rule with no minimum. All 39 dev videos. Comparison: E197's dense run
(one frame at 448, same schedule). Smoke test (60 s of one video): 1.66 s per look. Variable changed: the image budget
spent on two moments instead of one (resolution falls with it; disclosed).
**Rule (fixed before; E202's amendment).** Met if (a) the per-video difference in F1 above chance at 3 s (two − one
frame) has an interval above 0, and (b) the median look is ≤ 2.0 s. Reported: at 1 s, plain F1, the share of looks
during take / put that name them, and during any action.

**Result (2026-12-01, `results/understanding/e203_two_frames.md`; objective): not met, narrowly.** Above chance at 3 s:
two frames 0.104, one frame 0.095 (+0.009, −0.001 … +0.018); at 1 s +0.004 (−0.005 … +0.014). Plain F1 at 3 s 0.189 vs
0.172. Median look 1.82 s (b met). Looks during take / put naming them: 7.2 vs 5.5 %; during any action 37.4 % both. The
observer still says "holding" during most takes and puts (761 and 740 looks) and never "putting": seeing the motion
alone does not make it name the motion.

## E202: Take and put from what the hands work with, look to look (pre-registered 2026-11-30, before running; CPU)

**Why.** E201: the observer is the bottleneck (75.5 % of actions lost there in the dense run). Take and put are 78 % of
the actions of the 11 classes (4,132 and 3,550 of 9,879, median about 1 s), and the observer names them on 10 % and 0 %
of the looks made during them; it says "holding" (a single frame shows a hand holding, not taking). Peek disclosed: I
counted the observer's verbs during take and put on the dense run before designing this. But each look already names the
thing the hands work with (the item registry's id).
**Design** (`scripts/e202_hand_transitions.py`; E199's live run re-scored). A change of that thing between consecutive
looks gives events: from none or A to B, "taking B" (and "putting A"); from A to none, "putting A". Added to K2's events
(merge rule with no minimum). One design, no parameters; a "persisting" variant (the new thing also on the next look) is
reported but not decisive. All 39 videos.
**Rule (fixed before).** Met if the per-video F1-at-3-s difference (with transitions − K2 live) has an interval above 0.
Reported: recall and precision, take and put recall.

**Result (2026-11-30, `results/understanding/e202_hand_transitions.md`, `e202_chance.md`; objective): met by the rule,
but no real gain; a flaw in the score found.** F1 at 3 s 0.174 → 0.507 (+0.329, +0.304 … +0.354); take recall 0.148 →
0.819, put 0.003 → 0.772. But take and put are about 11 actions a minute, so frequent take / put events hit by chance:
the same events shifted to random times score 0.417, and "taking" / "putting" written at every look scores 0.515.
Above chance (F1 minus the mean of 20 random shifts), the transitions add +0.005 (−0.010 … +0.020) at 3 s and +0.002 at
1 s: nothing. So the gain is not real, and plain F1 rewards frequent classes. **Amendment (fixed now, before any later
run): rules from E203 on use F1 above chance; plain F1 is reported beside it.** Re-checked under it: E197 dense − K2 v3
+0.030 (+0.020 … +0.040) at 3 s and +0.023 at 1 s; E199 live − K2 v3 +0.022 (+0.012 … +0.033) and +0.020 (+0.011 …
+0.030): both hold. E198 (P04, 50 %) +0.008 (−0.004 … +0.020) at 3 s, +0.007 (+0.001 … +0.013) at 1 s; E200 (P04, G 4)
+0.003 (−0.005 … +0.012) at 3 s, +0.015 (+0.006 … +0.026) at 1 s: the skip rules' gains over even dropping are small
and hold only at 1 s.

## E201: Where K2 loses the actions, stage by stage (pre-registered 2026-11-30, before running; CPU, diagnostic, after E199)

**Why.** The author (2026-11-30): make K2 the best possible by improving the bottlenecks of the whole pipeline. E191 to
E200 worked on the schedule only. Before choosing the next fixes, measure which stage loses most actions.
**Design** (`scripts/e201_bottlenecks.py`; E190's K2 v3 run and E197's dense run, re-scored). Each narrated action of the
11 classes is assigned the first stage that loses it at τ = 3 s: schedule (no look within 3 s of its start), observer (no
look there names its class), memory (named, but no event of its class starts within 3 s), or hit. K2's events split into
matched, verb confused (another class within 3 s) and no action within 3 s. Per class: the observer's verb on looks made
during an action. Ceilings at the same looks: every look its own event.
**Rule.** None: diagnostic. The next experiments target the largest stage (problem-state routine), each pre-registered.

**Result (2026-11-30, `results/understanding/e201_bottlenecks.md`; objective, diagnostic).** The observer is the
bottleneck. Dense run: of 9,879 actions, schedule 0 %, observer 75.5 %, memory 8.0 %, hit 16.6 % (K2 v3: 0.0 / 82.5 / 6.5
/ 11.0 %). Take (4,132) and put (3,550) are 78 % of the actions; the observer names them on 10 % and 0 % of the looks
made during them, saying "holding" (6,002 of 21,207 looks). Classes it sees: cut 95 %, mix 90 %, wash 70 %, open 62 %,
pour 66 %, peel 64 % of looks during them right; for these the memory is the next loss (cut: 65 % of actions named but
no event starts, as one long cutting event covers repeated cuts). Of K2's events, 61 % have another class's action
within 3 s (verb confused or co-occurring), 21 % no action within 3 s.

## E200: Skip unchanged dense looks, but never leave a gap longer than G s (pre-registered 2026-11-30, before running; CPU, after E199)

**Why.** E198: skipping dense looks whose view barely changed beats dropping looks evenly at half the looks, but skips
through quiet stretches (steps seen 71 vs 90 %). The author's order: moments first, then heartbeats. This is the heartbeat.
**Design** (`scripts/e200_skip_gap.py`; E197's dense looks re-scored). E198's frozen rule (thumbnail change, 50 % saved
target), plus a look kept whenever G s have passed since the last kept one; G 4 / 6 / 8 / 12 s. Against evenly dropping
the same number of looks per video; merge rule with no minimum. G is chosen on P03: among G whose mean per-video steps
seen and actions ≥ 2 s seen are not more than 2 points below even dropping, the highest mean F1 gain. Frozen G checked
once on P04 (P04's third use for these looks: E197, E198). Runs after E199, so no CPU job disturbs E199's timing.
**Rule (fixed before).** Met if on P04 the per-video F1-at-3-s difference has an interval above 0 and the lower ends for
steps seen and actions ≥ 2 s seen are ≥ −0.05 (E193's coverage rule).

**Result (2026-11-30, `results/understanding/e200_select_p03.md`, `e200_confirm_p04.md`; objective): met.** P03 froze
G 4 s (the only G keeping coverage within 2 points). P04, 70 % of dense looks kept: F1 at 3 s 0.145 vs 0.133 for even
dropping (+0.012, +0.002 … +0.023); actions ≥ 2 s seen +0.013 (−0.022 … +0.043), steps seen −0.004 (−0.040 … +0.028),
actions seen early +0.035; steps seen early −0.079 (−0.159 … +0.001). Above chance (E202's amendment, after the fact):
+0.003 (−0.005 … +0.012) at 3 s, +0.015 (+0.006 … +0.026) at 1 s. So a 4 s longest gap keeps the step coverage that
E198 lost and saves 30 % of looks with no loss; the gain over even dropping is small.

## E199: Looking whenever the observer is free, in real time, with the frame signals beside it (pre-registered 2026-11-30, before running; GPU, ≈ 12 h)

**Why.** E197's 2 s grid met its rule on the median (1.83 s), but 27 % of its looks take over 2 s, so on a fixed 2 s grid
a live system would fall behind (simulated backlog: p90 4.5 s, worst 15 s). The deployable form is to look whenever the
observer is free, at the newest frame. The week plan also asks what the per-frame signals cost beside the observer
(E192 to E195 measured them alone: about 15 ms per frame).
**Design** (`scripts/e199_live.py`, `data/runs/queue_week120.sh`). Each of the 39 dev videos plays on the wall clock at
4 fps in a camera thread, which also computes E194's signals (flow, residual and hand-zone motion, thumbnail) on every
frame. The 4B with E190's cached2 prompt looks at the newest frame each time it is free. Merge rule with no minimum. Scored
against E190's `current` arm (K2 v3) and E197's dense grid. Objective.
**Rule (fixed before).** The live schedule is the deployable form of E197 if (a) the per-video F1-at-3-s difference live −
K2 v3 has an interval above 0, and (b) the median look time with the signals running is ≤ 2.0 s and the signals keep up
(median ≤ 250 ms per frame, ≥ 99 % of frames done within 0.25 s of arriving). Adoption goes to the author (K2 v3 closed).

**Result (2026-11-30, `results/understanding/e199_live.md`; objective): met.** 584 looks per video (median gap 1.75 s, p90
2.00), median look 1.83 s (p90 2.10), frame age at look start 0.13 s. F1 at 3 s 0.174 vs K2 v3 0.139 (+0.038, +0.025 …
+0.051); against E197's 2 s grid −0.001 (−0.012 … +0.010). Signals beside the observer: 2.1 ms per frame (p99 8.2), 100 %
of frames on time. Above chance: +0.022 (+0.012 … +0.033) over K2 v3 (E202). Disclosed: two PDF builds (seconds) ran
during the first video. So looking whenever free is the live form of E197, and the frame checks cost nothing measurable.

## E198: Skip dense looks when the view has not changed (pre-registered 2026-11-30, before running; CPU)

**Why.** E197: every other look of the dense run only ties K2 v3, so the rate, not the prompt, is the lever. The author
wants recall without losing efficiency. Turned around, a gate could choose which dense looks to skip rather than when to
look: a look at an unchanged view probably adds little.
**Design** (`scripts/e198_skip_static.py`; E197's dense looks re-scored, no new model run). A look is skipped when the
change between its frame and the last kept look is at or below the running quantile `save` of the change values at the
last 10 min of candidate looks (first 20 looks kept). Signals: thumbnail local change (E194), DINOv2 CLS change (E192).
Saves 25 % and 50 %. Against evenly dropping the same number of looks per video. Merge rule with no minimum. The signal
is chosen on P03 (higher mean per-video F1-at-3-s gain over even dropping at 50 % saved); the frozen signal is checked
once on P04 (P04's second use for these looks: E197 scored it whole).
**Rule (fixed before).** Skipping is better than even dropping if, on P04 at 50 % saved, the per-video F1-at-3-s
difference skip − even has an interval above 0. Reported beside: 25 % saved, the loss against all dense looks, E192's
coverage measures.

**Result (2026-11-30, `results/understanding/e198_select_p03.md`, `e198_confirm_p04.md`; objective): met, narrowly, with
a coverage cost.** P03 chose the thumbnail change (+0.010 at 50 % saved, against +0.001 for the embedding). P04 at 50 %
saved (48 % of looks kept): F1 at 3 s skip 0.130, even dropping 0.123 (per video +0.010, +0.001 … +0.019, p = 0.043):
met. But skipping leaves long gaps over still scenes: steps seen 70.9 vs 90.4 %, actions ≥ 2 s seen 64.5 vs 75.1 %;
actions seen early rise 41.2 vs 36.8 %. At 25 % saved, skipping costs almost nothing against all dense looks (−0.003,
−0.008 … +0.003) and beats even dropping by +0.011 (−0.001 … +0.024), but steps seen fall 93.3 → 89.5 %. So a skip
rule alone trades step coverage for starts, as the trigger rules did (E192, E193); it needs a longest gap (a heartbeat),
which comes next in the author's order (E200, after E199, since E199 measures CPU contention and nothing else may run).

## E197 — Denser looks end to end, at a speed the laptop can keep up with (pre-registered 2026-11-30, before running; GPU, ≈ 11 h)

**Why.** E196: without the 3 s minimum, looking every 2 s beats the clock (F1 0.183 vs 0.146), but those looks were taken
at 2.3 s each (cannot keep up live) and with the item list of a 2 s run. E190's reused-instructions prompt takes 1.82 s
with quality held, so a look every 2 s becomes about feasible.
**Design** (`scripts/e189_prefix_cache.py` arm `cached2_2s`, `scripts/e197_dense.py`, `data/runs/queue_week119.sh`). 4B at
448, E190's cached2 prompt, a look every 2 s, all 39 dev videos; merge rule with no minimum event length. Against E190's
`current` arm (K2 v3 prompt, every 4 s, K2 v3 merge rule), same 39 videos. Also every other look of the dense run, to
separate the rate from the prompt. Objective.
**Rule (fixed before).** Dense replaces K2 v3's schedule if (a) the per-video F1-at-3-s difference dense − K2 v3 has an
interval above 0, and (b) the dense run's median look time is ≤ 2.0 s. Adoption still goes to the author (K2 v3 closed).

**Result (2026-11-30, `results/understanding/e197_dense.md`; objective): met.** Per video 544 looks (K2 v3 272). F1 at
3 s: dense 0.172, K2 v3 0.139 (per video +0.039, +0.026 … +0.052, p < 0.001); at 1 s 0.087 vs 0.059, at 5 s 0.219 vs
0.187. Median look 1.83 s (K2 v3 2.34 s): (b) met. Every other look of the dense run (K2 v3's budget, no minimum) ties K2
v3 (+0.002, −0.012 … +0.017), and dense beats it by +0.037 (+0.025 … +0.049): the gain is the rate, not the prompt.
Disclosed after the rule: 27 % of dense looks take over 2 s (p90 2.09 s, p99 2.22 s), so a fixed 2 s grid falls behind
live (simulated backlog p90 4.5 s, worst 15 s); looking whenever free gives a mean spacing of 2.02 s. E199 tests that form.
Proposal for the author (K2 v3 closed): looks whenever the observer is free, with E190's prompt and the minimum event in
looks, not seconds.

## E196 — Is the 3 s minimum event what made denser looks score worse? (pre-registered 2026-11-30, before running; CPU)

**Why.** E185: looking every 2 s scored worse end to end (F1 0.103 vs the clock's 0.146) although it looks inside far more
actions (E191: 100 vs 73 % of 2 to 5 s actions). K2 v3's merge rule absorbs events shorter than 3 s; with a look every
2 s, every one-look event lasts 2 s and is absorbed, so new events cannot start. On the 4 s clock the minimum never acts
(the reason it was lowered to 3 s in E24). So the schedule comparison may be confounded by a time-based minimum.
**Design** (`scripts/e196_min_event.py`). E185's 4B looks re-scored (no new model run; data seen before, disclosed): clock,
every 2 s and the gate, each with the 3 s minimum and with none. F1 at 3 s, per-video paired differences.
**Rule (fixed before).** If every 2 s without the minimum beats every 2 s with it (interval above 0), the minimum is
confounding schedule comparisons, and K2's minimum should be expressed in looks, not seconds (proposed to the author, not
changed here: K2 v3 is closed). The schedule question is then re-asked with that rule: every 2 s (no minimum) − clock
(K2 v3), interval above 0 = denser looks win end to end.

**Result (2026-11-30, `results/understanding/e196_min_event.md`; objective): met.** Every 2 s with no minimum: 255 events per video, recall 0.185, precision 0.180, **F1 0.183**, against 0.103 with the 3 s minimum (+0.094, +0.078 … +0.111) and **the clock's 0.146 (+0.043, +0.033 … +0.054, p < 0.001)**. On the clock and the gate the minimum never acts (143 and 119 events either way). So E185's "every 2 s is worse" was the 3 s minimum absorbing every one-look event: denser looks do help end to end. Proposal for the author: express K2's minimum in looks (one look), not seconds, since it was set for a 4 s clock. E197 checks a dense schedule live-feasibly (real run, not subsampled).

## E195 — Even grid, each look nudged toward a stop moment (pre-registered 2026-11-30, before running; CPU, look times only)

**Why.** E192 to E194: stop signals find action starts; moving looks off an even grid costs step coverage. A look that may
move only a little keeps the grid's coverage and may still land on starts.
**Design** (`scripts/e195_snap.py`). Grid every 4 s (15 looks/min). For each grid time g, the look fires at the first frame
in [g − Δ, g + Δ] whose stop score is ≥ the median of the past windows' maxima, else at g + Δ; observer busy 2 s. Δ = 0.5,
1.0, 1.5 s; stop signals: motion stop (E192), residual stop and hand stop (E194). 9 designs. The plain grid (Δ = 0) is the
reference, which is the 4 s clock itself.
**Protocol (fixed before).** E194's: P03 odd / even halves; a candidate needs actions seen early > 0 and actions ≥ 2 s seen
and steps seen ≥ −2 points against the plain grid on both halves; the best candidate by mean early gain is checked once
on P04 (its third use, disclosed) under E193's rule against the plain grid. No candidate: P04 not touched.
Note: Δ is a clock-anchored design; the author asked for no clock restriction, so a pass here is reported as a trade-off
for the author to decide, not adopted.

**Result (2026-11-30, `results/understanding/e195_p03_halves.md`, `e195_confirm_p04.md`; objective, look times only): not met.** P03: Δ 0.5 s qualified for all three signals with about +1 point on starts; frozen hand stop, Δ 0.5. P04 against the plain 4 s grid: actions seen early −0.006 (−0.023 … +0.008), actions ≥ 2 s −0.005, steps seen −0.013 (−0.056 … +0.023): no effect. Small nudges change nothing; large ones (E192 to E194) cost coverage.

## E194 — Hand-oriented signals for picking moments (pre-registered 2026-11-30, before running; CPU)

**Why.** E192 / E193: motion stop and embedding novelty find action starts better than even spacing, but no design kept
step coverage. The literature search (sources unverified) points to hand motion with camera motion removed, and local
(patch) change rather than whole-image change.
**Signals** (`scripts/e194_hand_signals.py`): residual motion (flow minus its median: camera motion removed, roughly),
residual motion in the hand zone (lower half, middle 60 % of the frame), and a 32 × 32 thumbnail per frame for local
change against the last look (mean of the top quarter of 4 × 4-pixel cell differences).
**Designs** (`scripts/e194_moments.py`): each new signal as rising (onset) and falling (stop) scores, and local change vs
the last look, each alone (controller form, E192) and inside E193's hazard and maxgap (G 6 / 8) designs, at 15 looks/min.
**Protocol (fixed before).** P04 has been used twice (E192, E193), so selection happens inside P03 first: P03's 21 videos
split by sorted order into odd and even halves; a design is a candidate only if, chosen on one half, it also beats evenly
spaced looks on the other half in both directions (actions seen early higher, actions ≥ 2 s seen and steps seen no more
than 2 points lower). If a candidate exists, the best (by mean gain in actions seen early over both halves) is checked
once on P04 under E193's rule; if none, P04 is not touched and the result is that these signals do not help.

**Result (2026-11-30, `results/understanding/e194_p03_halves.md`; objective, look times only): no candidate; P04 not touched.** 20 designs × 2 P03 halves at about 14.5 looks/min. Onset signals (residual / hand-zone motion rising) do not find starts (−0.5 to −3.8 points). Stop signals do, on both halves: hazard + residual stop +4.9 / +3.4, hazard + hand stop +5.5 / +3.6, maxgap 6 + hand stop +8.2 / +4.2; alone +7 to +9; but each loses more than 2 points of steps on at least one half (closest: hazard + residual stop, steps −4.7 / 0.0, actions ≥ 2 s +0.1 / −1.0). Local change vs the last look: +1 to +4 on starts, coverage −1 to −21. Note (not a rule change): about 100 steps per half, so 2 points is 2 steps. Across E192 to E194 the stop signals find starts consistently, and moving looks off an even grid consistently costs step coverage. Cost: these signals are CPU only (39 videos, about 170,000 frames, in about 8 minutes: about 3 ms per frame with decoding).

## E193 — Moments plus spreading (pre-registered 2026-11-30, before running; CPU, look times only)

**Why.** E192: motion stop finds action starts better than even spacing (+6 points seen early on P04, replicated) but
change-driven rules look in bursts and lose whole steps. The author's phase 2: after the moment rules, think about
heartbeats; the gate must not be restricted by a clock.
**Designs** (`scripts/e193_spread.py`), observer busy 2 s, triggers while busy dropped: **hazard** (fire when the score's
recent percentile × seconds since the last look passes a threshold steered to the target rate: no clock, no fixed
period), with motion stop and, for comparison, ssim drop, depth peak and novelty vs last look; **maxgap** (E192's frozen
motion-stop controller plus a forced look after G = 5 / 6 / 8 / 10 / 12 s of silence; the controller counts all looks);
**window** (one look per 60 / rate s window at the first frame ≥ the median of past window maxima, else the window's last
frame; from the literature search, unverified source). Targets 10 / 15 / 20 looks/min.
**Protocol (fixed before).** Sweep on P03 (21 videos). Freeze the design with the largest gain in actions seen early at
15/min among those whose actions ≥ 2 s seen and steps seen are no more than 2 points below evenly spaced looks (if none
qualifies: the one with the smallest coverage loss). Check once on P04. Disclosed: P04 is used a second time here
(E192 confirmed a different rule on it); a design that passes is then checked once more, end to end, before adoption.
**Rule (fixed before), on P04, per video against evenly spaced looks with the same count:** (a) actions seen early, interval
above 0; (b) lower end ≥ −0.05 for actions ≥ 2 s seen and for steps seen. If met: an observer run of the design
(separately pre-registered) and a measurement of the signal's cost beside the observer.
**P03 sweep and freeze (2026-11-30, `results/understanding/e193_sweep_p03.md`), before P04 was scored.** At 15/min, qualifying designs (coverage within 2 points): hazard + ssim drop (early −0.2) and **hazard + novelty vs last look (early +2.6; actions ≥ 2 s −1.5, steps −2.0): frozen**. Not qualifying: maxgap G 8 (early +7.2 but steps −4.8), maxgap G 6 (+5.0, steps −4.0), hazard + motion stop (+2.9, steps −5.2), window (+1.7, steps −4.0). Every design loses 7 to 24 points on steps seen early (not part of the freeze criterion).

**Result (2026-11-30, `results/understanding/e193_confirm_p04.md`; objective, look times only): not met (by (b) on steps).** P04, 18 videos, hazard + novelty at 14.5 looks/min vs evenly spaced looks with the same count (and the 4 s clock at 15.0): actions seen early 38.1 vs 35.1 % (clock 37.9), **+0.032 (+0.015 … +0.049), p = 0.003**; actions ≥ 2 s seen 76.3 vs 75.6 % (clock 79.5), +0.026 (−0.017 … +0.069); steps seen 87.7 vs 89.0 % (clock 90.9), −0.006 (−0.058 … +0.045): lower end below −0.05; steps seen early 57.8 vs 63.0 % (clock 70.1), −0.030 (−0.132 … +0.073). With only about 10 steps per video the step intervals are wide; the threshold stays as registered. Against the clock the design is level on starts with 3 % fewer looks but 3 points less coverage, and clearly worse on step starts. The clock stays.

## E192 — Which rule picks the right moments to look? (pre-registered 2026-11-29, before running; signals ≈ 40 min GPU, rules CPU)

**Why.** E191: the gate (with its 4 s cap) sees fewer actions than evenly spaced looks at the same budget. The author
(2026-11-29): the gate must not be restricted by a clock; test all the possible algorithms for picking the right moments
first, and only afterwards think about heartbeats; keep the model's efficiency and as much of the information as possible;
no tuning to HD-EPIC.
**Signals** (`scripts/e192_frame_signals.py`): every frame at 4 fps of the 39 dev videos: SSIM to the previous frame,
DINOv2-small CLS embedding, Farneback optical-flow magnitude. Stored, so rules are compared offline without the observer.
**Rules** (`scripts/e192_moments.py`), each causal and on its own (no heartbeat, no maximum gap, no clock): evenly spaced
(reference) and random (sanity) at the same rate; SSIM drop vs the previous frame; embedding change vs the previous frame;
embedding novelty vs the last look; StreamRAG depth peaks (the current gate's signal); the settle rule; motion onset
(flow rising); motion stop (flow falling); and any rule the literature search adds before the P03 sweep ends.
**Added before the sweep ran (2026-11-29, from the literature search; its sources are unverified):** prediction error
(the next embedding predicted by a moving average, α 0.3; after Aakur and Sarkar 2019, STREAMER) in place of CUSUM, and
a third form for every rule, a **rate controller** (the quantile steered after every frame toward a target looks per
minute, after event-triggered sampling under a rate constraint): the budget is held without a clock. Window rules (one
look per 4 s window) and early-firing clocks are clock designs and wait for the heartbeat phase, as the author asked.
A smoke test on 2 P03 videos (looked at before the sweep, disclosed) showed change-driven rules looking in bursts
(median gap 2.5 s, longest 48 s).
**P03 sweep (2026-11-30, `results/understanding/e192_sweep_p03.md`) and freeze, before P04 was scored.** No rule beats evenly spaced looks on the primary measure: at 15 looks/min, actions ≥ 2 s seen 81.4 % evenly spaced; best rules motion stop −4.2 points (controller and threshold, drop), random −5.1, motion onset −7.5, the gate's depth peaks −14.0, novelty −19 to −25. Change-driven rules do land on starts: actions seen early +0 to +4 points for most, motion stop +7 to +9 (10 to 15/min); but they look in bursts and leave long blind spells (steps seen −5 to −37). Frozen for P04: **motion stop, controller form (rate held without a clock or tuning), drop, target 16 looks/min** (≈ 15/min realised on P03; the controller form chosen over the tied threshold form because it needs no dataset-specific threshold). Each in two forms: a fixed threshold, and a running quantile (fires when its score exceeds the
(1 − r) quantile of its own past scores, so the rate is set by r with no dataset tuning). The observer is busy for 2 s per
look: triggers while busy are either dropped or deferred to when it is free (both tried).
**Measures** (E191's): an action is *seen* if a look falls inside it, *seen early* if inside its first 3 s; units: actions
of the 11 mapped verb classes by length, and recipe steps. Every rule is swept over its parameter and compared at equal
budget (looks per minute) with evenly spaced looks, at 1 look per 3, 4 and 6 s.
**Protocol (fixed before).** Exploration on P03 only (20 videos). The best rule on P03 (primary measure: actions ≥ 2 s
seen, at 1 look per 4 s) and its parameter are frozen, then checked once on P04 (19 videos). P08 is not touched.
**Rule (fixed before), on P04.** The frozen rule becomes K2's moment selector if, per video at the same budget, (a) its
share of actions ≥ 2 s seen beats evenly spaced looks with an interval above 0, and (b) the lower end of its difference
in recipe steps seen early is ≥ −0.05. If met, an observer run (separately pre-registered) checks the whole chain;
heartbeats and maximum gaps come after that. If no rule beats even spacing, the finding is that evenly spaced looks are the
moment selector to beat, and faster looks are what raise recall.

**Result (2026-11-30, `results/understanding/e192_confirm_p04.md`; objective, look times only): not met.** P04 (18 videos; P03 has 21, not 20 / 19 as written above), 14.9 looks/min, against evenly spaced looks with the same count per video: actions ≥ 2 s seen 73.3 vs 76.6 % (−0.026, −0.072 … +0.020); **actions seen early 41.1 vs 36.6 % (+0.060, +0.034 … +0.089, p < 0.001)**; steps seen 77.9 vs 90.3 % (−0.140, −0.247 … −0.055); steps seen early −0.058 (−0.244 … +0.105). Finding, replicated on a held-out participant: when hand / camera motion stops, an action is starting more often than chance, so motion stop finds starts; but rules driven by change alone look in bursts and leave blind spells, which cost whole steps. No moment rule on its own beats even spacing for coverage; phase 2 (E193) adds spreading.

## E191 — Does the gate look while things happen? (pre-registered 2026-11-29, before running; CPU, minutes)

**Why.** The author (2026-11-29): no tuning of the gate for HD-EPIC, but the gate must have high recall of the moments
that matter, otherwise it leaves little for the rest of K2. E185 scored the whole chain (observer + memory); this scores
the schedule alone: a moment the schedule never looks at cannot be recovered later.
**Design** (`scripts/e191_look_coverage.py`). Look times only, 39 dev videos: the clock (every 4 s), the gate (E185's
gate looks: config/gate.yaml with the 4 s cap, as is), every 2 s, and a clock with the gate's budget (same number of looks
per video). An action or recipe step is *seen* if a look falls inside it, *seen early* if inside its first 3 s. Units:
narrated actions of the 11 mapped verb classes, by length (< 2 s, 2 to 5 s, ≥ 5 s), and recipe steps (step_times).
Objective, no model. Limits: the gate's own looks before the 4 s cap are not stored, so the uncapped gate is not measured.
**Rules (fixed before)**, share seen per video, on actions ≥ 2 s and on recipe steps: (a) the gate places looks better than
evenly spaced ones if gate − (clock with the gate's budget) has an interval above 0 on both; (b) the gate's recall can
stand in for the clock's if gate − clock (every 4 s) has a lower end ≥ −0.05 on both. Neither met: the clock stays as
E185 found, and the gate's design (not its thresholds) is what would need changing.

**Result (2026-11-29, `results/understanding/e191_look_coverage.md`; objective): (a) not met, (b) not met.** Share seen (a look inside the action): actions 2 to 5 s: clock 73 %, gate 57 %, the clock with the gate's budget 60 %, every 2 s 100 %; actions ≥ 5 s: 100 / 99 / 100 / 100 %; actions < 2 s (75 % of all): 26 / 22 / 20 / 51 %; recipe steps: 93 / 92 / 90 / 95 %. Seen early (first 3 s) of recipe steps: clock 71 %, gate 52 %. Per video, actions ≥ 2 s: gate − equal-budget clock −0.036 (−0.067 … −0.005), gate − clock −0.132 (−0.162 … −0.102); recipe steps: +0.021 (−0.019 … +0.063) and −0.017 (−0.045 … +0.009). The gate as configured does not find the moments: with the same number of looks, evenly spaced looks see more of the 2 to 5 s actions, and its saving comes from skipping, mostly at the starts. Steps are long enough that every schedule sees about 92 %, but the gate sees them later. The schedule also sets K2's ceiling: even the 4 s clock never looks at 27 % of 2 to 5 s actions and 74 % of actions under 2 s; only faster looks raise it. The clock stays.

## E190 — Reused instructions with the answer format restated after the image, on all 39 videos (pre-registered 2026-11-28, after seeing E189; GPU, ≈ 10 h)

**Why.** E189 saved 28 % of a look but its quality interval reached −0.033. The reuse itself barely changes outputs
(16 / 20 identical), so the loss is most likely the reorder: the format instructions now sit far from the image. Peek
disclosed: this design follows E189's result.
**Design** (`scripts/e189_prefix_cache.py` arm `cached2`, `score190`; `data/runs/queue_week118.sh`). As E189's cached arm,
with the closing line after the image restating the format in about 40 tokens (not reused, since it follows the image):
"Answer now for this image, in exactly three lines: / Food: the food and how it looks / Action: one verb from the list,
then the object / Thing: name: how it looks or where it is = its number in the list, or = new". All 39 dev videos (P03 +
P04), 4B every 4 s at 448; the current arm (K2 v3 prompt) extended from E189's 12 videos to all 39. Scoring as E185.
**Rule (fixed before).** The same as E189: cached2 replaces K2 v3's prompt if its median time per look is ≥ 25 % lower
and the lower end of the per-video F1-at-3-s difference interval is ≥ −0.02.

**Result (2026-11-28, `results/understanding/e190_prefix_cache.md`; objective): not met (quality yes, speed no).** 39 videos, same run. Median s per look 2.34 (K2 v3) vs 1.82 (reused, format restated): −22 %, short of 25 %; the restated format (about 40 tokens after the image) is read every look. F1 at 3 s 0.139 vs 0.139 (1 s 0.059 vs 0.055, 5 s 0.187 both); per video +0.005 (−0.007 … +0.017), p = 0.46: quality holds. K2 v3's prompt stays under the rule. Note: the report's reuse-check line is E189's check (the E189 prompt), not rerun for this prompt.

## E189 — Reuse the fixed part of the prompt between looks (pre-registered 2026-11-28, before running; GPU, ≈ 3 h)

**Why.** E188's rule: reading the prompt is 77 % of a look (1.44 of 1.88 s at 448), so the next speed test is caching
the fixed prompt text. In K2 v3 the item list comes before the instructions, so nothing can be reused; mlx-vlm's own
prompt cache only reuses a prefix when the rest is text, and cannot trim Qwen3.5's linear-attention state.
**Design** (`scripts/e189_prefix_cache.py`, `data/runs/queue_week117.sh`). The same instructions moved first, then the item
list, then the image and a closing line ("Answer now for this image, in exactly three lines."). The model's state after
the instructions (263 tokens) is computed once and copied into each look, with the full prompt's image positions. Check
before the run (`check`, first 20 looks of one video, the reordered prompt with and without reuse): 16 / 20 identical;
the other 4 differ in wording, from splitting the computation in two (4-bit rounding), and the item list then diverges.
Arms on the 12 E187 videos, 4B every 4 s at 448: **current** (K2 v3 prompt, as is) and **cached** (reordered + reuse),
timed in the same run. Scoring as E185 (verb-class entries vs narrated action starts). Objective.
**Rule (fixed before).** The cached prompt replaces K2 v3's if its median time per look is ≥ 25 % lower and the lower end
of the per-video F1-at-3-s difference interval is ≥ −0.02.

**Result (2026-11-28, `results/understanding/e189_prefix_cache.md`; objective): not met (speed yes, quality not shown).** 12 videos, same run. Median s per look 2.32 (K2 v3) vs 1.66 (reused): −28 %. F1 at 3 s 0.145 vs 0.131 (1 s 0.062 vs 0.055, 5 s 0.193 vs 0.169); per video −0.012 (−0.033 … +0.010), p = 0.31: the lower end is below −0.02, so K2 v3's prompt stays. The drop is not significant, and the reuse itself changes few outputs (16 / 20), so the reorder is the likely cause; E190 tests a restated format on all 39 videos.

## E188 — Where a look's time goes (pre-registered 2026-11-28, before running; GPU, ≈ 10 min)

**Why.** E187: a quarter of the pixels (224 vs 448) saved only 19 % of a look's time, so reading the image is not most of
the look, as the progress report assumed. Before the next speed test, measure the parts.
**Design** (`scripts/e188_look_profile.py`). The 4B (K2 v3 prompt with the item list), 30 looks every 4 s on each of the
first 3 E187 videos, at 448 and 224. Per look from mlx-vlm's stream stats: prompt tokens and reading time (image + text),
answer tokens and writing time, and the rest of the wall time. Objective (timings).
**Rule (fixed before).** At 448: if writing the answer is ≥ 50 % of a look (median share), the next speed test is a
shorter answer; if reading is ≥ 50 %, caching the fixed text of the prompt; otherwise both, in that order.

**Result (2026-11-28, `results/understanding/e188_look_profile.md`; objective timings): reading.** 3 videos × 30 looks. At 448: 1.88 s per look, 511 prompt tokens read in 1.44 s (77 %), 14 answer tokens written in 0.33 s (18 %), the rest 0.02 s. At 224: 1.29 s, 352 tokens, 0.95 s (74 %), 0.31 s (24 %). The fixed instruction text is about 250 of the 511 tokens (the image about 160 more at 448 than at 224). Next: caching the fixed text (E189). The look here is faster than in E185 / E187 (2.33 s; same 448 images): a different generation call (stream) and fewer competing processes; timings are compared only within one run.

## E187 — Smaller images per look, for speed (pre-registered 2026-11-27, before running; GPU; queued after E185)

**Why.** The author (2026-11-27): focus on what lowers the delay to the user. Most of a look's time is reading the
image (research summary, architecture PDF §6); the image's token count scales with its pixel count.
**Design** (`scripts/e185_hd_epic.py look qwen35_4b_mlx4 V SIZE 4`, `score187`; `queue_week116.sh`). 12 HD-EPIC dev
videos (random, seed 0); the 4B every 4 s with the frame resized to 320 × 320 and 224 × 224, against E185's 448 × 448
looks (every other one). Scoring as E185 (verb-class entries vs narrated action starts).
**Rule (fixed before).** A smaller image replaces 448 × 448 if its median time per look is ≥ 25 % lower and the lower
end of the per-video F1-at-3-s difference interval is ≥ −0.02.

**Result (2026-11-28, `results/understanding/e187_image_size.md`; objective): not met for either size.** 12 videos. Median seconds per look 2.33 (448), 2.00 (320, −14 %), 1.88 (224, −19 %); F1 at 3 s 0.148 / 0.143 / 0.131. 320 − 448 −0.004 (−0.018 … +0.008), 224 − 448 −0.010 (−0.023 … +0.005): quality holds at 320 but neither saves 25 %. 448 × 448 stays. A quarter of the pixels saves under a fifth of the time, so most of a look is not the image: E188 measures the parts.

## E185 — K2 on HD-EPIC: 2B vs 4B, clock vs gate, and how late actions reach the memory (pre-registered 2026-11-27, before running; GPU, ≈ 13 h + transcode)

**Why.** The author picked HD-EPIC (2026-11-27). Its actions are timed by ≥ 3 annotators, so the open schedule question
(D1: clock vs look-when-something-changes, which the author doubts CaptainCook4D answered right) and the 2B question
(faster looks) can be settled on thousands of actions instead of 33 hand marks.
**Design** (`scripts/e185_hd_epic.py`, `scripts/hd_epic_small.sh`, `queue_week116.sh`). P03 + P04 (39 videos), re-encoded
448 × 448 at 4 fps. The observer (K2 v3 prompt with the item list) on the frame every 2 s, 4B and 2B. Schedules from the
same looks: every 2 s; the clock (every 4 s = every other look); the gate (config/gate.yaml on the 4 fps stream + 4 s
cap, each gate look snapped to the nearest 2 s look). K2 v3 merge rule on the action notes. Against narrated action
starts of the 11 verb classes the observer's verbs map to (`VMAP`): recall, precision, F1 at τ ∈ {1, 2, 3, 5, 10} s;
chance by random shifts; median delay from the action start to the matching entry being written (entry time + look
time); per-video paired differences, sign-flip test, bootstrap interval.
**Rules (fixed before).** (a) The 2B replaces the 4B if the lower end of the per-video 2B − 4B F1-at-3-s interval
(clock) is ≥ −0.02. (b) The gate replaces the clock if gate − clock F1 at 3 s (4B) has an interval above 0; the clock
stays if the interval is below 0; otherwise the schedule with fewer looks is kept.
**Notes.** Item-list dynamics differ between schedules subsampled from 2 s looks (identity is not scored here). HD-EPIC's
actions are very fine (median 1.25 s), so absolute F1 is low; the comparisons are what count. Nothing seen before.

**Result (2026-11-28, `results/understanding/e185_hd_epic.md`; objective, no model judge): (a) not met, (b) the clock stays.** F1 at 3 s, 4B: clock 0.146 (272 looks per video), gate 0.129 (214), every 2 s 0.103 (544); 2B clock 0.115; chance 0.035 (4B clock). (a) 2B − 4B (clock) −0.029 (−0.040 … −0.019), p < 0.001: the lower end is below −0.02, so the **4B stays K2's observer** and E182's provisional switch is reversed. (b) gate − clock (4B) −0.018 (−0.029 … −0.006), p = 0.004: the interval is below 0, so the **clock stays**. Every 2 s − clock −0.050 (−0.063 … −0.038): more looks lower recall (0.066 vs 0.116 at 3 s) under the K2 v3 merge rule (not tested further). Delay, action start to the matching entry being written (median, hits within 5 s): 4B clock +2.4 s, gate +2.5 s, every 2 s +2.1 s; 2B +1.4 s (its looks take 1.24 vs 2.34 s). The 2B is faster per look but catches fewer actions; on CaptainCook4D (E182, model-judged questions) it had matched the 4B. The e182_review blind page stays useful as a check of which memory reads better by eye, but it no longer decides anything.

## E183 — withdrawn (2026-11-27) before it ran
Superseded by E185 (2B vs 4B on HD-EPIC's thousands of timed actions instead of 33 hand marks; the live delay of the
2B can be measured afterwards if it wins). **E182 amended** before its second arm ran: the Qwen3-VL 8B arm was dropped
at the author's request ("the focus is lowering the inference time"); the 2B arm and its rule are unchanged.

## E186 — Each thing's appearance as an e-means running average (pre-registered 2026-11-27, before running; CPU, minutes)

**Why.** The author (2026-11-27) asked to test the e-means clustering idea (arXiv:2611.09501). The item list is an online
clustering of sightings (each thing = a cluster); e-means updates each cluster with exponential moving averages of its
count and sum, so the prototype follows the recent look (a bowl that fills up, a pan that heats) instead of a flat mean.
**Design** (`scripts/e186_emeans_proto.py`): E184's replay and labels, primary encoder; prototypes: plain mean (E184),
last sighting, e-means γ 0.8 (primary) and γ 0.5.
**Rule (fixed before).** The e-means running average (γ 0.8) replaces the plain mean if its AUROC is at least the
mean's and it blocks at least as many wrong links that the storage rule keeps (at 95 % of right links kept).
**Disclosure.** The plain mean's numbers are known (E184: 0.87; 2 extra blocked). 11 wrong links: a small test.
**Result (2026-11-27, `results/understanding/e186_emeans_proto.md`): not met.** AUROC: plain mean 0.87, e-means γ 0.8 0.86, γ 0.5 0.84, last sighting 0.82; each blocks 3 to 4 of 11 wrong links, 2 of them kept by the storage rule. The running average does no better than the plain mean on these short sequences (things are seen a few times); the mean stays.

## E184 — An image embedding stored with each thing: does appearance separate right and wrong links? (pre-registered 2026-11-27, before running; CPU, minutes)

**Why.** The author (2026-11-27) asked to test "saving an embedding with each thing for anchoring". It was designed
(E35, Notes/21) and pre-registered once (E21 arm b) but never run. The registry's remaining errors are look-alike
storage things and splits (the butter bowl in the architecture PDF).
**Design** (`scripts/e184_anchor_embedding.py`). Replay `dev21n`'s registry on the 3 audited videos (as
`e21c_counterfactual.py`); each thing keeps the embeddings of the seconds it was seen in; at each author-labelled
sighting (78 same, 11 different), similarity = cosine of that second's embedding to the mean of the thing's earlier
sightings (AMEGO-style averaging, T75). Primary encoder `dinov2_l14_hand` (E41's hand-object crop, the whole frame when
no hand box); `dinov2_l14` and `siglip2_so400m` reported. AUROC; at the threshold keeping 95 % of same links, wrong links
blocked, and how many of those the storage rule (E21c) kept.
**Rule (fixed before).** Appearance matching is worth adding to the registry if, with the primary encoder, AUROC ≥ 0.75
and it blocks ≥ 2 wrong links that the storage rule keeps (at 95 % of right links kept).
**Disclosure.** E21c's counts against these labels are known (storage rule blocks 7 of 11, wrongly blocks 4 of 78); the
embeddings' similarities on these sightings have not been looked at. Only 11 wrong links: a small test.
**Result (2026-11-27, `results/understanding/e184_anchor_embedding.md`): met.** Primary (hand-object crop, DINOv2-L): AUROC 0.87 (median similarity same 0.75 vs different 0.38); at 95 % of right links kept it blocks 3 of 11 wrong links, 2 of them among the 4 the storage rule keeps. Whole frame DINOv2 0.88, SigLIP 2 0.91 (blocks 6 of 11). Together with the storage rule: wrong links blocked 7 → 9 of 11, right links kept 74 → 70 of 78. The whole frame is as good as the crop, so part of the signal is the place, not the object. Candidate for the registry (an encoder at look times only, ≈ 0.25 frames / s); next: put it in the registry, test splits too (the bowl), and confirm on a dataset with object-movement labels.

## E183 — K2 alone live with the Qwen3.5 2B observer (pre-registered 2026-11-27, before running; GPU, ≈ 11 h; queued after E182)

**Why.** The author (2026-11-27): the 2B "could be a huge win". It tied the 4B on the 3-video screen (E23, 44 vs 44 %) at
≈ 1.7 × the speed; E182 tests it offline on the final setup; live, a faster look means a fresher frame per look and less
delay.
**Design** (`scripts/queue_week115.sh`, `scripts/e183_live_2b.py`; `e179_live_k2only.py` now takes `E179_MODEL`). E179's
live K2-alone loop with the 2B (observer every 4 s, latest frame), two runs (`_k2only_2b`, `_k2only_2b_r2` → runs
`e179_live_2b`, `e179_live_2b_r2`); the 9B reader (one question per call) on run 1. Against the 4B's two live runs
(E179, E181) and E180's read.
**Rule (fixed before).** The 2B can replace the 4B live if (i) its note delay p95 is ≤ 8 s on every video in both runs,
(ii) its mean L1 hits at 5 s over the two runs are ≥ the 4B's mean (13 of 33) − 3, and (iii) its understanding is ≥ the
4B's (E180 run 1) − 8 points. All three needed.
**Disclosure.** The 4B's live numbers are known (E179–E181).

## E182 — Observer models re-compared under the final K2 v3 setup (pre-registered 2026-11-26, before running; GPU, ≈ 9 h)

**Why.** The author (2026-11-26) asked whether the smaller / larger models were ever compared again after the memory
changes. They were not on the final setup: the 12-model comparison (E08) used the first memory rule and prompt; the
lighter-model screen (E23) used the 6 s rule on 3 videos; only the 8B was re-run with the 3 s rule (E24: 4B 48 vs 8B 44 %)
and only MiniCPM-V on all of dev later. K2 v3 (`food_any` + `anchor_names2` + claims + pointer strip) was never run with
another observer.
**Design** (`scripts/queue_week114.sh`, `scripts/e182_models.py`). `k2 run --observe food_any` (gate + cap 0.25/s, as
`dev38`) with Qwen3.5 2B and Qwen3-VL 8B (MLX 4-bit) on all 14 dev videos → run `e182_models`; memory by `k2 eval`
(K2 v3 memory); the local 9B reader, one question per call; against the 4B's `dev38_clean` (same reader mode).
**Rule (fixed before).** The 8B replaces the 4B if its understanding is ≥ 8 points higher (the local reader's noise
bar); the 2B replaces it if it is no more than 3 points lower (it is ≈ 1.7 × faster). Otherwise the 4B stays.
**Disclosure.** The 4B's `dev38_clean` score (45.0 %) is known.
**Result (2026-11-27, `results/understanding/e182_models.md`): met.** Understanding 44.8 % vs the 4B's 45.0 % (−0.3, −2.3 … +1.6; model-judged); 1.30 vs 2.54 s per look (objective: about 2 × faster). By type: *now* 36.6 vs 34.5 %, *order* 70.5 vs 75.9 %, presence 52.1 vs 53.6 %, error 56.4 vs 53.2 %, *when* ±10 s 8.1 % both (types not tested; *order* is the largest drop). Under the rule the 2B replaces the 4B as K2's observer; E185 (a), fixed before this result, checks the same choice on HD-EPIC's timed actions, and the 4B comes back if (a) fails. **Reversed by E185 (2026-11-28): (a) not met, the 4B stays.** Blind page `results/understanding/e182_review.html` (`scripts/e182_review.py`: 28 moments where the two memories differ, names hidden).

## E181 — K2 alone live, repeated: is a 3-onset gap run-to-run noise? (pre-registered 2026-11-26, before running; GPU, ≈ 4 h)

**Why.** E179's L1 at 5 s (12 / 33) was 3 below E178's (15) and 5 below the simulation's; live runs are not
deterministic (which frame the observer gets depends on timing). The protocol asks for the noise floor before reading
a gap. **Design** (`scripts/queue_week113.sh`, `scripts/e181_repeat.py`): E179 exactly again (`E179_TAG=_k2only_r2` →
run `e179_live_r2`; the script's only change is that tag), L1 against the author's onsets, per-onset agreement at 5 s.
**Rule (fixed before).** The E178 − E179 gap (3 of 33) is within run-to-run noise if the repeat differs from E179 by
≥ 3 at 5 s, or ≥ 3 onsets are hit in only one of the two runs.
**Disclosure.** E179's counts are known.
**Result (2026-11-26, `results/understanding/e181_repeat.md`): met.** The repeat hits 14 / 33 at 5 s (E179 12; 1 / 2 / 3 s identical, 10 s 20 vs 19), same note count and delays. But **8 of 33 onsets are hit in only one of the two runs** (9 in both, 16 in neither). So the E178 − E179 gap is within run-to-run noise, and a single live run's L1 count moves by about ± 2–3 of 33. Protocol consequence: live L1 is reported as the mean of ≥ 2 runs, and a live-vs-live rule needs a margin above that noise (or the per-onset hit rate over repeats).

## E180 — The 9B reads K2-alone's live log (E179) (pre-registered 2026-11-25, before running; GPU, ≈ 5.5 h)

**Why.** E179 showed K2 alone keeps up live but had no reader pass; its L1 at 5 s was 3 lower than E178's. Does the
real-time log still answer questions as well?
**Design** (`scripts/queue_week112.sh`, `scripts/e180_read_k2only.py`). The 9B reads run `e179_live` one question per
call (`bits`), then *when* with never-unknown (`bitsw`), as E178. Compared with E178 (and `dev38_clean`, reported):
legacy understanding (paired video bootstrap, 2,000) and *when* against the author's onsets (Part B, τ sweep).
Questions are answered on the whole log (as E178), not truncated at the question time.
**Rule (fixed before).** K2 alone's live log reads as well as E178's if (i) its understanding is ≥ E178's − 8 points and
(ii) its *when* answers within 10 s of the onset (Part B) are ≥ E178's − 3 of 26. Both needed.
**Disclosure.** E178's scores are known (44.2 %; 9 / 26).
**Result (2026-11-26, `results/understanding/e180_read_k2only.md`): met.** Understanding 43.7 % vs E178 44.2 % (−0.5, −2.3 … +1.4; simulation 45.0 %); *when* within 10 s of the onset 8 vs 9 of 26 (5 s: 5 vs 8). *Now* 36.0 vs 39.4 %, order 68.8 vs 72.3 %, presence 52.9 vs 49.3 % (types not tested). So the real-time K2-alone log reads about as well as the lagging one; with E179 it is the recipe-free live K2 reference. Whole-log reading, not truncated at question time; *now* is model-judged (9B).

## E179 — K2 alone, live: does the memory keep up with the wall clock without the tracker? (pre-registered 2026-11-25, before running; GPU, ≈ 4.5 h)

**Why.** E178 met on content but not in time: with the recipe tracker's three encoders and the observer sharing the
Mac's GPU, the loop fell steadily behind the video (lag up to 15 min), so under the protocol's L3 rule (only entries
written before the question) most recent facts would be missing. The tracker is Fusion; K2 alone is the observer.
**Design** (`scripts/e179_live_k2only.py`, `scripts/queue_week111.sh`). 1 fps frames of each of the 14 dev videos decoded
as the loop goes, paced to the wall clock; the observer (Qwen3.5 4B MLX, `food_any`, K2 v3) in a thread on the latest
frame every 4 s (missed slots skipped), no encoders, no tracker. Memory as E75 builds it, step track removed → run
`e179_live`. No reader pass (L1 is K2's score in the protocol). Compared with E178 and `dev38_clean`: L1 against the
author's onsets (E174's verb classes, τ ∈ {1, 2, 3, 5, 10} s); the note delay (written − observed) per video; L1 at 5 s
counting only entries written ≤ 10 s after the onset (reported).
**Rule (fixed before).** K2 alone keeps up live if (i) its note delay p95 is ≤ 8 s on every video and (ii) its L1 hits at
5 s are ≥ E178's − 3 of 33. Both needed.
**Disclosure.** E178's and `dev38_clean`'s L1 counts are known (15 and 17 of 33 at 5 s).
**Result (2026-11-25, `results/understanding/e179_live_k2only.md`): met.** (i) Note delay p95 3.7–3.8 s on every video (median 3.2–3.6 s, max 4.8 s; E178: p95 135–855 s, growing with video length). (ii) L1 at 5 s 12 / 33 vs E178's 15 (margin exactly used; 1 / 2 / 3 / 10 s: 8 / 10 / 11 / 19 vs 2 / 7 / 10 / 20; simulation 6 / 9 / 13 / 17 / 22). Counting only entries written ≤ 10 s after the onset: **12 / 33 vs 0 / 33**. So K2 alone is real-time on the Mac; the tracker's encoders were what made E178 fall behind. The 5 s count is 3 lower than E178's and 5 lower than the simulation's (n = 33, not tested); the 1 s count is the best of the three. Objective (timings, and one annotator's onsets); no blind page (no model-judged claim).

## E178 — A recipe-free live K2 memory: the observer on a fixed 4 s clock, no step track (pre-registered 2026-11-25, before running; GPU, ≈ 6 h)

**Why.** Decision audit (2026-11-25): every live memory on file (`e93_live`, `e9x`) calls the observer at the
recipe-trained tracker's step changes, and carries its step track, so it is Fusion; there is no recipe-free live K2
memory, which is what the protocol (Notes/24) scores, with the time each entry was written.
**Design** (`scripts/queue_week110.sh`, `scripts/e178_live_free.py`). `proto_live.py` as E93 (`PROTO_HEADS=3
PROTO_DEGRADE=1`) but `PROTO_TRIG=0`: the observer (Qwen3.5 4B, `food_any`) on the latest frame every 4 s whatever the
tracker says, all 14 dev videos paced to the wall clock (the tracker still runs, as in the deployed system, but nothing
of it enters the memory). Memory as E75 builds it (K2 v3) with the step track removed → run `e178_live`; the 9B reads it
one question per call (`bits`), then *when* with never-unknown (`bitsw`). Compared with the recipe-free simulation
`dev38_clean` (same reads): (a) L1 against the author's onsets (E174's verb classes; hits at τ ∈ {1, 2, 3, 5, 10} s;
median delay from the onset to when the matching entry was written = observed time + the note's delay); (b) *when*
answers against onsets (Part B); (c) the legacy understanding score, paired video bootstrap.
**Rule (fixed before).** The recipe-free live memory is as good as the simulation if (i) its L1 hits at 5 s are ≥ the
simulation's − 3 of 33 and (ii) its legacy understanding is ≥ the simulation's − 8 points (E75's margin). Both needed.
**Disclosure.** `dev38_clean`'s L1 count (17 / 33 at 5 s) and *when* hits are known (E174).
**Result (2026-11-25, `results/understanding/e178_live_free.md`): met.** (i) L1 at 5 s 15 / 33 vs 17 / 33 (1 / 2 / 3 / 10 s: 2 / 7 / 10 / 20 vs 6 / 9 / 13 / 22); (ii) understanding 44.2 % vs 45.0 %, −0.9 (−2.6 … +0.7). *When* against onsets (Part B) 9 vs 9 of 26 within 10 s. So the content of a recipe-free live log is as good as the simulation's, slightly less precise at 1–3 s. **Not real-time:** the Mac does not keep up: each video's processing falls behind the wall clock steadily (median lag 69–450 s per video, up to 15 min at the end of the longest), so the median onset → entry-written delay of the 5 s hits is +123 s. Under the protocol's L3 rule (only entries written before the question) this log would lose most recent facts; the latency is a hardware / scheduling problem (the observer every 4 s plus three encoder heads on one Mac GPU), to be measured on the 5090 or with a lighter observer clock, not a content problem.

## E177 — The note-truth judges against the author's 56 labels, and a judge from another model family (pre-registered 2026-11-25, before running; GPU)

**Why.** Protocol 2026-11-25: note truth (E20 / E31: is what the observer's ACTION note says true of the frames) is the
only recipe-free, start-free quality score on file (decision audit), and its local 9B judge is the observer's family
(Qwen3.5). E20b checked the API judge against the author (true-vs-wrong 86 %); the local 9B was not re-checked with a
chance-corrected agreement.
**Design** (`scripts/e20_note_truth.py --judge local:lmstudio-community/gemma-4-E4B-it-MLX-4bit --run dev06b --standard
author --only-author-keys`, then `scripts/e177_note_judge_check.py`; `scripts/queue_week109.sh`). Gemma 4 E4B judges the
56 author-labelled `dev06b` segments (3 frames each, author's standard prompt). Each judge (9B: its cached verdicts;
Gemma: new; the 2026-11-12 API judge: historical, reported only) vs the author: exact agreement, true-or-partly vs wrong,
linear-weighted κ over correct / partly / wrong.
**Rule (fixed before).** Gemma replaces the 9B as the note-truth judge if its weighted κ is at least the 9B's and ≥ 0.40.
**Disclosure.** The 9B's verdicts on these 56 are cached and may have been summarised before (E31); its κ has not been
computed in this session. The 56 are three videos only.

**Result (2026-11-25, `results/understanding/e177_note_judge_check.md`): not met — and no note-truth judge is a good
instrument.** Author: correct 34, partly 18, wrong 4. 9B: exact 59 %, true-or-partly vs wrong 88 %, weighted κ 0.22;
Gemma 4 E4B: 64 %, 95 %, κ 0.29; API judge (2026-11-12, historical): 48 %, 86 %, κ 0.26. Gemma is closer but below 0.40.
The judges separate "wrong" from the rest fairly well (86–95 %) but not "correct" from "partly" (the 9B uses "partly" 2
times, the author 18). Reading: note-truth percentages (E20b, E31, E34, E36b, E38) are fit for ranking variants only
coarsely; the decisions that rest on them (`food_any`, claims; audit class H) rest on the true-vs-wrong split, which
agrees best. A recipe-free K2 score needs author labels (≈ 100) with PPI, as the protocol says.

## E176 — The *now* judges against the author's E102 ticks, and a judge from another model family (pre-registered 2026-11-25, before running; GPU)

**Why.** Protocol 2026-11-25 (judges): *now* was judged by the 9B, the reader's own family, where LLM judges favour
their own family's outputs (Zheng et al. 2023); judges must be checked against human labels with chance-corrected
agreement (Thakur et al. 2024) and their scores corrected with them (prediction-powered inference, Angelopoulos et al. 2023).
**Design** (`scripts/e176_judge_check.py`, `scripts/queue_week108.sh`, chained after FU16). Gemma 4 E4B (MLX 4-bit, local)
judges E102's answers (the fine log's sub-step by rule; the 9B reader on `e100c_fine`) with E102's `JUDGE` prompt, per
video. Each judge (9B: E102's stored scores; 4B: E102b's; Gemma) against the author's 39 sure E102 clips × 2 answers:
right = score ≥ 1 (strict = 2), percent agreement and Cohen's κ; rule − reader on all 161 under each judge (video
bootstrap); PPI estimates (reported). Stub (new judge = the 9B's stored scores) reproduces E102 (62.4 / 31.4 %).
**Rule (fixed before).** The other-family judge replaces the 9B for *now* if its κ (≥ 1) is at least the 9B's and ≥ 0.40.
**Disclosure.** The stub printed the 9B's and 4B's agreement with the author (κ 0.59 and 0.30) before this was written;
Gemma's scores are not yet known. The 39 clips are the E102 page's sample, not a uniform draw.

**Result (2026-11-25, `results/understanding/e176_judge_check.md`): not met — the 9B stays the *now* judge.** Against the
author's 78 sure answers (right = score ≥ 1): 9B 79 % agreement, κ 0.59; 4B 62 %, κ 0.30; Gemma 4 E4B 76 %, κ 0.51
(strict = 2: κ 0.79 / 0.70 / 0.61). All three are lenient (judge right 39–53 vs author 30). Rule − reader on all 161:
9B +31.1, 4B +23.3, Gemma +37.3 (+29.1 … +46.0): the ranking holds under an other-family judge, so E102's direction is
not the reader-family bias. PPI (Gemma; the review page's sample, so indicative only): rule 54.5 %, reader 12.5 %.

## E174 — Past K2 decisions re-scored against the author's step onsets, by the 2026-11-25 protocol (pre-registered 2026-11-25, before the scripted run; CPU, stored outputs)

**Why.** Author 2026-11-25: K2 must be recipe-free, and CaptainCook4D's step starts date the preparation (the paper puts
"pre-conditional actions" inside each step, arXiv 2312.14556; author's Part B: median −9 s). Almost every K2 decision
rested on step texts or annotated starts (decision audit, Obsidian `Thesis/K2 Evaluation/03 Decision audit`). The new
protocol (`Thesis/K2 Evaluation/01 Evaluation protocol`) scores times against onsets over a tolerance curve, by video.
**Design** (`scripts/e174_onset_rescore.py`; no model). Reference: the author's 42 usable onsets
(`data/author/onset_annotation.json`, 2 excluded by the author's notes); Part B (26, unfiltered) is primary, all 42 secondary;
the dataset annotation is reported as "preparation start".
(a) *When* answers (stored): K2 v3 recipe-free (`dev38_clean`, 9B one question per call, never-unknown `bitsw`; unknown
allowed `bits`), the live triggered memory (`e93_live bitsw`; its schedule uses the recipe-trained tracker, so Fusion),
the fine log in the memory (`e100c_fine bitsw`, Fusion), K2 v4's *when* by rule (log's first segment, else reader;
Fusion), E125 (Fusion). Hits within τ ∈ {1, 2, 3, 5, 10} s (unanswered = miss), median signed error.
(b) Gate (`data/runs/dev38/gate`): an event-driven forward (depth / settle / first) within ±1 / 2 / 3 s of each onset vs
of the annotated start vs of random times (200 per onset, uniform over the video, seed 0).
(c) L1, the recipe-free log itself, no reader: an ACTION entry of `dev38_clean`'s memory whose verb is in the onset
step's verb class, starting within τ of the onset; vs the same at random times (as b). Verb classes, fixed here: cut
{chop, cut, mince, slice, dice}; whisk {whisk, beat}; stir {stir, mix, saute, scramble, keep mixing}; add {add, put,
sprinkle, season, scoop}; pour {pour}; crack; peel; wash {wash, rinse}; take {take, grab}; steps with no observable
verb in the observer's list (cook, heat, transfer, stop) are counted apart. Lenient level: whisk = stir; add = pour.
Statistics: per video, paired; exact sign-flip test over videos (all 2^n sign patterns) of the per-video mean hit
difference; wins / losses / ties.
**Comparisons and reading rule (fixed before).** Three past decisions: (1) K2 v4 *when* by rule (E100 / E106) vs the
recipe-free K2 v3 reader; (2) never-unknown (E88): `bitsw` vs `bits`; (3) E125's onset look vs K2 v4's first segment.
On Part B at τ = 3 and 10 s: **supported** if the decided arm has more hits at both with sign-flip p < 0.05 at 10 s;
**reversed** if the other arm has more at both with p < 0.05 at 10 s; otherwise **not supported** (no detectable
difference at this n). Gate and L1: the lift over random at ±2 s (gate) and τ = 5 s (L1) with its 95 % interval
(Wilson on the 42) is reported; a lift whose interval excludes 0 means the component tracks onsets.
**Disclosure.** Not blind: the decision audit's spot checks (2026-11-25, same files) already printed several of these
counts (Part B within 10 s: K2 v3 `bitsw` 9 / 26, fine log in memory 8 / 26; gate ±1 / 2 s: 31 / 38 of 42), and
`onset_author_check.md` printed K2 v4 and E125. So this is exploratory (n = 26 / 42, one annotator); it can flag a
decision for a confirmatory test on new onsets, not settle it. The verb classes were written after seeing the 42 step
texts but before any L1 count.

**Result (2026-11-25, `results/understanding/e174_onset_rescore.md`): no past decision is supported or reversed at this n;
the recipe-free log has entries of the step's action near most onsets; the gate's lift is not distinguishable from random.**
- *When*, Part B (26): within 10 s — annotation 14, K2 v3 recipe-free never-unknown 9 (median signed +0.6 s), fine log
  in the memory 8 (−26.4 s), K2 v4 by rule 7 (−40.1 s), E125 7, live triggered 5. Within 3 s all arms 2–4.
- Decisions (sign-flip over 13 videos, 10 s): (1) K2 v4 by rule vs K2 v3 reader 7 vs 9, p = 0.75; (2) never-unknown
  vs unknown allowed 9 vs 7, p = 0.50; (3) E125 vs first segment 7 vs 7, p = 1.0: all **not supported**. Their
  gains against the annotation (+12.6, +12.6, +6.3) do not appear against onsets; with 26 onsets over 13 videos (10–11
  videos tied) only very large differences are detectable.
- Gate (42): an event forward within ±2 s of 38 onsets (90 %, Wilson 78–96 %) vs 79 % at random times (+11 points);
  the interval reaches the random rate, so by the rule it does **not** show that the gate tracks onsets (at annotated
  starts: 42 / 42). The gate stays as a cost decision (87 % of frames dropped).
- **L1, the log itself:** an ACTION entry of the step's verb class starts within 5 s of the onset for 17 of 33
  observable onsets (52 %, Wilson 35–67 %) vs 9 % at random times: **tracks onsets** (+43 points); 13 / 33 within 3 s.
  The reader dates only 9 of 26 (Part B). *Correction (E175):* a plain verb-and-noun matching rule on the same log
  dates fewer (6 of 26), so the log's many same-verb entries, not only the reader, make the choice hard; which entry
  starts the step is the open part (as for the fine log, `onset_author_check.md`).
- Reading: the step-start metric chose components that move answers toward the preparation; against onsets they tie.

## FU30: The confirming look's doubtful window seen wider: 6 frames over 12 s (pre-registered 2026-12-05, before running; GPU ≈ 30 min, then CPU)

**Why.** FU21: the confirming look's losses are confident yeses on look-alike work before the step is done. FU24
(calibration), FU25 (contrast) and FU29 (seen twice) change only how answers are scored, and all fail; FU29 shows the
wrong yeses repeat across windows. The lever left is what the model sees: 3 frames over 3 s may show a knife and an
onion without showing whether the onion is being chopped or just moved.
**Design** (`scripts/fusion/fu30_wide.py`). For each of FU16's alerts and each named parent p, at FU16's most-yes window
[t, t + 3] under the same wording, FU16's question (frame count changed from 3 to 6 in the text) over 6 frames spanning
the 12 s that end at min(t + 7.5, the alert time), so nothing after the alert is seen (live-valid; 5 to 12 s near the
start of a video). Parent score = this P(yes) in place of FU16's maximum; keep score, held-out-by-video threshold and
the 65 alerts (32 true) unchanged. 97 looks per wording, three wordings. Smoke: `look --smoke` (4 looks, own file).
One variable: the view at the deciding window (3 frames / 3 s → 6 frames / 12 s).
**Rule (fixed before).** Met if, in at least 2 of 3 wordings, more true alerts are kept than FU16 at no more false
alerts per 10 min. Reported: AUROC; the three-wording mean against FU19. If met, a chance check (the wide view taken
at a random other window of the same alert) is run before any claim, and a blind review page follows.

**Result (2026-12-05; objective, timed CaptainCook4D labels; `results/fusion/fu30_wide.md`). Not met (1 of 3).**

| Wording | FU16: true kept, false / 10 min, AUROC | FU30 (6 frames, 12 s) |
|---|---|---|
| 1 | 26, 0.22, 0.933 | 27, 0.39, 0.922 |
| 2 | 22, 0.26, 0.900 | 26, 0.26, 0.949 |
| 3 | 26, 0.13, 0.934 | 26, 0.17, 0.915 |
| mean of three | 27, 0.30, 0.937 (FU19) | 27, 0.22, 0.935 |

Only wording 2 (FU16's weakest) improves; the other two keep about the same true alerts with more false ones. The
three-wording mean drops two false alerts in 230 min at the same true count, too small to read and outside the rule.
GPU: 291 looks in about 15 min. Reading: a wider view at the doubtful moment does not fix the confident wrong yeses
either. Four fixes (FU24, FU25, FU29, FU30) leave FU19 where it was (84 % of true alerts, 0.30 false / 10 min): this
is the 4B's limit on look-alike work, not a scoring or framing problem. FU19 stays. Closed.

## FU29: The confirming look must see the parent step in two windows, not one (pre-registered 2026-12-05, before running; CPU)

**Why.** FU21: the confirming look's remaining losses are single confident yeses (P 0.76 to 0.83) on look-alike work
before the step is done. FU24 (black-frame calibration) and FU25 (contrast) did not fix them. A step really done
usually spans several of FU16's windows (3 s, every 15 s back from the alert); a look-alike moment may be brief.
**Design** (`scripts/fusion/fu29_second.py`). FU16's stored per-window P(yes) (no new looks). One change: a parent's
score is the second-highest window P(yes) instead of the highest (parents with one window keep it). Keep score,
held-out-by-video threshold and the 65 alerts (32 true) unchanged. Only the number of windows per question was looked
at before this plan (disclosed); no outcome.
**Rule (fixed before).** Met if, in at least 2 of 3 wordings, more true alerts are kept than FU16 at no more false
alerts per 10 min, and the gain beats chance: in each passing wording, the gain is larger than with a random
non-highest window in place of the second-highest in ≥ 95 % of 500 draws. Reported: AUROC; FU21's moments; the
three-wording mean against FU19.

**Result (2026-12-05; objective, timed CaptainCook4D labels; `results/fusion/fu29_second.md`). Not met (0 of 3).**

| Wording | FU16: true kept, false / 10 min, AUROC | FU29 (second-highest window) |
|---|---|---|
| 1 | 26, 0.22, 0.933 | 26, 0.35, 0.933 |
| 2 | 22, 0.26, 0.900 | 22, 0.22, 0.912 |
| 3 | 26, 0.13, 0.934 | 24, 0.30, 0.956 |
| mean of three | 27, 0.30, 0.937 (FU19) | 31, 0.39, 0.944; moments 12 of 23 (9 by true alerts) against 10 (7) |

No wording keeps more true alerts without more false ones, so the chance control was not needed. The three-wording
mean moves along the same trade-off (4 more true alerts, about 0.1 more false per 10 min), not past it. Reading: the
look-alike yeses are not single flukes; they repeat across windows. FU19 stays. Closed.

## FU28: Branch-aware omission / order alerts from K1's own rules (pre-registered 2026-12-05, before running; CPU)

**Why.** The author (via the Agent session, 2026-12-05): the cook keeps the decisions; a step skipped or reordered
because the cook chose another branch at one of K1's 8 preference points (butter or oil, when to season) must not
become an alert. FU12's rule fires when *any* REQUIRES parent of a step is unseen. K1's REQUIRES edges come from
different source recipes and carry a `rule_id` (for example `fat_before_eggs` from spread butter, melt butter, or heat
the pan with oil or butter), so the naive rule would tell a cook who used oil to melt butter.
**Design** (`scripts/fusion/fu28_branches.py`, CPU, K1 k1-final only, oracle labels: no perception). Valid paths: each of
K1's 7 source recipes in its NEXT order; plus every path made by swapping one node for another parent of the same rule
(a cross-recipe branch, for example butter → oil). Rules compared at each step s, alert if:
- **naive (FU12's):** some REQUIRES parent of s is unseen;
- **edge groups:** for some rule of s, none of s's own parents under that rule is seen;
- **role groups (primary):** for some rule of s, none of the nodes that are a parent under that rule anywhere in K1 is
  seen (the rule's role, from K1's edges only).
Measures: alerts on valid paths (all false by definition); on each path, every deletion of a step that is the only
member of its role seen before a later step needing it (a real omission): alerted or not.
**Rule (fixed before).** The primary rule is branch-aware if it raises 0 alerts on every valid path and alerts on 100 %
of real-omission deletions. Paths that still alert are listed with the K1 edge responsible (a K1 data gap, for the
author: K1 changes need a version entry; Fusion does not edit K1).

**Result (2026-12-05, `results/fusion/fu28_branches.md`): not met; the remaining alerts are K1 data gaps.** Oracle
labels, K1 only (no perception).

| Rule | valid paths with a false alert (of 86) | false alerts | real-omission deletions alerted |
|---|---|---|---|
| naive (FU12's: any parent unseen) | 86 | 416 | 463 / 463 |
| edge groups | 80 | 192 | 463 / 463 |
| **role groups (any parent under the rule, anywhere in K1)** | 59 | 121 | **463 / 463** |

On K1's 7 recipe paths, role groups are clean for jamie_oliver, love_and_lemons and pingo_doce and raise 9 false alerts
on the other four. A hypothetical patch checked in memory (K1 untouched) shows the cause: **compound steps in K1.** In
continente, recipe_tin_eats, the_kitchn and tudo_gostoso, cracking is folded into "whisk eggs" / "pour eggs", so the
crack rules have no member on those paths; continente also folds pouring the eggs into "cook eggs" and has no REQUIRES
edges, so "pour oil into pan" fills neither the fat nor the heat role. This is the author's atomic-steps decision
(2026-10-23: split compound steps) not yet applied to these recipes: a K1 version bump for the author. Of the swapped
paths' alerts, some are true: the generator swapped nodes that fill two roles (melt butter is both fat and heat; swapping
it for "move pan to heat" leaves out the fat), a flaw of the test, disclosed. **Reading:** role groups are the
branch-aware rule (a 71 % cut in false alerts on valid branches, every real omission kept), and they become exact once
K1's steps are atomic. Until then the agent should treat alerts on crack and fat / heat steps as not speakable.

## FU27: Unprompted error alerts by first-token P(yes) with a held-out threshold (pre-registered 2026-12-05, before running; GPU ≈ 1.5 h, then CPU)

**Why.** Omissions are half of Fusion's alerts; execution errors (wrong amount, technique, preparation, heat or timing)
are the other half. E118 asked the 4B at each finished step whether a mistake was made and read its text reply: chance
(48.5 %). FU16 rescued the omission look by scoring the first token's P(yes) with a threshold held out by video
(E172 tried this only for *asked* error questions). It has not been tried for unprompted error alerts.
**Design** (`scripts/fusion/fu27_error_pyes.py`). E118's 413 items (every live fine-log segment ≥ 5 s on the 14
CaptainCook4D dev videos; 63 overlap an annotated visual error of that step) and 6 frames; E118's question (wording 1)
and two rewordings. Each item's first-token P(yes); per video, the threshold maximising balanced accuracy on the other
videos (FU16). One variable against E118: the reading of the reply (P(yes) + held-out threshold instead of the first
word), plus the wording check.
**Rule (fixed before).** Per wording: held-out balanced accuracy − 50 ≥ +5 points and AUROC above chance (permutation
p < 0.05, error labels shuffled within each video, 2,000 shuffles). Met if 2 of 3 wordings pass. Disclosed: the first
draft of this rule used E118's video-resampled interval; a stub of random scores passed it on one wording (+8.3,
+4.0 … +12.2), because resampling videos cannot see that a fixed score is a fluke. With the permutation test, three
random stubs pass 1, 0 and 0 wordings (rule: 2). The interval is still reported.

**Result (2026-12-05; objective, annotated CaptainCook4D errors; `results/fusion/fu27_error_pyes.md`). Not met (0 of 3).**

| Wording | AUROC | permutation p | held-out balanced | − 50 (videos resampled) | said yes | precision |
|---|---|---|---|---|---|---|
| 1 | 0.528 | 0.56 | 55.2 % | +5.2 (−3.2 … +16.0) | 88 | 21.6 % |
| 2 | 0.523 | 0.15 | 52.4 % | +2.4 (−2.8 … +12.3) | 101 | 17.8 % |
| 3 | 0.559 | 0.07 | 52.6 % | +2.6 (−6.2 … +12.6) | 152 | 17.1 % |

413 finished steps, 63 with an annotated visual error (base rate 15 %). The P(yes) route that rescued the omission look
(FU16, AUROC 0.90 to 0.93) does not work for errors: AUROC 0.52 to 0.56, no wording above chance by the permutation
test. Wording 1 reaches +5.2 on balanced accuracy but its AUROC is at chance (p 0.56), exactly the fluke the rule was
written against. Reading: the 4B cannot see from 6 frames whether a step was done wrongly (wrong amount, technique,
heat or timing); omissions work because "was X done at all" is a coarser question. Unprompted error alerts stay out
of Fusion; errors remain for the person to ask about.

## FU26: Omission alerts wait until their trigger has lasted k seconds, with the confirming look (pre-registered 2026-12-05, before running; CPU)

**Why.** A raw alert fires at the start of a fine-log segment whose step has an unseen parent. If that segment is a
short spurious blip (a look-alike second or two), the alert is false whatever the confirming look says, and E52 / E54
found the tracker's errors are sustained look-alike stretches or short flickers. A causal persistence check is free.
**Design** (`scripts/fusion/fu26_persist.py`, CPU, cached fine log, FU19's stored scores). An alert waits until its
trigger segment has lasted k s (fired at t_start + k) and is dropped if the segment is shorter (`n` < k, `n` = the
segment's seconds). Kept if also FU19's keep score (three-wording mean) ≥ its threshold. k ∈ {0, 3, 6, 9, 12, 20} and
the look threshold chosen jointly per held-out video to maximise balanced accuracy on the other videos (ties: smaller k,
then threshold nearest 0.5); k = 0 is FU19. Alert truth as FU16, at the delayed time. Measures as FU19, plus FU21's
moments caught by true alerts (window [m − 10, m + 60] s, at the delayed time) and the median delay.
**Rule (fixed before).** Met if, against FU19, false alerts per 10 min fall while at least as many true alerts are
kept, or more true alerts are kept at no more false alerts.

**Result (2026-12-05, `results/fusion/fu26_persist.md`): not met.** Truth objective (annotated starts).

| Arm | true kept | false / 10 min | precision | moments by true alerts (of 23) |
|---|---|---|---|---|
| FU19 (k = 0) | 27 | 0.30 | 79 % | 7 |
| FU26 (k held out) | 27 | 0.30 | 79 % | 7 |
| fixed k = 6 / 12 s (reported) | 22 / 6 | 0.26 / 0.22 | 79 / 55 % | 5 / 3 |

Every held-out video chooses k = 0. Waiting removes true alerts as fast as false ones: the trigger segments of real
deviations are as short as the spurious ones, so persistence carries no signal once the look has run. Closed.

## FU25: The omission-alert look as a contrast with what the fine log shows (pre-registered 2026-12-05, before running; GPU ≈ 25 min, then CPU)

**Why.** FU21: the confirming look's losses are confident yeses on look-alike work before the step is done (P 0.76 to
0.83). A yes / no question lets a look-alike pass as the step; a choice between the step and the work actually under
way should not, and the live fine log names that work (the dual tier: memory supplies the alternative, the model
checks). **Design** (`scripts/fusion/fu25_contrast.py`; `scripts/fusion/fu_cache.py` caches the live fine log once).
For each of FU16's alerts and each named parent p, at FU16's most-yes window under the same wording: the 4B, on FU16's
3 frames of that window, chooses "A) p or B) c", c = the fine log's step overlapping the window, or "something else,
not that step" if the log shows none (23 / 22 / 25 of 97 by wording). Three wordings, matching FU16's. Parent score = P(A) / (P(A) + P(B))
(first token); keep score = 1 − the minimum over parents; FU16's held-out-by-video threshold. 97 looks per wording.
One variable: the question (choice instead of yes / no) at the window FU16 found.
**Rule (fixed before).** Met if, in at least 2 of 3 wordings, the contrast keeps more true alerts than FU16's look at no
more false alerts per 10 min. Reported: AUROC; FU21's moments caught by true alerts; the three-wording mean.

**Result (2026-12-05; objective, timed CaptainCook4D labels; `results/fusion/fu25_contrast.md`). Not met (0 of 3).**

| Wording | FU16: true kept, false / 10 min, AUROC | FU25 contrast | moments caught (by true alerts) |
|---|---|---|---|
| 1 | 26, 0.22, 0.933 | 24, 0.30, 0.842 | 10 of 23 (7) |
| 2 | 22, 0.26, 0.900 | 23, 0.65, 0.756 | 10 (8) |
| 3 | 26, 0.13, 0.934 | 20, 0.43, 0.803 | 8 (6) |
| mean of three | 27, 0.30, 0.937 (FU19) | 22, 0.26, 0.830 | 10 (7) against FU19's 10 (7) |

The choice "A) the missing step or B) the work the fine log shows" separates true from false alerts worse than the
plain yes / no question in every wording (AUROC 0.76 to 0.84 against 0.90 to 0.93). Reading: the fine log's step
names are themselves often wrong or vague at these moments, so offering them as the alternative adds noise, and the
4B does not use a contrast better than a direct question. FU19 stays the confirming look. Closed.

## FU24: The omission-alert look calibrated by a content-free pass (pre-registered 2026-12-05, before running; GPU ≈ 15 min, then CPU)

**Why.** FU21 / AG05: the confirming look's remaining losses are confident yeses (P 0.76 to 0.83) on steps not yet
done. Small VLMs lean to yes, and the lean depends on the question (literature pass: Calibrate Before Use, Batch
Calibration, energy-guided decoding). Part of a confident yes may be the question's own prior, not the frames.
**Design** (`scripts/fusion/fu24_blind.py`). For each of the 25 parent steps FU16's alerts name, FU16's question asked
once per wording over 3 black frames (448 × 252, FU16's frame size): P_blind(yes). Each window's score becomes
sigmoid(logit P(yes) − logit P_blind(yes)); FU16's keep score and held-out-by-video threshold unchanged. 75 looks.
A neutral stub (P_blind = 0.5) reproduces FU16 exactly (checked). One variable: the per-question calibration.
**Rule (fixed before).** Met if, in at least 2 of 3 wordings, the calibrated look keeps more true alerts than FU16 at no
more false alerts per 10 min. Reported: AUROC, P_blind's range, and FU21's moments caught by true alerts.

**Result (2026-12-05; objective, timed CaptainCook4D labels; `results/fusion/fu24_blind.md`, `fu24_check.md`). Met by
the letter (2 of 3 wordings), not adopted: the gain is within what random offsets give.**

| Wording | P_blind(yes) | FU16: true kept, false / 10 min, AUROC | FU24 | moments caught (FU16 → FU24; by true alerts) |
|---|---|---|---|---|
| 1 | 0.01 … 0.22 | 26, 0.22, 0.933 | 29, 0.22, 0.950 | 8 → 11 of 23 (6 → 8) |
| 2 | 0.15 … 0.40 | 22, 0.26, 0.900 | 24, 0.22, 0.903 | 9 → 9 (6 → 6) |
| 3 | 0.08 … 0.23 | 26, 0.13, 0.934 | 24, 0.17, 0.946 | 9 → 7 (7 → 7) |

Check (after the rule, disclosed; `scripts/fusion/fu24_check.py`): the same P_blind values shuffled across the 25
questions pass FU24's rule in 30 of 500 shuffles (p ≈ 0.06; per wording 15 %, 36 %, 2 %). The black frames' offsets are
not clearly better than any offsets of their size: the lean to yes the black frames measure is small (P_blind ≤ 0.40)
and barely question-specific. Calibrating each wording before FU19's mean does worse than FU19 (23 true kept at 0.22
false / 10 min, against 27 at 0.30; moments 9 against 10). FU19 stays the confirming look; no review page (no claim).

## FU23: Does the recipe's step order help date steps on K2's frozen HD-EPIC logs? (pre-registered 2026-12-05, before running; CPU)

**Why.** The evaluation protocol (Notes/24 §5) scores Fusion as the gain of recipe knowledge on the same frozen K2
logs (F1 − F0), with a shuffled-knowledge control. Every omission alert also needs to know when a step happened. HD-EPIC
times every recipe step, and K2's newest look has run on all dev videos.
**Design** (`scripts/fusion/fu23_step_order.py`). The 19 dev recipe captures (107 timed steps; a multi-video capture is
one timeline, its videos end to end in the listed order). A step's onset = its earliest annotated start. Each look's
food + action + thing text and each step's text are embedded with K2's text encoder (MiniLM, `config/k2_memory.yaml`);
a look's score for a step is the cosine, averaged over the looks within ±5 s (fixed, not tuned). Predictions:
- **F0, no knowledge of order:** each step at the look where its score peaks.
- **F1, the recipe's order:** the steps placed at strictly increasing looks in the recipe's listed order, maximising the
  summed score (dynamic programming, monotone alignment as in Drop-DTW / HiERO-StepG without drops).
- **F1-shuffled (control):** the same alignment with the steps in a random order (5 seeds, averaged).
- **Order only (no perception):** the steps spread evenly over the capture in the listed order.
Arms (the K2 log): K2 v3 (`e189_current`), E199 live, E207 live. Measures: share of steps dated within ±30 s of the onset
(primary), ±10 s and ±60 s, median absolute error. Reported: how often the annotated onsets follow the listed order
(Kendall τ). Unit: the capture; bootstrap of per-capture differences, sign-flip p.
**Rule (fixed before).** On E207's log: (a) F1 − F0 at ±30 s, interval above 0 (the order helps); (b) F1 −
F1-shuffled at ±30 s, interval above 0 (the right order, not any order); (c) F1 − order only at ±30 s, interval above 0
(perception adds to the prior). FU23 is met if (a), (b) and (c) hold. Reported, not tested: E207 − K2 v3 under F1.

**Result (2026-12-05, `results/fusion/fu23_step_order.md`): not met.** Onsets objective; smoke test on 2 captures first
(disclosed). 19 captures, 107 steps; annotated onsets follow the listed order almost always (Kendall τ 0.98).

| Log | F0 (no order) | F1 (recipe order) | F1-shuffled | order only | F1 median abs. error |
|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 11 % | 10 % | 8 % | 4 % | 160 s |
| live, one frame (E199) | 14 % | 17 % | 9 % | 4 % | 155 s |
| live, two frames + definitions (E207) | 9 % | 9 % | 6 % | 4 % | 213 s |

(Share of steps dated within ±30 s, mean over captures; ±10 s: 1 to 9 %.) On E207's log: (a) F1 − F0 −0.004
(−0.059 … +0.048), (b) F1 − shuffled +0.028 (−0.020 … +0.080), (c) F1 − order only +0.049 (−0.034 … +0.135). E207 − K2 v3
under F1 −0.016 (−0.107 … +0.069). The order prior halves the median error for the live one-frame log (308 → 155 s)
by pulling wild peaks back into sequence, but it cannot date a step the words do not name: HD-EPIC's steps are long
and named by dish and ingredients ("Add the squash and fry for 3 mins"), K2's notes by verb and object. On HD-EPIC as
on CaptainCook4D (FU2, FU10a, E91), K2's words are not a recipe-step sensor, whichever look writes them; the newest
look's gain is in takes and puts, which recipe step texts rarely name. Recipe-level Fusion on HD-EPIC needs a step
sensor from pixels (as E56 on CaptainCook4D) or retrieve-then-look (E154), not text matching.

## FU21: The omission-alert look scored by critical moment and by distinct missed step (pre-registered 2026-12-05, before running; CPU)

**Why.** The Agent session (AG01, `results/agent/ag01_replay.md`, exploratory) found that on the 23 critical moments of
CaptainCook4D dev (a gold step starts while a task-graph parent has no gold start yet), the raw detector (FU12) catches
15 and FU16's confirmed alerts only 8 to 9: the alert-level count (26 of 32 true kept) is inflated by repeated alerts
for the same omission. Disclosed: that peek (single wordings) is known before this rule; the ensemble's moment count is not.
**Design** (`scripts/fusion/fu21_moments.py`, CPU). AG01's definitions, copied: a moment is caught by an alert in
[m − 10, m + 60] s (one alert per moment). Arms: raw (FU12), each wording (FU16, b, c), the three-wording mean (FU19),
with FU16's held-out thresholds. Measures: moments caught; distinct (video, missing step) pairs among true alerts;
false alerts per 10 min. For every moment raw catches and the arm loses: the parents' keep scores, and whether the
parent's first gold start is after the moment (an order deviation: done later) or never (an omission).
**Rule (fixed before).** The confirming look keeps the deviations if the three-wording mean catches ≥ 80 % of the
moments raw catches (≥ 12 of 15). If not met, FU16 / FU19's adoption is restated: the look trades moments for false alerts.

**Result (2026-12-05, `results/fusion/fu21_moments.md`): not met.** Truth objective (annotated starts).

| Arm | alerts | moments caught (of 23) | caught by true alerts only (after the rule) | distinct missing steps named | false / 10 min |
|---|---|---|---|---|---|
| raw (FU12) | 65 | 15 | 10 | 39 | 1.43 |
| wording 1 / 2 / 3 (FU16, b, c) | 31 / 28 / 29 | 8 / 9 / 9 | 6 / 6 / 7 | 34 / 29 / 33 | 0.22 / 0.26 / 0.13 |
| three-wording mean (FU19) | 34 | 10 | 7 | 34 | 0.30 |

Of the 5 moments raw catches and the ensemble loses, 2 (16_44) were "caught" by a raw alert naming a step already done
(salt, 246 s): a wrong alert in the window by timing, rightly dropped. The other 3 are real losses: the look gave
P(yes) 0.76 to 0.83 for a parent done only later (16_40 pouring the eggs at 1378 s, turmeric at 1578 s; 22_13). Counted
by true alerts only (disclosed, after the rule), the look keeps 7 of 10 moments; by distinct missing step 34 of 39.
**Restated claim for FU16 / FU19:** the confirming look removes about 80 % of false alerts and keeps about 85 % of the
distinct missed steps, but only about 70 % of the critical moments (the first chance to warn before an order deviation).
Its failure is a confident yes on look-alike work before the step is really done.

## FU22: K2's newest look on CaptainCook4D: closer to what recipe alerts need? (pre-registered 2026-12-05, before running; GPU ≈ 4.5 h, then CPU)

**Why.** FU6b located what word-based recipe alerts need from K2: during a K1 step, a K1 label on at least 3 of 4 calls
(silence s ≤ 0.25), and a K1 label on at most 4 % of calls outside K1 steps (q ≤ 0.04). K2 v3 sat at s = 0.64,
q = 0.072. The newest look (E207) catches about twice as many timed actions above chance on HD-EPIC, but has never run
on CaptainCook4D, the dev set with real omissions and errors.
**Design.** GPU (`scripts/fusion/fu22_cc4d_look.py`, queued by the K2 session): E207's `look()` unchanged on the 14
CaptainCook4D dev videos (3.96 h of video, live on the wall clock), only its paths pointed at CaptainCook4D;
smoke test first (`--smoke`, 120 s of one video). CPU (`scripts/fusion/fu22_sensor.py`): FU2's per-channel matcher
(arm B, fixed in FU2) labels every look; s, w (wrong K1 class among labelled K1-step calls) and q measured exactly as
for K2 v3's `dev38_clean`, on the K1-clean dev videos; FU4's detectors (raw, 3-of-4, parent seen twice) on synthetic
deletions reported. One variable: the K2 look (K2 v3 gated every 4 s, one frame → E207 live).
**Rule (fixed before).** The newest look moves K2 toward FU6b's requirement if s falls (newest − K2 v3, per-video
bootstrap interval below 0) and q does not rise (upper end of its interval ≤ +0.01). Reported: whether any FU4 detector
now meets FU4's rule (recall ≥ 0.5 within 60 s at ≤ 1 false alert / 10 min, precision ≥ 0.7), and the GPU share.

**Result (2026-12-05; objective, timed CaptainCook4D labels; `results/fusion/fu22_sensor.md`). Not met.** The newest
look ran on all 14 dev videos (3.96 h, 7406 looks against K2 v3's 2759; GPU share 1.00, it looks back to back).

| Log (13 K1-clean videos) | silent s | wrong w | spurious q |
|---|---|---|---|
| K2 v3 (dev38_clean) | 0.644 | 0.357 | 0.069 |
| newest look (E207 live) | 0.665 | 0.235 | 0.043 |
| FU6b's requirement | ≤ 0.25 | | ≤ 0.04 |

Per video, newest − K2 v3 (all 14, bootstrap 95 %): s +0.084 (−0.010 … +0.212), w −0.113 (−0.175 … −0.045),
q −0.061 (−0.098 … −0.028). The rule needed s to fall; it did not (if anything it rose). What did change: when the
newest look names a K1 step it names the right one more often (wrong class 36 % → 23 %), and it names K1 steps outside
them far less (q 0.069 → 0.043, almost FU6b's 0.04). FU4's detectors on the 4 s grid: best is "raw 3-of-4, parent seen
twice", recall 63 % at 1.05 false / 10 min, precision 32 % (K2 v3: 52 %, 1.30, 28 %); none meets FU4's rule
(precision ≥ 70 %). Reading: the newest look is quieter and more precise, not more talkative; silence during steps
(two in three looks) remains the block for word-based alerts, so the fine step log stays the sensor.

## FU19: The omission-alert look as a prompt ensemble: P(yes) averaged over the three wordings (pre-registered 2026-12-05, before running; CPU)

**Why.** FU16 met its rule on 2 of 3 wordings (true kept 81 / 69 / 81 %); a small VLM's yes / no varies with the wording
and leans to yes (literature pass `results/fusion/fu_research_2026-12-05.md`: Prompt Ensembles, Batch Calibration,
Calibrate Before Use). Averaging the wordings is the standard remedy, and FU16 already scored every window under all three.
**Design** (`scripts/fusion/fu19_ensemble.py`, CPU, FU16's stored P(yes)). FU16's 65 alerts (32 true), windows, truth,
keep score (1 − min over named parents of max over windows) and held-out-by-video threshold; one change: each window's
P(yes) is the mean of the three wordings' P(yes). Arm B (reported, not tested): each wording's logit first shifted by
its mean logit over the other videos' windows (Batch Calibration, held out), then the mean logit. Robustness: the three
pairs of wordings, each averaged the same way.
**Rule (fixed before; FU13's).** Met if the three-wording mean has false alerts / 10 min at most half the raw detector's
(1.43) and keeps ≥ 80 % of true alerts, and at least 2 of the 3 pairs meet the same rule. Reported: AUROC of the keep
score, against each single wording. Caveat: the three wordings' looks triple the look cost per alert window.

**Result (2026-12-05, `results/fusion/fu19_ensemble.md`): met.** Truth objective (annotated starts, FU16's caveat). The
single-wording rows reproduce FU16 exactly.

| Arm | true kept (of 32) | false / 10 min | precision | AUROC | FU13's rule |
|---|---|---|---|---|---|
| wording 1 / 2 / 3 alone (FU16, b, c) | 26 / 22 / 26 | 0.22 / 0.26 / 0.13 | 84 / 79 / 90 % | 0.933 / 0.900 / 0.934 | met / not / met |
| **mean of the three wordings** | **27 (84 %)** | **0.30** | 79 % | 0.937 | met |
| B: Batch-Calibrated mean logit (reported) | 29 (91 %) | 0.35 | 78 % | 0.938 | met |
| pairs 1+2 / 1+3 / 2+3 | 27 / 26 / 29 | 0.30 / 0.17 / 0.48 | 79 / 87 / 72 % | 0.932 / 0.936 / 0.934 | met (3 of 3) |

The ensemble removes the wording risk (every combination meets the rule, wording 2 alone did not) but does not rank
alerts better (AUROC 0.937 vs 0.933 to 0.934): the wordings fail on the same look-alike windows. Cost: three looks per
window. Not a blind-page claim of its own (same alerts and clips as FU16's page).

## FU20: A threshold with a stated false-alert budget (Learn-then-Test) for the omission-alert look (pre-registered 2026-12-05, before running; CPU)

**Why.** The first user test is audio only (author 2026-12-05): every alert interrupts, so the number to fix is the false
alerts per hour, not balanced accuracy. FU16 / FU19 pick the threshold for balanced accuracy and say nothing about the
false-alert rate a new video will see. Learn-then-Test / conformal risk control (T137, T138) give a threshold with a
stated bound.
**Design** (`scripts/fusion/fu20_budget.py`, CPU, FU19's stored scores). Per held-out video, on the other 13 videos:
candidate thresholds from strict (drop every alert) to lax, tested in that fixed sequence; a threshold passes if the
one-sided 90 % Poisson upper bound (exact, chi-square) of its false alerts per 10 min over the other videos' minutes is
≤ the budget α = 0.25 per 10 min (1.5 per hour); the laxest threshold reached before the first failure is used on the
held-out video. Scores: the three-wording mean (FU19) primary; each wording and FU19's balanced-accuracy threshold
reported. Measures as FU16, plus false alerts per hour and the number of videos above the budget.
**Rule (fixed before).** Met if, on the held-out videos pooled, false alerts per 10 min ≤ 0.25 and at least 75 % of true
alerts are kept (three-wording mean). Exchangeability across videos is assumed (stated, not tested).

**Result (2026-12-05, `results/fusion/fu20_budget.md`): not met.** Truth objective (annotated starts).

| Score, threshold rule | true kept (of 32) | false / 10 min | false / hour | videos over 0.25 / 10 min |
|---|---|---|---|---|
| three-wording mean, budget (LTT) | 21 (66 %) | 0.13 | 0.8 | 3 of 14 |
| three-wording mean, balanced accuracy (FU19) | 27 (84 %) | 0.30 | 1.8 | 7 of 14 |
| wording 1 / 2 / 3, budget (LTT) | 22 / 20 / 20 | 0.13 / 0.13 / 0.09 | 0.8 / 0.8 / 0.5 | 3 / 3 / 2 |
| wording 1 / 2 / 3, balanced accuracy (FU16) | 26 / 22 / 26 | 0.22 / 0.26 / 0.13 | 1.3 / 1.6 / 0.8 | 5 / 6 / 3 |

The budget is kept on held-out videos (0.13 against 0.25) but costs a fifth of the true alerts (66 % kept, 75 %
needed): with 14 videos and 33 false alerts the bound is loose, so the guaranteed threshold sits near 0.5. The trade is
now explicit: about 1.8 false spoken alerts per hour at 84 % of true ones, or 0.8 per hour at 66 %. The choice is the
author's (open question 2, now for audio).

## FU17: Does K2's newest look make ingredient omission alerts better? (pre-registered 2026-12-05, before running; CPU)

**Why.** FU12 to FU16 ran on CaptainCook4D with the step tracker's fine log. K2 has since moved to HD-EPIC and its newest
look (two frames 1 s apart + motion-verb definitions, live whenever free, E207) catches far more takes and puts. HD-EPIC
annotates each recipe's ingredients with the times they are added (`high-level/complete_recipes.json`), so the most
common proactive alert, "you have not added X yet", can be tested on the same dev videos and the same frozen K2 logs.
**Design** (`scripts/fusion/fu17_ingredients.py`). Dev only: the 19 recipe captures of P03 / P04 (39 videos, 6 captures
span several videos), 112 (capture, ingredient) pairs with at least one annotated add. Recipe knowledge = the capture's
ingredient list (F1 of the protocol, Notes/24 §5). Arms (frozen logs, one variable: the look): K2 v3 (`e189_current`, one
frame every 4 s), live one frame (`e199_live`, E199), live two frames + definitions (`e207_live_defs`, E207).
- **Matcher (fixed before scoring, from the ingredient names only).** An ingredient's key words: its name before any
  parenthesis, split on spaces, commas, "&" and "and", minus modifiers {red, green, white, brown, black, dried, ground,
  fat, free, plant-based, whole, wholemeal, instant, baking, split, vine, spring, unsweetened, fresh, chestnut, romaine,
  mix, seasoning, stock, spice, spicy, minimum}; words stemmed by lower-casing, keeping letters, then dropping a final
  "es" (words over 4 letters) or "s". A look names the ingredient if any key stem equals a word stem of its food, action
  or thing line.
- **Synthetic omission (FU4 / T90 style).** For each pair, an edited log drops every look within 5 s of any of the
  ingredient's add spans. The alert, checked once at the capture's end (the completeness check of open question 4):
  "X was never named". On the unedited log an alert is false (X was added); on the edited log it is a detection.
- **Measures.** Detection rate (edited), false-alert rate (unedited), balanced accuracy = their mean; false alerts per
  10 min of capture. Local evidence: share of add spans with a naming look within ±5 s, and the same at 20 random circular
  shifts (above chance, as E202). Secondary: the action track's memory entries only (`e196_min_event.entries`, minimum
  3 s for K2 v3, 0 for live, as E207). GPU share (look time ÷ video time) per arm. Reported, not tested: the 20 listed
  ingredients without an annotated add (possible real omissions or substitutions).
- **Unit and interval.** The capture (a recipe session; 19), bootstrap of per-capture differences (`e185_hd_epic.boot`),
  sign-flip p.
**Rule (fixed before).** The newest look improves omission alerts if balanced accuracy (E207 − K2 v3) has a 95 % interval
above 0. Reported beside it: E207 − E199 (the look itself, same live rate), and whether the gain comes from fewer false
alerts or more detections. No threshold is fitted, so no participant split is needed.

**Result (2026-12-05, `results/fusion/fu17_ingredients{,_entries}.md`): not met.** Objective. Smoke test on one capture
first (disclosed: it already showed live logs naming every ingredient somewhere). 19 captures, 112 pairs.

| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | named ±5 s of an add | at random times |
|---|---|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 57 % | 28 % | 25 % | 0.32 | 0.510 | 34 % | 14 % |
| live, one frame (E199) | 100 % | 17 % | 16 % | 0.20 | 0.503 | 46 % | 19 % |
| live, two frames + definitions (E207) | 100 % | 23 % | 21 % | 0.27 | 0.505 | 46 % | 17 % |

E207 − K2 v3, balanced accuracy −0.005 (−0.016 … +0.000). Every arm is at chance: the alert fires as often when X was
added as when its add was cut out, because the log names an ingredient while it is handled (taken out, chopped, washed)
as often as when it goes in. The action track alone (secondary) is also at chance (0.511 to 0.517). What does carry
signal is the local evidence: the newest look names the ingredient within 5 s of its add 46 % of the time against 17 % at
random times (K2 v3: 34 vs 14 %). **Reading:** "named somewhere" is the wrong evidence for "added"; the alert must rest on
evidence of the add itself (FU18).

## FU18: Ingredient omission alerts from evidence of adding (pre-registered 2026-12-05, before running; CPU)

**Why.** FU17: "X was named somewhere" is at chance as evidence that X was added; naming near the add moment is well
above chance. **Design** (`scripts/fusion/fu17_ingredients.py --add`). FU17 with one change, the evidence: a look counts
only if its *action* line starts with a transfer verb of the observer's vocabulary {adding, pouring, putting, cracking}
and names X (FU17's matcher on the action line). Same captures, edit (±5 s), alert, arms, measures and interval. E207's
definitions move adds into putting / pouring ("adding" 570 lines in K2 v3, 263 in E207), hence all four verbs.
**Rule (fixed before).** (a) The alert carries signal: E207's balanced accuracy has a 95 % interval (bootstrap over
captures) above 0.5; (b) the newest look helps: E207 − K2 v3 balanced accuracy, interval above 0. Both reported; FU18 is
met if (a) and (b) hold.

**Result (2026-12-05, `results/fusion/fu17_ingredients_add.md`): not met ((a) yes, (b) no).** Objective; smoke test on one
capture first.

| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | add evidence ±5 s of an add | at random times |
|---|---|---|---|---|---|---|---|
| K2 v3 (every 4 s) | 57 % | 78 % | 73 % | 0.92 | 0.519 | 11 % | 1 % |
| live, one frame (E199) | 100 % | 43 % | 38 % | 0.47 | 0.522 | 30 % | 5 % |
| live, two frames + definitions (E207) | 100 % | 47 % | 41 % | 0.52 | 0.522 | 32 % | 5 % |

E207 balanced accuracy 0.522 (0.507 … 0.541): a weak signal; E207 − K2 v3 +0.003 (−0.014 … +0.021). The live looks see
three times as many adds as K2 v3 (32 vs 11 % within 5 s, chance 5 / 1 %) and halve the false alerts (41 vs 73 %
of ingredients), but detections fall with them: 59 % of ingredients have add evidence, and for almost all of them it is
also outside the annotated add (salt added twice, oil poured into the pan, water into a kettle), so cutting the add out
rarely leaves nothing. Of the 7 listed ingredients with no annotated add, the whole spices of the Peas Pulao (4) get an
alert from every arm (possibly real omissions; not tested). **Reading:** a whole-session completeness check over K2's
words cannot carry omission alerts at any K2 look tested; an alert needs a time anchor (where in the recipe the
ingredient is due) and a check at that moment (FU16's look).

**Check after the rule (2026-12-05, disclosed; `scripts/fusion/fu18_check.py`, `results/fusion/fu18_check.md`).** Part (a)
compared against 0.5, but cutting *any* ±5 s windows removes some unique evidence. With windows of the same lengths cut
at random times (20 offsets), E207's log is "detected" for 42 % of ingredients against 47 % with the real add windows:
+0.039 per capture (+0.012 … +0.072; sign-flip p 0.032); K2 v3 +0.028 (p 0.063), E199 +0.038 (p 0.126). So only about 4
points of FU18's signal are specific to the add moments; (a) holds narrowly against the right control, and the reading
stands (words alone cannot carry ingredient omission alerts). Prompted by FU27's stub test (FU27).

## FU16 — FU13's omission-alert look scored by first-token P(yes), threshold held out by video (pre-registered 2026-11-24, before running; GPU)

**Why.** FU13–FU15c: the text look removes 86–97 % of the omission detector's false alerts but keeps only 66–78 % of
true ones (a yes on a step not yet done drops the alert). E172 / E173: P(yes) ranks better than chance (AUROC
0.67–0.80); a held-out threshold could demand a surer yes before dropping an alert (T211).
**Design** (`scripts/fusion/fu16_alert_pyes.py`, `E125_PROMPT=1|2|3` = FU13 / FU13b / FU13c's wordings,
`scripts/queue_week107.sh`). FU13's 65 alerts (32 true), truth and windows (3 s, every 15 s back from the alert), with no
early stop: each window's first-token P(yes); a parent's score its maximum; an alert's keep score 1 − the minimum over
its named parents. Per video, the threshold maximising balanced accuracy (true kept, false dropped) on the other videos'
alerts (ties: nearest 0.5). 4,066 looks per wording. Stub (P from FU13's text) reproduces FU13 / FU13b / FU13c exactly.
**Rule (fixed before; FU13's).** False alerts / 10 min at most half the raw detector's and ≥ 80 % of true alerts kept,
per wording; adopted if two of three meet it.

**Result (2026-11-25, `results/fusion/fu16_alert_pyes{,_p2,_p3}.md`): met on 2 of 3 wordings — adopted (claimed gain; blind
page `results/fusion/fu16_review.html`).** Raw detector: 65 alerts, 32 true, 1.43 false / 10 min.

| Wording | kept | true kept (of 32) | false / 10 min | precision | AUROC | text look (FU13 / b / c): true, false / 10 min | rule |
|---|---|---|---|---|---|---|---|
| 1 (FU16) | 31 | 26 (81 %) | 0.22 | 84 % | 0.93 | 21, 0.09 | met |
| 2 (FU16b) | 28 | 22 (69 %) | 0.26 | 79 % | 0.90 | 22, 0.13 | not met |
| 3 (FU16c) | 29 | 26 (81 %) | 0.13 | 90 % | 0.93 | 20, 0.04 | met |

Held-out thresholds 0.24–0.31 / 0.41–0.55 / 0.34–0.36: a surer yes is needed to drop an alert. P(yes) keeps 4–6 more true
alerts than the text look for 0.1 more false alerts per 10 min. (The stub's text-look rows differ by one alert from
FU13's own table because the stub reads the stored replies by their first word.) **Caveat (protocol 2026-11-25):** an
alert's truth is "a named parent has no annotated segment before it"; annotated starts date the preparation, so some
alerts counted false may be true (the parent's annotated start precedes its visible onset). The blind page checks the
13 alerts FU16 keeps and FU13 dropped. Objective (annotations); Fusion component.

## E173 — Done vs annotated-missing recipe steps, the looks scored by first-token P(yes) (pre-registered 2026-11-24, before running; GPU)

**Why.** E168: the retrieved looks' yes / no text does not tell a done recipe step from a really missing one (balanced
63.9–69.4 %; yes on 56–72 % of missing steps), so presence uses the recipe prior (pending the author). E172 showed
P(yes) ranks better than chance (AUROC 0.67–0.79) on errors; a held-out threshold might separate the steps where the
text cannot. This bears on the author's presence decision.
**Design** (`scripts/e173_missing_pyes.py`, `E133_PROMPT=1|2|3`, `scripts/queue_week106.sh`). E168's 35 items, the
same 5 retrieved windows and question; each window's first-token P(yes) (E172's), the item's score the maximum. Per
video, the threshold maximising balanced accuracy on the other videos' items (ties: nearest 0.5). Balanced accuracy
over the 35; video bootstrap (10,000, seed 0). Stub (P from the stored text) reproduces E168 exactly.
**Rule (fixed before; E168's).** Balanced accuracy ≥ 70 % with the interval's lower end > 50 %, per wording; two of
three for a verdict. If met, the looks (scored by P(yes)) are a candidate for presence; if not, the prior stands.
**Result (2026-11-24, `results/understanding/e173_missing_pyes{,_p2,_p3}.md`).** Not met (one of three). Wording 1:
69.0 % (44.0 … 84.6), done called done 82 %, missing called done 44 %, AUROC 0.725; wording 2: 80.2 % (65.9 … 90.0),
88 / 28 %, AUROC 0.801, met; wording 3: 51.8 % (33.3 … 71.2), 65 / 61 %, AUROC 0.706 (its held-out thresholds vary
0.50–0.81 across videos and it falls below E168c's text, 69.4 %). First-token yes + no mass 0.994 / 0.921 / 0.994.
P(yes) ranks done above missing (AUROC 0.71–0.80), but a threshold learnt on 34 items does not carry across videos
under every wording. Presence stays with the recipe prior (author's call).

## E172 — The error look scored by first-token P(yes), with a held-out threshold (pre-registered 2026-11-24, before running; GPU)

**Why.** T211 (Huang et al. 2026, arXiv 2608.08315): frozen 7–8B VLMs that cannot state timestamps ground well when
asked yes / no on clips and ranked by the first token's P(yes). K2's looks read the reply's text. The error look is
the weakest objective type (57.4 % balanced) and was called wording-sensitive (E119 47.9 %). Found while writing the
stub (CPU, stored replies, not a tested claim): 21 of E119's 66 replies start "Based on the provided frames…" and are
cut at 16 tokens, which E119's scoring counts as wrong; read by the first word (else no), the three wordings' stored
replies give 58.5 / 61.7 / 56.4 % balanced (E108 / E119 / E121 as scored: 57.4 / 47.9 / 56.4 %). So E119's failure was
largely reply format, not perception. That first-word reading is the baseline here.
**Design** (`scripts/e172_error_pyes.py`, `E107_PROMPT=1|2|3`, `scripts/queue_week105.sh`). The same 66 looks as E108 /
E119 / E121 (live log's segment, 6 frames, same prompt). Score: P(yes) = Σ p(yes forms) / (Σ p(yes forms) + Σ p(no
forms)) of the first generated token (5 + 5 token ids). Per video, the threshold maximising balanced accuracy on the
other 13 videos' looks (ties: nearest 0.5); error if P(yes) ≥ it. The 28 questions without a log segment keep the
reader. Balanced accuracy over 94; paired video bootstrap (10,000, seed 0). Reported, not tested: AUROC, the fixed 0.5
threshold, the yes + no mass. Stub (P from the first word) gives +0.0 on all three wordings.
**Rule (fixed before).** E172 − first word ≥ +4 points with the interval excluding 0, per wording; adopted for K2 v4
if two of three meet it.
**Result (2026-11-24, `results/understanding/e172_error_pyes{,_p2,_p3}.md`).** Not met, none of three. Wording 1: 59.6
vs 58.5 %, +1.1 (−7.4 … +9.6); wording 2: 61.7 vs 61.7 %, +0.0 (−6.1 … +6.0); wording 3: 62.8 vs 56.4 %, +6.4
(+0.0 … +12.7, the lower end at 0). AUROC of P(yes) 0.720 / 0.794 / 0.671; held-out thresholds 0.05–0.34, 0.07–0.36,
0.18–0.20; yes + no mass of the first token 0.764 / 0.538 / 0.996 (wording 2 often starts "Based…"). Not adopted.
The first-word reading itself is the useful by-product: the error look is not as wording-sensitive as E119 suggested
(58.5 / 61.7 / 56.4 %); a K2 v4 change to that reading would need its own pre-registered check.

## E171 — *When*: where a look rejects the log's first segment, date the step by retrieve-then-look (pre-registered 2026-11-24, before running; GPU)

**Why.** E170's diagnosis (post hoc): its check says no on most first segments that start > 10 s early, but the step's
later log segments are rarely within 10 s. E154's retrieve-then-look dates steps the log lacks; here it replaces a
rejected first segment. Motivated by E170's data, so disclosed as such; the rule is fixed before any new look runs.
**Design** (`scripts/e171_when_reject_retrieve.py`, `E125_PROMPT=1|2|3`, `scripts/queue_week104.sh`). For each logged
*when* question whose first-segment check (E170's stored reply, same wording) said no (30, 38, 28 of 78): the step text's
5 best-matching 3 s windows by Qwen3-VL-Embedding (E154's retrieval), the 4B asks the same question on each; the answer
is the earliest yes window's start; none says yes: E125's answer. Others: E125's answers. Within 10 s over all 111;
paired video bootstrap (10,000, seed 0) against the same wording's E125. Stub (no yes) reproduces E125 on all three
wordings (+0.0).
**Rule (fixed before).** E171 − E125 ≥ +4 points with the interval excluding 0, per wording; adopted for K2 v4 if two of
three meet it.
**Result (2026-11-24, `results/understanding/e171_when_reject_retrieve{,_p2,_p3}.md`).** Not met, none of three, and
all below E125: wording 1 32.4 vs 34.2 %, −1.8 (−6.3 … +2.7), 28 of 30 rejected steps dated by a retrieved yes;
wording 2 30.6 vs 33.3 %, −2.7 (−7.1 … +1.8), 33 of 38; wording 3 33.3 vs 34.2 %, −0.9 (−5.5 … +3.6), 27 of 28. A
retrieved yes almost always exists and is no better placed than the rejected segment. Not adopted; K2 v4 unchanged.

## E170 — *When*: check the log's first segment with a look, else take the next (pre-registered 2026-11-24, before running; GPU)

**Why.** K2 v4's weakest objective type is *when* (37.8 % within 10 s). E125 starts from the asked step's first segment
in the live log; 27 of the 78 logged steps start > 10 s before the annotated onset (E152's short early segments). E152
(the longest segment) moved too many correct answers. A check of each segment is a targeted alternative. Disclosed peek
(annotation only, no look run): for 19 of the 27, a later segment of the step starts within reach of the onset.
**Design** (`scripts/e170_when_verify.py`, `E125_PROMPT=1|2|3`, `scripts/queue_week103.sh`). For each logged *when*
question: the 4B looks at 3 frames around the middle of each of the step's segments in time order (up to 4), with
E125's question; the first segment whose look says yes is chosen (none: the first). E125's backward onset look then
runs from the chosen start (E125's stored replies when the first is chosen). Others: the reader, as E125. Within 10 s
over all 111; paired video bootstrap (10,000, seed 0) against the same wording's E125 / E126 / E127. Stub (every
check yes) reproduces E125 (34.2 %, +0.0).
**Rule (fixed before).** Checking the segment helps *when* if E170 − E125 ≥ +4 points with the interval excluding 0,
per wording; adopted for K2 v4 if two of three wordings meet it.
**Result (2026-11-24, `results/understanding/e170_when_verify{,_p2,_p3}.md`).** Not met, none of three. Wording 1:
33.3 % vs E125's 34.2 %, −0.9 (−6.2 … +4.5), 22 starts moved; wording 2: 36.0 vs 33.3 %, +2.7 (−1.9 … +8.0), 18 moved;
wording 3: 36.9 vs 34.2 %, +2.7 (−2.7 … +8.9), 22 moved. Not adopted; K2 v4 unchanged (69.1 % with the presence prior).
Diagnosis (after the result, not tested): the check does reject most early first segments (says no on 18, 22, 18 of
the 27), but the segment it then picks starts within 10 s of the onset for only 4, 6, 6 of the moved questions; the
loss is in the later segments' placement, not in the check.

## E169 — Is the longest-segment order a property of one step log? (pre-registered 2026-11-24, before running; CPU)

**Why.** E162b (*order* 93.8 %) answers both-logged *order* questions by the order of the steps' longest segments in the
live log (E100c: three heads, causal). A claimed gain from one log could be an artefact of its decoding.
**Design** (`scripts/e169_order_logs.py`; CPU, no new calls). Only the both-logged part of E162b (no retrieved looks):
an *order* question both of whose steps are in the log is answered by their longest segments' order; the rest keep the
9B reader on `e100c_fine`. On four logs from `scripts/e100_fine_steps.py` (heads trained leave-one-video-out, as
always): three heads causal (the live log), three heads centred, SigLIP 2 alone causal, SigLIP 2 alone centred.
Accuracy over all 112; paired video bootstrap (10,000, seed 0) against the reader.
**Rule (fixed before).** On each of the three other logs, rule − reader ≥ +4 points with the interval excluding 0; the
longest-segment order is not one log's artefact if all three meet it.
**Result (2026-11-24, `results/understanding/e169_order_logs.md`).** Not met. Live log (three heads, causal): 84.8 %,
+5.4 (+1.8 … +9.8) over the reader's 79.5 % (this part alone; E162b's 93.8 % adds the retrieved looks). Three heads
centred: identical, and necessarily so: the centred log is the causal one shifted 4 s earlier (same labels, same
segments; checked on 16_10), so it is not an independent test, which I did not see when fixing the rule. SigLIP 2 alone:
+2.7 (−2.7 … +8.0) causal, +1.8 (−4.5 … +8.0) centred. The longest-segment order helps with the three-head log; with a
weaker log its gain shrinks below the bar. E162b's gain depends on the log's quality.

## E168 — Do the retrieved looks tell a done recipe step from a really missing one? (pre-registered 2026-11-24, before running; GPU)

**Why.** E164 / E165: presence for the recipe's own steps the log lacks rose mostly by the prior (yes for all 20: +7.1),
and with 3 gold-no questions the looks' discrimination could not be shown. CaptainCook4D annotates 18 recipe steps as
missing in the 14 dev videos (really not done; 13 of them are absent from the live log too).
**Design** (`scripts/e168_missing_probe.py`, `E133_PROMPT=1|2|3`, `scripts/queue_week102.sh`). Negatives: the 18 missing
steps, each looked for with E164's procedure (5 retrieved windows, E133's question; yes if any window says yes).
Positives: E164's 17 gold-yes questions with that wording's replies. Balanced accuracy over the 35 (yes for all: 50 %);
video bootstrap (10,000, seed 0).
**Rule (fixed before).** The looks discriminate if the balanced accuracy is ≥ 70 % with the interval's lower end > 50 %,
per wording; two of three for a verdict. If not, presence should use the recipe prior, not the looks.
**Result (2026-11-24, `results/understanding/e168_missing_probe{,_p2,_p3}.md`).** Not met, none of three: balanced
63.9 % (50.0 … 70.0; yes on done steps 100 %, on missing steps 72 %), 66.3 % (44.7 … 82.2; 88 / 56 %), 69.4 % (60.0 …
83.3; 100 / 61 %). The looks lean yes on any recipe step; they tell done from missing only weakly. By this rule, K2 v4's
presence for the recipe's own steps the log lacks should be the recipe prior (yes, no looks: K2 v4 69.1 %, E165's
reference row) rather than E164's looks (69.4 %); the 0.3 points the looks add are not shown to come from seeing.

## E167 — *Now* by rule: a time between segments takes the next segment if it starts within 12 s (pre-registered 2026-11-24, before running; GPU judge)

**Why.** P4. 32 of 161 *now* times fall between the live log's segments, where E102's rule takes the last segment
before. The log names a step up to ~12 s after it begins (E125's reach), so a time in a gap shortly before the next
segment likely already belongs to that step (for 16 of the 32 the next start is nearer than the last end).
**Design** (`E150_MODE=gapnext` in `scripts/e150_now_shift.py`, `scripts/queue_week101.sh`). E102's rule, except at a time
between segments: the next segment's text if it starts within 12 s (fixed from E125's reach, not tuned), else the last
before. No shift. As E150: 9B judge with E102's prompt against E102's stored judgements; paired video bootstrap; exact
sub-step share reported. Needs the log up to 12 s past t (a memory question; live, 12 s late).
**Rule (fixed before).** E150's: E167 − E102 ≥ +4 points (judged) with the interval excluding 0 and the exact sub-step
share not lower.
**Result (2026-11-24, `results/understanding/e150_now_shift_gapnext.md`).** Not met: 64.0 vs 62.4 % (9B-judged), +1.6
(−2.6 … +6.0); exact sub-step 60.9 vs 57.8 % (objective; 12 answers changed). (The output's text says "shift"; it is the
gap rule.)

## E166 — The error look on the 12 s after the step (its effects) (pre-registered 2026-11-24, before running; GPU)

**Why.** P1 (errors, 57.4 % balanced: K2 v4's weakest type). AEM (T103) judges an action by its effects after it is
done; many CaptainCook4D errors (quantities, doneness, a burnt or under-cooked result) may show in the pan or bowl
after the step rather than during it. E108 looks during the step's first log segment.
**Design** (`scripts/e166_error_after.py`, a copy of E153's script, `E107_PROMPT=1|2|3`, `scripts/queue_week100.sh`).
As E108 (6 frames, 448 px, its question per wording; the reader where the log lacks the step), with the window the 12 s
right after the step's first log segment ends. Only the window changes. Balanced accuracy; paired video bootstrap
(10,000, seed 0) against E108 (wording 1). The 12 s is fixed here, as E156's.
**Rule (fixed before).** E166 − E108 ≥ +4 points with the interval excluding 0, per wording; adopted if two of three
meet it.
**Result (2026-11-24, `results/understanding/e166_error_after{,_p2,_p3}.md`).** Not met, none of three: 56.4 % (−1.1,
−7.8 … +6.7), 46.8 % (−10.6, −21.5 … +0.0), 55.3 % (−2.1, −10.0 … +7.0) against E108's 57.4 %. The 12 s after the step
do not show the errors better than the step itself.

## E165 — K2 v4 with E164's *presence* answers (pre-registered 2026-11-24, before running; CPU)

**Why.** E164 met its rule on all three wordings (+8.6, +7.1, +9.3). Companion (computed after E164, not part of its
rule): answering yes to all 20 without looking gives 17 / 20 (+7.1); the looks give 19, 17, 20. The gain is mostly the
prior that a recipe step the log missed was done; the looks add 0–3 answers, and only 3 of the 20 are gold no.
**Design** (`E136_PRES=retrieve` with `E136_SRC=retrieve E136_ORDER=longest` in `scripts/e136_v4_scan.py`; outputs
`…_ret_ordlong_pres`). E163 with E164's answers (wording 1) for the 20 questions. Also reported, not part of the rule:
the same with "yes" for all 20 (no looks).
**Rule (fixed before).** E136's form: (+ E164) − E163 on understanding > 0 with the interval excluding 0.
**Result (2026-11-24, `results/understanding/e136_v4_scan_ret_ordlong_pres.md`): met.** Understanding 69.4 vs 67.7 %
(+1.7, +0.7 … +3.0); presence 95.7 vs 87.1 %. Reference (not part of the rule): yes for all 20 without looking, 69.1 %
(presence 94.3 %). K2 v4 candidate 69.4 %, of which 1.4 points come from the recipe prior and 0.3 from the looks. (The
script's rule line reads "the dated order answers add"; it is E165's.)

## E164 — *Presence* for the recipe's own steps the log lacks: retrieve-then-look (pre-registered 2026-11-24, before running; GPU)

**Why.** P1 (presence). K2 v4's presence is 87.1 %. CPU breakdown (this heartbeat): 65 of 70 gold-no questions ask
about the other recipe's steps and the reader gets 63 of them; of the 17 gold-yes questions whose step the live log
lacks, the reader gets 4. Those, with 3 gold-no questions about the recipe's own steps, are 20 questions where the
log has nothing to say. **Disclosed:** whether a step belongs to the video's recipe is taken from the recipe's step
list (every annotated sub-step of that recipe in the dev recordings, as E104); a deployed assistant has this from the
recipe it is following (K1), not from annotations of the same videos.
**Design** (`scripts/e164_presence_retrieve.py`, `E133_PROMPT=1|2|3`, `scripts/queue_week99.sh`). For those 20: E154's
retrieval (the step text's 5 best 3 s windows by Qwen3-VL-Embedding) and E133's question; yes if any window says yes,
else no. The rest keep the reader. Only those answers' source changes. Accuracy over all 140; paired video bootstrap
(10,000, seed 0) against the reader.
**Rule (fixed before).** E164 − reader ≥ +4 points with the interval excluding 0, per wording; adopted if two of three
meet it (E164b / E164c in the same queue).
**Result (2026-11-24, `results/understanding/e164_presence_retrieve{,_p2,_p3}.md`): met, three of three.** E164 95.7 %
(+8.6, +3.6 … +15.0; 19 / 20 vs the reader's 7), E164b 94.3 % (+7.1, +3.6 … +11.4; 17 / 20), E164c 96.4 % (+9.3,
+3.6 … +15.7; 20 / 20). **Read with care:** 17 of the 20 are gold yes, so yes for all 20 without looking gives 17 / 20
(+7.1). On the 17 gold yes the looks say yes for 17, 15, 17; on the 3 gold no they say no for 2, 2, 3. Half of all
windows got a yes (51, 50, 54 of 100). The gain is mostly the prior that a recipe step the log missed was done; with 3
gold-no questions the looks' discrimination is not shown. Objective. Blind page `e164_review.html` (18 clips: is the
step happening in the window the look said yes to?).

## E163 — K2 v4 with E162b's *order* answers (pre-registered 2026-11-24, before running; CPU)

**Why.** E162b met its rule (*order* 93.8 vs E158's 87.5 %, +6.2, +1.8 … +11.6).
**Design** (`E136_SRC=retrieve E136_ORDER=longest` in `scripts/e136_v4_scan.py`; outputs `…_ret_ordlong`). E155 with
E162b's answers for every *order* question both of whose steps it dates (longest segments; retrieved looks for missing
steps); the rest keep the reader. Compared with E155 (the rows' "E155"); E159 for reference.
**Rule (fixed before).** E136's form: (+ E162b) − E155 on understanding > 0 with the interval excluding 0.
**Result (2026-11-24, `results/understanding/e136_v4_scan_ret_ordlong.md`): met.** Understanding 67.7 vs 64.9 % (+2.9,
+0.9 … +5.4); *order* 93.8 %; objective parts without presence +4.8 (+1.5 … +8.9). K2 v4 candidate: 67.7 % (E159's
66.5 %; K2 v3 live 42.3 %). (The rule line printed by the script says "the dated order answers add"; it is E163's.)

## E162 — *Order* with logged steps dated by their longest segment (pre-registered 2026-11-24, before running; CPU)

**Why.** E158 dates a step the log has by its first segment, which E152 found is often a short early false detection
(20 of 78 *when* answers > 2 min early); the longest segment is the step's main occurrence more often (E152: +4.5,
not met for *when*, where the exact time matters; *order* needs only the relative order). E137 (order of first segments
for all questions): −1.8.
**Design** (`scripts/e162_order_longest.py`; CPU, no new calls). (a) As E158 (wording 1, its replies), with a logged
step dated by the start of its longest segment (ties: the first). (b) The same rule for the 52 questions with both steps
in the log (the longest segments' order), which E158 leaves to the reader. Accuracy over all 112; paired video bootstrap
(10,000, seed 0).
**Rule (fixed before).** (a) E162a − E158 ≥ +2 points with the interval excluding 0; (b) E162b (E158 + part b) − E158
≥ +2 points with the interval excluding 0.
**Result (2026-11-24, `results/understanding/e162_order_longest.md`).** (a) Not met: 88.4 vs 87.5 % (+0.9, +0.0 … +2.7).
(b) Met: 93.8 % (+6.2, +1.8 … +11.6); the reader 79.5 %. With the longest segments, the log's own order beats the
reader on the both-logged questions (E137's first segments: −1.8). No VLM call, so no wording test; one rule fixed
before running, the idea taken from E152. Objective. Blind page `e162_review.html` (12 clips: is each step happening
at its longest segment's start?).

## E161 — Retrieve-then-look over the union of both retrievers' windows (pre-registered 2026-11-24, before running; CPU + GPU)

**Why.** E160: with SigLIP 2 as the retriever, *order* holds (+9.8, +2.7 … +18.8) but *when* does not (3 / 33, +1.8,
−1.8 … +5.4); Qwen3-VL-Embedding gave 5 / 33. The two retrievers may find different windows; looking at both sets
costs ≤ 10 looks per step.
**Design** (`scripts/e161_union.py N`; `scripts/queue_week98.sh`). For each wording N, the windows are the union of
Qwen3-VL-Embedding's top 5 and SigLIP 2's top 5, with each run's own replies (a window both chose: the Qwen run's reply);
E154's answer rule for *when* (the 33 the log lacks) and E158's for *order*. Wording 1 needs no new looks (E154, E158,
E160a, E160b); wordings 2 and 3 first run the SigLIP 2 looks with that wording (`E154_ENC=siglip2 E133_PROMPT=2|3` for
both scripts, GPU), then the union. Only the window set changes.
**Rule (fixed before).** Per part and wording, E154's rule (*when*) and E158's (*order*); the union is adopted for a part
if two of three wordings meet it.
**Result, wording 1 (2026-11-24, `results/understanding/e161_union.md`).** Met for both parts, with exactly E154's and
E158's numbers: *when* 5 / 33 (+3.6, +0.9 … +6.3), *order* 87.5 % (+8.0, +0.9 … +17.0). SigLIP 2's extra windows change
no answer's correctness here. Wordings 2 and 3 running. (The SigLIP 2 runs for wordings 2 / 3 write `…_p2_sig` /
`…_p3_sig` files whose titles say E160a / E160b; they are E161's side runs.)
**Result, wordings 2 and 3 (`results/understanding/e161_union_p2.md`, `…_p3.md`).** E161b: *when* 4 / 33 (+2.7, +0.0 …
+5.4, not met), *order* 88.4 % (+8.9, +1.8 … +17.0, met); E161c: *when* 5 / 33 (+3.6, +0.9 … +6.3, met), *order* 87.5 %
(+8.0, +0.9 … +17.0, met). By its rule the union is adopted for both parts (*when* 2 of 3, as Qwen alone; *order* 3 of 3,
Qwen alone 2 of 3). Its wording-1 answers equal E154's / E158's, so K2 v4's numbers do not change; it makes *order*
pass all three wordings at up to twice the looks.

## E160 — Retrieve-then-look with SigLIP 2 as the retriever (pre-registered 2026-11-24, before running; GPU)

**Why.** E154 (*when*) and E158 (*order*) are adopted with Qwen3-VL-Embedding as the retrieval tier. Is the gain the
two-tier design, or that one embedding model? SigLIP 2 (already in the live tracker, 240 ms / frame against 551 ms)
has its own text tower.
**Design** (`E154_ENC=siglip2` in `scripts/e154_when_retrieve.py` (E160a) and `scripts/e158_order_retrieve.py` (E160b);
`scripts/e160_siglip_text.py` embeds the 39 sub-step texts with SigLIP 2's text tower; `scripts/queue_week97.sh`).
As E154 and E158 (wording 1), with SigLIP 2 frame features (data/emb1/siglip2_so400m) and text features for the
ranking. Only the retriever changes.
**Rule (fixed before).** E160a: E154's rule; E160b: E158's rule. The two-tier gain does not hang on one embedding model
if both are met.
**Result (2026-11-24, `results/understanding/e154_when_retrieve_sig.md`, `e158_order_retrieve_sig.md`).** Not met (one
of two). E160b (*order*) met: 89.3 vs 79.5 % (+9.8, +2.7 … +18.8), above Qwen3-VL-Embedding's 87.5 %. E160a (*when*) not
met: 3 / 33 vs 1 / 33 (+1.8, −1.8 … +5.4; Qwen: 5 / 33). The 4B said yes to 49 % of the windows. The *order* gain
survives a change of retriever; the *when* gain on 33 questions depends on it.

## E159 — K2 v4 with E158's dated *order* answers (pre-registered 2026-11-24, before running; CPU)

**Why.** E158 met its rule on two of three wordings (E158 +8.0, E158c +7.1; E158b +6.2 with the interval reaching 0).
**Design** (`E136_SRC=retrieve E136_ORDER=retrieve` in `scripts/e136_v4_scan.py`; CPU, no new calls; outputs
`…_ret_ord`). E155 (K2 v4 + E154's retrieved *when* looks) with E158's answers (wording 1) for the 52 *order* questions it
dates. Only those answers change.
**Rule (fixed before).** E136's form: (+ dated order) − E155 on understanding > 0 with the interval excluding 0.
**Result (2026-11-24, `results/understanding/e136_v4_scan_ret_ord.md`): met.** Understanding 66.5 vs 64.9 % (+1.6, +0.2 …
+3.4); *order* 87.5 vs 79.5 %; objective parts without presence +2.7 (+0.3 … +5.7). K2 v4 candidate: E155 + E158's
dated order, 66.5 % (K2 v3 live 42.3 %). Blind page `e158_review.html` (16 clips: is the missing step happening where
the look dated it?).

## E158 / E158b / E158c — *Order* where the log lacks a step: date it by retrieve-then-look (pre-registered 2026-11-24, before running; GPU)

**Why.** 60 of 112 *order* questions name a step the live log lacks; the reader gets 43 of them (72 %; 79.5 % over all).
E154 dates missing steps by retrieving the step text's best windows and looking (two of three wordings).
**Design** (`scripts/e158_order_retrieve.py`, `E133_PROMPT=1|2|3`, `scripts/queue_week96.sh`). For those questions,
each missing step is dated as in E154 (top 5 windows, E133's question; the earliest yes window's start; none: undated);
a step in the log by its first segment's start. Both dated (and not equal): the earlier is the answer; else the 9B
reader. Other questions keep the reader. Only those questions' source changes. Accuracy over all 112; paired video
bootstrap (10,000, seed 0) against the reader.
**Rule (fixed before).** E158 − reader ≥ +4 points with the interval excluding 0, per wording; adopted if two of three
meet it (E158b / E158c run in the same queue).
**Result (2026-11-24, `results/understanding/e158_order_retrieve{,_p2,_p3}.md`): met, two of three wordings.** E158: 87.5
vs 79.5 % (+8.0, +0.9 … +17.0; 52 of 60 answered by the dated steps); E158c: 86.6 % (+7.1, +0.9 … +14.3; 53); E158b:
85.7 % (+6.2, +0.0 … +15.2; 42; not met). Objective. Adopted (E159).

## E157 / E157b / E157c — *When* from the step's segment that best matches the step text (pre-registered 2026-11-24, before running; GPU)

**Why.** P2. E152: the first segment of a step is often a short early false detection (20 of 78 answers > 2 min
early); taking the longest segment gave +4.5 (−0.9 … +9.9), not enough. E154 / E155 showed the step text's
Qwen3-VL-Embedding match finds the step's frames (two of three wordings). Choosing, among the log's segments of the
step, the one whose frames best match the step text may pick the real occurrence more often.
**Design** (`E125_SEG=retrieve` in `scripts/e125_onset_look.py`, `scripts/queue_week96.sh`; outputs `…_ret`, `…_p2_ret`,
`…_p3_ret`). For the 78 *when* questions whose log has the step: s = the start of the step's segment with the highest
mean cosine (frame feature ↔ step text, as E154) over its seconds; then E125's onset look back from s (windows to
s − 12, the first no stops), in wording 1 (E157), 2 (E157b) and 3 (E157c). Only the segment choice changes. Each is
paired against the same wording's first-segment run (E125 / E126 / E127), whose replies are reused where s is the same.
**Rule (fixed before).** E152's, per wording: ≥ +4 points with the interval excluding 0. Adopted if two of three meet it.
**Withdrawn before running (2026-11-24).** The stub test (no yes anywhere) showed the best-matching segment's start alone
within 10 s for 23.4 % (the first segment: 27.9 %). The look moves s back by at most 12 s, so it cannot add the 15 points
needed; not run. The script option stays for the record.

## E156 — The error look where the log lacks the step, on a retrieved window (pre-registered 2026-11-24, before running; GPU)

**Why.** P1. E154 / E155: retrieving windows by the step text's embedding, then looking, works for *when* (two of three
wordings). E108's error look has no window for the 28 of 94 error questions whose log lacks the step and falls back to
the 9B reader there (the reader is near chance on errors).
**Design** (`scripts/e156_error_retrieve.py`, `scripts/queue_week95.sh`). For those questions only: per second, cosine of
the cached Qwen3-VL-Embedding frame feature with the step text's embedding (E104's), averaged over each 12 s window; the
best window; the 4B answers E108's question on 6 frames evenly spaced over it (wording 1, 448 px). The rest keep E108's
answers. Only the fallback questions' source changes (retrieved look instead of the reader). Balanced accuracy; paired
video bootstrap (10,000, seed 0) against E108. The 12 s width is fixed here, not tuned.
**Rule (fixed before).** E156 − E108 ≥ +4 points with the interval excluding 0. If met, two more wordings decide. E156b / E156c
(E119's / E121's wordings, `E107_PROMPT=2|3`) run in the same queue and count only if E156 meets the rule.
**Result (2026-11-24, `results/understanding/e156_error_retrieve{,_p2,_p3}.md`).** Not met: balanced 62.8 vs 57.4 %, +5.3
(−0.8 … +11.8); E156b −1.1 (−10.4 … +7.1); E156c +3.2 (−1.8 … +8.9). Not adopted.

## E155 — K2 v4 with E154's retrieved looks for the *when* questions the log lacks (pre-registered 2026-11-24, before running; CPU)

**Why.** E154 met its rule on two of three wordings (E154 +3.6, E154c +3.6; E154b +2.7 with the interval reaching 0),
so the retrieved look is adopted for these 33 questions, at 5 looks per question instead of E133's ~80 s of looks.
**Design** (`E136_SRC=retrieve` in `scripts/e136_v4_scan.py`; CPU, no new calls; outputs `…_ret`). As E136 (E128 plus a
look answer for the 33 questions), with E154's answers (wording 1) in place of E133's scan.
**Rule (fixed before).** E136's: (+ retrieved looks) − E128 on understanding > 0 with the interval excluding 0.
**Result (2026-11-24, `results/understanding/e136_v4_scan_ret.md`): met.** Understanding 64.9 vs 64.1 % (+0.7, +0.2 …
+1.4); *when* 37.8 vs 34.2 %; objective parts without presence +1.2 (+0.3 … +2.4). The same total as E136's scan, at 5
looks per question. K2 v4 candidate: E128 + E154's retrieved looks, 64.9 %. Blind page `e154_review.html` (4 clips).

## E154 — *When* where the log lacks the step: retrieve 5 windows, then look (pre-registered 2026-11-24, before running; GPU)

**Why.** P2. E133's scan (3 s windows every 15 s) met its rule (+3.6) but cost ~80 s of looks per question and failed
two of three wordings. The thesis's dual tier suggests retrieving first: the cached Qwen3-VL-Embedding frame features
ranked against the step text (zero-shot, E104: weak as a log, 31 % per second, but possibly enough to shortlist).
**Design** (`scripts/e154_when_retrieve.py`, a copy of E133's script, `scripts/queue_week93.sh`, chained after E153). For
the 33 *when* questions whose live log lacks the step: per second, cosine of the frame feature with the step text's
embedding (E104's), averaged over each 3 s window; the top 5 windows, each start ≥ 15 s from those taken. The 4B asks
E133's question on those 5 only; answer rule as E133 (the yes nearest the reader's time, else the reader). Only the
windows change (5 retrieved vs every 15 s). 165 looks in all, ≈ 5 s per question.
**Rule (fixed before).** E133's: retrieved looks − reader ≥ +2 points of the 111 with the interval excluding 0. If met,
two more wordings decide adoption (E133 failed there). E154b / E154c (E126's / E127's wordings, `E133_PROMPT=2|3`,
`scripts/queue_week94.sh`) are run in advance, chained after E154, and count only if E154 meets the rule.
**Result (2026-11-24, `results/understanding/e154_when_retrieve{,_p2,_p3}.md`): met, two of three wordings.** E154: 5 of 33
within 10 s vs the reader's 1 (+3.6 of 111, +0.9 … +6.3); E154c: 5 / 33 (+3.6, +0.9 … +6.3); E154b: 4 / 33 (+2.7,
+0.0 … +5.4, not met). The 4B said yes to 42–54 % of the retrieved windows. 165 looks per wording in about 5 min
(≈ 10 s per question, against E133's ~80 s). Same gain as E133's scan, now robust to wording (E133: one of three).
Adopted for the 33 questions (E155). Objective.

## E153 — The error look over the step's longest segment, not its first (pre-registered 2026-11-24, before running; GPU)

**Why.** P1 (errors). E108 looks at the first segment of the asked step in the live log; E152's analysis found the
first segment is often a short early false detection (20 of 78 *when* answers > 2 min early). Looking at the step's
longest segment may show the step itself more often. (E140, all segments joined: −1.1.)
**Design** (`scripts/e153_error_longest.py`, a copy of E140's script, `scripts/queue_week92.sh`). As E108 (6 frames
evenly over the window, wording 1, 448 px; reader where the log lacks the step), with the window the step's longest
segment (ties: the first). Only the window changes; where the longest is the first, E108's answer stands. Balanced
accuracy; paired video bootstrap (10,000, seed 0) against E108.
**Rule (fixed before).** As E140: E153 − E108 ≥ +4 points with the interval excluding 0. If met, two more wordings
decide adoption.
**Result (2026-11-24, `results/understanding/e153_error_longest.md`).** Not met: balanced 60.6 vs 57.4 %, +3.2 (−1.6 …
+10.0); 36 of 66 looked-at questions changed window. Against the reader +10.6 (+5.6 … +16.3).

## E152 — *When* from the step's longest segment, not its first (pre-registered 2026-11-24, before running; GPU)

**Why.** P2 (*when*). In E128, of the 78 *when* answers whose log has the step, 37 are within 10 s, but 20 are more than
2 min too early: the step's first segment is a short early false detection, and for 21 questions a later segment of
the step starts within 15 s of the gold time (CPU check on E128's answers, this heartbeat). The step's longest segment
should be its main occurrence more often than its first one.
**Design** (`E125_SEG=longest` in `scripts/e125_onset_look.py`, `scripts/queue_week91.sh`; outputs `…_long`). As E125
(wording 1, windows back to s − 12, the first no stops the run), with s the start of the step's longest segment (ties:
the first) instead of its first. Only the segment choice changes; E125's replies are reused where s is the same.
Paired video bootstrap (10,000, seed 0) against E125 (K2 v4's *when*).
**Rule (fixed before).** The longest segment improves *when* if E152 − E125 is ≥ +4 points (of the 111) with the
interval excluding 0. If met, two more wordings decide adoption (as E126 / E127).
**Disclosed before the run:** the stub test (no yes anywhere) printed the longest segment without the look: 29.7 % within
10 s (first segment 27.9 %), and its exploratory 4 s shift 37.8 %. Neither is part of the rule.
**Result (2026-11-24, `results/understanding/e125_onset_look_long.md`).** Not met: 38.7 % within 10 s against E125's
34.2 %, +4.5 (−0.9 … +9.9; 53 of 78 onsets moved). The run's first printout said +0.0: my E152 edit started the E125 arm
from the longest segment, not E125's own first segment. Fixed in the script (the E125 arm now starts at E125's s) and
rescored on the stored replies, no new looks; E132's comparison is unchanged by the fix (−3.6).

## E151 — The live reader's cut replies read for their choice (pre-registered 2026-11-23, before running; CPU)

**Why.** E149: with an 8,000-token limit the live reader is level with the batch read (−0.4), but 4 of 252 replies run
to 55–236 s, all long `evidence` fields; stopping when the JSON list closes would not help (it closes at the end). The
scorer needs only `choice`, which every reply states in its first ~40 tokens. With a short limit, reading `choice`
(and `answer`) from the cut reply could keep E147's speed and E149's accuracy.
**Design** (`scripts/e151_salvage.py`; CPU, no new calls). On E147's stored replies (120-token limit, live end-time order,
mlx-vlm decoding), where the JSON does not parse, take `choice` and `answer` with a regular expression
(`"choice": "<x>"`). Scored as E146 against the batch read; paired video bootstrap (10,000, seed 0). Only the parsing
changes. Reported also for E146's replies (my decoding loop).
**Rule (fixed before).** On E147's replies: within ±3 points of the batch read (E146's rule). If met, the live reader
keeps a short reply limit with this parse.
**Result (2026-11-23, `results/understanding/e151_salvage.md`).** Not met by the letter: 18 cut replies read; live 83.7 vs
batch 82.9 %, +0.8 (−1.2 … +3.2). The interval passes the upper bound (+3), not the lower: no loss beyond 1.2 points.
E146's replies (my loop) read the same way: +0.4 (−2.0 … +2.8). With this parse the live reader keeps E147's speed
(answers 2.3 s median) without E147's loss. The rule is not met, so this is not adopted by it; I propose a short limit plus the parse for K2
v4's live reader, for the author to decide (the equivalence bound is missed on the side of gains).

## FU13c / FU15c — The omission look under a third wording (pre-registered 2026-11-23, before running; GPU)

**Why.** Looks are adopted only if two of three wordings pass; FU13 and FU13b give wordings 1 and 2.
**Design** (`scripts/fusion/fu13c_alert_look.py`, a copy of FU13b's script; then `FU15_PROMPT=3` in
`scripts/fusion/fu15_alert_skip.py`; `scripts/queue_week90.sh`, chained after FU15 / FU15b). FU13 with E127's wording
("A cooking video, filmed from the cook's eyes: 3 of its frames are attached, in order. Has the step "<step>" begun in
these frames? Answer only yes or no."); FU15c applies FU15's 12 s skip to its replies. Only the wording changes.
**Rule (fixed before).** FU13's for each. Adoption: the look (FU13 form) needs two of FU13 / FU13b / FU13c; the skip
(FU15 form) needs two of FU15 / FU15b / FU15c, FU15 counting as exploratory only (so FU15b and FU15c both).
**Result (2026-11-23, `results/fusion/fu13c_alert_look.md`, `fu15c_alert_skip.md`).** Not met: FU13c keeps 21 of 32 true
alerts (66 %, 0.04 false / 10 min, precision 95 %); FU15c 22 of 32 (69 %, 0.04, 96 %). No wording passes in either form:
the look is not adopted. Across the eight arms (FU13–FU15c) the look removes 86–97 % of false alerts (1.43 → 0.04–0.17
/ 10 min) but keeps only 66–78 % of true ones; the true alerts lost are steps done later, out of order.

## FU15 / FU15b — The omission look skipping the 12 s before the alert (pre-registered 2026-11-23, before running; GPU)

**Why.** FU13b (not met: 24 of 32 true alerts kept, 0.17 false / 10 min) and FU14 (not met: 25 of 32, 0.17). FU14's
dropped true alerts are steps done later (out of order), and in 4 of the 8 parent scans the yes that drops them is the
window just before the alert (t − 3 … t). With the log's lag (E125: the step begins up to ~12 s before its first segment),
that window can already show the child step, which may look like the parent (stirring, adding to the pan). **Disclosed:**
this design was chosen after reading FU14's dropped alerts (wording 1), so FU15 is exploratory; FU15b, on wording 2
(FU13b's replies, whose drops I have not read), is the confirmatory arm.
**Design** (`scripts/fusion/fu15_alert_skip.py`, `FU15_PROMPT=1|2`, `scripts/queue_week89.sh`). As FU13 (FU15) / FU13b
(FU15b), one yes window drops a parent, but windows starting later than 12 s before the alert (here the first, t − 3)
are not used. Their replies are reused; scans whose only yes was in that window continue. Only the skip changes.
**Rule (fixed before).** FU13's, on FU15b: false alerts / 10 min at most half of the raw detector's and ≥ 80 % of the
true alerts kept (≥ 26 of 32). Reported for both.
**Result (2026-11-23, `results/fusion/fu15_alert_skip.md`, `fu15b_alert_skip.md`).** Not met: FU15b keeps 25 of 32 true
alerts (78 %, 0.17 false / 10 min), the same as FU14; FU15 (exploratory) 22 of 32 (69 %, 0.04) against FU13's 21.

## FU14 — FU13 with two yes windows needed to drop an alert (pre-registered 2026-11-23, before running; GPU)

**Why.** FU13 (not met): the look removes 32 of 33 false alerts (1.43 → 0.04 / 10 min, precision 95 %) but also 11 of
32 true ones (66 % kept, rule 80 %): a single yes window, possibly a wrong one, drops an alert. A single look is noisy
(E119); asking for two yes windows trades some false alerts for true ones.
**Design** (`scripts/fusion/fu14_alert_look2.py`, a copy of FU13's script, `scripts/queue_week88.sh`, chained after
FU13b). As FU13 (its wording, windows and alerts), but the scan stops at the second yes, and a parent counts as found
only with two yes windows. FU13's replies are reused; only the scans that stopped at a first yes continue. Only the
number of yes windows changes (1 → 2, fixed, not tuned).
**Rule (fixed before).** As FU13: false alerts / 10 min at most half of the raw detector's and ≥ 80 % of the true alerts
kept.
**Result (2026-11-23, `results/fusion/fu14_alert_look2.md`).** Not met: 29 alerts kept, 25 of 32 true (78 %; 26 needed),
0.17 false / 10 min (precision 86 %). The 7 true alerts still dropped are steps done later (out of order); the yes
windows come from similar-looking work, 4 of 8 in the window just before the alert (FU15).

## FU13b — FU13 under a second wording (pre-registered 2026-11-23, before running; GPU)

**Why.** Looks are wording-sensitive (E119); a look is adopted only if two of three wordings pass.
**Design** (`scripts/fusion/fu13b_alert_look.py`, a copy of FU13's script, `scripts/queue_week87.sh`, chained after
FU13). As FU13 with E126's wording ("Three frames from a first-person cooking video follow, oldest first. Is the person
already working on "<step>" in them? Reply with yes or no only."). Only the wording changes.
**Rule (fixed before).** As FU13. The look is adopted in the omission path only if FU13 and FU13b both meet it (else a
third wording decides).
**Result (2026-11-23, `results/fusion/fu13b_alert_look.md`).** Not met: 28 alerts kept, 24 of 32 true (75 %), 0.17 false
/ 10 min (precision 86 %). FU13c (third wording) decides the look.

## FU13 — FU12's omission alerts confirmed by a 4B look back at the video (pre-registered 2026-11-23, before running; GPU)

**Why.** FU12: on the live fine log the omission detector raises 2.90 false alerts / 10 min (oracle 0.85): most alerts
name a parent step the log missed, not one the cook skipped. A look can check the video for the named step before
alerting. The dev videos hold real omissions (18 annotated missing steps), so this is measured on unedited streams,
not FU12's synthetic deletions (a look would still see a deleted step in the video).
**Design** (`scripts/fusion/fu13_alert_look.py`, `scripts/queue_week86.sh`). FU12's detector (FU4's raw, 60 s cooldown,
the dataset's task graph) on the 14 unedited live fine logs; each alert names the parents never seen. Truth
(objective): an alert is true if a named parent has no gold segment starting before it. Look: per named parent, the 4B
scans back from the alert in 3 s windows every 15 s (E133's question and frames), stopping at the first yes; the alert is
kept if any named parent is not found. Only the look is added; alerts, cooldown and graph as FU12.
**Rule (fixed before).** The look confirms alerts if false alerts / 10 min fall to at most half of the raw detector's and
at least 80 % of the true alerts are kept.
**Result (2026-11-23, `results/fusion/fu13_alert_look.md`).** Not met. Of 65 raw alerts (32 true, 1.43 false / 10 min,
precision 49 %), the look keeps 22: 21 true, 1 false (0.04 false / 10 min, precision 95 %). False alerts fall far below
half, but only 21 of 32 true alerts are kept (66 %, rule 80 %): a yes window drops 11 alerts whose step had not been
done. Objective (truth from the gold segments). FU14 asks for two yes windows.

## E150 — *Now* by rule, reading the fine log 4 s after the asked time (pre-registered 2026-11-23, before running; GPU judge)

**Why.** P4 (*now*, N = 4). E100c's log is decoded with a trailing 9 s average (this second and the 8 before it), which
delays each change of step by about 4 s; E125 found the same delay at step starts (*when*). E102's rule reads the log at
the asked time t, so just after a change it may still name the previous step.
**Design** (`scripts/e150_now_shift.py`, `scripts/queue_week85.sh`, chained after E149). E102's rule at t + 4 s (half the
trailing window; fixed, not tuned), else the reader on `e100c_fine` as E102. Only the reading time changes. Judged by the
9B with E102's judge prompt (model-judged), against E102's stored answers and judgements; paired video bootstrap (10,000,
seed 0); objective companion: the exact sub-step share of both. The answer needs the log 4 s past t: fine for a memory
question; asked live, the answer would come 4 s late.
**Rule (fixed before).** Adopt the shift if shift − E102 ≥ +4 points with the interval excluding 0, and the exact
sub-step share is not lower.
**Result (2026-11-23, `results/understanding/e150_now_shift.md`).** Not met, narrowly: 66.8 vs 62.4 % (9B-judged), +4.3
(+0.0 … +9.0: the interval does not exclude 0); exact sub-step 61.5 vs 57.8 % (objective; 15 of 161 answers changed).
Not adopted.

## E149 — The live reader with the batch read's reply limit (pre-registered 2026-11-23, before running; GPU)

**Why.** E147 and E148 miss by −4.4 and −4.8 points. Raw replies: 18 of 252 live answers are empty because the reply was
cut at 120 tokens (long `evidence` fields) and its JSON could not be parsed; the batch read allows 8,000 tokens. The batch
read got 12–13 of those 18 right: 4.8–5.2 points, the whole gap. Not yet tested: that removing the cap closes it.
**Design** (`E143_DECODE=generate E143_MAXTOK=8000` in `scripts/e143_live_reader.py`, `scripts/queue_week84.sh`; outputs
`…_gen_mt8000_all`). As E147 (live end-time order, 30 s appends, 14 dev videos, mlx-vlm decoding from the live cache)
with replies up to 8,000 tokens. Only the reply limit changes. Latency as E143 (longer replies may take longer).
**Rule (fixed before).** As E146: within ±3 points of the batch read (interval of live − batch); and E143's latency rule.
**Result (2026-11-23, `results/understanding/e143_live_reader_gen_mt8000_all.md`).** Not met, narrowly: live 82.5 vs
batch 82.9 %, −0.4 (−3.2 … +2.4); the interval's lower end passes −3 by 0.2. No worse: yes (upper end > 0). Agreement
96 %. The reply limit explains almost all of E147's loss (−4.4 → −0.4). Latency rule met (appends ≤ 1.37 s; answers
2.3 s median, 3.5 s 90th pct), but the tail is long: 4 of 252 replies ran to 1,993–8,000 tokens (55–236 s), and 2
replies are still unparsed (one cut at 8,000 tokens, one at 595 tokens). A prototype needs a stop for runaway replies.

## E148 — How much does the end-time line order cost the live reader? (pre-registered 2026-11-23, before running; GPU)

**Why.** If E147 (mlx-vlm decoding, end-time order) still loses against the batch read, what remains is the line order
and the chunked prefill. This arm removes the order.
**Design** (`E143_DECODE=generate E143_MODE=once_start` in `scripts/e143_live_reader.py`, `scripts/queue_week83.sh`,
chained after E147; outputs `…_once_start_gen_all`). As E147 with the whole log in the batch read's start-time order fed
in one piece (not causal: the cost of the live order, not a live design). Only the order (and the append schedule)
changes.
**Rule (fixed before).** As E146: within ±3 points of the batch read. If E148 meets it and E147 does not, the end-time
order is what the live reader pays for.
**Result (2026-11-23, `results/understanding/e143_live_reader_once_start_gen_all.md`).** Not met: 78.2 vs 82.9 %, −4.8
(−8.3 … −1.2); 92 % agreement. E147 also missed, so by its rule the end-time order is not what the live reader pays for:
start order in one piece loses as much. Here too 18 replies were cut at 120 tokens (12 right in the batch read, 4.8
points). (Appends 7–18 s: the whole log in one piece, not a live schedule.)

## E147 — The live reader with mlx-vlm's own decoding (pre-registered 2026-11-23, before running; GPU)

**Why.** E146: the live reader loses 4.8 points against the batch read (−7.9 … −1.6). E145 pointed at my decoding loop.
Checked on CPU: the log tokenised line by line gives exactly the batch prompt's tokens (16_10: 4,066 of 4,066), so the
joins are not the cause; and mlx-vlm's `generate` reuses the live cache when its token ids are the prompt's prefix (probe:
2.3–3.3 s per answer).
**Design** (`E143_DECODE=generate` in `scripts/e143_live_reader.py`, `scripts/queue_week82.sh`; outputs `…_gen_all`). As
E146 (end-time order, 30 s appends, 14 dev videos), but each answer is decoded by mlx-vlm's `generate` (the batch read's
path) from a copy of the live cache; the script asserts the cache's tokens are the prompt's prefix. Only the decoding
changes. Smoke test on 16_10: 18 / 18 choices as the batch read, answers 2.4 s.
**Rule (fixed before).** As E146: within ±3 points of the batch read (interval of live − batch).
**Result (2026-11-23, `results/understanding/e143_live_reader_gen_all.md`).** Not met: live 78.6 vs batch 82.9 %, −4.4
(−7.5 … −1.6); 92 % agreement; latency holds (appends median 0.25 s, max 1.46 s; answers 2.3 s median, 3.5 s 90th pct;
4.0 GB). The raw replies show why: 18 of 252 replies were cut at 120 tokens (long `evidence` fields) and could not be
parsed; the batch read (8,000-token limit) got 13 of those right, 5.2 points. E149 tests that.

## E146 — The live reader on all 14 dev videos: does it answer as well as the batch read? (pre-registered 2026-11-23, before running; GPU)

**Why.** E143–E145 differ from the batch read by 3–6 answers of 54 each, within noise on three videos; the live reader's
accuracy needs the whole dev set.
**Design** (`scripts/e143_live_reader.py all`, `scripts/queue_week81.sh`; outputs `…_all`). E143's live mode (appends
every 30 s in end-time order, answers from the cache) on the 14 dev videos' *order* and *presence* questions. Paired
video bootstrap (10,000, seed 0) of live − batch accuracy (the batch read `.Lqwen354bmlx4bits`). Latency as E143.
**Rule (fixed before).** The live reader answers as well as the batch read if the interval of live − batch lies within
±3 points (as E122); reported too: whether it is no worse (the interval's upper end > 0).

**Result (2026-11-23, `results/understanding/e143_live_reader_all.md`): not met.** On the 14 dev videos (252 questions)
the live reader scores 78.2 % against the batch read's 82.9 % (−4.8, −7.9 … −1.6; 91 % agreement): a real loss, not
noise. Latency holds: 457 appends ≤ 1.02 s (median 0.25 s), answers 2.4 s median, 4.0 GB. Objective.

## E145 — Does the decoding loop reproduce the batch read on the batch prompt's own tokens? (pre-registered 2026-11-23, before running; GPU)

**Why.** E144: fed in one piece, start-time order, the loop scores 74.1 % against the batch read's 85.2 %. The loop
tokenises the head, the log and the question apart; the batch read tokenises the whole prompt at once.
**Design** (`E143_MODE=once_ids` in `scripts/e143_live_reader.py`, `scripts/queue_week80.sh`). The batch read's exact
prompt (start-time order, the question included) tokenised once, fed through the same loop (prefill, greedy decoding).
Only the tokenisation changes. Reported: accuracy and agreement with the batch read.
**Rule (fixed before).** The joins' tokenisation explains E144's gap if `once_ids` is within 3 points of 85.2 %;
otherwise the loop itself differs from mlx-vlm's generate (decoding, not tokenisation).

**Result (2026-11-23, `results/understanding/e143_live_reader_once_ids.md`): not met.** On the batch prompt's own tokens
the loop scores 79.6 % (94 % agreement) against 85.2 %: 3 answers of 54 still differ with identical input, so the loop's
chunked prefill (512 tokens) and greedy decoding change some answers by themselves; by the rule the gap is the loop's
decoding, not only the tokenisation. (Its latency rows are not E143's: a cold full prefill per question.) Objective.

## E144 — E143's accuracy loss: the line order or the joins? (pre-registered 2026-11-23, written while the job loaded the model, before any output; GPU)

**Why.** E143 met its latency rule, but on its 54 questions the live reader scores 74.1 % against the batch read's
85.2 % (83 % agreement). Two things differ: the lines are in end-time order, and the log is tokenised in 30 s pieces.
**Design** (`E143_MODE` in `scripts/e143_live_reader.py`, `scripts/queue_week79.sh`). The same decoding loop with the
whole log fed in one piece: arm `once_end` (end-time order, as live), arm `once_start` (the batch read's start-time
order; checks the loop against the batch read). Only the feeding / order changes. (The queue was started a minute
before this entry was written; no output had been produced.)
**Rule (fixed before).** The order explains the loss if `once_end` is within 3 points of E143's 74.1 % and `once_start`
within 3 points of 85.2 %; the joins explain it if `once_end` is within 3 points of 85.2 %. Otherwise unexplained.

**Result (2026-11-23, `results/understanding/e143_live_reader_once_end.md`, `…_once_start.md`): unexplained, by the rule.**
`once_end` 68.5 % (78 % agreement), `once_start` 74.1 % (89 % agreement), against the batch read's 85.2 %. Even in
start-time order and in one piece, my decoding loop loses 11 points, so part of E143's loss is in how the loop
tokenises and feeds the prompt (head, log and question tokenised apart), not the line order; the end-time order costs a
further 5.6 points. Small: 54 questions (6 answers per 11 points). Objective.

## E143 — A live reader for K2 v4: the log prefilled as it grows (pre-registered 2026-11-23, before running; GPU)

**Why.** K2 v4's reader answers from the whole log; in the cached reads the first call of each video re-reads the log
(17–243 s), and mlx-vlm's prompt reuse re-reads it again when the log grows (checked: extending 2,006 → 3,950 tokens took
9.3 s, the same as a cold read). Live, the log must be read as it grows. Feeding only the new lines' tokens to the
language model on top of its cache works (probe: 1,944 tokens in 4.6 s). E115 timed the looks; this times the reader.
**Design** (`scripts/e143_live_reader.py`, `scripts/queue_week78.sh`). The 4B (K2 v4 on one model) and the log text of
`e100c_fine`'s 4B read, for the three longest dev logs (16_3, 16_40, 16_17; 41, 28, 29 min). Lines are appended once
their segment closes (end-time order), every 30 s of video, by incremental prefill; at the end each *order* and
*presence* question (18 per video) is answered from a copy of the cache (question prefill + greedy decoding ≤ 120
tokens). Timed per append and per answer; mlx peak memory. Agreement and accuracy against the batch read reported, not
tested (line order and tokenisation at the joins differ). Smoke test on 16_10 (not in the set): appends ≤ 0.51 s,
answers median 2.4 s, 3.5 GB, the same 18 choices as the batch read.
**Rule (fixed before).** The live reader keeps up and answers in time if the 90th percentile of the 30 s appends is
≤ 30 s and the median answer is ≤ 10 s.

**Result (2026-11-23, `results/understanding/e143_live_reader.md`): met.** 188 appends: median 0.25 s, 90th percentile
0.49 s, max 0.96 s (each 30 s of video absorbed in under a second); answers median 2.9 s, 90th percentile 4.0 s; 3.8 GB.
But accuracy falls: 74.1 % against the batch read's 85.2 % on the same 54 questions (83 % agreement). E144 asks why.
Objective.

## E142 — The *now* check under a second wording (pre-registered 2026-11-23, before running; GPU VLM)

**Design** (`E141_PROMPT=2` in `scripts/e141_now_verify.py`, `scripts/queue_week77.sh`, chained after E141; outputs
`…_p2`). As E141 with E126's wording. Only the wording changes. Scorer checked on stubs (all yes: 62.4 %). Counts toward
adoption only if E141 meets its rule. **Rule (fixed before).** As E141.

**Result (2026-11-23, `results/understanding/e141_now_verify_p2.md`): not met.** Under this wording the look rejects 66 of
161 rule answers and *now* falls to 50.9 % (−11.5, −17.4 … −6.0); as registered, it could not lead to adoption (E141 not
met). Model-judged.

## E141 — *Now* by rule, checked by a 4B look (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** *Now* by rule (E102: 62.4 %, judged) is K2 v4's largest gain; where the log's sub-step at t is wrong, the 4B's
yes / no look (good at recognising steps, E125) might catch it.
**Design** (`scripts/e141_now_verify.py`, `scripts/queue_week76.sh`). For the 161 *now* questions (all answered by the
rule), the 4B looks at frames t − 2, t − 1, t with E125's question about the rule's sub-step; if no, the answer is the
9B reader's on `e100c_fine` (its judgement from that read), else the rule's (E102's judgement). No new judging; 9B-
judged. Only the answers the look rejects change. Paired video bootstrap (10,000, seed 0) against E102. Scorer checked
on stubs (all yes: 62.4 %, +0.0). The reader is much weaker (31.4 %), so a swap pays only where the look's no is right.
**Rule (fixed before).** The check helps *now* if checked − rule ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e141_now_verify.md`): not met.** The look said no to 38 of 161; swapping in
the reader there gives 59.6 % against the rule's 62.4 % (−2.8, −6.9 … +1.3; 9B-judged). The look's no is not precise
enough to beat the rule with a reader this much weaker. E142 runs as registered but cannot lead to adoption.

## FU12 — FU4's omission detector on K2 v4's live fine step log (pre-registered 2026-11-23, before running; CPU)

**Why.** FU4 (2026-11-17) found the order / omission path not viable with K2 v3's labels (best: recall 42 % at 33 %
precision); only perfect labels passed. K2 v4's live fine log names the recipe's own sub-steps (E100c) and is much
stronger than those labels. The author asked (2026-11-23) about Fusion; this is the most direct retry.
**Design** (`scripts/fusion/fu12_fine_alerts.py`). The live fine log per dev video; the dataset's task graph for each
recipe (as FU10a; parents = edges into a step). Deletions as FU4's: every segment of a step with a later task-graph
child removed, one per stream; event = the child's first segment. No retiming (the gap stays). Detector: FU4's raw (a
step starts with a parent never seen; 60 s cooldown). Measures as FU4. The gold segments are the oracle.
**Rule (fixed before; FU4's).** The omission path is viable on the fine log if the live stream has recall ≥ 50 % within
60 s at ≤ 1 false alert / 10 min and precision ≥ 70 %.

**Result (2026-11-23, `results/fusion/fu12_fine_alerts.md`): not met.** On the live fine log the detector finds 93 % of
the 83 deletions within 60 s, but raises 2.90 false alerts / 10 min on the unedited streams and only 15 % of its alerts
on edited streams are near the event. The oracle (gold segments) reaches 95 % recall at 0.85 false alerts / 10 min and
52 % precision: even a perfect log alerts on real dev videos, which contain the dataset's own order deviations and
steps done outside the graph's order (not separated here). Recall is no longer the limit (FU4: 42 %); false alerts
are, because the live log mislabels and splits steps. Objective.

## E140 — The live error look over all of the step's segments, not only the first (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** The error look gets 67.0 % over the annotated window (E107) but 57.4 % over the log's first segment (E108); moving
that segment's start did not help (E129). For 50 of the 66 looked-at questions the log splits the step into 2+ segments,
so the first one may be the wrong part.
**Design** (`scripts/e140_error_allsegs.py`, `scripts/queue_week75.sh`, chained after E135). The 6 frames are spread
evenly over the union of all the step's segments (their seconds joined; gaps skipped); one-segment steps keep E108's
frames and answers. Same prompt as E108. Only the frames' times change. Balanced accuracy; paired video bootstrap
(10,000, seed 0) against E108. CPU dry run: 50 questions change (some spans are wide, e.g. 11 segments over 0–950 s).
Scorer checked on stubs (E108's answers: +0.0).
**Rule (fixed before).** All segments help the error look if E140 − E108 ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e140_error_allsegs.md`): not met.** 56.4 % against E108's 57.4 % (−1.1,
−5.2 … +4.4). Spreading the frames over all the step's segments does not help. Objective.

## E139 — K2 v4 with the error look as the vote of three wordings (pre-registered 2026-11-23, before running; CPU)

**Why.** E138 met; does the vote raise K2 v4's understanding over E128 (E108's single wording)?
**Design** (`scripts/e139_v4_vote.py`). As E128, with E138's vote as the error answers. Only those change. Against E128;
paired video bootstrap (10,000, seed 0). Cost: three error looks per question instead of one (E115: 2.5 s each, so
about 7.5 s, inside the 10 s budget; not measured as one run).
**Rule (fixed before).** The vote replaces E108's look in K2 v4 if (E128 with the vote) − E128 on understanding > 0 with
the interval excluding 0.

**Result (2026-11-23, `results/understanding/e139_v4_vote.md`): not met.** 64.6 % against E128's 64.1 % (+0.4, −0.5 … +1.5);
errors 59.6 vs 57.4 %. K2 v4 keeps E108's single look (64.1 %). The vote is the wording-safe option at three times the
looks, for the author to weigh. Objective except *now*.

## E138 — The live error look as the majority of its three wordings (pre-registered 2026-11-23, before running; CPU)

**Why.** The live error look passes under two of three wordings (E108 +7.4, E119 −2.1, E121 +6.4): a single wording is a
gamble. A majority of the three needs three looks instead of one but no chosen wording.
**Design** (`scripts/e138_error_vote.py`). The majority of E108's, E119's and E121's answers per question (first yes / no
word; neither counts as no); the reader where the log lacks the step (as E108). No new calls. Balanced accuracy; paired
video bootstrap (10,000, seed 0) against the reader and E108.
**Rule (fixed before).** The vote is a wording-robust error look if vote − reader ≥ +5 points with the interval excluding
0 (E108's rule).

**Result (2026-11-23, `results/understanding/e138_error_vote.md`): met.** The vote scores 59.6 % balanced against the
reader's 50.0 % (+9.6, +2.9 … +17.6) and E108's 57.4 % (+2.1, −2.7 … +7.4); E119 alone 47.9 %, E121 56.4 %. The vote
answers no wording's question in particular, so E119's failure does not sink it. Objective. Blind check: the existing
`e108_review.html` pairs (same windows; the answers are off the page).

## E137 — *Order* by rule from the live fine log (pre-registered 2026-11-23, before running; CPU)

**Why.** *Order* is the reader's (K2 v4: 79.5 %); *now* and *when* gained most when taken from the fine log by rule
(E102, E106). The same log dates both steps of an order question.
**Design** (`scripts/e137_order_rule.py`). When the live fine log (E100c's) has both steps, the answer is the step whose
first segment starts earlier; otherwise the 9B reader's answer on `e100c_fine`. Only *order* changes. Paired video
bootstrap (10,000, seed 0) against the reader.
**Rule (fixed before).** Order by rule helps if rule − reader ≥ +3 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e137_order_rule.md`): not met.** 77.7 % against the reader's 79.5 % (−1.8,
−6.2 … +2.7); 6 answers differ, the rule right on 2. The reader stays for *order*. Objective.

## E136 — K2 v4 with E133's scan for the *when* questions the log lacks (rule fixed in the script before running, 2026-11-23; CPU)

**Why.** E133 raises *when* where the log lacks the step; does it raise K2 v4's understanding?
**Design** (`scripts/e136_v4_scan.py`). As E128 (v4 + error look + onset look), with E133's scan answers for the 33
questions. Only those answers change. Against E128; paired video bootstrap (10,000, seed 0). (The rule was written in the
script before it ran; this entry was written after, in the same hour.)
**Rule (fixed before).** The scan adds to K2 v4 if (+ scan) − E128 on understanding > 0 with the interval excluding 0. It
enters K2 v4 only if at least two of three wordings (E133, E134, E135) meet E133's rule, and only once its cost is
settled (below).

**Result (2026-11-23, `results/understanding/e136_v4_scan.md`): met.** 64.9 % against E128's 64.1 % (+0.7, +0.2 … +1.3);
*when* 37.8 %. Not yet adopted: E134 / E135 are running, and the scan is expensive. E133 spent ~59 looks per question
(1,940 for 33; ~1.4 s each, E115), about 80 s, far above E115's 10 s budget for one answer. Live, it would have to run
as the video arrives (one look per step not yet in the log, every 15 s), which is not measured. Objective except *now*.

## E135 — E133's scan under a third wording (pre-registered 2026-11-23, before running; GPU VLM)

**Design** (`E133_PROMPT=3`, `scripts/queue_week74.sh`, chained after E134). As E133 with E127's wording. Only the
wording changes. **Rule (fixed before).** As E133.

**Result (2026-11-23, `results/understanding/e133_when_scan_p3.md`): not met.** 4 of 33 against the reader's 1 (+2.7,
+0.0 … +7.2), as E134. One wording of three meets E133's rule, so the scan does not enter K2 v4 (E136's 64.9 % is not
adopted); K2 v4 stays at E128's 64.1 %. Objective.

## E134 — E133's scan under a second wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** Lesson of E119: test a second wording before adopting a look.
**Design** (`E133_PROMPT=2` in `scripts/e133_when_scan.py`, `scripts/queue_week73.sh`; own files `…_p2`). As E133 with
E126's wording. Only the wording changes. Scorer checked on stubs (no yes: 1 / 33, +0.0).
**Rule (fixed before).** As E133: scan − reader ≥ +2 points of all 111 with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e133_when_scan_p2.md`): not met.** 4 of 33 against the reader's 1 (+2.7 of
all 111, +0.0 … +7.2): the estimate passes +2 but the interval reaches 0. E135 decides (two of three). Objective.

## E133 — *When* where the live log lacks the step: a 4B scan of the video (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** For 33 of 111 *when* questions the live log never shows the asked step, and K2 v4 falls back to the reader,
which is within 10 s for 1 of them. E125's yes / no look recognises steps; a scan could find them.
**Design** (`scripts/e133_when_scan.py`, `scripts/queue_week72.sh`, chained after E132). For those 33, the 4B looks at
3 s windows every 15 s over the whole video (3 frames, E125's question). The answer is the start of the yes window
nearest the reader's time (the reader's time if none is yes; the earliest yes if the reader gave none). Only these
questions change. Within 10 s, in points of all 111; paired bootstrap over the scanned questions' videos (10,000,
seed 0). CPU dry run: 1,940 looks (~45 min). Scorer checked on stubs (no yes: 1 / 33, +0.0).
**Rule (fixed before).** The scan improves *when* if scan − reader ≥ +2 points of all 111 with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e133_when_scan.md`): met.** The 4B said yes to 16 % of windows; 5 of the 33
are within 10 s against the reader's 1 (+3.6 points of all 111, +0.9 … +6.3). Small numbers: four questions. Replies
clean (1,921 of 1,940 begin with yes / no; the rest count as no). Objective. Blind page `e133_review.html` (7 clips).

## E132 — The onset look reaching back 24 s, not 12 (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** In E125, 14 of 78 looks said yes to all four windows, so the 12 s reach may be what stops them.
**Design** (`E125_BACK=24` in `scripts/e125_onset_look.py`, `scripts/queue_week71.sh`; outputs `…_b24`). As E125 with 8
windows back (to s − 24) instead of 4; only the reach changes. Paired against E125's answers. Scorer checked on stubs
(E125's answers then no: +0.0).
**Rule (fixed before).** A longer reach helps if E132 − E125 ≥ +3 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e125_onset_look_b24.md`): not met.** Reaching back 24 s gives 30.6 % (+2.7
against the first segment) against E125's 34.2 % (−3.6, −8.0 … +0.0): the longer runs of yes overshoot. E125's 12 s
stays. Objective.

## E131 — E129 under E121's wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** Lesson of E119: a yes / no look's gain is tested under a second wording before it is adopted.
**Design** (`scripts/e131_error_onset_p3.py`, `scripts/queue_week70.sh`, chained after E130). E129's moved windows
(its onsets, reused) with E121's wording of the error look; compared with E121 (the same wording over the log's
segment). Only the window's start changes. Scorer checked on stubs (E121's answers, no moves: +0.0). Runs whatever E129
shows; it counts toward adoption only if E129 meets its rule.
**Rule (fixed before).** The moved window helps under a second wording if E131 − E121 ≥ +4 points with the interval
excluding 0. The moved window enters K2 v4 only if E129 and E131 both meet their rules.

**Result (2026-11-23, `results/understanding/e131_error_onset_p3.md`): not met.** 57.4 % against E121's 56.4 % (+1.1,
−4.0 … +7.1). With E129 not met, the moved window does not enter K2 v4. Objective.

## E130 — Is the live log's lag what the onset look corrects? The look on the centred (offline) log (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E125's explanation (the trailing 9 s average makes live segments start late) is mine and untested. The same
three heads decoded with a centred 9 s average (the offline log, no lag) should leave the look little to correct.
**Design** (`E125_LOG=centred` in `scripts/e125_onset_look.py`, `scripts/queue_week69.sh`, chained after E129; own files
`…_c`). As E125 (wording 1) with the centred log in place of the live one; only the decoding changes. CPU dry run: 78
questions, at most 296 looks; scorer checked on stubs (all no: 33.3 %, the centred log's first segments).
**Rule (fixed before).** The lag accounts for E125's gain if the look's gain on the centred log is below +3.2 points (half of
E125's +6.3). Not met means the look also corrects something other than the lag (e.g. heads that recognise a step late).

**Result (2026-11-23, `results/understanding/e125_onset_look_c.md`): not met.** On the centred log the look moves 28 of 78
onsets and gains +3.6 (−0.9 … +8.2): 36.9 % against the centred log's own 33.3 %. The gain is smaller than on the live
log (+6.3) but above half of it, so the live log's lag does not account for all of E125's gain; part of it corrects
something else (perhaps heads that recognise a step late; not tested). Objective.

## E129 — The live error look over the log's segment, its start moved back by the onset look (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E125: the live log's first segments start late (the look moves them back; the trailing 9 s average is my
guess at why, see E130); E108's error look uses the same first segment, so its frames may miss the step's beginning.
**Design** (`scripts/e129_error_onset.py`, `scripts/queue_week68.sh`, chained after E127). For each (video, step) of the
error questions with a log window (s, e) (28), s is moved back by E125's look (wording 1), then E108's error look (same
prompt, 6 frames over the new window). Only the window's start changes; where the log lacks the step, the reader (as
E108). Balanced accuracy; paired video bootstrap (10,000, seed 0) against E108. CPU dry run: 94 questions, at most 101
onset looks. Scorer checked on stubs (E108's answers, no moves: +0.0).
**Rule (fixed before).** The moved window helps the error look if E129 − E108 ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e129_error_onset.md`): not met.** 14 of 28 windows moved back (median 2 s);
balanced accuracy 55.3 % against E108's 57.4 % (−2.1, −6.7 … +0.0). The error look gains nothing from the earlier start.
Objective.

## E128 — K2 v4 with E125's onset look for *when* (rule fixed in the script before running, 2026-11-23; CPU)

**Why.** E125 raises *when*; does it raise K2 v4's understanding?
**Design** (`scripts/e128_v4_onset.py`). As E110 (v4 + the error look), with the *when* time of the 78 questions whose log
has the step replaced by E125's onset. Only those answers change. Against E110; paired video bootstrap (10,000, seed 0).
(The rule was written in the script's docstring and result line before it ran; this entry was written after the run,
in the same hour.)
**Rule (fixed before).** The onset look adds to K2 v4 if (+ onset look) − E110 on understanding > 0 with the interval
excluding 0. It enters K2 v4 only if at least two of the three wordings (E125, E126, E127) meet E125's rule.

**Result (2026-11-23, `results/understanding/e128_v4_onset.md`): met.** Understanding 64.1 % against E110's 62.9 % (+1.3,
+0.6 … +2.0); objective without presence +2.1 (+0.9 … +3.3); against K2 v3 live +21.8 (+17.1 … +25.7). Only *when*
changes (34.2 vs 27.9 %). E126 met as well, so two of three wordings already pass: K2 v4's candidate is 64.1 %
(9B reader; *now* 9B-judged, the rest objective), pending the author's blind check (`e125_review.html`).

## E127 — The onset look under a third wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** As E121 for the error look: two of three wordings decide whether a look enters K2 v4 (lesson of E119).
**Design** (`E125_PROMPT=3`, `scripts/queue_week67.sh`, after E126). As E125 with this wording, fixed now: "A cooking
video, filmed from the cook's eyes: 3 of its frames are attached, in order. Has the step "<step>" begun in these
frames? Answer only yes or no." Only the wording changes. Scorer checked on stubs (all no: 27.9 %).
**Rule (fixed before).** As E125: look − first ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e125_onset_look_p3.md`): met.** 34.2 % within 10 s against 27.9 % (+6.3,
+2.8 … +9.8); 50 onsets moved. All three wordings pass, so the onset look enters the K2 v4 candidate (E128: 64.1 %).
Objective.

## E126 — The onset look under a second wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E119: a small VLM's yes / no gain can be one prompt's. Test a second wording before adopting E125's look.
**Design** (`E125_PROMPT=2` in `scripts/e125_onset_look.py`, `scripts/queue_week66.sh`; own files `…_p2`). As E125 with
this wording, fixed now: "Three frames from a first-person cooking video follow, oldest first. Is the person already
working on "<step>" in them? Reply with yes or no only." Only the wording changes. Scorer checked on stubs (all no:
27.9 %).
**Rule (fixed before).** As E125: look − first ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e125_onset_look_p2.md`): met.** 33.3 % within 10 s against 27.9 % (+5.4,
+2.7 … +8.9). Objective. (The result file's table row keeps E125's label; the title and rule say E126.)

## E125 — *When*: move the step's onset back with a look before the log's first segment (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** The live fine log is decoded from a trailing 9 s average (E100c), so a step's first segment can start late.
K2 v4 dates a step by that start (27.9 % within 10 s). E114's note saw that a fixed 4 s shift would help; that was
chosen after looking, so it is reported, not tested. A look backwards needs no fitted shift.
**Design** (`scripts/e125_onset_look.py`, `scripts/queue_week65.sh`, chained after E124). For the 78 of 111 *when*
questions whose log has the asked step, with s the first segment's start, the 4B (observer's model, thinking off) looks
backwards in 3 s windows, [s − 3, s), [s − 6, s − 3), … down to s − 12 (3 frames at 1 fps, 448 px), with E114's
question: "Do these frames show the person doing this step: "<step>"? Answer yes or no." The answer is the start of the
earliest window in the unbroken run of yes answers ending at s; if the first window is no, s. All other questions as v4.
Only the onset changes. Within 10 s; paired video bootstrap (10,000, seed 0) against v4's *when*. CPU dry run: 78
questions, at most 304 looks. Scorer checked on stubs (all no: 27.9 %, +0.0, as v4).
**Rule (fixed before).** The look improves *when* if look − first is ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e125_onset_look.md`): met.** 34.2 % within 10 s against v4's 27.9 % (+6.3,
+2.8 … +9.8); 47 of 78 onsets moved. The replies were clean yes / no (160 of 169 a bare word; the rest start with one).
The fixed 4 s shift, not tested, gives 33.3 %. Objective. Blind page `results/understanding/e125_review.html` (34 clips).

## E124 — E102's *now* gain under reworded judge instructions (pre-registered 2026-11-23, before running; GPU judge)

**Why.** K2 v4's largest gain is *now* by rule (E102: +31.1), and *now* is model-judged with one wording of the judge's
instructions. E102b changed the judge model (the 4B); this changes only the wording.
**Design** (`scripts/e124_judge_wording.py`, `scripts/queue_week64.sh`, chained after E123). As E102b with the 9B judge
and `JUDGE_PARA` (the scale's three levels and the task sentence reworded, fixed now; the ITEMS block and the reply
template verbatim). The rule's answers and the 9B reader's on `e100c_fine` re-judged per video. Paired video bootstrap
(10,000, seed 0). Scorer checked on stubs (E102's own judgements: +31.1 [+22.3, +40.7], as E102).
**Rule (fixed before).** As E102b: the gain survives the reworded judge if rule − reader ≥ +4 points with the interval
excluding 0.

**Result (2026-11-23, `results/understanding/e124_judge_wording.md`): met.** Under the reworded judge, *now* by rule scores
65.8 % and the reader 32.9 % (+32.9, +23.5 … +41.4), against E102's +31.1 under the original. The gain does not rest on
the judge's wording. Model-judged (the 9B).

## E123 — K2 v4's 9B reader under reworded instructions (pre-registered 2026-11-23, before running; GPU reader)

**Why.** K2 v4's headline numbers (E106, E110) use the 9B reader; E122 checks only the 4B.
**Design** (`scripts/e123_reader_wording.py`, `scripts/queue_week63.sh`). As E122 with the 9B reader (K2_PARA=1 on
`e100c_fine`, own caches); K2 v4 as E110 with the reworded reader against the original. Scorer checked on stubs
(reproduces E110's 62.9 %; +0.0). Chained after E122.
**Rule (fixed before).** As E122: the interval of reworded − original on understanding lies within ±3 points.

**Result (2026-11-23, `results/understanding/e123_reader_wording.md`): met.** With the 9B reader reworded, K2 v4 scores
64.5 % against 62.9 % (+1.6, +0.6 … +2.5), inside ±3; the change is mostly *order* (86.6 vs 79.5 %), the opposite
direction to the 4B's (E122). The reader alone moves +1.0 (−0.4 … +2.3). Objective except *now* (by rule, unchanged).

## E122 — K2 v4's reader under reworded instructions (pre-registered 2026-11-23, before running; GPU reader)

**Why.** E119: the error look's gain vanished under a paraphrase. The reader's numbers (E105, E116) rest on one wording
of its instructions too.
**Design** (`K2_PARA=1` in `src/k2_bench/understanding.py`, `READER_PARA`; `scripts/e122_reader_wording.py`,
`scripts/queue_week62.sh`). The 4B reader reads `e100c_fine` as E105 (one question per call, then `when` never-unknown)
with the instructions' first two paragraphs reworded (fixed now; the never-unknown hook sentence, the LOG / QUESTIONS
layout and the reply template verbatim; own cache files, suffix `q`). Only the wording changes. K2 v4 on one model
(E116) with the reworded reader against the original; the reader alone reported. Paired video bootstrap (10,000,
seed 0). Scorer checked on stubs (original in both slots: +0.0). The flag is off by default; nothing else changes.
Chained after E121.
**Rule (fixed before).** K2 v4 is robust to the reader's wording if the interval of reworded − original on understanding
lies within ±3 points.

**Result (2026-11-23, `results/understanding/e122_reader_wording.md`): met.** With the reworded instructions, K2 v4 on
one 4B model scores 61.6 % against 62.7 % (−1.1, −2.3 … +0.0), inside ±3. The loss is mostly *order* (73.2 vs 77.7 %);
*when*, presence and *now* are unchanged, and the reader alone moves +0.5 (−1.2 … +2.2). Objective except *now*
(9B-judged, by rule in K2 v4, so unchanged here).

## E121 — The live error look under a third wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E108 (+7.4) and E119 (−2.1) disagree; a third wording shows whether either is the outlier.
**Design** (`E107_PROMPT=3` with `E107_ARM=log`, `scripts/queue_week61.sh`, after E120). As E108 with this wording,
fixed now: "A question about a cooking video; 6 of its frames are attached, in order. While the person was doing
"<step>", did this happen: "<description>"? Answer only yes or no." Only the wording changes.
**Rule (fixed before).** As E119: E121 − reader ≥ +5 points with the interval excluding 0. The live error look stays in
K2 v4 only if E121 meets it (two of three wordings).

**Result (2026-11-23, `results/understanding/e107_error_look_log_p3.md`): met.** Under a third wording the live error look
scores 56.4 % (+6.4 against the reader, +1.3 … +12.0; −1.1 against E108, −5.4 … +4.2). Two of three wordings meet E108's
rule, so by this experiment's rule the live error look stays in K2 v4: E110's 62.9 % stands, with the caveat that one
wording (E119) loses the gain. Objective. (The result file's rule line first said "E119 − reader"; a label bug,
corrected to E121.)

## E120 — The annotated-window error look under E119's wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E119 shows E108's live gain does not survive a paraphrase. If E107's (annotated window, +17.0) does, the
errors are visible and the live look is what is fragile; if not, E107 too was the wording.
**Design** (`E107_PROMPT=2`, look arm, `scripts/queue_week61.sh`). As E107 (stated window, 6 frames) with E119's
paraphrase; only the wording changes. E107 − E120 reported. Scorer checked on stub answers (E107's own: +0.0).
**Rule (fixed before).** The errors stay visible under another wording if E120's balanced accuracy − 50 % is ≥ +5 points
with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_p2.md`): met.** Under E119's paraphrase the look at the
annotated window scores 67.0 % again (+17.0, +9.1 … +25.0; E107 − E120 +0.0, −7.4 … +9.6). The errors are visible to the
4B whatever the wording; what is fragile is the look at the live log's window. Objective.

## E119 — The error look under another wording (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** K2 v4 adopted E108's error look (E110). A 4B's yes / no can depend on the prompt's wording; the gain should
survive a paraphrase before it is relied on.
**Design** (`E107_PROMPT=2` with `E107_ARM=log`, `scripts/queue_week60.sh`). As E108 (same windows, frames, fallback),
with a paraphrased prompt fixed now: "Look at these 6 frames from a first-person cooking video, in time order. The
step being done is "<step>". Is this visible in them: "<description>"? Reply yes or no." Only the wording changes.
Paired video bootstrap (10,000, seed 0) against the reader; E119 − E108 reported. CPU dry run: prompts as intended;
E108's prompt unchanged. Chained after E118.
**Rule (fixed before).** The error look holds under another wording if E119 − reader is ≥ +5 points with the interval
excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_log_p2.md`): not met.** Under the paraphrase the live error
look scores 47.9 % balanced (−2.1 against the reader, −8.2 … +3.6; −9.6 against E108, −19.5 … +0.0). E108's gain does
not survive another wording. **Consequence:** E110's addition of the error look to K2 v4 is suspended; the K2 v4
candidate is E106's (61.4 %) unless E121 (a third wording) meets E108's rule. E120 asks the same of E107. Objective.
(Update: E121 met, so the suspension is lifted; see E121.)

## E118 — Unprompted error detection: a look at each finished step (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** The thesis is proactive assistance: the assistant should flag a mistake without being asked. E107 / E108
answer a question that names the error; here the look gets only the step.
**Design** (`scripts/e118_detect.py`, `scripts/queue_week59.sh`). Every segment of the live fine log (E100c's; 14 dev
videos; ≥ 5 s, not "other"): 413, of which 63 overlap in time an annotated visual error of that step (the benchmark's
VISUAL_ERRORS). The 4B (thinking off) sees 6 frames evenly spaced over the segment and is asked whether the person
made a mistake in that step (with examples of the error kinds); yes / no. Balanced accuracy (chance 50 %), precision,
recall; paired video bootstrap (10,000, seed 0). CPU dry run: 413 items; the scorer run on random stub answers gives
−5.0 (chance), so it works end to end (lesson from E113).
**Rule (fixed before).** A look at each finished step detects errors if balanced accuracy − 50 % is ≥ +5 points with the
interval excluding 0.

**Result (2026-11-23, `results/understanding/e118_detect.md`): not met.** 413 finished steps, 63 with an annotated error:
balanced accuracy 48.5 % (−1.5, −9.4 … +10.6); the 4B said yes to 55 %, precision 14.5 % (33 / 227), recall 52.4 %.
Asked only whether the step went wrong, the 4B cannot tell; unprompted error detection is not in reach of this
look. Objective.

## E117 — E113 replicated with another reference video (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E113's reference raised the error look by +6.4 with an interval including 0; the reference video was the
first eligible one by id. A second reference sample tests whether the gain is the idea or that sample.
**Design** (`E107_REFN=1` with `E107_ARM=ref`, `scripts/queue_week58.sh`). As E113, with the second eligible reference
video for each step (the first if there is only one); only the reference sample changes. Paired bootstrap of E117 −
E108. Chained after E115.
**Rule (fixed before).** As E113: a reference helps if E117 − E108 is ≥ +5 points with the interval excluding 0. The
reference is adopted only if both E113's and E117's estimates are ≥ +5 and E117's interval excludes 0.

**Result (2026-11-23, `results/understanding/e107_error_look_ref2.md`): not met.** With the second reference video the
error look again scores +6.4 over E108 (−2.8 … +16.7). Both samples give the same estimate and neither interval
excludes 0, so by the rule the reference is not adopted; it stays a candidate that 14 dev videos cannot settle.
Objective.

## E116 — K2 v4 on one model: the 4B also reads (pre-registered 2026-11-23, before running; CPU)

**Why.** E105: the 4B reads the live fine memory as well as the 9B on the objective parts. If K2 v4 (E110) holds with
the 4B as reader, the prototype needs one model on the 16 GB Mac (P6).
**Design** (`scripts/e116_one_model.py`). E110's K2 v4 against the same with the 4B reader's answers (E105's caches on
`e100c_fine`) for order, presence, the *when* fallback and the *error* fallback; *now* by rule keeps its 9B
judgements (the judge is the evaluation). Only the reader changes. Understanding and the objective parts without
presence; paired video bootstrap (10,000, seed 0).
**Rule (fixed before).** K2 v4 can run on one model if the interval's lower end of 4B − 9B on understanding is above −3
points (a non-inferiority margin, fixed now).

**Result (2026-11-23, `results/understanding/e116_one_model.md`): met.** One model (4B): understanding 62.7 % against
62.9 % with the 9B reader (−0.2, −2.1 … +1.6); objective without presence −0.3 (−3.5 … +2.4); order 77.7 vs 79.5 %,
*when* 28.8 vs 27.9 %. K2 v4 can run on the observer's 4B alone, with the same score within the margin. *Now* stays
9B-judged. No blind page (no gain is claimed; only the reader changes).

## E115 — Latency of K2 v4's looks on the 16 GB Mac (pre-registered 2026-11-23, before running; GPU)

**Why.** K2 v4 adds VLM looks at question time (the error look, E108; the *when* look, E114 if met). A look has to be
fast enough to answer a question while cooking.
**Design** (`scripts/e115_latency.py`, `scripts/queue_week57.sh`). The 4B answers 20 error looks (E108's prompts, 6
frames of the live log's segment) and 20 *when* looks (E114's prompt, 3 frames), one at a time; the first of each
kind is dropped as a warm-up; frame decoding excluded (the live loop keeps frames). Median and 90th percentile wall
time per call; mlx peak memory (the 4B only). Chained after E114.
**Rule (fixed before).** The error look fits answering a question if its median is ≤ 10 s.

**Result (2026-11-23, `results/understanding/e115_latency.md`): met.** Median wall time per call: error look (6 frames)
2.5 s, *when* look (3 frames) 1.4 s (90th percentiles the same); mlx peak memory 3.8 GB with the 4B only. Both looks fit
answering a question while cooking, and one 4B model (E116) leaves most of the 16 GB free. Objective.

## E114 — *When*: choose among the fine log's segments of the step with a look (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** K2 v4 dates a step by the first segment of it in the live fine log (E106: 27.9 % within 10 s). For 49 of the
111 *when* questions the log has two or more segments of the asked step; the first is within 10 s for 17 of them and
some segment for 32 (CPU check of the ceiling: up to +15 questions). A yes / no look, which the 4B answers well (E107),
might pick the right one.
**Design** (`scripts/e114_when_look.py`, `scripts/queue_week56.sh`). For those 49, the 4B (observer's model, thinking off)
looks at each of the first 4 segments by time: 3 frames evenly spaced over it (448 px), "Do these frames show the
person doing this step: "<step>"? Answer yes or no." The answer is the start of the earliest segment answered yes;
if none, the first segment. All other questions as v4 (first segment, else the 9B reader's never-unknown answer on
`e100c_fine`). Only the choice among segments changes. Within 10 s; paired video bootstrap (10,000, seed 0) against v4's
*when*. CPU dry run: 49 questions, 149 looks. Chained after E113.
(Seen in the same CPU check, not tested: shifting the first segment's start back 4 s, for the trailing average's lag,
would put 36 instead of 30 of the 78 within 10 s; exploratory, chosen after looking, so not a result.)
**Rule (fixed before).** The look improves *when* if look − first is ≥ +4 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e114_when_look.md`): not met.** Within 10 s: 33.3 % against v4's 27.9 %
(+5.4, +0.0 … +10.9); 12 questions changed. The estimate passes +4 but the interval's lower end is 0, so the rule's
"excluding 0" fails. The baseline reproduces E106's 27.9 %. Objective.

## E113 — The error look with a reference of the step done correctly (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E108's look judges an error from the video alone. Mistake detection often compares with a correct execution
(procedural mistake detection on CaptainCook4D and EgoPER compares each step with how it is normally done); a reference
might help the 4B see what differs.
**Design** (`E107_ARM=ref` in `scripts/e107_error_look.py`, `scripts/queue_week55.sh`). As E108 (the 4B; the same 6
frames of the live log's first segment of the asked step; the same fallback), plus 3 reference frames first: the same
step in another dev video of the same recipe with no annotated error in that step (its annotated segment; the first
such video by id; 3 of 6 evenly spaced frames); the prompt says the first 3 are a correct reference and asks about the
last 6. Only the reference is added. Paired video bootstrap (10,000, seed 0) of E113 − E108. CPU dry run: every one of
the 66 looks has a reference; prompts as intended; E108's prompt unchanged. GPU smoke test: the run itself.
**Rule (fixed before).** A reference helps if E113 − E108 is ≥ +5 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_ref.md`): not met.** Balanced 63.8 % against E108's 57.4 %
(+6.4, −1.6 … +16.4); against chance +13.8 (+5.9 … +22.1). The VLM said yes to 52 % (E108: 30 %). The point estimate
passes +5 but the interval includes 0, so the reference is not adopted. Objective. (The first run's scoring step
failed on a missing title for the new arm after all answers were saved; fixed and re-scored from the saved answers,
no new calls. The GPU sat idle 03:52–04:43 because of it.)

## E112 — *Now* by looking: the VLM picks the sub-step from the recipe's list (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** Looking beats the memory for errors (E107, E108). *Now* by rule from the fine log names the exact sub-step 57.8 %
of the time (E102); a look at the last seconds might name it more often.
**Design** (`scripts/e112_now_look.py`, `scripts/queue_week54.sh`). The 161 dev *now* questions. The 4B (observer's model,
thinking off) sees 4 frames at t − 3 … t (1 fps grid, 448 px), in time order, and the recipe's numbered sub-step list
(E104's `steps()`: 23 or 15, every gold is in it) plus "none of these"; it answers the number (8 tokens; first number).
Objective: the answer is exactly the gold sub-step, against E102's rule answers; paired video bootstrap (10,000, seed
0). Judged *now* is not used (no judge). CPU dry run: 161 questions, 4 frames each, prompt as intended. Chained after
E109b.
**Rule (fixed before).** Looking beats the log for *now* if look − rule on the exact share is ≥ +4 points with the
interval excluding 0.

**Result (2026-11-23, `results/understanding/e112_now_look.md`): not met.** The 4B names the exact sub-step for 12.4 %
of *now* times against the fine log's 57.8 % (−45.3, −53.5 … −37.1); it chose "none of these" for 64 %. Picking from a
list of 15–23 sub-steps with 4 frames is far weaker than the trained heads' log. Objective.

## E109b — The 9B as the error-looking VLM, with room to answer (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E109 cut 30 of the 9B's 66 replies before a yes / no (16 tokens).
**Design** (`E107_TOK=64` with E109's settings, `scripts/queue_week53.sh`). As E109, with a 64-token reply; the answer is
the first whole word yes / no in the reply (the raw reply kept). Only the reply length and this reading change; the
4B's E108 answers already start with yes / no. Paired video bootstrap of E109b − E108. Chained after E111.
**Rule (fixed before).** The 9B looks better than the 4B if E109b − E108 is ≥ +5 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_log_9b_t64.md`): not met.** Balanced 42.6 % again (−14.9,
−24.0 … −3.7 against E108). With 64 tokens the 9B still describes the frames frame by frame for 28 of its 66 looks
and never says yes or no; with images it does not follow this answer format. The line is closed: the 4B is the
error looker. Objective.

## E111 — More frames for the error look (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E108 spreads 6 frames over the log's segment, which can run for minutes; an error may fall between frames.
**Design** (`E107_K=12` with `E107_ARM=log`, `scripts/queue_week52.sh`). As E108 (the 4B, same windows, prompts and
fallback); only the number of frames changes, 6 → 12. Paired video bootstrap (10,000, seed 0) of E111 − E108. CPU dry
run: 12 frames per window. Chained after E109.
**Rule (fixed before).** More frames help if E111 − E108 is ≥ +5 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_log_k12.md`): not met.** 12 frames: balanced 55.3 % against
E108's 57.4 % with 6 (−2.1, −7.3 … +2.8). More frames of the same window do not help. Objective.

## E110 — K2 v4 candidate plus the error check by looking (pre-registered 2026-11-23, before running; CPU)

**Why.** E108 met; its answers can replace the reader's *error* answers in K2 v4 (E106).
**Design** (`scripts/e110_v4_error.py`). As E106's v4, but the *error* answers are E108's (the 4B on the live log's
segment; the reader's answer where the log lacks the step); only they change. Against v4 (primary) and K2 v3 live;
understanding and the objective parts without presence; paired video bootstrap (10,000, seed 0).
**Rule (fixed before).** Add the error check to K2 v4 if (v4 + error look) − v4 on understanding is > 0 with the interval
excluding 0.

**Result (2026-11-23, `results/understanding/e110_v4_error.md`): met.** Understanding 62.9 % against v4's 61.4 % (+1.5,
+0.6 … +2.4); objective without presence +2.5 (+0.9 … +4.0); error 57.4 vs 50.0 %. Against K2 v3 live: understanding
+20.6 (+15.5 … +24.6), objective without presence +10.9 (+5.5 … +16.0). The K2 v4 candidate now answers *now* and
*when* by rule from the fine log, *error* by a 4B look at the log's segment, and order and presence by the reader.
Blind pages for its parts: `e100c_review`, `e102_review`, `e108_review`.

## E109 — The 9B as the error-looking VLM (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E108 met (+7.4 over the reader) with the observer's 4B; the 9B already sits in memory as the reader (E105:
either reader works), so it could look instead if it sees errors better.
**Design** (`E107_VLM=mlx-community/Qwen3.5-9B-MLX-4bit` with `E107_ARM=log`, `scripts/queue_week51.sh`). As E108 (same
windows from the live fine log, same prompts, same fallback); only the VLM changes (the 9B, mlx-vlm, thinking off).
Paired video bootstrap (10,000, seed 0) of E109 − E108. CPU dry run: same windows and prompts as E108. GPU smoke test:
the run itself (a load failure ends it at once).
**Rule (fixed before).** The 9B looks better than the 4B if E109 − E108 is ≥ +5 points with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e107_error_look_log_9b.md`): not met, and not a test of the 9B's eyes.**
Balanced 42.6 % against E108's 57.4 % (−14.9, −24.0 … −3.7). The 9B starts its reply with an explanation ("Based on the
frames, …"): 30 of its 66 looks were cut by the 16-token cap before any yes / no and scored as wrong (as the benchmark
scores unknown). The result measures the reply format; E109b repeats it with a longer reply. (The table's row label
said "4B" for the 9B; fixed in the script for later runs.)

## E108 — Errors looked at where the live fine log puts the step (pre-registered 2026-11-23, before running; GPU VLM)

**Why.** E107 shows the VLM the annotated window, which a live system does not have. The live fine log (E100c) finds
the asked step for 66 of the 94 error questions.
**Design** (`E107_ARM=log` in `scripts/e107_error_look.py`, `scripts/queue_week50.sh`). As E107, but the 6 frames are
evenly spaced over the first segment of the asked step in E100c's log (as *when* by rule), and the stated window is
removed from the question; if the log lacks the step, the 9B reader's answer on `e100c_fine`. Against that reader;
paired video bootstrap (10,000, seed 0); E107 − E108 reported. CPU dry run: 28 windows, prompts as intended (a first
draft spanned first start to last end, 0–951 s for a recurring step; changed to the first segment before any run).
**Rule (fixed before).** The live log's windows let the VLM answer errors if E108 − reader is ≥ +5 points with the
interval excluding 0. If met, it is a candidate error check for K2 v4, under its own rule.

**Result (2026-11-23, `results/understanding/e107_error_look_log.md`): met.** 94 questions; the log had the step for
66 (28 fell back to the reader). Balanced accuracy 57.4 % against the reader's 50.0 % (+7.4, +2.8 … +12.0); E107 (the
annotated window) − E108 +9.6 (+1.7 … +19.0). By tag: measurement 63.6 %, technique 59.1 %, preparation 57.1 %. Objective.
The live log's windows keep most of the errors' signal; the rest is lost to steps the log misses or misplaces.
Candidate error check for K2 v4 (one VLM call per question over the log's segment). Blind page
`results/understanding/e108_review.html` (21 pairs over the log's windows; the VLM's answers in the clips file).

## E107b — Text-only control for E107 (pre-registered 2026-11-23, before running; GPU)

**Why.** The *no* descriptions come from other videos and may not fit the step (e.g. a measurement in the wrong unit),
so E107's 67 % might come from the text, not the frames.
**Design** (`E107_ARM=text`, `scripts/queue_week50.sh`). The same 94 questions to the same 4B, no frames, asked "From the
description alone: … did this happen"; only the frames are removed (and the wording that refers to them). Paired video
bootstrap (10,000, seed 0) of E107 − text-only. CPU dry run: prompts as intended. Runs first in queue 50, then E108.
**Rule (fixed before).** E107's score comes from the frames if E107 − text-only is ≥ +5 points with the interval excluding
0. If not met, E107's result is recorded as the text's, not the frames'.

**Result (2026-11-23, `results/understanding/e107_error_look_text.md`): met.** With no frames the 4B answers no to
97 % and scores 51.1 % balanced (+1.1, −2.6 … +5.0 over chance); E107 − text-only +16.0 (+11.9 … +20.4). The text alone
does not tell the errors apart; E107's score comes from the frames. Caveat: without frames the model nearly always
says no, so this control shows the text gives no usable cue to this model, not that no text cue exists. Objective.

## E107 — Are the annotated errors visible to the local VLM at all? (pre-registered 2026-11-22, before running; GPU VLM)

**Why.** *Error* questions sit at chance in every memory (P1; E106: 50.0 %). If the observer's VLM cannot tell an
annotated error from another video's error of the same category even when shown the right moment, no memory or
reader fix will help, and P1's error half is bound by the model.
**Design** (`scripts/e107_error_look.py`, `scripts/queue_week49.sh`). The 94 dev *error* questions (47 yes: the video's
annotated error; 47 no: another video's error of the same category, over the same step window). The 4B VLM (Qwen3.5 4B
MLX, the observer's model, thinking off) sees 6 frames evenly spaced over the question's own stated window (1 fps grid,
448 px wide), in time order, with the question asked of the frames instead of the record; greedy, one call per
question. No memory. Balanced accuracy (chance 50 %), paired video bootstrap (10,000, seed 0); reported beside the 9B
reader on `e100c_fine` and per error tag. CPU dry run: 41 windows, 6 frames each, prompts as intended. No GPU smoke test
(busy). Chained after E105.
**Rule (fixed before).** The errors are visible to the local VLM if its balanced accuracy − 50 % is ≥ +5 points with the
interval excluding 0. If not met, P1's error half is marked bound (model).

**Result (2026-11-23, `results/understanding/e107_error_look.md`): met.** 94 questions: balanced accuracy 67.0 %
(chance 50 %; +17.0, +11.3 … +23.9); the 9B reader on `e100c_fine` 50.0 %. The VLM answered yes to 35 %. By tag:
preparation 71.4 % (42), technique 72.7 % (22), measurement 63.6 % (22), temperature 2 / 4, timing 1 / 4. Objective.
Two caveats, both pre-registered next: the *no* descriptions may not fit the step (E107b, text only), and the window
is the annotation's (E108, the live log's window). Blind page `results/understanding/e107_review.html` (26 pairs:
which description does the clip show?; the VLM's answers are in the clips file, not on the page).

## E106 — K2 v4 candidate: *now* and *when* by rule from the fine log, the rest by the reader (pre-registered 2026-11-22, before running; CPU)

**Why.** E100c (fine log in the live memory), E102 / E102b (*now* by rule) and E104's companion (*when* by rule from the
trained log: 29.7 vs 15.3 %) each help one part. Their combination is the candidate answering for K2 v4; it needs one
score with an interval before it replaces K2 v3's.
**Design** (`scripts/e106_v4.py`). No new reads or judgements. On the 14 dev videos and the live memory `e100c_fine`:
*now* = E102's rule answer with its 9B judgement; *when* = the first fine segment of the asked step (E100c's log), else
the 9B reader's never-unknown answer; order, presence, error = the 9B reader (one question per call). Only the answering
of *now* and *when* changes. Against the reader alone on `e100c_fine` (primary) and on `e93_live` (K2 v3 live);
understanding (as every K2 score) and the objective parts without presence; paired video bootstrap (10,000, seed 0).
*Now* stays model-judged; presence keeps E100c's caveat (decoys are other recipes' steps).
**Rule (fixed before).** Adopt v4's answering as K2 v4 if v4 − reader on `e100c_fine` on understanding is > 0 with the
interval excluding 0. K2 v4 also needs the author's blind checks (e100c_review, e102_review) before it is called the
prototype.

**Result (2026-11-22, `results/understanding/e106_v4.md`): met.** 618 questions, 14 dev videos:

| Answers | understanding | *now* (judged) | when ±10 s | order | presence | error |
|---|---|---|---|---|---|---|
| v4 (rule *now* / *when*, reader rest) | 61.4 % | 62.4 % | 27.9 % | 79.5 % | 87.1 % | 50.0 % |
| reader on `e100c_fine` | 54.6 % | 31.4 % | 25.2 % | 79.5 % | 87.1 % | 50.0 % |
| reader on `e93_live` (K2 v3 live) | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |

v4 − `e100c_fine`: understanding +6.8 (+5.1 … +8.5); objective without presence +0.9 (−0.9 … +2.4). v4 − `e93_live`:
understanding +19.1 (+14.5 … +22.9); objective without presence +8.4 (+3.8 … +13.1). The gain over the same memory is
almost all *now* (model-judged; E102b's 4B judge agrees); *when* by rule adds +2.7 points, not robust on its own. The
gain over K2 v3 live is robust on the objective parts too (the fine log, E100c). By the rule, v4's answering is
adopted as the **K2 v4 candidate**; it becomes the prototype only after the author's blind checks (`e100c_review`,
`e102_review`, which show the same answers). No new page: the *now* answers are E102's, the rest the reader's.

## E105 — The live prototype's fine-log gain with the 4B reader (pre-registered 2026-11-22, before running; GPU reader)

**Why.** E103 met: on the simulation's memories the fine log's gain holds for the 4B reader (+7.3 [+2.6, +12.2]). The
prototype runs on the 16 GB Mac (P6); if the 4B can read the live memory too, one 4B model could observe and answer.
**Design** (`scripts/e105_reader.py`, `scripts/queue_week48.sh`). As E103, on E100c's two live memories: the 4B reader
(Qwen3.5-4B MLX) reads `e100c_fine` and `e93_live` (one question per call, then `when` with never-unknown); only the reader
changes from E100c. Objective parts without presence (mean of `when` ±10 s, order, error); paired video bootstrap (10,000,
seed 0). Reported, no rule: fine log 4B − 9B. CPU check of the scorer with the 9B caches in the 4B slot: it reproduces
E100c (+7.5 [+2.4, +12.5]). No GPU smoke test (busy; the read path is E103's). Chained after E104.
**Rule (fixed before).** The live prototype's fine-log gain holds for the 4B reader if its fine − 7-phase on the
objective parts without presence is > 0 with the interval excluding 0.

**Result (2026-11-23, `results/understanding/e105_reader.md`): met.** Objective parts without presence, 14 dev videos:
4B on `e100c_fine` 51.5 % (when 27.9, order 77.7, error 48.9), on `e93_live` 43.7 % (18.0, 65.2, 47.9): fine − 7-phase
+7.8 (+3.0 … +12.5); 9B +7.5 (+2.4 … +12.5). On the live fine memory the 4B equals the 9B (−0.0, −3.8 … +3.6). All
objective. So one 4B model could observe and answer on the live memory with no loss on these parts (the 4B's *now*
was not scored here; E102 answers *now* by rule anyway). No new page: the log is E100c's (`e100c_review`).

## E104 — A zero-shot fine step log: no recordings of the recipe (pre-registered 2026-11-22, before running; GPU text embedding, then CPU)

**Why.** The fine step log is K2's largest gain (E100c, E102), but its heads learn from other recordings of the same
recipe (P5, bound by data). A recipe the user cooks for the first time has its step texts (K1) but no recordings. If
frames can be matched to the step texts directly, the fine log would not need them.
**Design** (`scripts/e104_zeroshot.py`, `scripts/queue_week47.sh`). Qwen3-VL-Embedding-2B (as E44c; default prompt) embeds
each recipe's sub-step texts (every distinct annotated sub-step of the recipe: 23 and 15) and one `other` text ("A person
in a kitchen, not doing any cooking step."). Per second, the cosine of the cached frame features (E44c) with the recipe's
texts and `other`; P = softmax(100 · cosine), fixed now; decoded as E100c (trailing 9 s average, runs ≥ 5 s, merge gaps
≤ 5 s). No training and no tuning on the dev videos. *When* by rule as E100 stage A on the live memory: the first segment of the
asked step, else the reader's answer on `e93_live` (never-unknown read), against that reader; within 10 s; paired video
bootstrap (10,000, seed 0). Reported: per-second accuracy, the *now* exact sub-step share, and the same numbers for
E100c's trained log. CPU check of the evaluation with random text vectors (scratch file, deleted): it runs, with *when*
by rule −8.1 against the reader, as chance should be. No GPU smoke test (busy). Chained after E102b.
**Rule (fixed before).** A zero-shot log dates steps if its rule − reader within 10 s is ≥ +4 points with the interval
excluding 0. If met, it goes into a memory (as E100c) under its own rule.

**Result (2026-11-22, `results/understanding/e104_zeroshot.md`): not met.** 111 *when* questions:

| Step log | per-second accuracy | has the asked step | *when* by rule ±10 s | rule − reader (95 % interval) | *now* exact |
|---|---|---|---|---|---|
| zero-shot (E104) | 31.3 % | 69 / 111 | 17.1 % | +1.8 (−3.7 … +7.1) | 37.3 % |
| trained, three heads (E100c) | 51.5 % | 78 / 111 | 29.7 % | +14.4 (+8.9 … +20.7) | 57.8 % |
| reader only (`e93_live`) | – | – | 15.3 % | – | – |

Matching frames to the step texts with no training names the right sub-step for 31 % of sub-step seconds (chance about
5 %) and 37 % of *now* times, but it does not date steps: its first segments are no better than the reader. All
objective. P5 stays bound; the zero-shot scores are a possible prior for a recipe with no recordings (not tested).

## E102b — E102's *now* gain under another judge (pre-registered 2026-11-22, before running; GPU judge)

**Why.** E102's rule answers share the annotations' wording, which may favour them with the 9B judge.
**Design** (`scripts/e102b_judge.py`, `scripts/queue_week46.sh`). The rule's answers and the 9B reader's on `e100c_fine`
are re-judged by the 4B (Qwen3.5-4B MLX) with E102's protocol (`JUDGE`, per video, one call per answer set); only the
judge changes. Paired video bootstrap (10,000 resamples, seed 0). Chained after E103.
**Rule (fixed before).** The gain survives the other judge if rule − reader is ≥ +4 points with the interval excluding 0.

**Result (2026-11-22, `results/understanding/e102b_judge.md`): met.** 161 *now* questions, judged by the 4B: the
rule's answers 66.8 %, the 9B reader's on `e100c_fine` 43.5 %; rule − reader +23.3 (+13.5 … +33.6). Under the 9B judge
it was +31.1; the gain is smaller but survives another judge. Both judges are local models (model-judged); the
objective companion stays E102's exact sub-step 57.8 %. Blind page: E102's `e102_review` (same answers).

## E103 — Is the fine step log's gain specific to the 9B reader? (pre-registered 2026-11-22, before running; GPU reader)

**Why.** E100 stage B: the fine step log raises K2's memory by +9.7 (objective, robust) with the 9B reader. A smaller
reader frees memory on the 16 GB Mac (E78 / E79: the 4B is 5 points below the 9B overall). If the gain comes from the
log's content, it should hold with another reader.
**Design** (`scripts/queue_week45.sh`, `scripts/e103_reader.py`). The 4B reader (Qwen3.5-4B MLX) reads `e100_fine` and
`e70_trig_step` as E93 (one question per call, then *when* with never-unknown). Only the reader changes from E100 stage B.
Objective parts without presence (mean of *when* ±10 s, order, error), as E100's rule; the 4B's own *now* judgements are
not used. Paired video bootstrap (10,000 resamples, seed 0); the 9B's stage B numbers reported beside it. Chained after
E102; no smoke test (the GPU is busy, and the 4B read path is E78's).
**Rule (fixed before).** The gain holds for the 4B reader if its fine − 7-phase on the objective parts without presence
is > 0 with the interval excluding 0.

**Result (2026-11-22, `results/understanding/e103_reader.md`): met.** Objective parts without presence, 14 dev videos:

| Reader | fine (`e100_fine`) | 7-phase (`e70_trig_step`) | fine − 7-phase (95 % interval) |
|---|---|---|---|
| 4B | 49.2 % (when 26.1, order 70.5, error 51.1) | 42.0 % (19.8, 57.1, 48.9) | +7.3 (+2.6 … +12.2) |
| 9B (E100 stage B) | 55.2 % (34.2, 80.4, 51.1) | 45.5 % (21.6, 67.0, 47.9) | +9.7 (+7.1 … +12.4) |

The gain is not specific to the 9B; the 4B is 6 points lower on the fine memory (mostly order and *when*). All
objective. No new blind page: the log is E100 stage B's (`e100s_review`); only the reader changed. Next: E105 (the same
on the live memories).

## E102 — *Now* by rule from the fine step log, no reader (pre-registered 2026-11-22, before judging; GPU judge)

**Why.** *Now* is low on every memory (24–32 %, judged; P4), and no reading change has helped (E95, E95b). The gold
answer of a *now* question is the annotated sub-step at that time ("Chop 1 green chilli"), and the fine step log (E100)
names exactly those sub-steps. In E100 stage B the reader did not use them for *now* (+0.3).
**Design** (`scripts/e102_now_rule.py`, `scripts/queue_week44.sh`). The log is E100c's (three fused heads, trailing 9 s
average; what the live prototype would have). Rule: at the asked time, the text of the fine segment containing it, else
of the last segment that ended before it; if none, the reader's answer on `e100c_fine`. The local 9B judges the rule's
answers per video in one call, as for the reference reads. Compared with the reader on `e100c_fine` (primary, the same
memory) and on `e93_live`; paired video bootstrap (10,000 resamples, seed 0). **Disclosure:** a CPU dry run (no judge)
before this was written printed the objective companion: the rule's sub-step equals the gold one for 57.8 % of the
161 questions, with no fallbacks. The judged score, which the rule uses, is not yet known. Chained after E100c.
**Rule (fixed before judging).** Adopt *now* by rule in K2 if rule − reader on `e100c_fine` is ≥ +4 points (judged)
with the interval excluding 0. If met, a blind page (rule vs reader vs annotation, names hidden) before the claim.
Caveat as E100: the heads are trained on other recordings of the same recipe (P5).

**Result (2026-11-22): met. *Now* by rule from the fine log scores 62.4 % against the reader's 31.4 % on the same memory
(+31.1, 95 % interval +22.3 … +40.7; model-judged).** (`results/understanding/e102_now_rule.md`, `data/runs/e102_now_rule.json`,
`data/runs/queue_week44.log`; blind page `results/understanding/e102_review.html`, 42 clips.)

| *Now* answer (161 questions, 14 dev videos) | *Now* (9B judge) |
|---|---|
| **fine step log by rule (E100c's log)** | **62.4 %** |
| reader on `e100c_fine` | 31.4 % |
| reader on `e93_live` (the live prototype) | 24.5 % |

Objective companion (from the dry run, before judging): the rule's sub-step equals the annotated one for 57.8 %; the rule
answered all 161 (no fallback). Rule − reader on `e93_live` +37.9 (+25.8 … +49.1).
Reading: adopted, pending E102b. The reader has the same log in its memory and does not use it for *now*: it describes the
notes instead. Two caveats. (1) The rule's answers are worded as the annotations are (both are the recipe's step texts),
which may favour them with a judge; E102b re-judges with the 4B, and the exact-match share (57.8 %, objective) is a floor
that needs no judge. (2) On the blind page the rule's wording may give its option away, so the page is only partly blind.
Heads trained on the same recipes (P5).

## E100c — The fine step log in the live prototype's memory (pre-registered 2026-11-22, before running; GPU reader)

**Why.** E100 stage B: the fine step log raises K2's memory by +9.7 (objective, robust), but on the simulation's notes,
with one encoder and a centred average that uses 4 s of future frames. The live prototype runs three encoders (E68) and
cannot see the future.
**Design** (`E100_SRC`, `E100_OUT`, `E100_CAUSAL`, `E100_TAG` in `scripts/e100_fine_steps.py`; `scripts/queue_week43.sh`).
Memory `e100c_fine` = `e93_live` (the live prototype's own memory, E93) with its step track replaced by the fine log from
E100b's three fused heads (SigLIP 2, DINOv2, Qwen3-VL-Embedding), decoded with a trailing 9 s average (this second and the 8
before it; no future frames); other decoding as E100. Only the step track changes against `e93_live`. Read as E93 (one
question per call, then *when* with never-unknown); paired video bootstrap (10,000 resamples, seed 0). CPU dry run of
the build (to a scratch folder, deleted): it runs, per-second accuracy before smoothing 51.5 % (E100b's), 8–69 segments per
video. Chained after E95b.
**Rule (fixed before).** Adopt the fine step log in the live prototype if `e100c_fine` − `e93_live` on the objective parts
without presence (mean of *when* ±10 s, order, error) is > 0 with the interval excluding 0. Presence (split yes / no) and
*now* (judged) reported. Caveat as E100: heads trained on other recordings of the same recipe (P5).

**Result (2026-11-22): met. In the live prototype's memory, the fine step log (three heads, causal) scores +7.5 points
on the objective parts without presence (95 % interval +2.4 … +12.5; objective).** (`results/understanding/e100c_compare.md`,
`results/runs/e100c_fine/`, `data/runs/queue_week43.log`; blind page `results/understanding/e100c_review.html`, 33 clips.)

| Memory (14 dev videos, 618 questions) | Objective w/o presence | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|---|
| **live + fine step log (`e100c_fine`)** | **51.6 %** | 54.6 % | 31.4 % | 25.2 % | 79.5 % | 87.1 % | 50.0 % |
| live prototype (`e93_live`) | 44.0 % | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |

Per part (paired video bootstrap, 2,000 resamples, seed 0, computed after the verdict): *when* +9.9 (+0.9 … +18.9),
order +11.6 (+0.9 … +23.2), error +1.1 (−2.7 … +4.7), *now* +6.8 (−0.3 … +13.7; judged). Presence split: *yes*
56 / 70 vs 11 / 70, *no* 66 / 70 vs 66 / 70 (not used for the verdict).
Reading: adopted for the live prototype. Live with the fine log (54.6 % understanding) is above the simulation with
the 7-phase log (44.3 %), so the fine log more than closes live's gap (P3). Causal decoding costs *when* against the
centred log of stage B (25.2 vs 34.2 %, other notes), probably (not checked) because a trailing average starts each segment
about 4 s late. The blind page shows the 9B's start times on the two live memories and the annotation.

## E95b — The *now* instruction on another live-schedule memory (pre-registered 2026-11-22, before running; GPU reader)

**Why.** E95 was not met on its primary memory (simulation: −3.1), but helped the live memory by +8.4 (+2.2 … +14.9,
model-judged). That arm was reported, not chosen, so the gain needs a replication before it is claimed.
**Design** (`scripts/queue_week42.sh`; `E95_RUNS` in `scripts/e95_now.py`, which writes `results/understanding/e95b_now.md`).
E95's read (`K2_SINGLE=1 K2_NOW=2`, *now* questions only) on `e94_gate`: E94's memory on live's note schedule, with
576 of 648 notes different from `e93_live` (observer on the settle gate's frame). Only the instruction changes against
`e94_gate`'s reference read. Paired video bootstrap (10,000 resamples, seed 0). Caveat: same schedule and
per-second steps as `e93_live`, so this is a partial replication, not an independent sample. The dev split has
no other videos, and the test split stays closed. Chained after E101; no smoke test (the read path is E95's, unchanged).
**Rule (fixed before).** Adopt the instruction for the live prototype's reader if, on `e94_gate`, E95 − reference *now*
is ≥ +4 points with the interval excluding 0. If met, a blind page of *now* answers (reference vs E95, names hidden)
before the claim; *now* is model-judged.

**Result (2026-11-22): not met. E95's +8.4 on the live memory does not replicate: on `e94_gate`, +0.3 (95 % interval
−11.4 … +11.4; model-judged).** (`results/understanding/e95b_now.md`, `data/runs/queue_week42.log`.)

| Memory (161 *now* questions) | Reference *now* | E95 *now* | Difference | 95 % interval | Unknown: ref. / E95 |
|---|---|---|---|---|---|
| `e94_gate` (primary) | 27.6 % | 28.0 % | +0.3 | −11.4 … +11.4 | 4 % / 1 % |
| `e93_live` (E95, reported) | 24.5 % | 32.9 % | +8.4 | +2.2 … +14.9 | 5 % / 1 % |

Reading: not adopted; the instruction line for *now* is closed. E95's gain on `e93_live` was the arm the rule did not
pick, and it does not hold on a memory with the same schedule and mostly different notes. The intervals on *now* are
wide (±11 points over 14 videos), so one memory's +8 can be noise.

## E101 — Does the live observer lose *now* because of its running context? (pre-registered 2026-11-22, before running; GPU)

**Why.** E94 ruled out the frame: live's gap to the simulation (E93: −1.9 understanding, *now* −7.5 judged) stays when
the observer sees the settle gate's frame, and the replay reproduces live word for word. The one difference left between
live and the simulation's notes is the observer's running context. K2 v3's observer (`food_any`) shows a numbered menu
of known things from its registry (`anchor`); live builds it from its own sparse calls (648 over 14 videos), the dense
run from ≈ 4× as many.
**Design** (`scripts/e101_context.py`, `scripts/queue_week41.sh`). As E94's raw arm: the observer replayed at E93's note
times, in order, on the 1 fps frame live saw, not paced, live per-second steps kept. **One change:** before each live
note, every `thing` the dense run (`dev38_clean`) wrote since the previous live note is fed to `Registry.update` at its
own time (CPU, no extra VLM calls), so the menu is the dense run's. Memory `e101_ctx` → the 9B as E93 (one question per
call, `when` with "never unknown"). Compared with `e94_raw` (primary; identical to `e93_live`) and `e70_trig_step`;
paired video bootstrap (10,000 resamples, seed 0). CPU check before chaining (no model): on 22_30 the seeded registry
holds 8 items at live note 10 (91 dense updates in the video). The GPU is busy, so no GPU smoke test.
**Rule (fixed before).** (i) The running context explains live's *now* loss if ctx − raw on *now* is ≥ +4 points with the
interval excluding 0. (ii) It explains the understanding gap if ctx − raw on understanding is > 0 with the interval
excluding 0. If (i) or (ii) is met, the next step is a live fix (cheap registry-only calls between triggers) under its
own rule; if neither, P3 is marked bound (a small, robust parity gap with no single cause found). `now` is model-judged
(the 9B); the rest is objective.

**Result (2026-11-22): not met on either part. Ctx − raw on *now* +6.8 (95 % interval −2.1 … +15.1; model-judged), on
understanding −0.2 (−3.1 … +2.3).** (`results/understanding/e101_compare.md`, `results/runs/e101_ctx/`,
`data/runs/queue_week41.log`, `data/runs/e101_observe.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| registry from the dense run (`e101_ctx`) | 42.1 % | 31.4 % | 13.5 % | 65.2 % | 51.4 % | 48.9 % |
| own registry (`e94_raw` = `e93_live`) | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |
| offline sparse + steps (`e70_trig_step`) | 44.3 % | 32.0 % | 21.6 % | 67.0 % | 52.9 % | 47.9 % |

88–470 dense registry updates per video were fed in. Ctx − offline: understanding −2.2 (−4.1 … −0.4), *now* −0.6
(−7.5 … +6.1).
Reading: as fixed, P3 is marked bound. Live's gap to the simulation (−1.9 understanding, robust but small) has no single
cause among those tested: the frame (E94, E97) and the observer's running context (E101) each leave understanding
unchanged. On *now*, all three changes lean the same way (+3.1, +5.6, +6.8) and none is robust; with the dense run's
registry, live's *now* (31.4 %) is level with the simulation's (32.0 %). The understanding gap stays because *when* and
order fall slightly. Not a gain: no blind page.

## E100b — The fine step log from three fused heads (pre-registered 2026-11-22, before any analysis; CPU)

**Why.** E100's sub-step head uses SigLIP 2 alone; for the 7 phases, late fusion of three encoders is the robust tracker
(E54, E63). **Design** (`E100_ENCS` in `scripts/e100_fine_steps.py`). The same per-recipe heads on SigLIP 2, DINOv2-L and
Qwen3-VL-Embedding-2B; their posteriors are combined by normalised geometric mean on SigLIP 2's time grid (nearest
second, ≤ 0.6 s, as E54). Decoding and stage A are unchanged; written to `results/understanding/e100b_stageA.md`. Nothing else changes, and
stage B (chained) keeps E100's SigLIP 2 log whatever this gives.
**Rule (fixed before).** Fusion improves the fine log if its stage-A within-10 s is ≥ E100's 32.4 % + 4 points. Reported, with the
same bootstrap against the reader.

**Result (2026-11-22): met (37.8 % vs E100's 32.4 %, +5.4; against the reader +16.2, 95 % interval +8.2 … +24.1; objective).**
(`results/understanding/e100b_stageA.md`; blind page `results/understanding/e100b_review.html`, 37 clips.) The fused log
has the asked step for 78 of 111 questions. The three heads are the ones the live prototype already runs (E68 design: three
encoders when the observer is idle), so the finer log costs only three small per-recipe heads live. The difference from E100 had no
bootstrap fixed, so it rests on the +4 bar alone. Stage B (chained) keeps E100's SigLIP 2 log as pre-registered; the fused log
in K2's memory would be its own pre-registered run after stage B.

## E100 — A finer step log: the recipe's own sub-steps (pre-registered 2026-11-22, before any analysis; CPU, then GPU reader)

**Why.** E91 and E99: presence and *when* share one limit. The step log names 7 cooking phases, but the questions ask
about the recipe's sub-steps ("Peel 2 garlic cloves"). K2 knows which recipe is cooked (K1), and CaptainCook4D annotates every
recording with that recipe's sub-steps (recipe 16: 23, recipe 22: 15, each in ≥ 3 dev recordings).
**Design** (`scripts/e100_fine_steps.py`). Per recipe, leave one video out among the dev recordings of that recipe: a logistic
head (as FU9: standardised SigLIP 2 1 fps features, `C = 0.05`, balanced) over that recipe's sub-steps + `other`. Decoding,
fixed now: posterior averaged over 9 s, argmax per second, runs of one label ≥ 5 s kept, same-label runs ≤ 5 s apart merged.
Each segment's text is the sub-step's description.
*Stage A (CPU).* *When* by rule: answer with the first fine segment whose text equals the asked step (exact text; the
question quotes the recipe step), else the reader's answer (E88's never-unknown read on `e70_trig_step`). Compared with that
reader, paired video bootstrap (10,000, seed 0).
*Stage B (GPU reader, `scripts/queue_week40.sh`, chained after E97).* Memory `e100_fine` = `e70_trig_step`'s notes with
the fine step log in place of the 7-phase one: only the step track's vocabulary changes. Read as E93 (one question per call,
then *when* with never-unknown). Compared with `e70_trig_step`.
**Caveat, fixed now.** Presence decoys are steps of other recipes, which a recipe-specific log rejects by knowing the recipe,
not by seeing. Presence is reported split (yes questions / no questions) and is not used for any verdict. Heads are trained on
other recordings of the same recipe, as all step heads so far (P5).
**Rule (fixed before).** Stage A: the fine log dates steps if rule − reader within 10 s is ≥ +4 points with the interval
excluding 0. Stage B: adopt the fine step log if `e100_fine` − `e70_trig_step` on the objective parts without presence
(mean of *when* ±10 s, order, error) is > 0 with the interval excluding 0. *Now* (judged) and presence are reported.

**Stage A result (2026-11-22): met (rule − reader +10.8 points within 10 s, 95 % interval +2.7 … +18.9; objective).**
(`results/understanding/e100_stageA.md`; blind page `results/understanding/e100_review.html`, 35 clips.)

| *When* answer (111 questions, `e70_trig_step`) | within 10 s of the gold start |
|---|---|
| reader (never unknown, E88) | 21.6 % |
| fine step log by rule (reader where the log lacks the step: 34 of 111) | **32.4 %** |

Reading: the fine head is right on 46.6 % of sub-step seconds (leave one video out within the recipe; 23 or 15 classes +
`other`). The decoded log has the asked step for 77 of 111 questions, and dating from it beats the reader by a third. The 7-phase log
could not do this (E99: −6.3), so the gain is the vocabulary. Caveat: the head learns from other recordings of the same
recipe, as every step head so far (P5); on a new recipe it would need that recipe's annotated recordings. Stage B (the fine
log inside K2's memory, read by the 9B) is chained after E97 (`scripts/queue_week40.sh`).

**Stage B result (2026-11-22): met. With the fine step log in place of the 7-phase one, K2's memory scores +9.7 points
on the objective parts without presence (95 % interval +7.1 … +12.4; objective).** (`results/understanding/e100_compare.md`,
`results/runs/e100_fine/`, `data/runs/queue_week40.log`; blind page `results/understanding/e100s_review.html`, 37 clips.)

| Memory (14 dev videos, 618 questions) | Objective w/o presence | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|---|
| **fine step log (`e100_fine`)** | **55.2 %** | 56.4 % | 32.3 % | 34.2 % | 80.4 % | 84.3 % | 51.1 % |
| 7-phase step log (`e70_trig_step`) | 45.5 % | 44.3 % | 32.0 % | 21.6 % | 67.0 % | 52.9 % | 47.9 % |

Per part (fine − 7-phase; paired video bootstrap, 2,000 resamples, seed 0, computed after the verdict): *when* +12.6
(+4.6 … +21.6), order +13.4 (+1.8 … +24.1), error +3.2 (−1.8 … +8.3), *now* +0.3 (−10.5 … +9.6; judged). Presence,
split as fixed: questions whose answer is *yes* 53 / 70 vs 10 / 70; *no* 65 / 70 vs 64 / 70. The fine log mostly
lets the reader recognise steps that did happen, but this part is still not used for a verdict (the *no* decoys are other
recipes' steps).
Reading: adopted for the simulation's memory. The gain comes from the parts that name recipe steps (*when*, order), as
pre-registered; *now* and error are level. Through the reader, *when* (34.2 %) beats stage A's rule (32.4 %). Caveats as
stage A: the head learns from other recordings of the same recipe (P5), and the decoding uses a centred 9 s average
(4 s of future frames), which a live prototype cannot. E100c tests the live version (three heads, causal decoding,
the live prototype's memory). The blind page shows the 9B's start times on the two memories and the annotation.

## E99 — *When* from the step log by rule, no reader (pre-registered 2026-11-22, before any analysis; CPU)

**Why.** E98: a step-log line starts within 10 s of the gold start for 40.5 % of *when* questions on `e70_trig_step`. The
reader gets 21.6 %. If a rule can pick the right step-log segment, *when* is answered without the reader, for free.
**Design** (`scripts/e99_when_rule.py`). The question's quoted step text is matched to the step log's 7 phrases
(`PHRASE` in `scripts/e75_live_memory.py`) by MiniLM cosine (`all-MiniLM-L6-v2`, as E87). Only the question text is used,
which the reader also sees; no gold time and no training. Answer: the start of the first step-log segment with that
phrase. If the memory has none, the reader's answer (E88's never-unknown read) is kept. Arms: **rule** (as described) and
**hybrid** (rule only if the cosine is ≥ the median cosine over questions, else the reader); the hybrid's threshold is the
median, fixed now. Memories: `e70_trig_step` (primary), `e93_live`, `e70_dense_step`. Paired video bootstrap (10,000
resamples, seed 0) of within-10 s, rule − reader.
**Rule (fixed before).** Adopt the rule arm for *when* if, on `e70_trig_step`, rule − reader within 10 s is ≥ +4 points with
the interval excluding 0. Hybrid reported. *When* is objective (no judge), so a gain needs no model-judged caveat. It
still gets a blind page before it is claimed.

**Result (2026-11-22): not met; the reader beats the rule (rule − reader −6.3, −13.4 … +0.9).**
(`results/understanding/e99_when_rule.md`, `scripts/e99_when_rule.py`.)

| Memory (111 *when* questions, within 10 s) | reader | rule | hybrid (cosine ≥ 0.47) | rule − reader | hybrid − reader |
|---|---|---|---|---|---|
| sparse + steps (`e70_trig_step`) | 21.6 % | 15.3 % | 18.0 % | −6.3 (−13.4 … +0.9) | −3.6 (−8.0 … +0.9) |
| live (`e93_live`) | 15.3 % | 16.2 % | 15.3 % | +0.9 (−6.2 … +8.3) | +0.0 (−5.4 … +5.5) |
| dense + steps (`e70_dense_step`) | 27.9 % | 15.3 % | 20.7 % | −12.6 (−22.3 … −4.5) | −7.2 (−13.5 … −0.9) |

Reading: the step log has 7 phases, but half the *when* questions ask about sub-steps it cannot name ("Peel 2 garlic
cloves", "Cut tomato into two pieces", "Take a tomato"). The match sends them to the nearest phase, which starts elsewhere.
Even well-matched steps ("Stir gently…", "Keep mixing…") land on "pouring the eggs" because the log has no stirring phase
separate from cooking. The reader, which also uses the notes, does better. *When* and *presence* (E91) share one limit: the
step vocabulary is coarser than the questions. Not a gain: no blind page.

## E98 — Is *when* limited by the memory or by the reader? A ceiling (pre-registered 2026-11-22, before any analysis; CPU)

**Why.** *When* is weak (15–28 % within 10 s; `PROBLEM_STATE.md` P2) after three attempts. As E91 did for presence, a
ceiling says which side the next fix belongs on.
**Design** (`scripts/e98_when_ceiling.py`, no reads). For each *when* question (gold start *t*), the memory "has" the answer if some log line (any track,
as `memory_text`) starts within ±10 s of *t*; also per track (step log, notes). Chance: the share of a random time in the
video with a line start within ±10 s. The reader's within-10 s rate is the reference read (E92 / E93 / E88). Memories:
`e70_trig_step` (primary), `e93_live`, `e70_dense_step`, `dev38_clean`.
**Rule (fixed before).** On `e70_trig_step`: if the reader's within-10 s rate is < 50 % of the ceiling, P2 is
reader-bound and reading fixes get the priority. If it is ≥ 50 %, P2 is memory-bound and the fixes go to the memory (when lines
start). Diagnostic only: nothing is adopted.

**Result (2026-11-22): reader-bound by the rule (the reader reaches 32 % of the ceiling: 21.6 % of 68.5 %), but the
ceiling is loose.** (`results/understanding/e98_when_ceiling.md`, `scripts/e98_when_ceiling.py`.)

| Memory (111 *when* questions) | ceiling: any line | step log only | notes only | chance (any line) | reader within 10 s | reader / ceiling |
|---|---|---|---|---|---|---|
| sparse + steps (`e70_trig_step`) | 68.5 % | 40.5 % | 62.2 % | 56.0 % | 21.6 % | 32 % |
| live (`e93_live`) | 73.9 % | 37.8 % | 73.9 % | 69.6 % | 15.3 % | 21 % |
| dense + steps (`e70_dense_step`) | 100 % | 40.5 % | 100 % | 99.8 % | 27.9 % | 28 % |
| dense (`dev38_clean`) | 100 % | – | 100 % | 99.8 % | 21.6 % | 22 % |

Reading: "a line starts near the gold time" is close to chance for the notes, because they are dense (dense memory: 99.8 % by
chance). So the any-line ceiling says little about whether the *right* line is there. The step log's lines name steps,
and one starts within 10 s of the gold start for 40.5 % of questions, about twice the reader's rate. Only 1 of the reader's hits
has no line near. The reading side is where to look next (E99).

## E97 — The live observer on the sharpest recent frame (pre-registered 2026-11-22, before running; GPU)

**Why.** The author's library (2026-11-22, "fix motion blur at capture first"): on a head-mounted camera, gate the frames
the VLM describes by a sharpness score; variance of the Laplacian is cheap and often the biggest win. E94 tests the settle gate's
frame; this tests sharpness itself. It is the same problem (P3 / P4 in `PROBLEM_STATE.md`) and the same replay: only the frame
choice changes. Deblurring is not tested: the library's notes say it does not reliably help downstream (TaskGuard,
arXiv:2609.08011) and that generative restorers invent detail.
**Design** (`sharpest` / arm `sharp` in `scripts/e94_frames.py`, `scripts/queue_week39.sh`, `scripts/e97_compare.py`).
As E94: K2 v3's observer replayed at E93's note times, in order, fresh registry per video, live per-second steps kept. Arm
**sharp**: of the 4 fps frames in [t − 4 s, t] (no future frames), the one with the highest variance of the Laplacian (grey,
full resolution). The window is E94's, so only the criterion differs from the gate arm. Memory `e97_sharp` → the 9B as E93. Compared with
E94's `e94_raw` (primary) and `e94_gate`; paired video bootstrap (10,000 resamples, seed 0). A CPU dry run of the picker
on 22_30 (no observer) gave a median of 2.5 s back from the newest frame (26 of 27 moved); nothing was changed after it.
Started by `scripts/chain_after.sh` when E95 ends cleanly.
**Rule (fixed before).** (i) Sharpness helps *now* if sharp − raw on *now* is ≥ +4 points with the interval excluding 0.
(ii) Adopt it in the prototype if sharp − raw on understanding is > 0 with the interval excluding 0 (the Laplacian costs
milliseconds on the CPU, so there is no latency bar). *Now* is model-judged; a gain gets a blind page before it is claimed.

**Result (2026-11-22): not met on either part. Sharp − raw on *now* +5.6 (95 % interval −0.6 … +11.5; model-judged), on
understanding +0.2 (−2.6 … +3.4).** (`results/understanding/e97_compare.md`, `results/runs/e97_sharp/`,
`data/runs/queue_week39.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| sharpest frame (`e97_sharp`) | 42.6 % | 30.1 % | 14.4 % | 67.9 % | 51.4 % | 48.9 % |
| settle gate's frame (`e94_gate`) | 42.6 % | 27.6 % | 16.2 % | 67.9 % | 53.6 % | 47.9 % |
| raw frame (`e94_raw` = `e93_live`) | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |
| offline sparse + steps (`e70_trig_step`) | 44.3 % | 32.0 % | 21.6 % | 67.0 % | 52.9 % | 47.9 % |

The sharpest frame is a median 1.7–2.5 s before the newest one per video (it moved for 577 of 648 notes). Sharp − gate:
understanding −0.1 (−2.6 … +2.6), *now* +2.5 (−5.6 … +10.9).
Reading: not adopted. Both earlier frames lean the same way on *now* (gate +3.1, sharp +5.6), and neither is robust;
understanding does not move. With E94, the frame the observer sees is ruled out as the cause of live's gap at this
sample size. Not a gain: no blind page.

## E96 — V-JEPA 2.1 and C-RADIOv4 as step heads (pre-registered 2026-11-22, before running; CPU, cached features)

**Why.** The author's 2026-11-22 reading list names V-JEPA 2.1 (best reported Ego4D short-term anticipation) as a step
backbone, and C-RADIOv4 (SigLIP 2 + DINOv3 + SAM 3 in one encoder). E15e tested both only for boundaries. Their 1 fps
features for all 14 dev videos are already cached (`data/emb1/vjepa21_vitl`, `data/emb1/cradio4_so400m`), but neither
has been tried as an FU9 step head. Per frame on the Mac (E15e): V-JEPA 371 ms (4-frame clips), C-RADIOv4 762 ms;
Qwen3-VL-Embedding, the third head now, costs 551 ms.
**Design.** `scripts/fusion/fu9_soft.py vjepa21_vitl lovo` and `... cradio4_so400m lovo`. Only the encoder changes: the same
head, tracker and K1-step calls as the SigLIP 2 reference (`results/fusion/fu9_soft_siglip2_so400m.md`). CPU only (no GPU
job; E94 / E95 keep the GPU).
**Rule (fixed before).** An encoder is a fusion candidate if its DAG online (β = 1) K1-step calls right ≥ SigLIP 2's
47.4 % − 2 points. A candidate then gets its own pre-registered stage 2: late fusion at matched false steps with the
bootstrap, as E56 / E63. Lag 32 s and head argmax are reported.

**Result (2026-11-22): V-JEPA 2.1 not a candidate; C-RADIOv4 a candidate by 1 point, not followed up live.**
(`results/fusion/fu9_soft_{vjepa21_vitl,cradio4_so400m}.md`, `data/runs/e96_*.log`.)

| Head (lovo, β = 1) | head argmax right (K1-step seconds) | DAG online: K1-step calls right / non-K1 given a step | DAG lag 32 s | Mac ms / frame (E15e) |
|---|---|---|---|---|
| SigLIP 2 (reference) | 53 % | 47.4 % / 9.0 % | 60.6 % / 11.4 % | 240 |
| Qwen3-VL-Embedding 2B | 56 % | 48.7 % / 8.0 % | 57.5 % / 8.8 % | 551 |
| DINOv2-L | – | 45.4 % / 8.4 % | 55.7 % / 10.5 % | 86 |
| **C-RADIOv4-SO400M** | 56 % | **46.4 %** / 8.0 % | 55.3 % / 9.7 % | 762 |
| **V-JEPA 2.1 ViT-L** | 39 % | **33.4 %** / 17.4 % | 40.8 % / 20.4 % | 371 |

Reading: the video model trained to predict the future is the worst step head here, 14 points below SigLIP 2, with twice
the false steps. This matches E15e, where it was also no better at boundaries. Its anticipation strength does not carry over to
telling cooking steps apart from 4-frame clips at 1 fps (frozen features, a linear head; an attentive probe was not tried).
C-RADIOv4 clears the bar (46.4 ≥ 45.4) but is below SigLIP 2 alone. At 762 ms per frame it is slower than the
Qwen3-VL-Embedding head it could replace, and the three-head tracker already uses ≈ 0.87 s of each second (E64). On this
Mac it cannot join the live tracker. A stage 2 (late fusion at matched false steps) would only matter offline; it is listed in
`PROBLEM_STATE.md` at low priority rather than run. Not a gain: no blind page.

## E95 — *Now* answered from the lines at or before the asked time (pre-registered 2026-11-22, before running; GPU reader)

**Why.** *Now* is low on every memory (24–38 %, model-judged; `PROBLEM_STATE.md` P4), and denser notes do not raise it.
It is the top candidate in the problem state by priority (b 0.2, no attempts yet, reads only). If the notes hold the answer but the reader
picks the wrong lines, telling it which lines to use should help.
**Design** (`NOW_LATEST`, `K2_NOW=2` in `src/k2_bench/understanding.py`: *now* questions only; cache `.Lqwen359bmlx4bitsm`;
`scripts/queue_week38.sh`, `scripts/e95_now.py`). The 9B, one question per call, full log, is told to first find the
ACTION and FOOD lines whose time range contains the asked time (or else the last ones before it), and to answer with what they
name. Only the instruction changes; the memory, questions and judge are those of the reference read (`.Lqwen359bmlx4bits`,
E92 / E93). Memories: `e70_trig_step` (primary) and `e93_live`. Paired video bootstrap (10,000 resamples, seed 0).
Started by `scripts/chain.sh` when E94's queue ends cleanly. No smoke test: the GPU is busy with E94, and the read path is
E88's with one sentence changed.
**Rule (fixed before).** Adopt the instruction for *now* if, on `e70_trig_step`, E95 − reference *now* ≥ +4 points with the
interval excluding 0. `e93_live` reported as a replication. *Now* is scored by the 9B judge (model-judged), so a gain gets a
blind page before it is claimed.

**Result (2026-11-22): not met. On the simulation's memory the instruction does not help *now*: −3.1 points (95 % interval
−13.3 … +6.6; model-judged). On the live memory it helps: +8.4 (+2.2 … +14.9).** (`results/understanding/e95_now.md`,
`data/runs/queue_week38.log`, `data/runs/e95_{e70_trig_step,e93_live}.log`.)

| Memory (161 *now* questions, 14 dev videos) | Reference *now* | E95 *now* | Difference | 95 % interval | Unknown: ref. / E95 |
|---|---|---|---|---|---|
| simulation (`e70_trig_step`, primary) | 32.0 % | 28.9 % | −3.1 | −13.3 … +6.6 | 3 % / 1 % |
| live prototype (`e93_live`) | 24.5 % | 32.9 % | +8.4 | +2.2 … +14.9 | 5 % / 1 % |

Reading: not adopted. With the instruction, live's *now* (32.9 %) reaches the simulation's reference (32.0 %), so it closes
E93's *now* gap on the live memory. But that is the arm the rule did not pick, so it is a hypothesis, not a result.
Why it would help only live is not checked; live's notes are more frequent (648 vs 519), so probably (not checked) more
lines compete near the asked time. E95b re-tests it on a live-schedule memory it was not seen on. No gain is claimed:
no blind page yet.

## E94 — Does the live observer lose *now* because of the frame it sees? (pre-registered 2026-11-21, before running; GPU)

**Why.** E93: the live memory is 7.5 points below the simulation on *now* (model-judged), although its notes are more
frequent and fresher. The simulation's notes come from frames that passed the settle gate (K2 v3's dense run); the live
observer sees whatever 1 fps frame is newest when it is free, often mid-motion.
**Design** (`scripts/e94_frames.py`, `scripts/queue_week37.sh`; `E75_SRC` in `scripts/e75_live_memory.py`). On all
14 dev videos, K2 v3's observer (4B MLX, `food_any`) is replayed, not paced, at E93's own note times and in the same order. This holds
the schedule and the observer's sparse running context (registry, fresh per video) fixed. Arms: **raw**, the 1 fps
frame live saw; **gate**, the latest frame at or before that time that passed the dense run's settle gate
(`dev38_clean` `forwarded`), if within 4 s, else the raw frame. Each arm's notes plus E93's live per-second steps → K2's
memory (`e94_raw`, `e94_gate`) → the 9B as E93 (one question per call, `when` with "never unknown"). Paired video
bootstrap (10,000 resamples, seed 0). A smoke test on 22_30 (gate) ran first (27 notes; the frame moves back a median
1.0 s). Its output is overwritten by the queue, and nothing was changed after it.
**Rule (fixed before).** (i) The frame explains live's *now* loss if gate − raw on *now* is ≥ +4 points with the interval
excluding 0. (ii) Adopt the gate's frame in the prototype if gate − raw on understanding is > 0 with the interval excluding
0. Control, reported: raw − `e93_live` (near 0 if the replay reproduces live; the replay is unpaced and the reader judges
*now*, so it need not be exactly 0). `now` is model-judged (the 9B); the other parts are objective.

**Result (2026-11-22): not met on either part. The frame does not explain live's *now* loss: gate − raw on *now* +3.1
(95 % interval −4.0 … +10.1; model-judged), on understanding +0.3 (−2.3 … +3.1).** (`results/understanding/e94_compare.md`,
`results/runs/e94_raw/`, `results/runs/e94_gate/`, `data/runs/queue_week37.log`, `data/runs/e94_observe_{raw,gate}.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| gate's frame (`e94_gate`) | 42.6 % | 27.6 % | 16.2 % | 67.9 % | 53.6 % | 47.9 % |
| raw frame (`e94_raw`) | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |
| live prototype (`e93_live`) | 42.3 % | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |
| offline sparse + steps (`e70_trig_step`) | 44.3 % | 32.0 % | 21.6 % | 67.0 % | 52.9 % | 47.9 % |

Control: the replay reproduces live exactly. All 648 replayed raw notes are word for word live's (the observer decodes
greedily), so raw − `e93_live` is 0.0 on every part. The gate's frame is a median 0.5–1.3 s earlier per video and changes
576 of the 648 notes, yet the memory scores the same. Gate − offline: understanding −1.6 (−3.7 … +0.4), *now* −4.3
(−14.3 … +3.3).
Reading: live's gap to the simulation does not come from the frame the observer sees. With the frame, the schedule and the
replay ruled out, what is left is the observer's own running context (registry, built from sparse live calls rather than
the dense run); that is the next candidate for P3 (`PROBLEM_STATE.md`). E97 (sharpest frame) stays chained as
pre-registered, but its prior is lower: changing nine notes in ten did not move the score. Not a gain: no blind page.

## E93 — The live prototype on all 14 dev videos, leak-free (pre-registered 2026-11-21, before running; GPU)

**Why.** E75 / E92 rest on the four shortest videos of one recipe family (22_*). The end-to-end claim (the live
prototype's memory is as good as the simulation the thesis's numbers come from) should hold on the whole dev split,
both recipes, and the long videos where the observer's load and step changes differ.
**Design** (`scripts/queue_week36.sh`, `scripts/e93_compare.py`; `E75_OUT` in `scripts/e75_live_memory.py`).
`proto_live.py` with E68's design (`PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1`, as E75) on the other ten dev videos,
whole (22_31, 22_21, 22_137, 22_13, 22_2, 16_44, 16_10, 16_40, 16_17, 16_3; ≈ 3.4 h of wall clock). E68 / E69's partial
logs of 16_3, 16_40 and 22_2 are kept in `data/e62/e68_e69_partial/`. K2's memory from the live output on all 14 (E75's
four logs reused) → run `e93_live`; the 9B reads it as E92 (one question per call, then `when` with "never unknown").
Compared with `e70_trig_step`, already read that way in E92. Pooled, per type, per video; paired video bootstrap
(10,000 resamples, seed 0, as E73). Live timing per video against E68's rule, reported.
**Rule (fixed before; E75's on 14 videos).** (i) The live memory is as good as the simulation if its pooled
understanding is ≥ the offline arm's − 8 points. (ii) Robustly so if the 95 % interval's lower bound is ≥ −8.
Verdict = (i); (ii) says how much weight the claim carries. Caveat: the step heads are trained on other recordings of the same
two recipes (leave one video out), as in E70–E75.

**Result (2026-11-21): met, robustly (live 42.3 % vs simulation 44.3 %, −1.9; 95 % interval −3.9 … −0.1). Live timing:
all ten new videos met E68's rule (12 of 14 with E75's four).** (`results/understanding/e93_compare.md`,
`results/e93_live_{v}.md`, `results/runs/e93_live/`, `data/runs/queue_week36.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| **live prototype (E93)** | **42.3 %** | 24.5 % | 15.3 % | 67.9 % | 55.0 % | 48.9 % |
| offline sparse + steps (E70) | 44.3 % | 32.0 % | 21.6 % | 67.0 % | 52.9 % | 47.9 % |

Per video (live − offline): from −10.0 (22_2) to +6.0 (22_13); 5 of 14 better, 9 worse.
Reading: on the whole dev split, both recipes and the long videos (up to 41 min), the live prototype's own memory is within
2 points of the simulation that the thesis's numbers come from. The bar (−8) is far outside the interval. The interval also
just excludes 0, so live is slightly but consistently below the simulation. The loss is in *now* (−7.5, model-judged) and *when*
(−6.3); order, presence and error are level. The loss is not stale notes: live has more notes than the simulation
(648 vs 519), and at a *now* question its latest note is younger (median 11.5 vs 15.2 s; `scratchpad` diagnostic, numbers
here). Two differences remain: the frame the live observer sees (the newest 1 fps frame, not the settle gate's), and
the observer's own running context (registry, built from sparse live calls rather than the dense run). E94 tests the first.
A parity result, not a gain: no blind page.

## E92 — The live prototype's memory under the leak-free protocol (pre-registered 2026-11-21, before running; GPU reader)

**Why.** E75's end-to-end result (live memory 47.3 % vs simulation 50.1 %) used the batched read, which leaks (E81).
The thesis's end-to-end number should use the protocol that now stands: one question per call, with E88's "never
unknown" for *when*.
**Design** (`scripts/queue_week35.sh`, `scripts/e92_live_clean.py`). The 9B reads `e75_live` (the four videos E75 ran
live: 22_30, 22_41, 22_37, 22_26) and `e70_trig_step` (offline sparse + steps) with `K2_SINGLE=1`, then `K2_SINGLE=1
K2_WHEN=1`; the `when` answers of the second read replace those of the first. Pooled over the four videos (197
questions) and per video.
**Rule (fixed before; E75's).** The live memory is as good as the simulation if its understanding is ≥ the offline
arm's − 8 points. Four videos, one recipe family: no bootstrap, per-video differences reported.

**Result (2026-11-21): met (live 44.9 % vs simulation 46.5 %, −1.6; E75's batched read: −2.8).**
(`results/understanding/e92_compare.md`, `scripts/e92_live_clean.py`, `data/runs/queue_week35.log`.)

| Memory (22_30, 22_41, 22_37, 22_26; 197 questions) | Understanding | Now (judged) | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| **live prototype (E75)** | **44.9 %** | 31.9 % | 15.6 % | 71.9 % | 55.0 % | 50.0 % |
| offline sparse + steps (E70) | 46.5 % | 38.3 % | 28.1 % | 65.6 % | 52.5 % | 47.8 % |

Per video (live − offline): 22_30 −0.5, 22_41 +2.4, 22_37 −5.8, 22_26 −2.5.
Reading: with the leak-free protocol, the live prototype's memory is still within 2 points of the simulation, so the
offline E70 numbers describe what the prototype would give. As in E75, *when* is where live loses (15.6 vs 28.1 %), but this is
only 4 of 32 questions (5 vs 9 within 10 s). Within 30 s they are equal (14 vs 14), and the median signed error is similar
(+8.8 s vs +7.0 s; `scratchpad` diagnostic, numbers here), so there is no sign of a systematic live delay. Both arms score lower
than in E75 because the batched read leaked (E81). Four videos of one recipe family; E93 runs all 14. Parity, not a gain: no blind page.

## E91 — Do presence and error answers hide signal? A likelihood read (pre-registered 2026-11-21, before any analysis; GPU reader)

**Why.** Presence ("Did the person do this?") and error ("does the record show this?") sit at chance in the leak-free
read (balanced 50–54 %, E84): the reader says "no" to almost everything (presence recall 10 %). Either the memory has no
signal for them, or the yes/no threshold is wrong. A graded answer separates the two.
**Design** (`K2_LIKELY=1` in `src/k2_bench/understanding.py`: presence and error questions only; `LIKELY` sentence and a
`"likelihood": <0-100>` field in the reply template; cache `.Lqwen359bmlx4bitsp`; `scripts/queue_week34.sh`,
`scripts/e91_likely.py`). The 9B, one question per call, full log, on `e70_dense_step` and `dev38_clean`. AUROC of the
likelihood against the gold; balanced accuracy at a threshold chosen on the other 13 videos (grid 0–100 by 5); against
E84's yes/no answers on the same questions; 2,000 video resamples.
*Note:* a first start (07:44) wrote one video before I saw the reader ignored the sentence (no likelihood field); it was
stopped, those files deleted, and the field added to the reply template. The run restarted at 07:49; this entry was
written while it ran, before any analysis.
**Rule (fixed before).** (i) The memory carries presence signal if AUROC ≥ 0.65 on `e70_dense_step` with the
interval's lower bound > 0.5. (ii) Adopt the likelihood read for presence if its LOVO balanced accuracy − E84's > 0
with the interval excluding 0. Error questions reported the same way; `dev38_clean` reported.

**Result (2026-11-21): not met. Presence carries no signal: AUROC 0.49 (0.44 … 0.55) on `e70_dense_step`.** The
likelihood read with a held-out threshold is worse than yes/no (−5.7, robust). Error questions show a weak signal
(AUROC 0.59, 0.54 … 0.65) that does not turn into a robust gain (+4.3, −2.0 … +10.4).
(`results/understanding/e91_likely.md`, `scripts/e91_likely.py`, `data/runs/queue_week34.log`.)

| Memory | Type | AUROC (95 %) | balanced acc., likelihood (LOVO threshold) | E84 yes/no | difference |
|---|---|---|---|---|---|
| dense + step log | presence | 0.49 (0.44 … 0.55) | 44.3 % | 50.0 % | −5.7 (robust) |
| dense + step log | error | 0.59 (0.54 … 0.65) | 58.5 % | 54.3 % | +4.3 (no) |
| K2 v3 dense only | presence | 0.52 (0.48 … 0.56) | 52.1 % | 53.6 % | −1.4 (no) |
| K2 v3 dense only | error | 0.53 (0.48 … 0.60) | 48.9 % | 55.3 % | −6.4 (no) |

Reading: whether a recipe step happened cannot be read from K2's memory, not even as a graded guess; the decoys are
steps of other egg recipes, and K2's notes ("cutting", "stirring, the pan") do not tell them apart. This is a ceiling
of the memory, not of the reader. *Note:* the yes/no balanced accuracy on error questions here (54.3 / 55.3 %) differs
from E84's summary (51.1 / 53.2 %) because this script counts "unknown" as "no"; the presence figures agree.

## E90 — "Never unknown" for *now* questions (pre-registered 2026-11-21, before running; GPU reader)

**Why.** E88 / E89 showed the reader declines *when* answers it has. On *now* questions ("At mm:ss, what is the person
doing…?") it says "unknown" 14 % of the time with the step log, 7 % without (E84; *wrong, see below*). The same instruction may recover
some; if the judged score does not rise, those moments are not in the memory.
**Design** (`K2_NOW=1` in `src/k2_bench/understanding.py`: `now` questions only, `NOW_GUESS` sentence: never answer
"unknown", describe the most likely action and food or object from the nearest lines; cache `.Lqwen359bmlx4bitsn`;
`scripts/queue_week34.sh`). The 9B, one question per call, full log, the 161 *now* questions, judged by the 9B with the
same judge prompt as E84; on `e70_dense_step` and `dev38_clean`.
**Rule (fixed before).** Adopt the instruction for *now* if, on `e70_dense_step`, *now* never-unknown − E84 > 0 with a
95 % interval excluding 0. The score is model-judged, so a gain gets a blind page before it is claimed. Reported: the
`dev38_clean` arm, the step log's *now* gain under the instruction.

**Withdrawn (2026-11-21, before any answer).** The premise was wrong: on *now* questions the reader says "unknown" only
4 % of the time (161 questions, both memories, E84); the 14 % I quoted is over all question types. Too little room for a
gain; stopped after a few minutes with no answer file written. Replaced by E91.

## E89 — "Never unknown" on the sparse memory (replication of E88; pre-registered 2026-11-21, before running; GPU reader)

**Why.** E88's gain (+12.6 on *when*) was found on one memory. If it is a property of the reader, it should hold on K2's
sparse memory too (E76 plain notes, read one per call in E81 / E83); and that memory gives a second look at the step
log's *when* gain under the instruction (+6.3, borderline in E88).
**Design** (`scripts/queue_week33.sh`). As E88: `K2_SINGLE=1 K2_WHEN=1`, the 9B, full log with the prefix cache, the 111
*when* questions; on `e76_plain_step` and `e76_plain`; compared with their one-per-call reads (`.Lqwen359bmlx4bits`).
**Rule (fixed before).** E88 replicates if, on `e76_plain_step`, *when* ±10 s never-unknown − may-say-unknown > 0 with
a 95 % interval excluding 0. Reported: the `e76_plain` arm and the step-log gain on *when* under the instruction
(named robust only if its interval excludes 0).

**Result (2026-11-21): met — E88 replicates. *When* ±10 s 10.8 → 21.6 % (+10.8, 95 % interval +5.4 … +17.1).**
K2's notes alone 4.5 → 17.1 % (+12.6, +7.1 … +18.8). Step log's *when* gain under the instruction +4.5 (+0.0 … +9.2),
not robust, as in E88. No new page: the claim is E88's (`e88_review.html`).
(`results/understanding/e89_step_types.md`, `e89_plain_types.md`, `e89_gain_types.md`, `data/runs/queue_week33.log`.)

| 9B, sparse memory, full log, one per call, 111 *when* | Answered | ±10 s | ±30 s | median error (answered) | right when answered |
|---|---|---|---|---|---|
| notes + step log, may say unknown (E81) | 26 % | 10.8 % | 17.1 % | 23 s | 41 % |
| notes + step log, never unknown | 60 % | **21.6 %** | 37.8 % | 19 s | 36 % |
| notes only, may say unknown (E83) | 18 % | 4.5 % | 9.0 % | 35 s | 25 % |
| notes only, never unknown | 59 % | 17.1 % | 28.8 % | 32 s | 29 % |

Reading: on both memories the reader roughly doubles its *when* score once it must answer. With the instruction, the
step log helps dating by +4 to +6 points on both memories, never robust alone. Pooled over E88 and E89 (not
pre-registered, for reading only) both point the same way.

## E88 — Does the reader know when steps happened but decline to say? (pre-registered 2026-11-21, before any result; GPU reader)

**Why.** *When* ±10 s is K2's weakest skill (15.3 % with the step log, E84), and the reader answers only 36 % of
*when* questions; on those it is right 42 % of the time. An unanswered question scores 0, so if the timing is in the
memory but the reader abstains, a "never unknown" instruction should raise the score. If it does not, the timing is not
in the memory.
**Design** (`K2_WHEN=1` in `src/k2_bench/understanding.py`: `when` questions only; one sentence added to the reader
prompt, `WHEN_GUESS`: for "when did this start" questions never answer "unknown", give the start time of the best
matching line; cache `.Lqwen359bmlx4bitsw`; `scripts/queue_week32.sh`). The 9B, one question per call, full log (with
the prefix cache), on `e70_dense_step` and `dev38_clean`; the same 111 *when* questions as E84. Per-type bootstrap
(`e83_types.py`, *when* row only; the other types are not asked in this run and their rows are meaningless).
*Note:* the queue was started at 04:43, a few minutes before this entry was written; no answer had been produced.
**Rule (fixed before).** The reader declines timing it has if, on `e70_dense_step`, *when* ±10 s with the instruction −
E84's > 0 with a 95 % interval excluding 0; then the instruction is adopted for *when* questions. Reported: answered
rate, ±30 s, the `dev38_clean` arm, and the step-log gain on *when* under the instruction.

**Result (2026-11-21): met. *When* ±10 s 15.3 → 27.9 % (+12.6, 95 % interval +6.4 … +18.8).** The reader was
holding timing it did not give: it now answers 66 % of *when* questions instead of 36 %, and is right on the extra ones
as often as before (42 % of answered within 10 s, both reads). Adopted for *when* questions. Objective (against the
annotation); blind page `results/understanding/e88_review.html` (24 clips) lets the author check the guessed times and
the annotation.
(`results/understanding/e88_step_types.md`, `e88_plain_types.md`, `e88_gain_types.md`, `data/runs/queue_week32.log`,
`results/runs/{e70_dense_step,dev38_clean}/understanding.Lqwen359bmlx4bitsw.md` (other types not asked: ignore them).)

| 9B, full log, one per call, 111 *when* questions | Answered | ±10 s | ±30 s | median error (answered) | right when answered |
|---|---|---|---|---|---|
| dense + step log, may say unknown (E84) | 36 % | 15.3 % | 24.3 % | 15 s | 42 % |
| dense + step log, never unknown (E88) | 66 % | **27.9 %** | 45.0 % | 17 s | 42 % |
| K2 v3 dense only, may say unknown (E84) | 22 % | 8.1 % | 17.1 % | 13 s | 38 % |
| K2 v3 dense only, never unknown (E88) | 60 % | 21.6 % | 38.7 % | 20 s | 36 % |

K2 v3 alone gains as much (+13.5, +6.3 … +20.9). Under the instruction the step log's *when* gain is +6.3 (+0.0 …
+13.5), no longer robust: much of what E83 / E84 credited to the step log was the reader daring to answer once STEP
lines were there. E89 replicates on the sparse memory.

## E87 — Dual-tier read with the content tier by meaning (pre-registered 2026-11-21, before running; GPU reader)

**Why.** E85's retrieved read lost order questions (−8.9). Of the 14 order questions it lost against the full log
(4 won), the ones I looked at fail on vocabulary: the gold step says "cilantro" or "chop", K2's notes say "herbs" or
"cutting", so word overlap retrieves nothing useful for that step and the reader says "unknown" or compares the wrong
moments. A sentence embedder ranks by meaning.
**Design** (`K2_RETRIEVE=emb` in `src/k2_bench/understanding.py`: `retrieve(..., emb=True)`, `_embed`; cache
`.Lqwen359bmlx4bitsre`; `scripts/queue_week31.sh`, `E73_PAIRS=e87`). Same as E85 except the content tier: the 8 log
lines most similar to each quoted step (all-MiniLM-L6-v2, CPU, cosine on unit vectors) instead of the 8 with most
shared words. STEP tier and ±30 s time tier unchanged. The 9B, one question per call, `now` judged by the 9B, on
`e70_dense_step`.
**Rule (fixed before).** (i) Adopt the dual-tier read if retrieved-by-meaning − full log (E84, 47.2 %) > 0 with a
95 % interval excluding 0. (ii) Otherwise a cheaper equivalent if the interval's lower bound is above −3. Reported:
against E85's word retrieval, total and per type (order named).

**Result (2026-11-21): not met, and worse than the full log (−2.6, 95 % interval −4.7 … −0.1, robust).** Against
E85's word retrieval −1.4 (−3.9 … +1.3, not robust); order +3.6 (not robust), so meaning-based ranking does not fix
order either.
(`results/runs/e70_dense_step/understanding.Lqwen359bmlx4bitsre.md`, `results/understanding/e87_paired.md`,
`e87_types.md`, `e87_vs_e85_types.md`, `data/runs/queue_week31.log`.)

| 9B, dense + step log, one per call | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| retrieved by meaning (E87) | 44.5 % | 41.0 % | 10.8 % | 70.5 % | 51.4 % | 48.9 % |
| retrieved by words (E85) | 46.0 % | 41.9 % | 13.5 % | 67.0 % | 56.4 % | 51.1 % |
| full log (E84) | 47.2 % | 43.5 % | 15.3 % | 75.9 % | 50.0 % | 51.1 % |

Reading: three retrieval reads (E85–E87) all fall short of the full log. I close this line: the full log, one question
per call, stays K2's reference read; retrieval is only a speed option (2.8×, −1 to −3 points).

## E86 — The 4B as the live question reader on the dual-tier read (pre-registered 2026-11-21, before running; GPU reader)

**Why.** For live questions on the Mac, one model already resident (the observer's Qwen3.5 4B) reading ~10 % of the
log is the practical set-up; the 9B does not fit beside the observer in 16 GB. E78 found the 4B close to the 9B on the
full batched log (objective −2.5, not robust); this checks it on the leak-free retrieved read, with time per question.
**Design** (`scripts/queue_week30.sh`, `E73_PAIRS=e86 E73_OBJ=1`). `K2_SINGLE=1 K2_RETRIEVE=1`, reader
`mlx-community/Qwen3.5-4B-MLX-4bit`, on `e70_dense_step` (cache `.Lqwen354bmlx4bitsr`). Reader seconds per call are now
saved (`reader_secs` in each result). Scored on the objective parts only (mean of when ±10 s, order, presence, error),
since the 4B would judge its own `now` (E79).
**Rule (fixed before).** The 4B is the live question reader if its objective score − the 9B's on the same retrieved read
(E85) has a 95 % interval whose lower bound is above −3 points, and its median reader time per question is ≤ 3 s.
Reported: the 4B retrieved vs the 9B full log; p95 and max seconds.

**Result (2026-11-21): not met on both counts.** Objective score 4B − 9B (both retrieved) −0.9, 95 % interval −4.7 …
+2.9 (bar: lower bound above −3); median 4.79 s per question (bar ≤ 3 s), p95 8.99 s, max 85.0 s (618 calls).
(`results/runs/e70_dense_step/understanding.Lqwen354bmlx4bitsr.md`, `results/understanding/e86_obj_paired.md`,
`data/runs/queue_week30.log`.)

| Dense + step log, retrieved, one per call | Objective | When ±10 s | Order | Presence (bal.) | Error (bal.) | Now (own judge) |
|---|---|---|---|---|---|---|
| 4B reader | 46.1 % | 18 % | 57 % | 55 % | 54 % | 59 % (self-judged, not comparable, E79) |
| 9B reader (E85) | 47.0 % | 13.5 % | 67.0 % | 56.4 % | 51.1 % | 41.9 % |
| 4B retrieved − 9B full log (E84) | −2.0 (−5.8 … +1.7) | | | | | |

Reading: the 4B dates steps better and orders them worse, as in E78; the point estimate is close but the interval is
too wide to call it equivalent, and it is slower than I hoped: ~5 s per question (why is not checked; one call took
85 s). The 4B is not adopted as the live question reader.

## E85 — Dual-tier retrieval read: step log + retrieved K2 notes per question (pre-registered 2026-11-20, before running; GPU reader)

**Why.** The reader sees the whole dense log for every question (~18 k characters, ~850 lines; 4.5 h for 618 questions
one per call). The thesis's own idea is two-tier retrieval: the short K1 step log as the first tier, K2's notes
retrieved for the question as the second. Less text may also help a 9B reader focus (it answers *when* only 36 % of the
time on the full log).
**Design** (`K2_RETRIEVE=1` with `K2_SINGLE=1` in `src/k2_bench/understanding.py`, `retrieve()`, own cache `.L…sr`;
`scripts/queue_week29.sh`, `E73_PAIRS=e85`, `scripts/e83_types.py e85`). Per question, the reader gets every STEP line
plus the K2 note lines (FOOD / ACTION / ITEMS) that overlap ±30 s of the times named outside quotes, or are among
the 8 best content-word matches to each quoted step or error (all lines in time order). Lexical retrieval only, no
model, no gold. Median retrieved text: 9.7 % of the full log (2.2 k vs 18.4 k characters). Same reader prompt, same
9B, `now` judged by the 9B. Arms: `e70_dense_step` and `dev38_clean` (no STEP lines, so the second tier only),
compared with E84's full-log reads.
**Rule (fixed before).** (i) Adopt the dual-tier read if, on `e70_dense_step`, retrieved − full log > 0 with a 95 %
interval excluding 0. (ii) If not, it is a cheaper equivalent if the interval's lower bound is above −3 points (reported
with the time per question). Reported: `dev38_clean` retrieved − full, the step-log gain under retrieval, per type.

**Result (2026-11-21): (i) not met (−1.2, 95 % interval −3.6 … +1.3); (ii) not met, narrowly (lower bound −3.6 < −3).**
Reading ~10 % of the log costs 1.2 points overall but is 2.8× faster (1 h 47 min vs ~5 h for 618 questions). On K2 v3's
memory alone the retrieved read equals the full one (−0.0, −2.1 … +2.2). Per type, retrieval loses order (−8.9, robust)
and gains presence (+6.4, robust).
(`results/runs/{e70_dense_step,dev38_clean}/understanding.Lqwen359bmlx4bitsr.md`, `results/understanding/e85_paired.md`,
`results/understanding/e85_types.md`, `data/runs/queue_week29.log`.)

| 9B reader, one question per call | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| dense + step log, retrieved | 46.0 % | 41.9 % | 13.5 % | 67.0 % | 56.4 % | 51.1 % |
| dense + step log, full log (E84) | 47.2 % | 43.5 % | 15.3 % | 75.9 % | 50.0 % | 51.1 % |
| difference (per type: `e85_types.md`) | −1.2 (no) | −1.6 (no) | −1.8 (no) | **−8.9 (yes)** | **+6.4 (yes)** | +0.0 (no) |
| K2 v3 alone, retrieved − full | −0.0 (no) | +11.2 | −3.6 | −8.0 | +1.4 | −1.1 |

Reading: retrieval keeps the step log's timing gain (step log − none, both retrieved: *when* 4.5 → 13.5 %) and makes the
reader say "yes" less often to steps that never happened (presence +6.4). It hurts order, probably (not checked) because the eight best word matches
per quoted step do not always include the step's first occurrence, so the reader compares the wrong moments. Not adopted;
the full log stays the reference read. The retrieved read is the realistic one for live questions on the Mac (prompt
~10 %), so E86 tests the 4B there.

## E84 — The dense memory's step-log gain, one question per call (pre-registered 2026-11-20, before running; GPU reader)

**Why.** E83 showed E70's sparse-memory gain was mostly the batch leak, except for *when*. E70's other arm (the dense K2
v3 memory, +10.6 batched, robust in E73) is the main memory of the thesis and needs the same check.
**Design** (`scripts/queue_week28.sh`, `E73_PAIRS=e84`, `scripts/e83_types.py e84`). The 9B, `K2_SINGLE=1`, on
`e70_dense_step` and `dev38_clean`; `now` judged by the 9B. Paired video bootstrap, total and per type.
Reported: `dev38_clean` one per call vs batched (the size of the leak on K2 v3's own memory).
*Amended before any result (2026-11-20 11:50):* the first start was stopped after 1 h with no video done (the dense log
is ~4× the sparse one: ~64 s per question, ~24 h for both arms). One-question reads now reuse the log's prefill
(`_prefix_state` in `src/k2_bench/understanding.py`: a snapshot of the model cache right after the log, restored for each
question, because Qwen3.5's linear-attention caches cannot be trimmed). On 16_10's dense log: 6.7 s instead of 63.8 s per
question, identical answers. Regression on E81's 22_30 and 16_3 reads: 86 of 86 scored answers identical (3 unscored
`time` fields and 1 `evidence` differ: batch non-invariance of the attention kernel). Rule unchanged.
**Rule (fixed before).** The step log helps the dense memory without the leak if one-per-call `e70_dense_step` −
`dev38_clean` > 0 with a 95 % interval excluding 0. Per-type gains are reported; any that are robust are named.

**Result (2026-11-20): not met (+2.1, 95 % interval −0.4 … +4.8). Robust per type: *now* +9.0 (+0.6 … +18.7, judged
by the 9B) and *when* ±10 s +7.2 (+0.9 … +15.3, objective).** The leak on K2 v3's own memory is small (−0.8, not robust);
on the memory with the step log it is −9.2.
(`results/runs/{e70_dense_step,dev38_clean}/understanding.Lqwen359bmlx4bits.md`, `results/understanding/e84_paired.md`,
`results/understanding/e84_types.md` (per type, 2,000 resamples), `data/runs/queue_week28.log`.)

| 9B reader | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| dense + step log, one per call | 47.2 % | 43.5 % | 15.3 % | 75.9 % | 50.0 % | 51.1 % |
| dense only (K2 v3), one per call | 45.0 % | 34.5 % | 8.1 % | 75.9 % | 53.6 % | 53.2 % |
| difference (per type: `e84_types.md`) | +2.1 (no) | **+9.0 (yes)** | **+7.2 (yes)** | +0.0 (no) | −3.6 (no) | −2.1 (no) |
| batched, for comparison (leaky; E70) | +10.6 (yes) | +2.8 | +11.7 | +14.3 | +11.4 | +12.8 |

Reading: the same picture as E83 on the sparse memory. Without the leak, the step log helps K2 say *what* is happening
at a given time (model-judged) and *when* a step started (objective), but not order, presence or errors, and the total
gain is not robust. The batched +10.6 came mostly from order, presence and error questions answered with the help of the other
questions once the step log was there (K2 v3 alone barely leaks: 45.8 batched vs 45.0 one per call). No blind page:
the rule is not met, and the two robust parts are the ones E70's page (`e70_review.html`) already shows.



## E83 — The step-log gain with one question per call (pre-registered 2026-11-20, before running; GPU reader)

**Why.** E70's main claim (the K1 step log improves K2's memory, +10 batched) may partly come from the batch leak (E81).
By-type reading (E82) did not stand in for one-per-call. So the clean check is to read the no-step-log memory one
question per call too.
**Design** (`scripts/queue_week27.sh`, `E73_PAIRS=e83`). The 9B, `K2_SINGLE=1`, on `e76_plain` (K2's notes without the
step log); compared with E81's one-per-call read of `e76_plain_step`. `now` judged by the 9B. Paired video bootstrap
(→ `results/understanding/e83_paired.md`); per-type differences reported.
**Rule (fixed before).** The step log helps without the leak if one-per-call `e76_plain_step` − `e76_plain` > 0 with a
95 % interval excluding 0. If not, E70's claim is restated as "helps only through the batched protocol" (and *when*,
if that part alone holds, is reported as such).

**Result (2026-11-20): not met (+2.5, 95 % interval −0.8 … +6.3). Without the batch leak, the step log helps *when* only
(+6.3, +0.9 … +12.6, robust).**
(`results/runs/e76_plain/understanding.Lqwen359bmlx4bits.md`, `results/understanding/e83_paired.md`,
`results/understanding/e83_types.md` (per type, 2,000 resamples), `data/runs/queue_week27.log`.)

| 9B reader, one question per call | Understanding | Now | When ±10 s | Order | Presence (bal.) / recall | Error (bal.) |
|---|---|---|---|---|---|---|
| notes + step log (E81) | 44.0 % | 37.0 % | 10.8 % | 71.4 % | 50.7 % / 8.6 % | 50.0 % |
| notes only | 41.5 % | 28.9 % | 4.5 % | 67.9 % | 55.0 % / 11.4 % | 51.1 % |
| difference (per type: `e83_types.md`) | +2.5 (no) | +8.1 (no) | **+6.3 (yes)** | +3.6 (no) | −4.3 (no) | −1.1 (no) |
| batched, for comparison (leaky) | +10.0 (yes) | +3.1 | +7.2 | +35.7 | +0.7 | +3.2 |

Reading: E70's claim is restated. On the batched protocol the step log seemed to add +10, mostly through order (+35.7).
That was the leak: order answered from the other questions once the step log named the quoted steps. Asked alone, the
order gain is +3.6 and the total +2.5, neither robust. What survives is timing: with the step log the reader dates a
step within 10 s 10.8 % of the time instead of 4.5 % (robust). Both are low; dating steps is still K2's weakest skill.
E71–E77's batched findings stand as comparisons under that protocol but not as live numbers. E84 re-checks the dense
memory (E70's other arm).

## E82 — One reader call per question type: a cheap read without cross-type hints (pre-registered 2026-11-20, before running; GPU reader)

**Why.** E81 found that batched reading leaks answers across question types (order and error questions quote present
steps, with times). One question per call is leak-free but takes ~3 h per memory. If grouping questions by type (5 calls
per video) scores like one-per-call, it can replace both. Then the main claim (E70: the step log helps K2's memory) can
be re-checked without the leak.
**Design** (`K2_BYTYPE=1` in `src/k2_bench/understanding.py`: one reader call per question type, same prompt, own cache
`.L…y`; `scripts/queue_week26.sh`). The 9B on `e76_plain_step` and on `e76_plain` (no step log); `now` judged by the 9B
(unchanged). Within a type nothing leaks: presence questions do not reveal each other, and order questions only quote
steps that happened. Paired video bootstrap (→ `results/understanding/e82_paired.md`).
**Rule (fixed before).** (i) By-type reading stands in for one-per-call if, on `e76_plain_step`, |by-type − single
(E81, 44.0 %)| ≤ 3 points. (ii) The step log still helps without the leak if by-type `e76_plain_step` − `e76_plain` > 0
with a 95 % interval excluding 0. If (i) fails, (ii) is reported but not ruled.

**Result (2026-11-20): (i) not met, by a hair (by-type − single −3.03, 95 % interval −5.9 … +0.1; bar ±3). (ii) reported
only: the step log adds +1.7 (−1.3 … +4.7, not robust) when read by type, against +10.0 batched.**
(`results/runs/e76_plain{,_step}/understanding.Lqwen359bmlx4bity.md`, `results/understanding/e82_paired.md`, `data/runs/queue_week26.log`.)

| 9B reader | Understanding | Now | When ±10 s | Order (answered) | Presence (bal.) | Error (bal.) |
|---|---|---|---|---|---|---|
| notes + step log, batched (leaky) | 50.4 % | 48.1 % | 13.5 % | 69.6 % (91 %) | 62.1 % | 58.5 % |
| notes + step log, one per call (E81) | 44.0 % | 37.0 % | 10.8 % | 71.4 % (92 %) | 50.7 % | 50.0 % |
| notes + step log, by type | 41.0 % | 34.5 % | 12.6 % | 50.9 % (74 %) | 57.9 % | 48.9 % |
| notes only, batched (leaky) | 40.4 % | 45.0 % | 6.3 % | 33.9 % (49 %) | 61.4 % | 55.3 % |
| notes only, by type | 39.3 % | 29.8 % | 6.3 % | 48.2 % (72 %) | 60.0 % | 52.1 % |

Reading: by type is close to one per call in total but not per type. Order questions asked together fall to chance (51 %
vs 71 % alone), while presence gains (58 vs 51 %). So it is not a faithful stand-in. Its step-log gain is small: the
step log still helps *when* (6.3 → 12.6 %) but not much else. That puts E70's gain (+10, batched) in doubt. Part of it
may have been the leak: the step log names steps the questions quote. E83 measures the gain with one question per call.
Until then, E70–E77's batched gains are reported with this caveat.

## E81 — One question per reader call (pre-registered 2026-11-20, before running; GPU reader)

**Why.** All reader results so far ask a video's ~44 questions in one call. A live user asks one question at a time.
Answering in a batch may help (shared reading of the log) or hurt (attention spread over many questions); the prototype
needs the single-question number.
**Design** (`K2_SINGLE=1` in `src/k2_bench/understanding.py`: one reader call per question with the same prompt and log,
own cache files `.L…s`; `scripts/queue_week25.sh`). The 9B on `e76_plain_step`; `now` is judged by the 9B as before
(batched judging, unchanged). Paired video bootstrap vs the batched 9B read (→ `results/understanding/e81_paired.md`).
Reported: wall time per question.
**Rule (fixed before).** Batched scores stand for the live prototype if single − batched ≥ −5 points on understanding.
A difference whose 95 % interval excludes 0 is reported as an effect of batching either way.

**Result (2026-11-20): not met (single − batched −6.4, 95 % interval −9.5 … −3.2, robust).** 617 of 618 answers
parsed; 3 h for 618 questions (≈ 17 s per question, with the judge).
(`results/runs/e76_plain_step/understanding.Lqwen359bmlx4bits.md`, `results/understanding/e81_paired.md`, `data/runs/queue_week25.log`.)

| 9B reader on `e76_plain_step` | Understanding | Now | When ±10 s | Order | Presence (bal.) | recall / false yes | Error (bal.) | error recall | Says unknown |
|---|---|---|---|---|---|---|---|---|---|
| all of a video's questions in one call | 50.4 % | 48 % | 14 % | 70 % | 62 % | 46 % / 21 % | 59 % | 23 % | 25 % |
| one question per call | 44.0 % | 37 % | 11 % | 71 % | 51 % | 9 % / 7 % | 50 % | 4 % | 18 % |

Reading: the batch leaks answers between questions. Order and error questions quote steps that did happen, and error
questions also give their times ("During "Heat 1 tbsp oil in a non-stick frying pan" (around 00:59–01:23), does the
record show …"). Steps that did not happen (presence "no") are never quoted as steps in them (checked by eye on 22_30's questions). So in a batch the reader can answer presence "yes"
and *when* from the other questions instead of the log. Asked alone, it almost always says "no" (presence recall 46 →
9 %, error recall 23 → 4 %). Order, where both options always happened, is unchanged (70 → 71 %). This is a flaw in the
benchmark protocol (Notes/15), present in every batched result since E29. Comparisons between memories read the same way
share the leak, but it may favour memories that let the reader match quoted steps, such as the step log. E82 tests a
leak-free read that is cheap enough to re-check the main claims.




## E80 — The 4B reader with thinking on (pre-registered 2026-11-20, before running; GPU reader)

**Why.** The local readers run with thinking off because the 9B ran past 12k tokens with it (E29). The 4B is cheaper. If
thinking closes the 4B's gap (order, false yes, `now`), the prototype could use one model.
**Design** (`K2_THINK=1` in `src/k2_bench/understanding.py`: thinking on, 16k tokens, own cache files `.L…t`;
`scripts/queue_week24.sh`). The 4B with thinking reads `e76_plain_step`; its `now` answers are judged by the 9B
(`scripts/e79_rejudge.py`). Paired video bootstrap, full score (→ `results/understanding/e80_paired.md`) and objective parts
(→ `e80_obj_paired.md`). Reported: answers cut off (questions without a parsed answer), time per video.
**Rule (fixed before).** Thinking helps the 4B if its full score (`now` by the 9B) − the 4B without thinking (E79, 45.1 %)
> 0 with a 95 % interval excluding 0. It is adequate for the prototype if it is also ≥ the 9B − 5 points (≥ 45.4 %).

**Result (2026-11-20): not met (0.3 %; the thinking ran out of tokens).** On 13 of 14 videos the 4B was still thinking
when it reached the 16k-token limit (no `</think>`, about 38–50k characters each), so no answers were parsed. Only 22_30
answered (17 questions). Reading took 3 h for the 14 videos, about 13 min per video's batch of questions.
(`results/runs/e76_plain_step/understanding.Lqwen354bmlx4bitt.md`, `results/understanding/e80{,_obj}_paired.md`,
`data/runs/queue_week24.log`.)
Reading: this does not test whether thinking makes the 4B's answers better. It shows that thinking over a whole video's
log and questions does not fit the prototype's budget: it is already ~13 min per batch, longer than an answer can wait.
The 4B keeps thinking off. Not rerun with a larger budget (it would take ~7 h and still not be usable live).

## E79 — Smaller readers judged by the 9B (pre-registered 2026-11-19, before running; GPU judge)

**Why.** E78 scored the 4B and 2B readers on the objective parts only, because each reader also judges its own `now`
answers. Here the 9B judges every reader's `now` answers, so the full understanding score is comparable.
**Design** (`scripts/e79_rejudge.py`, `scripts/queue_week23.sh`, `E73_PAIRS=e79`). E78's cached answers are unchanged; only
`now` is scored again by the local 9B with K2's JUDGE prompt (temperature 0). The 9B also re-judges its own answers
(`e76_plain_step`), which must reproduce its cached scores (determinism check, reported). Paired video bootstrap on the
full understanding score (→ `results/understanding/e79_paired.md`). Reported: agreement of each original judge with the 9B.
**Rule (fixed before).** The 4B reader is adequate on the full score if, on `e76_plain_step`, its understanding with
`now` judged by the 9B − the 9B reader's ≥ −5 points. The 2B and the 4B on `e76_plain` are reported against the same bar.

**Result (2026-11-20): not met, narrowly (4B − 9B −5.3, 95 % interval −11.2 … +0.4).** The 9B judges the 4B's `now`
answers much lower than the 4B judged them itself.
(`results/understanding/e79_paired.md`, `data/runs/e76_plain{,_step}/qwen35_4b_mlx4/*.understanding.L*j9.json`,
`data/runs/queue_week23.log`.)

| Reader (memory) | `now`, self-judged | `now`, judged by the 9B | judges agree (of 161) | Understanding, `now` by the 9B |
|---|---|---|---|---|
| 9B (`e76_plain_step`) | 48.1 % | 48.1 % | 161 (determinism check passed) | **50.4 %** |
| 4B (`e76_plain_step`) | 50.3 % | 31.7 % | 90 | **45.1 %** |
| 2B (`e76_plain_step`) | 46.9 % | 6.8 % | 85 | 22.5 % |
| 4B (`e76_plain`) | 48.8 % | 27.0 % | 87 | 42.0 % (9B 40.4 %, +1.6, not robust) |

Reading: on the objective parts the 4B is within the bar (E78, −2.5); on the full score it misses by 0.3 points, all
from `now`. Which judge is right is not objective: the 9B may be strict with the 4B's wording, or the 4B lenient with
its own. Blind page `results/understanding/e79_review.html` (42 clips; the 9B's and the 4B's `now` answers and the
annotation) lets the author decide. Until then the prototype keeps the 9B reader for questions and the 4B observer.

## E78 — A smaller reader: the observer's own 4B model, or 2B (pre-registered 2026-11-19, before running; GPU reader)

**Why.** The prototype runs the 4B observer and, for questions, the 9B reader. On a 16 GB Mac (with the encoders) that
means two language models in memory, or loading the 9B for each question. If the 4B observer can also be the reader, the
prototype needs one model. E29 measured reader size with API models; this is the local one, on the prototype's memory.
**Design** (`scripts/queue_week22.sh`, `E73_PAIRS=e78` in `scripts/e73_paired.py`). Same memories, new local readers:
Qwen3.5-4B (MLX 4-bit, the observer's weights) on `e76_plain_step` and `e76_plain`; Qwen3.5-2B (4-bit) on `e76_plain_step`.
The reader also judges `now` answers, so a smaller model would judge its own answers. The primary score is therefore
the **objective parts only**: mean of when ±10 s, order, presence (bal.) and error events (bal.), all checked against the
dataset's annotation by code. The 9B's objective score on `e76_plain_step` is ≈ 51 % (14, 70, 62, 59). Paired video
bootstrap on that score (→ `results/understanding/e78_paired.md`). `now` (self-judged) is reported only.
**Rule (fixed before).** The 4B reader is adequate for the prototype if, on `e76_plain_step`, its objective score − the
9B's ≥ −5 points. The 2B, and the 4B on `e76_plain`, are reported against the same bar, not ruled. If the 2B fails to
load, that is reported.

**Result (2026-11-19): met (4B − 9B on the objective parts −2.5, 95 % interval −9.3 … +4.1). The 2B is not adequate (−24.5).**
(`results/understanding/e78_paired.md`, `results/runs/e76_plain{,_step}/understanding.Lqwen35{4bmlx4bit,2b4bit}.md`,
`data/runs/queue_week22.log`.)

| Reader on the same memory | Objective score | When ±10 s | Order | Presence (bal.) / false yes | Error events (bal.) | Says unknown | `now` (self-judged) | Understanding (self-judged) |
|---|---|---|---|---|---|---|---|---|
| 9B, notes + step log (`e76_plain_step`) | **51.0 %** | 14 % | 70 % | 62 % / 21 % | 59 % | 25 % | 48 % | 50 % |
| 4B, notes + step log | **48.5 %** | 19 % | 59 % | 61 % / 37 % | 55 % | 46 % | 50 % | 49 % |
| 2B, notes + step log | 26.5 % | 17 % | 38 % | 32 % / 90 % | 19 % | 67 % | 47 % | 31 % |
| 9B, notes only (`e76_plain`) | 39.2 % | 6 % | 34 % | 61 % / 11 % | 55 % | 30 % | 45 % | 40 % |
| 4B, notes only | 45.7 % | 9 % | 57 % | 66 % / 20 % | 51 % | 47 % | 49 % | 46 % |

| Paired difference, objective score (videos resampled) | difference | 95 % interval | robust |
|---|---|---|---|
| 4B − 9B, notes + step log (primary) | −2.5 | −9.3 … +4.1 | no |
| 2B − 9B, notes + step log | −24.5 | −32.4 … −17.2 | yes |
| 4B − 9B, notes only | +6.5 | −1.7 … +14.1 | no |

Reading: the observer's own 4B can be the prototype's reader, so the 16 GB Mac needs one language model. It is not the same
reader, though. It dates moments better (when ±10 s 19 vs 14 %) but orders them worse (59 vs 70 %) and says "yes" more
often to things that did not happen (false yes 37 vs 21 %). With notes only, the 4B is ahead (+6.5, not robust), mainly
on order (57 vs 34 %). The 2B answers "yes" to 90 % of absent items and is below chance on presence and errors, so it
is not usable. `now` here is each model judging itself, so it is not compared; E79 has the 9B judge all of them. The
scoring is objective (code against the annotation), so no blind page is needed.

## E77 — Which K2 tracks the memory needs beside the step log (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E70 and E76 show the K1 step log adds ~10 points to K2's notes. The reverse question is still open: with the
tracker's dated steps in hand, what do K2's own notes add, and which of its tracks carry it? If the step log alone scores
as well, K2's observer would add nothing to the memory benchmark beyond K1. That would be a thesis-level finding either way.
**Design** (`scripts/e77_tracks.py`, `scripts/queue_week21.sh`). From `e76_plain_step` (fresh plain notes + E70 step log),
memories that keep only some tracks, no VLM calls: `e77_step` (step only), `e77_step_action` (step + action),
`e77_step_food_items` (step + food + items, no action). Same local 9B reader, 618 dev questions; paired video bootstrap
(`E73_PAIRS=e77` → `results/understanding/e77_paired.md`).
**Rule (fixed before).** K2's notes add to the step log if `e76_plain_step` − `e77_step` > 0 with a 95 % interval (videos)
excluding 0. Reported, not ruled: `e76_plain_step` − `e77_step_action` and − `e77_step_food_items` (which tracks matter),
per question type.

**Result (2026-11-19): met (`e76_plain_step` − `e77_step` +21.3, 95 % interval +15.8 … +27.4).** K2's notes are needed;
the step log alone is the weakest memory measured with the 9B reader.
(`results/understanding/e77_paired.md`, `results/runs/e77_{step,step_action,step_food_items}/understanding.Lqwen359bmlx4bit.md`,
`data/runs/queue_week21.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) | Says unknown |
|---|---|---|---|---|---|---|---|
| step + food + items + action (`e76_plain_step`) | **50.4 %** | 48 % | 14 % | 70 % | 62 % | 59 % | 25 % |
| step + food + items (`e77_step_food_items`) | 45.6 % | 43 % | 13 % | 58 % | 64 % | 50 % | 44 % |
| step + action (`e77_step_action`) | 43.4 % | 40 % | 19 % | 54 % | 56 % | 48 % | 31 % |
| step only (`e77_step`) | 29.1 % | 39 % | 4 % | 6 % | 54 % | 43 % | 52 % |
| no step log (`e76_plain`, E76) | 40.4 % | 45 % | 6 % | 34 % | 61 % | 55 % | 30 % |

| Paired difference (videos resampled) | difference | 95 % interval | robust |
|---|---|---|---|
| full − step only (primary) | +21.3 | +15.8 … +27.4 | yes |
| full − step + action | +7.0 | +2.1 … +13.2 | yes |
| full − step + food + items | +4.8 | −1.1 … +11.5 | no |

Reading: K1's step log and K2's notes are complementary. Neither alone reaches the pair (step only 29.1 %, notes only
40.4 %, both 50.4 %). The step log alone fails mostly by abstaining: the reader says "unknown" to 52 % of questions,
and on order questions it answers only 13 % (6 % right, where chance is 50 %). Likely cause (not checked): the dataset's order and when
questions name finer actions than the tracker's seven egg steps, and the step log has no words for them. Each K2 track adds something;
dropping the action track costs more (−7.0, robust) than dropping food and items (−4.8, not robust). With the step log
present, *when* ±10 s is best with the action track alone (19 %). Model-judged part: `now` (scored by the 9B reader
itself); blind page `results/understanding/e77_review.html` (42 clips; step only vs full memory, and the annotation).
Same-recipe caveat as E75.

## E76 — The observer told the tracker's step (pre-registered 2026-11-19, before running; GPU)

**Why.** E70 fuses K1 into K2 *after* the observer (a step log next to its notes). E37c showed that hints in the observer's
prompt can raise "now" (+9, but from a head trained on the same recipes). Here, K1 steps go into the observer itself: does
telling it the tracker's current step make its notes better?
**Design** (`scripts/e76_hint.py`, `scripts/queue_week20.sh`). The observer is run for real (Qwen3.5 4B MLX, food_any) at
E66's 519 call times (4 fps frames, the same as dev38_clean's). Arms: `plain` (unchanged prompt, a fresh control, since the
item menu now grows from these calls only) and `hint` (one line before "Look at the image now": "A step tracker following the
recipe thinks the person is now: {step}. It is often wrong; use it only if it fits what you see."; step = E70's online
tracker at that second, or "none of the egg steps"). Each gets E70's step log too (`e76_{arm}_step`). Same local 9B reader.
Paired video bootstrap in `results/understanding/e76_paired.md`. Same-recipe caveat as E75.
**Rule (fixed before).** The hint helps if `e76_hint_step` − `e76_plain_step` > 0 with a 95 % interval (videos) excluding 0
(primary: the prototype's memory). Reported: without the step log (`e76_hint` − `e76_plain`), and `e76_plain_step` vs
`e70_trig_step` (fresh vs thinned notes).

**Result (2026-11-19): not met (`e76_hint_step` − `e76_plain_step` −2.5, 95 % interval −7.8 … +2.3).**
(`results/understanding/e76_paired.md`, `results/runs/e76_{plain,hint}{,_step}/understanding.Lqwen359bmlx4bit.md`,
`data/runs/queue_week20.log`.)

| Memory (14 dev videos, 618 questions) | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) |
|---|---|---|---|---|---|---|
| plain observer + step log (`e76_plain_step`) | **50.4 %** | 48 % | 14 % | 70 % | 62 % | 59 % |
| hint observer + step log (`e76_hint_step`) | 47.9 % | 49 % | 10 % | 65 % | 62 % | 53 % |
| plain observer, no step log (`e76_plain`) | 40.4 % | 45 % | 6 % | 34 % | 61 % | 55 % |
| hint observer, no step log (`e76_hint`) | 43.0 % | 42 % | 7 % | 43 % | 66 % | 57 % |
| E70 thinned notes + step log (`e70_trig_step`) | 47.5 % | 42 % | 20 % | 55 % | 63 % | 57 % |

| Paired difference (videos resampled) | difference | 95 % interval | robust |
|---|---|---|---|
| hint + steps − plain + steps (primary) | −2.5 | −7.8 … +2.3 | no |
| hint − plain (no step log) | +2.6 | −1.4 … +6.5 | no |
| fresh plain + steps − E70 thinned + steps | +2.9 | −1.3 … +7.4 | no |

Reading: the hint does change the observer. Of 519 calls, only 79 give the same text in both arms and 257 the same action
(objective count over the saved outputs). But the notes are not better for the memory. Without the step log the hint is
slightly ahead (order 34 → 43 %; not because it names steps more often: ACTION lines with a step word 148 vs 144 of
519), but once the step log sits next to the notes
that information is already there, and the hinted notes cost *when* and order. K1 is better given to K2 as its own
dated track (E70) than pushed into the observer's prompt. The step log again adds ~10 points to fresh notes
(40.4 → 50.4 %), as in E70. The prototype keeps the plain prompt. Same-recipe caveat as E75.

## E75 — End to end: K2's memory from the live prototype's own output (pre-registered 2026-11-19, before running; GPU)

**Why.** E70 simulated the prototype's memory offline (dense notes thinned by E66's schedule plus the offline online-tracker log). The
live prototype (E68, E69) makes its own notes on whatever frame is latest when the observer is free, and its own steps (with pair
fallbacks). Does the memory it actually produces score as the simulation did?
**Design** (`scripts/queue_week19.sh`, `scripts/e75_live_memory.py`). `proto_live.py` with E68's design (three heads, pair
while the observer runs, observer at step changes or after 32 s) on the four shortest dev videos, whole: 22_30, 22_41, 22_37,
22_26 (≈ 35 min live). Its notes go into K2 v3's memory builder, and its per-second steps become the `step` track (as E70).
Same local 9B reader, on those videos' questions. Live timing per video in `results/e75_live_{v}.md`. Comparison in
`results/understanding/e75_compare.md`. Caveat: four videos, one recipe family (22_*). The live observer's first frame is
the video's first second, not the dense run's gated frames.
**Rule (fixed before).** The live memory is as good as the simulation if its understanding, pooled over the four videos, is
≥ offline E70 (`e70_trig_step`) on the same videos − 8 points. Each video's live timing is also reported against E68's rule.

**Result (2026-11-19): met (live 47.3 % vs simulation 50.1 %, −2.8). Live timing: met on 2 of 4 videos, narrowly missed on 2.**
(`results/understanding/e75_compare.md`, `results/e75_live_{22_30,22_41,22_37,22_26}.md`, `results/runs/e75_live/`, `data/runs/queue_week19.log`.)

| Memory (22_30, 22_41, 22_37, 22_26; 197 questions) | Understanding | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) |
|---|---|---|---|---|---|---|
| **live prototype (E75)** | **47.3 %** | 50.0 % | 9.4 % | 53.1 % | 67.5 % | 56.5 % |
| offline sparse + steps (E70) | 50.1 % | 48.9 % | 18.8 % | 56.2 % | 70.0 % | 56.5 % |
| offline sparse (E66) | 41.8 % | 51.1 % | 3.1 % | 40.6 % | 57.5 % | 56.5 % |
| offline dense (dev38_clean) | 44.1 % | 39.4 % | 28.1 % | 59.4 % | 52.5 % | 41.3 % |

| Live timing (whole video) | agreement (≥ 90 %) | tracker p95 / max (≤ 1.5 / 5 s) | note p95 (≤ 6 s) | notes | E68 rule |
|---|---|---|---|---|---|
| 22_30 (472 s) | 89.6 % ✗ | 1.40 / 1.69 s | 4.58 s | 27 | not met (agreement) |
| 22_41 (509 s) | 95.1 % | 1.24 / 1.75 s | 4.74 s | 25 | met |
| 22_37 (561 s) | 98.4 % | 1.14 / 1.69 s | 4.75 s | 27 | met |
| 22_26 (575 s) | 92.3 % | 1.54 ✗ / 1.76 s | 4.74 s | 39 | not met (p95) |

Reading: the prototype's own output gives K2 a memory about as good as the simulation and above the dense K2 on these
videos (small set; the order of runs differs from the 14-video one). *When* ±10 s is the part that drops live
(18.8 → 9.4 %). The two timing misses are within 0.4 points and 0.04 s of the bars. Both are on videos with many step changes, where
more seconds fall back to the pair. Caveat for E70–E75: the step heads are trained on other recordings of the *same two recipes*
(leave one video out). A new recipe needs examples of its own, as E39 found for verbs (FU10 / K1-lite).

## E74 — The step log from the lag-32 s tracker (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E70 used the online tracker (54 % of K1-step calls right). Memory is about the past, so it can be revised: the
lag-32 s tracker is more accurate (≈ 70 % right, E56) and costs nothing live except a 32 s delay on the log.
**Design** (`scripts/e70_steps.py` with `E70_LAG=32`; γ from `e57_e56b_lag32_wide_gamma.json`). Otherwise as E70: runs
`e74_trig_lag` (E66's sparse memory) and `e74_dense_lag`. There are 122 step segments vs 234 online (fewer flickers). Then E73's
paired bootstrap on (E74 sparse − E70 sparse), (E74 dense − E70 dense) and (E74 sparse − dense), in `results/understanding/e74_paired.md`.
**Rule (fixed before).** The lag-32 log is better if E74 sparse − E70 sparse > 0 with a 95 % interval excluding 0 (primary,
the prototype's memory). Dense is reported the same way.

**Result (2026-11-19): not met. The more accurate tracker does not give a better memory.**
(`results/runs/e74_{trig,dense}_lag/understanding.Lqwen359bmlx4bit.md`, `results/understanding/e74_paired.md`, `data/runs/queue_week18.log`.)

| Memory | online steps (E70) | lag-32 s steps (E74) | difference (95 % interval, videos) | When ±10 s (E70 / E74) | Order (E70 / E74) | Says unknown (E70 / E74) |
|---|---|---|---|---|---|---|
| sparse | 47.5 % | 45.9 % | −1.6 (−6.2 … +3.1) | 19.8 / 16.2 % | 55.4 / 62.5 % | 29 / 29 % |
| dense | 56.4 % | 54.4 % | −2.0 (−4.9 … +0.4) | 30.6 / 27.9 % | 75.0 / 72.3 % | 22 / 18 % |

Reading: the lag-32 log names the steps better (E56: ≈ 70 vs 54 % right) but has half as many segments (122 vs 234). The
memory does not gain from it, and timing is slightly worse. The memory gain comes from dated anchors, not from step-name accuracy.
The prototype keeps the online log (no 32 s wait). Next: E75, the end-to-end check, with K2's memory built from what the live
prototype actually produced.

## E73 — Paired video bootstrap of the memory differences (pre-registered 2026-11-19, before running; CPU)

**Why.** E72: the local reader is deterministic, so the ±8 "reader noise" bars of E65–E71 come from another reader. The
uncertainty that matters is which videos are in the set.
**Design** (`scripts/e73_paired.py`, no new reads). For each pair of runs, the same 10,000 resamples of the 14 dev videos
(seed 0) score both, from the cached answers, giving a 95 % interval of the difference. Pairs: E70 dense vs dense, vs E71 shifted;
E70 sparse vs sparse, vs E71 shifted, vs dense; E66 vs E65 s25; E65 s25 vs dense.
**Rule (fixed before).** A difference is robust if its 95 % interval excludes 0. Earlier verdicts stand as ruled; this
says which ones the 14 videos support.

**Result (2026-11-19).** (`results/understanding/e73_paired.md`.)

| A − B | difference | 95 % interval (videos) | robust |
|---|---|---|---|
| E70 dense + steps − dense | +10.6 | +1.5 … +22.4 | yes |
| E70 dense + steps − E71 shifted | +15.8 | +8.2 … +25.2 | yes |
| E70 sparse + steps − E66 sparse | +9.1 | +1.7 … +17.6 | yes |
| E70 sparse + steps − E71 sparse shifted | +4.5 | −0.7 … +8.9 | no |
| E70 sparse + steps − dense (no steps) | +1.6 | −6.7 … +12.0 | no (≈ the dense level) |
| E66 triggered − E65 clock (25 s) | +2.6 | −6.1 … +11.2 | no |
| E65 clock 25 s − dense | −10.0 | −20.7 … +2.6 | no |

Reading: E70's gains hold across videos, on both memories and against the dense control. The sparse memory with steps
is indistinguishable from the dense one. Triggering the observer (E66) and the clock-25 s loss (E65) are within the
videos' spread. What the 14 videos support is that the tracker's dated steps help K2's memory.

## E72 — A second read of E70's dense pair (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E70's dense gain (+10.6) and E71's control rest on one read each, and the reader is not repeatable (E29: ±8).
**Design** (`scripts/queue_week17.sh`). `k2 understand --passes 2` on `dev38_clean` and `e70_dense_step`: pass 1 is the
cached read, pass 2 an independent one; the single-pass files are kept as `*.pass1.{md,json}`.
**Rule (fixed before).** E70's dense gain is replicated if the pass-2 difference (e70_dense_step − dev38_clean) ≥ +8 and the
two-pass mean difference ≥ +8.

**Result (2026-11-19): met as written (+10.6 on both passes), but uninformative.** The local reader runs at temperature 0
(`config/understanding.yaml`), and pass 2 gave the same answers as pass 1 on every question checked (229 / 229 over 3 videos per run;
the per-pass understanding is identical: 45.8 / 45.8 %, 56.4 / 56.4 %). E29's ±8 was the API reader's pass-to-pass noise. With this
reader, re-reading measures nothing, and the uncertainty that matters is across videos. That is E73.
(`results/runs/{dev38_clean,e70_dense_step}/understanding.Lqwen359bmlx4bit.md`, single-pass files `*.pass1.*`, `data/runs/queue_week17.log`.)

## E71 — Control: the step log with wrong times (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E70: the tracker's step log adds +9 (sparse) and +11 (dense) points to K2's memory. Is that the tracker's *timing*,
or only the egg-step words, which a reader can use to match question phrasing whatever the times?
**Design** (`scripts/e70_steps.py` with `E70_SHIFT=1`). The same step segments with every start moved by half the video,
wrapping round, so the words are the same and the times are wrong. Runs `e71_dense_shift` and `e71_trig_shift`, same reader and questions.
**Rule (fixed before).** The gain is the tracker's timing if E70's arm − its shifted control ≥ 8 points (reader noise) on
the dense memory (56.4 % → shifted ≤ 48.4 %). The sparse arm is reported the same way. If the shifted control keeps
most of the gain, E70 is a wording effect and is reported as such, not as fusion.

**Result (2026-11-19): met on the dense memory (timing); not decisive on the sparse one.**
(`results/runs/e71_{dense,trig}_shift/understanding.Lqwen359bmlx4bit.md`, `data/runs/queue_week16.log`.)

| Memory | no steps | + tracker steps (E70) | + steps at wrong times (E71) | E70 − E71 | When ±10 s (no / E70 / E71) | median when error (no / E70 / E71) |
|---|---|---|---|---|---|---|
| dense | 45.8 % | 56.4 % | 40.6 % | **+15.8** (≥ 8 ✓) | 18.9 / 30.6 / 15.3 % | 26 / 17 / 54 s |
| sparse | 38.4 % | 47.5 % | 43.0 % | +4.5 (< 8) | 6.3 / 19.8 / 6.3 % | 25 / 13 / 60 s |

Reading: on the dense memory, wrong times do worse than no steps at all (−5), so the gain is the tracker's timing. *When*
answers depend on the times in both memories: with wrong times they fall back to the no-step level, and the median error
doubles. On the sparse memory the wrongly-timed words still add +4.6, mostly order (38 → 62 %). A half-video shift keeps
each half's internal order, so order questions within a half can still come out right. That arm cannot separate timing from
wording. The claim stays as E70 stated it, with the timing part confirmed on the dense memory. Next: E72, a second read of
the dense pair to measure the reader's own noise on this difference.

## E70 — The robust tracker's step log in K2's memory (pre-registered 2026-11-19, before running; GPU reader)

> **Restated 2026-11-20 (E81–E83):** these scores use the batched read, which leaks answers across questions. One question per call, the sparse step-log gain is +2.5 (not robust); only *when* ±10 s holds (+6.3, robust). Dense arm (E84): +2.1 (not robust); *now* +9.0 (model-judged) and *when* +7.2 hold (robust).

**Why.** E66: at the 25 s budget, K2 holds 38 % understanding and *when* answers stay low (6 %), since few notes are left to
date anything. The live prototype (E68, E69) already has a dated step log from the tracker every second. K1 × K2 fusion
in the memory itself: does writing that log into K2's memory bring back what the sparse observer loses?
**Design** (`scripts/e70_steps.py`, offline, no VLM calls). Add a `step` track to each video's memory: the online
three-head tracker's (lag 0, E56b γ, lovo heads) K1 steps, merged into segments, `other` left out, in plain words
("[01:05–01:40] STEP: cracking eggs"). Same local 9B reader, same 618 dev questions. Arms: `e70_trig_step` (E66's
memory + steps, primary) and `e70_dense_step` (dev38_clean + steps, for reading: does the tracker add to the dense K2?).
234 step segments over the 14 videos. Caveat: the steps cover only the 7 egg steps; most questions name other steps
(chopping, adding milk, …). The track can also mislead where the tracker is wrong.
**Rule (fixed before).** The step log restores K2's memory at the sparse budget if `e70_trig_step` understanding ≥ 46 %
(E66 + 8, the reader noise, which equals the dense level) and `now` ≥ 36 %. Secondary: When ±10 s ≥ 10 %.

**Result (2026-11-19): met (primary and secondary). The dense reading arm also rises, by 10.6 points.**
(`results/runs/e70_{trig,dense}_step/understanding.Lqwen359bmlx4bit.md`, `data/runs/queue_week15.log`.)

| Memory (9B local reader, 618 dev questions) | Understanding (95 % CI) | Now | When ±10 s | ±30 s | median error | Order | Presence (bal.) | Error events (bal.) | Says unknown |
|---|---|---|---|---|---|---|---|---|---|
| dev38_clean (dense notes) | 45.8 % (35–55) | 46.0 % | 18.9 % | 31.5 % | 26 s | 60.7 % | 53.6 % | 50.0 % | 32 % |
| e66_trig (sparse notes) | 38.4 % (32–46) | 38.2 % | 6.3 % | 11.7 % | 25 s | 38.4 % | 60.0 % | 48.9 % | 36 % |
| **e70_trig_step (sparse + tracker steps)** | **47.5 % (41–54)** | 41.9 % | 19.8 % | 30.6 % | 13 s | 55.4 % | 62.9 % | 57.4 % | 29 % |
| e70_dense_step (dense + tracker steps, reading) | 56.4 % (52–61) | 48.8 % | 30.6 % | 52.3 % | 17 s | 75.0 % | 65.0 % | 62.8 % | 22 % |

Reading: writing the tracker's dated steps into K2's memory gives back what the sparse observer loses: +9.1 points,
with *when* and order back to the dense level. On the dense memory it adds +10.6. Every component rises, most of all timing
(±30 s: 31 → 52 %) and order (61 → 75 %). This happens even though the track names only the 7 egg steps. Likely reasons: the dated
egg steps anchor the notes around them, and the reader answers less often "unknown" (32 → 22 %). The dense arm was for
reading only, so its gain is not a claim until E71's control. One check that matters: the heads are leave-one-video-out, so no
video's steps saw its own labels. Claim → blind author page `results/understanding/e70_review.html` (38 `now` moments where
sparse vs sparse + steps answer differently; the annotation is the third option), AUTHOR_REVIEW.md §9.
Next: E71, the same step track with wrong times. Is the gain the steps' timing or just their words?

## E69 — E68's prototype on two more videos, 600 s (pre-registered 2026-11-19, before running; GPU)

**Why.** E68 is met on one video for 300 s. Does it hold on another recipe and over a longer run, as the step-change rate
and the observer's load vary?
**Design.** `scripts/queue_week14.sh`: `proto_live.py` with `PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1` on 22_2 and
16_40, first 600 s each. The floor is fixed at 32 s for both (not E66's per-video budget). Outputs
`results/e69_live_{22_2,16_40}.md`, `data/e62/{v}_deg_3h_trig32.jsonl`, `data/runs/e69_{v}.log`.
**Rule (fixed before).** E68's rule must be met on both videos: agreement ≥ 90 %, tracker p95 ≤ 1.5 s and max ≤ 5 s, note
p95 ≤ 6.0 s.

**Result (2026-11-19): met on both.** (`results/e69_live_{22_2,16_40}.md`, `data/runs/queue_week14.log`.)

| Video (600 s) | live vs three-head offline | tracker delay: median / p95 / max | note delay: median / p95 | notes (at step changes) | seconds on the pair |
|---|---|---|---|---|---|
| 22_2 | 94.5 % | 0.87 / 1.38 / 1.76 s | 4.40 / 4.64 s | 34 (22) | 124 (21 %) |
| 16_40 | 98.5 % | 0.87 / 1.16 / 2.88 s | 4.42 / 4.76 s | 24 (8) | 86 (14 %) |

Reading: E68's design holds on three videos and two recipes, so the Mac prototype can run the robust tracker and K2's observer
together. 22_2 changes step often (22 triggered notes in 10 min), so it spends 21 % of seconds on the pair and agreement is lowest (94.5 %).
Timing only, so no blind page. What remains is the memory cost of the sparse observer (E65, E66), which E70 addresses.

## E68 — Drop to the cheap pair while the observer runs, live (pre-registered 2026-11-19, before running; GPU)

**Why.** E67: with three heads, each triggered observer call puts the tracker about 5 s behind. Leaving out Qwen3-VL-Embedding (551 of
878 ms) while the observer runs should free the GPU for it.
**Design.** `scripts/proto_live.py` with `PROTO_HEADS=3 PROTO_TRIG=32 PROTO_DEGRADE=1`, 16_3, 300 s. While an observer call
is running, the tracker's frame goes through SigLIP 2 + DINOv2 only, fused with E57's online γ for the pair. Otherwise it runs all three
heads with E56b's γ. It is the same online DAG tracker throughout. The offline reference is still the three heads, so
agreement can drop for that reason.
**Rule (fixed before).** Live if: agreement with the three-head offline ≥ 90 %; tracker delay p95 ≤ 1.5 s and max ≤ 5 s;
observer note p95 ≤ 6.0 s. Outputs `results/e62_live_deg_3h_trig32.md`, `data/e62/16_3_deg_3h_trig32.jsonl`.

**Result (2026-11-19): met.** (`results/e62_live_deg_3h_trig32.md`, `data/runs/e68.log`.)

| Measure (16_3, 300 s) | Value | Rule |
|---|---|---|
| live vs three-head offline step | 99.3 % | ≥ 90 % ✓ |
| tracker delay: median / p95 / max | 0.86 / 1.15 / 1.71 s | p95 ≤ 1.5 ✓, max ≤ 5 ✓ |
| … seconds on the pair (41 of 300): median / max | 1.11 / 1.71 s | – |
| … seconds on three heads: median / p95 | 0.86 / 0.93 s | – |
| observer note delay: median / p95 (13 notes, 5 at step changes) | 3.68 / 4.41 s | p95 ≤ 6.0 ✓ |

Reading: on 16_3 the robust tracker and K2's observer now run together live on the Mac. About 14 % of seconds fall back to the pair,
and the calls are nearly unchanged (99.3 %). The step quality is the offline three-head result (E56b, E63; blind page `e56b_review.html`).
This result is timing only and objective, so it gets no new blind page. It is one video and 300 s; E69 repeats it on two more videos for 600 s each.

## E67 — Robust tracker + triggered observer, live (pre-registered 2026-11-19, before running; GPU)

**Why.** E66: K2's memory at the 25 s budget clears E65's bar when the observer is called at the tracker's step changes.
E64: three heads + an observer every 4 s cannot keep up. Does the triggered schedule run live on the Mac?
**Design.** `scripts/proto_live.py` with `PROTO_HEADS=3 PROTO_TRIG=32` on 16_3, first 300 s (as E64). The observer thread is
woken by the main loop at each change of the online tracker's step (≥ 3 s after the last call) or after 32 s without a call.
32 s is E66's floor for 16_3. A trigger that comes while the observer is busy is served on the latest frame when it is free.
The tracker is expected to fall behind during each call (≈ 3 s shared) and catch up in the ≈ 0.13 s spare per second.
**Rule (fixed before).** Live if: agreement with offline ≥ 95 %; tracker delay p95 ≤ 2.0 s, max ≤ 10 s, and median over the
last 60 s ≤ 1.0 s (no growing backlog); observer note p95 ≤ 6.0 s after its frame. Outputs `results/e62_live_3h_trig32.md`,
`data/e62/16_3_3h_trig32.jsonl`.

**Result (2026-11-19): not met.** Steps are faithful and the backlog stays bounded, but the delays are over the limits.
(`results/e62_live_3h_trig32.md`, `data/runs/e67.log`.)

| Measure (16_3, 300 s) | Value | Rule |
|---|---|---|
| live vs offline step | 100 % | ≥ 95 % ✓ |
| tracker delay: median / p95 / max / last-60 s median | 1.39 / 5.34 / 6.46 / 0.88 s | p95 ≤ 2.0 ✗, max ≤ 10 ✓, last-60 ≤ 1.0 ✓ |
| observer note delay: median / p95 (13 notes, 5 at step changes) | 4.87 / 7.24 s | p95 ≤ 6.0 ✗ |

Reading: no runaway, unlike E64's 133 s backlog. Each call costs the tracker about 5 s of lag, and with only about 0.13 s spare per second it
needs about 30 s to catch up, which is about the length of the floor. With three heads, the Mac has no room for the observer. Next: E68, where the tracker
drops to the cheap pair while the observer runs.

## E66 — Observer called on the tracker's step changes, at E65's 25 s budget (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E65: a note every 25 s costs K2 about 10 points of understanding, and nearly all its *when* answers. The robust tracker
already knows *when* something changes, and calling the observer at those moments may keep the timing at the same cost.
**Design** (`scripts/e66_triggered.py`, offline, no VLM calls). Tracker: three-head late fusion with E56b's online γ, FU9's
online DAG tracker (lag 0, causal). From `dev38_clean`, keep a call if it is the first one at or after a change of the
tracker's step (≥ 3 s after the last kept call), or if none was kept in the last F s (a causal clock floor). Per video,
F is the smallest whole second that keeps the count within e65_s25's for that video. If the triggers alone exceed that
count, the 3 s minimum gap is raised first (22_26: 10 s, 22_30: 8 s). Build check: 519 calls kept vs e65_s25's 521. Floors
are 31–88 s. Run `e66_trig`, with the same local 9B reader on the same 618 dev questions. The budget-matching F uses each
video's call count, a cost knob and not a tuned score. Same caveat as E65: the notes are the dense run's.
**Rule (fixed before).** E65's bar: understanding ≥ 38 % and `now` ≥ 36 %. Secondary, for the claim that triggering restores
timing: When ±10 s ≥ 10 % (e65_s25 0 %, dense 19 %). If met, the prototype can pair the robust tracker with a triggered
observer; it then needs a live check (as E64) before any claim about the prototype.

**Result (2026-11-19): primary met by 0.4 points (understanding 38.4 %, `now` 38.2 %); secondary not met (When ±10 s 6.3 % < 10 %).**
(`results/runs/e66_trig/understanding.Lqwen359bmlx4bit.md`, `data/runs/queue_week13.log`, `data/runs/e66_trig/meta.json`.)

| Run (9B local reader, 618 dev questions) | calls | Understanding (95 % CI) | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) | Says unknown |
|---|---|---|---|---|---|---|---|---|
| dev38_clean (dense) | 2759 | 46 % (35–55) | 46 % | 19 % | 61 % | 54 % | 50 % | 32 % |
| e65_s25 (clock, ≥ 25 s) | 521 | 35.8 % (31–42) | 36.3 % | 0 % | 40 % | 58 % | 45 % | 40 % |
| **e66_trig (step changes + floor)** | 519 | **38.4 % (32–46)** | 38.2 % | 6.3 % | 38 % | 60 % | 49 % | 36 % |

Reading: same budget, +2.6 points over the clock. That is inside the reader's noise (±8, E29), so it is no claimed gain and
gets no blind page. It does clear E65's bar, which the clock did not. Triggering brings back some timing answers (0 → 6 %, 32 % right when
answered) but not the dense run's 19 %. The long clock floors (31–88 s) leave gaps where nothing is noted. Next: E67, the live check
the rule asks for.

## E65 — How much understanding does K2 keep with a sparse observer? (pre-registered 2026-11-19, before running; GPU reader)

**Why.** E64: beside the robust three-head tracker (≈ 0.87 s per second) only ≈ 0.13 s per second is left. An observer call
(≈ 3 s when shared) fits about once every 25 s. Does K2's memory still answer the questions at that rate?
**Design** (`scripts/e65_sparse.py`, offline, no VLM calls). From K2 v3's `dev38_clean` notes, keep a call only if it is ≥ N s
after the last kept one (N = 25, primary; N = 12, for the curve), rebuild the memory with K2 v3's code (`memory.build`), and
answer the frozen 618 dev questions with the local 9B reader (`k2 understand`, as E50). Runs `e65_s25`, `e65_s12`. Caveat: a
real sparse run would also change the anchored prompt's item menu (built from earlier notes); thinning keeps the dense
run's notes.
**Rule (fixed before).** Reference `dev38_clean` with the same reader: understanding 46 %, `now` 46 % (E50's fresh read: 46 / 46).
The 25 s observer is *not detectably worse* if understanding ≥ 38 % (−8, E29's reader noise) and `now` ≥ 36 % (−10). Otherwise
the robust tracker costs K2's memory, and the prototype choice (E64) is a trade the author makes with these numbers.

**Result (2026-11-19): not met (understanding 36 % < 38 %; `now` 36 %, exactly at its bar).** A note every 25 s costs K2
about 10 points of memory. Most of the loss is in *when* questions (±10 s: 19 % → 0 %) and order (61 % → 40 %). The 12 s curve point is within
the reader noise of the dense run. (`results/runs/e65_s{25,12}/understanding.Lqwen359bmlx4bit.md`, `data/runs/queue_week12.log`.)

| Run (9B local reader, 618 dev questions) | calls kept | Understanding (95 % CI) | Now | When ±10 s | Order | Presence (bal.) | Error events (bal.) | Says unknown |
|---|---|---|---|---|---|---|---|---|
| dev38_clean (dense, reference) | 2759 (100 %) | 46 % (35–55) | 46 % | 19 % | 61 % | 54 % | 50 % | 32 % |
| e65_s12 (≥ 12 s apart) | 967 (35 %) | 44 % (38–49) | 40 % | 5 % | 54 % | 64 % | 57 % | 28 % |
| **e65_s25 (≥ 25 s apart)** | 521 (19 %) | **36 % (31–42)** | 36 % | 0 % | 40 % | 58 % | 45 % | 40 % |

Reading: with a note every 12 s, K2 loses almost nothing within the noise. Presence and error events even rise, probably
because there are fewer false "yes" answers (36 % → 13 %); the reader noise is ±8. Timing is what goes. On this Mac, the
robust tracker beside an observer that fits only every 25 s would cost K2 its *when* answers. Next: E66, where the
observer is called when the tracker's step changes rather than on a clock, within the same budget.


## E64 — The robust tracker (three heads) live (pre-registered 2026-11-19, before running; GPU)

**Why.** E63: only the three-head fusion's gain is robust, but it needs Qwen3-VL-Embedding-2B too (≈ 878 ms per frame alone,
before the observer). E62 measured the cheap pair live. This measures the robust tracker the same way.
**Design.** `scripts/proto_live.py` with `PROTO_HEADS=3` (adds Qwen3-VL-Embedding-2B, sentence-transformers fp16 MPS, as E44c;
γ = E56b's online γ for `e54_late3`; offline reference `data/e44_post/e54_late3`), 16_3, first 300 s. Arms: (a) with K2's
observer every 4 s (as E62); (b) without the observer (`PROTO_OBS=0`). Stored Qwen features come from frames up to 0.6 s
away from the live ones (E45), so agreement may be below 100 % for that reason alone.
**Rule (fixed before).** As E62: faithful and live if agreement ≥ 95 %, tracker p95 ≤ 1.0 s, and (arm a) observer p95 ≤ 4.0 s.

**Result (2026-11-19): (b) met, (a) not met. The robust tracker runs live alone, not beside the observer.**
(`results/e62_live_3h.md`, `results/e62_live_3h_noobs.md`, `data/runs/e64{a,b}.log`.)

| Arm (16_3, 300 s) | live vs offline | tracker delay: median / p95 / max | observer note delay: median / p95 |
|---|---|---|---|
| (a) three heads + observer every 4 s | 100 % | 66.0 / 128.0 / 133.6 s (grows without bound) | 66.1 / 130.0 s (84 notes) |
| (b) three heads, no observer | 100 % | 0.87 / 0.89 / 0.93 s | – |

Reading: alone, the three encoders take ≈ 0.87 s per second, so the robust tracker keeps up. Add the 4B observer and each
second costs ≈ 1.45 s. The backlog grows by about 0.45 s per second, so after 5 min the system is over 2 min behind. This is
not usable. On this Mac the prototype must choose between the robust tracker (E63) and K2's observer notes (the memory /
questions of K2 v3), or run the observer far less often. The live system with both is: cheap pair + observer (E62,
1.4 s / 4.7 s, pair's gain not robust), or three heads with no observer. Agreement is 100 % in both arms, even with Qwen
frames up to 0.6 s apart. A stronger machine would remove the choice; the author's mandate is Mac-only.


## E63 — How solid are the matched-false-step gains? A video bootstrap (pre-registered 2026-11-19, before running; CPU)

**Why.** E56 / E56b / E57 / E59 rest on 485 K1-step calls in 14 videos, and calls within a video are not independent. A
video-level bootstrap gives the spread a reader should expect from a different 14 videos of the same two recipes.
**Design** (`scripts/fusion/e63_bootstrap.py`). Per video, the matched-γ outcomes already chosen leave one out (re-computed
exactly as `e56_matched.py`, online and lag 32): K1-step calls right, false steps. 10,000 resamples of the 14 videos with
replacement (seed 0); for each head pair, the difference in pooled K1-step calls right. Pairs: E57 pair − SigLIP 2, three heads
− SigLIP 2, E59 − three heads, E59 − pair. Also: in how many of the 14 videos the pair beats SigLIP 2.
**Rule (fixed before).** A gain is *robust* if its 95 % bootstrap interval excludes 0. This does not change any adopted / not
adopted verdict; it says how much weight each can carry in the thesis.

**Result (2026-11-19): the three-head gain is robust; the cheap pair's is not.** (`results/fusion/e63_bootstrap.md`; the pooled
numbers reproduce E57 / E59 exactly.)

| Difference in K1-step calls right (points) | online: pooled, 95 % interval, videos better / worse / tied | lag 32 s: pooled, 95 % interval, videos b / w / t |
|---|---|---|
| pair (E57) − SigLIP 2 | +7.8, −0.4 … +18.8, 7 / 3 / 4 — **not robust** | +7.0, −1.5 … +17.6, 8 / 3 / 3 — **not robust** |
| three heads (E54) − SigLIP 2 | +8.9, +1.6 … +19.4, 7 / 3 / 4 — robust | +12.6, +5.8 … +22.5, 9 / 1 / 4 — robust |
| E59 − three heads | +2.1, −1.6 … +5.6, 6 / 2 / 6 — not robust | +0.2, −5.4 … +5.2 — not robust |
| E59 − pair | +3.1, +0.7 … +5.9, 8 / 1 / 5 — robust | +5.8, +1.9 … +9.9, 6 / 2 / 6 — robust |

Reading: a few videos carry most of the pair's gain over SigLIP 2. With a different 14 videos it could be near zero. The
three heads (SigLIP 2 + DINOv2 + Qwen3-VL-emb) are better than SigLIP 2 in a way that survives resampling, and E59 (same
encoders, K1 frames for *which*) is robustly better than the pair. So the thesis can claim that fusing three encoders helps,
at matched false steps. It should not claim that the cheap pair does. E57's verdict stands as run (its rule did not ask
for robustness), but the prototype recommendation changes. Where the GPU budget allows, use the three heads (or E59), and
treat the pair as the fallback when the observer must run alongside (E61 / E62). The intervals are wide because there are 14
videos. Only the final evaluation's unseen videos can narrow them.


## E62 — A paced live prototype: tracker every second, observer every 4 s (pre-registered 2026-11-19, before running; GPU)

**Why.** E57 picked the live tracker and E61 measured contention with replays that were not paced. The prototype must run
on the wall clock, as the glasses would: one frame per second into the encoder pair and the online tracker, and the
observer on the latest frame every 4 s. It must give the same step calls as the offline computation, so that every dev
number so far describes what the prototype would do.
**Design** (`scripts/proto_live.py`, video 16_3, first 300 s). Frames at 1 fps, paced to wall-clock seconds. Per frame:
SigLIP 2 + DINOv2 (MPS) → FU9's logistic heads trained on the other 13 dev videos → late fusion (normalised geometric
mean) → `other` × γ (E57's online γ for 16_3) → one forward step of FU9's online DAG tracker → current step. A thread runs
K2 v3's observer (Qwen3.5 4B MLX, `food_any`) on the latest frame every 4 s of wall clock. Log per second: the step, its
delay after the frame's wall time, and each observer note with its delay. Reference: the offline pipeline on the stored
features (`data/e44_post/e57_sig_dino`, same γ, same tracker) on the same seconds.
**Rule (fixed before).** The prototype is faithful and live if (i) live and offline step calls agree on ≥ 95 % of seconds,
(ii) the tracker's update p95 ≤ 1.0 s after its frame, and (iii) the observer's note p95 ≤ 4.0 s after its frame.

**Result (2026-11-19): faithful, but not live within the limits; not met.** (`results/e62_live.md`, `data/e62/16_3.jsonl`
(not committed), `data/runs/e62.log`; 20 s smoke run first, nothing changed after it.)

| Measure (16_3, 300 s) | Value | Rule |
|---|---|---|
| live vs offline step, same second | 100 % of 300 s | ≥ 95 % ✓ |
| tracker update after its frame: median / p95 / max | 0.69 / 1.34 / 1.38 s (148 of 300 s over 1 s) | p95 ≤ 1.0 s ✗ |
| observer note after its frame: median / p95 (74 notes) | 3.97 / 4.71 s (35 over 4 s) | p95 ≤ 4.0 s ✗ |

Reading: the prototype computes exactly what the offline numbers describe, so E56–E60's dev results hold for it. On this 16 GB
Mac with both models on one GPU, one second of tracker work takes 0.7–1.4 s. The delay does not build up (max 1.38 s), so the
step shown is at most about 1.4 s old. The observer's note is about 4–5 s old when it arrives (gaps between notes: median 4.0,
p95 5.0 s). Ways to get under the limits, none tested: run the encoders every 2 s when the observer is busy, give the tracker
priority, or move the observer to 5 s. For a cooking assistant a step shown 1.4 s late is likely fine. Whether it is fine
is a judgement for the author's study design, not a number this test can give.


## E61 — Can the live pair and K2's observer share the Mac's GPU? (pre-registered 2026-11-19, before running; GPU)

**Why.** E57 picked SigLIP 2 + DINOv2 for the live tracker (≈ 326 ms per 1 fps frame, timed alone). The prototype also runs
K2 v3's observer (Qwen3.5 4B MLX, `food_any`, one call per 4 s, ≈ 2 s per call in dev38). Both on one GPU may slow each
other. The stored timings were measured one job at a time, so they cannot answer this.
**Design** (`scripts/e61_share.py`, video 16_3, first 300 s). Three arms run one after the other:
(1) observer alone: `k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any --videos 16_3 --max-seconds 300`
(run `e61_alone`); (2) encoders alone: SigLIP 2 + DINOv2 on the 1 fps frames, paced to one frame per wall-clock second (MPS);
(3) both at once (run `e61_shared` + the paced encoders, started together). Measures: observer per-call `ms` (median, p95);
encoders per-frame ms (median, p95) and the share of frames that start late (> 1 s behind the pace). This deliberately
runs two GPU jobs together; nothing else runs.
**Rule (fixed before).** The live pair and the observer can share the Mac if, in arm 3, encoder p95 ≤ 1000 ms *and* the
observer's median call time rises ≤ 25 % over arm 1. Otherwise the prototype must lower the observer's call rate or the
encoders' frame rate, and E61 reports by how much.

**Result (2026-11-19): not met as ruled, but both still fit their budgets.** (`results/e61_share.md`, `scripts/queue_week11.sh`,
`data/runs/e61_*.log`, runs `e61_alone` / `e61_shared`.)

| Arm | observer call ms: median / p95 (57 calls) | encoder pair ms per 1 fps frame: median / p95 | frames > 1 s behind the pace |
|---|---|---|---|
| observer alone | 2155 / 2622 | – | – |
| encoders alone | – | 330 / 341 | 0 % |
| both at once | 3005 / 3742 (+39 %) | 437 / 1045 | 0 % |

Reading: sharing costs the observer 39 % and gives the encoders a tail of slow frames (p95 just over a second). Both limits
were exceeded, so the rule is not met. Two facts soften it. `k2 run` replays as fast as it can, so the observer made its
calls back to back, a denser GPU load than live, where it calls once per 4 s. Even so, its p95 (3.7 s) stays inside the
4 s interval and the encoders never fell a second behind. So the prototype can run both. The cost is about 0.9 s more
latency per observer note. The tail can be removed by giving the encoders priority (skipping a frame when the previous one
is late) rather than lowering either rate. A paced, live-timed replay would measure the real overlap; that is not run here.


## E60 — The whether / which split at the pair's cost (pre-registered 2026-11-19, before running; CPU)

**Why.** E59's split nearly met its bar, but it needs Qwen3-VL-emb (≈ 551 ms / s). SigLIP 2 already runs in the live pair, and
E44 made two SigLIP 2 retrieval heads from it for free: (b) K1 example frames (class prototypes of the training videos'
frames), and (a) K1's step *phrases* through SigLIP 2's text tower (K1 as text, zero-shot).
**Design.** `E59_WHICH=<dir> E59_OUT=<dir>` in `scripts/fusion/e59_whether_which.py` (otherwise as E59: whether from the E57 pair,
which = geometric mean of the pair's and the retrieval head's step parts). Primary: frames `siglip2_so400m_b` → `e60_frames`;
second arm: phrases `siglip2_so400m_a` → `e60_text`. Scored by `E58=4` in `e56_matched.py` (E56b's procedure), online and lag 32.
**Rule (fixed before).** Same cost as the pair (≈ 326 ms / s), so the bar is the pair's online 53.4 % + 3: adopt an arm if
online matched K1-step calls right ≥ 56.4 % with false steps ≤ 12.0 %. If met: blind page before any claim.

**Result (2026-11-19): not met; small gains, K1's text as useful as its example frames.** (`results/fusion/e60_e56b_online.md`,
`e60_e56b_lag32_wide.md`, `data/runs/e60.log`.)

| Head (matched γ, ≈ 326 ms / s) | online: right / false | lag 32 s: right / false |
|---|---|---|
| SigLIP 2 + DINOv2 pair (E57) | 53.4 % (259 / 485) / 8.7 % | 64.3 % (312 / 485) / 11.3 % |
| which · SigLIP 2 frame prototypes | 53.8 % (261 / 485) / 8.6 % | 67.0 % (325 / 485) / 11.3 % |
| which · K1 phrases (SigLIP 2 text) | 54.6 % (265 / 485) / 8.2 % | 67.2 % (326 / 485) / 11.4 % |

Reading: at no extra encoder cost, K1's step phrases, used only for *which*, add +1.2 online and +2.9 lagged. That is below
the bar, so not adopted. Qwen3-VL's frame retrieval (E59) adds about twice as much at 2.7× the cost. For the thesis, K1 as
plain text, zero-shot, is as useful to the tracker as K1 indexed as example frames in the same encoder. K1's knowledge, not
the examples, carries the *which* signal.


## E59 — Whether from the classifiers, which from K1's example frames (pre-registered 2026-11-19, before running; CPU)

**Why.** E58b: the author's RAG head (E44c, K1 steps indexed as example frames in Qwen3-VL-Embedding space) names the right
step 66–70 % of the time on step moments, but cannot tell step moments from others. The classifier fusion (E57's
SigLIP 2 + DINOv2 pair) can. Splitting the two decisions uses each where it is strong. This is the author's RAG idea in a
role it can fill.
**Design** (`scripts/fusion/e59_whether_which.py`). Per second: P(other) from the E57 pair (`e57_sig_dino`). The step
distribution is the normalised geometric mean of the pair's step part and the RAG head's step part (`qwen3vl_emb2b_b`,
matched to SigLIP 2's seconds within 0.6 s), scaled by 1 − P(other). Written to `data/e44_post/e59_ww` and scored by
`E58=3` in `e56_matched.py`: E56b's procedure (γ grid 0.1–2, chosen leave one out), online and lag 32, with the pair and
the three-head late fusion as anchors.
**Rule (fixed before).** It needs Qwen3-VL-emb, so it costs what the three-head fusion costs (≈ 878 ms / s). It is adopted
only if online matched K1-step calls right ≥ 57.4 % (three heads 54.4 % + 3) with false steps ≤ 12.0 %. If met: blind page.

**Result (2026-11-19): not met, by 0.9 points; the best tracker so far, not adopted.** (`results/fusion/e59_e56b_online.md`,
`e59_e56b_lag32_wide.md`, `data/runs/e59.log`.)

| Head (matched γ) | ms / s | online: right / false | lag 32 s: right / false |
|---|---|---|---|
| SigLIP 2 + DINOv2 (E57) | 326 | 53.4 % (259 / 485) / 8.7 % | 64.3 % (312 / 485) / 11.3 % |
| three heads late (E54 / E56) | 878 | 54.4 % (264 / 485) / 8.2 % | 69.9 % (339 / 485) / 12.2 % |
| **whether pair × which pair · RAG (E59)** | 878 | **56.5 % (274 / 485) / 8.4 %** | **70.1 % (340 / 485) / 9.6 %** |

Reading: giving K1's example frames only the *which* decision works better than fusing the Qwen3-VL head into everything.
At the same cost it gives +2.1 online over the three heads and the same lagged accuracy at 2.6 points fewer false steps.
At γ = 1 it already gives 55.3 % / 7.4 % online. But the gain is below the pre-registered +3, so it stays a lead, not a
result. A confirmation would need new data (the test split stays closed), so it goes to the final evaluation as a
pre-named alternative beside E57's pair, not as the chosen tracker.


## E58b — Retrieval heads at matched false steps, wide γ grid (pre-registered 2026-11-19, before running; CPU)

**Why.** E58 could not match the eight retrieval heads: their `other` logit is on a different scale, so they need γ far
outside 0.1–2. Among them is the author's RAG idea (E44c: K1 steps indexed as example frames, `qwen3vl_emb2b_b`).
**Design.** `E58=2` in `scripts/fusion/e56_matched.py`: E58's procedure on the eight retrieval heads plus the two anchors,
γ on a log grid 10^−3 … 10^3 (25 points), chosen leave one out as before; online and lag 32.
**Rule (fixed before).** As E58: a retrieval head becomes a candidate only if online matched K1-step calls right ≥ 56.4 %
with false steps ≤ 12.0 %; a candidate needs its own confirmation and a blind page before any claim.

**Result (2026-11-19): no candidate; the retrieval heads do not separate step from non-step moments.**
(`results/fusion/e58b_e56b_online.md`, `e58b_e56b_lag32_wide.md`, `data/runs/e58b.log`.)
With the log grid every retrieval head could be swept across its whole range. None has a usable middle. The author's RAG
head (E44c, `qwen3vl_emb2b_b`), online, K1-step calls right / false steps as γ rises: 66.0 / 99.0 → 64.1 / 90.4 → 54.0 / 66.8 →
36.9 / 42.7 → 25.2 / 27.9 → 18.4 / 13.0 → 7.8 / 2.5 %. Its hits fall almost in proportion with its false alarms, so its 66 %
came from naming a step nearly everywhere, not from recognising step moments. Chosen γ lands at 7.8 % right online. SigLIP 2
prototypes (`siglip2_so400m_b`) behave the same (57.7 / 98.5 → 22.1 / 24.2 → 0 / 0). Which step the retrieval picks *given*
a step moment is good (66–70 %), but whether it is a step moment comes from the `other` decision, and nearest-example
retrieval cannot make that decision. The classifier heads (logistic on the same features) can. The anchors on the coarser
log grid score 1–2 points below their fine-grid values (52.2 / 62.7 % for the pair), as expected.
For the RAG idea this means retrieval is useful for *which* step, not *whether* a step is happening. A design that uses
the classifier fusion for whether and the K1 example frames for which is a separate test, not run here.


## E58 — Earlier heads re-scored at matched false steps (pre-registered 2026-11-19, before running; CPU)

**Why.** E56 showed that a single operating point hid a large gain. Several earlier heads were judged "not met" at their own
false-step rate: E44 / E44c retrieval (including the author's RAG idea, `qwen3vl_emb2b_b2`), E46 TCNs, E51 pooling, DINOv2
alone. Re-scoring them with the same yardstick is cheap (saved posteriors) and tells whether any verdict should change.
**Design.** `E58=1` in `scripts/fusion/e56_matched.py`: E56b's procedure (γ grid 0.1–2, chosen leave one out) on the saved
heads `lovo_dinov2_l14`, `lovo_qwen3vl_emb2b`, `tcn_siglip2_so400m`, `tcn_cat_sig_dino_qwen`, `siglip2_so400m_{a,b,c,b2}`,
`clip_l14_{b,b2}`, `qwen3vl_emb2b_{b,b2}`, `e51_seg`, `e51_smooth5`, with E57's pair and SigLIP 2 as anchors. Heads on Qwen's
time grid are matched to SigLIP 2's seconds within 0.6 s (as E45). Online (false steps ≤ 9.0 %) and lag 32 (≤ 11.4 %).
**Rule (fixed before).** This is a screen of 14 heads, so the bar is high: a head becomes a candidate only if online matched
K1-step calls right ≥ 56.4 % (E57's pair 53.4 % + 3) with false steps ≤ 12.0 %. A candidate needs its own pre-registered
confirmation and a blind page before any claim. Verdicts of the original experiments are not rewritten, only annotated.

**Result (2026-11-19): no candidate among the heads the grid could match; the retrieval heads were not matched.**
(`results/fusion/e58_e56b_online.md`, `e58_e56b_lag32_wide.md`, `data/runs/e58.log`.)

| Head (matched γ) | online right / false | lag 32 right / false |
|---|---|---|
| SigLIP 2 lovo (reference) | 45.6 % / 8.5 % | 57.3 % / 11.3 % |
| late SigLIP 2 + DINOv2 (E57, anchor) | 53.4 % / 8.7 % | 64.3 % / 11.3 % |
| DINOv2-L lovo | 44.7 % / 8.4 % | 55.5 % / 10.4 % |
| Qwen3-VL-emb lovo | 50.3 % / 8.5 % | 62.3 % / 11.5 % |
| TCN SigLIP 2 (E46) | 47.6 % / 8.8 % | 57.3 % / 11.0 % |
| TCN three encoders (E46) | 50.5 % / 9.4 % | 58.4 % / 11.8 % |
| E51 `seg` | 46.8 % / 10.4 % | 56.9 % / 11.6 % |
| E51 `smooth5` | 45.6 % / 8.3 % | 58.8 % / 11.4 % |

None reaches 56.4 % online; the verdicts of E46 and E51 stand. Qwen3-VL-emb alone is the best single head at matched rates
(62.3 % at lag 32, vs SigLIP 2's 57.3 %), which is why it helps the three-head fusion when lagged (E57).
The eight retrieval heads (E44 / E44c: `siglip2_so400m_{a,b,c,b2}`, `clip_l14_{b,b2}`, `qwen3vl_emb2b_{b,b2}`) sit at false-step
rates of 1–5 % or 92–99 % at γ = 1. The 0.1–2 grid cannot bring them to 9 %, so the fallback γ = 1 was used and their rows
are not a matched comparison. The prototype head `qwen3vl_emb2b_b`, the author's RAG idea (E44c), names 66.0 % of K1 steps
online but calls a step on 99 % of non-K1 calls. Whether it is strong at a matched rate is open: E58b.


## E57 — Does a cheap pair of heads keep the fusion gain? (pre-registered 2026-11-19, before running; CPU)

**Why.** E56 / E56b's late fusion needs three encoders per second. Their stored Mac timings (median ms per 1 fps frame, from
`data/emb1/*/…npz` `ms`): SigLIP 2 240, DINOv2-L 86, Qwen3-VL-Embedding-2B 551, total ≈ 878 ms. That leaves little of each
second for K2's observer VLM on the same GPU. SigLIP 2 + DINOv2 costs ≈ 326 ms.
**Design.** `scripts/fusion/e54_late.py` with `E54_ENCS` (encoders) and `E54_OUT` (output directory), unchanged otherwise:
late fusion of SigLIP 2 + DINOv2 (primary) and SigLIP 2 + Qwen3-VL (for reading), saved lovo heads reused. Scored by
`e56_matched.py` with the extra heads, online (E56B=1) and lag 32 (E56B=2), γ chosen exactly as E56b.
**Rule (fixed before).** The cheap pair is enough for the prototype if online matched K1-step calls right ≥ 50.4 % with false
steps ≤ 12.0 % (E56b's rule) *and* within 3 points of the three-head fusion's 54.4 %. Otherwise the prototype keeps three heads
and the observer's call rate is set by the remaining GPU time.

**Result (2026-11-19): met; the cheap pair is enough live.** (`results/fusion/e57_e56b_online.md`, `e57_e56b_lag32_wide.md`,
their `_gamma.json`, `data/runs/e57.log`.)

| Late fusion, matched γ | ms / 1 fps frame (Mac, sum of medians) | online: right / false steps | lag 32 s: right / false steps |
|---|---|---|---|
| SigLIP 2 alone (reference, + its γ) | 240 | 45.6 % (221 / 485) / 8.5 % | 57.3 % / 11.3 % |
| **SigLIP 2 + DINOv2 (E57, primary)** | **326** | **53.4 % (259 / 485) / 8.7 %** | 64.3 % (312 / 485) / 11.3 % |
| SigLIP 2 + Qwen3-VL (E57) | 791 | 50.9 % (247 / 485) / 9.2 % | 63.1 % / 12.1 % |
| all three (E56 / E56b) | 878 | 54.4 % (264 / 485) / 8.2 % | 69.9 % / 12.2 % |

(E63 later found the pair's gain over SigLIP 2 not robust to resampling videos; see E63.) Live, SigLIP 2 + DINOv2 is 1.0 point below all three heads at 37 % of the encoder time. With a 32 s lag the third head is
worth 5.6 points more. So the prototype's live tracker uses the pair, and Qwen3-VL is kept for offline / lagged use. DINOv2
adds more than Qwen3-VL at a sixth of its cost. Timings were measured separately while the Mac ran other jobs, so they
are indicative. There is no separate blind page: the pair's claim is the same kind as E56b's (same tracker, one head
fewer). Its page `e56b_review.html` checks the fused online tracker. If the author's labels disagree with the annotation
there, this result falls with it.


## E56b — Matched false steps for the live (online) tracker, and a wider γ grid (pre-registered 2026-11-19, before running; CPU)

**Why.** E56 is met at a 32 s lag, but the assistant speaks live. Its caveats (2) and (3): the joined head's γ sat at the
grid's edge, and the online tracker was not measured.
**Design.** `scripts/fusion/e56_matched.py` with `E56B=1`: FU9's DAG *online* (lag 0, β = 1), γ grid
{0.1, 0.15, 0.25, 0.35, 0.5, 0.7, 1, 1.4, 2}, γ chosen per held-out video on the other 13 at false steps ≤ 9.0 % (SigLIP 2's
online rate at γ = 1, FU9: 47.4 % right, 9.0 % false). Same three heads. Writes `results/fusion/e56b_online.md`.
**Rule (fixed before).** Online late fusion + γ is adopted if K1-step calls right ≥ 50.4 % (47.4 % + 3) with non-K1 given a
step ≤ 12.0 %. If SigLIP 2 + its own γ also reaches 50.4 %, the gain is γ's. The lag-32 grid extension is reported, not
re-ruled: E56's verdict stands as run.

**Result (2026-11-19): met, online too; credited to fusion (SigLIP 2 + its own γ: 45.6 %).** (`results/fusion/e56b_online.md`,
`e56b_online_gamma.json`; lag-32 wide grid `e56b_lag32_wide.md`; `data/runs/e56b.log`.)

| Head, DAG online (β = 1) | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 47.4 % / 9.0 % | 1.4 (0.7–1.4) | 45.6 % (221 / 485) | 8.5 % (114 / 1341) |
| joined features (E45) | 48.0 % / 6.0 % | 0.25 (0.25–0.5) | 52.0 % (252 / 485) | 8.6 % (115 / 1341) |
| **late fusion (E54)** | 52.0 % / 6.9 % | 0.7 (0.5–0.7) | **54.4 % (264 / 485)** | **8.2 % (110 / 1341)** |

Live, late fusion names the step on 54.4 % of K1-step calls against 47.4 % for FU9's SigLIP 2 tracker, with fewer false
steps (8.2 vs 9.0 %). The pooled curves keep the same order at every γ. Lag 32 s with the wider grid: late fusion
unchanged (69.9 %, γ 0.25–0.5, inside the old grid); joined features 65.6 % / 11.3 % (γ down to 0.15). So E56's edge
caveat costs that head only 0.4 points. Blind page for the online claim: `results/fusion/e56b_review.html` (35 clips
where the two *online* trackers disagree; `E56B=1 scripts/fusion/e56_review.py`), listed in AUTHOR_REVIEW §9.


## E56 — Fusion compared at matched false steps (pre-registered 2026-11-19, before running; CPU)

**Why.** Every fused head so far trades the same way: E45 joined features 61.2 % / 7.4 % false steps, E54 late fusion
61.0 % / 7.8 %, E55's verifier 56.3 % / 7.4 %, against SigLIP 2's 60.6 % / 11.4 %. The rule compares K1-step calls at
whatever false-step rate each head lands on. A head that is more cautious may be better at the *same* false-step rate,
which is how detectors are compared (operating points, not single numbers). A bias on the `other` evidence moves a head
along its curve at no cost.
**Design** (`scripts/fusion/e56_matched.py`). Heads: SigLIP 2 lovo (reference), E45's joined [SigLIP 2, DINOv2, Qwen3-VL]
lovo, E54's late fusion. Emission of `other` × γ, γ ∈ {0.25, 0.35, 0.5, 0.7, 1, 1.4, 2}, then FU9's DAG lag 32 s (β = 1).
Per held-out video, γ is chosen on the other 13 videos: highest K1-step calls right with false steps ≤ 11.4 % (SigLIP 2's
rate); γ = 1 if none qualifies.
**Rule (fixed before).** Adopt a fused head + γ if K1-step calls right ≥ 63.6 % with non-K1 given a step ≤ 14.4 %. If
SigLIP 2 + its own γ also reaches 63.6 %, the gain is credited to γ, not to fusion. If met: blind page before any claim.

**Result (2026-11-19): met, for both fused heads; credited to fusion (SigLIP 2 + its own γ: 57.3 %).**
(`results/fusion/e56_matched.md`, `results/fusion/e56_gamma.json`, `data/runs/e56.log`; re-run once to save the chosen γ,
output identical.)

| Head, DAG lag 32 s (β = 1) | γ = 1: right / false steps | chosen γ (median, range) | matched: K1-step calls right | matched: non-K1 given a step |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 60.6 % / 11.4 % | 1.2 (0.7–2.0) | 57.3 % (278 / 485) | 11.3 % (151 / 1341) |
| joined features (E45) | 61.2 % / 7.4 % | 0.25 (0.25–0.35) | 65.2 % (316 / 485) | 10.2 % (137 / 1341) |
| **late fusion (E54)** | 61.0 % / 7.8 % | 0.5 (0.25–0.5) | **69.9 % (339 / 485)** | **12.2 % (164 / 1341)** |

Pooled curves (all videos, for reading): at about 9.5 % false steps, late fusion gives 67.6 % (γ = 0.5) and SigLIP 2 about
56 %. At 12.5 %, late fusion gives 71.8 % (γ = 0.35) and SigLIP 2 62.1 % (γ = 0.7). Late fusion's curve lies above SigLIP 2's
everywhere on the grid.
Reading: E45 and E54 were not "no better". They were *more cautious*, and the single-number rule hid it. Compared at
the same false-step rate, three encoders' heads fused late name the current step on 9–12 more calls in 100 than SigLIP 2
alone. The lesson for the thesis: compare trackers on their right-call / false-step curves, not at one setting each.
**Caveats.** (1) The idea came after seeing E45 / E54 / E55 lower false steps, though the rule was fixed before this
run. (2) The joined head's γ sits at the grid's edge (0.25), so its number may be low. (3) Online (no lag) not measured.
(4) 14 dev videos, two recipes; the test split is untouched. (5) Objective against the annotation, hence the **blind
page** `results/fusion/e56_review.html` (32 clips where the two trackers disagree, annotation as the third hidden
option; `scripts/fusion/e56_review.py`), listed in AUTHOR_REVIEW §9. No claim until the author has checked it.


## E55 — A local VLM checks the tracker's least-sure calls (pre-registered 2026-11-19, before running; GPU, after E50)

**Why.** E51–E54 closed the decoder, self-training and encoder fusion. E54 found that the tracker's top marginal
ranks its own calls (AUROC 0.74), even though it is overconfident. A verifier is worth asking where the tracker is
least sure, and only there. Storks et al. [T114] have a VLM check procedure text against the frame, and K2's own
observer (Qwen3.5 4B) is already running on the Mac, so this costs no new model.
**Design** (`scripts/fusion/e55_verify.py`). Base: SigLIP 2 lovo head (`data/e44_post/lovo_siglip2_so400m`, E54) and
FU9's DAG lag 32 s tracker (β = 1), all FU2 calls (K1 and non-K1; error calls excluded as FU9). Per held-out video,
the calls whose top marginal is below the 30th percentile of the *training* videos' call marginals are verified.
Qwen3.5 4B MLX 4-bit, thinking off, temperature 0, gets two frames (t − 2 s and t) and a multiple-choice question:
the tracker's top-2 labels as plain step descriptions (fixed in the script), plus "something else" (top-2 includes bg
→ "none of these steps" is option C anyway). The answer replaces the call's label (C / bg → bg). The tracker itself is
not re-run (one pass, no feedback).
**Rule (fixed before).** Adopt if K1-step calls right ≥ 63.6 % (60.6 % + 3) with non-K1 given a step ≤ 14.4 %. Also
reported: the share of calls verified, and the VLM's vs the tracker's accuracy on the verified calls. If met: blind
page before any claim.

**Result (2026-11-19): not met; the 4B says "something else" when unsure.** (`results/fusion/e55_verify.md`, `data/e55/`,
`data/runs/e55.log`; the first launch crashed writing its cache, a numpy-bool bug, fixed and re-run from scratch.)

| Calls | K1-step calls right | non-K1 given a K1 step |
|---|---|---|
| tracker (FU9 reference, reproduced) | 60.6 % (294 / 485) | 11.4 % (153 / 1341) |
| tracker + VLM verifier | 56.3 % (273 / 485) | 7.4 % (99 / 1341) |

544 of 1,826 calls verified (30 %); on them the VLM changed 159 (86 fixed, 53 broken), 67 → 73 % right, but the gain is
in background calls. On the 501 two-option questions (one step vs "something else"; the tracker's top-2 included bg),
the VLM chose "something else" on 72 of the 107 where the step was right (step recall 33 %). On the 43 three-option
questions it picked the right letter 31 times. This is a "none" bias, not a position bias.
Reading: two frames give the 4B too little to confirm a step, so it defaults to "nothing". It cuts false steps by a
third (as E45 / E54 did) but loses true ones. A verifier must see the motion (a short clip, as K2's observer's own
calls), and the "none" option needs a prior, not equal footing. Not followed up with exemplars: with 33 % step recall,
few-shot images would have to triple it.


## E54 — Late fusion of three encoders' heads, and a confidence that knows when it is wrong (pre-registered 2026-11-19, before running; CPU)

**Why.** E45 joined SigLIP 2, DINOv2-L and Qwen3-VL-emb *features* into one head: 61.2 % with fewer false steps (7.4 %),
not met. Separate heads, each regularised on its own 1,000-dimension input, then combined, are the other classic
ensemble and may be less overfit with 13 training videos. E53 also showed that the tracker is ≥ 0.9 sure on ~95 % of
seconds whether right or wrong. A proactive assistant must know when to stay silent, and disagreement between
independent heads is a standard uncertainty signal.
**Design** (`scripts/fusion/e54_late.py`). (1) FU9's lovo logistic head on each encoder (unchanged), posteriors saved
to `data/e44_post/lovo_{enc}`; (2) normalised geometric mean of the three per second (Qwen / DINOv2 seconds matched to
SigLIP 2's within 0.6 s, as E45); (3) FU9 tracker as usual (`post:data/e44_post/e54_late3`). Confidence analysis on
the K1-step calls of the DAG lag 32 s (β = 1) tracker over the fused head: AUROC (call right vs wrong) of (a) the
tracker's top marginal and (b) head agreement = the share of the three heads whose argmax equals the call.
**Rules (fixed before).** (i) Adopt late fusion if DAG lag 32 s right ≥ 63.6 % (SigLIP 2 60.6 % + 3) with non-K1 given a
step ≤ 14.4 %. (ii) Head agreement is a usable silence signal if its AUROC ≥ 0.70 *and* ≥ the top marginal's + 0.05.
If (i) is met: blind page before any claim.

**Result (2026-11-19): (i) not met, (ii) not met.** (`results/fusion/fu9_soft_siglip2_so400m_e54_late3.md`,
`results/fusion/e54_confidence.md`, `data/runs/e54.log`.)

| Head | DAG lag 32 s right (β = 1) | non-K1 given a step | DAG online right | per-second argmax |
|---|---|---|---|---|
| SigLIP 2 lovo (reference) | 60.6 % (294 / 485) | 11.4 % (153 / 1341) | 47.4 % (230 / 485) | 53 % |
| joined features (E45) | 61.2 % (297 / 485) | 7.4 % (99 / 1341) | – | 54 % |
| late fusion of three heads (E54) | 61.0 % (296 / 485) | 7.8 % (104 / 1341) | 52.0 % (252 / 485) | 58 % |

| Confidence on the 485 K1-step calls | AUROC right vs wrong | right among the top half |
|---|---|---|
| tracker top marginal | 0.74 | 77.8 % (243 calls) |
| head agreement (3 heads) | 0.75 | 72.9 % (332 calls; agreement is discrete) |

Reading: late and early fusion land in the same place: one more right call, a third fewer false steps. Three encoders
do not add the missing step evidence. Agreement is no better than the tracker's own marginal. The useful finding is that the
marginal *does* rank its calls (AUROC 0.74), even though 89 % of calls are ≥ 0.9. It is overconfident but ordered, which
is why E53's fixed 0.9 threshold failed. A silence policy should rank by the marginal, not threshold it. That is the
input for the author's false-alert budget (still open), not a claim of a gain.


## E53 — Self-training on the test video's own frames (pre-registered 2026-11-19, before running; CPU)

**Why.** E51 / E52 closed the decoder; E41–E49 point at the per-second evidence, limited by 13 training videos and
each kitchen looking different (E46c: cross-recipe drops of 14 points). The test video's own frames are unlabelled
but plentiful: confident tracker states can be fed back as pseudo-labels, so the head learns *this* kitchen's look of
each step (classic self-training / transductive adaptation; no labels from the test video are used).
**Design** (`scripts/fusion/e53_selftrain.py`, SigLIP 2, wraps FU9). Per held-out video: (1) FU9's lovo logistic head
(unchanged); (2) DAG lag 32 s (β = 1) marginals over the 7 steps + bg; (3) seconds whose top marginal ≥ 0.9 become
pseudo-labels (bg → `other`); (4) the head is refit on the 13 training videos + those seconds (weight 1); (5) FU9
scores the refit head as usual. One round, fixed before; no threshold tuning.
**Rule (fixed before).** Adopt if DAG lag 32 s (β = 1) K1-step calls right ≥ 63.6 % (60.6 % + 3) with non-K1 given a
step ≤ 14.4 %. Caveat: the pseudo-labels come from the lag-32 tracker over the whole video, so this measures an offline
/ end-of-session adaptation (e.g. between a cook's sessions), not the live online system; synthetic detection is not read.
If met: blind page before any claim.

**Result (2026-11-19): not met; self-training echoes the tracker.** (`results/fusion/fu9_soft_siglip2_so400m_selftrain.md`, `data/runs/e53.log`.)

| Head (SigLIP 2) | DAG lag 32 s right (β = 1) | non-K1 given a step | DAG online right | per-second argmax (K1 seconds) |
|---|---|---|---|---|
| FU9 lovo | 60.6 % (294 / 485) | 11.4 % (153 / 1341) | 47.4 % (230 / 485) | 53 % |
| + one self-training round | 58.4 % (283 / 485) | 11.6 % (155 / 1341) | 53.8 % (261 / 485) | 61 % |

Pseudo-labels: 89–99 % of seconds pass the 0.9 threshold (the lag-32 tracker is confident almost everywhere). Their
accuracy on step seconds ranges from 8 % (22_30) to 100 % (22_137), median about 64 %. Reading: the refit head learns the
tracker's own reading of the video, right or wrong, so the lag-32 tracker gains nothing and double-counts its errors
(−2.2 points). The online and argmax gains are not usable: the pseudo-labels came from the lag-32 tracker over the
whole video, so the "online" head has seen the future. The threshold passes nearly every second, so it does not
separate right from wrong. Without a confidence that does, self-training only amplifies the first pass. Closed at one
round, as pre-registered.


## E52 — Erlang step durations in the tracker (pre-registered 2026-11-19, before running; CPU)

**Why.** E51: the lag-32 tracker already integrates the evidence, so gains must come from the tracker's model. Its
step durations are geometric (one stay probability per step): the most likely duration is always 1 s, so a few
look-alike seconds can open and close a false step cheaply. Real steps have a typical length (ProTAS [T31] and
explicit-duration HMMs model progress / duration for this reason). An Erlang duration (a chain of k sub-states with
one stay probability) has a mode away from 0 at the same mean, at the cost of k× states.
**Design** (`scripts/fusion/e52_erlang.py`, wraps FU9 unchanged: SigLIP 2 lovo head, same DAG, same β, same lag).
Per step, from the training videos' gold durations (leave one video out): k = clip(round(mean² / variance), 1, 4)
(method of moments), sub-state stay q = 1 − k / mean, so the mean matches FU9's. Entry goes to sub-state 1; the last
sub-state exits with FU9's exit distribution. k = 1 for every step reproduces FU9's matrix (asserted in the script).
**Rule (fixed before).** Adopt if DAG lag 32 s (β = 1) K1-step calls right ≥ 63.6 % (FU9 SigLIP 2 60.6 % + 3) with
non-K1 given a step ≤ 14.4 %. Synthetic-detection numbers are reported but not read (FU9's edits are per-second
reorderings; durations change how edits look). If met: blind page before any claim.

**Result (2026-11-19): not met; durations do not matter.** (`results/fusion/fu9_soft_siglip2_so400m_erlang.md`, `data/runs/e52.log`;
k on all dev: crack 3, mix_eggs 4, season 2, heat_fat 3, eggs_into_pan 2, cook 1, plate 1.)

| Tracker (SigLIP 2 lovo head) | DAG lag 32 s right (β = 1) | non-K1 given a step | DAG online right |
|---|---|---|---|
| geometric durations (FU9) | 60.6 % (294 / 485) | 11.4 % (153 / 1341) | 47.4 % (230 / 485) |
| Erlang durations (E52) | 60.8 % (295 / 485) | 11.3 % (151 / 1341) | 47.4 % (230 / 485) |

Reading: one call changes. The tracker's errors are not short flickers that a duration prior would suppress. They are
sustained stretches where the head prefers a look-alike step (FU11's finding from the alert side). With E51, this
closes the decoder as a lever: pooling, segments and durations all leave the lag-32 tracker within a call or two
of 60.6 %. What remains is the per-second evidence itself, and E41–E49 showed that the 13 training videos limit it.


## E51 — Segment-level evidence for the tracker, after VidParse's decoding (pre-registered 2026-11-19, before running; CPU)

**Why.** E49 closed VidParse's *features* [T30]; its other half is decoding by *segments*: cut the stream where the
frame changes, classify each segment as a whole, then decode over the task graph. One second's posterior is noisy, and
look-alike seconds inside a step flip the argmax. Pooling over a segment of visually stable frames should steady the
evidence without a learned temporal model (E46's TCN overfit 13 training videos).
**Design** (`scripts/fusion/e51_segments.py`, SigLIP 2 features, FU9's lovo logistic head unchanged). Arms, each writing
per-second posteriors for `fu9_soft.py siglip2_so400m post:...`:
(1) `seg` (primary): change score c_t = 1 − cos(e_t, e_{t−1}) after a 3 s median filter; boundary where c_t exceeds the
90th percentile of the *training* videos' c (leave one video out); minimum segment 3 s, maximum 32 s (long segments
split, so lag-32 decoding never looks further ahead than now); each second gets its segment's normalised geometric mean
posterior.
(2) `smooth5` (control: pooling without boundaries): centred 5 s geometric mean.
**Rule (fixed before).** Adopt `seg` if DAG lag 32 s (β = 1) K1-step calls right ≥ SigLIP 2 lovo + 3 points (60.6 %,
294 / 485 → ≥ 63.6 %) with non-K1 given a step ≤ 11.4 % + 3 points, *and* `seg` beats `smooth5` (otherwise any gain is
plain smoothing). Synthetic-detection numbers are not read: edits reorder seconds after pooling (as the E46 caveat).
If met: blind page before any claim.

**Result (2026-11-19): not met; pooling before the tracker does not help it.** (`results/fusion/fu9_soft_siglip2_so400m_e51_{seg,smooth5}.md`,
`data/runs/e51.log`; 875 segments, median 13 s, 27 % at the 32 s cap.)

| Evidence | DAG lag 32 s right | non-K1 given a step | DAG online right (β = 1) | per-second argmax (K1 seconds) |
|---|---|---|---|---|
| per second (FU9 reference) | 60.6 % (294 / 485) | 11.4 % (153 / 1341) | 47.4 % (230 / 485) | 53 % |
| `seg` (primary) | 57.7 % (280 / 485) | 11.3 % (151 / 1341) | 50.5 % (245 / 485) | 56 % |
| `smooth5` (control) | 60.4 % (293 / 485) | 11.2 % (150 / 1341) | 48.9 % (237 / 485) | 57 % |

Reading: pooling steadies the per-second argmax (+3–4 points) and the online tracker (+3.1 for `seg`), but the lag-32
tracker already integrates 32 s of future evidence, so pre-pooling adds nothing there and segment cuts that straddle a
true boundary cost 3 points. The online gain is not under this rule (post hoc, within FU9's noise on 485 calls); it
would need its own pre-registration with an online rule. Segment decoding on these features is closed.


## E50 — Drop "ACTION: none." from K2's memory (pre-registered 2026-11-19, before running)

**Why.** E42's by-product: every "Action: none" note the local judge scored (14 of 268) was judged wrong. The person was
doing something the 4B did not name. K2 v3's memory has 106 of 1,454 action segments with text exactly "none." (7 %).
A reader told "none" for a span may answer "nothing" to a "what is the person doing" question, where no line would let
it use the surrounding notes. This is a memory rule (code), not a model change, and costs nothing at run time.
**Design** (`scripts/e50_none_filter.py`). K2 v3 `dev38_clean` memory; arms `log` (as is) and `nonone` (those segments
removed); the frozen 618 dev questions; local reader Qwen3.5 9B MLX (E29) with its judge for `now`; both arms run fresh
in one script (the FU10b caches mixed in recipe questions, so they are not reused).
**Rule (fixed before).** Adopt if `nonone` understanding ≥ `log` + 3 points and `now` not worse by more than 3 points.
E29's screen caveat applies: differences under 8 points are within the reader's noise, so adoption is provisional
until the final evaluation. The selection is post hoc from E42's judged notes, which is why this needs its own test.

**Result (2026-11-19): not met; the "none" notes are worth keeping.** (`results/e50_none_filter.md`, `data/runs/e50.log`,
reader Qwen3.5 9B MLX, 618 questions.)

| Arm | understanding | now | when ≤ 10 s | order | presence | presence false-yes | error |
|---|---|---|---|---|---|---|---|
| log (as is) | 46 % (35–55 %) | 46 % | 19 % | 61 % | 54 % | 36 % | 50 % |
| nonone | 48 % (41–54 %) | 36 % | 21 % | 68 % | 56 % | 27 % | 57 % |

Reading: +2 overall (within E29's 8-point noise) and `now` −10, the opposite of the hypothesis. A "none." line tells the
reader that the camera saw no action at that moment. Without it, the reader fills the gap from the nearest earlier
action, which is often stale. Order and presence improve a little (fewer distracting lines, false-yes 36 → 27 %), but not
enough to pay for `now`. K2 v3's memory stays as is. E42's "none is always wrong" holds for the note, not for its use
by the reader.

## E49 — Manipulation-anchored features, after VidParse (pre-registered 2026-11-19, before running)

**Why.** VidParse [T30] (training-free online parsing; EgoPER online Acc 80.7 / F1@50 77.6 vs ProTAS 76.6 / 51.3, as
quoted by its authors; not verified on CVF) builds its frame representation from frozen DINOv2 *patch tokens
averaged inside the hand–object box*. Its large gain is in Edit / F1, i.e. fewer false segments, our weak metric.
E41 tested something different: it re-embedded a crop, losing the scene context, and lost 0–6 points. Pooling the
full frame's patch tokens inside the box keeps attention's context while focusing on the manipulation.
**Design** (`scripts/e49_anchored.py`). One DINOv2-L pass per 1 fps frame (same preprocessing as `data/emb1/dinov2_l14`;
smoke on 16_3: CLS identical to the stored features, cos 1.000, 82 ms per frame). Patch tokens whose centres lie in E41's
saved OWLv2 hand box (grown 1.5×; lower-centre box when no hand) are averaged. **Primary** `dinov2_l14_cls_anc` =
[CLS, anchored] (each unit-norm); secondary `dinov2_l14_anc` (anchored alone). FU9 head and tracker unchanged. VidParse's
segment-level classification and beam search are *not* part of E49 (E49b if the features help).
**Rule (fixed before).** As E41: DAG lag 32 s (β = 1) K1-step calls right ≥ frame-only DINOv2-L (55.7 %, 270 / 485,
re-printed in the same queue) + 3 points, with non-K1 given a step ≤ + 3 points. If met: blind page before any claim.

**Result (2026-11-19): not met; anchored features are worse than the frame.** (`results/fusion/fu9_soft_dinov2_l14{,_cls_anc,_anc}.md`,
`queue_week9.sh`, 86 ms per frame; 9–12 frames per video had no box patch inside DINOv2's centre crop and used all patches.)

| Features | DAG lag 32 s right | non-K1 given a step | DAG online right | per-second argmax |
|---|---|---|---|---|
| DINOv2-L CLS (reference) | 55.7 % (270 / 485) | 10.5 % (141 / 1341) | 45.4 % | 51 % |
| [CLS, anchored] (primary) | 47.0 % (228 / 485) | 7.5 % (101 / 1341) | 38.1 % | 47 % |
| anchored alone | 48.7 % (236 / 485) | 11.2 % (150 / 1341) | 39.6 % | 45 % |

Reading: keeping the scene context in the attention does not rescue the hand region. Anchored patches are worse than the
crop re-embedding of E41 (55.5 % with the frame), and adding them to CLS costs 9 points. The hand box is large and moves
with the head, so the pooled patches mix hands, bowl, pan and counter differently from second to second. VidParse's gains
come from its segment-level parsing (boundary detection, prototype matching, beam search over the task graph) as much as
from the features, and on EgoPER with more training videos per task. Here the 1 fps CLS stays the best DINOv2 input.
E49b (VidParse decoding) is not run on these features. Its decoding idea, segments instead of seconds, can still be tested
on SigLIP 2 / CLS if pre-registered separately.

## E48 — Doneness from text prompts on the pan crop (pre-registered 2026-11-19, before running; CPU)

**Why.** E40 / E40b: embedding *drift* does not show the eggs setting; it measures any change. Kawaharazuka et al.
[T185] track a cooking state with a *direction*: image–text similarity to "raw" vs "cooked" prompts over time
(egg cooking among their tasks). This asks the encoder about doneness specifically. E40b's pan-crop SigLIP 2
embeddings are reused, so no new compute is needed. [T186] warns that doneness classifiers generalise poorly, and the
pan's colour had no direction in E40b, so the prior is low.
**Design** (`scripts/e48_doneness_prompts.py`). Score = mean over 3 fixed prompt pairs of cos(crop, cooked) − cos(crop, raw)
(pairs written in the script before running; no weights fitted, unlike T185, which tunes them by black-box
optimisation). Median over 9 s. Same within-cook trend measure and control (whole frame, same prompts) as E40b.
**Rule (fixed before).** Pan-crop median ρ(time, score) over [pour + 5 s, cook end] ≥ 0.5, ≥ 8 of 13 videos at ρ ≥ 0.5,
and median ρ ≥ whole frame + 0.2. If met: a blind author page (crops ordered by score) before any claim.

**Result (2026-11-19): not met.** (`results/e48_doneness_prompts.md`.) Pan crop median ρ 0.46, 6 / 13 videos ≥ 0.5,
− 0.06 vs the whole frame (0.50, 6 / 13). Per video the sign flips (pan: − 0.89 to + 0.90), and the whole frame
scores as "more cooked" over time as much as the pan does. The prompts pick up what changes in any kitchen
scene over a cook, not the egg. With E40 and E40b this closes doneness from frozen encoders on this data.
Elapsed time since the pour stays the only cue.

## E47 — Pretrain the step sensor on the other recipes (pre-registered 2026-11-19, before running)

**Why.** E41 / E44d / E45 / E46c: every per-second step sensor plateaus, and E46c shows both heads lose most
of their accuracy across the two egg recipes. Reading so far: limited by training data (14 dev videos), and
every other egg recording is test. CaptainCook4D has ≈ 350 other recordings (22 recipes) whose verbs overlap
with the egg steps (crack, mix, heat, pour, take). E39 used them for a *linear* verb head on EUPE and missed
narrowly; the label space did not transfer (crack 0 %). Here they are used differently, as standard
pretraining: the TCN learns kitchen activity over time on 350 videos, then learns the K1 classes on the dev
videos (transfer from a larger related set; e.g. Ego4D pretraining for EPIC-KITCHENS, EgoVLP, arXiv:2206.01670).
**Design** (`scripts/fusion/e47_pretrain_tcn.py`). E46's TCN body pretrained 10 epochs on non-egg recordings of
persons outside dev (E39's primary set) with E39's per-second verb-family labels (incl. `none`), class-balanced.
Then the output layer is replaced and all weights are trained on the egg dev videos with E46's settings (60 epochs,
3 seeds). Control: the same TCN from scratch on the same features. Protocol: E46c's cross-recipe split. **Features
EUPE ViT-B/16** (the only encoder embedded for the other recordings); SigLIP 2 for them started in
`queue_week8.sh` (≈ 21 h), for a rerun (E47b) if this helps.
**Rule (fixed before).** Pretraining helps if pretrained ≥ scratch + 5 points (per-second argmax, K1-step seconds)
in both directions. If met: E47b on SigLIP 2, then FU9 tracking (LOVO) before any claim / blind page.

**Result (2026-11-19): not met; pretraining on 203 other-recipe recordings does not transfer.**
(`results/fusion/e47_pretrain_tcn_eupe_vitb16.md`; pretraining loss 1.87 → 1.01 over 10 epochs.)

| Train → test | TCN from scratch (EUPE) | TCN pretrained | difference |
|---|---|---|---|
| 16 → 22 | 32.6 % (586 / 1797) | 35.5 % (638 / 1797) | + 2.9 |
| 22 → 16 | 43.3 % (1065 / 2461) | 42.0 % (1033 / 2461) | − 1.3 |

Reading: 20 times more kitchen video, labelled with verb families, does not teach the egg steps. This matches
E39 (a linear verb head from the same data missed, crack 0 %): what separates crack from mix or heat from cook
in these recipes is not a verb that other recipes share. E47b is not run, and the SigLIP 2 embedding of the other
recordings (`queue_week8.sh`) was stopped after 1 recording to free the GPU. A first run crashed on import: importing
`e39_cross_recipe_head` pulls in `e37_verb_head`, which runs E37 at import. It was stopped before writing,
and the import was removed (commit after 0898c37).

## E46c — Is the TCN's gain recipe timing? Cross-recipe test (pre-registered 2026-11-18, before running; CPU)

**Why.** E46: the causal TCN lifts per-second argmax from 53 to 62 %, but with 13 training videos of two recipes
it may have learned *when* each step comes in these recipes rather than what it looks like. Both egg recipes
(16 scrambled eggs, 22 herb omelet) contain all 7 step classes but in different amounts and timings (e.g. recipe
16 adds vegetables; 22 fries tomatoes). This split has not been run or seen.
**Design** (`scripts/fusion/e46c_cross_recipe.py`). SigLIP 2 features; FU9's logistic head and E46's TCN (identical
settings), trained on all dev videos of one recipe, tested on all of the other, both directions. Measure:
per-second argmax on K1-step seconds, and balanced over the 7 steps.
**Rule (fixed before).** The TCN's gain is *not only recipe timing* if, in both directions, TCN ≥ logistic + 5
points on per-second argmax (K1-step seconds). If it fails, E46's within-recipe gain is read as mostly timing,
and the TCN is not a candidate for the final test comparison (E46b).

**Result (2026-11-18): rule not met by 0.8 points in one direction; the TCN is not a final-test candidate.**
(`results/fusion/e46c_cross_recipe.md`.)

| Train → test | logistic (FU9) | TCN (E46) | TCN − logistic | balanced over 7 steps (logistic / TCN) |
|---|---|---|---|---|
| 16 → 22 | 26.6 % (478 / 1797) | 40.8 % (734 / 1797) | **+ 14.2** | 26.1 / 34.7 % |
| 22 → 16 | 42.4 % (1032 / 2435) | 46.6 % (1134 / 2435) | **+ 4.2** | 32.4 / 34.5 % |

Reading: the TCN beats the per-second head in both directions, and by a lot when trained on scrambled eggs and tested
on the omelet. So the gain is not *only* timing, but in the other direction it shrinks to 4 points, below the
pre-registered 5. Both heads lose heavily across recipes (logistic 53 % within → 27 / 42 % across), so most of what
any head learns on 14 videos is recipe-specific. By the rule, E46b (TCN in the final test comparison) is dropped.
The general lesson stands for the thesis: per-second step sensing on CaptainCook4D egg recipes is limited by
training data, not by encoder or crop choice (E41, E44d, E45); temporal models help, but cannot be established
on this dev set.

## E46 — A temporal model instead of the per-second head (pre-registered 2026-11-18, before running; CPU)

**Why.** E41 / E44d / E45: widening the per-second evidence plateaus at 55–61 % of step calls right. More
same-recipe training videos are not available (every other recording of recipes 16 and 22 is in the test
split). The remaining lever is the model: temporal action segmentation on frozen features uses temporal
conv nets over the whole stream (MS-TCN, Farha & Gall, CVPR 2019, arXiv:1903.01945), which learn what a step
looks like over tens of seconds (crack = bowl, then shells, then pan), where E37b's 4-frame context was
only 4 s. The DAG tracker already smooths, but only through step order and duration, not appearance over time.
**Design** (`scripts/fusion/e46_tcn.py`). A causal TCN (online-valid: past only, ≈ 127 s receptive field;
64 channels, 6 dilated residual layers, input dropout 0.5), class-balanced cross-entropy, 60 epochs, mean of
3 seeds, leave one video out over the 14 dev videos; all settings fixed here, no tuning. Its per-second
posteriors replace the logistic head in FU9's tracker (`post:` head). **Primary** features SigLIP 2;
secondary `cat_sig_dino_qwen` (E45).
**Rule (fixed before).** The TCN *helps* if DAG lag 32 s (β = 1) K1-step calls right ≥ the SigLIP 2 logistic
head (60.6 %, 294 / 485) + 3 points, with non-K1 given a step ≤ 11.4 % + 3. If met, blind author page before
any claim. Risk stated before: 13 training videos is very little for a sequence model (MS-TCN's smallest
benchmark, 50Salads, has 50); overfitting would show as per-second argmax below the logistic head's 53 %.

**Result (2026-11-18): rule not met; the TCN is a much better per-second sensor, but the DAG tracker no
longer adds to it.** (`results/fusion/fu9_soft_{siglip2_so400m,cat_sig_dino_qwen}_tcn_*.md`, `data/runs/e46.log`;
≈ 10 min per feature set on CPU.)

| Head (SigLIP 2 features unless noted) | per-second argmax (K1-step s) | DAG lag 32 s (β = 1) right / false | DAG online (β = 1) | argmax per call, no tracker (β = 0.25 rows) |
|---|---|---|---|---|
| logistic (FU9, reference) | 53 % | 60.6 % / 11.4 % | 47.4 % / 9.0 % | 52.4 % / 30.0 % |
| **TCN (primary)** | **62 %** | **57.9 % / 10.1 %** | 50.3 % / 10.1 % | 62.7 % / 15.4 % |
| TCN on SigLIP 2 + DINOv2 + Qwen3-VL | 63 % | 57.5 % / 10.9 % | 51.5 % / 9.6 % | 63.1 % / 14.0 % |

The rule's measure (DAG lag 32 s) falls 2.7 points, so not met. No overfitting by the stated test: per-second
argmax rises 9 points (53 → 62 %), the largest sensor gain of the week. Reading: the TCN already integrates
about 2 minutes of the past, so its per-second posteriors are strongly correlated. FU9's tracker treats each
second as independent evidence (scaled likelihoods multiplied over time), so it double-counts and over-commits.
Not pre-registered, so not claimed: the TCN's own argmax, which is causal and needs no tracker, gives 62.7 % right
with 15.4 % false steps. The best online figure before was DAG online at 47–50 %, and the logistic argmax had
30 % false. A follow-up must be pre-registered on fresh terms (e.g. emissions tempered for correlation, or
the TCN alone as the online sensor, with a false-step bound) before anything is adopted. Overfitting risk
stays: 13 training videos, two recipes; the gain could be partly recipe-specific step timing.
Addendum (same day): FU9's β already tempers the emissions (B = P^β). At β = 0.25 the TCN gets 54.4 % right with
the lag-32 DAG and 44.5 % online, which is worse than at β = 1. So "tempered emissions" is already in the table and
does not rescue the tracker. That leaves the TCN alone as an online sensor. Its numbers above were seen before
any rule, so they cannot be confirmed on dev. The only unseen data are the test split, which is reserved for
the final evaluation. Recorded as an exploratory finding and a candidate for the final test-set comparison
(the author's call).
Caveat found 2026-11-19: the order / omission detection tables in E46's result files are **not valid**. FU9 builds the
synthetic deviations by reordering the per-second posteriors, which is right for a per-second head but not for a
temporal model, which would have seen the edited stream. They were not used by any rule; a temporal detector must be
re-run on edited feature streams.

## E45 — Several encoders at once for the step head (pre-registered 2026-11-18, before running; CPU)

**Why.** FU11 / E41 / E44d: the limit is the per-second step sensor confusing look-alike steps. The three best
frame encoders were trained differently — SigLIP 2 (image–text contrast; FU9 head 60.6 % right, 11.4 % false),
DINOv2-L (self-supervised, 55.7 / 10.5 %), Qwen3-VL-Embedding-2B (multimodal retrieval, 57.5 / 8.8 %) — so they
may err on different seconds. Concatenating features is the standard cheap ensemble; E41 (frame + crop) tested
concatenation of one encoder's two views, not of encoders. No new embedding: all three exist.
**Design** (`scripts/fusion/e45_concat.py`). At SigLIP 2's 1 fps times, unit-norm features concatenated (Qwen3-VL by
nearest time, ≤ 0.6 s: a few seconds fall exactly between two Qwen frames). FU9 head (logistic, class-balanced, leave one video out) and tracker unchanged.
**Primary** `cat_sig_dino_qwen` (all three); secondary `cat_sig_qwen`, `cat_sig_dino`.
**Rule (fixed before).** Concatenation *helps* if DAG lag 32 s (β = 1) K1-step calls right ≥ SigLIP 2 alone
(60.6 %, re-run in the same queue for exact counts) + 3 points, with non-K1 given a step ≤ SigLIP 2 + 3 points.
If met, a blind author page (`fu9_review.py`) before any claim. Cost note: three encoders per second on the
device (≈ 0.3 + 0.2 + 0.4 s).

**Result (2026-11-18): not met; more encoders cut false steps, not missed ones.**
(`results/fusion/fu9_soft_{siglip2_so400m,cat_sig_dino_qwen,cat_sig_qwen,cat_sig_dino}.md`, same session.)

| Features | DAG lag 32 s K1-step calls right | non-K1 given a step | per-second argmax |
|---|---|---|---|
| SigLIP 2 alone (reference) | 60.6 % (294 / 485) | 11.4 % (153 / 1341) | 53 % |
| **SigLIP 2 + DINOv2 + Qwen3-VL (primary)** | **61.2 % (297 / 485)** | **7.4 % (99 / 1341)** | 54 % |
| SigLIP 2 + Qwen3-VL | 55.1 % (267 / 485) | 8.0 % (107 / 1341) | 52 % |
| SigLIP 2 + DINOv2 | 58.1 % (282 / 485) | 6.9 % (92 / 1341) | 53 % |

The bar was 63.6 %: + 3 calls, not + 15. Not pre-registered as a target, so not claimed: every concatenation
lowers false steps by 3–5 points (as frame + hand crop did in E41), while the share of right steps stays put.
Reading: the encoders agree on which look-alike seconds are hard. A wider feature vector makes the head
less confident outside steps, but it does not separate crack from mix. Together with E41 and E44d, three
ways of widening the per-second evidence (a crop, a second model, retrieval) all plateau at 55–61 % right.
This is the ceiling of a per-second linear head on frozen 1 fps features on this dev set (14 videos,
2 recipes); a sequence model or more training videos would be the next lever, not another encoder.
A lower false-step rate *would* matter to the detector (FU6b's spurious-label requirement), so it is listed
as an option to pre-register, not adopted.

## E40b — Doneness as pan-region drift (pre-registered 2026-11-18, before running)

**Why.** E40: whole-frame drift is flat inside the cook step and jumps only at plating; hands, utensils and
the view swamp whatever the egg does. E40's own follow-up: drift of the pan region only, judged by a trend
*inside* the cook step rather than by the cook end (which is a person's choice). E41 just showed that crops
do not help the *step* sensor; doneness is a different question (a slow change of one object), where the
crop removes exactly the variation that hid it.
**Design** (`scripts/e40b_pan_drift.py`). E40's 13 cases. At the 1 fps SigLIP 2 times in [pour, cook end + 60 s]:
OWLv2 base "a photo of a frying pan" (score ≥ 0.1); the first box must have both sides ≥ 0.12 × width; later the
top box whose centre is within 0.3 × width of the last (follows the egg pan, not the tomato pan); lost 3 s →
re-acquire. Crop = inner 70 % of the box. Signals: SigLIP 2 so400m (**primary**), DINOv2-L, CIELAB mean colour
of the crop. Drift from the mean of the first 5 seconds with a pan, median over 9 s (as E40). Control: whole-frame
SigLIP 2 (E40's features) on the same seconds. Smoke (16_3, 40 s): pan found 92 %, 778 ms per frame; by eye
(scratchpad grid) the crops show the egg pan, but the box often includes the handle or a bowl beside the pan,
and the first second caught a paper roll (hence the size floor and the "first seconds with a pan" reference).
**Rule (fixed before).** A within-cook trend exists if pan SigLIP 2 Spearman ρ(time, drift) over
[pour + 5 s, cook end] has median ≥ 0.5 across videos, ≥ 8 of 13 videos at ρ ≥ 0.5, and median ρ minus the
whole frame's ρ ≥ + 0.2. Only then is the plateau test of E40 (≤ 0.75 × baseline error, ρ ≥ 0.5) read, as
secondary, and a blind author page (crops at pour / middle / cook end) built before any claim.
Caveats: a monotone trend can also come from the eggs being stirred and spread, onions or tomatoes added
(recipe 16 adds them), or lighting; the trend is evidence of *change in the pan*, not doneness itself.

**Result (2026-11-18): rule not met; the pan crop shows less within-cook trend than the whole frame.**
(`results/e40b_pan_drift.md`, `queue_week7.sh`; pan found 62–100 % of seconds per video, ≈ 800 ms per frame.)

| Signal | median within-cook ρ | videos ρ ≥ 0.5 | median ρ − whole frame | plateau error (baseline 52 s) |
|---|---|---|---|---|
| whole frame SigLIP 2 (control) | 0.59 | 7 / 13 | – | 32 s |
| **pan SigLIP 2 (primary)** | **0.24** | **3 / 13** | **− 0.20** | 52 s |
| pan DINOv2-L | 0.57 | 7 / 13 | + 0.01 | 58 s |
| pan colour (CIELAB mean) | − 0.04 | 1 / 13 | − 0.36 | 65 s |

All three parts of the rule fail. Reading: the whole frame's rising drift inside the cook step (small in size,
E40, but steady) comes from the scene and the view changing over time, not from the egg, and cropping
removes it rather than revealing a pan signal. The pan's own mean colour has no consistent direction
(ρ from − 0.62 to + 0.76): stirring, added vegetables (recipe 16) and the box sometimes catching a bowl or
handle vary more than the egg setting. The plateau is no better than the duration baseline. With frozen
encoders on 360p egocentric video, doneness is not visible from pixels in this dataset. The safety path's
`D_t = 2` input (`Notes/23` §4) stays without a sensor; elapsed time since the pour, against a typical cook
duration, remains the only usable cue. No blind page (no claim).

## E41 — Hand-region features for the step head (pre-registered 2026-11-18, before running)

**Why.** E37 / E39: the weak step classes are hand actions (crack 0 % in E39, take, peel); a whole
360p frame gives the hands a few dozen pixels. Egocentric action models gain from hand / object
regions (e.g. the hand-object crops of EPIC-style models); here the cheapest Mac version.
**Design** (`scripts/e41_hand_crops.py`). At FU9's 1 fps DINOv2-L times, two crops: (i) **lowc**, a fixed
lower-centre box (rows 35–100 %, columns 15–85 %), no detector; (ii) **hand**, OWLv2 (base, ensemble;
"a photo of a hand", score ≥ 0.1, top 2) union box grown 1.5× (≥ 128 px), else the lowc box. Each
crop → DINOv2-L CLS. FU9's head (logistic, class-balanced, leave one video out) and tracker unchanged,
on [frame, crop] (each unit-norm) and on the crop alone. Smoke (16_3, 12 frames): a hand found in 11,
crops centred on the hands by eye, 656 ms per frame (OWLv2 + 2 DINOv2 passes) on MPS.
**Rule (fixed before).** A crop *helps* if DAG lag 32 s (β = 1) K1-step calls right ≥ FU9 frame-only
DINOv2 (56 %, exact count printed in the same run) + 3 points with non-K1 given a step ≤ + 3 points;
hand is adopted over lowc only if ≥ lowc + 3. Secondary: per-second argmax on K1-step seconds.
Cost would matter: OWLv2 alone ≈ 0.4 s per frame.

**Result (2026-11-18): no crop helps; not adopted.** (`results/fusion/fu9_soft_dinov2_l14{,_fr_lowc,_fr_hand,_lowc,_hand}.md`,
same run, `queue_week6.sh`; OWLv2 found a hand in 38–99 % of frames per video, 655–690 ms per frame.)

| Features | DAG lag 32 s (β = 1) K1-step calls right | non-K1 given a step | per-second argmax (K1-step seconds) |
|---|---|---|---|
| frame only (reference) | 55.7 % (270 / 485) | 10.5 % (141 / 1341) | 51 % |
| frame + lowc | 49.5 % (240 / 485) | 8.1 % (109 / 1341) | 44 % |
| frame + hand | 55.5 % (269 / 485) | 7.5 % (101 / 1341) | 49 % |
| lowc alone | 44.5 % (216 / 485) | 11.1 % (149 / 1341) | 42 % |
| hand alone | 53.8 % (261 / 485) | 9.8 % (132 / 1341) | 50 % |

The bar was 58.7 %; the best arm (frame + hand) ties the frame (−1 call), so the rule is not met. Hand beats lowc by
more than 3 points, but neither clears the bar, so no crop is adopted. The fixed box is worse than the whole frame: the
head loses the scene context (which pan, the plate, the bowl) that tells look-alike steps apart. One observation that
was not pre-registered, so it is not claimed: frame + hand has 3 points fewer false steps (7.5 vs 10.5 %) at the same
recall. The cost of 0.66 s per frame would make it a deployment trade-off at best. Reading: the hands carry no step
evidence that the frame lacks at 1 fps DINOv2 resolution, so FU11's look-alike confusions are not fixed by zooming in.

## E42 — Does the 4B "know" when its note is false? A hidden-state probe (pre-registered 2026-11-18)

**Why.** E32b: the observer's token confidence does not flag false notes (Action AUROC 0.45). Probes on
an LLM's hidden states separate true from false statements where its output probabilities do not
(SAPLMA, Azaria & Mitchell 2023, arXiv:2304.13734; "the internal state of an LLM knows when it's
lying"); for VLM hallucination, linear probes on hidden states also beat token confidence (T69's
line of work). If the 4B's states over its own note carry truth, K2 could mark notes "unsure" at no
extra call.
**Data.** K2 v3 (`dev38_clean`); the 268 segments the local judge scored (E20 judge,
`data/e20/judgments_dev38_clean_…`; action wrong 41, food wrong 57); each matched to the call that
opened it (nearest call, as E32b). For each call the exact prompt is rebuilt (the E21 menu replayed
from the run's own Thing lines; smoke: 3 / 3 notes regenerate word for word, `data/runs/e42_smoke.log`)
and frame + prompt + the written note run once teacher-forced (`scripts/e42_probe_states.py`).
Features: residual stream after decoder layers 8, 16, 24 (of 32) and the final norm, mean over the
Action line's tokens (Food line's for food).
**Probe** (`scripts/e42_probe.py`): standardise, logistic regression (L2, C = 0.01, class-balanced),
leave one video out; AUROC of the pooled held-out scores for "wrong" vs correct / partly, bootstrap
95 % CI over segments. **Primary:** Action line, layer 16 (middle layer, as SAPLMA's best region),
fixed before; the other layers and the Food line are reported as secondary. A shuffled-label control
(labels permuted within video, 20 seeds) gives the chance level of this small set.
**Rule (as E32b).** Worth an "unsure" flag if the primary AUROC ≥ 0.65 with the CI's lower end > 0.5;
adopted as a filter only if dropping the 20 % highest-scored notes cuts judged "wrong" among kept
notes by ≥ 5 points. Caveat fixed now: 41 wrong actions is small; a met rule would be confirmed on a
second judged run before any adoption.

**E42 result (2026-11-18, `data/e42/states.npz`, `results/e42_probe.md`, `results/e42_text_control.md`).
Rule met on paper; explained by the note's words → not adopted.** 268 calls replayed exactly.

| Probe (leave one video out) | Action AUROC (41 wrong) | Food AUROC (57 wrong) |
|---|---|---|
| hidden states, layer 16 (**primary**) | **0.74** (0.65–0.83) | 0.72 (0.63–0.79) |
| hidden states, layers 8 / 24 / final norm | 0.73 / 0.73 / 0.76 | 0.74 / 0.72 / 0.70 |
| shuffled labels, mean (max of 20) | 0.54 (0.62) | 0.47 (0.55) |
| *control, post hoc:* the line's text alone (MiniLM) | **0.75** | **0.73** |
| *control:* the line's first word alone (one-hot) | 0.74 | 0.67 |
| hidden L16 within "holding" (69, 6 wrong) / "cutting" (53, 12 wrong) | 0.40 / 0.52 | – |

The pre-registered rule (AUROC ≥ 0.65, CI above 0.5) and the filter rule (dropping the top 20 % leaves
9 % wrong vs 15 %, − 6 points) are both met — but a text-only control, which I added after seeing the
result (and should have fixed beforehand), does exactly as well, and within one verb the states carry
nothing. The probe learns *which notes are often wrong* (all 14 "Action: none" notes are judged wrong,
cutting 23 %, stirring / pouring / taking 0 %), not whether *this* note is wrong. SAPLMA's setting
(true / false statements of the same form) controls for this; ours did not. So the 4B does not "know"
it misread a frame, consistent with E32b (it misreads rather than guesses). Not adopted; no blind page
(no gain beyond a word table). Useful by-product: "Action: none" (5 % of judged notes) is always judged
wrong — a cheap rule for K2's memory, to be tested as its own pre-registered change if wanted.

## E43 — Streaming on the Mac: the observer keeps a short continuous context (pre-registered 2026-11-18)

**Why.** One frame shows "holding", not "chopping" (E31 / E37): K2's observer sees each frame alone.
Streaming video LLMs keep a running cache instead (StreamingVLM [T158], ReKV [T159], StreamBridge
[T160]), but all are 7B on CUDA. Two facts make a Mac version possible: mlx-vlm 0.7.10 reuses the
prompt cache across chat turns with images (`apc.py`, `chat.py`), and **Qwen3.5 is a hybrid** — 3 of
4 layers are Gated DeltaNet with a fixed-size recurrent state, every 4th is full attention
(`mlx_vlm/models/qwen3_5/language.py`): a continuous context costs constant memory in most layers.
Author: "can't you still do it on mac?" (2026-11-17). Never tested on a hybrid model as far as T158–T162 show.

**E43a design.** Variant `food_any_stream4` = K2 v3's prompt, each call one turn of a chat that keeps
the last turns' frames, prompts and answers; a new episode every 4 calls (≈ 16 s at the 4 s cap);
later turns start "This frame is about N s after the previous one." Same gate, cap, memory
(claims + `anchor_names2`) and frames as K2 v3 (`dev38_clean`); run `dev43a`.
**Measures:** recall lift and verb named (E31), local-judge action wrong / food correct (E20 judge),
local-reader understanding (E29 screen), share of notes starting with "holding", identity (E30b), and
Mac seconds per call (median, p90).
**Rules (fixed before).** Adopted if recall lift ≥ K2 v3 + 3 **or** verb named ≥ + 5, with action wrong
≤ K2 v3 + 2, food correct ≥ K2 v3 − 3, understanding ≥ K2 v3 − 3, and median call ≤ 4 s (the cycle) on
the Mac. Smoke first (one video, 20 calls): answers in the three-line format, cost measured.
If E43a helps, E43b tries longer episodes with a sink + recent-window trim of the attention layers [T158].

**E43a result (2026-11-18, run `dev43a`, `data/runs/e43a_recall.log`, `data/runs/dev43a/eval/report.md`).**
**Not adopted** — both gain conditions and the cost condition fail. E31 recall (233 steps): verb named
**70 %** (K2 v3 75 %; rule ≥ + 5), both 40 % (45 %), recall lift **+24** (+26; rule ≥ + 3). Notes starting
"holding": 23 % (27 %). Mac call time median **4.8 s**, p90 7.7 s (K2 v3 2.5 / 2.8 s; rule ≤ 4 s). Same
2759 calls (the cap is on the video clock). Judge (action wrong / food correct) and local-reader
Local judge (`data/runs/e43a_judge.log`, 267 segments): action wrong 14 % (K2 v3 15 %), **food correct
68 %** (77 %; rule ≥ 74 % — a fourth failed condition). Local-reader understanding (`results/runs/dev43a/understanding.Lqwen359bmlx4bit.md`): **48 %** (41–55 %) vs
K2 v3 46 % (35–55 %) — within the E29 screen (< 8 points), not a gain.
Reading: seeing the previous 1–3 frames does not make the 4B name motion more often; it names fewer
verbs and food (the episode's earlier answers get repeated — smoke notes copied "= 2" lines across
turns). Cost grows because mlx-vlm re-prefills all frames when the new turn has an image
(`mlx_vlm/generate/dispatch.py:969`). E43b (longer episodes) was conditional on E43a helping → not run
as pre-registered; the append-only prefill fix is noted in TODO as an engineering idea, not a test.

## FU10 — Fusion with a K1-lite of the dataset's own recipe (pre-registered 2026-11-17)

**Why (author, 2026-11-17).** "Our graph is not prepared for the recipes in that dataset; they use a lot
more stuff and utensils. See if a simpler K1 — the list of steps and the ingredients and utensils of those
recipes — already helps, compared with only K2." Until now Fusion read K2 through K1 projected onto 7
egg classes: 57 % of dev steps (onion, tomato, chilli, garlic, milk, cilantro, pepper …) became `other`,
and FU5a found only 1 / 26 dev order errors visible to K1's rules. CaptainCook4D ships, per recipe, the
step list and a task graph (precedence edges) — a K1-lite that covers every step.

**K1-lite levels** (per dev recipe: Scrambled Eggs 23 steps, Herb Omelet 15; START / END dropped):
- **L1 steps:** the step texts only.
- **L2 + ingredients / utensils:** per step, its verb (text before "-", mapped to `e31_recall` families)
  and the kitchen nouns in its text (FU8's lexicon + the recipe's nouns, by rule); the recipe's
  ingredient / utensil list = their union.
- **L3 + order:** the task graph's edges as REQUIRES.

**FU10a — tracking and real errors (CPU; K2 v3 notes, `dev38_clean`, 14 dev videos).**
- *L1:* each call's note ("action; food") → MiniLM cosine to every step text; label = argmax, `bg` if
  below τ (τ leave one video out, as FU2 arm A).
- *L2:* score = [note verb family = step verb family] + max cosine(note food, step nouns) +
  [thing / food names one of the step's utensils]; a call naming nothing on the recipe's list counts as
  `bg` evidence; label = argmax, `bg` below τ (leave one out).
- *L3:* L2's scores as emissions exp(score / T) (T leave one out from {0.1, 0.2, 0.5}), a beam tracker
  (300 hypotheses of (done set, current step)) where a step may start once its task-graph parents are
  done, else at cost δ = 0.02 (as FU3); stay from leave-one-out mean durations; online.
- *Measures:* share of recipe-step calls (non-error steps) given the right step; non-step calls given a
  step; plurality per step. *Real errors* (`errors.csv`, dev): order errors (event = the erroneous step's
  start) and missing steps (hit = an alert naming the missing step), with an online detector "a step starts
  while a task-graph parent is not done" (3 of 4 calls, once per step): recall within [−10, +60] s, false
  alerts / 10 min on error-free stretches, precision.
- *Rules (fixed before):* K1-lite *helps tracking* if L3 (or L2) gets ≥ 10 points more recipe-step calls
  right than L1 with non-step calls given a step ≤ L1's + 5; on real errors, FU4's rule (recall ≥ 0.5
  within 60 s, ≤ 1 false alert / 10 min, precision ≥ 0.7). The K1 subset (7 classes) is reported beside
  FU3b so both graphs are compared on the same calls.

**FU10a result (2026-11-18): rules not met; the recipe's lists filter, but K2's notes are too thin to name its steps.**
`scripts/fusion/fu10a_k1lite.py` → `results/fusion/fu10a_k1lite.md`, `fu10a_est.jsonl` (1,372 recipe-step
calls, 454 between steps; 933 calls on error-annotated steps excluded):

| K1-lite level | recipe-step calls right (23 / 15 steps; chance ≈ 4–7 %) | non-step calls given a step | steps right (plurality) | on K1's 7 classes |
|---|---|---|---|---|
| L1 steps | 10 % | 41 % | 10 % | 12 % |
| L2 + ingredients / utensils | 12 % | **23 %** | 12 % | 18 % |
| L3 + order (beam, online) | 16 % | 33 % | 12 % | 16 % |
| *K1 graph (FU2 B / FU3 DAG online)* | – | – | – | *23 % / 25 %* |

- **Tracking rule not met** (L3 − L1 = +6 < 10). The ingredient / utensil list does what the author
  expected of it as a *filter*: false steps outside the recipe's steps halve (41 → 23 %). Naming the
  right one of 15–23 steps from a 4-s note stays rare.
- **On K1's own classes the hand-built K1 beats the parsed K1-lite** (25 vs 16–18 %): K1's curated
  phrases and the FU1 verb / food table carry knowledge the step texts do not. K1-lite's gain is
  coverage (all steps), not precision.
- **Real errors:** 11 / 76 order errors alerted within 60 s (14 %), 2 / 18 missing steps; 1.39 false-or-
  unconfirmed alerts / 10 min, precision 48 % → FU4's rule not met.
- **Data finding that matters for FU5:** only **17 / 76** dev order errors break the dataset's own task
  graph in the gold sequence. CaptainCook4D's "order error" mostly means "not in the recipe's written
  order", which the task graph (precedence only) allows. A detector that should catch them needs the
  written sequence as reference, not REQUIRES edges (`Notes/22` §5 q1, q4).
- Next (FU10c, after E39): the cross-recipe verb head as the step sensor for all recipe steps (verb
  family per second) with K2's food / thing for the object and K1-lite for the step's (verb, nouns).

**FU10c — pre-registered 2026-11-18 (after E39 / FU9b, before running).** FU10a's L2 / L3 with the verb
channel taken from E39's primary cross-recipe head instead of K2's action words: at each K2 call, the head's
per-second family posterior (`data/e39_family_post/eupe_vitb16/`, last second ≤ call time) gives
sv(step) = P(step's family) / max over families ≠ none, other (in [0, 1]); "names a verb" = argmax
family ∉ {none, other}. Variants: **head** (head only) and **both** (sv = max of words, head). Food,
utensil, τ fit and tracker unchanged (`scripts/fusion/fu10a_k1lite.py`, `FU10_VERB=head|both`).
*Rule:* the head *helps* K1-lite if L2 or L3 step calls right ≥ FU10a + 5 points (L2 12 %, L3 16 %)
with non-step given a step ≤ FU10a + 5 (L2 23 %, L3 33 %). Expected: not met (E39 crack 0 %, FU9b).

**FU10c result (2026-11-18, `FU10_VERB=head|both scripts/fusion/fu10a_k1lite.py`,
`results/fusion/fu10c_k1lite_{head,both}.md`; words rerun identical to FU10a).** **Not met.**
Head only: L2 10 % right / 20 % non-step, L3 16 % / 56 %. Both: L2 15 % / 27 %, **L3 25 %** (≥ 21 % met) but
non-step **63 %** (≤ 38 % not met); K1-class view L3 27 % (FU10a 16 %, FU3 K1 DAG online 25 %).
Real errors (both): order 14 / 76, missing 2 / 18, 1.39 alerts / 10 min, precision 39 %; head only
21 / 76 and 8 / 18 but 2.70 alerts / 10 min (precision 41 %). The head's verb lifts the tracker onto
recipe steps but also onto steps during background: a per-second verb is always some family, so it
gives evidence even when nothing on the recipe is happening. Same lesson as FU9b.

**FU10b — understanding with the recipe (GPU, local reader as E29).** The fixed reader answers the
618 dev questions from (i) K2's log alone (K2 v3: 46 %), (ii) log + the recipe's step list, (iii) log +
step list + ingredients / utensils. Added question type **recipe errors** (order errors and missing
steps from `errors.csv`, with decoys from other videos, as the `error` type) — unanswerable without a recipe.
*Rule:* the recipe *helps understanding* if (ii) or (iii) ≥ (i) + 5 overall with presence false-yes not
worse by more than 5 points (a recipe invites "yes" to steps that did not happen) — read with E29's
screen (≥ 8 points real).
*Addendum (2026-11-18, before running).* Script `scripts/fusion/fu10b_reader.py`, K2 v3 log
(`dev38_clean`, segments), local reader Qwen3.5-9B MLX 4-bit (E29), thinking off. Recipe text from
CaptainCook4D's task graph (steps, as FU10a) and, for (iii), the ingredient and utensil nouns of those
steps (ingredients read by hand off the step texts: the dataset ships no ingredient list; the FU10a
noun extractor gives stems such as "mov", "serv"); the block is headed as the plan, "not evidence that a step was done". Recipe-error questions
(frozen in `results/fusion/fu10b_recipe_questions.jsonl`): per video ≤ 6 order errors ("was X done out of
the recipe's order?", yes) and all missing steps ("did the person skip X?", yes), each with one decoy:
the same question about a step that another video of the recipe got wrong but this video did right (no).
All three conditions read the same question list (618 + recipe errors) in one prompt, so the comparator
is the rerun of (i) with that list, with K2 v3's 46 % shown beside it. Recipe errors scored
as balanced accuracy (chance 50 %), reported apart from the 5-type understanding; rule applies to the
5-type score as written.

**FU10b result (2026-11-18, `results/fusion/fu10b_reader.md`, log `data/runs/fu10b.log`). Not met — the
recipe does not help the reader.** Understanding (5 types, 618 questions, bootstrap 95 %): log only
**48 %** (41–54; K2 v3's standard run 46 %), + steps 47 % (41–51), + steps and lists 47 % (38–53); presence
false-yes 29 / 26 / 23 % (not worse). Answered 95 / 96 / 93 % of the 717 questions. Per type with
steps: "now" 42 → 49 % (the reader names the step in the recipe's words), "when ≤ 10 s" 20 → 15 %, presence
56 → 49 %. **Recipe errors** (99 questions, 58 real, balanced; chance 50 %): 48 / 45 / 54 % — the reader
says "yes" to almost every error question (missing steps: 94 % of real and 85 % of decoys called
skipped, with or without the recipe); with the lists, order-error decoys right 18 → 54 % but real ones
72 → 62 %. Reading: from K2's log a reader cannot tell which recipe steps were skipped or swapped —
the log does not record the absence of a step well enough; detecting recipe errors needs a step
tracker (FU3 / FU9), not a reader with the recipe.

## E40 — Doneness as drift since the pour (pre-registered 2026-11-17)

**Why.** `Notes/23` §4: the safety path (`D_t = 2`) has no input. Small VLMs cannot say "setting"
(E04), SigLIP calls 88 % of cook frames `scorched`, and CaptainCook4D has no doneness labels. Untested
idea: judge each cook against *its own start* — raw egg turning set is a one-way change in colour and
texture, so the light model's embedding should drift away from the first seconds after the pour and
level off as the eggs set. No labels beyond step times; works in any kitchen.

**Design.** Dev videos with an `eggs_into_pan` and a `cook` step. Reference = mean EUPE ViT-B/16
embedding of the first 5 s after `eggs_into_pan` starts; drift d(t) = 1 − cos(e_t, reference),
median-filtered over 9 s, for t from the pour to the pour + 600 s. Whole frame (the 1 fps features K2
already has); a pan-region crop only if the whole frame shows a signal. **Offline existence test:**
"done" = first time d reaches 90 % of its maximum over the window. Target = gold end of `cook` (the
cook's own judgement of done, a proxy). Baseline = pour start + mean `cook` duration (leave one video out).
**Rule (fixed before).** The drift deserves an online version (plateau detector) if its median absolute
error to the cook end is ≤ 0.75 × the baseline's and Spearman ρ(estimate, cook end − pour) ≥ 0.5.
Caveats: the cook end is a person's choice, not a measured doneness; hands and spatula move the frame.

**Result (2026-11-17): rule not met; whole-frame features do not see the eggs set.**
`scripts/e40_doneness_drift.py` → `results/e40_doneness_drift_{enc}.md` (13 dev videos):

| Encoder | median abs error | Spearman ρ | rule |
|---|---|---|---|
| EUPE ViT-B/16 (primary) | 63 s | 0.07 | not met |
| DINOv2-L | 29 s | 0.23 | not met |
| SigLIP 2 so400m | 32 s | 0.46 | not met |
| baseline: pour + mean cook duration | 52 s | – | |

- Inside the cook step the drift is **flat** (SigLIP: 0.04–0.09 from 30 s after the pour to 10 s before
  the cook end in 11 of 13 videos) and jumps only **after** the cook ends (plating, a new scene). The
  smaller DINOv2 / SigLIP errors come from that jump: the estimate finds the next step, not doneness.
- So the whole frame is dominated by hands, utensils and the view; whatever the egg does is below
  that variation. A pan-region version (crop from an open-vocabulary detector, drift on the crop only)
  is the remaining form of the idea, as **E40b**, judged by a within-cook trend, not by the cook end.

## E39 — A verb head that has never seen the egg recipes (pre-registered 2026-11-17)

**Why.** E37c (the light model's verb head proposes 3 verbs, the 4B picks) gave the largest weekend
gain, understanding 43 → 52 % (local reader) and the only rise on "now", but was not adopted: the
head was trained on the same two recipes it was tested on, so part of the gain could be recipe prior.
CaptainCook4D has 22 other recipes (351 recordings), so the fair test is inside the one dataset.

**Design.** EUPE ViT-B/16 1 fps features of the 351 other recordings (`scripts/fetch_other_recipes.py`,
`scripts/e39_embed.py`). Label per second = verb family (`e31_recall.verb_family` of the step's verb)
of the active step, `none` outside steps, `other` for verbs outside the families. Logistic regression as
E37b. **Primary training set: other recipes, persons not in dev (3, 4, 6)** — no egg benchmark recipe, no
dev person or kitchen; secondary: all other recipes (person overlap reported). Some other recipes use
eggs (e.g. Microwave Egg Sandwich): generic verb knowledge, allowed, counted in the result.
Test: the 14 dev videos, in-step seconds (as E37b).
**Rules (fixed before).** (1) The head *holds* off-recipe if top-1 family ≥ 40 % (always-"heat" 32 %,
in-recipe head 49 %) and top-3 ≥ 80 % (three commonest 77 %). (2) If it holds, **E39c**: K2 v3's
observer with the cross-recipe head's top-3 as hints (E37c's mechanism); adopted if local-reader
understanding ≥ K2 v3 + 5 points (screen line E29: ≥ 8 reads as real), local-judge action wrong ≤ K2
v3 + 2, and off-recipe action wrong ≤ 27 % (E37a 22 % + 5; E37c's in-recipe head had 38 %).
(3) **FU9b**: FU9 with this head, K1 class emission = its verb family's scaled likelihood
(crack → crack; mix_eggs → mix; season, eggs_into_pan → add; heat_fat, cook → heat; plate → take /
other), same rules as FU9.

**Result (2026-11-18, `scripts/e39_cross_recipe_head.py`, `results/e39_cross_recipe_head_eupe_vitb16.md`).**
Rule (1) **not met, narrowly**: primary head (203 recordings, 22 recipes, 176 575 s, no dev person)
top-1 **44 %** (≥ 40 % met) but top-3 **78 %** (< 80 %; three commonest 77 %). All persons (350
recordings): 45 % / 79 %. Per family (primary, top-1): heat 62 %, peel 56 %, take 49 %, cut 44 %, add 39 %,
mix 18 %, **crack 0 %** (439 s), stop 0 %. The off-recipe head is 5 points below the in-recipe one
(E37b 49 % / 81 %), so most of the verb signal transfers — but not the egg-specific verbs: cracking
barely occurs in the other recipes, and mixing eggs looks unlike stirring a pot. Doubling the training
persons adds 1 point. → **E39c not run** (rule 2 conditional on rule 1). Interpretation: E37c's gain
was partly recipe prior; a verb proposer for a new recipe needs that recipe's (or a near one's)
examples, which K1-lite (FU10) could supply as text but not as pixels.

**FU9b result (2026-11-18, `scripts/fusion/fu9_soft.py eupe_vitb16 e39`,
`results/fusion/fu9_soft_eupe_vitb16_e39.md`).** **Not met.** Head argmax right on 22 % of K1-step
seconds (FU9 in-recipe EUPE 48 %). Best tracker (β = 1, DAG lag 32 s): **37 %** K1-step calls right,
**45 %** non-K1 given a step (rule ≥ 53 % / ≤ 23 %; FU3b words 43 % / 18 %). Detection: best recall ≤ 60 s
19 % at 1.9 false alerts / 10 min, precision ≤ 8 %. The family → K1-class mapping is many-to-one (season
and eggs_into_pan both "add", heat_fat and cook both "heat") and crack has no signal, so the
per-second evidence cannot separate the K1 steps; the REQUIRES DAG recovers some order (22 → 37 %) but
not enough. A cross-recipe light head does not replace K2's words as step evidence for an unseen recipe.

## FU9 — Fusion: soft per-second evidence from the light model instead of words (pre-registered 2026-11-17)

**Why.** FU4 / FU6: order alerts need K2 to name the current step on ≥ 75 % of calls during it; K2 v3
does 36 %. The bottleneck may be the *channel*, not the seeing: every 4 s the evidence is squeezed into
one sentence, then one label (FU2), and whatever the sentence leaves out is lost. E37b showed a linear
head on the light model's 1 fps features names the verb family 49–56 % (top-3 81–85 %) against the 4B's
30 %. Hybrid HMM decoding of frame-level classifier posteriors (scaled likelihood p(c | x) / p(c),
Bourlard & Morgan; the standard in action segmentation, e.g. [T88] and FU3's [T157]) gives the
tracker a soft reading every second instead of a hard label every 4 s. Never tested here.

**Design.** Head: logistic regression (as E37b, C = 0.05, balanced) on EUPE ViT-B/16 1 fps features
(K2's light model; DINOv2-L as a reference row), one frame, classes = the 7 dev K1 classes + `other`
(non-K1 steps and time outside steps), leave one video out over the 14 dev videos. Tracker: FU3's
REQUIRES DAG (576 states, δ = 0.02) at 1 s steps; stay probabilities from leave-one-out mean
durations in seconds; P_START per second = 1 − 0.95^(1/4) (FU3's 0.05 per 4 s); emissions
(p(c | x) / p(c))^β, **β = 0.25 primary** (about one independent reading per 4 s: neighbouring seconds
are correlated), β = 1 reported. Detectors as FU4 / FU6: argmax per second with 12-of-16 s, DAG
online and DAG lag 32 s (alert mass ≥ 0.5), each also once per violated step; cooldown 60 s.
Synthetic edits: FU4's deletions and swaps applied to the per-second stream (13 K1-clean videos).
**Check first:** one-hot gold posteriors must reproduce FU4's oracle (≈ 99 % / 0.06).

**Caveat fixed in advance.** Same two recipes in train and test: the head learns recipe scenes, so
FU9 is an optimistic bound for a recipe-specific head. **FU9b** repeats it with E39's cross-recipe head
(verb families mapped to K1 classes), the deployable version.

**Rules (fixed before running).**
- *Detection:* FU4's rule — some detector reaches recall ≥ 0.5 within 60 s at ≤ 1 false alert / 10 min
  on unedited streams and precision ≥ 0.7 on edited ones → order alerts viable with soft evidence.
- *Tracking:* scored at FU2's call times with FU3's code (nearest earlier second); adopted for Fusion's
  step belief if DAG lag 32 s gets ≥ 53 % of K1-step calls right (FU3b best 43 % + 10) with non-K1
  calls given a K1 step ≤ 23 % (FU3b 18 % + 5).
- *Cost:* head + tracker < 0.1 s per second on the Mac CPU (the encoder already runs).

**Result (2026-11-17): tracking rule met with DINOv2-L (not with EUPE, the primary); detection rule not met.**
`scripts/fusion/fu9_soft.py` → `results/fusion/fu9_soft_{eupe_vitb16,dinov2_l14,…_oracle}.md`.
Check passed: one-hot gold posteriors give DAG once-per-step recall 91–93 % at 0.04 false alerts / 10 min
(FU4's oracle 99 % / 0.06 on call streams).

| Head | per-second right (K1 steps) | DAG lag 32 s: K1-step calls right | non-K1 given a step | best detector: recall ≤ 60 s / FA per 10 min / precision |
|---|---|---|---|---|
| K2 words (FU3b, arm D) | – | 43 % | 18 % | 42 % / 0.84 / 33 % (FU4, arm B 3-of-4) |
| EUPE ViT-B/16 (primary) | 48 % | 49 % (β 0.25), 50 % (β 1) | 13–16 % | 16 % / 0.09 / 69 % |
| DINOv2-L (reference) | 51 % | **56 %** (both β) | **8–11 %** | 34 % / 0.79 / 45 % |

- **Tracking:** the soft readings beat K2's words for *where in the recipe* (DINOv2 +13 points, under half
  the false steps); EUPE +6/+7 misses the +10 bar. A head on the light model is a better step sensor than
  the observer's sentence, as E37b suggested for verbs.
- **Detection:** fewer false alerts than any word-based detector (0.04–0.4 / 10 min) but recall 15–34 %:
  a 48–51 % per-second head is still far below FU6b's ~75 % requirement, and a deleted parent's scene is
  often similar to its neighbours' (crack ≈ mix in a bowl), so the head "sees" it anyway.
- **Caveat (pre-registered):** same two recipes in train and test — optimistic. FU9b (E39's cross-recipe
  head) is the deployable test. DINOv2-L is 300M parameters (E15e: slower than EUPE on the Mac; within
  the 1 fps budget). Cost timing in the table is not valid (cached posteriors); re-measure in FU9b.
- Next, pre-registered before running: **FU9c** joint emissions (head × K2 labels, both channels), the
  natural fusion of the two sensors.

**FU9c (pre-registered 2026-11-18).** Emission per second = head^β × (at seconds with a VLM call) FU3's
leave-one-out P(K2 label | step) for arm B (the Mac matcher), i.e. two conditionally independent
channels; K2's evidence moves with its frames in the synthetic edits. Same heads (EUPE primary, DINOv2
reference), trackers, detectors and rules as FU9; additionally the joint version is *better than either
channel* if its DAG lag 32 s tracking beats both FU9 (same head) and FU3b by ≥ 3 points.

**FU9c result (2026-11-18): not better than the head alone; K2's words add almost nothing.**
`results/fusion/fu9_soft_{eupe_vitb16,dinov2_l14}_joint.md`. DAG lag 32 s, K1-step calls right:
EUPE 49 / 50 → 51 / 51 % (β 0.25 / 1), DINOv2 56 / 56 → 56 / 55 %; non-K1 given a step unchanged
(8–15 %). Detection unchanged (best: DINOv2 DAG online once per step 16 % recall at 0.04 / 10 min,
precision 85 %). With arm B's labels silent on 64 % of calls (FU1) and their emission table nearly
flat outside a few classes, the head dominates. Reading: for *where in the recipe*, the light model's
per-second head is the sensor; the VLM's notes are for *what / which thing* (K2's understanding).

## FU8 — Fusion: wording the suggestion (2026-11-17, done: template stays)

Eighth Fusion experiment (`Notes/22` §3: a small model words the alert from facts only, checked by
code against K1 + K2 [T150, T151], template fallback). Cases: every K1 gold step start on dev whose
class has K1 REQUIRES parents; for each parent, the alert "parent not seen before this step"
(hypothetical: the wording, not the detection, is tested). Facts given: the missing step's and the
current step's K1 phrases, their K1 ingredients and tools, and K2 v3's current action and food
entries at that time. Arms: **template** ("Did you <missing step> before <current step>?");
**Gemma 4 E4B** (MLX 4-bit, local); **Qwen3.5 4B** (the observer model, already loaded in
deployment); both temperature 0, ≤ 15 words, "use only these facts". Code check per message:
every kitchen word (food, tool, appliance lexicon) is in the facts; no number, duration or
temperature not in the facts; no safety claim (burn, hot, fire, danger, careful) unless a K1 safety
bound is in the facts (none here); names the missing step (its verb or main ingredient); ≤ 15 words.
Rule (set before): an LLM arm replaces the template if ≥ 95 % of its messages pass every check;
otherwise the template stays, and an LLM may only be used gated by the check (failures → template),
reported with its pass rate. Author labels (correct / incorrect / safety-critical, `Notes/05` §H3)
on a blind page of ≤ 3 arms follow; `k2/AUTHOR_REVIEW.md`. `scripts/fusion/fu8_wording.py`.

**Result (2026-11-17): neither local model reaches 95 %; the template stays.**
`results/fusion/fu8_wording.md`, messages in `fu8_messages.jsonl` (75 cases):

| Arm | all checks | unsupported kitchen word | invented number | safety claim | names the missing step | ≤ 15 words | stricter: the missing step's verb, no safety claim (post hoc) |
|---|---|---|---|---|---|---|---|
| template | 100 % | 0 | 0 | 0 | 100 % | 100 % | 100 % |
| Gemma 4 E4B | 83 % | 0 | 0 | 5 % | 85 % | 100 % | 60 % |
| Qwen3.5 4B | 92 % | 0 | 0 | 1 % | 92 % | 100 % | 61 % |

- **Rule not met** (≥ 95 %): the template ("Did you heat pan with oil or butter before you pour eggs in
  pan?") stays. Stiff, but always the right step.
- The pre-registered "names the missing step" check was too lenient: the missing step's ingredient
  ("egg") is in almost every message. Requiring its verb (post hoc, reported, not used for the
  decision) leaves 60–61 %. Typical failures: telling the cook to go on with the current step
  ("Pour eggs into the pan. Whisking in the bowl is next." when cracking is missing), mixing K2's
  view into the instruction ("Pour the yellow curry into the hot pan with oil or butter"), invented
  doneness ("Eggs look perfectly cooked and fluffy"). No model invented a kitchen word, number or time.
- K2's food line pulls the models off the instruction (other foods in view); the code check cannot
  see whether the instruction is *right*, only whether its words are supported [T150, T151].
- An LLM gated by the strict check would word ~60 % of alerts, the template the rest; not adopted
  before the author's labels.
- **Author review:** blind page `results/fusion/fu8_review.html` (3 arms shuffled per case, key in
  `fu8_review_key.json`; `scripts/fusion/fu8_review_page.py`); labels → `k2/AUTHOR_REVIEW.md`.

## FU7 — Fusion: waiting for a pause (2026-11-17, done: rule met on paper, not adopted)

Seventh Fusion experiment (`Notes/22` §3–4: a non-urgent suggestion waits ≤ 15 s for a pause;
interruption cost, T-refs in `Notes/22` §2). Alert moments: every K1 gold step start on dev + 12 s
(when FU4's 3-of-4 detector would fire on a child step: the person is busy, the hard case).
Pause signals, online from K2 v3 (`dev38_clean`): **P1 steady memory** (the action entry has not
changed for ≥ 8 s); **P2 idle note** (the latest call's action has no verb family: holding,
standing, looking); **P1 or P2**; reference **gold gap** (between two gold steps). Measures: share
of alerts with a pause starting within 15 s, median added delay, and how often a K2 pause falls in a
gold step (the person is in fact busy). `scripts/fusion/fu7_pause.py`.
Rule (set before): pause-waiting is adopted for non-urgent suggestions if some K2 signal finds a
pause within 15 s for ≥ 70 % of alerts; otherwise non-urgent suggestions are shown at once on the
visual channel (no audio), and audio stays for K1 safety bounds only.

**Result (2026-11-17): the K2 signals "find a pause" quickly because they are on most of the time;
they do not mark real breaks.** `results/fusion/fu7_pause.md` (99 alert moments):

| Pause signal | share of time on | alerts with a pause ≤ 15 s | median added delay | its time inside a gold step |
|---|---|---|---|---|
| P1 steady memory (≥ 8 s) | 38 % | 76 % | 1.2 s | 88 % |
| P2 idle note | 36 % | 60 % | 0.5 s | 77 % |
| P1 or P2 | 66 % | 96 % | 0.5 s | 83 % |
| gold gap (reference) | 16 % | 34 % | 6.2 s | 0 % |

- By the letter of the rule P1 (76 %) and P1 or P2 (96 %) pass. But 84 % of all time is inside a
  gold step, and P1's "pauses" are inside one 88 % of the time: no better than chance. P2 is
  slightly better (77 %). The rule asked only for a pause *soon*, not a *real* pause; it was badly
  posed, and I do not adopt pause-waiting on it.
- Real breaks between steps are rare: only 34 % of alert moments have one within 15 s (median
  6 s). Deferring to breakpoints [T125] would mostly mean waiting past 15 s.
- **Decision:** non-urgent suggestions are shown at once on the visual channel (no audio); audio
  only for K1 safety bounds. A real breakpoint signal would be a step-boundary detector, e.g. the
  light model's boundary score (E15), not K2's notes; left for the deployment write-up.

## FU6b — Fusion: the spurious-label rate (2026-11-17, done: K2 requirement located)

Set after FU6's result (no grid cell met the rule, even s = w = 0, with q fixed at 0.072). Sweep
q ∈ {0, 0.01, 0.02, 0.04, 0.072} at w = 0.1 and s ∈ {0.25, 0.5, 0.64}, 3 seeds, detectors as FU6
plus **raw 3-of-4 with the parent counted as seen only after 2 labels** (a single spurious parent
label then cannot hide a deviation); the new detector also on the real B / D / oracle labels.
Rule: the K2 requirement is the largest q (with s) where some detector meets FU4's rule; if none
meets it even at q = 0, silence and wrong classes alone rule the path out at K2's level.
`scripts/fusion/fu6b_spurious.py`.

**Result (2026-11-17): the rule is met only where K2 names the step on ≥ 75 % of K1-step calls and
gives ≤ 4 % spurious K1 labels elsewhere.** `results/fusion/fu6b_spurious.md` (recall ≤ 60 s /
false alerts per 10 min / precision; detector: 3-of-4, parent seen twice):

| silent s \ spurious q | 0 | 0.01 | 0.02 | 0.04 | 0.072 |
|---|---|---|---|---|---|
| 0.25 | 81 / 0.54 / 76 ✓ | 71 / 0.36 / 76 ✓ | 62 / 0.15 / 80 ✓ | 54 / 0.32 / 74 ✓ | 44 / 0.13 / 85 |
| 0.5 | 57 / 0.43 / 65 | 51 / 0.32 / 69 | 50 / 0.36 / 70 (edge) | 46 / 0.23 / 77 | 29 / 0.21 / 71 |
| 0.64 | 45 / 0.47 / 59 | 35 / 0.30 / 69 | 28 / 0.19 / 73 | 28 / 0.19 / 65 | 19 / 0.19 / 61 |

- Requiring two labels before a parent counts as seen is the better detector wherever noise is low
  (s = 0.25, q = 0.02: 62 vs 38 % for plain 3-of-4); on real K2 labels it adds recall but also false
  alerts (B 31 % / 1.07 / 26 %, D 39 % / 1.46 / 24 %): still far from the rule.
- **K2 requirement for recipe-order alerts (at w = 0.1):** silence ≤ 0.25 and spurious ≤ 0.04 per call.
  K2 v3 (arm B): silence 0.64, wrong 0.36, spurious 0.072. The gap is mostly silence: K2 names the
  step's verb and food on a third of K1-step calls. The observer change most likely to close it is
  the one E31 / E37 point to: the missing verb (a verb head on the 1 fps encoder, top-3 confirmed by
  the VLM, `Notes/21` §8). This goes to the deployment write-up as the requirement on K2.
- Caveat: the noise is i.i.d. (FU6's validity check: real K2 does better than its i.i.d. copy), so the
  real requirement may be somewhat looser.

## FU6 — Fusion: how good must K2 be? (2026-11-17, done: no cell meets the rule)

Sixth Fusion experiment (`Notes/22` §4; cf. T89). FU4's machinery on the oracle labels degraded
i.i.d. per call: a K1-step call becomes silent with probability s, else the wrong K1 class with
probability w; a non-K1 call gets a random K1 class with probability q = 0.072 (K2 v3 arm B's rate).
Grid s ∈ {0, 0.25, 0.5, 0.64}, w ∈ {0, 0.1, 0.2, 0.36}, 3 seeds. K2 v3 (arm B) measured at
s = 0.64, w = 0.36, q = 0.072 (arm D: 0.55, 0.28, 0.158). Detectors: raw, raw 3-of-4, DAG online,
each **once per violated step** (a step alerts at most once until its parent is seen; FU4's rules
re-fired every 60 s on a deviation that never resolves, which capped precision even with oracle
labels at 62–87 %); the real B and D labels rerun with the once-only rule for comparison with FU4.
δ sweep for the DAG (0.02, 0.1, 0.3) at the K2 point. Validity check: the simulated K2 point should
give recall and false alerts within ~10 points / 0.5 per 10 min of the real arm B; if not, i.i.d.
noise misses K2's persistence (FU1: 30 %) and the curve is optimistic.
Rule (set before; a location, not an adoption): report the (s, w) region where some detector meets
FU4's rule (recall ≥ 0.5 within 60 s, ≤ 1 false alert / 10 min, precision ≥ 0.7). The K2 target for
recipe-order alerts is the largest silence rate s inside that region at w ≤ 0.2; it goes to the
deployment write-up as the requirement on K2 (with the observer change that could reach it).
`scripts/fusion/fu6_noise_sweep.py`.

**Result (2026-11-17): no cell meets the rule, not even perfect labels on K1 steps; the binding
noise is the spurious rate q, which the grid held fixed.** `results/fusion/fu6_noise_sweep.md`
(cells recall ≤ 60 s / false alerts per 10 min / precision):

- Real labels, once per step: B raw 3-of-4 27 % / 0.73 / 29 %; D 18 % / 0.23 / 32 %; oracle 88 % /
  0.06 / 78 % ✓ (raw 100 % ✓, DAG 69 % / 96 % ✓). Once-per-step lowers K2's recall from FU4 (42 → 27 %):
  an early spurious alert uses the step's one alert.
- Degraded oracle at q = 0.072: best cell s = 0, w = 0 with 3-of-4 at 26 % / 0.00 / 89 %; recall falls
  with s and w (0.64 / 0.36: 3 %). Raw always ≥ 1.3 false alerts / 10 min.
- Mechanism: a single spurious parent label (e.g. "crack" during chopping) marks the parent as done,
  so the later deviation never shows; q, not silence, decides.
- Validity check **failed**: the simulated K2 point is worse than real K2 (3-of-4 3 % vs 27 %): K2's
  errors are structured (FU1: they cluster on certain steps), not i.i.d., so this curve is
  pessimistic for K2, not optimistic as feared.
- δ sweep: a looser DAG (δ = 0.3) alerts at 13 % / 0.28 / 30 % on real B: still far off.
- Next: FU6b sweeps q and a detector that needs two labels before a parent counts as seen.

## FU4 — Fusion: order / omission detector on synthetic K1 deviations (2026-11-17, done: not viable with K2 v3)

Fourth Fusion experiment (`Notes/22` §4; synthetic edits as T90). Streams: the per-call labels of
FU2 (arm B, the Mac; arm D, the 5090) and an **oracle** (gold class as the label: perfect K2, the
ceiling) for the 13 dev videos whose K1 sequence is K1-clean (FU5a: all but 22_41). Edits, one per
stream, on the call stream: **delete** every call of a K1 step that has a REQUIRES child later in the
video (crack, heat_fat, eggs_into_pan, cook; later times shifted back), event = the child's first
call; **swap**: move the first block of a child before its parent (mix_eggs before crack; cook
before eggs_into_pan), event = the moved block's first call. Detectors: **raw** (a call labelled
with a step whose REQUIRES parent was never labelled before; 60 s cooldown); **raw 3-of-4**; **DAG
online** (FU3's tracker: alert when the posterior mass of "current step with a parent not done"
≥ 0.5); **DAG lag 32 s** (FU3b, the alert is given 32 s after the call). Tracker parameters as FU3,
emissions leave-one-video-out. `scripts/fusion/fu4_detector.py`.
Measures: false alerts per 10 min on the unedited 13 streams; event recall with an alert in
[event − 10 s, event + 30 s] and [event − 10 s, event + 60 s]; median time to alert; alert precision
on edited streams (alerts in the window / all alerts).
Rule (set before): the order / omission path is viable for Fusion if some non-oracle detector has
recall ≥ 0.5 within 60 s at ≤ 1 false alert per 10 min on the unedited streams and precision ≥ 0.7
on the edited ones; if only the oracle passes, the limit is K2's evidence and FU6 says how much
better K2 must be.

Fix before the results were read: the raw flag first fired only on a step's first label, so 3-of-4
could never fire; it now flags every call labelled with a step whose parent was never labelled (as FU1).

**Result (2026-11-17): rule not met; only the oracle passes. The limit is K2's evidence.**
`results/fusion/fu4_detector.md` (67 edited streams: 46 deletions, 21 swaps; 178 min unedited):

| Labels | Detector | false alerts / 10 min | recall ≤ 30 s | recall ≤ 60 s (95 % CI) | median delay | precision |
|---|---|---|---|---|---|---|
| B | raw | 2.20 | 54 % | 60 % (40–79) | 4 s | 22 % |
| B | raw 3-of-4 | 0.84 | 34 % | 42 % (25–60) | 14 s | 33 % |
| B | DAG online / lag 32 s | 0.00 | 0 % | 1 % | 40 s | 1 / 1 |
| D | raw | 1.01 | 28 % | 31 % (20–44) | 8 s | 16 % |
| D | raw 3-of-4 | 0.23 | 18 % | 19 % (12–26) | 16 s | 34 % |
| D | DAG online / lag 32 s | 0.00 | 0 % | 0 % | – | – |
| oracle | raw | 0.06 | 99 % | 99 % (95–100) | 0 s | 83 % |
| oracle | DAG online | 0.06 | 66 % | 67 % (57–78) | 4 s | 87 % |
| oracle | DAG lag 32 s | 0.06 | 1 % | 61 % (51–72) | 32 s | 77 % |

- With K2's labels, no detector reaches recall ≥ 0.5 at ≤ 1 false alert / 10 min with precision ≥ 0.7.
  The best trade-off (B, 3-of-4) is under the budget but finds 42 % at 33 % precision.
- **The DAG tracker never alerts on K2's labels:** with 64 % silent calls (FU1) the cheapest
  explanation of "a child step without its parent" is a parent K2 did not see (cost δ is larger
  than one missed call). Right for tracking (FU3b), wrong for detection: the same belief cannot
  both forgive gaps and flag them. With oracle labels it does (67 %, precision 87 %).
- Precision is also lowered by repeated alerts: a deleted parent never appears, so the raw rules
  fire again after each 60 s cooldown (one alert per violation would raise precision, not recall).
- Synthetic streams are re-timed at one call per 4 s (real gaps are longer); deletions remove a
  whole step, the easiest omission to see.
- Next: FU6 degrades the oracle labels towards K2's noise to find how good K2 must be, and sweeps δ.

## FU5a — Fusion: which dev errors are deviations by K1? (2026-11-17, done: a data check)

Before FU5 (H3 offline on "the 68 K1-covered dev errors"): CaptainCook4D tags order errors against
its own task graph, which includes steps K1 does not know. Check by code (no model, no rule needed):
the gold sequence of K1 classes per dev video against K1's REQUIRES edges projected onto classes
(as FU3); a missing step counts as a K1 deviation if a REQUIRES child of it was done.
`scripts/fusion/fu5a_k1_deviations.py` → `results/fusion/fu5a_k1_deviations.md`.

**Result: by K1's own rules almost none of them are deviations.** Order errors: **1 of 26** breaks a
K1 REQUIRES edge (22_41, whisk before crack). The other 25 are out of order only against steps K1
does not have ("heat the pan before preparing ingredients", "crack after cooking the tomatoes");
heating the fat before cracking is justified variation in K1. Missing steps: **0 of 11**: K1 has no
REQUIRES edge from whisking or seasoning to a later step (skipping either is not a K1 violation;
seasoning has a preference point for *when*, not *whether*), and 22_137 stops after cracking.
Consequence: FU5 as planned has ~1 positive with K1 as the reference, so H3 cannot be measured on
CaptainCook4D's real order / omission errors against K1. Options for the author (`Notes/22` §5):
CaptainCook4D's task graphs as the reference for these videos; or K1 plus a completeness rule (every
step on the chosen branch is required, checked at plating); FU4's synthetic deviations against K1
run either way.

## FU3b — Fusion: fixed-lag step tracking (2026-11-17, done: adopted with arm D)

Follow-up of FU3 (set after FU3's result, before this run): the offline DAG tracker gains where
the online one does not (FU2 arm D: 55 vs 25 %), so the online tracker decides too early. Fixed-lag
smoothing gives each call's estimate L calls later (L = 4, 8, 15: ~16, 32, 60 s), on arms B and D,
same parameters as FU3. Fusion's "missed / out-of-order step" alerts can afford a delay (a pause
alert is not urgent; burn alerts come from K1 safety bounds, not this path). Rule: a lag ≤ 32 s is
adopted for the step belief that drives order / omission alerts if it beats online argmax by
≥ 10 points on K1-step calls with a non-K1 rate no higher than argmax's + 5 points.

**Result (2026-11-17): met with the LLM matcher (arm D), missed by one point with arm B.**
`results/fusion/fu3_tracking_B.md`, `fu3_tracking_D.md` (K1-step calls right / non-K1 calls given a
K1 step / K1 steps right by plurality):

| Tracker | arm B | arm D |
|---|---|---|
| online argmax | 23 % / 7 % / 16 % | 33 % / 16 % / 29 % |
| DAG online | 25 % / 10 % / 25 % | 25 % / 15 % / 17 % |
| DAG lag 16 s | 32 % / 12 % / 29 % | 37 % / 18 % / 40 % |
| **DAG lag 32 s** | 33 % / 13 % / 33 % | **43 % / 18 % / 40 %** |
| DAG lag 60 s | 32 % / 14 % / 32 % | 48 % / 19 % / 44 % |
| DAG offline | 34 % / 17 % / 32 % | 55 % / 16 % / 49 % |

- Arm D at 32 s: +10 points over its online argmax with +2 non-K1: **rule met**. Arm B at 32 s: +10
  with +6 non-K1 (bar + 5): missed by one point.
- **Decision:** Fusion's step belief for order / omission alerts = REQUIRES DAG + 32 s fixed lag over
  the local LLM matcher (D). D costs one text call per distinct note (~3.5 s with the 9B on the Mac,
  too slow next to the 4B observer; feasible on the 5090; notes repeat, so a cache helps). On the Mac,
  arm B with the same tracker is the fallback (33 %).
- Step-to-step switches fall from 4.9 to 1.1 per 10 min (D), so the belief is also steadier.
- What it does not fix: even the offline upper bound is right on about half of K1-step calls (55 %).
  Evidence stays the limit (FU1: silent calls), and FU4 / FU5 must show whether this is enough to
  separate real order / omission errors from tracker mistakes.
- Source for fixed-lag smoothing: Särkkä, *Bayesian Filtering and Smoothing* [T156]; HMM forward–backward [T157].

## FU3 — Fusion: a step tracker over matched labels (2026-11-17, done: prior alone not enough)

Third Fusion experiment (`Notes/22` §3–4). Input: FU2's per-call labels (the adopted arm). At every
VLM call the tracker estimates which K1 step the person is doing now, or `bg` (none of K1's),
online. Arms: **argmax** (the call's own label, no memory); **free HMM** (same emissions and
durations, any step may follow any step: smoothing alone); **chain** (one fixed order, K1's most
common NEXT order crack → mix → season → heat fat → eggs into pan → cook → plate; others at cost δ);
**DAG** (state = completed steps + current step; a step starts freely once its K1 REQUIRES
parents are done, projected onto classes: crack → mix_eggs, eggs_into_pan; heat_fat →
eggs_into_pan, cook; eggs_into_pan → cook → plate; season free; else at the omission cost δ = 0.02);
**DAG offline** (forward–backward, the whole video: an upper bound standing in for Drop-DTW).
Emissions P(label | step) and mean step durations are estimated leave-one-video-out from dev gold
(K1 has durations for 2 of 25 nodes, `Notes/22` §5 q3). Fixed by hand, not tuned: δ = 0.02,
P(a step starts | bg) = 0.05 per call, after a step ends bg vs next step 0.5, Laplace 1.
`scripts/fusion/fu3_tracking.py`. Measures (calls on steps without an error annotation): share of
K1-step calls with the right current step, share of non-K1 calls given a K1 step, K1 steps whose
plurality estimate is right, step-to-step switches per 10 min (jumpiness).
Rule (set before; a dry run on arm B with partial LLM answers was seen, parameters were not changed
after it): the DAG prior is adopted for Fusion if it beats argmax by ≥ 10 points on K1-step calls
at no higher non-K1 rate; the chain is enough if the DAG is within 5 points of it (the DAG is then
kept only for its branches, which CaptainCook4D's two recipes barely test). If no online tracker
beats argmax by ≥ 10 points, the bottleneck is evidence (FU1: 64 % of K1-step calls are silent),
not the prior, and Fusion's step belief must lean on durations and K2's memory entries, not calls.

**Result (2026-11-17): no online tracker beats argmax by 10 points; the evidence is the bottleneck.**
`results/fusion/fu3_tracking_{B,C,D}.md`. On arm B (adopted by FU2): argmax 23 %, free HMM 26 %,
chain 26 %, DAG 25 % of K1-step calls right (non-K1 calls given a K1 step 7 / 12 / 10 / 10 %); offline
DAG 34 %. Arm C the same within 2 points. Arm D: online trackers are *worse* than argmax (33 → 25 %),
the offline DAG much better (55 %). The priors make the belief steadier (switches 2.7 → 1.4 per
10 min on B, 4.9 → 1.7 on D) but not more often right online: a step is recognised late, after
enough calls. The offline gain led to FU3b (fixed lag). Chain vs DAG: within 1–2 points; the two
CaptainCook4D recipes barely test branches.

## FU2 — Fusion: matching K2 notes to K1 steps (2026-11-17, done: B adopted, C not)

Second Fusion experiment (`Notes/22` §4). Each VLM call of K2 v3 (`dev38_clean`, Action + Food
lines) gets one label: a K1 action class (the 11 of `config/label_map.yaml`, of which 7 occur on
dev) or `other`. Gold = the class of the CaptainCook4D step at the call's time (`other` for
non-K1 steps and between steps). Arms:
- **A, whole note, one cosine:** MiniLM (all-MiniLM-L6-v2) between "action; food" and each class's
  K1 node phrases (`k1/data/k1/graph.final.json` action phrases + variants; node → class by hand,
  in the script); `other` below a threshold τ, chosen leave-one-video-out (LOVO) on dev.
- **B, per channel:** verb family by code (`scripts/e31_recall.py`) + food by word stems or MiniLM
  cosine to K1 ingredient words (FU1 table); several fitting classes → the one with the highest A
  cosine; none → `other`.
- **C, B + local LLM tie-break:** where B has ≥ 2 fitting classes, take the LLM's choice if it is
  one of them.
- **D, local LLM alone (reference):** Qwen3.5 9B MLX 4-bit, text only, thinking off, temperature 0:
  the note and a numbered list of the 11 K1 steps + "none of these" (`scripts/fusion/fu2_llm.py`,
  one answer per distinct note, cached).
Measures (calls on steps without an error annotation; error steps reported apart): **precision
of K1 labels** (share of calls given a K1 class whose gold is that class; Fusion's false alerts
start here), **coverage** (share of K1-step calls given the right class), `other` recall,
macro-F1 over the 8 dev classes, step-level plurality (the most frequent K1 label among a K1 step's
calls is right), and ECE of the label being right for A and B (confidence: softmax of cosines,
T = 0.05; B divides it among fitting classes).
Rule (set before): B replaces A for Fusion if its precision is ≥ 5 points higher with coverage no
more than 5 points lower; C is adopted only if it adds ≥ 5 points of precision or coverage over B;
D is a reference (one LLM call per note is too slow for the Mac in real time). The
matched stream is usable by the tracker only if the adopted arm's precision is ≥ 0.7.
Prompt fix before scoring: a numbered menu with "0. none" last drew "4" (put oil in the pan) for
"holding laptop" in the first 44 answers (position bias); replaced by named options with "none"
first, checked on 11 hand notes, answers restarted. ~3.5 s per note on the Mac (2,069 distinct
notes, ~2 h).

**Result (2026-11-17): per-channel matching (B) replaces one cosine (A); the LLM tie-break (C) adds
too little; no arm is precise enough per call.** `results/fusion/fu2_matching.md` (1,826 calls on
steps without an error annotation; τ LOVO 0.52 on 12 of 14 folds):

| Arm | precision of K1 labels | labels given | coverage | `other` recall | macro-F1 | ECE | K1 steps right (plurality) | `other` steps with a spurious class |
|---|---|---|---|---|---|---|---|---|
| A one cosine | 15 % | 474 | 14 % | 83 % | 0.22 | 0.44 | 22 % | 24 % |
| **B per channel** | 41 % | 273 | 23 % | 93 % | 0.31 | 0.47 | 40 % | 8 % |
| C B + LLM tie-break | 45 % | 273 | 25 % | 93 % | 0.33 | – | 43 % | 8 % |
| D LLM alone | 36 % | 437 | 33 % | 84 % | 0.35 | – | 57 % | 21 % |

- B vs A: +26 precision, +9 coverage: **B adopted**. C vs B: +4 / +2: under 5, **not adopted**.
- **No arm reaches 0.7 precision per call**, so labels must be accumulated (FU1) and tracked (FU3)
  before anything alerts. Most wrong labels fall on non-K1 steps: B gives `heat_fat` to oil for
  onions (32), `cook` to cooking tomatoes (22); D gives `cook` to 125 such calls. The non-K1 parts of
  CaptainCook4D's recipes use K1's verbs and pans on other foods.
- Confidence is not calibrated (ECE 0.44–0.47): the softmax of cosines cannot be used as a probability.
- D labels more (coverage 33 %, step level 57 %) at lower precision: the reference becomes the matcher
  for FU3b, which adopted it.

## FU1 — Fusion: K2 as a noisy sensor (2026-11-17, done)

First Fusion experiment (`Notes/22` §4). Each VLM call's Action + Food lines are mapped by code to
the K1 action classes they fit (verb family + food words; `scripts/fusion/fu1_noise.py`) and
compared with the gold step: support / contradict (another K1 class) / silent. Measured on K1 steps
done right, on `other` steps (any K1 evidence is spurious), on error steps; persistence of
spurious calls; replay of the real stream of the 5 clean dev videos through raw, k-of-n and CUSUM
rules (spurious conflicts per 10 min). Run `dev38_clean` (K2 v3) and `dev34c` (split observer).
Rule (set before; a question, not an adoption): evidence accumulation is viable for Fusion if
P(spurious | previous spurious) ≤ 0.5 and some k-of-n or CUSUM rule gives ≤ 1 spurious conflict
per 10 min on the clean videos; if persistence is > 0.5, accumulation over consecutive calls
cannot fix K2's errors and Fusion needs independent cues (a second channel, the light model,
K1 durations) before any alert.

**Result (2026-11-17): accumulation is viable, but contradictions do not find errors.**
`results/fusion/fu1_noise.md` (K2 v3, `dev38_clean`; split observer `dev34c` in brackets):

| Calls during | n | support | contradict | silent |
|---|---|---|---|---|
| K1 steps done right | 485 | 27 % | 9 % | 64 % |
| `other` steps (K1 does not know them) | 887 | – | 5 % spurious | 95 % |
| steps with an error annotation | 933 | 12 % | 13 % | 75 % |
| between gold steps | 454 | – | 11 % spurious | 89 % |

- **Persistence:** P(spurious | previous spurious) = **30 %** (32 %), against a 6 % base rate. Errors
  cluster (5× the base rate) but stay under the 0.5 bar. Runs: 126 of 176 are a single call.
- **Replay on the 5 clean videos (115 min):** raw 6.2 (5.4) spurious conflicts per 10 min;
  3-in-a-row and 3-of-4 0.43 (0.35–0.43); 4-of-5 0.26 (0.17); CUSUM 0.96 (0.87). **Rule met:**
  accumulation brings K2's noise under 1 per 10 min.
- **But per-call contradictions barely separate errors:** 13 % on error steps vs 9 % on steps done
  right, and support falls from 27 % to 12 %. A contradiction-counting detector would have q1 / q0
  ≈ 1.4, far from the 0.6 / 0.12 the back-of-envelope assumed. So Fusion's error signal has to come
  from the **step tracker** (order against REQUIRES, absence after a duration), not from single
  notes disagreeing with the expected step. This supports the design in `Notes/22` §3.
- **K2 is mostly silent about K1:** 64 % of calls during K1 steps carry no K1 evidence (holding,
  other foods, "none visible"). The tracker must treat silence as no evidence, never as absence.
- Caveat: the verb + food → K1 class table is hand-written (7 classes); FU2 replaces it with the
  matching ablation.

## E34c — Split observer: two short prompts per gate frame (2026-11-17, done: option)

E34 / E34b show the Thing line costs food truth (83 → 77 %) and the menu is needed for identity.
Split them: one prompt for Food + Action (no menu, `food_noanchor`), one for Thing (menu,
`food_any`'s Thing line), on the same gate frame. Offline: both runs share the gate, so call times
are identical (checked on all 14 videos); `scripts/e34c_split_observer.py` takes `dev34`'s notes
and `dev38_clean`'s items track → `dev34c`. By construction food correct 83 %, action wrong 12 %,
lift +26 (dev34) and E30b identity 90 %, 6 / 11 (dev38_clean); only understanding is new.
Cost: two calls per gate frame (~3.2 s per 4 s on the Mac with the 4B; easy on the 5090).
Rule (set before): adopt as K2 v4 (split observer) if local understanding is ≥ 51 % (≥ 5 points
over K2 v3's 46 %, a lean on the screen; ≥ 54 % real); else K2 v3 stays and the split is a
deployment option only for food truth. `scripts/queue_weekend17.sh`.

**Result (2026-11-17): not adopted by the rule; kept as a deployment option.** Local understanding
**50 %** (46–54 %) vs K2 v3 46 %, no menu 51 %, Thing without menu 46 %: +4, under the 5-point
bar. Parts: order 54 → 72 %, presence 63 → 69 %, error events 62 → 56 %, now 37 % (same), says
unknown 26 → 20 %. Since food truth (83 vs 77 %) and identity (90 %, 6 / 11) are better or equal by
construction at twice the calls, the split observer is the recommended deployment arrangement where
compute allows (the 5090); on the Mac K2 v3 stays. Result: `results/runs/dev34c/understanding.Lqwen359bmlx4bit.md`.
## E33 — A known item list: with, without, growing (2026-11-14 → 16, done: not adopted)

**Why.** Author: at deployment the user has a defined set of utensils and ingredients; K2 alone
does not. Test with a list, without, and a list that keeps growing (precision may fall as it
grows); research the fix (`Notes/21` §5). Literature: a list helps when short and hurts as it
grows (LLaVA-1.5-7B 94 % at 2 candidates → 82 % at 20 → 47 % at 100 [T65]); look-alike
distractors are worst [T66]; listing absent things invites mentions of them [T67]; fix: a
per-frame shortlist by an image–text model (RAR, k ≈ 5 [T68]).
**Lists** (`scripts/e33_item_lists.py` → `data/e33_item_lists.json`): foods and tools named in the
video's CaptainCook4D recipe steps (curated word list) + 14 common kitchen things (knife,
cutting board, pan, bowl, spoon, spatula, plate, stove, fridge, sink, cupboard, drawer, paper
towel, phone): 27 for Scrambled Eggs, 21 for the Herb Omelet. Grown: + other recipes' items (24
recipes, pool 114), shuffled: `k60`, `k120` (= all 114). Recipe knowledge is an author-approved
exception to "K2 knows no recipe", only in E33.
**Arms** (`config/k2_observe.yaml` `list_own`, `list_k60`, `list_k120`; observer = `anchor_names2`
plus one sentence: "The kitchen has these foods and tools: …. Use these names when one fits; if
something is not on this list, use your own words."). Baseline: `dev21c` (same observer, no list).
Runs `dev33_own`, `dev33_k60`, `dev33_k120` (`scripts/queue_weekend4.sh`).
**Measures.** Recall (E31), local-reader understanding (E29), anchoring counts and duplicates (E21
audit script), precision by the local judge once validated; the shortlist arm (SigLIP top-k from
the full list) only if the grown lists hurt.
**First arm, recall (2026-11-15, `dev33_own` vs `dev21c`).** Verb 45 → 50 %, food 59 → 68 %, both
26 → **36 %**, either 77 → 82 %; chance 10 → 12 %, lift +16 → **+24**. Calls 2.7 s instead of 1.6 s
(longer prompt). **Caveat:** the list's foods are the words of the recipe steps that recall is
matched against, so the food gain is partly vocabulary alignment rather than better seeing; the
verb gain (+5) is not, since the list holds no verbs. Understanding (local reader), precision
(local judge) and the grown lists pending.
**Grown to 60 (`dev33_k60`, recall):** verb 53 %, food 63 %, both 36 %, either 79 %, lift +24: food
recall falls 5 points from the own list (distractors), the combined score holds. Reading so far:
the list helps more than the literature's drop with size suggests [T65], probably because the
observer may still use its own words.
**Grown to all 114 (`dev33_k120`, recall):** verb 49 %, food 60 %, both 32 %, either 78 %, chance
14 %, lift **+18** (own +24, 60 +24, none +16). The drop with size appears between 60 and 114 items,
smaller than in [T65] (94 → 47 % at 100 for LLaVA-7B), which closed-set prompts make. Recall
summary: no list +16, own +24, 60 +24, 114 +18.
**Understanding (local reader, E29 screen) and anchoring (2026-11-15).**

| Arm | Understanding | Now | When ±10 s | Order | Presence | Error | Recall both (lift) | Item entries | Menu refs / none |
|---|---|---|---|---|---|---|---|---|---|
| no list (`dev21c`) | 43 % | 42 % | 13 % | 55 % | 54 % | 52 % | 26 % (+16) | 424 | 66 / 11 % |
| own list (27 / 21 items) | 45 % | 44 % | 10 % | 55 % | 61 % | 53 % | 36 % (+24) | 440 | 69 / 5 % |
| grown to 60 | **51 %** | 40 % | 20 % | 67 % | 63 % | 63 % | 36 % (+24) | 434 | 69 / 7 % |
| grown to 114 | 45 % | 30 % | 15 % | 62 % | 62 % | 55 % | 32 % (+18) | 453 | 68 / 6 % |

**Reading.** Every list arm is at least as good as no list on recall and understanding; only the
60-item arm clears the screen's 8 points (+8, exactly at the line), and it does so on timing and
order, which a noun list should not touch: more likely reader / run variation than an effect of
the list, so not read as real. The own list does not beat the grown lists on understanding, so
knowing the recipe's exact items is not what helps; the gain on recall (+8 lift) is the robust
part and holds up to 60 items, falling at 114. "Now" drops at 114 (42 → 30 %): the long list costs
the description of the moment. Anchoring is unchanged (entries, menu use, echo 4–5 %), apart from
fewer "none" Thing lines (11 → 5–7 %): with names to hand the observer names more things.
**Decision (provisional):** a known item list is safe up to ≈ 60 items and helps naming; it is
not needed for understanding. For deployment, a user's own list (a kitchen of < 60 things) is
reasonable; beyond that, a per-frame shortlist (RAR [T68]) would be needed. Precision (local
judge, `queue_weekend6.sh`) decides whether the extra names are true; until then, not adopted.
**Precision (local judge, author's standard, ~266 sampled segments per run; 2026-11-16).**

| Arm | Action correct / wrong | Food correct | Food recall (E31) | Action wrong, non-recipe activity |
|---|---|---|---|---|
| no list (`dev21c`) | 74 / 25 % | 66 % | 59 % | – |
| own list | 75 / 23 % | 63 % | 68 % | 38 % |
| grown to 60 | 76 / 22 % | **59 %** | 63 % | 36 % |
| grown to 114 | 76 / 22 % | 61 % | 60 % | 33 % |

The list does not hurt the action notes; it costs **food precision** (66 → 59–63 %): with names
to hand the observer names listed foods that are not visible, as the literature warns for
listed-but-absent objects (ROPE [T67]). Food precision × recall: no list 66 × 59, own list
63 × 68 (a small net gain, F1 ≈ 0.62 → 0.65), grown lists 59–61 × 60–63 (no net gain, F1 ≈ 0.61).
**Decision: not adopted** for the default observer. The user's own short list helps a little
and only with exact recipe knowledge; a grown list (a real kitchen's full inventory) gives
nothing net. If a list is used in deployment it must be short and per-frame (RAR shortlist
[T68]), the arm left untested here.

## E37 — The missing verb (2026-11-14 → 16, E37a adopted)

**Why.** E31: the memory names the step's verb family for ~45 % of steps; the 4B writes "holding
a tomato" during *Chop tomato*. One frame shows a hold, not the motion; most video LLMs barely use
time [T82]. Options (`Notes/21` §8), cheapest first:
- **E37a verb list in the prompt** (0 cost): `Action` chosen from a short, distinct list (cut,
  stir, pour, crack, whisk, peel, add, wash, open, take, put, hold, none) plus the object; lists
  beat open answers on temporal verbs [T81], near-synonyms still confuse.
- **E37b verb head on the 1 fps encoder** (no VLM; `scripts/e37_verb_head.py`): logistic
  regression on 1 or 4 concatenated frames (EUPE-B, DINOv2-L, SigLIP 2, V-JEPA 2.1), leave one
  video out [T84]. If its top-3 holds the gold verb often, **E37c**: the head proposes 3 verbs, the
  VLM picks one or "none" (specialist proposes, VLM confirms).
- **E37d 2–4 frames per call** at one image's token cost (2×2 grid [T83]).

**E37b result (2026-11-14, CPU, `results/e37_verb_head.md`).** Verb family of the active gold
step, per second inside steps (≈ 11.9k windows), leave one video out:

| Features | 1 frame | 4 frames, mean | 4 frames, concatenated | Top-3 (best) |
|---|---|---|---|---|
| EUPE ViT-B/16 (K2's light model) | 49 % | 47 % | 47 % | 81 % |
| DINOv2-L | 55 % | 56 % | 56 % | 84 % |
| SigLIP 2 so400m | 56 % | 55 % | 55 % | 85 % |
| V-JEPA 2.1 ViT-L | 46 % | 46 % | 45 % | 77 % |
| Always the most common family (heat) | 32 % | | | 77 % (3 most common) |
| **4B ACTION note at its calls (dev21c)** | **30 %** of 2,305 calls | | | |

**Reading.** A linear head on features K2 already computes names the verb family far better than
the 4B's own words (49–56 % vs 30 %; +17–24 over always guessing "heat"). More frames do not
help and the video encoder is no better: the head reads the *scene* (knife on a board → cut, pan
on the stove → heat), not the motion. Per family (DINOv2): cut 72 %, mix 61 %, heat 54 %, add
48 %, crack 36 %, take 33 %, peel 17 %. Caveats: two recipes, same recipes in train and test
(optimistic); trained on CaptainCook4D step verbs (dataset annotations, not K1). Top-3 holds the
gold verb 81–85 % (vs 77 % for the three commonest), so **E37c** (the head proposes, the VLM
picks) is worth a run; E37a (verb list) alongside (`scripts/queue_weekend5.sh`, runs `dev37a`,
`dev37c`; hints `scripts/e37_verb_hints.py` → `data/e37_verb_hints.json`, EUPE, leave one out).

**E37a result, recall (2026-11-16, `dev37a` vs `dev21c`, same observer otherwise).** Verb 45 → **64 %**,
food 59 → 60 %, both 26 → **41 %**, either 77 → 83 %; chance 10 → 15 %, lift +16 → **+26**, the largest
recall gain of the weekend at no cost per call. The notes now start with the listed verb
("cutting, …" 465, "stirring" 457, "adding" 150, "opening" 159, "whisking" 47), but "holding"
is still the commonest first word (1 003 of 2 759): the observer picks "holding" when it cannot
see the motion. **Caveats:** the list's verbs are the matcher's family words, so part of the gain
is shared vocabulary (the list is generic, not from the recipe, so it is fair to keep); chance
also rises (a listed verb repeats more). Whether "cutting" is said when nothing is cut is the
precision question (local judge, `queue_weekend6.sh`); understanding (local reader) next.

**E37c result, recall (2026-11-16, `dev37c`: EUPE verb head proposes its top 3 per second, the
observer picks).** Verb **74 %** (no list 45, verb list 64), food 57 %, both 42 %, either 89 %; chance
15 %, lift **+26** (= E37a). The hints raise the verb rate further but not the lift over chance:
the extra verbs come with more repetition ("stirring" opens 579 of 2 759 notes, "reaching" 285,
"cooking" 159). **Caveats:** the head is trained on CaptainCook4D step verbs with the same two
recipes in train and test (leave one video out), so it carries recipe priors that a new kitchen
would not give it; and it needs annotated training data, the list does not. Reading so far:
**E37a gives the same lift with no training and no extra model**; E37c's case rests on precision
(judge) and understanding.

**E37 understanding (local reader, E29 screen; 2026-11-16).**

| Run | Understanding | Now | When ±10 s | Order | Presence | Error | False yes | Unknown |
|---|---|---|---|---|---|---|---|---|
| dev21c (no verb help) | 43 % | 42 % | 13 % | 55 % | 54 % | 52 % | 24 % | 39 % |
| dev37a (verb list) | 47 % | 35 % | 15 % | 58 % | 65 % | 60 % | 14 % | 29 % |
| **dev37c (head proposes, VLM picks)** | **52 %** | **51 %** | 17 % | 63 % | 63 % | 65 % | 21 % | 27 % |

E37c is +9 over dev21c, past the screen's 8 points, and the only weekend arm to raise "now" (42 →
51 %); E37a is +4 (not worse; "now" 42 → 35 %, so forcing a listed verb costs the description of
the moment while it helps presence and false yes). **Caveat that limits E37c:** "now" is scored
against CaptainCook4D step names and the head was trained on those step verbs from the same two
recipes, so part of its gain may be recipe prior rather than seeing; a fair test needs a head
trained on other recipes (only two recipes in dev) or on a different dataset. **Provisional:**
E37a (verb list) is the deployable default (no training, same recall lift, understanding not
worse); E37c is the better design *if* a verb head trained on other data holds up; both wait for
the precision judge (`queue_weekend6.sh`, running next).

**E37 precision (local judge, author's standard, ~266 segments each; 2026-11-16).**

| Run | Action correct / wrong | Food correct | Action wrong, non-recipe activity |
|---|---|---|---|
| dev21c (own words) | 74 / 25 % | 66 % | 35 % (83) |
| **dev37a (verb list)** | **81 / 17 %** | 65 % | **22 %** (69) |
| dev37c (head proposes) | 81 / 16 % | 63 % | 38 % (68) |

The verb list makes the action notes **more** true, not less (wrong 25 → 17 %), most of all during
non-recipe activity (35 → 22 %, the weakness E20b / E26 targeted): a closed, distinct choice
replaces vague free wording ("holding something small"), as reported for verb lists in
[T81]. The head's hints give the same overall precision but are wrong more often off-recipe
(38 %): they push recipe verbs where none happens.
**Decision (2026-11-16): E37a adopted** — `verb_list` (= `anchor_names2` + the verb list) is
K2's observer: recall lift +16 → +26, verb named 45 → 64 %, understanding 43 → 47 % (not worse),
action wrong 25 → 17 %, no training, no extra model, no extra cost per call. **E37c not adopted**
(understanding +9 but with a recipe prior from training on the same recipes, worse off-recipe);
reopen with a verb head trained on other data (e.g. EPIC-KITCHENS verbs) if the 5090 allows.

## K2 v2 — the adopted parts together (2026-11-16, offline rebuild; queued)

`dev37a` (observer `verb_list`) rebuilt with the claims memory (E36): `dev37a_cl1` (all distinct
claims), `dev37a_cl2` (+ E32a, claims seen ≥ 2×). Recall: verb 68 / 68 %, food 61 / 60 %, both
**44 / 43 %**, lift **+28 / +27** (dev21c +16, dev37a +26). The gains add up only partly (E36 alone
+5, E37a alone +10, together +12). Understanding, precision and identity queued
(`scripts/queue_weekend9.sh`).

**Local understanding (2026-11-16):** `dev37a_cl1` **46 %** (41–51 %; dev37a 47 %, dev21c_cl 50 %,
dev21c 43 %): within the local reader's noise (< 5 points = nothing), so the claims memory's recall
gain does not show in the questions on top of the verb list. Now 34 %, order 59 %, presence 64 %
(`results/runs/dev37a_cl1/understanding.Lqwen359bmlx4bit.md`). `_cl2` and identity running.

**Precision, local judge (2026-11-16), same 266 segments as `dev37a`:** action wrong **10 %**
(dev37a 17 %), food correct **57 %** (dev37a 65 %). Paired by segment: on the 52 segments whose text
did not change, the judge rerun moves by 1–2 verdicts (action wrong 11 → 10, food wrong 18 → 20:
rerun noise). On the 214 that changed (later claims added), action wrong 34 → 17 but food wrong
75 → 91. Reading: the judge gives one verdict per segment, so a joined action line ("stirring the
eggs / then: stirring the omelet") passes if any claim fits, while a joined food line fails if any
detail is off. The claims memory trades food precision for action recall; **per-claim judging is
needed** before calling it a precision gain or loss (E36b, queued in TODO).

**`dev37a_cl2` (+ claims seen ≥ 2×) and identity (2026-11-16, queue 9 done):** understanding
45 % (37–51 %), action wrong 11 %, food correct 61 %: no different from `_cl1` (46 %, 10 %, 57 %)
within the judge's rerun noise, so **`claims_min_support` stays 1** (E32a's verdict holds for v2).
Identity questions (E30, 93): `dev37a_cl1` balanced accuracy **84 %** (same 77 %, different 91 %)
vs dev21c 74 % (93 % / 55 %); only 11 "different" questions, so the gain is one or two answers'
worth; read it as *not worse*. (`results/runs/dev37a_cl2/understanding.Lqwen359bmlx4bit.md`,
`results/e20_note_truth_dev37a_cl2_…_Lqwen359bmlx4bit.md`, `results/e30_identity.md`)

**K2 v2 = `verb_list` observer + `anchor_names2` + claims memory (support 1)**: recall lift +28
(dev21c +16), action wrong 10 % (25 %), understanding 46 % (43 %), identity not worse. Open: food
precision under joined claims (E36b).

### E36b — each claim judged on its own (2026-11-16, done: claims memory kept)

`e20_note_truth.py --per-claim`: each joined entry is split on " / then: "; claim *i* pairs the
*i*-th action claim with the *i*-th food claim (or the last one) and is judged with the same 3
frames; only the line that is new at *i* is counted. Reports claim-level correct / wrong for first
vs later claims, and the share of multi-claim entries whose every claim is correct or partly.
Rule (set before): the claims memory keeps its place if later food claims are wrong no more than
5 points more often than first claims; otherwise keep claims for the action line only (food = first
note). Caveat: the frames span the whole entry, not the later claim's own call.
`scripts/queue_weekend11.sh` (after queue 10).

**Result (2026-11-16)** (`results/e20_note_truth_dev37a_cl1_qwen35_4b_mlx4_author_Lqwen359bmlx4bit_claims.md`):

| Claims | Action correct | Action wrong | Food correct | Food wrong |
|---|---|---|---|---|
| First claim (n = 266) | 83 % | 14 % | 65 % | 35 % |
| Later claims (n = 168 action / 154 food) | 92 % | 7 % | **94 %** | **6 %** |
| All claims | 86 % | 11 % | 76 % | 24 % |

Of entries with more than one claim, every claim is correct or partly in 83 % (action, 123) and
90 % (food, 92). **Later claims are more often true than first claims, not less**; by the rule
(later food wrong ≤ first + 5) the claims memory keeps its place on both lines. The drop of the
entry-level food score (65 → 57 %) is the judge reading a long joined line more harshly, not false
claims. The food errors that remain are first notes, mostly single-claim "none visible" entries
(E32b), which E38 targets. Claim-level food truth, 76 %, is the number to quote for K2 v2.
Caveat: later claims are judged on the entry's 3 frames, not the frame of their own call; a later
claim describes something that happened inside the entry, so the 3 frames usually cover it.
(`results/e20_note_truth_dev37a_cl1_qwen35_4b_mlx4_author_Lqwen359bmlx4bit.md`)
