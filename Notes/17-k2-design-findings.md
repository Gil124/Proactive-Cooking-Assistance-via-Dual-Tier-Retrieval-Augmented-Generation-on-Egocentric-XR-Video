# 17 — K2 design: what works, what does not, and why (living note)

Started 2026-11-11. Collects evidence for how K2 should be built, from our experiments
(`k2/EXPERIMENTS.md`, E-numbers) and the literature (`[n]` PIC, `[Tn]` `07-bibliography.md`).
Each finding says where it comes from and what it implies. Update it with every experiment
or paper that changes a conclusion; do not delete superseded findings, mark them.

Scope reminder (`15`): K2 is judged on understanding what is happening (what is in use,
what the person does, events, what happened when), not on step recognition and **not on egg
doneness**: deciding states such as "coagulating" is Fusion's job, by rules over K2's
observations and K1's knowledge (author, 2026-11-11). Findings about egg state below are kept
because they inform Fusion's rules; they do not steer K2.

## A. What works (or is supported)

| # | Finding | Evidence | Implication for K2 |
|---|---|---|---|
| A1 | **Two speeds**: cheap processing on every frame, the expensive model only at events | StreamMind [T11] (event-gated LLM, 100 fps A100), Em-Garde [25], YETI [8]; E03b gate drops 87 % of frames and keeps 93 % of step starts within 2 s | Keep the gate in front of the VLM; schedule VLM calls on gate events (E06) |
| A2 | **Head settles after a step change**; key moments are the first steady view after movement | E03 (SSIM 0.31 at step starts, recovers after); YETI's pause signal [8] | Settle rule in the gate; YETI's pause goes to the intervention policy (`04` §4.9) |
| A3 | **Text memory for the long term, visual features for the short term** | ProVideLLM [T13] (verbalised long-term tokens, ~2 GB), Vinci2 [T15] (summaries + graph + embeddings) | K2 records in words (SES chain) plus the last few gated frames' embeddings |
| A4 | **Object-centric memory** | EgoMemReason [T20] splits memory into entity / event / behaviour, entity = object-state trajectories; ObjectStream [T21] (objects as memory anchors); ProactEgoMem [T7] state tracking | Records keyed by entity (egg, pan, butter, oil), not one free-text stream |
| A5 | **Small VLMs describe well enough to be useful** | E04: Qwen3.5 4B 4-bit ≈ Qwen3.6 27B on every diagnostic; ProactEgoMem: once detected, events are described correctly ~88 % | Model size is not the main lever; when and what to ask is |
| A7 | **Egocentric narrators already do K2's job in text** | LaViLa [T23]: a video encoder + small language decoder trained on Ego4D writes time-stamped narrations of what the camera wearer does | Candidate K2 observer far smaller than a VLM; test on the understanding layers (E09) |
| A8 | **When K2 records something, it is usually right** | E08 result 1: order correct 75–94 % when both steps are in the memory, for all 12 VLMs; ProactEgoMem [T7] ~88 % description accuracy once detected | Keep the per-record content simple; spend effort on coverage |
| A9 | **A 4-bit 4B local model is in the top group** | E08 result 1: Qwen3.5 4B MLX on the Mac 37 % (CI 28–44) vs Gemini Flash 41 % (31–50), Gemini 3.1 Pro 36 % | Hardware spec can target a 4B-class VLM; confirm latency on the 5090 (H1) |
| A10 | **Listing items in use helps larger models, not the 4B** | E08 result 2: `entities` vs `default` on Qwen3.5 9B / Qwen3.6 27B: understanding 38→39 %, 32→38 %, presence false yes 7–11 %. *Revised 2026-11-12 (dev08f):* on Qwen3.5 4B it drops 44→35 % (fewer steps recorded, vaguer items); OSCaR [T24] | Choose the record format with the model; for the 4B keep FOOD / ACTION. Free-text states stay (Fusion maps them) |
| A11 | **Call the VLM at the gate's key moments, not on a clock** | E06 arm B: Qwen3.5 4B 37→44 % (CI 37–50), 2B 25→38 %, with 21 % fewer calls; boundary F1 unchanged | Schedule VLM calls on gate forwards (cap 0.25/s); the best K2 so far is Qwen3.5 4B 4-bit on a 16 GB Mac. Gemma 4 E4B does not benefit (21 %) |
| A12 | **About 0.25 VLM calls/s is enough** | E06 arm C: every gate forward (2.2 × calls) = arm B within 1–2 points; boundary F1 unchanged | Hardware budget: one 4B-class call per ~4 s plus the gate; the gain comes from where calls land, not how many |
| A13 | **The light model finds boundaries better than the VLM's wording, but must not decide the record alone** | E15: embedding prediction error (On-GEBD-style [T29]) F1 ±5 s 0.36–0.39 vs chance 0.19–0.21 (+0.15 to +0.18), vs +0.06 for the VLM's wording. *E15b:* cutting the memory only there drops understanding 44 → 33 % (fewer segments, notes taken mid-movement) | Boundary F1 is not a proxy for understanding; use the light model to date or add cuts, not to replace the VLM's change detection (E15c, E15d) |
| A14 | **Where the VLM is called is not what limits the memory** | E13 (88 % of calls on gate events vs 57 %), E14 (change flag), E14c (no cap, boundary F1 0.36): 3-pass understanding 36 / 39 / 39 % vs 42 %, timing not better on all counts | Stop tuning call placement and segment cuts; work on what the record says (E17) and on looking again when asked (E18) |
| A15 | **The light model needs a steady stream** | E15's rule on gate frames only (≈ 1 per 2.2 s, irregular): margin +0.09; same encoders at a uniform 1 fps: +0.16 to +0.18 | Run the light model at a fixed low rate (1 fps is enough) beside the gate, not only on forwarded frames |
| A16 | **Step gold under-credits K2; K2 needs its own truth metric** | E20: 30 % of sampled K2 time is non-recipe kitchen activity (fridge, washing, utensils), much of it inside gold step spans; of the red `now` cells 11 % are fully true notes, 62 % partly. K2 is weakest on that activity (46 % wrong). *Author check (56 notes):* true or partly true 93 %, fully correct 61 %; the judge was too strict (91 % agreement on true vs wrong) | Report note truth (frames-based judge, author-validated) beside the step questions; prompt for non-recipe actions; keep changes inside a segment |
| A6 | **Change-descriptive prompts on the whole pan** work best for heat-induced changes with CLIP | Kanazawa et al. [T18]: prompts with a change description ("boiling and bubbling water") best; whole pan better than a crop of the contents | If an encoder is used for state, prompt with the change and the whole pan |

