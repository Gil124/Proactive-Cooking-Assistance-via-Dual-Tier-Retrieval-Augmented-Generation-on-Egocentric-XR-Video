# 19 — K2 design, version 1 (living spec)

Started 2026-11-13. What K2 *is*, as far as the experiments have fixed it, so Fusion and the
next experiments can build on it. Each part says whether it is **decided** (evidence strong
enough to build on), **provisional** (best so far, an experiment is checking it) or **open**.
Evidence: `k2/EXPERIMENTS.md` (E-numbers), `17-k2-design-findings.md` (A/B/D), the author's
review `k2/AUTHOR_REVIEW.md`, outside benchmarks `18`. Report: `k2/results/report/index.html`.

**Goal (author, 2026-11-12):** the best small model and design for **real-time awareness in a
kitchen**: what the person is doing, with what, what just changed, and what happened when.
Not step recognition and not egg doneness (Fusion's, with K1).

**Main finding so far:** what limits K2 is **what its memory stores and how notes become
memory**, not which model is used or when it is called (E13/E14/E14c, E18 ≈ 0; E24 memory rule
up to +10; bigger models no better). The design effort goes into the memory.

## Pipeline

```text
head camera, ~4 fps
  │
  ├─ Light stream (every frame / 1 fps) ─ gate: depth score + view settles + 3 s heartbeat
  │                                      └ boundary signal: encoder prediction error (1 fps)
  │
  ├─ Observer (VLM, ≤ 0.25 calls/s on gate frames) ─ note: FOOD / ACTION / THING (E21)
  │
  └─ Memory ─ notes → entries (merge rule) ─ items registry (E21) ─ SES transitions
                 │
                 └─ to Fusion: time-stamped log + per-item states + transitions
```

## Components

| Part | Design | Status | Evidence | Parameters |
|---|---|---|---|---|
| Gate (when to look) | Depth score (DINOv2-small novelty) **or** the view settling after head movement, plus one shared heartbeat | **Decided** (dev; confirm on test) | E03, E03b: 87 % of frames dropped, 93 % of step starts within 2 s, +14–21 points above chance at ±1–2 s | `config/gate.yaml` `depth_settle`, heartbeat 3 s |
| Observer model | Qwen3.5 4B, 4-bit, local (MLX on the Mac; 5090 later) | **Decided (dev)**: E23 screened six lighter models, none better; MiniCPM-V 4.7 1B on all of dev scores 29 % vs 47 % (local reader, 2026-11-15): out | E06/E08: top group with 8B / Flash; blind review ties Qwen3-VL 8B; bigger is not better; E23: Qwen3-VL 4B / 2B, MiniCPM-V 1B 40–42 % vs 44 %, SmolVLM2 / LFM2.5 / Ministral 3 ≤ 29 % | ~1.6 s / call on the Mac |
| When to call it | On gate frames, at most one call per 4 s (`cap`) | **Decided (dev)**: E27 from dense notes, 5× the calls add ≈ 2 points of lift and a jumpier memory | E06: +5 to +13 over a 4 s clock with 21 % fewer calls, *but with the looser memory rule the clock scores 48 % vs 45 % gated*: most of E06's gain was the memory rule. Gate kept for −21 % calls; dense notes will settle it | 0.25 calls/s |
| What it writes | FOOD (own words, ≤ 12: the food the hands work with, else the pan or bowl; E38) / ACTION = one verb from a 13-verb list + the object (≤ 8) / THING (anchoring); no recipe, no K1 words | **Decided (dev)** 2026-11-16 (E38 `food_any`: food correct 57 → 77 %, now 34 → 50 %; E37a: recall lift +16 → +26, judge "wrong" 25 → 17 %); item lists not adopted (E33: food precision 66 → 59–63 %) | E08: item lists hurt the 4B (44 → 35 %); E20: notes 93 % true or partly (author) | `config/k2_observe.yaml` |
| Memory rule (notes → entries) | A new entry when the wording moves away from the entry's first note (MiniLM cosine < 0.50); entries shorter than *m* s merge into the previous one | **Decided: *m* = 3 s** (E24: gate 42 → 45 %, timing better on all counts; clock 37 → 48 %, 8B 40 → 44 %; author's blind page: 15 / 18 clips won, 3 one-call false notes) | E24 (offline + reader); `dev06bcalls` (no merging at all: more false "yes") | `config/k2_memory.yaml` |
| What a memory entry says | Its first note plus up to 2 later distinct notes ("… / then: …"; MiniLM cosine < 0.8) | **Decided (dev)** 2026-11-16 | E36: recall (verb + food named) 26 → 33 %, local understanding 43 → 50 %, judge "wrong" 25 → 22 % | `segment_text: claims`; K2 v2 (with `verb_list`): lift +28, action wrong 10 %, understanding 46 %, identity 84 % (E30); each claim judged alone: later claims truer than first ones (food wrong 6 vs 35 %, E36b) |
| Items and identity (anchoring) | Bounded registry owned by code; the menu shows **names only** (`[1] frying pan (seen 4 s ago)`); the VLM writes `Thing: <name>: <state> = <number | new>`; code vetoes a pointer whose name, colour or material disagrees; deterministic matcher; ≤ 8 entries, top 4 with times, decay 0.75, retire after 3 min unseen | **Provisional (adopted)**; E34 / E34b: the Thing line costs food truth (77 vs 83 % without it) and the menu is needed for identity (without it 71 %, 3 / 11 different). E21 arm B 46 % vs 42 % (all parts better; within noise); author audit: 88 % of later sightings the same thing; errors only on storage things. **E21c** (`anchor_names2`): retired things can come back (duplicates 97 → 18), storage things link only with a shared colour / material or within 10 s (7 / 11 wrong links blocked, 95 % of kept links right) | E21: menu with states → the 4B echoes it (frozen 20 %); names only → 3 %; 12–40 % of things re-found > 2 min later; literature D12 [T45]–[T53] | `src/k2_bench/anchor.py`, variant `anchor_names2` |
| Light model (boundaries) | Image encoder on a steady 1 fps stream; boundary = prediction error vs the past 2 s, z-score vs the past 60 s; used to *date* or *add* cuts, never to replace the VLM's notes | **Decided (dev)**: EUPE ViT-B (86M; 28 ms GPU, 51 ms phone-class CPU) by the pre-registered rule; V-JEPA 2.1 no better (+0.15) | E15 (+0.15–0.18 over chance vs +0.06 for wording); E15b (vision-only cuts −11 points); E15e | w = 2 s, z = 3 |
| Looking again when asked | Not used | **Decided (no)** | E18g / E18s | – |
| Errors and doneness | Not judged in K2; K2 writes facts, Fusion compares with K1 | **Decided** | E08 error layer at chance; B2/B3 | – |
| Boundedness | Entries outside a recency window leave the working memory; the full log stays for Fusion | Provisional | PIC §4.7; registry retire 3 min | – |

