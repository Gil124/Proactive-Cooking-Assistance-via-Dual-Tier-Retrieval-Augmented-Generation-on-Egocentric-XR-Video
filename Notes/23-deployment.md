# 23 — Deployment, in theory: the system the experiments support

Started 2026-11-17. The live prototype is on hold (author, weekend direction, `k2/AUTHOR_REVIEW.md`
§8); this note writes down what would be deployed, from the measured results only. Nothing here
was run on the 5090 or on a headset: every latency is from the Mac (M4, 16 GB) unless marked as an
estimate. Sources: K2 `Notes/19` (spec) and `k2/EXPERIMENTS.md` (E-numbers); Fusion `Notes/22`
(FU-numbers, references T88–T157 in `07`); the PIC spec `04` and evaluation `05`.

## 1. The pipeline as measured

```text
head camera, ~4 fps (frame packets, vendor-agnostic, 04 §4.2)
  │
  ├─ Gate  ─ depth score (DINOv2-small) or view settling + 3 s heartbeat      87 % of frames dropped (E03)
  │          light model: EUPE ViT-B at 1 fps, boundary z-score               28 ms / frame GPU (E15)
  │
  ├─ K2 observer ─ Qwen3.5 4B, 4-bit; ≤ 1 call / 4 s on gate frames          ~1.6 s / call (Mac)
  │     Food / Action (verb list) / Thing lines; split observer on the 5090:
  │     Food + Action without the item menu, Thing with it (E34c)             2 calls / frame
  │
  ├─ K2 memory ─ claims entries (≤ 3 notes), items registry (anchor_names2)  code, < 10 ms
  │
  ├─ Fusion ─ match each call to a K1 action class                           B: code; D: 9B text call ~3.5 s (Mac)
  │           step belief: REQUIRES DAG tracker, 32 s fixed lag (FU3b)        576 states, < 50 ms / call
  │           detector: 3-of-4 violations, parent seen twice, once per step (FU6b)
  │           safety: K1 HAS_SAFETY_BOUND edges against K2's egg state        (not measured: §4)
  │
  ├─ Policy ─ D_t ∈ {0, 1, 2}; cooldown until K2 moves toward K1's post-condition (04 §4.9)
  │
  └─ Notification ─ D_t = 1: template sentence, visual, at once (FU7, FU8)
                    D_t = 2: visual + audio, only from K1 safety bounds
```

Bounded memory (PIC constraint 2): K2's working memory keeps a recency window and the items
registry retires things after 3 min unseen; Fusion's state is the tracker's 576-state belief and
a set of told violations, constant in the stream length.

## 2. Compute budget

Per 4 s cycle (one observer call), on the Mac and as estimated for the 5090:

| Part | Mac (measured) | 5090 (estimate; H1–H5 not run) | Notes |
|---|---|---|---|
| Gate + light model | < 0.1 s | < 0.05 s | runs on every frame / 1 fps |
| Observer, single prompt | 1.6 s | ~0.3–0.5 s | E06 / E23 |
| Observer, split (2 prompts) | 3.2 s | ~0.6–1.0 s | E34c: food truth 83 vs 77 %, identity 90 % |
| Matcher B (code) | < 0.01 s | < 0.01 s | FU2: precision 41 % |
| Matcher D (Qwen3.5 9B, text) | ~3.5 s | ~0.3 s | FU2 / FU3b; cached per distinct note |
| Tracker + detector | < 0.05 s | < 0.05 s | FU3 / FU4 |
| Wording | template, 0 s | template, 0 s | FU8: models 60 % right step |

- **Mac:** single-prompt observer + matcher B + template fits a 4 s cycle (~1.7 s). The split
  observer and matcher D do not fit together (6.7 s).
- **5090 (32 GB):** the split observer (4B), the 9B matcher and the EUPE encoder fit in memory
  at once (4-bit: ~3 + ~6 + < 1 GB); the PIC's Gemma 4 E4B is no longer in the loop (§3).
- End-to-end latency for a recipe-order suggestion: the change reaches K2's memory in a median
  3.1–3.2 s (E24 change delay), the detector needs 3 of 4 calls (~12 s) and the tracker's fixed
  lag adds 32 s where it is used. Order suggestions therefore come **15–45 s after the step**,
  acceptable for "did you heat the oil?" and not for safety, which is why safety does not use
  this path.

## 3. Where the design departs from the PIC, and why

| PIC (`04`) | Deployed design | Evidence |
|---|---|---|
| Gemma 4 E4B for visual proposals, fusion and wording | Qwen3.5 4B observes; a 9B text model matches (5090 only); templates word | E04: Gemma 4 E4B weakest small VLM on recognition (0.18 vs 0.30); E23: none of six lighter models better than the 4B; FU8: free wording 60 % right step |
| CLIP + DINOv2 extractor writing `(entity, state, confidence, t)` | VLM notes in the observer's own words + items registry; Fusion maps them to K1 | `Notes/15`, E08 error layer at chance; FU2 |
| SSIM + ViT depth gate | depth score or view settling + heartbeat; EUPE boundary score | E03, E03b, E15 |
| One conflict score with two thresholds τ1, τ2 | evidence accumulation per expectation + step tracker; thresholds from a false-alert budget | FU1 (single notes do not separate errors), FU4 |
| `D_t = 1` waits for a pause | shown at once, visually | FU7: K2 pauses no better than chance |
| Confidence per K2 record | none usable | E32b token confidence AUROC 0.45; FU2 cosine ECE 0.45 |

