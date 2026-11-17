# K2 Evaluation Protocol

Step 1 of [`11-k2-plan.md`](11-k2-plan.md). Written 2026-10-25, before any K2 data is
downloaded or any model is run. Architecture: [`04-architecture.md`](04-architecture.md)
§4.4, §4.5, §4.7. K1 counterpart: [`09-k1-evaluation.md`](09-k1-evaluation.md).

## Bias controls

**Core rule:** nothing that is tuned is scored on the data it was tuned on.

| What | How it is enforced |
|---|---|
| Label set | Frozen in `k2/config/label_map.yaml` before any video is converted. Never changed after a model has been run on test. |
| Visual proxies | The written definition of each label (table in "Labels") is frozen with the label map. Annotators label what they see, never what a thermometer or the recipe says. |
| Splits | `k2/config/splits.yaml` lists every video as `dev` or `test`, fixed before any tuning (plan step 4). Split by video and by cook, never by frame. The file's hash is logged with every run. |
| Tuning | Prompts, class names, probe weights, smoothing, gate thresholds and the decision rule below are chosen on `dev` only. |
| Test run | One frozen run per model on `test`. The benchmark is not changed between that run and the report. |
| Blind annotation | Own videos are annotated without any model output on screen. |
| Generator ≠ labeller | The VLM that writes the visual-proposal library (propose step) does not write gold labels, and no model output is used as gold. |
| **K2 independence** | K2 models never see K1: no recipe, no expected state, no K1 label names in any prompt (`k2/config/k2_observe.yaml`). K1's vocabulary lives only on the Fusion side (`k2/config/fusion_vocab.yaml`). Decided 2026-10-25, `04-architecture.md` §4.5. |
| Ceiling | A proprietary model (e.g. Gemini) may be run offline as an upper bound. It is reported in its own column and never chosen as the deployed model (PIC, `00-agent-briefing.md`). |

## Purpose of this evaluation

Unlike K1, K2 perception is part of the thesis contribution. The evaluation answers one
research question and three practical ones.

**Thesis question.** Is cheap embedding matching (CLIP / SigLIP / DINOv2) good enough to
label egg state, or does a small vision-language model on gated frames do better within the
latency budget?

| Question | Asks | Main metric |
|---|---|---|
| **Q1 Labeller** | Does the model give the right state, at the right time? | Egg macro-F1; transition-time error |
| **Q2 Gate** | How many frames can be dropped before state changes are missed? | Onset recall against frames dropped |
| **Q3 Runtime** | Does it fit the closed-loop budget on the deployment GPU? | p95 latency, sustained fps, VRAM, contention |

Q1 and Q2 are measured separately first (labeller on every sampled frame, gate against gold
onsets), then together (labeller on gated frames only), so a bad gate cannot hide a good
labeller or the other way round.

The two model jobs of the plan are evaluated separately:

- **Job A, streaming labeller:** Q1, Q2, Q3 on every candidate.
- **Job B, VLM:** Q1 (as a labeller on gated frames, for the thesis question) and Q3 (latency,
  VRAM, contention with Job A). The quality of Fusion's two sentences is evaluated with Fusion,
  not here. The propose step is evaluated through Job A: CLIP with the VLM-written proposal
  library against CLIP with hand-written prompts (Baselines, B2).

## Labels

### What K2 must produce

Read from `k1/data/k1/graph.final.json` (node pre- and post-conditions, `k1-1.0`):

| Entity | Labels used in K1 | Scored here | Why |
|---|---|---|---|
| `egg` | liquid, coagulating, solid (+ `scorched` for the safety bounds) | **Yes, primary** | Carries every thermal bound and the goal state |
| `butter` | solid, liquid | **Yes, secondary** | Branch selection: butter melted or not |
| `oil` | liquid only | No state | Constant label. Only presence in the pan matters (action `fat_into_pan`) |
| `salt`, `pepper` | solid only | No state | Constant label. Only the `season` action matters |

