# 22 — Fusion (K1 + K2): research and design, in theory

Started 2026-11-17, when the K2 experiments closed at K2 v3 (`19-k2-design.md`, commit f56c053).
Author mandate (`k2/AUTHOR_REVIEW.md` §8, memory): research how combining K1 and K2 can, in theory,
improve results before any deployed test, and document sources and decisions. The architecture
being refined is `04-architecture.md` §4.8 (Fusion) and §4.9 (policy). Sources are
**[T88]–[T155]** in `07-bibliography.md`, collected by two literature passes on 2026-11-17.
Six papers were found by both passes and keep their first number (T120 = T106, T123 = T100,
T143 = T88, T144 = T90, T145 = T102, T147 = T101).

## 1. What Fusion receives

**From K2 (v3, measured on CaptainCook4D dev):**
- A time-stamped log with FOOD, ACTION and ITEMS tracks, segments of up to 3 claims, and SES transitions.
- ACTION is one of 13 verbs plus an object.
- About 12 % of action lines are wrong, and the food line is correct 77 % of the time (83 % with the split observer, E34c).
- The memory names a gold step's verb, its food, or both for about 70 %, 60 % and 45 % of steps.
- Change detection is +26 points over chance at ±5 s.
- Item identity is 90 % on answered questions.
- **The observer's token confidence carries no signal (AUROC 0.45, E32b)**, so per-note confidence cannot gate alerts.

**From K1 (`k1/data/k1/graph.final.json`, k1-1.0):**
- 25 nodes (Process, Transfer, Plate) with pre- and post-conditions, ingredients, tools and safety bounds.
- 221 edges, including REQUIRES (physical order, each with a reason).
- 8 preference points with 21 alternatives.
- The graph was built from seven web egg recipes, **not** from CaptainCook4D's recipes.

**Coverage check (computed 2026-11-17, dev split):**
- Only **43 % of dev steps (101 / 233; 37 % of step time) map to a K1 action.** The rest are `other`: chopping, adding tomatoes, herbs and milk (`k2/config/label_map.yaml`).
- **68 of the 164 dev error annotations fall on K1-covered steps:**

  | Error type | Count on K1-covered steps |
  |---|---|
  | Order | 26 |
  | Technique | 12 |
  | Missing step | 11 |
  | Preparation | 9 |
  | Measurement | 6 |
  | Temperature | 2 |
  | Timing | 2 |

- Errors are annotated in 9 of 14 dev videos. The 5 clean videos are 16_3, 16_17, 16_10, 22_13 and 22_21.
- Missing-step errors have no timestamp (t = −1), so they can only be scored per video.

This means Fusion on CaptainCook4D must be evaluated either on the K1-covered part or with
CaptainCook4D's own task graphs standing in for K1 [T1]. Steps K1 does not know must come out
as "unmatched", never forced onto a K1 node.

## 2. What the literature says

**A procedural prior helps most when the observation is weak.** Measured gains:

| Setting | Gain from the prior | Source |
|---|---|---|
| Text-based zero-shot keystep labels | 9.8 → 16.3 (+66 % relative) | T92 |
| Video features | +0.1 | T92 |
| Assembly step recognition, weak detector | order similarity 0.24 → 0.60 | T105 |
| Assembly step recognition, real detector | +0.02 F1 | T105 |
| Online step grounding, HT-Step / CrossTask | +5.4 / +5.5 R@1 | T99 |
| Online step grounding, egocentric Goal-Step (loosely ordered) | −1.9 | T99 |
| Same filter with oracle dependencies | 82.2 vs 43.3 | T99 |
| Grammar parsing | Edit +1.4 to +7.9, frame accuracy ±1 | T97 |

So the prior fixes order and fragmentation, not frame labels. K2 is text-based and noisy: about 12 % wrong verbs, and both verb and food named for only 45 % of steps. That puts it in the regime where a prior should help tracking.

**Graph-based mistake detection loses most of its margin under real recognition noise.**
- Task-graph precondition checks beat the best baseline by +19.8 F1 with ground-truth steps, but only by +7.3 and +1.3 with predicted steps [T90, T91]. Missed actions are flagged as missing preconditions.
- PREGO-style forecasting reaches only 10.7–30.7 % precision **even with oracle steps** [T88]. TI-PREGO loses 7–23 F1 going from oracle to real steps [T89].
- On CaptainCook4D every published method sits at EDA 69–72 and AUC about 0.60, against 0.51 random [T102–T104]. Zero-shot VLMs reach 9–22 F1 on order errors and about 4–12 on missing steps [T1].
- Captions fed to an LLM give mistake detection at chance [T108]. HoloAssist's mistake precision is 10–13 % [T106].

**The closest precedent is PrISM-Observer [T100, T124].**
- It runs a Viterbi pass over a step graph with step durations, on top of recognisers that are only about 50 % accurate.
- It intervenes only when the step belief's entropy is low. It reminds at E[D] − 15 s, and says "you forgot" at E[D] + 15 s if the step is still unseen.
- In cooking, timing error fell from 119.5 s to 61.5 s, and 22 of 25 forgotten-step notices were correct.

This is the same shape as K1 + K2: a noisy step sensor, a procedural prior, and reminders.

**People punish false alarms more than misses.**
- Imperfect advice helps only above about 70 % reliability [T129].
- False-alarm-prone automation hurts more than miss-prone automation [T128].
- About 90 % of people match their compliance to the alarm's true-alarm rate [T130].
- Only between under 1 % and 36 % of hospital alarms are actionable, and delaying alarms reduces the load [T132].
- PAUC scores silence (0.5) above a wrong reply [T118].
- Deferring to task breakpoints lowers frustration [T125]. Horvitz's expected-utility rule sets the thresholds from the cost of a false action against a missed one [T126].

**Confidence when the model's own is useless.**
- Abstaining on the model's own softmax answers under 8 % of VQA questions at 1 % risk [T141].
- Certifying single VLM claims to under 5 % hallucination abstains on over 80 % of claims [T142].
- The working alternatives are evidence accumulated over time (SPRT, CUSUM [T135, T136]) and thresholds calibrated on held-out data to a stated false-alert budget (conformal risk control, Learn-then-Test [T137, T138]).

**Matching free text to steps.**
- Embedding models rely on nouns and blur verbs [T111].
- Several weak matching paths fused beat a single one [T110].
- Entity linking works as a shortlist followed by an LLM pick or "none" [T112].
- Sentence-embedding matches are usable but noisy pseudo-labels [T109].
- Small VLMs read a plain step list better than a DAG [T104]. So the graph logic stays in code, not in the prompt.

**Grounded warning text.**
- KG retrieval raises factual precision by about 17–20 points (FActScore 55 → 72–75 % for GPT-4o) [T149].
- Checking output triples against the context with NLI pinpoints unsupported claims [T150, T151].

## 3. Design that follows (refines `04` §4.8–4.9; provisional until the FU experiments)

```text
K2 log ──► (1) per-channel matching ──► (2) step tracker ──► (3) evidence per expectation ──► (4) policy ──► (5) wording
           verb: symbolic 13→K1         forward filter over    CUSUM of LLRs, per K1          D_t 0/1/2,      4B LLM, K1 path +
           food: top-3 + LLM tie-break   completed-step sets    post-condition / REQUIRES /    budget-         cited K2 notes,
           thing: id → Tool, cached      of REQUIRES, branches  duration / safety bound        calibrated      triple check,
           + "unmatched / other"         open at variation pts                                 thresholds      template fallback
```

1. **Match by channel, not with one embedding.**
   - ACTION: K2's 13 verbs map symbolically to K1 action classes, through a confusion table estimated on dev [T111].
   - FOOD: an embedding shortlist of K1 ingredient and state nodes. A local small LLM breaks ties only when the margin is low [T112].
   - THING: registry ids link to K1 Tool nodes once, and the link is cached.
   - Every entry may also match "unmatched / other", which covers the 57 % of CaptainCook4D steps K1 does not know.
2. **Track the step with a belief, not an index.**
   - State: the set of completed steps (a downset of the REQUIRES DAG) plus the active step, with branches kept open at preference points [T95, T102].
   - Transitions: allowed only when the REQUIRES edges are satisfied. Each step has a duration prior [T100], from CaptainCook4D dev step lengths unless K1 gains durations (open question 3). Skips get a low omission prior, the GTG2Vid node drop [T96].
   - Unmatched notes are absorbed by a background state, the Drop-DTW drop cost [T94].
   - Hysteresis: a step is committed only when its evidence persists or the next step is confidently seen [T98].
   - With 25 nodes, exact inference runs on every K2 entry, about every 4 s.
3. **Conflict = accumulated evidence, per expectation.**
   - For each active K1 expectation (post-condition, order, duration, safety bound), each aligned note supports it, contradicts it, or says nothing.
   - q0 = P(contradict | no deviation) and q1 = P(contradict | deviation) are measured on dev.
   - c_t is the CUSUM of the log-likelihood ratios [T136]. Single notes never alert.
   - There are two kinds of conflict:
     - **Positive** (K2 sees what K1 forbids now, e.g. step B with prerequisite A unlikely done, or time-in-state past a bound): may escalate.
     - **Absence** (an expected post-condition unseen): fires only after K1's duration bound plus a margin, and only as a suggestion. K2 names both verb and food for just 45 % of steps.
4. **Policy for precision.**
   - The default is silence. Target alert precision is at least 0.7 [T129], and audio alerts (D_t = 2) need two independent cue types to agree.
   - τ1, τ2, h and the cooldown are chosen on dev for a stated budget: at most 1 false suggestion per 10 min and no false audio alert. Conformal risk control or Learn-then-Test is applied leave-one-video-out [T137, T138].
   - Suggestions wait for a K2 pause, at most about 15 s [T100, T125]. Alerts never wait.
   - The policy is described with the JITAI components [T127].
5. **Wording.**
   - The 4B LLM only puts the decision into words, from the K1 path (node → REQUIRES / bound) and the K2 notes that raised c_t [T148, T149].
   - A triple check against those inputs gates the output [T150]. If it fails, a fixed template is used.

**Back-of-envelope false alarms** (second pass; independent errors assumed; simulation
`k2/scripts/fusion/fa_sim.py`):
- One call per 4 s is 150 notes per 10 min. If every wrong action note contradicted K1, that is up to 0.12 × 150 = **18 spurious conflicts per 10 min**.
- Accumulation brings this down:

  | Rule | Spurious conflicts per 10 min | Cost |
  |---|---|---|
  | 3 in a row | ≈ 0.26 | at least 8 s delay |
  | 3 of 4 | 0.9 | — |
  | CUSUM (h = 3.5) | 0.64 | about 25 s delay at q1 = 0.6 |

- **If wrong notes persist** (P(wrong | previous wrong) = 0.5), 3-in-a-row still gives about 4.5 per 10 min. Accumulation is only as good as the errors are independent over time, so FU1 measures that first.
- The 5 clean dev videos last about 113 min. Zero false alerts there bounds the rate at only about 0.27 per 10 min (95 %, rule of three).

**Expected benefits in theory:**
- Steps K2 names only partly are recovered by the prior. That is the regime of T92 and T105, where the gains were largest.
- Alerts are explainable, since each cites a K1 edge and the K2 notes behind it.
- Branch-aware tracking means a cook's valid alternative is not flagged.
- Silence is the default, which meets the human-factors bar.