## B. What does not work (and why)

| # | Finding | Evidence | Why | Implication |
|---|---|---|---|---|
| B1 | **SSIM as written in the PIC does not filter head-mounted video** | E03: forwards ~95 % of frames | The head always moves; SSIM rarely reaches 0.9 | Replaced by depth + settle + heartbeat (E03b) |
| B2 | *(for Fusion)* **Zero-shot CLIP-style egg state is unreliable** | Kanazawa et al. [T18]: egg coagulation timing error 82–100 s (same power), recognition "largely failed"; E04: SigLIP 2 text alignment calls 88 % of `cook` frames `scorched`; CLIP rarely `coagulating` | Egg appearance varies between trials; "setting" is a slow, low-contrast change | K2 should not try to label egg state; Fusion's rules should combine several K2 observations over time (and K1's timing/thermal bounds) instead of trusting one frame |
| B3 | *(for Fusion)* **VLMs rarely describe the intermediate egg state** | E04: no model says "setting" in more than 12 % of `cook` frames, although the prompt asks how cooked the food looks | One line mixes what the food is, its look and its doneness in 12 words; at 360p the change is subtle | Fusion should not rely on K2 wording a doneness state; K2 records what is in use and what is done to it (E08) |
| B4 | **Answers without grounding** | ProcObject-10K [T19]: plausible answers but temporal evidence mIoU < 45 %, attributed to linguistic priors; S-EMBER [T9]: answering and localising together is far below humans | Models fill in from what usually happens | Every K2 record carries its time and evidence frame; the reader must not use recipe priors (E08 prompt) |
| B5 | **Detection, not description, is the bottleneck** | ProactEgoMem [T7]; E04: K2 boundary precision 12–22 %, F1 only +0.02–0.09 above chance | Segmentation by text change on a 4 s clock fires on rewording and misses quiet changes | Write records on gate events and on entity-state change, not on any change of wording (E06, E08) |
| B6 | **Background changes are hard** (no motion cue) | ObjChangeVR [T10] | The egg sets while the cook looks away | Heartbeat keeps the pan seen (E03); K2 should keep an entity's last state with its age, and re-check it on the next view |
| B8 | **Coverage is K2's main failure** | E08 result 1: presence recall 11–41 %; 35–86 % of order questions find a step missing; start times within 10 s only 9–44 % even when answered | 4 s clock + text-change segmentation misses or blurs steps | Write records on gate events and list items in use (E06, E08 variants) |
| B9 | **Error events are not visible in K2's log** | E08 result 1: error recall 2–17 %, decoy false yes up to 51 %; [T28] reports near-random error detection on CaptainCook4D; [T27] | Many errors are quantities or deviations from the recipe, which need K1 | Error detection belongs to Fusion (K1 expectation vs K2 observation); K2 should record amounts and heat settings when visible, not judge errors. By category: technique 10 %, preparation 9 % recall (written as plain facts), measurement 2 %, temperature 0 % (not in the log) |
| B10 | **Stronger API models do not fix it** | E08 result 1: Gemini 3.1 Pro 36 % < Gemini Flash 41 %; Qwen3.6 27B 30 % | The limit is what the memory keeps, not the describer | Do not buy a bigger model; change the record policy |
| B11 | **Item lists blur timing** | E08 result 2: when ±10 s 5 %, median error 30–38 s with `entities` | Items stay listed before and after they are acted on (hypothesis); in every format, memory segments are 15–20 s median, so the log cannot date finer than a segment | Mark which item changed at each record (SES transition), date events from changes, keep per-call times inside a segment |
| B7 | **Long horizons degrade memory** | EgoMemReason [T20]: best 39.6 % overall, worse with longer evidence spans | Context grows; models lose track | K2's boundedness (clear on step completion, `04` §4.7) is supported; keep the record compact |