Every scored entity also has `unknown`: the entity is not visible, is occluded, or the
annotator cannot tell. `unknown` frames are left out of F1 (see Metrics) and counted apart.

Branch selection also needs one scene attribute that is not an entity state:
**`pan_on_heat`** (`yes | no | unknown`). It is annotated and scored like a binary label.

### Visual proxies (frozen with the label map)

An RGB camera cannot measure 62 °C, 70 °C or 140 °C (`k1/config/physics_bounds.yaml`). Each
label is defined by what is visible. These definitions are the annotation guide.

| Label | Visible signs | Bound it stands for |
|---|---|---|
| `liquid` | Egg flows freely, glossy, uniform; no curds. Raw or beaten | below `coagulation_onset` |
| `coagulating` | First opaque patches or soft curds, liquid egg still visible between them; mass still moves when the pan tilts | `coagulation_onset` crossed |
| `solid` | No free liquid; curds hold their shape; surface matte | `coagulation_full` crossed |
| `scorched` | Any of: brown or dark patches on the egg, egg dry and rubbery, liquid weeping out of the curds, smoke from the pan | `maillard_onset` or `syneresis_risk` crossed |
| butter `solid` / `liquid` | Block or flakes with edges / melted pool or foam | — (`butter_smoke_point`: smoke or browned butter counts as an annotated event, not a label) |

That a visual sign means a temperature has been crossed is a claim, not a measurement. It is
stated as a limit unless the own recordings log pan temperature (Open decisions, 1).

### Annotation format (plan step 3)

One segment per row, for public and own videos alike:

```text
video_id, entity_id, label, t_start, t_end
```

- Segments of one `(video_id, entity_id)` do not overlap and cover the whole video
  (`unknown` fills gaps).
- **Gold transition** = the boundary between two consecutive non-`unknown` segments with
  different labels. Its time is `t_end` of the first segment.
- **Gold onset** (for the gate) = every gold transition, plus every action-segment start.
  Action segments use the same format with `entity_id = action` and the action classes of
  `k1/config/variation_points.yaml` as labels.
- Own videos additionally record **`t*`** per critical step (`05-evaluation.md` §5.2.1) and a
  `deliberate_error` flag per video (high heat, burning, skipped step).
- Frame-level gold is derived by sampling the segments at the benchmark frame times (~8 fps).
  Each dataset gets one converter to this format and one entry in `label_map.yaml`; labels with
  no sensible mapping become `unknown`, never the nearest label.

## Data and splits

| Source | Used for | Notes |
|---|---|---|
| Own recordings | Q1, Q2, Q3, lead time | Only source of `scorched`, `t*` and the study station. Split by session: no session in both splits |
| **CaptainCook4D** (Scrambled Eggs, Herb Omelet; 33 videos, GoPro head-mounted, Apache-2.0) | Step recognition, Q2, Q1 once egg state is annotated | Steps mapped to K1 action classes in `k2/config/label_map.yaml`. Split by cook in `k2/config/splits.yaml` (fixed 2026-10-25): 14 dev, 19 test |

Changed 2026-10-25: CMU-MMAC (640×480 at 12 Hz, incomplete annotations) and VOST (object
masks only, no state labels) dropped. CaptainCook4D is the only public dataset, for the whole
thesis ([`14-k2-dataset-choice.md`](14-k2-dataset-choice.md)). No public dataset has
egg-state labels: they are annotated with this protocol on CaptainCook4D and the own videos.

- **Dev/test** fixed before tuning; target ≈ 40/60 by video, with every label (especially
  `scorched`) present in both splits. If a label is missing from `test`, report it as
  not measured; do not move videos after the fact.
- **Public and own results in separate columns** (plan step 7). Never pool them.
- Datasets differ in cooks, cameras and recipes; a public number shows comparability, the own
  number shows fitness for the study.

## Q1 — Labeller accuracy