**Risks:**
- False omission alerts when K2 simply missed a step [T91, T101].
- The prior dragging a real deviation back onto the script [T99].
- K1 does not cover 57 % of CaptainCook4D steps.
- Accuracy-style metrics are easy to inflate on rare errors [T28, T104].

## 4. Offline experiments (FU1–FU8; CaptainCook4D dev, existing K2 logs, local models only)

All use the K2 v3 memory logs (`dev38_clean`; `dev34c` for the split observer). Gold steps and
errors come from `k2/data/datasets/captaincook4d/`. Dev only; test once at the end. Each experiment
gets a pre-registered rule in `k2/EXPERIMENTS.md` before it runs.

| # | Question | Arms | Measures |
|---|---|---|---|
| FU1 | K2 as a sensor: how often do aligned notes contradict K1 without a deviation, and do wrong notes persist? | — | q0 / q1 per conflict type; run lengths and lag-1 autocorrelation of wrong action and food lines (from the local judge's verdicts, E31) |
| FU2 | Matching K2 entries to K1 steps | one MiniLM cosine on the whole note / per-channel (symbolic verb + embedded food) / + local LLM tie-break | top-1 step agreement with gold on K1-covered steps, "other" recall, calibration (ECE) |
| FU3 | Does the K1 prior improve step tracking? | channel argmax / + linear chain / + REQUIRES DAG with branches / offline Drop-DTW (upper bound) | step accuracy, Edit, step F1@0.5, onset delay; replicates T92 / T99 on K2 noise |
| FU4 | Detector replay | raw / k-of-n / CUSUM / belief + CUSUM; synthetic deletions and swaps cut into clean logs (T90 style) | false alerts per 10 min on clean videos and error-free stretches; event recall at ±10 / ±30 s (range-based, NAB-style [T153, T154]); time-to-alert; precision vs 0.7 |
| FU5 | H3 offline: is dual tier better than single tier? | K1 only (schedule from K1 order and durations) / K2 only (change detection, no recipe) / K1 + K2 / K1 + oracle K2 (gold steps as notes, as in PREGO [T88]) | FU4 measures on the 68 K1-covered dev errors; missing steps per video; bootstrap CIs over videos. (c) − (a, b) = the H3 effect; (d) − (c) = the cost of perception |
| FU6 | How good must K2 be? | oracle notes degraded stepwise (verb error 0 → 12 → 25 %, food dropout) | FU4 measures vs noise; locates K2 v3 on the curve (cf. T89) |
| FU7 | Waiting for a pause | suggestions from FU4 | share with a K2-steady window within 15 s; added δt |
| FU8 | Warning text | local Gemma 4 E4B (no API) on FU4's alerts | triple-check factual precision vs K1 + K2 [T150, T151]; author labels (correct step / incorrect step / safety-critical, `05` §H3) → `k2/AUTHOR_REVIEW.md` |

**Order:**
1. FU1 (it decides whether accumulation can work at all).
2. FU2.
3. FU3.
4. FU4 and FU5.
5. FU6.
6. FU7 and FU8.

FU1–FU6 use text logs and CPU only. FU2 and FU8 need a local LLM on the GPU, one job at a time.

**FU1 result (2026-11-17, `k2/results/fusion/fu1_noise.md`).** Wrong K1 evidence from K2 persists
30 % (base 6 %): clustered, but accumulation works. On the clean dev videos 3-of-4 gives 0.43
spurious conflicts per 10 min (raw 6.2), CUSUM 0.96. But per-call contradictions are 13 % on error
steps vs 9 % on correct ones, so they cannot find errors themselves; 64 % of calls during K1 steps
say nothing about K1. Consequence: alerts come from the tracker (order against REQUIRES, absence
past a duration), with k-of-n on the evidence that moves the tracker; silence is never absence.

**FU2 result (2026-11-17, `k2/results/fusion/fu2_matching.md`).** Matching each call by channel
(verb family by code, food by stems or embedding) gives K1 labels 41 % precise, one whole-note cosine
15 %; a local LLM tie-break adds 4 points (not adopted); the LLM alone labels more (coverage 33 %) at
36 % precision. No arm reaches 0.7 per call: most wrong labels fall on CaptainCook4D's non-K1 steps,
which use K1's verbs and pans on other foods (oil for onions, cooking tomatoes). Cosine confidence is
uncalibrated (ECE ≈ 0.45).

**FU3 / FU3b result (2026-11-17, `k2/results/fusion/fu3_tracking_*.md`).** Online priors (free HMM,
chain, REQUIRES DAG) are within 2 points of the per-call argmax: the step is only recognisable after
several calls. Smoothing with a fixed lag [T156] (forward–backward [T157] over the next L calls)
recovers most of the offline gain: DAG + 32 s lag over the LLM matcher is right on 43 % of K1-step
calls vs 33 % online argmax (offline 55 %), with steadier steps (1.1 switches / 10 min). This is the
step belief for order and omission alerts (a 32 s delay is acceptable for "you skipped the salt";
burn alerts come from K1 safety bounds, not this path). Chain and DAG tie on CaptainCook4D's two
recipes, which barely branch. Evidence stays the limit; FU4 / FU5 test whether this separates real
deviations from tracker mistakes.

**FU5a check (2026-11-17, `k2/results/fusion/fu5a_k1_deviations.md`).** Of the dev errors on
K1-covered steps, only 1 of 26 order errors breaks a K1 REQUIRES edge and none of the 11 missing
steps does. CaptainCook4D's order errors are relative to its own graph (steps K1 does not know:
chopping, tomatoes), and K1 treats heat-before-crack as justified variation. So "68 K1-covered
errors" overstated what K1 can judge: for order and omission, Fusion cannot be tested against K1
on CaptainCook4D's real errors without a scope decision (question 1, question 4).

**FU4 result (2026-11-17, `k2/results/fusion/fu4_detector.md`).** On 67 synthetic deviations cut
into the 13 K1-clean dev videos (T90-style deletions and swaps), no detector over K2's labels meets
recall ≥ 0.5 within 60 s at ≤ 1 false alert per 10 min with precision ≥ 0.7: raw per-call
violations find 60 % at 2.2 false alerts / 10 min, 3-of-4 finds 42 % at 0.84, precision ≤ 34 %.
With oracle labels the same rules find 99 % at 0.06. The REQUIRES-DAG tracker that is best for
*where am I* (FU3b) never alerts on K2's labels: when most calls are silent, "the parent happened
unseen" is cheaper than "a violation". Tracking and detection need different settings (or a
detector that asks a question when it is unsure: the PrISM-Observer idea of confirming before
alerting [T100]). Perfect perception would make the path work; K2 v3 does not.

**FU6 / FU6b result (2026-11-17, `k2/results/fusion/fu6*_*.md`).** Degrading perfect labels
towards K2's noise shows what binds: a spurious K1 label during non-K1 activity (q) marks a parent
step as done and hides the later deviation, and silence (s) starves the detector. Requiring two
labels before a parent counts as seen helps. The rule is met only at s ≤ 0.25 and q ≤ 0.04 (with
10 % wrong classes); K2 v3 is at s = 0.64, q = 0.072. **Requirement on K2 for recipe-order alerts:
name the step's verb and food on three quarters of the calls during a K1 step, and invent a K1
step on at most 4 % of the others.** As in [T89] (PREGO-style anticipation degrades sharply with
recognition noise), the perception tier, not the reasoning, sets the ceiling.

**FU7 result (2026-11-17, `k2/results/fusion/fu7_pause.md`).** K2's notes cannot tell when the
person is between tasks: a steady memory entry or an idle note ("holding") is inside a gold step
as often as chance, and real breaks between steps come within 15 s of an alert only a third of
the time. So the breakpoint deferral of [T125] is not available from K2; non-urgent suggestions
go on the visual channel at once (a glanceable cue the person can ignore), audio only for K1
safety bounds. A step-boundary detector (the light model, E15) is the candidate breakpoint signal.

**FU8 result (2026-11-17, `k2/results/fusion/fu8_wording.md`).** Two local 4B models word a
"you have not done X yet" suggestion from K1 + K2 facts without inventing kitchen words, numbers
or times, but 40 % of their messages do not ask for the missing step: they push on with the
current step, fold the camera's view into the instruction, or invent doneness ("looks perfectly
cooked"). A word-level check [T150, T151] cannot see that an instruction is wrong, so the template
stays; a gated model is an option after the author's labels.

**Week plan, 2026-11-17 → 18 (author: free rein, Mac only; `k2/EXPERIMENTS.md` FU9–FU10).**

- **FU9 — the step sensor is the light model, not the sentence.** A logistic head on the 1 fps
  encoder features, decoded by the REQUIRES-DAG tracker as a hybrid HMM (scaled-likelihood
  emissions [T157]; precedent [T167], [T168]; no 2023–26 egocentric work found using it on frozen
  features), gets 56 % of K1-step calls right with a 32 s lag (DINOv2-L; EUPE 50 %) against 43 % from
  K2's words (FU3b), with under half the false steps (8 vs 18 %). Order alerts still miss the rule
  (16–34 % recall at 0.04–0.8 false alerts / 10 min): a 48–51 % per-second head is far from the 75 %
  FU6b asks for. Same-recipe training makes this optimistic; FU9b uses a head trained on other recipes.
- **FU9c — the two sensors do not add.** K2's labels as a second emission channel move tracking by
  0–2 points: K2's notes answer *what / which thing*, the head answers *where in the recipe*.
- **FU10a — K1-lite from the dataset's own recipe** (author's question): step list (L1), + ingredients /
  utensils (L2), + task-graph order (L3). Over all 15–23 recipe steps K2's notes name the right one on
  10 / 12 / 16 % of calls (rule +10 not met); the lists halve false steps (41 → 23 %), and on K1's own
  classes the hand-built K1 beats the parsed K1-lite (25 vs 18 %). Only **17 / 76** real dev order
  errors break the dataset's task graph: CaptainCook4D's order errors are departures from the written
  sequence, which precedence edges allow (bears on question 1 and 4 below).

## 5. Open questions for the author

1. **Evaluating Fusion on CaptainCook4D:** restrict to the 43 % of steps K1 covers, or also use CaptainCook4D's own task graphs as a stand-in K1 for the rest? The second is more data but no longer tests K1 itself.
2. **The false-alert budget:** is at most 1 false suggestion per 10 min and no false audio alert acceptable as the target?
3. **K1 duration bounds:** absence alerts need them, but only 2 of K1's 25 nodes have a numeric duration (30 s, 60 s); 12 more have a text deadline ("when butter starts to bubble"). Should durations be added in a K1 version bump, or estimated from CaptainCook4D dev step lengths?
4. **K1's REQUIRES and skipped steps (FU5a):** K1 has no edge from whisking or seasoning to a later step, so skipping either is not a K1 deviation. Should a completeness rule (every step of the chosen branch is required, checked at plating) be part of Fusion, or added to K1 as REQUIRES edges (whisk → pour) in a version bump?

## Change log

