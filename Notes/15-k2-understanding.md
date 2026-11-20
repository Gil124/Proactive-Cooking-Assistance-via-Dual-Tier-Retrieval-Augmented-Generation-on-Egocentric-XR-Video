# 15 — What K2 is evaluated on: understanding, not step recognition

Author decision, 2026-11-11: the importance of K2 is **understanding what is happening** in the
user's world (and remembering what happened and when), **not detecting which recipe step the
user is on**. This note records why, what the literature measures, and how the K2 evaluation
changes. Written to be reused as thesis text. References: `[n]` = PIC numbering, `[Tn]` =
added after the PIC (`07-bibliography.md`, section "Added after the PIC").

## Why: the PIC already defines K2 this way

- **§2.1** — K2 is "a high-velocity buffer of time-indexed, object-centric trajectories that
  record the unary property transitions of tracked entities (for example, an egg progressing
  from liquid to coagulating to solid)".
- **§3.1** — current networks "label actions such as 'stirring' or 'pouring' without
  reasoning over the downstream pre- and post-conditions"; in cooking "the salient event is an
  intra-object state change" [15]. Action or step labels are named as the *limitation*, not
  the goal.
- **§4.7** — a K2 record is `(entity_id, state_label, confidence, t)`, chained as
  State–Event–State transitions `S_{t-1} --E_t--> S_t` [18].
- **§4.8** — Fusion compares K1's *expected* post-condition with K2's *observed* state. Which
  step the user is on is K1's and Fusion's business (K1 holds the step graph); K2 supplies the
  evidence. The one step-related duty in §4.7, clearing records once a step is complete, is
  decided with K1, so it belongs to Fusion.

K2 is independent of K1 (`04` §4.5 revision, 2026-10-25). Scoring K2 by step recognition
would re-introduce K1's vocabulary through the back door and measure the stand-in alignment
as much as K2 (E04: Fusion's text match maps "stirring vegetables" to `cook`).

## What the literature measures

| Work | What it scores | Lesson for K2 |
|---|---|---|
| SPOC [15], VidOSC [T5] | Object state change: initial / transitioning / end state per frame or region | The PIC's core target. VidOSC's three phases map onto liquid / coagulating / solid |
| Ego4D OSCC [21] | State-change detection and the point of no return | Time of the change matters, not only its presence |
| TubeletGraph / VOST-TAS [T6] | Track an object through transformations and describe each state change ("Track Any State") | State changes as a graph of described transitions: the SES chain |
| EASG, EASG-Bench [T3, T4] | Who did what to which object, as a scene graph; QA over it, weakest on temporal order | "What is happening" = actor + action + objects + their relations over time |
| ProactEgoMem [T7] | Streaming, no user query: start/stop state tracking (on/off, open/closed), then QA on frequency, duration, order, final state. Metrics: Start@0.2, detection P/R/F1, QA accuracy | Closest to K2. Once an event is detected it is usually described correctly (~88 %); **detection is the bottleneck**; most starts are late |
| EGOSTREAM [T8] | Streaming episodic memory with an *Answer Validity Window*: how long an answer stays true as the scene changes | Separates forgetting from the world changing: exactly K2's "what is true now" vs "what happened" |
| S-EMBER [T9] | Memory retrieval on Ray-Ban Meta footage: answer **and** localise in time | Models are moderate at each alone and fall far short when both must be right; temporal grounding does not improve with model size |
| ObjChangeVR [T10] | State changes that happen without the user's interaction (in the background) | The egg changes while the cook looks away: the heartbeat's reason to exist (E03) |
| CaptainCook4D [T1] | Errors in procedural activities, 7 categories with free-text descriptions per step | Ground truth for "what went wrong", already annotated on our videos |

Common thread: understanding is scored as **entity states and events, with their time**, and
as the ability of a memory to answer **what is true now and what happened when**, not as a
step label per frame.

## How the K2 evaluation changes

*Revised 2026-11-11 (author): K2 does not judge egg doneness either. Whether the egg is
coagulating is decided in **Fusion**, by rules over K2's observations and K1's static
knowledge (pre/post-conditions, thermal bounds). K2's job is to observe and remember what is
happening. The egg-state metrics of `12` Q1 move to the Fusion evaluation.*

Primary (what K2 is for):

1. *(moved to Fusion: entity-state timeline, egg macro-F1, transition-time error. Fusion
   derives states from K2's observations with rules; scored there once egg-state gold exists.)*
2. **Memory questions** (new layer): templated questions answered from K2's memory alone and
   scored against gold, in the style of [T7, T8]: final state ("is the egg set?"), time ("when
   did the eggs go into the pan?", tolerance ±τ), order, duration ("how long was the pan on the
   heat before the eggs?"), and validity (an answer counts only inside its validity window).
   Questions are generated from gold annotations, so no K1 vocabulary reaches K2.
3. **Events that matter** (new layer): CaptainCook4D's error annotations on the egg videos
   (dev: 164 error tags, e.g. *Temperature Error: low heat instead of medium*, *Technique Error:
   egg shells in the bowl*, *Timing Error*). Scored as detection: does K2's record contain
   evidence of the event, near its time (precision, recall, F1, start error), and is it
   described correctly. Only visually checkable categories are scored (temperature, timing,
   technique, preparation); order and missing steps need K1 and are Fusion's.

Diagnostic only (reported, not used to rank models):

- **Boundary F1 vs chance** (E04): *when* K2 notices change. Useful for the gate and the
  segmentation rule, not a measure of understanding.
- **Step recognition after alignment**: measures K2 + the stand-in Fusion together; moves to
  the Fusion evaluation.

## Consequences for the plan

- E04's ranking by step macro-F1 is **not** the model choice. Model choice waits for the
  primary layers; E04 stays as the record of what each model *says* (videos, E07 review).
- Egg-state annotation is **not** needed for K2; it is needed later for Fusion's rules.
- The VLM prompt stays generic (no K1 words). It may ask what is in use and how each thing
  looks, in the model's own words (E08), but never for doneness labels: Fusion turns
  observations into states.
- ProactEgoMem's finding (detection, not description, is the bottleneck) matches E04 (K2's
  boundaries are only modestly above chance): improving *when* K2 records is as important as
  which model describes.
- 2026-11-20 (E81): the batched read (all of a video's questions in one call) leaks across question types: order and
  error questions quote steps that happened, with times, which answers presence and *when*. One question per call
  scores 6.4 points lower. Batched comparisons share the leak; E82 checks a by-type read as the fix.