*Revised 2026-11-11 (author: K2 is about understanding what is happening, not step
recognition; `15-k2-understanding.md`).* K2's primary scores are **memory questions** (what is
happening, what happened when, in what order, whether) and **events that matter**
(CaptainCook4D error annotations). The egg-state metrics below (egg macro-F1, transition-time
error) are **Fusion's**: Fusion derives states from K2's observations with rules and K1's
knowledge, and is scored on them once egg-state gold exists. Boundary F1 and step recognition
after alignment are diagnostics only.

Evaluated on **every sampled frame** (no gate), then again on gated frames only (Q1+Q2 below).

*Revised 2026-10-25 (K2 independence).* Models are **observers**:
`observe(frame) -> observation` (a description in their own words, an image embedding, or
measurements), not a K1 label. Q1 is therefore scored in two layers, reported separately:

| Layer | What is scored | Needs K1? |
|---|---|---|
| **K2 alone** | *When* things change: boundary recall (share of gold step starts with a K2 segment boundary within ±2 / 5 / 10 s); segments and transitions per minute | No |
| **K2 + Fusion alignment** | *What* they mean: the metrics below, after the observation is aligned to the labels in the table above (`k2/src/k2_bench/fusion_align.py`) | Yes, on the Fusion side |

A weak result in the second layer can come from K2 (it did not see the change) or from the
alignment (it saw it but was mapped wrongly); the overlay videos show both, side by side.

### Frame-level

| Metric | Computation |
|---|---|
| **Egg macro-F1** (headline) | Mean of per-label F1 over `liquid, coagulating, solid, scorched`, frames with gold ≠ `unknown` |
| Per-label P / R / F1, confusion matrix | Same frames |
| Boundary-tolerant macro-F1 | As above, ignoring frames within ±0.5 s of a gold transition (transitions are gradual) |
| Ordinal error | Share of errors that are off by one state (liquid↔coagulating) vs two or more (liquid↔solid, any↔scorched) |
| **`scorched` recall** and **false `scorched` per minute** | Reported apart: a missed `scorched` is an unrecoverable error (H1); a false one is a needless `D_t = 2` alert (H2) |
| Butter macro-F1, `pan_on_heat` F1 | Secondary table |
| Calibration (ECE, 10 bins) | Confidence is written to K2 and used by Fusion's conflict score, so it must mean something |
| `unknown` handling | % of gold-`unknown` frames given a confident (≥ dev-chosen threshold) state |

### Transition-level

Predicted labels are first passed through the same smoothing K2 will use at runtime (e.g. a
label changes only after *k* consecutive frames agree; *k* chosen on dev), so the metric
measures what Fusion will see.

| Metric | Computation |
|---|---|
| **Transition-time error** (headline) | For each gold transition `a → b`, the first predicted switch into `b` within ±W of the gold time (W = 10 s); error = \|t_pred − t_gold\|. Median and p90, per transition type |
| Signed error | Mean of t_pred − t_gold: is the labeller early or late? Late on `coagulating → solid` and `→ scorched` is the costly direction |
| Transition recall | % gold transitions matched within W |
| False transitions per minute | Predicted switches with no gold transition within W |
| Order violations | Predicted trajectories that go backwards (`solid → liquid`) for egg; egg state is monotone |

### Lead time (own videos with `deliberate_error`)

For each `t*` before a `scorched` or overcooked outcome: `t*` − time of the first predicted
`coagulating → solid` or `→ scorched` switch. Positive means K2 knew in time for an
intervention at `t*`. This links K2 to H1 (`δt`) before the user study.

## Q2 — Gate

The gate (SSIM + ViT depth score, §4.4) is evaluated against gold onsets, independent of the
labeller.

| Metric | Computation |
|---|---|
| **Frames dropped** | % of sampled frames the gate suppresses |
| **Onset recall** | % gold onsets with at least one forwarded frame within ±Δ (Δ = 1 s; also report 0.5 s and 2 s) |
| Transition recall | Same, for egg-state transitions only (the onsets that matter for safety) |
| Curve | Onset recall against frames dropped over a threshold sweep, for SSIM alone, depth score alone, and both. The operating point is picked on dev |
| Longest blind gap | Max time between forwarded frames during the `cook` action; must stay below the time it takes egg to change state |