- 2026-11-17: created from two literature passes (T88–T155), the K1 coverage check and the dev error counts; FU1–FU8 planned.
- 2026-11-17: FU1 done (accumulation viable; contradictions do not separate errors).
- 2026-11-17: FU2 (per-channel matching, 41 % precision), FU3 (online priors ≈ argmax), FU3b (32 s fixed lag + DAG + LLM matcher: 43 %, adopted); T156–T157 added.
- 2026-11-17: FU5a: 1 / 26 dev order errors and 0 / 11 missing steps are K1 deviations; question 4 added.
- 2026-11-17: FU4: order / omission detection not viable with K2 v3's labels (oracle 99 %); FU6 next.
- 2026-11-17: FU6 / FU6b: K2 requirement located (silence ≤ 0.25, spurious ≤ 0.04 per call).
- 2026-11-17: FU7: K2 pauses no better than chance; suggestions visual and immediate.
- 2026-11-17: deployment write-up in `23-deployment.md`.
- 2026-11-17: FU8: template wording kept (models 60 % right step); author review page.
- 2026-11-18: FU9 / FU9c (soft per-second evidence; head is the step sensor), FU10a (K1-lite of the dataset recipe; 17 / 76 order errors break its task graph); T158–T181.
- 2026-11-18: E39 / FU9b: a verb head trained without the egg recipes keeps most verbs (44 % top-1) but not crack or egg mixing; as FU9's step sensor it falls to 37 % (words 43 %). The light model's step evidence is recipe-specific: K1-lite text can name the steps, not train the pixels.
- 2026-11-18: FU10c: E39's verb head as K1-lite's verb channel lifts step calls (16 → 25 %) but adds false steps (33 → 63 %): a per-second verb is never silent, so it needs a separate 'nothing on the recipe' signal.
- 2026-11-18: E44 / E44b (author's RAG idea): matching the frame to K1's step text in SigLIP 2 space finds the right step 35 % of the time (chance 14 %) without training, too weak to track; example-frame prototypes reach 62 % but need a calibrated 'nothing of the recipe' — a trained head (FU9 on SigLIP 2: 61 % right, 11 % false) does both. K1 should carry example frames per step, indexed offline.
- 2026-11-18: FU10b: giving the local reader the recipe (steps, ingredients, utensils) beside K2's log does not raise understanding (48 → 47 %); asked about skipped or swapped steps, it says yes either way (balanced 45–54 %). Recipe errors are a tracker's job, not a reader's.
- 2026-11-18: E44c (1) (author: "use the encoder of the model we use?"): a head on the observer's own vision features tracks 55 % of step calls right with only 7 % false steps (SigLIP 2: 61 / 11 %); rule missed by 3 points. Costs ≈ 0.7 s of the 4 s cycle at 1 fps.
- 2026-11-18: E44c (2): with Qwen3-VL-Embedding-2B, the author's RAG idea works as a step sensor — K1 steps indexed offline as example frames plus 'nothing of the recipe' frames, nearest by cosine, no trained classifier: 47.8 % of step calls right, 2.5 % false steps (K2 words 43 / 18 %). Pending the author's blind check (e44c_review.html); trained head on it 57.5 % (not better than SigLIP 2).
- 2026-11-18: E42: a probe on the 4B's hidden states flags false actions (AUROC 0.74), but a probe on the note's words alone does as well (0.75) and within one verb nothing is left: the observer does not 'know' when it misread a frame (as E32b). Not adopted.
- 2026-11-18: E44d / FU11: combining retrieval with the trained head gives the best skipped/swapped-step alerts so far (36 % within a minute, 66 % right) but still under the rule; a duration check on the prerequisite's evidence (PrISM / GTG2Vid style) alerts sooner but not more accurately. The per-second step sensor is the limit, as the literature finds with predicted steps (T90).
- 2026-11-18: E41: cropping to the hands (fixed box or OWLv2 detector) does not improve the per-second step sensor (55.5 vs 55.7 % of step calls right); the whole frame's context matters more than hand detail at this resolution. Look-alike confusions remain the limit.
- 2026-11-18: E45: concatenating SigLIP 2, DINOv2 and Qwen3-VL-Embedding features for the step head gives 61 % of step calls right (SigLIP 2 alone 61 %) with fewer false steps (7 vs 11 %). Crops (E41), retrieval (E44d) and extra encoders (E45) all plateau at 55–61 %: the per-second linear head on frozen 1 fps features is at its ceiling on 14 dev videos; the next lever is a sequence model or more training data.
- 2026-11-18: E46: a small causal temporal conv net (MS-TCN-style, ~2 min of past) lifts the per-second step sensor from 53 % to 62 % — the first model change to break the plateau — but the DAG tracker then double-counts its correlated evidence (57.9 vs 60.6 %). On its own, with no tracker, it names 63 % of step calls online with 15 % false steps; worth a fresh pre-registered test (E46b).
- 2026-11-18: E46c: trained on one egg recipe and tested on the other, the temporal model still beats the per-second head (+14 and +4 points), but not by the pre-registered 5 both ways; both heads lose most of their accuracy across recipes. Step sensing here is limited by training data; the TCN is not taken to the final test.
- 2026-11-19: E47: pretraining the temporal step model on 203 recordings of other CaptainCook4D recipes does not transfer to the egg steps (+2.9 / −1.3 points). More kitchen video with shared verb labels is not the missing data; the egg steps need egg examples.
- 2026-11-19: E49: VidParse's manipulation-anchored features (DINOv2 patches pooled in the hand box) are worse than the frame's CLS for the step head (47 vs 56 %). Hand-focused inputs have now failed three ways (E41 crop, E49 anchored, E37 verbs); the frame's scene context carries the step.
- 2026-11-19: E51: VidParse's other half, segment-level evidence (posteriors pooled within visually stable segments), does not help the lag-32 tracker (57.7 vs 60.6 %); a plain 5 s average gives 60.4 %. The fixed-lag tracker already integrates the evidence; pooling only helps the online tracker and the raw argmax.
- 2026-11-19: E52: Erlang (typical-length) step durations in the DAG tracker change one call (60.8 vs 60.6 %). The errors are sustained look-alike stretches, not flickers. With E51, the decoder is closed as a lever; the per-second evidence (limited by 13 training videos) is the bottleneck.
- 2026-11-19: E53: self-training the step head on the test video's own confident seconds lowers the lag-32 tracker (58.4 vs 60.6 %). The tracker is ≥ 0.9 sure on ~95 % of seconds, right or wrong, so the pseudo-labels repeat its mistakes. Adaptation needs a confidence that separates right from wrong, which the tracker does not give.
- 2026-11-19: E54: late fusion of the SigLIP 2 / DINOv2 / Qwen3-VL heads matches E45's joined features (61.0 %, false steps 7.8 %). Head agreement is no better a confidence than the tracker's marginal (AUROC 0.75 vs 0.74). The marginal is overconfident but well ordered: rank by it for a silence policy; do not threshold it at 0.9.
- 2026-11-19: E50 (K2 memory): dropping "ACTION: none." lines is not adopted (`now` −10). Empty notes carry "nothing now" for the reader.
- 2026-11-19: E55: K2's 4B as a verifier at the tracker's least-sure calls lowers step accuracy (56.3 vs 60.6 %). On two frames it answers "something else" for two in three true steps. It cuts false steps by a third, like every fusion so far. A verifier needs motion (a clip), not stills.
- 2026-11-19: **E56 (met):** fused heads were more cautious, not worse. At the reference's false-step rate (γ on `other`, chosen leave one out), late fusion of SigLIP 2 / DINOv2 / Qwen3-VL names the step on 69.9 % of calls vs 57.3 % for SigLIP 2 alone (joined features 65.2 %). Compare trackers on right-call / false-step curves. Blind author page `k2/results/fusion/e56_review.html` before any claim; online not yet measured (E56b).
- 2026-11-19: **E56b (met):** live too. The online late-fused tracker with matched bias gives 54.4 % of step calls right at 8.2 % false steps, vs 47.4 % / 9.0 % for SigLIP 2 (SigLIP 2 + its own bias 45.6 %). Blind page `k2/results/fusion/e56b_review.html`. Open cost question: three encoders per second on the Mac.
- 2026-11-19: **E57 (met):** live, SigLIP 2 + DINOv2 late fusion (326 ms per 1 fps frame) is within a point of all three heads (53.4 vs 54.4 %, 878 ms). Prototype: the pair live, the three heads for lagged / offline. DINOv2 adds more than Qwen3-VL at a sixth of the cost.
- 2026-11-19: E58: re-scored at matched false steps, the TCNs, E51 pooling and single heads stay below the SigLIP 2 + DINOv2 pair. Qwen3-VL-emb is the best single head (62.3 % lagged). The retrieval heads (incl. the author's RAG head) sit at 1–5 % or ~99 % false steps and could not be matched on the grid: E58b.
- 2026-11-19: E58b: swept over a log grid, the retrieval heads (incl. the author's RAG head) lose hits in proportion to false alarms (RAG: 18 % right at 13 % false). Retrieval picks *which* step well (66–70 %) but cannot say *whether* a step is happening. Possible design: classifier fusion for whether, K1 example frames for which.
- 2026-11-19: E59: the author's RAG frames used only for *which* step (whether from the SigLIP 2 + DINOv2 pair) give the best tracker so far: 56.5 % online / 70.1 % lagged at 8.4 / 9.6 % false steps. That is 0.9 below the pre-set bar (+3 over three heads at the same cost), so not adopted; it is a named alternative for the final evaluation.
- 2026-11-19: E60: at the pair's cost, K1's step phrases through SigLIP 2's text tower, used only for *which*, add +1.2 online / +2.9 lagged (not met). They help as much as K1 example frames in the same encoder: K1 as text carries the which-signal.
- 2026-11-19: E61: K2's observer and the live SigLIP 2 + DINOv2 pair on one Mac GPU: observer calls +39 % (2.2 → 3.0 s), encoder p95 1.05 s (rule not met). Both still fit their budgets (call p95 3.7 s < 4 s interval; no encoder frame a second late), so the prototype can run both; the replay was denser than live.
- 2026-11-19: E62: first paced live prototype (`k2/scripts/proto_live.py`): the step tracker gives exactly the offline calls (100 % of 300 s), with the observer alongside. Delays: step ≤ 1.4 s old (p95 1.34 s), observer notes 4–5 s old (p95 4.7 s); pre-set limits (1.0 / 4.0 s) not met.
- 2026-11-19: **E63:** video bootstrap. The three-head fusion's gain over SigLIP 2 survives resampling (online +8.9, 95 % interval +1.6 … +19.4); the cheap pair's does not (−0.4 … +18.8); E59 beats the pair robustly. Claim three-encoder fusion, not the pair; the pair is only the fallback beside the observer.
- 2026-11-19: E64: the robust three-head tracker runs live alone (p95 0.89 s, same calls as offline), but with K2's observer every 4 s each second costs 1.45 s and the backlog grows to 133 s in 5 min. On this Mac: robust tracker or observer notes live, not both (author decision).
- 2026-11-19: E65: if K2's observer runs only once per 25 s (what fits beside the robust tracker), understanding falls 46 → 36 % (bar 38) and *when* ±10 s 19 → 0 %; once per 12 s keeps 44 %. E66 (pre-registered) calls it when the tracker's step changes instead, at the same budget.
- 2026-11-19: E66: at the same 25 s budget, calling K2's observer when the robust tracker's step changes keeps understanding at 38.4 % (bar 38, met narrowly; clock 35.8 %). Timing answers come back only partly (±10 s 6 % vs dense 19 %). E67 checks it live.
- 2026-11-19: E67: robust tracker + observer at step changes, live: no runaway backlog (max 6.5 s) but tracker p95 5.3 s and notes p95 7.2 s, over the limits. E68 drops the tracker to the cheap pair during each observer call.
- 2026-11-19: E68: the robust tracker and K2's observer run together live on the Mac if the tracker drops to the cheap pair while an observer call runs (14 % of seconds). Tracker p95 1.15 s, notes p95 4.4 s, 99.3 % the same calls as offline (16_3, 300 s; met). E69 repeats it on two more videos.
- 2026-11-19: E69: E68's live prototype (robust tracker, pair during observer calls, observer at step changes) holds on 22_2 and 16_40 for 600 s each: tracker p95 ≤ 1.4 s, notes p95 ≤ 4.8 s. The Mac prototype runs both tiers. E70 (pre-registered) writes the tracker's step log into K2's memory.
- 2026-11-19: E70: writing the robust tracker's dated K1 steps into K2's memory raises understanding from 38.4 to 47.5 % at the sparse budget (met; *when* ±10 s 6 → 20 %) and from 45.8 to 56.4 % on the dense memory (reading). This is the first gain from fusing K1 into K2's memory. E71 checks the timing against a shifted control. Blind page `e70_review.html`.
- 2026-11-19: E71: with the step times shifted by half the video, the dense memory falls to 40.6 % (below no steps, 45.8 %; E70 56.4 %). The gain is the tracker's timing, not its words. On the sparse memory it is not decisive (+4.5). E72 re-reads the dense pair.
- 2026-11-19: E72 / E73: the local reader is deterministic (a second read is identical), so the uncertainty is across videos. A paired video bootstrap shows E70's gains are robust (dense +10.6, sparse +9.1, both intervals above 0). The sparse memory with steps matches the dense one. E74 tries the more accurate lag-32 s step log.
- 2026-11-19: E74: a step log from the more accurate lag-32 s tracker does not improve K2's memory (sparse −1.6, dense −2.0, not robust). The gain is dated anchors, not step-name accuracy. E75 (pre-registered) builds the memory from the live prototype's own output.
- 2026-11-19: E75: end to end, K2's memory built from the live prototype's own notes and steps scores 47.3 % vs 50.1 % for the offline simulation (4 short videos; met). Live timing holds on 2 of 4 and misses narrowly on 2. Caveat: step heads trained on the same two recipes. E76 puts the tracker's step into the observer's prompt.
- 2026-11-19: E76: telling the observer the tracker's current step changes most of its notes (440 of 519 differ) but does not improve K2's memory (with the step log 47.9 vs 50.4 %, −2.5 [−7.8, +2.3]; without it +2.6, not robust). K1 goes to K2 best as its own dated track. E77 asks what K2's own tracks add beside that track.
- 2026-11-19: E77: K2's notes and K1's step log are complementary. The step log alone scores 29.1 % (it mostly abstains: 52 % unknown), the notes alone 40.4 %, both 50.4 % (+21.3 over the step log, robust). Dropping the action track costs most (−7.0). Blind page e77_review.html. E78 tries the observer's 4B model as the reader.
- 2026-11-19: E78: the observer's own 4B model can also be the reader. On the objective question types it scores 48.5 % vs the 9B's 51.0 % (−2.5, within the −5 bar), so the prototype needs one language model on the 16 GB Mac. It dates better, orders worse and says yes more often. The 2B is not usable. E79 has the 9B judge every reader's `now` answers.
- 2026-11-20: E79: with the 9B judging every reader's `now` answers, the 4B reader misses the bar narrowly (45.1 vs 50.4 %, −5.3). The 4B rates its own `now` answers 50 %, the 9B rates them 32 %, and the judges agree on 90 of 161. Blind page e79_review.html decides. The prototype keeps the 9B reader for now. E80 turns the 4B's thinking on.
- 2026-11-20: E80: the 4B reader with thinking on runs out of its 16k-token budget before answering on 13 of 14 videos (~13 min per video's questions), so thinking does not fit the prototype; it stays off. E81 asks one question per call, as a live user would.
- 2026-11-20: E81: asked one question at a time, the 9B scores 44.0 % instead of 50.4 % (−6.4, robust). The batched protocol leaks: order and error questions quote steps that happened, with times, so in a batch the reader can answer presence and *when* from the other questions (presence recall 46 → 9 % alone). Every batched score since E29 carries this. E82 tests one call per question type as a cheap leak-free read and re-checks the step-log gain.
- 2026-11-20: E82: reading by question type is not a faithful leak-free stand-in (−3.03 vs one per call; order falls to chance when asked together). Read that way, the step log adds only +1.7 (not robust; *when* still 6 → 13 %). E70's +10 may partly be the batch leak. E83 re-checks it one question per call.
- 2026-11-20: E83: one question per call, the step log adds +2.5 to K2's sparse memory (not robust), not the +10 measured batched. The batched gain was mostly order answered via the leak (+35.7 there, +3.6 alone). What survives is timing: steps dated within 10 s 4.5 → 10.8 % (robust). E70's claim is restated as "the step log helps K2 date steps". E84 re-checks the dense memory.
- 2026-11-20: E84: on the dense memory too, one question per call, the step log adds only +2.1 (not robust), not the +10.6 measured batched. Robust parts: *now* 34.5 → 43.5 % (judged by the 9B) and *when* ±10 s 8.1 → 15.3 % (objective). K2 v3 alone barely leaks (45.8 batched vs 45.0). E70 stands as "the step log helps K2 say what is happening and when". E85 tests the dual-tier read: step log plus K2 notes retrieved per question.
- 2026-11-21: E85: the dual-tier read (step log plus the K2 notes retrieved for each question, ~10 % of the log) scores 46.0 % against 47.2 % on the full log (−1.2, interval −3.6 … +1.3), just short of my −3 bar, and is 2.8× faster. It keeps the step log's timing gain and says "yes" to absent steps less often (presence +6.4), but loses order (−8.9). The full log stays the reference; E86 tests the 4B on the retrieved read for live questions.
- 2026-11-21: E86: the 4B (the observer's own model) as the live question reader on the retrieved read scores 46.1 % on the objective parts against the 9B's 47.0 % (−0.9, interval −4.7 … +2.9), too uncertain for my −3 bar, and takes 4.8 s per question (bar 3 s). It dates steps better and orders them worse, as in E78. E87 retrieves K2's notes by meaning (MiniLM) instead of shared words, to fix E85's order loss.
- 2026-11-21: E87: retrieving K2's notes by meaning (MiniLM) instead of shared words does not fix the retrieved read: 44.5 % against the full log's 47.2 % (−2.6, robust), order still below. Three retrieval reads (E85–E87) fall short; the full log stays K2's reference read, retrieval only a speed option. E88 asks whether the reader holds timing it declines to give.
- 2026-11-21: E88: told never to answer "unknown" to *when* questions, the reader dates steps within 10 s 27.9 % of the time instead of 15.3 % (+12.6, robust). It answers 66 % instead of 36 % and is as accurate on the extra answers (42 %). The timing was in the memory; the reader declined to give it. K2 v3 alone gains as much (8.1 → 21.6 %), so under the instruction the step log's *when* gain shrinks to +6.3 (not robust). Adopted for *when*; blind page `e88_review.html`. E89 replicates on the sparse memory.
- 2026-11-21: E89: E88 replicates on the sparse memory: told never to say "unknown", the reader dates steps within 10 s 21.6 % instead of 10.8 % (+10.8, robust); notes alone 4.5 → 17.1 %. With the instruction the step log adds +4 to +6 points to dating on both memories, not robust on either. E90 (the same for *now*) withdrawn: only 4 % of *now* answers are "unknown". E91 asks whether presence and error, at chance as yes/no, carry signal as a 0–100 likelihood.
- 2026-11-21: E91: asked for a 0–100 likelihood instead of yes/no, the reader still cannot tell steps that happened from decoy steps of other egg recipes (AUROC 0.49). Presence is a ceiling of K2's memory, not of the reader: its notes ("cutting", "stirring, the pan") do not name recipe steps. Error questions show a weak signal (0.59), no robust gain. E92 re-reads the live prototype's memory (E75) with the leak-free protocol.
- 2026-11-21: E92: with the leak-free read (one question per call, "never unknown" for *when*), the live prototype's own memory scores 44.9 % against the simulation's 46.5 % on E75's four videos (−1.6; rule −8; met). The offline numbers describe what the prototype gives. *When* is the part live loses (15.6 vs 28.1 % within 10 s, but only 4 of 32 questions; equal within 30 s). E93 runs the live prototype on all 14 dev videos.
- 2026-11-21: E93: on all 14 dev videos (both recipes, up to 41 min), the live prototype's own memory scores 42.3 % against the simulation's 44.3 % (−1.9, interval −3.9 … −0.1; bar −8; met robustly). Live timing met E68's rule on all ten new videos. The small loss is in *now* (judged) and *when*, not from stale notes (live notes are more frequent and fresher). E94 tests whether the frame the live observer sees (newest vs settled) is the cause.
- 2026-11-22: E96 (author's reading list): V-JEPA 2.1 as a step head is 14 points below SigLIP 2 online (33.4 vs 47.4 % of K1-step calls), with twice the false steps; C-RADIOv4 is level with DINOv2 (46.4 %) but at 762 ms per frame too slow to join the live tracker on the Mac.
- 2026-11-22: E98 / E99: *when* is reader-bound by E98's rule, but answering it from the step log by rule (no reader) is worse (−6.3). The 7 step phases are coarser than the questions' sub-steps ("Peel 2 garlic cloves"). *When* and presence (E91) share this limit: the step vocabulary.
- 2026-11-22: E100 stage A: a step log of the recipe's own sub-steps (a head per recipe on SigLIP 2, leave one video out) dates the asked steps within 10 s 32.4 % of the time against the reader's 21.6 % (+10.8, interval +2.7 … +18.9; objective). The vocabulary was the limit. Blind page e100_review; stage B puts the log into K2's memory.
- 2026-11-22: E100b: the sub-step log from the three fused encoders (the live prototype's own heads) dates steps within 10 s 37.8 % of the time (+16.2 over the reader, interval +8.2 … +24.1). Blind page e100b_review.
- 2026-11-22: E94: replaying the live observer on the settle gate's frame instead of the newest raw frame changes 576 of 648 notes but not the memory's score (*now* +3.1, interval −4.0 … +10.1, model-judged; understanding +0.3). Live's gap to the simulation is not the frame; the observer's running context is left. The replay reproduces live word for word (control 0.0).
- 2026-11-22: E95: telling the reader to answer *now* from the lines at or before the asked time does not help on the simulation's memory (−3.1, interval −13.3 … +6.6, model-judged): not met. On the live memory it does (+8.4, +2.2 … +14.9), which is re-tested in E95b before any claim.
- 2026-11-22: E97: the live observer on the sharpest frame of the last 4 s (variance of the Laplacian) does not robustly raise *now* (+5.6, interval −0.6 … +11.5, model-judged) or understanding (+0.2): not met. With E94, the frame is ruled out as the cause of live's gap.
- 2026-11-22: E100 stage B: with the recipe's own sub-steps in place of the 7 phases in the step log, K2's memory scores +9.7 points on the objective parts (95 % interval +7.1 … +12.4): *when* within 10 s 34.2 vs 21.6 %, order 80.4 vs 67.0 %; adopted for the simulation's memory. Blind page e100s_review. E100c tests it in the live prototype.
- 2026-11-22: E101: giving the live observer the dense run's item registry (its running context) does not robustly change the memory (*now* +6.8, interval −2.1 … +15.1, model-judged; understanding −0.2): not met. Live's small gap to the simulation has no single cause among the frame and the context; marked bound.
- 2026-11-22: E95b: the *now* instruction's +8.4 on the live memory does not replicate on another live-schedule memory (+0.3, interval −11.4 … +11.4, model-judged): not met; the instruction line is closed.
- 2026-11-22: E100c: in the live prototype's own memory, the fine step log from its three heads (no future frames) scores +7.5 points on the objective parts (95 % interval +2.4 … +12.5); understanding 54.6 vs 42.3 %, above the simulation's 44.3 %. Adopted; blind page e100c_review.
- 2026-11-22: E102: answering *now* by rule from that log (the sub-step at the asked time) scores 62.4 % against the reader's 31.4 % (+31.1, +22.3 … +40.7, model-judged; exact sub-step 57.8 %, objective). Adopted pending E102b (another judge); blind page e102_review.
- 2026-11-22: E103: the fine log's gain holds for the 4B reader (objective without presence +7.3, +2.6 … +12.2; 9B +9.7); the 4B is 6 points below the 9B on the fine memory. E105 tests the same on the live memories.
- 2026-11-22: E102b: under the 4B judge *now* by rule still beats the reader (66.8 vs 43.5 %, +23.3, +13.5 … +33.6; model-judged). E104: a zero-shot fine log (frames ↔ step texts, no training) names the sub-step for 31.3 % of seconds and 37.3 % of *now* times but does not date steps (+1.8, −3.7 … +7.1; not met); P5 stays bound.
- 2026-11-22: E106: K2 v4 candidate = live memory with the fine log, *now* and *when* by rule, the reader for the rest: understanding 61.4 % (+6.8, +5.1 … +8.5 over the reader on the same memory, mostly *now*, model-judged; objective without presence +0.9, not robust); +19.1 over K2 v3 live (objective without presence +8.4, robust). Prototype pending the author's blind checks.
- 2026-11-23: E105: on the live memories the 4B reader gains as much from the fine log as the 9B (+7.8, +3.0 … +12.5) and equals it (−0.0, −3.8 … +3.6, objective). E107: shown 6 frames of the annotated window, the 4B VLM tells a video's annotated error from another video's (balanced 67.0 %, +17.0 over chance, +11.3 … +23.9; every memory is at 50 %); pending E107b (text only) and E108 (the live log's window). Blind page e107_review.
- 2026-11-23: E107b: with no frames the 4B scores 51.1 % on the error questions, so E107's 67.0 % comes from the frames (+16.0, +11.9 … +20.4). E108: over the live fine log's segment of the step (no annotated window) the 4B scores 57.4 % against the reader's 50.0 % (+7.4, +2.8 … +12.0; objective); a candidate error check for K2 v4. Blind page e108_review. E109 tries the 9B.
- 2026-11-23: E110: K2 v4 with E108's error look: understanding 62.9 % (+1.5, +0.6 … +2.4 over v4; objective without presence +2.5, +0.9 … +4.0); +20.6 over K2 v3 live (objective without presence +10.9, +5.5 … +16.0). K2 v4 candidate: *now* / *when* by rule, *error* by looking, order / presence by the reader.
- 2026-11-23: E109: the 9B as the error-looking VLM scored 42.6 % (−14.9 below the 4B), but 30 of its 66 replies were cut by the 16-token cap before a yes / no; E109b repeats it with 64 tokens.
- 2026-11-23: E111: 12 frames do not beat 6 for the error look (55.3 vs 57.4 %). E109b: with 64 tokens the 9B still describes frames instead of answering (42.6 %); the 4B stays the error looker. E112: *now* by looking (the 4B picks from the recipe's sub-step list) is exact 12.4 % against the log's 57.8 %; the log stays. All objective, all not met.
- 2026-11-23: E113: 3 reference frames of the step done correctly raise the error look to 63.8 % (+6.4 over E108, −1.6 … +16.4; not met, interval includes 0).
- 2026-11-23: E116: K2 v4 on one model (the 4B observes, looks and reads): understanding 62.7 % against 62.9 % with the 9B reader (−0.2, −2.1 … +1.6; non-inferiority margin −3 met). The prototype can hold one 4B model.
- 2026-11-23: E114: a 4B look choosing among the log's segments of the step raises *when* to 33.3 % (+5.4 over the first segment, +0.0 … +10.9; not met, the interval touches 0).
- 2026-11-23: E115: on the 16 GB Mac an error look takes 2.5 s and a *when* look 1.4 s (median; 3.8 GB peak with the 4B). E117: a second reference video gives the same +6.4 for the error look (−2.8 … +16.7); not adopted.
- 2026-11-23: E118: asked only whether a finished step went wrong, the 4B is at chance (48.5 %, precision 14.5 %). E119: under a paraphrase the live error look falls to 47.9 % (−9.6 against E108); its gain was the wording, so it is suspended from K2 v4 (candidate back to E106, 61.4 %) pending E121; E120 checks E107 the same way; E122 checks the reader's wording.
- 2026-11-23: E120: the look at the annotated window keeps its score under the paraphrase (67.0 %, +17.0): the errors are visible. E121: a third wording gives the live look 56.4 % (+6.4, +1.3 … +12.0); two of three wordings pass, so the error look stays in K2 v4 (62.9 %), with one wording (E119) as a caveat. E122 / E123 check the reader's wording.
- 2026-11-23: E122: with its instructions reworded, the 4B reader leaves K2 v4 at 61.6 % (−1.1, −2.3 … +0.0 against the original; within the ±3 rule), the loss mostly in *order*. E123 repeats it with the 9B; E124 rewords the *now* judge.
- 2026-11-23: E123: the 9B reader reworded leaves K2 v4 within ±3 (+1.6). E124: under a reworded judge, *now* by rule still beats the reader by +32.9. E125: the live log's first segments start late; a 4B look backwards from the first segment's start moves 47 of 78 onsets and raises *when* from 27.9 to 34.2 % within 10 s (+6.3, +2.8 … +9.8); E126 (second wording) +5.4. E128: K2 v4 with it scores 64.1 % (+1.3 over 62.9 %). E127: a third wording gives +6.3, so all three pass. E129 (the error look over the moved window) follows.
- 2026-11-23: E129 / E131: the error look over the window moved back by the onset look gains nothing (−2.1; +1.1 under E121's wording). E130: on the offline (centred) log the onset look still gains +3.6, so the live log's lag is not the whole reason the look helps. E132 (reach 24 s) and E133 (a scan for the steps the log lacks) follow.
- 2026-11-23: E132: reaching back 24 s instead of 12 makes the onset look overshoot (−3.6). E133: for the 33 *when* questions the live log never shows, a 4B scan of the video (3 s windows every 15 s, the yes nearest the reader's guess) gets 5 within 10 s against the reader's 1 (+3.6 points of all 111); E136: K2 v4 with it 64.9 %. Not adopted yet: E134 / E135 test other wordings, and the scan costs ~80 s of looks per question.
- 2026-11-23: E134: the scan under a second wording gets 4 of 33 (+2.7, interval reaching 0); E135 decides. E137: *order* by rule from the fine log is no better than the reader (−1.8). E138: the majority of the error look's three wordings scores 59.6 % (+9.6 over the reader), wording-safe; E139: in K2 v4 it adds only +0.4 (interval includes 0), so E108's single look stays.
- 2026-11-23: E135: the scan's third wording also falls short (+2.7, interval reaching 0); one of three passes, so the scan is out and K2 v4 stays at 64.1 %. E140: spreading the error look's frames over all the step's segments does not help (−1.1). FU12 (Fusion): FU4's omission detector on K2 v4's live fine log with the dataset's task graph now finds 93 % of deleted steps (FU4: 42 %), but raises 2.90 false alerts per 10 min (precision 15 %); the limit has moved from recall to false alerts. E141: checking *now* by rule with a 4B look and swapping in the reader where it says no lowers *now* (59.6 vs 62.4 %, judged).
- 2026-11-23: E142: the *now* check's second wording is worse still (−11.5). E143 (prototype): a live reader that feeds each 30 s of new log lines to the 4B on top of its cache keeps up easily (appends ≤ 0.96 s, answers 2.9 s median, 3.8 GB on the three longest dev videos), but on those 54 questions it scores 74.1 % against the batch read's 85.2 %. E144 / E145: part of the gap is the decoding loop itself (79.6 % even on the batch prompt's own tokens) and part the end-time line order; each step is 3–6 answers, within noise. E146 runs it on all 14 videos.
- 2026-11-23: E146: on all 14 dev videos the live reader loses 4.8 points against the batch read (78.2 vs 82.9 %, −7.9 … −1.6), a real loss; latency holds (appends ≤ 1.02 s, answers 2.4 s, 4.0 GB). The joins are not the cause (line-by-line tokens equal the batch prompt's); E147 decodes with mlx-vlm's own generate from the live cache, E148 measures the end-time order's cost.
- 2026-11-23: E147 / E148 not met (−4.4 [−7.5, −1.6] with mlx-vlm's decoding; −4.8 [−8.3, −1.2] in start order, so the order is not the cost). Raw replies: 18 of 252 live replies were cut at the live reader's 120-token limit and could not be parsed (the batch read allows 8,000; it got 12–13 of them right, ≈ 5 points, the whole gap). E149 reruns E147 with 8,000 tokens; E150 reads *now* by rule 4 s after the asked time (the trailing average's delay).
- 2026-11-23: E149: with the batch read's 8,000-token reply limit the live reader is level with the batch read, 82.5 vs 82.9 % (−0.4, −3.2 … +2.4), narrowly not met by the ±3 rule but no worse; 4 of 252 replies run away (55–236 s), so a prototype needs a stop. E150 not met: *now* by rule read 4 s late, +4.3 (+0.0 … +9.0, judged). FU13 (omission alerts checked by a 4B look back at the video, on real omissions) running, FU13b (second wording) chained.
- 2026-11-23: FU13 not met: a 4B look back at the video for the step an omission alert names removes 32 of 33 false alerts (1.43 → 0.04 / 10 min, precision 49 → 95 %, on the unedited dev videos), but also 11 of 32 true ones (66 % kept, rule 80 %). FU13b (second wording) running; FU14 (two yes windows to drop an alert) chained.
- 2026-11-23: FU13b (second wording) and FU14 (two yes windows to drop an alert) not met: 24 and 25 of 32 true alerts kept (75 / 78 %; 80 % needed) at 0.17 false alerts / 10 min (precision 86 %). The true alerts dropped are steps done later, dropped by a yes on similar-looking work, often in the window just before the alert; FU15 / FU15b skip the 12 s before it (FU15 exploratory: chosen after reading FU14's drops), FU13c / FU15c add a third wording.
- 2026-11-23: The omission look is not adopted: FU15 / FU15b (skip the 12 s before the alert), FU13c / FU15c (third wording) keep 66–78 % of true alerts, none ≥ 80 %; over all eight arms false alerts fall to 0.04–0.17 / 10 min (precision 86–96 %). E151 (CPU): reading `choice` from the live reader's cut 120-token replies gives 83.7 vs 82.9 % (+0.8, −1.2 … +3.2), narrowly outside the ±3 rule on the gain side: I propose a short reply limit plus this parse for the live reader (not adopted by the rule; the author's call).
- 2026-11-24: E152 not met: *when* from the step's longest segment (with the onset look) 38.7 vs 34.2 % (+4.5, −0.9 … +9.9). E153 (the error look over the longest segment) running.
- 2026-11-24: E153 not met: the error look over the step's longest segment, 60.6 vs 57.4 % balanced (+3.2, −1.6 … +10.0). E154 running: for the 33 *when* questions the log lacks, the step text's 5 best-matching 3 s windows by Qwen3-VL-Embedding, then the 4B looks at those only (retrieve, then look: ≈ 5 s per question instead of E133's ~80 s).
- 2026-11-24: E154 met on two of three wordings: for the 33 *when* questions the live log lacks, retrieving the step text's 5 best-matching 3 s windows by Qwen3-VL-Embedding and letting the 4B look only at those gives 5 / 33 within 10 s vs the reader's 1 (+3.6 of 111, +0.9 … +6.3; E154c the same, E154b +2.7 with the interval reaching 0), at ≈ 10 s per question (E133's full scan: ~80 s, one wording of three). E155: K2 v4 with it 64.9 % (+0.7, +0.2 … +1.4), the K2 v4 candidate. Retrieve, then look: the dual tier at work. Blind page e154_review.html.
- 2026-11-24: E156 not met: the error look on a retrieved window where the log lacks the step, +5.3 (−0.8 … +11.8), other wordings −1.1 and +3.2. E157 (*when* from the segment best matching the step text) withdrawn before running: alone it dates 23.4 % (first segment 27.9 %). E158 running: *order* questions naming a step the log lacks (60 of 112), the step dated by retrieve-then-look.
- 2026-11-24: E158 met on two of three wordings: *order* questions naming a step the live log lacks, with the step dated by retrieve-then-look, raise *order* to 87.5 % from 79.5 % (+8.0, +0.9 … +17.0; E158c +7.1, E158b +6.2 with the interval reaching 0). E159: K2 v4 with it 66.5 % (+1.6 over E155, +0.2 … +3.4), the K2 v4 candidate (K2 v3 live 42.3 %). Blind page e158_review.html. E160 (SigLIP 2 as the retriever, for *when* and *order*) running.
- 2026-11-24: E160 not met (one of two): with SigLIP 2 as the retriever, *order* holds and rises (89.3 vs 79.5 %, +9.8, +2.7 … +18.8) but *when* does not (3 / 33, +1.8, −1.8 … +5.4). The *order* gain survives a change of retriever; the *when* gain depends on Qwen3-VL-Embedding. E161 (union of both retrievers' windows): wording 1 gives exactly E154 / E158's numbers; wordings 2, 3 running.
- 2026-11-24: E161 (union of both retrievers' windows) met for both parts; *order* passes all three wordings, K2 v4's numbers unchanged. E162 (CPU): dating logged steps by their longest segment and answering the both-logged *order* questions by that order too gives 93.8 % (+6.2 over E158, +1.8 … +11.6; the first segments' order, E137, lost 1.8). E163: K2 v4 67.7 % (+2.9 over E155, +0.9 … +5.4), the K2 v4 candidate. Blind page e162_review.html.
- 2026-11-24: E164 met on all three wordings: *presence* for the recipe's own steps the live log lacks (20 of 140), answered yes if any of the step's 5 retrieved windows gets a yes from the 4B: 95.7 vs 87.1 % (+8.6, +3.6 … +15.0). But 17 of the 20 are gold yes: yes for all 20 without looking gives +7.1, so the gain is mostly the recipe prior, and 3 gold-no questions cannot show the looks discriminate. E165: K2 v4 69.4 % (+1.7 over E163; yes-for-all 69.1 %). Blind page e164_review.html.
- 2026-11-24: E166 not met: the error look on the 12 s after the step (its effects, after AEM) gives −1.1, −10.6, −2.1 against E108. Related work: T210 (Loginova, Trento thesis: structure first, an HMM, over end-to-end VLMs for procedural verification), in line with E162 / E164: the log's structure and the recipe carry more than the VLM's look.
- 2026-11-24: E167 not met: *now* with a time between segments answered by the next segment (if it starts within 12 s), 64.0 vs 62.4 % (9B-judged, +1.6, −2.6 … +6.0); exact sub-step 60.9 vs 57.8 % (objective).
- 2026-11-24: E168 not met: on the 18 recipe steps CaptainCook4D annotates as missing, the retrieved looks still say yes for 56–72 % (done steps 88–100 %): balanced 63.9 / 66.3 / 69.4 %, none ≥ 70 % with the interval above 50 %. The looks cannot tell done from missing well enough; presence for the recipe's own steps the log lacks should use the recipe prior (K2 v4 69.1 %), not the looks (69.4 %).
- 2026-11-24: E169 not met: E162b's longest-segment order (both-logged questions) gives +5.4 (+1.8 … +9.8) on the live three-head log but only +2.7 and +1.8 (intervals include 0) on SigLIP-2-only logs; the centred three-head log is the causal one shifted by 4 s, so it is no independent test. The order gain depends on the log's quality.
- 2026-11-24: E170 not met: checking each of the step's live-log segments with a 4B look (first yes) before E125's onset look moves 18–22 starts but changes *when* within 10 s by −0.9, +2.7, +2.7 (intervals include 0) under the three wordings. K2 v4 unchanged.
- 2026-11-24: E171 not met: where E170's look rejects the first segment, dating the step by E154's retrieve-then-look instead gives −1.8, −2.7, −0.9 under the three wordings (a retrieved yes nearly always exists and is no better placed). K2 v4 unchanged.
- 2026-11-24: E172 not met: scoring the error look by the 4B's first-token P(yes) with a held-out threshold (after T211) gives +1.1, +0.0, +6.4 (+0.0 … +12.7) over the replies read by their first word. By-product: E119's 47.9 % was mostly reply format (21 of 66 cut before answering; first word 61.7 %), so the error look is less wording-sensitive than recorded.
- 2026-11-24: E173 not met (1 of 3): scoring E168's done-vs-missing looks by first-token P(yes) with a held-out threshold gives 69.0, 80.2 (met) and 51.8 % balanced; P(yes) ranks done above missing (AUROC 0.71–0.80) but the threshold does not carry across videos under every wording. Presence stays with the recipe prior.
- 2026-11-24: The author's onset labels (44 clips, AUTHOR_REVIEW.md §10; `results/understanding/onset_author_check.md`): on the unfiltered 26, the annotation is early (median −9 s, 22 of 26 > 3 s early) and K2 v4's first segment of the step is far earlier (median −40 s; the log names the step long before it happens), though a log segment lies within 10 s of the onset in 13 of 20 logged steps (first segment: 6). E125's look moves starts toward the preparation, so its gain against the annotation is not a gain against the onset. One annotator; counts only.
- 2026-11-25: E174 (CPU, against the author's onsets, exploratory): the *when* decisions chosen on annotated starts (K2 v4 by rule, never-unknown, E125) are not supported against onsets (Part B within 10 s: K2 v3 recipe-free 9, fine log 8, K2 v4 7, E125 7 of 26; sign-flip p ≥ 0.5); the gate's lift at ±2 s (+11 points) is within noise; the recipe-free ACTION log has the step's verb within 5 s of 17 of 33 onsets (random 9 %), but choosing which entry starts the step is the hard part (E175: a plain matching rule on the log dates 6 of 26, the reader 9). Author direction: K2 recipe-free, the fine log is Fusion; evaluation protocol in the author's Obsidian `Thesis/K2 Evaluation`.
- 2026-11-25: FU16 met 2 of 3 (adopted): scoring the omission-alert look by first-token P(yes) with a held-out threshold keeps 26 / 22 / 26 of 32 true alerts (81 / 69 / 81 %) at 0.22 / 0.26 / 0.13 false alerts per 10 min (raw 1.43; precision 84 / 79 / 90 %). Alert truth uses annotated starts (early); blind page `results/fusion/fu16_review.html`.
- 2026-11-25: E176: against the author's 78 E102 answers the *now* judges agree 79 % (9B, κ 0.59), 62 % (4B, κ 0.30), 76 % (Gemma 4 E4B, another family, κ 0.51); not met, the 9B stays. The fine log beats the reader under all three (+23 to +37 points), so E102's gain is not the judge's family. All judges are lenient against the author.
- 2026-11-25: E177: the note-truth judges agree weakly with the author's 56 labels (weighted κ 9B 0.22, Gemma 4 E4B 0.29, the old API judge 0.26); they split wrong from the rest (86–95 %) but not correct from partly. Not met; note truth ranks variants only coarsely, a recipe-free K2 score needs author labels.
- 2026-11-25: E178: the first recipe-free live K2 memory (observer every 4 s on the latest frame, no step track) matches the recipe-free simulation in content (an entry of the step's verb within 5 s of 15 vs 17 of 33 onsets; understanding 44.2 vs 45.0 %). Met. But the Mac falls behind the wall clock (median lag 69–450 s per video, up to 15 min), so it is live in content, not in time; latency is the next thing to measure (5090, or a slower observer clock).
- 2026-11-25: E179: K2 alone (the observer every 4 s, no tracker or encoders) keeps up with the wall clock on the Mac: every note is written within 3.8 s (p95) on all 14 videos, vs minutes behind in E178. Its log has the step's verb within 5 s of 12 of 33 onsets (E178 15, simulation 17), and all 12 were written within 10 s of the onset (E178: 0). Met. The recipe tracker's encoders are what cannot share the Mac's GPU in real time.
- 2026-11-26: E180: the 9B reading K2-alone's real-time log (E179) scores 43.7 % understanding (E178's lagging log 44.2 %, simulation 45.0 %) and dates 8 of 26 onsets within 10 s (E178 9). Met: E179 + E180 are the recipe-free live K2 reference — real-time on the Mac, about as good as the offline simulation.
- 2026-11-26: E181: repeating E179 exactly gives 14 instead of 12 of 33 onsets at 5 s, and 8 onsets are hit in only one of the two runs. Met: the 3-onset gap between K2 alone and E178 is run-to-run noise. Live L1 must be averaged over ≥ 2 runs.
- 2026-11-27: E182: on the final K2 v3 setup the Qwen3.5 2B observer understands as well as the 4B (44.8 vs 45.0 %, −0.3, −2.3 … +1.6, model-judged) at half the time per look (1.30 vs 2.54 s). Met: the 2B becomes K2's observer, pending E185 (a) on HD-EPIC; *order* dropped most (70.5 vs 75.9 %, not tested).
- 2026-11-28: E185 on HD-EPIC (39 dev videos, about 9,900 timed actions, objective): the 4B stays K2's observer (2B − 4B F1 at 3 s −0.029, −0.040 … −0.019; E182's provisional switch reversed) and the 4 s clock stays (gate −0.018, −0.029 … −0.006, with a fifth fewer looks; every 2 s is worse still). Action start to entry written, median: 4B +2.4 s, 2B +1.4 s. E187 (smaller images) running.
- 2026-11-28: E187: smaller images save little (320 × 320: 14 %, 224 × 224: 19 % of a look; 25 % was needed) while quality holds at 320 (F1 at 3 s 0.143 vs 0.148); 448 stays. Most of a look is not the image; E188 measures the parts.
- 2026-11-28: E188: reading the prompt is 77 % of a look (511 tokens, 1.44 of 1.88 s) and writing the answer 18 %; about half of what is read is the fixed instructions. E189 (running) puts them first and reuses their model state across looks.
- 2026-11-28: E189: reusing the fixed instructions across looks makes a look 28 % faster (1.66 vs 2.32 s), but the score falls from 0.145 to 0.131 (−0.012, −0.033 … +0.010): not met, K2 v3's prompt stays. E190 (running) restates the answer format after the image, on all 39 videos.
- 2026-11-28: E190: with the answer format restated after the image, the reused instructions keep quality on all 39 videos (F1 at 3 s 0.139 both; +0.005, −0.007 … +0.017) but a look is only 22 % faster (1.82 vs 2.34 s; 25 % was needed): not met, K2 v3's prompt stays.
- 2026-11-29: E191 (the author: the gate must have high recall): looking at the schedule alone, the gate looks inside 57 % of HD-EPIC's 2 to 5 s actions, the 4 s clock 73 %, and evenly spaced looks with the gate's budget 60 %; recipe steps about 92 % for all, but the gate sees them later (52 vs 71 % within 3 s). The gate does not find the moments; the clock stays. Even the clock never looks at a quarter of 2 to 5 s actions: faster looks are what raise K2's ceiling.
- 2026-11-30: E192 / E193 (when to look, the author's order: moment rules first, then spreading). Alone, no rule (9 rules × 3 forms on P03) beats evenly spaced looks for coverage: change-driven rules look in bursts. Motion stop finds action starts (+6 points seen early on P04). With spreading (time pressure × novelty, no clock), starts +3.2 points over even spacing on P04 with coverage held, but the step check missed by a hair (−0.058 vs −0.05). The 4 s clock stays; new signals next (E194).
- 2026-11-30: E194 / E195: hand-oriented signals and small nudges of the grid do not beat even spacing; stop signals keep finding starts but cost coverage. E196: the 3 s minimum event was absorbing every one-look event at 2 s spacing; without it, looking every 2 s beats the clock end to end (F1 0.183 vs 0.146, +0.043, +0.033 … +0.054). More looks do help: speed is recall. E197 (running) tests it at a live-feasible speed.
- 2026-11-30: E197: a look every 2 s with E190's reused-instructions prompt and no minimum event beats K2 v3 end to end on all 39 dev videos (F1 at 3 s 0.172 vs 0.139, +0.039, +0.026 … +0.052) at 1.83 s per look; every other look of the same run only ties K2 v3, so the gain is the rate. 27 % of looks take over 2 s, so the live form is looking whenever the observer is free (E199, running). E198: skipping dense looks whose view barely changed beats dropping looks evenly (+0.010 at half the looks) but loses step coverage (71 vs 90 %); a longest gap comes next. Proposal to the author: looks whenever free, E190's prompt, minimum event in looks.
- 2026-11-30: E199: looking whenever the observer is free works live (F1 0.174 vs K2 v3 0.139; the frame checks beside it cost 2 ms per frame). E200: skipping unchanged looks with a 4 s longest gap saves 30 % of looks without losing coverage. E201: the observer is K2's bottleneck: it loses 75 % of the actions, chiefly take and put (78 % of HD-EPIC's actions), which one frame cannot show. E202: deriving take / put from the thing in the hands looked like a huge gain (F1 0.507) but is chance, because take / put are so frequent; rules now use F1 above chance. E203 (two frames per look, so motion is visible) running.
- 2026-12-01: E203: two frames a second apart per look (same image cost) give +0.009 above chance (−0.001 … +0.018): not met; the observer still calls takes and puts "holding". E204 (the three motion verbs defined by what changes between the views) running.
- 2026-12-01: E204: defining taking, putting and holding by what changes between the two views (one sentence) lifts F1 above chance at 3 s by +0.032 over two frames alone (+0.024 … +0.041), raw F1 0.268 against 0.172 with one frame, at 1.81 s per look: met. E205 (two rewordings; adoption needs 2 of 3) running.
- 2026-12-02: E205: both rewordings of the motion-verb definitions also beat two frames alone above chance (+0.042 and +0.028; E204 +0.031): 3 of 3 wordings, proposed to the author. E206 (one frame with the definitions: is the second frame needed?) running.
- 2026-12-03: E206: with one frame the definitions help only a little (+0.014 above chance); two frames with them beat one frame with them by +0.027 (+0.012 … +0.042). Both parts are needed and help each other. E207 (the proposed look live) running.
- 2026-12-03: E207: the proposed look (two frames + motion-verb definitions) works live: above chance at 3 s 0.135 against 0.092 for one frame live and 0.067 for K2 v3; raw F1 0.278; 1.81 s per look. The observer still loses 60 % of actions (puts mostly called holding or taking). E208 (a Hands line per view before the verb) running.
- 2026-12-04: E208 (a Hands line per view) aborted: the extra line makes a look 2.20 s, over the 2.0 s limit. Author asks for less computing with the same results: E209 (the 2B in the newest form, live, with GPU share) running; research on lighter inference started.
- 2026-12-04: E209: the 2B in the newest form looks in 0.91 s but scores lower above chance whenever free (0.105 vs 0.134) and at the same GPU share (0.084 vs 0.105): the 4B stays. Research pass on less computing (results/understanding/e210_compute_research.md). E210 (the two frames as one 2-frame clip, half the image tokens) running.
- 2026-12-04: E210: the two frames as one 2-frame clip are 17 % faster but lose most of the gain (above chance 0.083 vs 0.132, below one frame): the two images stay. E211: in the proposed look, reading is 51 % of the time, writing the answer 37 %, the vision encoder 12 %. E212 (lossless speculative decoding with the 4B's own MTP head) next.
- 2026-12-04: E212: speculative decoding with the 4B's own MTP head is not lossless with 4-bit weights (80.9 % identical answers) and saves only 5 %: plain decoding stays. E213 (the 2B first, the 4B on its least sure 30 % of looks) running.
- 2026-12-05: E213: the 2B first with the 4B on its least sure 30 % of looks uses 84 % of the compute and scores −0.015 above chance (lower end −0.030): not met. The 2B's confidence does find the looks that need the 4B (+0.012 over a random 30 %). Of the four ways to save computing tried (2B, clip, drafting ahead, cascade) none keeps the result; the cheapest good option is the 4B looking less often.
- 2026-12-05: E214: the skip rule on the proposed look keeps the full score with 70 % of the looks (re-scored), but beats evenly dropping only at 1 s. E215 (the skip rule live, GPU share measured) running.
- 2026-12-05: E215: live, the skip rule uses 62 % of the GPU and scores 0.115 above chance against 0.135 looking whenever free (−0.020, −0.035 … −0.005): narrowly not met. It is the lighter setting (+0.048 over K2 v3), not a free saving. Next: the observer-bottleneck programme (look back, yes / no take / put, hand zoom, other observers, closing audit).
- 2026-12-05: E218: a learned gate (trained on the observer's own verb changes) does no better than the hand skip rule (−0.002 at the same 70 % of looks): the hand rule stays. E219: E208's Hands line (what each hand holds, before / after) scored on its 14 videos: its take / put events lower F1 above chance (−0.028): no fix for take / put. Smoke tests passed; E217, E221, E220, E216 queued after the other sessions' GPU jobs.
- 2026-11-27: E186: an e-means running average of each thing's appearance does no better than the plain mean (AUROC 0.86 vs 0.87). Not met; things are seen too few times for a running average to help.
- 2026-11-27: E184: storing an image embedding with each thing would catch wrong links: against the author's 89 labelled sightings, appearance similarity separates right from wrong links (AUROC 0.87 with the hand-object crop, 0.91 with SigLIP 2); with the storage rule it blocks 9 instead of 7 of 11 wrong links, at the cost of 4 more right links blocked (70 of 78 kept). Met; next: in the registry, and on object-movement labels. E182 (2B / 8B on the final setup) running; E183 (2B live) queued.
- 2026-11-23 (research): E125's design, a step log first and then a look that moves the step's start, matches the two stages of online action-start detection: ODAS [T182] treats the start as its own target because per-frame online labels find it late, and StartNet [T183] localises the start from the per-frame scores in a second stage. Both train the start detector; mine is a zero-shot yes / no look by the 4B, so their numbers (THUMOS'14, ActivityNet) are not comparable. Neither tests a vision-language model as the start localiser.

## 6. Weekend block, 2026-12-05 (Fusion session)

### State of Fusion at the start

**What works (CaptainCook4D egg recipes, dev):**
- *Where am I in the recipe:* a step tracker over three frozen encoders (late fusion, fixed lag) names the step on 54 % of step calls live and 70 % lagged at about 8 to 10 % false steps (E56b, E59, E63). It runs live beside the observer on the Mac (E68, E69).
- *The fine step log in K2's memory:* the recipe's own sub-steps, dated by the tracker, are the largest Fusion gain so far: *when* within 10 s 21.6 → 34.2 %, *order* 67 → 80 % (E100 stage B, objective), and *now* by rule 62 vs 31 % (E102, model-judged).
- *Retrieve, then look:* where the log lacks a step, retrieving 5 windows by embedding and letting the 4B look dates the step (E154, 2 of 3 wordings) and fixes *order* (E158, E161). This is the dual tier working: memory narrows the search, the model checks.
- *Omission alerts:* FU12's detector on the live fine log finds 93 % of deleted steps but raises 2.9 false alerts per 10 min; FU16's confirming look (4B, first-token P(yes), threshold held out by video) keeps 81 / 69 / 81 % of true alerts at 0.22 / 0.26 / 0.13 false alerts per 10 min (raw 1.43). Adopted on 2 of 3 wordings, pending the author's blind page `k2/results/fusion/fu16_review.html` (12 clips).

**What failed:**
- K2's words as a step sensor: per-call matching to K1 41 % precise (FU2), no word-based detector meets the alert rule (FU4); K2 would need to name the step on 3 of 4 calls and invent one on at most 4 % (FU6b).
- K1's REQUIRES edges cannot judge CaptainCook4D's real errors (FU5a: 1 of 26 order errors, 0 of 11 omissions break an edge).
- Pauses from K2's notes (FU7), LLM wording (FU8, template stays), a reader given the recipe (FU10b).
- Error looks: modest and wording-sensitive (E108 to E172); done-vs-missing by looking is not reliable (E168, E173).

**What changed since FU16:**
- The author made K2 recipe-free (2026-11-25): the tracker and the fine log are Fusion's, and Fusion is scored as the gain of recipe knowledge on the *same frozen K2 logs*, with a shuffled-knowledge control (Notes/24 §5).
- K2 moved to HD-EPIC (P03 / P04 dev, P08 test). Its newest look (two frames 1 s apart + motion-verb definitions, live whenever free, E207) catches about twice as many timed actions above chance as K2 v3 (0.135 vs 0.067 at 3 s).
- The first user test is audio only (Ray-Ban Meta, no screen; author 2026-12-05). Every alert now interrupts, so FU7's "visual and immediate" route for suggestions is gone and false alerts cost more.
- Fusion's step heads were trained on CaptainCook4D's two egg recipes (P5, bound) and have no HD-EPIC counterpart.

**What is open:**
1. Does the newest K2 look improve Fusion? It has only run on HD-EPIC, which has recipes with timed steps and ingredient adds but no annotated mistakes. CaptainCook4D (real omissions and errors) has no run of the newest look yet.
2. Lowering false alerts further, now that every alert is spoken.
3. The author's open questions 1 to 4 (§5) and the FU16 blind page.

### Plan for the block

- FU17 / FU18 (CPU): ingredient omission alerts on HD-EPIC's dev recipes, by K2 look.
- FU19 (CPU): the protocol's Fusion test on HD-EPIC: does the recipe's step order help date steps on K2's frozen logs (F1 vs F0 vs shuffled), and does the newest look help?
- A GPU request to the K2 session for a confirming look on HD-EPIC, and for the newest look on CaptainCook4D dev if the queue allows.
- Literature pass (web + Zotero copy) on procedural mistake and omission detection.

### Results

- 2026-12-05: FU17 not met: a whole-session check "ingredient X was never named" is at chance for every K2 look (balanced 0.50 to 0.52), because the log names an ingredient while it is handled as often as when it goes in. Naming near the add is above chance (newest look 46 % within 5 s vs 17 % at random times; K2 v3 34 vs 14 %).
- 2026-12-05: FU18 not met: counting only "adding / pouring / putting / cracking X" lines gives a weak signal (newest look balanced 0.522, 0.507 to 0.541) and the newest look does not beat K2 v3 (+0.003). The live looks see three times as many adds and halve false alerts (41 vs 73 % of ingredients) but detections fall with them. A completeness check over K2's words cannot carry spoken omission alerts; it needs a time anchor and a confirming look.
- 2026-12-05: FU19 met: the omission-alert look as the mean P(yes) of its three wordings keeps 27 of 32 true alerts (84 %) at 0.30 false alerts per 10 min, and every pair of wordings meets the rule (wording 2 alone did not). The gain is robustness, not ranking (AUROC 0.937 vs 0.933), at three looks per window.
- 2026-12-05: FU20 not met: a Learn-then-Test threshold holds a stated budget on held-out videos (0.13 false per 10 min, 0.8 per hour) but keeps only 66 % of true alerts (75 % needed).
- 2026-12-05: FU21 not met (after the Agent session's AG01): counted by critical moment, the confirming look keeps 10 of the 15 moments the raw detector catches (7 of 10 counting true alerts only). Its failures are confident yeses (P 0.76 to 0.83) on look-alike work before the step is really done.
- 2026-12-05: FU23 not met: on HD-EPIC's recipes, K2's words matched to step texts date about 10 % of steps within 30 s, and the recipe's order adds nothing on the newest look's log (−0.004). K2's words are not a recipe-step sensor on HD-EPIC either.
- 2026-12-05: FU22 (the newest look on CaptainCook4D, ≈ 4.5 h) and FU24 (a black-frame calibration of the confirming look, ≈ 15 min) queued on the K2 session's GPU queue.

### For the author (2026-12-05, end of the first work block)

**Results under their pre-registered rules** (all objective truth; CaptainCook4D's annotated starts for FU19 to FU21, HD-EPIC's timed adds and steps for FU17, FU18, FU23):

| Exp | Question | Result | Rule |
|---|---|---|---|
| FU17 | Ingredient omission ("X never named") with the newest K2 look | at chance for every look (balanced 0.50 to 0.52) | not met |
| FU18 | The same from "adding / pouring / putting X" lines only | weak signal (0.522, 0.507 to 0.541); newest look = K2 v3 (+0.003) | not met |
| FU19 | Confirming look as a three-wording P(yes) mean | 84 % of true alerts, 0.30 false / 10 min, all pairs pass | **met** |
| FU20 | A threshold with a stated false-alert budget | 0.13 false / 10 min held, but 66 % of true alerts | not met |
| FU21 | The look scored by critical moment | 10 of 15 moments (7 of 10 by true alerts) | not met |
| FU23 | Recipe order to date steps on frozen K2 logs (F1 vs F0) | about 10 % within 30 s; order adds nothing (−0.004) | not met |

**What this means.**
1. *Does K2's newest look help Fusion?* Not through its words, so far. It sees three times as many ingredient adds as K2 v3 near the moment they happen (32 vs 11 % within 5 s, chance 5 / 1 %) and halves false ingredient alerts, but no word-based alert or step dating beats K2 v3 on HD-EPIC. The look's gain is in takes and puts; recipe steps and ingredients are named by dish and ingredient, which the words carry only sometimes. FU22 tests the same question on CaptainCook4D, where real omissions exist.
2. *False alerts.* The confirming look (FU16, now FU19 for robustness) is still the best tool: about 80 % of false alerts removed. Its own weak point is a confident "yes" on look-alike work; FU24 tests whether part of that is the question's own lean to yes.
3. *FU16's claim needs restating* (FU21): it keeps about 85 % of the distinct missed steps but only about 70 % of the first chances to warn before an order deviation.

**Decisions I need from you.**
1. **The spoken false-alert budget** (open question 2, now for audio): about 1.8 false warnings per hour while catching 84 % of missed steps (FU19), or 0.8 per hour at 66 % (FU20). The Agent session's calibration (AG05) gets 0.26 to 0.52 per hour with a single wording.
2. **FU16's blind page** `k2/results/fusion/fu16_review.html` (12 clips, about 10 minutes): it decides whether the look's "already done" answers are right where it and the text look disagree.
3. **Fusion on HD-EPIC:** recipe steps there are long and multi-ingredient, and K2's words cannot place them (FU23). A pixel step sensor like E56 needs training examples per recipe, which conflicts with "no tuning to HD-EPIC" unless I fit on P03 and confirm on P04. Should I try that (declared split), or keep recipe-level Fusion on CaptainCook4D and use HD-EPIC only for ingredient adds?
4. Open questions 1, 3 and 4 in §5 still stand.

**What runs next.** FU22 (GPU, ≈ 4.5 h, starts after AG03 on the K2 queue), then FU24 (≈ 15 min). On CPU, meanwhile: kept light while FU22 runs live (its timing depends on the Mac being free); its analysis script is ready and tested (`scripts/fusion/fu22_sensor.py`). Research note: `k2/results/fusion/fu_research_2026-12-05.md` (13 new items, none in Zotero yet; no new omission-specific work since the last pass).

### Later on 2026-12-05

- FU26 not met: making an omission alert wait until its trigger segment has lasted k s removes true alerts as fast as false ones (held out, every video picks k = 0). Closed.
- FU18 check (after the rule, disclosed): against cuts at random times, only about 4 points of the ingredient signal are specific to the add moments (+0.039, p 0.032). Found because FU27's stub test showed that a video-resampled interval against chance can pass pure noise; the permutation test is now the chance test for Fusion (and K2 adopted the lesson).
- Queued on the K2 session's GPU, in order: FU22 (newest look on CaptainCook4D, ≈ 4.5 h), FU24 (black-frame calibration, ≈ 15 min), FU25 (contrast look: the missing step against the step the fine log shows, ≈ 25 min), FU27 (unprompted error alerts by P(yes), ≈ 50 min). Every analysis script is written and stub-checked.

### Fusion as it stands (2026-12-05)

```text
fine step log (3 encoder heads, CaptainCook4D egg recipes)
   └─► omission / order detector (dataset task graph; FU12: 93 % of deletions, 1.43 false / 10 min)
         └─► confirming look: 4B, first-token P(yes) of "was the parent step done?", three wordings averaged,
             threshold held out by video (FU16 / FU19: 84 % of true alerts, 0.30 false / 10 min)
               └─► agent (Notes/26): say once, budget-calibrated, spoken
```

- **What carries the alerts:** recipe structure (which step needs which) plus a look at the video at the moment of doubt. K2's words are context for the person, not evidence for alerts: as evidence they are at or near chance for steps (FU2, FU4, FU23) and ingredients (FU17, FU18), on both datasets and with every K2 look tested.
- **What limits it:** (1) the step sensor (the encoder heads need examples of each recipe; no HD-EPIC counterpart); (2) the look's confident yes on look-alike work (FU21; FU24 and FU25 test two fixes); (3) error alerts other than omissions are at chance so far (E118; FU27 tests the P(yes) route).
- **What is not limited by Fusion's reasoning:** with perfect perception the same detector finds 99 % of deviations (FU4 oracle). The perception tier sets the ceiling, as the literature finds (T89, T90).
- 2026-12-05: FU28 (the author's requirement via the Agent session: the cook's choices at K1's preference points must never become alerts): reading K1's REQUIRES by rule role ("any parent that fills the rule") cuts false alerts on valid K1 branches from 416 to 121 and keeps every real omission (463 / 463, oracle labels). Clean on 3 of 7 recipe paths; the other 4 still bundle two actions in one step (cracking inside "whisk eggs"; continente's "cook eggs" includes pouring them in, and its oil step has no REQUIRES edges). Not met by the letter; the rule is ready, K1 is the gap.
- **New decision for the author (5):** a K1 version bump to make those four recipes' steps atomic, as you decided on 2026-10-23 for compound steps. Until then, alerts about cracking or the fat / heat steps stay silent (agreed with the Agent session).
- 2026-12-05, FU22 not met: K2's newest look on CaptainCook4D is more precise as a recipe-step sensor (wrong step 36 % → 23 %, steps named outside steps 6.9 % → 4.3 %, both intervals clear of 0) but no less silent during steps (two in three looks name no K1 step; s +0.08, interval −0.01 … +0.21). Word-based alerts still fail FU4's precision bar (best 32 %). The fine step log stays the sensor; GPU share 1.00.
- 2026-12-05, FU24 met by the letter, not adopted: asking each question over black frames and subtracting that lean to yes keeps 2 or 3 more true alerts in 2 of 3 wordings, but shuffled offsets of the same size pass as often (p ≈ 0.06), and calibrating before FU19's mean is worse than FU19. The model's lean to yes is small and not question-specific; FU21's confident yeses are about the frames, not the question. FU19 stays.
- 2026-12-05, FU25 not met (0 of 3): asking the look to choose between the missing step and the step the fine log shows is worse than the plain yes / no question in every wording (AUROC 0.76 to 0.84 against 0.90 to 0.93; mean of three 22 true kept at 0.26 false / 10 min against FU19's 27 at 0.30). Both fixes for FU21's confident yeses (FU24, FU25) fail; FU19 stays.
- 2026-12-05, FU29 not met (0 of 3): asking that the parent step be seen in two windows, not one, does not keep more true alerts at no more false ones in any wording; the mean of three trades 4 more true alerts for 0.1 more false per 10 min. The look's wrong yeses repeat across windows, so they are not flukes a stricter count can remove. Three fixes for them now fail (FU24, FU25, FU29); the next lever is the frames themselves, not the scoring.
- 2026-12-05, FU27 not met (0 of 3): scoring the error question by P(yes) with a held-out threshold, which rescued omissions, leaves errors at chance (AUROC 0.52 to 0.56, permutation p 0.07 to 0.56; 63 errors in 413 steps). The 4B cannot judge from frames whether a step was done wrongly. Unprompted error alerts stay out of Fusion; omissions (FU19) are what Fusion alerts on.

### For the author (evening of 2026-12-05)

- **Tonight's GPU runs, all scored and recorded:** FU22 (newest K2 look as a step sensor: more precise, not less silent; not met), FU24 (black-frame calibration: met by the letter, within chance; not adopted), FU25 (contrast question: worse; not met), FU27 (error alerts by P(yes): chance; not met). On CPU: FU29 (step seen twice: not met).
- **What this settles:** Fusion alerts on missed steps only, with the fine step log as the sensor and the three-wording confirming look (FU19). Errors in how a step is done stay out (E118, FU27). The confirming look's wrong yeses come from the frames, not from how answers are scored (FU24, FU25, FU29).
- **Running now:** FU30, the same question over 12 s of video instead of 3 s at the doubtful moment (≈ 30 min). If it passes, a chance check and a blind page follow before any claim.
- **Decisions still yours:** 1 to 5 above (spoken false-alert budget; FU16 blind page; HD-EPIC step sensor with a declared P03 → P04 split; open questions 1, 3, 4; the K1 atomic-steps version bump).
- 2026-12-05, FU30 not met (1 of 3): showing the confirming look 12 s of video (6 frames) at the doubtful moment instead of 3 s helps only the weakest wording; the mean of three is unchanged in true alerts (27) and drops two false alerts in 230 min. Four fixes for the wrong yeses have now failed (FU24, FU25, FU29, FU30): FU19's 84 % at 0.30 false / 10 min is the 4B's limit here. FU19 stays.
