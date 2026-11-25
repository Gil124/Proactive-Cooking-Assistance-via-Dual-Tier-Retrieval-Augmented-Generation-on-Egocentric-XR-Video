# K2 / Fusion decision audit under the 2026-11-25 rules

Read-only audit, 2026-11-25. Sources: `Notes/19-k2-design.md` (components table, change log), `k2/PROBLEM_STATE.md`,
`k2/TODO.md`, `Notes/12-k2-evaluation.md`, `Notes/22-fusion-research.md` §3–4, `k2/EXPERIMENTS.md` (E03, E08, E24,
E31, E36, E37, E38, E66, E68, E93 read in full; the rest by header and change-log line), `k2/AUTHOR_REVIEW.md` §10–§11,
`k2/results/understanding/onset_author_check.md`. No repo file was edited. The two spot checks in §4 were small CPU
scripts in the scratchpad (`s/when_onset.py`, plus an inline gate check). I did not run any model or API.

**The two rules being applied.** (a) K2 must be recipe-free: anything that uses the recipe's step list, or is trained
on CaptainCook4D's recipe-step labels, is Fusion. (b) CaptainCook4D's step start times date the preparation. On the
author's unfiltered sample (Part B, 26 clips) the median start is 9 s early, and 22 of 26 are more than 3 s early.

## 1. What each metric used

The understanding score is built from recipe steps. All 618 frozen questions (`k2/results/understanding/questions_dev.jsonl`)
come from CaptainCook4D step annotations:

| Metric | Built from | (1) recipe-referenced? | (2) start-time dependent? | (3) judged / objective | (4) n |
|---|---|---|---|---|---|
| **now** (161) | step text at the **midpoint** of a step ≥ 8 s (`t` field) | Partly. The question itself is recipe-free ("what is the person doing, and to which food or object?"), but the gold is the step text | Weakly. Moving the start ~9 s earlier moves the midpoint ~4–5 s | Model-judged (DeepSeek, then the local 9B / 4B) | 14 videos |
| **when** (111) | "When did this start: \"<step text>\"?", gold = annotated `start_time` | Yes (it names a recipe step) | **Yes, directly** (±10 s window against an early start) | Objective | 14 videos |
| **order** (112) | two step texts ≥ 20 s apart, gold from the annotated order | Yes | Mildly (a 20 s gap is larger than a ~9 s offset) | Objective | 14 videos |
| **presence** (140) | 70 real steps / 70 decoys from *other egg recipes* | Yes (it asks about recipe steps; decoys come from sibling recipes) | No | Objective | 14 videos |
| **error** (94) | 47 annotated errors / 47 decoys, with the step window "around mm:ss–mm:ss" | Yes (quantities and order are relative to the recipe) | Yes, through the annotated window | Objective | 14 videos |
| Understanding (the mean) | the five above | Yes | Partly | Mixed | 14 videos, 618 questions |
| Recall / recall lift (E31: `scripts/e31_recall.py`) | a memory line within [s − 4, e + 4] of a gold step names the step's verb family or a food word; chance = the memory shifted 90–180 s | Yes (step text; the verb families were written from the step verbs) | Yes (the window edges come from annotated s/e, ±4 s) | Objective (lexical) | 233 steps, 14 videos |
| Change delay / lift (E24: `scripts/e24_memory_rule.py`) | new entry within 5 s of a gold step start vs chance | Step starts used as events | **Yes** | Objective | 14 videos |
| Gate event recall (E03/E03b: `k2 gate-eval`) | forwarded frame within ±Δ of 231 annotated step starts | Step starts used as events | **Yes** | Objective | 231 starts, 14 videos |
| Light-model boundary score (E15, E15e: `scripts/e15e_light_models.py`, gold = `segments` t_start) | boundary within tolerance of step starts | Step starts used as events | **Yes** | Objective | 14 videos |
| Note truth (E20, E31 precision, E34, E36b, E38) | local Qwen3.5 9B judge on 3 frames, "author's standard"; checked against the author's 56 labels | **No** (it judges the frames, whatever the recipe says) | No (segments are sampled at *now* midpoints plus random ones) | Model-judged (it over-counts "wrong" about ×2, so use it for relative comparisons only) | ~267 segments per run, 14 videos |
| Anchoring audit / identity (E21, E21c, E30, E30b) | the author's same/different labels on item links | **No** | No | Author labels; scored by code | 94 links on 3 videos; 93 questions |
| Author blind pages (E24 §6, E102 §11, E125 §10) | the author ticks clips | E24 page: no. E102 / E125: options are step texts / step starts | E125: yes | Human | 18 / 42 / 34 clips |
| Per-second / per-call step accuracy (FU2, FU3, FU9, E39, E44–E58, E96) | gold step segment at each second / call | Yes (recipe-step labels; heads are also trained on them) | **Yes**. Training and test labels both include the preparation | Objective | 14 videos |
| FU4 / FU6 / FU12 / FU13 alerts | synthetic or real deviations against the task graph | Yes (Fusion by definition) | Weakly (durations, alert windows) | Objective | 13–14 videos |
| Runtime (E61–E69, E115, E143–E151) | latency, backlog, agreement with the batch read | No | No | Objective | 1–14 videos |