*Revised 2026-10-25.* Onset recall counts only **event-driven** forwards; frames forced by a
heartbeat are reported apart, because a heartbeat of period *p* makes recall at ±*p*/2
trivially 100 %. Also reported: median delay from a key moment to the first event-driven
forward, and misses within 10 s. Variants compared (`k2 gate-eval`, results in
`k2/results/gate_eval/dev.md`): the PIC gate (SSIM + depth score), depth score alone, the
**settle** gate (first steady frame after head movement, if the view is new; `04` §4.4
revision), depth + settle, each with and without a heartbeat. Dev operating point: depth +
settle + one shared 3 s heartbeat (87 % dropped, event recall 79 / 93 / 97 % at ±1 / 2 / 3 s,
median delay 0.6 s, longest gap while cooking 3.2 s; k2 E03b). Settle parameters swept on dev only.

The VLMs are then triggered by the gate's event-driven forwards (key moments) plus the
heartbeat, not by a fixed clock — the cascade of `04` §4.4: the cheap path watches, a key
moment wakes the expensive model.

### Q1 + Q2 together

Re-run Q1 with the labeller seeing only forwarded frames (K2 holds the last label in between).
Report the drop in egg macro-F1 and the rise in transition-time error against the ungated run.
This is the number for the thesis: what the cheap loop actually delivers to Fusion.

## Quality before runtime (while the 5090 is unavailable)

Q1 and Q2 do not depend on where a model runs, so they are measured first, without the
5090 (decided 2026-10-25):

| Route | Models | What it gives |
|---|---|---|
| Mac, PyTorch (MPS) | Encoders (CLIP, SigLIP 2), colour floor, Gemma 4 E2B bf16 | Result quality at full precision |
| Mac, MLX 4-bit | Gemma 4 E4B (the PIC model), Gemma 4 E2B, Qwen3.5 4B / 2B, Molmo2 8B | Result quality at 4-bit, itself a PIC variable |
| OpenRouter | Qwen3.5 9B, Qwen3-VL 8B, Gemma 4 26B / 31B, Qwen3.6 27B, Gemini (ceiling) | Result quality; provider recorded per call. Only frames of public data (CaptainCook4D) are sent; own recordings never |

Every result table says where each model ran. Latency from these routes is never reported
as K2 latency: Q3 below is measured on the 5090 once it is available, with the same models,
and the thesis states that the quality and runtime results come from separate runs.
OpenRouter providers may serve a model at a precision they do not state; a model whose
hosted quality and 5090 quality differ is reported with both.

## Q3 — Runtime

Measured on the IST RTX 5090 only (`11-k2-plan.md`, Hardware). The Mac is never reported.

| Metric | Computation |
|---|---|
| Per-frame latency | p50 / p95 / p99 ms for decode, gate, labeller, and their sum, after warm-up (first 50 frames dropped) |
| Sustained throughput | fps over a full video replay at the source rate; must be ≥ the capture rate (~8 fps) with no growing queue |
| VLM latency | Time to first token and to end of output, p50 / p95, for one gated frame, and for a two-sentence output at the Fusion prompt length |
| VRAM | Peak per model, and peak with Job A + Job B loaded together |
| **Contention** | Job A fps and p95 latency while Job B generates continuously, against Job A alone |
| Precision | Every VLM row repeated at 4-bit and full precision; Q1 accuracy reported for both |
| Network | Round-trip for one frame packet from where the headset will be, same LAN and VPN, reported as a separate term |

**Targets** (set now, before measuring): labeller p95 ≤ 50 ms; gate + labeller sustained
≥ 8 fps; VLM end of output p95 ≤ 2 s; Job A fps drops by < 20 % under contention. Missing a
target is reported, not hidden by changing it.