## The K2 record (what Fusion receives)

```text
[mm:ss–mm:ss] FOOD:   <model's words>
[mm:ss–mm:ss] ACTION: <model's words>
[mm:ss–mm:ss] ITEMS:  <id>: <state>        # E21: e.g. bowl-1: whisked eggs
transition:   t, before, after, during      # SES S_{t-1} --E_t--> S_t, per food / item
```

Every line carries its time range from K2's clock (the VLM never writes times, D7). Items keep
an id across the session, so Fusion can ask "where are the whisked eggs now?" and follow one
thing through its states (the PIC's per-entity SES chain).

## How K2 is evaluated

1. **Understanding score** (E08): 618 frozen questions answered by a text reader from the memory
   only; 3 reader passes for decisions; differences < 5 points are noise. Reader = DeepSeek V4
   Pro; a local Qwen3.5 9B reader (E29) is a screen only (ρ = 0.77 vs DeepSeek over 20 run-models;
   local gaps ≥ 8 points keep DeepSeek's order in 91 % of pairs).
2. **Note truth** (E20): is what each note says true of the frames (judge at the author's
   standard, checked against the author's 56 labels).
3. **Change delay and lift** (E24): how soon a real change reaches the memory, against chance.
4. **Author's blind moment review**: ≤ 3 models, names hidden, 15 s clips at key and random
   moments (`scripts/moment_pages.py`).
5. **Anchoring** (E21): correct links, wrong merges, names per physical object (author audit page);
   identity questions (E30, 93 from the audit) now scored by code from item ids (E30b; the reader version swung on 11 items): dev21c 92 %, K2 v3 90 % on answered, the audited run 0 / 11 "different".
6. **Note precision with a local judge** (E31): Qwen3.5 9B, 3 frames, author's standard; agrees with
   the author 33 / 56 exact (Gemini Flash 27), over-counts "wrong" about ×2: relative use only.
Outside benchmarks (`18`) are used to check that our ranking of models matches published ones.

## Open, in order

1. Read anchoring + 3 s rule together (`dev21c`) after the API reset. E21c done: the 4 wrong links left are carried look-alike containers (appearance re-ID only if Fusion needs it).
3. E23 follow-up done: MiniCPM-V 1B 29 % vs 47 % on all of dev; the 4B stays.
4. E17: facts in the notes (counts, heat dial, food off the pan) — scope from the author.
5. Observer prompt for non-recipe activity: answered by E37a (verb list: non-recipe false 35 → 22 %); E26 met its rule but is superseded.
6. Dense notes (1 / s, `dense01`): makes schedule experiments free.
7. Runtime on the 5090 (H1–H5); test split (E12); own recordings (E11).
8. E27 answered offline (dense notes): more calls add ≈ 2 points of lift and jumpiness; the cap stays.
9. 3D position (Notes/20, E28 pilot): HoloLens head pose identifies fixtures (drawers) but not carried things; fixtures-only veto parked: E21c left no drawer errors.

## Change log

- 2026-11-13: created (v1) from E03–E24, the author's reviews and Notes/17–18.
- 2026-11-13 (night): observer decided after E23; anchoring adopted provisionally (E21 arm B).
- 2026-11-13: E21c adopted (`anchor_names2`); E27 cap kept; E28 parked.
- 2026-11-15: E29 local reader kept as a screen, not the reference; E30 identity questions; local
  judge adopted for relative precision.
- 2026-11-16: E36 claims memory adopted; MiniCPM-V 1B out; observer = `verb_list` (E37a); item lists
  not adopted (E33).
- 2026-11-16 (later): K2 v2 measured together; `claims_min_support` stays 1; E36b per-claim judge queued.
- 2026-11-16 (afternoon): E32b token confidence no signal (not adopted); observer deterministic at temperature 0; E38 food-line fix queued ("none visible" = 83 % of food errors).
- 2026-11-16 (16:00): E36b: claims memory kept on both lines (later claims truer); claim-level food truth 76 %.
- 2026-11-16 (evening): E38 adopted (observer `food_any`); K2 v3 = food_any + anchor_names2 + claims; registry pointer stripped from food lines.
- 2026-11-16 (late): E37d 2×2 grid not adopted (loses brief actions; recall lift +26 → +16); E34 queued.
- 2026-11-17: E34: the menu costs food truth (77 vs 83 %); E30b identity by code; E34b (no menu, code matcher) queued.
- 2026-11-17 (morning): E34b not adopted: without the menu the Thing line still costs food truth (77 %) and identity falls (71 %, 3 / 11 different); K2 v3 stays; identity beyond the menu needs appearance (E35).
- 2026-11-17 (08:00): E34c split observer (Food + Action without the menu, Thing with it): understanding 50 vs 46 %, under the bar; kept as the deployment option (food 83 %, identity 90 %, 2 calls per frame). E35 parked. K2 experiments closed for now; Fusion research next.
- 2026-11-17: Fusion research started (`Notes/22`); FU1: K2 v3's wrong K1 evidence persists 30 % (base 6 %), 3-of-4 accumulation → 0.43 spurious conflicts / 10 min.
- 2026-11-17 (afternoon): FU2 / FU3 / FU3b (Fusion side, no K2 change): K2's notes match K1 steps with 41 %
  precision per call (per channel) and are silent on most K1 time; a 32 s fixed-lag REQUIRES tracker
  over a local LLM matcher gets the step right on 43 % of K1-step calls. What would help K2's side most:
  notes that name the step's verb and food more often (the missing verb, E37).
- 2026-11-17 (evening): FU4: with K2 v3's labels, synthetic order / omission deviations are found 42 % of the time
  at the false-alert budget (precision 33 %); with perfect labels 99 %. K2's evidence, not Fusion's logic, is the
  limit for recipe-order alerts; FU6 will say how much better K2 must be.
- 2026-11-17 (night): FU6 / FU6b: **requirement on K2 from Fusion**: during a K1 step, name its verb and food on
  ≥ 75 % of calls (K2 v3: 36 %); elsewhere, a K1-looking note on ≤ 4 % of calls (K2 v3: 7 %). Open item:
  the missing verb (E37, `Notes/21` §8) is the K2 change that would move this most.
- 2026-11-17 (night): FU7: a steady memory or an idle note is not a sign of a break (inside a gold step as often
  as chance); K2 does not provide interruptibility. The light model's boundary score (E15) is the candidate.
- 2026-11-17 (night): FU8: K2's food line, given to a wording model as context, pulls it off the instruction
  ("pour the yellow curry…"); Fusion's alert text uses K1's template, K2's notes only as evidence.
- 2026-11-18: K2 reopened for the week plan (author: free rein, Mac only). FU9: the light model's per-second head is a better step sensor than the observer's notes (56 vs 43 %); E40: whole-frame drift does not see doneness; E39 (verb head without the egg recipes) and E43a (streaming observer: Qwen3.5 is a hybrid with a recurrent state, mlx-vlm caches chat turns) queued. K2 v3 unchanged until a rule is met.
- 2026-11-18: E39: the light model's verbs transfer across CaptainCook4D recipes except the recipe-specific ones (crack 0 %); rule missed by 2 points of top-3, so E39c (hints) was not run. K2 v3 unchanged.
- 2026-11-18: E43a: a streaming observer (each call a chat turn that keeps the last 1–3 frames and answers) names fewer verbs (70 vs 75 %) and costs 4.8 s per call on the Mac; context from the observer's own earlier answers is repeated, not used. K2 v3 unchanged.
- 2026-11-18: E44c (1) (author: "use the encoder of the model we use?"): a head on the observer's own vision features tracks 55 % of step calls right with only 7 % false steps (SigLIP 2: 61 / 11 %); rule missed by 3 points. Costs ≈ 0.7 s of the 4 s cycle at 1 fps.
- 2026-11-18: E44c (2): with Qwen3-VL-Embedding-2B, the author's RAG idea works as a step sensor — K1 steps indexed offline as example frames plus 'nothing of the recipe' frames, nearest by cosine, no trained classifier: 47.8 % of step calls right, 2.5 % false steps (K2 words 43 / 18 %). Pending the author's blind check (e44c_review.html); trained head on it 57.5 % (not better than SigLIP 2).
- 2026-11-18: E41: hand-region crops (fixed lower box; OWLv2 hand box, 0.66 s per frame) add nothing to the step head (best 55.5 vs 55.7 %; bar 58.7 %); not adopted.
- 2026-11-18: E40b: cropping to the pan does not reveal doneness — the crop's drift trends less than the whole frame's (ρ 0.24 vs 0.59) and its colour has no direction. Doneness has no pixel sensor on CaptainCook4D with frozen encoders; time since the pour is the only cue.
- 2026-11-19: E48: asking SigLIP 2 "raw egg" vs "cooked egg" on the pan crop (after T185) trends no better than the whole frame (ρ 0.46 vs 0.50). Doneness from frozen encoders is closed for this data.
- 2026-11-19: E50: removing "ACTION: none." lines from K2's memory costs the `now` questions 10 points (+2 overall, within noise). The empty notes tell the reader nothing is happening; without them it answers from a stale earlier action. Memory unchanged.
- 2026-11-19: E61: K2's observer and the live SigLIP 2 + DINOv2 pair on one Mac GPU: observer calls +39 % (2.2 → 3.0 s), encoder p95 1.05 s (rule not met). Both still fit their budgets (call p95 3.7 s < 4 s interval; no encoder frame a second late), so the prototype can run both; the replay was denser than live.
- 2026-11-19: E62: first paced live prototype (`k2/scripts/proto_live.py`): the step tracker gives exactly the offline calls (100 % of 300 s), with the observer alongside. Delays: step ≤ 1.4 s old (p95 1.34 s), observer notes 4–5 s old (p95 4.7 s); pre-set limits (1.0 / 4.0 s) not met.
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
- 2026-11-18: E42: a probe on the 4B's hidden states flags false actions (AUROC 0.74), but a probe on the note's words alone does as well (0.75) and within one verb nothing is left: the observer does not 'know' when it misread a frame (as E32b). Not adopted.