**Measurement caveat (2026-11-12, `dev06r`):** the reader is not repeatable: the same memory re-scored moves understanding by 2 points and single components by up to 12 (order). Differences below ~5 points overall are not evidence; A11/A12 read with that in mind (B ≈ C).

## C. Open questions (with the experiment that answers each)

| Question | Experiment |
|---|---|
| Does calling the VLM at key moments beat a 4 s clock, at equal cost? | E06 |
| Which record format lets K2 answer what / when / whether best: free text, entity–state–action, encoder + VLM at boundaries? | E08 |
| Is a fast per-frame module (encoder track) needed in K2 at all, or does the VLM at events suffice? | E09 (understanding layers) |
| How well do Fusion's rules derive egg state from K2's observations? | Fusion phase (needs egg-state gold) |
| What is the smallest hardware that keeps the frame → record lag under budget? | H1–H3 (5090); report TeleEgo's Real-Time Accuracy and Memory Persistence Time [T22] |

## D. How to improve detection and timing (literature → K2, 2026-11-12)

K2's two weakest points (E04, E06, E08): it *misses* steps (presence recall 11–41 %) and it
*dates* them coarsely (when ±10 s 5–14 %; boundary F1 ~0.03–0.06 above chance). Today a
boundary exists only when the VLM's wording changes, and a segment keeps only its first text.