Each run logs: GPU, driver, CUDA, PyTorch / vLLM / llama.cpp versions, model checkpoint hash,
precision, batch size, and the `splits.yaml` hash.

## Baselines (plan step 6, cheapest first)

| ID | Model | Trained on dev? |
|---|---|---|
| B0 | Majority label and "previous gold label held" (lower bounds) | — |
| B1 | Zero-shot CLIP and SigLIP, hand-written prompts per label | No |
| B2 | Zero-shot CLIP, prompts from the Gemma 4 E4B proposal library (propose–match) | No |
| B3 | Frozen CLIP / SigLIP / DINOv2 features (and CLIP ⊕ DINOv2) + linear probe | Probe only |
| B4 | VLM per gated frame: Gemma 4 E4B, plus the small VLMs of the plan, 4-bit and full precision | No |
| C | Proprietary model offline (ceiling) | No |

B1 against B2 tests the propose step. B3 against B4 answers the thesis question. Hand-written
prompts for B1 are fixed on dev and listed in the report.

### Decision rule (proposed; author to confirm before the test run)

Deploy the cheapest model (B1 < B2 < B3 < B4 in compute) that, on dev:

1. meets the Q3 targets, and
2. has egg macro-F1 within 0.05 of the best deployable model, and
3. has `scorched` recall no lower than the best deployable model's minus 0.05.

The rule is applied on dev; test confirms it once.

## Statistics

- Frames within a video are not independent. **Confidence intervals: 95 % bootstrap over
  videos** (resample videos, not frames; 1000 resamples).
- Model comparisons: **paired bootstrap over videos** on the same test videos.
- Report the number of videos, cooks, minutes, and gold transitions per split and per label
  next to every table. With few `scorched` events, give counts, not only rates.

## Outputs (planned for `k2/bench`, plan step 5)

```bash
uv run k2 bench --model <id> --split dev            # replay → gate → labeller → metrics
uv run k2 bench --model <id> --split test --frozen  # once per model
uv run k2 report --run <run_id>
```

In `data/artifacts/runs/{run_id}/eval/`:

| File | Content |
|---|---|
| `report.md` | All tables above, ready to copy, public and own in separate columns |
| `metrics.json` | Same numbers, machine-readable, with CIs |
| `frames.csv` | One row per frame: video, t, gold, predicted, confidence, forwarded by gate, ms |
| `transitions.csv` | One row per gold transition: type, t_gold, t_pred, error, matched |
| `env.json` | Hardware, versions, precision, hashes |

## Limits to state in the thesis

- Labels are visual proxies for temperature bounds; the mapping is assumed, not measured,
  unless pan temperature is logged.
- One annotator, who is also the system's author, unless a second annotator is added (below).
- Own recordings are few, by one or few cooks, at one station; public datasets differ in
  recipe, camera and cook.
- Deliberate errors are staged; real participants may fail differently.
- Replay benchmark, not a live headset: network and capture jitter are measured separately.

## Second annotator (optional, later)

As for K1: a second annotator labels a subset of own and public test videos independently.
Report Cohen's kappa on frame labels and the median disagreement in transition time. The
second annotator's disagreement in transition time is the floor for transition-time error.

## Open decisions for the author

1. **Pan temperature in own recordings.** An IR thermometer or thermocouple logged with the
   video would let the visual proxies be checked against the 62 / 70 / 140 °C bounds.
   Recommended: it is cheap and removes the largest limit above.
2. **Step recognition.** K2 must also recognise the action classes to know which step the cook
   is on. This spec only uses action segments as gate onsets. Decide whether step-recognition
   accuracy is a Q4 here or belongs to the Fusion evaluation.
3. **Window and tolerance values** (W = 10 s, Δ = 1 s, ±0.5 s boundary, 50 ms, 2 s). Proposed
   defaults; confirm before the dev runs start.
4. **Decision rule margins** (0.05). Confirm before the test run.