**Overall.** Nearly every number that chose a K2 component either asks about recipe steps or uses annotated step
starts as its events. The only recipe-free, start-free evidence on file is:
- note truth (the judge);
- the anchoring audit and identity questions;
- the E24 blind page;
- runtime.

## 2. Decision table

Classes:
- **H** = holds regardless.
- **RF** = needs re-test under a recipe-free metric.
- **ON** = needs re-test against the author's onsets.
- **FU** = belongs to Fusion.

Numbers are as recorded in the repo unless marked "spot-check" (§4).

### 2a. K2 components (recipe-free by construction unless noted)

| # | Component / decision | Exp. | Metric it rested on | (1) recipe | (2) start times | (3) | (4) n | Class |
|---|---|---|---|---|---|---|---|---|
| K1 | **Gate**: DINOv2-small depth score ∪ settle, one shared 3 s heartbeat (87 % frames dropped) | E03, E03b | event recall ±1/2 s vs annotated step starts (79 / 93 %) | Component: no. Events: step starts | **Yes** | Obj. | 231 starts, 14 videos | **ON**. Spot-check: at the 42 author onsets, recall is lower and the lift over chance is smaller (§4) |
| K2 | **When to call**: gate frames, cap 0.25 calls/s (gate kept for −21 % calls) | E06, E24 (reopened), E27 (dense) | understanding; E27 recall lift (+2 for 5× calls) | Metric: yes | Partly | Obj. / judged | 14 videos | **H** as a cost decision. **RF** for the quality claims (cheap, CPU: `dsx_*` memories) |
| K3 | **Live schedule**: observer at the three-head tracker's step changes (≥ 3 s apart) or a 32 s floor; tracker drops to the pair during calls | E65, E66, E67, E68, E69, E93 | understanding ≥ 38 % at a 25 s budget; latency | **Component uses the recipe-trained tracker** | Partly | Mixed | 14 videos | **FU**. Recipe-free K2 has **no live memory** on file: `e93_live` and every `e9x` live memory are built on this schedule (`data/e62/*_deg_3h_trig32.jsonl`: `note.trigger` = `change` or `floor`; 16_3 has 41 change and 59 floor calls) |
| K4 | **Observer model**: Qwen3.5 4B MLX 4-bit (MiniCPM-V 1B and others out) | E04, E06, E08, E20b, E23 | understanding (devall01; E23 screen 40–42 vs 44 %; MiniCPM 29 vs 47 % on the local reader); note truth (E20b) agrees with the author's blind ranking | Understanding: yes. Note truth: no | Partly | Judged + human | 14 videos, 12 VLMs | **H** for "small 4B is in the top group" (blind review plus note truth). **RF** for the E23 ordering of the lighter models (within 2–4 points on recipe questions) |
| K5 | **Observer prompt** `food_any`: FOOD (≤ 12 words, the food in the hands), ACTION from a 13-verb list + object, THING line; no recipe or K1 words | E37a, E38, E38b, E26, E34 | E37a: recall lift +16 → +26 (step text and windows), judge "wrong" 25 → 17 %. E38: judge food correct 57 → 77 % (pre-registered primary), recall lift, local understanding | E38 primary: **no**. E37a primary: yes | E37a: yes (±4 s) | Judged / obj. | ~267 segments; 233 steps | E38: **H**. E37a verb list: **RF**. The 13 verbs (cracking, whisking, peeling …) mirror the e31 matcher's families, which were written from CaptainCook4D step verbs; E37a itself warns that part of the gain is shared vocabulary. No recipe *step list* is used, so it is K2-legal |
| K6 | Item lists not adopted (known item set hurts food precision) | E08 (4B 44 → 35 %), E33 | judge precision; understanding | Lists ≈ K1 items | No | Judged | 14 videos | **H** (and any K1 item list is Fusion anyway) |
| K7 | **Memory rule**: new entry at MiniLM cosine < 0.50 to the entry's first note; merge < **3 s** | E24, dev24g, dev24b | change delay / lift vs step starts; understanding (42 → 45 %); **author blind page 15 / 18 clips won** | Delay: step starts; blind page: no | Delay: **yes** | Obj. + human | 14 videos; 18 clips | **H**, carried by the blind page. **ON** for the change-delay numbers (CPU) |
| K8 | **Entry text = claims**: first note + ≤ 2 later distinct notes (cos < 0.8) | E36, E36b | recall (verb + food named 26 → 33 %); local understanding; judge precision (wrong 25 → 22 %); E36b per-claim judge (later claims truer: food wrong 6 vs 35 %) | Recall: yes. Judge: no | Recall: yes | Obj. + judged | 233 steps; 267 / 524 segments | **H** (the E36b judge is recipe-free). Recall part: **RF / ON** |
| K9 | **Anchoring** `anchor_names2`: bounded registry owned by code, names-only menu, code veto, revive, storage strictness | E21, E21c, E30, E30b, E34, E34b, E34c | author audit (88 % same; 7 / 11 wrong links blocked); identity by code (dev21c 92 %, dev38_clean 90 % balanced on answered); E34: the Thing line costs food truth 83 → 77 % | **No** | No | Author labels + code + judge | 94 links on 3 videos; 93 questions | **H** |
| K10 | Strip the registry pointer from FOOD lines | E38b | none measurable (cleanliness) | – | – | – | – | **H** |
| K11 | Keep "ACTION: none." lines | E50 | *now* −10 without them (step-text gold, judged) | Partly | Weakly | Judged | 161 *now* questions | **RF** (low priority) |
| K12 | Observer at temperature 0; token confidence (E32b) and a hidden-state probe (E42) not adopted | E32b, E42 | judge "false action" AUROC | No | No | Judged | 14 videos | **H** |
| K13 | **Light model** EUPE ViT-B 1 fps, prediction-error boundary (w = 2 s, z = 3), used to date or add cuts | E15, E15b, E15e | boundary score vs step starts (+0.15 over chance) | Events: step starts | **Yes** | Obj. | 14 videos | **ON**. Only 42 author onsets exist, so only recall can be scored, not precision |
| K14 | Look again when asked: no | E18g, E18s | understanding | Yes | Partly | Mixed | 14 videos | **H** (negative, low stakes) |
| K15 | **Errors and doneness not judged in K2** | E08 (error layer at chance), E40, E40b, E48, B2/B3 | understanding error questions; doneness drift ρ | Yes | Yes | Obj. | 14 videos | **H**, now also required by rule (a). K2 v4's error look (F10) contradicts it and must move to Fusion |
| K16 | Boundedness: recency window, registry retires after 3 min | PIC §4.7 | none | – | – | – | – | **H** (provisional, unmeasured) |
| K17 | Reader protocol: **one question per call** (the batch leaks) | E81–E84 | leak analysis (presence recall 46 → 9 % alone) | Questions only | No | Obj. | 14 videos | **H** |
| K18 | Reader = local Qwen3.5 9B as a screen (DeepSeek reference); 4B reader non-inferior (one model on the Mac) | E29, E78, E79, E80, E86, E103, E105, E116, E122, E123 | understanding ρ = 0.77; non-inferiority margins | Yes | Partly | Mixed | 14 videos | **RF**: re-check once the recipe-free metric exists. Wording robustness (E122 / E123) also **H** as a method result |
| K19 | **"Never unknown" for *when*** | E88, E89 | *when* ±10 s vs annotation (8.1 → 21.6 % on K2 v3 alone) | Question names a step | **Yes** | Obj. | 111 questions | **ON**. Spot-check (§4): it holds against the author's onsets (10 → 16 of 42 within 10 s) |
| K20 | Live reader with prefilled cache; 8,000-token reply limit or the E151 parse | E143–E151 | agreement with the batch read (82.5 vs 82.9 %) | Measured on K2 v4 questions | Partly | Obj. | 14 videos, 252 replies | **H** (the equivalence is about the protocol, not the metric) |
| K21 | Mac runtime: observer call p95 3.7 s < 4 s beside the encoders | E61, E62 (`results/e62_live_3h_noobs.md` and others), E115 | latency | No | No | Obj. | 1–3 videos | **H** for the recipe-free observer. The joint tracker + observer configs (E64–E69) are **FU** |
| K22 | Live ≈ simulation (−1.9, robust); P3 gap causes (frame, sharpness, context) ruled out | E92, E93, E94, E97, E101, E95/E95b | understanding / *now* judged on triggered memories | Yes | Partly | Mixed | 14 videos | **RF**, and coupled to K3: it should be re-done for a recipe-free live schedule |
| K23 | Dual-tier retrieval read closed (speed option only) | E85–E87 | understanding | Yes | Partly | Mixed | 14 videos | **H** (closed; low stakes) |
| K24 | Cross-recipe verb head (trained on the other 22 recipes' step verbs), not adopted | E37b, E39, E46c, E47 | per-second verb family vs step labels | **Trained on recipe-step labels** | Yes | Obj. | 14 dev + 203–364 others | **FU** by rule (a)'s letter. Author's call whether other-recipe training is "recipe-free" |

### 2b. Fusion and K2 v4 decisions (all FU by rule (a))

"K2 v4" (69.4 %, E165) is entirely Fusion except for the observer's notes: the fine log, the rule answers, the looks
and the recipe prior.

| # | Decision | Exp. | Metric | (1) recipe | (2) start times | (3) | (4) n | Class / re-test |
|---|---|---|---|---|---|---|---|---|
| F1 | Step sensor = light-model heads, not sentences; three-head late fusion (SigLIP 2 + DINOv2 + Qwen3-VL-Emb) + online REQUIRES-DAG tracker; robust tracker live | FU9, FU9c, E44c, E45, E54, E56, E56b, E57, E63, E64 | % of K1-step calls right at matched false steps (69.9 % offline, 54.4 % online) | Trained on recipe steps | **Yes**: heads learn the preparation as the step | Obj. | 14 videos | **FU + ON**. The labels both train and score, so the bias is invisible internally. Score onset delay / lead time against the author's onsets (per-second `step` in `data/e62/*_deg_3h_trig32.jsonl`) |
| F2 | Per-channel matching (verb by code, food by stems / embedding) adopted; LLM tie-break not | FU2 | per-call precision vs gold K1 step (41 %) | Yes | **Yes**. Calls in the ~9 s of preparation count as the step, which is pessimistic for K2's "taking / opening" notes | Obj. | 14 videos | **FU + ON** |
| F3 | Fixed-lag 32 s DAG tracker over the matcher | FU3, FU3b | step accuracy on K1-step calls (43 %) | Yes | Yes | Obj. | 14 videos | **FU + ON** |
| F4 | Requirement on K2: verb + food on ≥ 75 % of calls during a K1 step; ≤ 4 % spurious | FU4, FU6, FU6b | synthetic deviation recall / false alerts | Yes | **Yes**. "During a K1 step" uses annotated windows that include the preparation, so the 36 % K2 v3 figure is likely understated | Obj. | 13 videos | **FU + ON**. Recompute K2's rate inside author-onset windows |
| F5 | No breakpoint signal from K2 (suggestions visual at once); template wording | FU7, FU8 | inside-gold-step rate; message checks | Yes | FU7: yes | Obj. / author pending | 14 videos | **FU** |
| F6 | Step log (7 phases) as its own dated track in memory; not in the observer's prompt | E70–E77, E83, E84 | understanding; *when* ±10 s (4.5 → 10.8 %) | Yes | **Yes** (*when*) | Obj. + judged | 14 videos | **FU + ON** |
| F7 | **Fine (sub-step) log** from per-recipe heads (stage B, E100b, E100c live) | E100, E100b, E100c, E103, E105 | *when* ±10 s 34.2 vs 21.6 %; order 80.4 vs 67.0 % | Trained per recipe on sub-steps | **Yes**: trained and scored on annotated starts | Obj. | 14 videos | **FU + ON**. Spot-check: on Part B the reader on `e100c_fine` is 8 / 26 within 10 s of the author's onset vs 9 / 26 for recipe-free K2 v3 (§4) |
| F8 | ***Now* by rule** from the fine log | E102, E102b, E124 | judged 62.4 vs 31.4 %; exact sub-step 57.8 % | Yes | Weakly (midpoints) | Judged; author by eye (log 20 / 42, reader 10 / 42; 19 of 20 ticks where the log text equals the annotation) | 161 / 42 | **FU** |
| F9 | ***When* by rule** (first segment of the step) | E106 | *when* ±10 s vs annotation | Yes | **Yes** | Obj. | 111 | **FU + ON**. Already failed against onsets: Part B 7 / 26 within 10 s vs the annotation's 14 / 26; median −40 s |
| F10 | **Error look** (4B on 6 frames of the log's window; E108 wording; 2 of 3 wordings) | E107, E107b, E108, E110, E119–E121, E138, E139, E172 | balanced accuracy vs annotated errors (57.4 %) | Yes (step text + error text) | E107: annotated window; E108: log window | Obj. | 94 (47 / 47) | **FU** |
| F11 | **Onset look** backwards from the first segment (in K2 v4 since E128) | E125–E128, E130, E132 | *when* ±10 s vs annotation (+6.3) | Yes | **Yes** | Obj. | 111 | **FU**. Re-tested (onset_author_check): no gain against onsets (within 3 s 5 vs 7 of 16 in Part A; identical to K2 v4 in Part B). **Candidate to remove from v4** |
| F12 | Retrieve-then-look for *when* / *order* steps the log lacks (union of both retrievers) | E154, E155, E158–E161 | *when* 5 / 33; *order* +8.0 | Yes (step-text queries) | *when*: **yes**; *order*: mildly | Obj. | 33 / 60 questions | **FU + ON** (*when* part) |
| F13 | *Order* by the longest segment | E162, E163 (E169 caveat) | *order* 93.8 % | Yes | Mildly | Obj. | 112 | **FU** |
| F14 | *Presence* by the recipe prior for unlogged recipe steps | E164, E165 (E168, E173 not met) | presence balanced | Yes (it is the prior) | No | Obj. | 140 | **FU** |
| F15 | Omission alerts: FU12 detector (recall 93 %, 2.90 false / 10 min); look confirmation not adopted; FU16 running | FU10–FU16 | alert recall / false alerts | Yes | Weakly | Obj. | 14 videos | **FU** |
| F16 | K2 v4 on one 4B model | E116 | non-inferiority | Yes | Partly | Mixed | 14 videos | **FU** (runtime design carries over) |

## 3. Re-tests and what can be re-scored on CPU from stored outputs

All paths are relative to `k2/`. I opened each file and confirmed the field names.

| Re-test | Stored outputs (verified) | CPU method |
|---|---|---|
| **K1 gate vs onsets** | `data/runs/dev38/gate/{vid}.json`: `signals.t[]`, `forwarded[]`, `reasons[]` (`depth` / `settle` / `heartbeat` / `first`); author onsets in `data/author/onset_annotation.json`: `labels[qid].t`, `.absent`, `.note`; `clips[]` with `id`, `part`, `video`, `t0`, `t1` | Event-driven forwards (reason ≠ heartbeat) within ±Δ of the author's onset vs random times. **Done as a spot-check (§4)** |
| **K7 change delay vs onsets** | memories `data/runs/{dev24*, dev38_clean, dsx_*}/qwen35_4b_mlx4/{vid}.memory.json`: `tracks.action[]` / `tracks.food[]` / `tracks.items[]` with `t_start`, `t_end`, `text`, `n`, `claims`; `transitions[]` with `t`, `before`, `after`, `during`; notes `{vid}.jsonl` (`t`, `called`, `obs.text.{food, action, thing, item, raw}`) | `scripts/e24_memory_rule.py` with its gold swapped from step starts to the 42 author onsets (recall-type only) |
| **K13 light-model boundaries vs onsets** | `data/emb1/eupe_vitb16/{vid}.npz` (364 recordings; needs `k2/.venv`, since system python has no numpy) | `scripts/e15e_light_models.py`, gold = author onsets (recall only) |
| **K19 / reader *when* vs onsets** | `data/runs/{run}/qwen35_4b_mlx4/{vid}.understanding.{L…}.json`: `answers[qid].{answer, choice, time, evidence}`, `judged`, `tag.single`. Suffix code (`src/k2_bench/understanding.py` l.284): `s` = one question per call, `w` = *when*-only never unknown, `q` = paraphrase, `m` / `n` = *now* variants, `r` / `re` = retrieval, `p` = likelihood. Files exist for `dev38_clean` (`…bits`, `…bitsw`, `…bitsp`, `…bitsr`), `e93_live`, `e100_fine`, `e100c_fine`, `e70_trig_step`, `e101_ctx`, `e94_*`, `e97_sharp` | Parse `time` (mm:ss) and score against `labels[qid].t`. **Done (§4)** |
| **F11 / F12 / F9 starts vs onsets** | `data/runs/e125_onset_look*.json`: `{qid: {windows: [[a, b]…], said: [...]}}`. `e154_when_retrieve*.json`: `{qid: {said: [...]}}`. Window times are **not** stored; they must be recomputed from the retriever embeddings (`data/emb*`). `e170_when_verify*.json`, `e171_*.json` | `scripts/onset_author_check.py` already covers K2 v4 / E125 / annotation. E154 needs the windows re-derived |
| **F8 *now* rule vs author** | `data/runs/e102_now_rule.json`: `answers[vid][qid].answer`, `judged[vid][qid].{score, why}`; `data/author/e102_review.json` | Already summarised in §11. A recipe-free version would score verb + object only (lexical) |
| **F1 / F3 tracker lead time** | `data/e62/{vid}_deg_3h_trig32.jsonl`: per-second records `{t, step, delay_s, degraded}` and `note.{t, delay_s, trigger, text}`; fine log in `e100c_fine/…/{vid}.memory.json` `tracks.step[]` (`t_start`, `t_end`, `text`, `n`) | First stable detection minus the author's onset (the §10 lead-time definition). Only the live files give true lead times |
| **F4 K2 naming rate inside onset windows** | notes `dev38_clean/…/{vid}.jsonl`; onsets as above | Recompute FU6's "verb and food named during the step" from the author's onset to the annotated end (42 steps only) |
| **K5 / K8 / K4 recipe-free quality** | judge verdicts `data/e20/judgments_{run}_qwen35_4b_mlx4_author_Lqwen359bmlx4bit.jsonl` (`key`, `vid`, `a`, `b`, `action`, `food`, `gold`, `now[]`, `judge.{what, action, food, activity}`) for dev06b, dev21c(+cl, cl2, cl3), dev24g(+cl), dev26, dev32b, dev33_*, dev34, dev34b, dev37a(+cl1, cl1_claims, cl2), dev37c, dev37d, dev38, dev38_clean, dev43a; devall01 for Flash / 2B / 4B / 8B; author labels `results/e20/author_labels.json` (56) | Re-tabulate correct / partly / wrong per run: already recipe-free. The lighter E23 models have **no** judgments, so they need a GPU judge |
| **K2 / K3 recipe-free schedule** | `dense01/…/{vid}.jsonl` (a note every second); `dsx_{clock_2s,clock_4s,every_1s,gate_all,gate_cap}_{3s,6s}/…/memory.json`; `e65_s12`, `e65_s25` (clock-sparse, batched reads only) | Any recipe-free metric on these memories is CPU. A reader score needs the GPU reader. A live recipe-free memory needs a new live run |
| **K9 identity** | `results/e30b_identity_code.md`, `results/e21_anchor_*.json` (`stats`, `calls`, `echo`, `frozen`), `data/author/anchor_dev21n.json` (94 labels) | Already recipe-free. Nothing to do |

## 4. Spot checks (CPU, stored outputs only; n is small, so these are counts, not tests)

***When* answers against the author's onsets.** 42 usable onsets (`22_30/when/5` and `/7` excluded). Part B = the
unfiltered 26. "Recipe-free K2 v3" = `dev38_clean`, read by the 9B one question per call with never-unknown (`…bitsw`).

| Answers | All 42: answered / within 10 s / within 3 s | Part B 26: answered / within 10 s / within 3 s | vs annotation, Part B within 10 s |
|---|---|---|---|
| Dataset annotation | 42 / 28 / 9 | 26 / 14 / 3 | – |
| K2 v3 recipe-free (`dev38_clean …bits`, unknown allowed) | 11 / 10 / 5 | – | – |
| **K2 v3 recipe-free (`dev38_clean …bitsw`)** | 28 / **16** / 8 (median signed +0.6 s) | 17 / **9** / 4 | 5 |
| Live, triggered (`e93_live …bitsw`) | 30 / 10 / 4 | 17 / 5 / 2 | 4 |
| Fine log, live (`e100c_fine …bitsw`) | 40 / 17 / 10 (median signed −5.1 s) | 24 / 8 / 4 | 6 |
| Fine log, offline (`e100_fine …bitsw`) | – | 23 / 6 / 3 | 9 |

How to read this:
- Against the annotation, recipe-free K2 v3 looks late (median +8 to +10 s) and loses to the fine log.
- Against the author's onsets it is centred (+0.6 s), and on Part B it matches or beats the fine log (9 vs 8 of 26 within 10 s).
- The offline fine log drops from 9 to 6 of 26 when switched from the annotation to the onsets, consistent with heads trained on early labels.
- The E88 instruction still helps (10 → 16 of 42 within 10 s).
- Part A was picked from clips where the log's options were close, which favours log-based arms.

**Gate (`dev38/gate`) at the same 42 onsets.** Event-driven forwards within ±1 / ±2 / ±3 s:

| Events | ±1 s | ±2 s | ±3 s |
|---|---|---|---|
| Author onsets | 31 / 42 | 38 / 42 | 40 / 42 |
| Annotation starts | 34 / 42 | 42 / 42 | 42 / 42 |
| Random times (20 per clip, uniform over the video) | ≈ 25 / 42 | ≈ 34 / 42 | ≈ 37 / 42 |

The gate still beats chance at the real onsets, but by less (+6 / +4 vs +9 / +8 at ±1 / ±2 s). The "93 % within 2 s"
headline is partly the preparation. The gate decision likely holds (it is mostly a cost decision); quote the onset
numbers in the thesis.

## 5. Recipe-free outputs K2 already produces

| Output | Where | Fields |
|---|---|---|
| Per-call observer notes: FOOD (own words), ACTION (listed verb + object), THING (name: state = id) | `data/runs/{run}/qwen35_4b_mlx4/{vid}.jsonl` (simulation: `dev38`, `dev38_clean`, `dense01` at 1 / s; live: `e93_live`, also `data/e62/{vid}_*.jsonl` `note.text`) | `t`, `forwarded`, `called`, `ms`, `obs.text.{food, action, thing, item, raw}` |
| Memory: FOOD / ACTION entries (claims), ITEMS registry states, SES transitions | `{vid}.memory.json` | `tracks.food/action/items[]` with `t_start`, `t_end`, `text`, `n`, `claims`; `transitions[]` with `t`, `before`, `after`, `during`. In the live / Fusion runs, `tracks.step` is **Fusion**: drop it for K2 |
| Reader-ready log text | `{vid}.understanding.*.json` `log` | `[mm:ss–mm:ss] ACTION / FOOD / ITEMS` lines. Live / Fusion logs also carry `STEP` lines |
| Gate events | `data/runs/dev38/gate/{vid}.json` | `signals.t`, `forwarded`, `reasons` |
| Light-model features and boundary score | `data/emb1/{eupe_vitb16, dinov2_l14, siglip2…}/{vid}.npz`, `data/emb/*` | per-second embeddings (boundary = prediction error, E15) |
| Item identity / anchoring stats | `results/e21_anchor_*.json`, `results/e30b_identity_code.md` | `stats`, `calls`, `echo`, `frozen` |
| Note-truth verdicts | `data/e20/judgments_*.jsonl` | `judge.action` / `judge.food` = correct / partly / wrong, `judge.what` |

**Not recipe-free:** `{vid}.aligned.jsonl`. It holds `fusion_align` probabilities over K1's egg states and K1 action
classes (`egg.probs`, `action.probs`, `k1_egg`), so it is a Fusion artefact.

## 6. Recipe-free ground truth in CaptainCook4D (local copy)

Local files in `k2/data/datasets/captaincook4d/`:
- `annotations/complete_step_annotations.json`: 384 recordings, 24 recipes. Each has `steps[]` with `step_id`, `start_time`, `end_time`, `description`, `has_errors`.
- `annotations/error_annotations.json`: per recording `is_error` and `step_annotations[]` with `description`, times, `errors[]` (`tag`, `description`) and `modified_description` (1,348 steps).
- `segments.csv`: video_id, entity_id, label (K1 class / other), t_start, t_end, source_label, has_errors.
- `errors.csv`: video_id, t_start, t_end, step, tag, description.
- `task_graphs/` for the 2 egg recipes: Fusion only.
- `video/`: 383 360p mp4s (not opened).

What is usable without the recipe:
- **Verb + object of each step.** Every `description` starts with a verb prefix ("Chop-Chop 1/4 tomato"). There are 84 distinct prefixes: add 1,333, cook 251, microwave 241, place 184, chop 180, mix 170, pour 165, cut 165, peel 163, take 141, whisk 132, … Stripped to (verb, object) and with quantities dropped, this is a "what is happening / with what" label that does not need the step list.
  - The interval is still the annotated one (early), so score at midpoints or against the author's onsets.
- **What was actually done.** `modified_description` and the error `description` text, e.g. "Cut the muffin into two pieces with hand", "Crack inappropriately while pouring 1 egg". These are visual, partly recipe-free statements.
- **Error tags** (all 24 recipes): Order 795, Technique 502, Preparation 410, Measurement 331, Missing 285, Timing 177, Temperature 66, Other 8.
  - Order, Missing and Measurement errors are recipe-relative, so Fusion.
  - Technique, Preparation and Temperature errors are partly visible without the recipe (E107 / E120: annotated errors are visible to the 4B, 67 %).
- **Missing from the local copy:** object, hand, box, mask, gaze or state labels, narrations, and egg-state labels (none exist; `Notes/12`).
- **Author ground truth, all recipe-free:**
  - `data/author/onset_annotation.json` (44 onsets);
  - `results/e20/author_labels.json` (56 note-truth labels);
  - `data/author/anchor_dev21n.json` (94 identity labels);
  - `data/author/moments_dev24cmp_rules.json` (18 blind clips);
  - plus `e102_review.json` and `e125_review.json`, whose options are step-referenced.

## 7. Suggested order

1. Declare "recipe-free K2" = K2 v3 (`food_any` + `anchor_names2` + claims + 3 s rule, gate + cap). Its reference
   memory is `dev38_clean`. Rename K2 v4 as Fusion's first version (F7–F14).
2. CPU now:
   - K19 / K7 / K1 / K13 against the author's onsets;
   - note-truth tables (K5, K8);
   - a lexical verb + object recall at annotation midpoints (a recipe-free variant of E31).
3. Pre-register the recipe-free metric. Suggested parts:
   - note truth;
   - verb + object recall at midpoints;
   - onset detection and lead time vs the author's onsets (more labels needed: 42 is thin);
   - identity;
   - *now* scored as verb + object.

   Then re-read K4 (lighter observers), K11 and K18 under it.
4. GPU later: a live recipe-free schedule (K3 replacement: gate + cap or a light-model boundary trigger) and its live ≈
   simulation check (K22).
5. Fusion: re-score F1–F4 and F6 against the author's onsets. Consider removing the E125 onset look from v4 (F11).