| # | Idea | Literature | What it changes in K2 | Test |
|---|---|---|---|---|
| D1 | **A boundary detector on the image stream, separate from the text** — prediction error or self-similarity on frame embeddings, with adaptive thresholds | On-GEBD [T29] (prediction error + statistical threshold, ≈ offline quality); VidParse [T30] (DINOv2 self-similarity, training-free, beats trained ProTAS) | The gate already computes DINOv2 features; boundaries come from vision, the VLM only describes. Note E04: DINOv2 *consecutive-frame* change was below chance; these use windowed similarity and adaptive thresholds | E13: boundary F1 and when ±10 s on dev |
| D2 | **Hand–object contact as the event trigger** — a step usually starts when the hands take or touch a new object | TouchMoment [T32] (first-contact frame spotting); VidParse [T30] (hand-object detector) | Gate forwards, and K2 opens a record, on contact onset / object-in-hand change | E13 arm: contact trigger vs settle rule |
| D3 | **A small trained causal segmenter** on frozen features, class-agnostic (boundaries only, no step names, so no K1 vocabulary) | ProTAS [T31] (causal + progress prediction); online trails offline by a wide margin | Needs the CaptainCook4D train split; more work, stronger boundaries | Later, if D1/D2 are not enough |
| D4 | **Ask the VLM what changed since its last record**, with the previous record in the prompt | Streaming dense captioning [T33] (earlier captions as context, avoids duplicates); OSCaR [T24] (state-change descriptions) | Rewording no longer looks like change; real changes are named explicitly (SES transition in the VLM's words) | E14: change prompt vs default on the 4B |
| D5 | **Refine the time at a boundary**: once a change is found, look back over the buffered frames between the last two calls to find the onset | TimeRefine [T35] (coarse-then-offset); hierarchical event memory [T34] (event proposals at several durations) | Costs one extra call per boundary, not per frame; times come from the evidence frame, not the segment start | E15 |
| D6 | **Keep every observation inside a segment** (with its own time) | Our finding (segment keeps only its first text) | Reader / Fusion see all evidence | *Done, E08 run 4:* median start error 29 → 13 s (4B), but false yes 19 → 31 % and overall unchanged. Keep evidence *times* and changed text, not every repeat; combine with D4 |

**2026 additions (searched 2026-11-12):**

| # | Idea | Literature | What it changes in K2 | Test |
|---|---|---|---|---|
| D7 | **Ask for time in a form the model is good at.** The way a model outputs time matters more than its size | [T36]: continuous decoding beats text timestamps at every scale; 0.5B > 8B-with-text. For K2 without training: never ask the VLM for times; K2 stamps each call itself and the VLM only says *whether* something changed (binary / short label), which small models do reliably | Times come from K2's clock + change flags, not from text | Part of E14 (D4) |
| D8 | **Similarity-minimum boundaries** on the cheap stream | StreamForest [T39] cuts meta-events at local minima of inter-frame similarity; ColorTrigger [T37] uses a sliding window over cheap frames with a credit budget | A windowed, local-minimum rule on the gate's embeddings instead of a fixed threshold on consecutive frames (why E04's DINOv2 track failed) | E13 |
| D9 | **Onset metric for streams** | EgoSDQES [T38]: Streaming Recall within −5 / +10 s, Streaming Minimum Distance | Report K2 onset timing the same way next to when ±10 s | Add to `k2 understand` / eval |

**D10 — How Google's Astra recalls "where did I leave my glasses" (searched 2026-11-12).**
No paper exists; what is public: Google describes Astra as continuously encoding video frames,
combining video and speech into a timeline of events and caching it for recall [T42]; the
underlying ability is Gemini's long-context video recall, > 99 % for a single-frame needle in
hours of 1 fps video kept as tokens [T43]; the public Live API caps a session at 128k tokens
(~258 tokens per second of video) and drops or summarises the oldest context to go longer
[T44]. Reported memory: ~10 minutes. So Astra's recall is **raw visual evidence kept and
re-read at question time by a very large model**, not a structured memory.