The two research problems stay distinct (`00` table): **proactive activation** is the gate +
detector + policy (no user query anywhere), **dual-tier retrieval** is the matcher + tracker that
reads K2 through K1's REQUIRES graph. Constraints 1–5 of `00` hold: bounded memory, one-way
output, vendor-agnostic capture, local compute, no API.

## 4. What the deployed system can and cannot alert on

| Alert class | Path | Status | Evidence |
|---|---|---|---|
| Order / skipped step (`D_t = 1`) | matcher → DAG tracker → detector | **Not viable with K2 v3**: 42 % of synthetic deviations within 60 s at 0.84 false alerts / 10 min, precision 33 %; perfect notes 99 % / 0.06 | FU4, FU6 |
| Order errors as CaptainCook4D tags them | same | Only 1 / 26 dev order errors and 0 / 11 missing steps break K1's rules | FU5a |
| Step too long / not started in time | K1 durations | **Not possible yet**: 2 of 25 K1 nodes have a numeric duration | `Notes/22` §5 q3 |
| Doneness and burning (`D_t = 2`) | K1 safety bounds (62 / 70 / 140 / 150 °C) against K2's egg state | **Not measured, and K2 does not provide the input**: K2 was designed not to judge doneness; no small VLM says "setting" on more than 12 % of `cook` frames; SigLIP calls 88 % `scorched`; the bounds are temperatures with no sensor | `Notes/19` (Errors and doneness), E04 egg during `cook` |
| What is happening now (awareness, no alert) | K2 memory | **Works**: understanding 46–50 % (local reader), identity 90 %, food correct 77–83 % | `Notes/19`, E34c |

The honest summary: the deployed system **knows what is happening** (K2) and **where in the
recipe it is, with a delay** (FU3b: 43 % of K1-step calls right with a 32 s lag), but it cannot
yet **alert** reliably on either recipe deviations (K2's evidence is too thin) or safety (no
doneness input). Alert reliability is what makes alarms trusted: a system that cries wolf is
ignored [T128]–[T132], and the false-alert budget (≤ 1 suggestion per 10 min, no false audio,
`Notes/22` §3) is the right constraint even if it means alerting rarely.

## 5. Requirements, and the cheapest routes to them

1. **K2 must name the current K1 step's verb and food on ≥ 75 % of calls during a K1 step**
   (K2 v3: 36 %) **and invent a K1 step on ≤ 4 % of other calls** (K2 v3: 7 %) (FU6b, i.i.d.
   noise; real K2 did better than its i.i.d. copy, so the real bar may be lower).
   Route: the missing verb (E31 / E37, `Notes/21` §8): a small verb head on the 1 fps encoder,
   its top-3 confirmed by the VLM ("specialist proposes, VLM picks"); a 2×2 frame grid lost brief
   actions (E37d), so the head is the candidate.
2. **A doneness input for safety bounds.** Options in order of cost: a doneness question in K2's
   own words on `cook` frames (needs egg-state gold); a probe on encoder features (needs gold);
   an external temperature reading (a thermal camera or probe: a hardware change, outside the PIC).
3. **K1 durations** for timing alerts (`Notes/22` §5 q3) and, if order alerts are to cover
   skipped whisking or seasoning, **REQUIRES edges or a completeness rule** (q4).
4. **A breakpoint signal** if suggestions are to wait: the light model's boundary score (E15),
   not K2's notes (FU7).

## 6. Consequences for the user study (`05`)

H1 (timing, errors) and H2 (intrusiveness) compare Reactive vs Proactive; H3 compares single- vs
dual-tier relevance. With K2 v3 the proactive arm would alert rarely and late on order, and not
at all on doneness. Three ways to run the study, for the author to choose:

- **(a) As measured.** Deploy the high-precision paths only (order with the once-per-step
  detector, template wording); report how rarely it speaks. Honest, but H1 / H3 may have too
  few events to test.
- **(b) Perception assisted for the study** (a wizard marks step boundaries or doneness in real
  time, as perfect-K2 arms in PREGO-style work [T88]): tests Fusion and the policy at the ceiling
  FU4 measured (99 %), separating "is proactive help useful" from "is K2 good enough".
- **(c) Both,** within subjects: the gap between (a) and (b) is the cost of perception, which is
  FU5's (d) − (c) in the study.

## 7. Open questions for the author

1. Study design (a), (b) or (c) (§6).
2. Safety path: is a doneness input in scope (§5.2), or does the thesis state that `D_t = 2`
   from cooking state is future work?
3. The questions of `Notes/22` §5 (Fusion reference for FU5, false-alert budget, K1 durations,
   K1 REQUIRES / completeness).

## Change log

- 2026-11-17: created from K2 v3 (`Notes/19`) and FU1–FU8 (`Notes/22`); deployment in theory only.