What that means for K2 (16 GB Mac / one 5090, 4B-class model, 15–40 min cooks):
- Keeping every frame as tokens is not affordable locally (a 15-min cook at the gate's
  ~0.4 frames/s × ~258 tokens ≈ 90k tokens; too much for a 4B model's working context and
  latency). The affordable version is **retrieval**: keep the gated keyframes (small JPEGs) and
  their embeddings next to the text log, and at question time fetch the few relevant frames
  (by text-image similarity or by the log's time window) and let the VLM look again.
- This attacks K2's main failure, **coverage** (P3): a step that never made it into the text
  can still be found in the stored frames. It is "giving the model the video at question
  time", but only the frames K2 kept, so it stays a bounded K2 buffer (PIC §4.7) and is the
  PIC's retrieval tier applied to K2's own evidence.
- Proposed **E18**: keyframe store + retrieval at question time vs text log alone, same 618
  questions; retrieval by SigLIP 2 text-image similarity and by log time window; answerer a
  local VLM (Qwen3.5 4B) so own recordings never leave the machine. Cost: storage ~10 MB per
  cook; one extra VLM call per question.

**D12 — Anchoring: keeping object identity across time (searched 2026-11-12, for E21).**
Systems that keep identity stable never let the language model invent it: identity comes from
re-ID or a deterministic matcher, and the VLM only describes or confirms (ReflectWorld-MM [T45],
FOLIO [T46], VideoAgent [T47]). Small models fail at free entity tracking (VET / TOC / SVC
benches [T49]; entity tracking needs large models [T50]), which explains `entities` on the 4B
(dev08f, 35 %). Food changes appearance (VOST [T51]), so re-ID should key on the container
(bowl, pan), and zero-shot kitchen re-ID is only ≈ 50 % mAP [T52]: a supporting signal, not a
judge. Bounded working memory is the norm: ≤ 8 targets with timeouts [T45], 4 detailed + 10
compact with 0.75 decay [T46]. Evaluation: wrong-merge rate and names per physical object
(FOLIO's audit), correct anchors after N s (OSNOM [T48]), plus downstream memory questions.
Design applied to E21 (`EXPERIMENTS.md`).

**D13 — Anchoring, practical options (searched 2026-11-13, [T60]–[T63]).** Ranked: (1) score the
registry on HD-EPIC's object associations (identity ground truth, no labelling; external check);
(2) a hand-object detector (100DOH / Hands23, MIT) to pick the *in-use* object as the anchor
candidate, so two bowls on the counter are not confused; (3) a two-image "same object?" VLM call
only as a veto when the matcher is unsure (small VLMs 54–71 %, biased to "yes"); (4) a crop
embedding as a tie-breaker with recency, never alone (near-identical distractors); (5) an
open-vocabulary detector (YOLOE, OWLv2) only on the 5090 after a 50-frame check. No published
system measures anchoring itself (ESOM: detection, not memory, is the bottleneck), so E21's
audit is a contribution. E21 arm b is revised accordingly: hand-object crop + DINOv2 crop
embedding as a tie-breaker, not a detector-based re-ID.

**D11 — Candidates from the author's shared resources library (2026-11-12, unverified:
written from abstracts / summaries; check each paper before citing or relying on numbers).**

| Candidate | Claimed | Where it could help K2 | Priority |
|---|---|---|---|
| V-JEPA 2.1 (Meta, arXiv:2603.14482) | Video encoder trained to predict masked / future content in latent space; per-pixel features + motion | E15's best rule *is* prediction error; a model trained to predict the next moment should give a cleaner "surprise" signal than the mean of past frames | **High**: E15e |
| C-RADIOv4 (NVIDIA, arXiv:2601.17237) | One backbone distilled from SigLIP 2, DINOv3, SAM 3 (412M / 631M); permissive licence | One forward pass for the gate (DINO-like depth / novelty), the boundary signal (SigLIP-like) and E18 retrieval: fewer models on the 5090 | **High**: E15e, H1 |
| SigLino (TII) | SigLIP 2 + DINOv3 features from one pass; licence unchecked | Same role as C-RADIOv4, smaller | Medium |
| EUPE (Meta, arXiv:2603.22387) | Distilled encoders 6M–89M for phones / edge | Gate + boundary detector on the glasses or phone, sending only key frames (bandwidth, H4) | Medium (H4) |
| EmbeddingGemma 2 | Text / image / video / audio in one space, 740M, Apache 2.0, ~567 MB quantised | E18: find the keyframes for a question by text-to-frame similarity, on device | Medium (E18) |
| TULIP (arXiv:2503.15485) | CLIP replacement keeping fine detail (counting, spatial) | E17 facts (counts, amounts) and E18 retrieval of small objects | Medium |
| Agentic video selection (Gemini API) | The model chooses which segments to look at; up to 88 % fewer tokens | Same idea as E18 (look again only where needed) | Design support for E18 |
| DAAAM (MIT) | Real-time 4D scene memory from video, queried by an LLM | Object + location memory, "where did I leave…" (D10) | Read; object-centric memory (A4) |
| OccamToken (arXiv:2605.29657) | Drop visual tokens using the register token | VLM latency on the 5090 (H1) | Low until H1 |
| Test-time registers (arXiv:2506.08010) | Removes ViT attention artifacts, no retraining | Cleaner patch features for the gate / boundaries; marginal for global embeddings | Low |
| Not for K2 | vLLM-Hook (text LLMs), LaSt-ViT (needs retraining), Meta CLIP 2 (non-English text), DeBias-CLIP, Platonic JEPA (theory), Cohere Embed 5 (paid documents), sports entries | | – |

Gap the library also flags, and K2 needs for H1–H3: serving a VLM on a *stream* in real time
(vLLM / SGLang / TensorRT-LLM, KV-cache reuse across consecutive frames, frame caching,
token pruning). To be searched.

Confirmed again in 2026: ProactEgoMem [T40] and EgoPro-Bench [T26] — timing, not content,
is where streaming systems fail; ColorTrigger [T37] — a cheap always-on trigger plus a budget
on expensive calls keeps ~92 % of quality with ~8 % of expensive frames (our E06: 0.25 calls/s
cap equal to no cap).

Order: D6 (done: helps timing, adds noise) → D4 + D7 (prompt only) → D1 + D2 (gate side, no API) → D5 → D3.

## D. Log of changes to this note

- 2026-11-11: created from E03–E04, Notes/15–16 and the papers [T7]–[T21].
- 2026-11-13: D13 (anchoring, practical options [T60]–[T63]).
- 2026-11-12: D12 (anchoring literature, [T45]–[T53]) for E21.
- 2026-11-12: author review collected in `k2/AUTHOR_REVIEW.md` (rankings, notes, author vs metrics).
- 2026-11-12: A16 revised after the author's labels; E21 (anchored memory) from the author's idea.
- 2026-11-12: A16 from E20 (author observation on the review pages).
- 2026-11-12: A14 from E13/E14/E14c (3 passes); A15 from E15e run 1.
- 2026-11-12: D11 (resources library candidates, unverified).
- 2026-11-12: D10 (Project Astra recall, [T42]–[T44]); E18 proposed.
- 2026-11-12: A13 from E15 (vision boundaries), revised after E15b.
- 2026-11-12: D7–D9 from 2026 papers [T36]–[T41].
- 2026-11-12: section D (how to improve detection and timing) with [T29]–[T35].
- 2026-11-12: A10 revised after dev08f (entities hurts the 4B model).
- 2026-11-12: A11, A12 from E06 arms B and C.
- 2026-11-12: A10, B11 from E08 result 2 (record format).
- 2026-11-12: A8, A9, B8–B10 from E08 result 1 (devall01, 12 VLMs); [T24]–[T28] added to `07`.
- 2026-11-11: egg doneness moved out of K2's scope (author): B2, B3 marked "for Fusion"; E09
  rescoped to understanding; egg-state timeline moved to the Fusion phase.
