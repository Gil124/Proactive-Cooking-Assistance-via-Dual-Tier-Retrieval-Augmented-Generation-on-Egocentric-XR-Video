# K2 — TODO, Concerns, and Status

Living document. Update it in the same commit as the change it describes.
Plan: [`../Notes/11-k2-plan.md`](../Notes/11-k2-plan.md) · Eval protocol:
[`../Notes/12-k2-evaluation.md`](../Notes/12-k2-evaluation.md) · Candidates:
[`../Notes/13-k2-model-candidates.md`](../Notes/13-k2-model-candidates.md) · Experiments:
[`EXPERIMENTS.md`](EXPERIMENTS.md) · Changes: [`CHANGELOG.md`](CHANGELOG.md)

Status legend: `[ ]` open · `[~]` partially done · `[x]` done and verified

---

## Week plan (2026-11-17 →, author: "free liberty to test all your theories"; K2 reopened)

Mac only (M4, 16 GB), designed as if no stronger hardware existed (author, 2026-11-17). No API.
One GPU job at a time; dev only; every rule fixed in `EXPERIMENTS.md` before the run.

- [x] **FU9** soft evidence: tracking rule met with DINOv2 (56 vs 43 % right, 8 % false steps), not EUPE (50 %);
      detection not (16–34 % recall at 0.04–0.8 / 10 min). **FU9c** joint with K2 words: +0–2 (words add little).
      Blind author page `results/fusion/fu9_review.html` (41 clips)
- [x] **E39** verb head trained on the other CaptainCook4D recipes: not met narrowly (top-1 44 %, top-3 78 % < 80 %;
      crack 0 %) → **E39c** not run. **FU9b** (FU9 with this head): not met (37 % right, 45 % false steps)
- [x] **E40** doneness as whole-frame drift: not met (drift flat inside the cook step; jumps at plating)
- [x] **E46** causal TCN step head: not met on the tracker (57.9 vs 60.6 %), but per-second argmax 53 → 62 %;
      TCN argmax alone (online, no tracker) 62.7 % right / 15.4 % false (not pre-registered)
- [x] **E46c** cross-recipe check of the TCN: not met (+ 14.2 and + 4.2 points; bar + 5 both ways) → E46b dropped
- [x] **E47** TCN pretrained on 203 other-recipe recordings (EUPE): not met (+ 2.9 / − 1.3) → E47b not run
- [x] **E48** doneness from raw / cooked prompts on the pan crop (T185): not met (ρ 0.46 vs whole frame 0.50)
- [x] **E49** VidParse-style anchored DINOv2 patch features: not met, worse (47.0 vs 55.7 %); E49b not run
- [x] **E56** fusion at matched false steps: **met** — late fusion + γ 69.9 % (339 / 485) at 12.2 % false steps vs SigLIP 2 + γ 57.3 %; blind page `results/fusion/e56_review.html` awaiting the author
- [x] **E56b** online at matched false steps: **met** — late fusion + γ 54.4 % at 8.2 % false steps vs 47.4 % (SigLIP 2 + γ 45.6 %); blind page `results/fusion/e56b_review.html`
- [x] **E58** earlier heads at matched false steps: no candidate (TCN, pooling, single heads); retrieval heads not matchable on the grid
- [x] **E58b** retrieval heads at matched false steps: no candidate — retrieval cannot tell step from non-step moments (RAG head 18 % right at 13 % false)
- [x] **E61** live pair + observer on one GPU: not met as ruled (observer +39 %, encoder p95 1045 ms); both still within budget (call p95 3.7 s < 4 s; no frame > 1 s late)
- [x] **E96** V-JEPA 2.1 / C-RADIOv4 as step heads (author's reading list): V-JEPA not a candidate (33.4 % online vs SigLIP 2 47.4 %); C-RADIOv4 46.4 %, too slow to join the live tracker
- [x] **E98** *when* ceiling: reader reaches 32 % of a loose ceiling; step-log lines near the gold start for 40.5 % of questions
- [x] **E99** *when* from the step log by rule: not met (−6.3); 7 phases are coarser than the questions' sub-steps
- [ ] **E100** fine (sub-step) step log: stage A **met** (*when* by rule 32.4 vs 21.6 %, +10.8 [+2.7, +18.9]); blind page `results/understanding/e100_review.html`; stage B **met** (memory +9.7 [+7.1, +12.4] objective without presence; *when* 34.2 vs 21.6 %, order 80.4 vs 67.0 %); blind page `e100s_review.html`
- [x] **E100b** fine step log from three fused heads: **met** — 37.8 % within 10 s (+5.4 over E100; +16.2 [+8.2, +24.1] over the reader); blind page `results/understanding/e100b_review.html`
- [ ] **Author:** blind checks `results/understanding/e100_review.html`, `e100b_review.html`, `e100s_review.html`, `e100c_review.html`, `e102_review.html`, `e107_review.html`, `e108_review.html` (E100 / E100b / stage B / E100c start times; E102 *now* answers)
- [x] **E104** zero-shot fine step log (step texts ↔ frames, no recordings of the recipe; P5): **not met** — *when* by rule +1.8 [−3.7, +7.1]; per-second 31.3 %, *now* exact 37.3 % (trained 51.5 / 57.8 %)
- [x] **E106** K2 v4 candidate (fine log in the live memory; *now* and *when* by rule, reader for the rest): **met** — understanding 61.4 vs 54.6 % (+6.8 [+5.1, +8.5]; mostly *now*, judged), +19.1 over K2 v3 live; prototype pending the author's blind checks
- [x] **E116** K2 v4 on one model (4B reader too; CPU): **met** — 62.7 vs 62.9 % (−0.2 [−2.1, +1.6]); one 4B model suffices
- [x] **E115** latency of K2 v4's looks on the Mac: **met** — error look 2.5 s, *when* look 1.4 s median; 3.8 GB peak (4B)
- [x] **E135** E133's scan under a third wording: **not met** — +2.7 [+0.0, +7.2]; one of three: the scan is not adopted
- [x] **FU13b** FU13 under E126's wording: **not met** — 24 of 32 true kept (75 %), 0.17 false / 10 min
- [x] **E169** the longest-segment order rule on four step logs (CPU): **not met** — three heads +5.4 [+1.8, +9.8] (centred = causal shifted, not independent); SigLIP 2 alone +2.7, +1.8 (intervals include 0)
- [x] **E170 / E170b / E170c** *when*: the first segment checked by a look, else the next (`scripts/e170_when_verify.py`, `queue_week103.sh`): **not met** — −0.9 [−6.2, +4.5], +2.7 [−1.9, +8.0], +2.7 [−2.7, +8.9]
- [x] **E171 / E171b / E171c** *when*: a rejected first segment → retrieve-then-look (`scripts/e171_when_reject_retrieve.py`, `queue_week104.sh`): **not met** — −1.8 [−6.3, +2.7], −2.7 [−7.1, +1.8], −0.9 [−5.5, +3.6]
- [x] **E172 / E172b / E172c** the error look scored by first-token P(yes), held-out threshold (`scripts/e172_error_pyes.py`, `queue_week105.sh`; T211): **not met** — +1.1 [−7.4, +9.6], +0.0, +6.4 [+0.0, +12.7]; by-product: E119's drop was reply format (first word: 61.7 %)
- [x] **E173 / E173b / E173c** done vs annotated-missing recipe steps by first-token P(yes) (`scripts/e173_missing_pyes.py`, `queue_week106.sh`): **not met** (1 of 3) — 69.0 %, 80.2 % [65.9, 90.0] met, 51.8 %; prior stands
- [x] **FU16 / FU16b / FU16c** FU13's omission-alert look by first-token P(yes), held-out threshold (`scripts/fusion/fu16_alert_pyes.py`, `queue_week107.sh`): met 2 of 3 (true kept 81 / 69 / 81 %, 0.22 / 0.26 / 0.13 false per 10 min); adopted; blind page `fu16_review.html`
- [x] **E174** past K2 decisions re-scored against the author's onsets (`scripts/e174_onset_rescore.py`; CPU): not supported / log tracks onsets / gate within noise
- [x] **E175** *when* by a recipe-free matching rule on the ACTION log (`scripts/e175_when_match.py`; CPU): not met (6 vs 9 of 26 within 10 s)
- [x] **E176** the *now* judges against the author's E102 ticks; Gemma 4 E4B as an other-family judge (`scripts/e176_judge_check.py`, `queue_week108.sh`): not met (κ 0.51 vs the 9B's 0.59); ranking holds (+37.3)
- [x] **E177** note-truth judges against the author's 56 labels; Gemma 4 E4B as an other-family judge (`scripts/e177_note_judge_check.py`, `queue_week109.sh`): not met (κ 0.29 vs 0.22; all judges weak on correct vs partly)
- [x] **E184** an image embedding per thing (anchoring) against the author's 89 link labels (`scripts/e184_anchor_embedding.py`): met (AUROC 0.87; with the storage rule wrong links blocked 7 → 9 of 11, right kept 74 → 70 of 78)
- [x] **E183** withdrawn before running: superseded by E185 (2B vs 4B on HD-EPIC)
- [x] **E185** K2 on HD-EPIC: 2B vs 4B, clock vs gate, delay: (a) not met, the 4B stays (2B −0.029 F1 at 3 s, −0.040 … −0.019); (b) the clock stays (gate −0.018, −0.029 … −0.006); delay 4B +2.4 s, 2B +1.4 s
- [x] **E187** smaller images per look: not met (320: −14 %, 224: −19 % time; 25 % needed); 448 stays
- [x] **E188** where a look's time goes: reading 77 %, writing 18 % (448); next: reuse the fixed text
- [x] **E189** reuse the fixed prompt text: not met (−28 % time; F1 −0.012, −0.033 … +0.010)
- [x] **E190** reused instructions + format restated: not met (−22 % time, 25 % needed; F1 +0.005, −0.007 … +0.017)
- [ ] Ask the author: one more speed test (E190's prompt at 320 × 320) or stop the speed series here?
- [x] **E192** which rule picks the right moments (moment rules alone): not met; motion stop finds starts (+6 points) but looks in bursts
- [x] **E193** moments plus spreading: not met by a hair (hazard + novelty: starts +3.2 points, steps lower end −0.058 vs −0.05)
- [x] **E194** hand-oriented signals: no candidate inside P03 (P04 not touched)
- [x] **E195** grid looks nudged toward stop moments: not met (no effect)
- [x] **E196** the 3 s minimum event confounded denser looks: met (every 2 s, no minimum: F1 0.183 vs clock 0.146)
- [x] **E197** dense looks end to end with the fast prompt: met (F1 0.172 vs K2 v3 0.139, +0.039; 1.83 s per look; the rate is the lever)
- [x] **E198** skip dense looks when the view has not changed: met narrowly at 50 % saved (+0.010) but steps seen 71 vs 90 %; 25 % saved nearly free
- [x] **E199** look whenever free, live, signals beside: met (F1 0.174; above chance +0.022; signals 2 ms/frame)
- [x] **E200** skip rule plus a 4 s longest gap: met (30 % fewer looks, coverage held; small gain over even dropping)
- [x] **E201** where K2 loses actions: the observer (75 %); take / put never named
- [x] **E202** take / put from hand-thing changes: met by the rule, nothing above chance; rules now use F1 above chance
- [x] **E203** two frames per look: not met narrowly (+0.009 above chance, −0.001 … +0.018)
- [x] **E204** two frames + motion verbs defined: met (+0.032 above chance over E203, +0.024 … +0.041; F1 0.268)
- [x] **E205** two rewordings of the definitions: met, 3 of 3 wordings
- [x] **E206** one frame + definitions: the second frame is needed (+0.027, +0.012 … +0.042)
- [x] **E207** the proposed look live: met (above chance 0.135 vs 0.092 live one frame, 0.067 K2 v3)
- [x] **E208** Hands line before the verb: aborted (2.20 s per look over 14 videos > 2.0 s)
- [x] **E209** the 2B in K2's newest form, live: worse (−0.029 whenever free, −0.020 at equal GPU share); the 4B stays
- [x] Research: keep the results with less computing (`results/understanding/e210_compute_research.md`)
- [x] **E210** two frames as one 2-frame clip: not met (17 % faster, −0.049 above chance; below one frame)
- [x] **E211** where the look's time goes: vision 12 %, reading 51 %, writing 37 %
- [x] **E212** the 4B writing with its own MTP head: not met (80.9 % identical answers, 5.2 % faster)
- [x] **E213** cascade, the 2B first, the 4B on its least sure 30 %: not met narrowly (84 % compute, −0.015, lower end −0.030)
- [x] **E214** skip rule on the proposed look: not met at 3 s vs evenly; equal to all looks with 70 % of them
- [x] **E215** proposed look live with the skip rule: not met narrowly (62 % GPU, −0.020, lower end −0.035); the lighter setting
- [x] **E223** V-JEPA 2 as take / put specialist: met (+0.040 at 3 s, +0.029 … +0.052)
- [x] **E225** the same with other wordings and observers: met (3 of 3 wordings, 2 of 2 observers)
- [ ] **E226** the 4B and V-JEPA 2 live on one GPU: running (`queue_week145.sh`)
- [ ] Blind page for the author: takes / puts with and without V-JEPA 2 (after E226)
- [ ] Author: request access to Meta's EgoProactive dataset (`Notes/27`): Ray-Ban Meta cooking sessions with skipped steps
- [ ] Author: Meta developer verification for the glasses' camera (`Notes/27` §4); which phone (iPhone or Android)?
- [ ] Phone app that relays the glasses' frames to `scripts/live_glasses.py` and speaks its lines
- [ ] **E224** Qwen3.8 27B at 2 bits as observer: stopped by a GPU timeout after 2 of 10 videos; resumes after E226 (`queue_week146.sh`)
- [ ] After E224: does a 2-bit Muse Glimmer 1.5 30B load on the 16 GB Mac, and how long is a look (`Notes/27` §1)? A full test belongs on the 5090
- [ ] Compare the alert results with a timer that never looks at the video (`Notes/27` §2)
- [x] **E222** closing audit: the observer is the biggest bottleneck (+0.283 with perfect verbs); a 9B is no better (−0.026)
- [x] **E216** swapping the observer: met, the newest look helps both swapped observers
- [x] **E220** hand zoom: not met (−0.007 at 3 s; 2.47 s a look)
- [x] **E221** yes / no take / put: not met (−0.027 at 3 s; more puts named but poorly placed, AUROC 0.63 to 0.65)
- [x] **E217** look back: not met (−0.006 at 3 s, worse at 1 s); two views 1 s apart stay
- [x] **E218** learned gate: not met (equal to the hand rule, −0.002); the hand rule stays
- [x] **E219** E208's 14 videos: the hands' take / put lowers F1 above chance (−0.028); E208 not finished
- [x] Fusion: FU30 not met (wider window, 1 of 3); four fixes for the wrong yeses failed; FU19 is the 4B's limit and stays
- [ ] Agent (low priority, +4 points in AG03): a denser boundary rule, fitted on P03 and confirmed on P04 (participant split declared in its plan)
- [ ] Agent: author decisions in `Notes/26` "for the author" (voice yes / no reply in the first test; false-alert budget for audio)
- [ ] Author: tick the AG04 review page (`k2/results/agent/ag04_review.html`); decide whether the cook can answer by voice in the first test, and the cost ratio / budget for spoken hints (`Notes/26` "For the author")
- [ ] Author: set the pan-check delay for the egg test (design value 180 s; K1 "Cook eggs" says 60 s)
- [ ] Author: study proposals in `Notes/26` "For the author" (evening): a directive step-by-step baseline, and errors when cooking unassisted a week later as the primary outcome
- [ ] Agent: an off-heat signal would let a timer become a real alarm (none today)
- [x] Fusion: FU22 not met (s 0.644 → 0.665; more precise: wrong step 0.357 → 0.235, q 0.069 → 0.043); the fine step log stays Fusion's step sensor; no new K2 work requested
- [x] Fusion: FU24 met by the letter, not adopted (shuffled offsets pass as often, p ≈ 0.06); FU19 stays the confirming look
- [x] Fusion: FU25 not met (0 of 3; worse than yes / no); FU19 stays the confirming look; both fixes for its confident wrong yeses (FU24, FU25) failed
- [x] Fusion: FU29 not met (seen twice: same trade-off); three fixes for the confident wrong yeses failed (FU24, FU25, FU29); FU19 stays
- [x] Fusion: FU27 not met (error alerts by P(yes) at chance, 0 of 3); unprompted error alerts stay out of Fusion
- [ ] Author: choose the spoken false-alert budget (about 1.8 per hour at 84 % of true omissions, or 0.8 per hour at 66 %)
- [ ] Author: FU16 blind page `results/fusion/fu16_review.html` (12 clips) still waiting
- [ ] Author: K1 version bump to make the egg recipes' steps atomic (crack as its own node in continente, recipe_tin_eats, the_kitchn, tudo_gostoso; continente's REQUIRES edges and a separate "pour eggs into pan"), so Fusion's branch-aware alerts are exact
- [ ] Next for less computing: verb scored from next-token probabilities (and a confidence); then a 2B→4B cascade; energy per look needs `sudo powermetrics` (author)
- [ ] Blind review page for the motion-verb gain; then the memory stage
- [ ] Author: adopt two frames + motion-verb definitions as the observer prompt (E204 / E205)?
- [ ] Author: adopt looks whenever free with E190's prompt (E197 / E199)?
- [ ] Author: express K2's minimum event in looks, not seconds (E196)?
- [x] **E191** does the schedule look while things happen (author: the gate must have high recall): not met; the gate sees fewer 2 to 5 s actions than even spacing with the same budget (57 vs 60 %; clock 73 %)
- [x] **E186** e-means running average for each thing's appearance: not met (0.86 vs mean 0.87)
- [x] **E182** observer models re-compared under the final K2 v3 setup (2B vs 4B; 8B dropped before its run): met (2B 44.8 vs 4B 45.0 %, −0.3 [−2.3, +1.6]; 1.30 vs 2.54 s per look); the 2B replaces the 4B, pending E185 (a); reversed by E185 (4B stays)
- [ ] **Author**: blind page `results/understanding/e182_review.html` (2B vs 4B memory, 28 moments)
- [x] **E181** E179 repeated: run-to-run noise of a live K2 run (`scripts/e181_repeat.py`, `queue_week113.sh`): met (repeat 14 vs 12 / 33 at 5 s; 8 onsets flip between runs → gap to E178 is noise)
- [x] **E180** the 9B reads K2-alone's live log (E179) vs E178 (`scripts/e180_read_k2only.py`, `queue_week112.sh`): met (understanding 43.7 vs 44.2 %; *when* vs onsets 8 vs 9 / 26)
- [x] **E179** K2 alone, live (observer every 4 s, no tracker / encoders): does it keep up with the wall clock? (`scripts/e179_live_k2only.py`, `queue_week111.sh`): met (note delay p95 ≤ 3.8 s on every video; L1 5 s 12 vs 15 / 33; written within 10 s of the onset 12 vs 0)
- [x] **E178** recipe-free live K2 memory (observer every 4 s, no step track) vs the recipe-free simulation (`scripts/e178_live_free.py`, `queue_week110.sh`): met on content (L1 5 s 15 vs 17 / 33; understanding −0.9); not real-time on the Mac (lag up to 15 min)
- [ ] **Protocol (author 2026-11-25)**: K2 recipe-free (L1 log vs onsets, L2 reader on oracle log, L3 system); Fusion ablation F0 / F1 / shuffled / oracle; dataset pick (HD-EPIC recommended) — waiting for the author
- [x] **E168** do the retrieved looks tell a done recipe step from one annotated missing (18)? **not met** — balanced 63.9 / 66.3 / 69.4 %; presence should use the recipe prior (K2 v4 69.1 %)
- [x] **E167** *now* by rule: a time between segments takes the next segment if it starts within 12 s: **not met** — +1.6 [−2.6, +6.0] (judged); exact 60.9 vs 57.8 %
- [x] **E166 / E166b / E166c** the error look on the 12 s after the step (its effects; AEM): **not met** — −1.1, −10.6, −2.1
- [ ] **Author:** blind check `results/understanding/e164_review.html`; decide whether presence should use the looks or simply the recipe prior (yes for recipe steps the log missed: 17 / 20 without looks)
- [x] **E165** K2 v4 + E164 (CPU): **met** — 69.4 vs 67.7 % (+1.7 [+0.7, +3.0]); yes-for-all reference 69.1 %
- [x] **E164 / E164b / E164c** *presence* for the recipe's own steps the log lacks, by retrieve-then-look: **met, 3 of 3** (+8.6, +7.1, +9.3) — but yes-for-all gives +7.1 without looks
- [ ] **Author:** blind check `results/understanding/e162_review.html` (E162b: is each step happening at its longest segment's start?)
- [x] **E163** K2 v4 + E162b's order answers (CPU): **met** — 67.7 vs 64.9 % (+2.9 [+0.9, +5.4]); the K2 v4 candidate
- [x] **E162** *order* with logged steps dated by their longest segment (CPU): (a) **not met** +0.9; (b) **met** — 93.8 vs 87.5 % (+6.2 [+1.8, +11.6]) answering both-logged questions too
- [x] **E161** retrieve-then-look over both retrievers' windows: **met** (*when* 2 of 3, = Qwen alone; *order* 3 of 3); K2 v4 numbers unchanged
- [x] **E160** retrieve-then-look with SigLIP 2 as the retriever: **not met (1 of 2)** — *order* +9.8 [+2.7, +18.8] met; *when* +1.8 [−1.8, +5.4] not
- [ ] **Author:** blind check `results/understanding/e158_review.html` (E158: is the missing step happening where the look dated it?)
- [x] **E159** K2 v4 + E158's dated order (CPU): **met** — 66.5 vs 64.9 % (+1.6 [+0.2, +3.4]); the K2 v4 candidate
- [x] **E158 / E158b / E158c** *order* where the log lacks a step, dated by retrieve-then-look: **met on 2 of 3** — 87.5 vs 79.5 % (+8.0 [+0.9, +17.0]); E158c +7.1; E158b +6.2 [+0.0, +15.2]
- [x] **E157** *when* from the best-matching segment — withdrawn before running (stub: the segment alone 23.4 % vs first 27.9 %)
- [x] **E156 / E156b / E156c** the error look on a retrieved window where the log lacks the step: **not met** — +5.3 [−0.8, +11.8]; −1.1; +3.2
- [ ] **Author:** blind check `results/understanding/e154_review.html` (E154: start times, reader vs retrieved looks vs annotation)
- [x] **E155** K2 v4 + E154's retrieved looks (CPU): **met** — 64.9 vs 64.1 % (+0.7 [+0.2, +1.4]); the K2 v4 candidate
- [x] **E154 / E154b / E154c** *when* where the log lacks the step: 5 windows retrieved by embedding, then the 4B looks: **met on 2 of 3 wordings** — 5 / 33 vs 1 / 33 (+3.6 [+0.9, +6.3]); E154b +2.7 [+0.0, +5.4]; adopted
- [x] **E153** the error look over the step's longest segment: **not met** — 60.6 vs 57.4 % balanced (+3.2 [−1.6, +10.0])
- [x] **E152** *when* from the step's longest segment, not its first (with E125's onset look): **not met** — 38.7 vs 34.2 % (+4.5 [−0.9, +9.9])
- [x] **E151** the live reader's cut replies read for their choice (CPU): **not met by the letter** — +0.8 [−1.2, +3.2] (bound passed on the gain side); short limit + parse proposed for the live reader (author's call)
- [x] **FU13c / FU15c** the omission look under a third wording: **not met** — 66 % / 69 % of true alerts kept; the look is not adopted
- [x] **FU15 / FU15b** the omission look without the 12 s before the alert: **not met** — FU15b 78 %, FU15 69 %
- [x] **FU14** FU13 with two yes windows needed to drop an alert: **not met** — 25 of 32 true kept (78 %), 0.17 false / 10 min
- [x] **FU13** FU12's omission alerts confirmed by a 4B look back at the video: **not met** — false alerts 1.43 → 0.04 / 10 min (precision 49 → 95 %), but 21 of 32 true alerts kept (66 %, rule 80 %)
- [x] **E150** *now* by rule at t + 4 s: **not met** — +4.3 [+0.0, +9.0] (judged); exact 61.5 vs 57.8 %
- [x] **E149** E147 with the batch read's reply limit (8,000 tokens): **not met, narrowly** — −0.4 [−3.2, +2.4]; no worse; 4 runaway replies (55–236 s) need a stop
- [x] **E148** the cost of the end-time order (E147 in start order): **not met** — 78.2 vs 82.9 % (−4.8 [−8.3, −1.2]): the order is not the cost
- [x] **E147** the live reader with mlx-vlm's own decoding: **not met** — 78.6 vs 82.9 % (−4.4 [−7.5, −1.6]); 18 of 252 replies cut at 120 tokens, unparsed (5.2 points)
- [x] **E146** the live reader on all 14 dev videos: **not met** — 78.2 vs 82.9 % (−4.8 [−7.9, −1.6]); latency holds
- [x] **E145** the decoding loop on the batch prompt's own tokens: **not met** — 79.6 % (94 % agreement): the loop's decoding changes some answers
- [x] **E144** E143's accuracy loss, order or joins? **unexplained** — once_end 68.5 %, once_start 74.1 % vs batch 85.2 %: the loop itself loses 11 points
- [x] **E143** a live reader for K2 v4 (incremental prefill, 4B): **met** on latency — appends ≤ 0.96 s per 30 s, answers median 2.9 s, 3.8 GB; but accuracy 74.1 vs 85.2 % (54 questions)
- [x] **E142** the *now* check under a second wording: **not met** — −11.5
- [x] **E141** *now* by rule checked by a 4B look: **not met** — 59.6 vs 62.4 % (−2.8)
- [x] **FU12** FU4's omission detector on the live fine log (CPU): **not met** — recall 93 % but 2.90 false alerts / 10 min, precision 15 % (oracle 0.85 / 52 %)
- [x] **E140** the live error look over all of the step's segments: **not met** — −1.1
- [x] **E139** K2 v4 with the error vote (CPU): **not met** — 64.6 % (+0.4 [−0.5, +1.5]); E108's single look stays
- [x] **E138** the live error look as the vote of three wordings (CPU): **met** — 59.6 % (+9.6 [+2.9, +17.6] vs reader)
- [x] **E137** *order* by rule from the fine log (CPU): **not met** — −1.8
- [x] **E134** E133's scan under a second wording: **not met** — +2.7 [+0.0, +7.2]
- [x] **E136** K2 v4 + the scan (CPU): **met** — 64.9 % (+0.7 [+0.2, +1.3]); not adopted yet (wordings; ~80 s of looks per question)
- [x] **E133** *when* where the live log lacks the step, a 4B scan: **met** — 5 / 33 vs 1 / 33 (+3.6 [+0.9, +6.3] of all 111); blind page e133_review
- [x] **E132** the onset look reaching back 24 s: **not met** — −3.6 against E125
- [x] **E131** E129 under E121's wording: **not met** — +1.1 [−4.0, +7.1]
- [x] **E130** the onset look on the centred (offline) log: **not met** — +3.6 there (vs +6.3 live): the lag does not account for all of E125's gain
- [x] **E129** the live error look over the moved window: **not met** — 55.3 vs 57.4 % (−2.1)
- [x] **E128** K2 v4 + the onset look (CPU): **met** — 64.1 % (+1.3 [+0.6, +2.0] over E110); K2 v4 candidate 64.1 %, pending the author's blind check (e125_review)
- [x] **E127** the onset look under a third wording: **met** — 34.2 % (+6.3 [+2.8, +9.8]); three of three wordings pass
- [x] **E126** the onset look under a second wording: **met** — 33.3 % (+5.4 [+2.7, +8.9]); with E125, two of three wordings pass
- [x] **E125** *when*: a 4B look moves the onset back before the log's first segment: **met** — 34.2 % vs 27.9 % (+6.3 [+2.8, +9.8]); blind page e125_review
- [x] **E124** E102's *now* gain under reworded judge instructions (9B): **met** — +32.9 [+23.5, +41.4]
- [x] **E123** the same for the 9B reader: **met** — 64.5 vs 62.9 % (+1.6 [+0.6, +2.5])
- [x] **E122** K2 v4's 4B reader under reworded instructions: **met** — 61.6 vs 62.7 % (−1.1 [−2.3, +0.0]); mostly order (−4.5)
- [x] **E121** the live error look under a third wording: **met** — 56.4 % (+6.4 [+1.3, +12.0] vs reader); 2 of 3 wordings: the error look stays in K2 v4
- [x] **E120** E107's error look (annotated window) under E119's wording: **met** — 67.0 % again (+17.0 [+9.1, +25.0])
- [x] **E119** E108's error look with a paraphrased prompt: **not met** — 47.9 % (−2.1 vs reader); E110's error look suspended, then reinstated by E121
- [x] **E118** unprompted error detection: a 4B look at each finished step of the live fine log: **not met** — 48.5 % balanced, precision 14.5 %
- [x] **E117** E113 replicated with the second reference video: **not met** — +6.4 again [−2.8, +16.7]; reference not adopted
- [x] **E114** *when*: choose among the fine log's segments of the step with a 4B look: **not met** — 33.3 vs 27.9 % (+5.4 [+0.0, +10.9])
- [x] **E113** error look with 3 reference frames of the step done correctly (another dev video): **not met** — 63.8 vs 57.4 % (+6.4 [−1.6, +16.4])
- [x] **E112** *now* by looking (4B picks the sub-step from the recipe's list): **not met** — exact 12.4 vs 57.8 % (−45.3); "none" 64 %
- [x] **E109b** E109 with a 64-token reply: **not met** — 42.6 % again; the 9B describes frames instead of answering (28 / 66); line closed
- [x] **E111** E108 with 12 frames instead of 6: **not met** — 55.3 vs 57.4 % (−2.1 [−7.3, +2.8])
- [x] **E110** K2 v4 + E108's error check (CPU): **met** — understanding 62.9 vs 61.4 % (+1.5 [+0.6, +2.4]; objective w/o presence +2.5 [+0.9, +4.0]); +20.6 over K2 v3 live
- [x] **E109** E108 with the 9B as the VLM: **not met** (−14.9), but 30 / 66 replies were cut before a yes / no (16 tokens); E109b repeats it
- [x] **E108** errors looked at over the live fine log's first segment of the step (no annotated window): **met** — balanced 57.4 vs 50.0 % (+7.4 [+2.8, +12.0]); blind page `results/understanding/e108_review.html`
- [x] **E107b** E107's text-only control (no frames): **met** — text only 51.1 % (says no 97 %); E107 − text +16.0 [+11.9, +20.4]
- [x] **E107** annotated errors looked at directly (4B VLM, 6 frames of the question's window; P1): **met** — balanced 67.0 % (+17.0 [+11.3, +23.9]); reader 50.0 %; blind page `results/understanding/e107_review.html`; pending E107b / E108
- [x] **E105** the live prototype's fine-log gain with the 4B reader (objective parts; P6): **met** — +7.8 [+3.0, +12.5]; 4B = 9B on the fine memory (−0.0 [−3.8, +3.6])
- [x] **E103** the fine step log's gain with the 4B reader (objective parts): **met** — +7.3 [+2.6, +12.2] (9B +9.7); 4B 6 points below the 9B on the fine memory
- [x] **E102** *now* by rule from the fine step log (no reader): **met** — 62.4 vs 31.4 % (+31.1 [+22.3, +40.7], judged; exact sub-step 57.8 %, objective); blind page `results/understanding/e102_review.html`
- [x] **E102b** E102 re-judged by the 4B: **met** — 66.8 vs 43.5 % (+23.3 [+13.5, +33.6], judged)
- [x] **E100c** fine step log in the live prototype's memory (three heads, causal decoding): **met** — +7.5 [+2.4, +12.5] objective without presence; understanding 54.6 vs 42.3 %; blind page `results/understanding/e100c_review.html`
- [x] **E101** live observer's running context: registry seeded from the dense run: **not met** — *now* +6.8 [−2.1, +15.1] (judged), understanding −0.2 [−3.1, +2.3]; P3 marked bound
- [x] **E97** live observer on the sharpest frame of the last 4 s (variance of the Laplacian; author's library): **not met** — *now* +5.6 [−0.6, +11.5] (judged), understanding +0.2 [−2.6, +3.4]
- [x] **E95** *now* answered from the lines at or before the asked time: **not met** on the simulation (−3.1 [−13.3, +6.6], judged); live +8.4 [+2.2, +14.9] (not the rule's arm)
- [x] **E95b** the E95 instruction on `e94_gate` (live schedule): **not met** — +0.3 [−11.4, +11.4]; E95's live gain does not replicate
- [x] **E94** live observer's frame: raw newest frame vs the settle gate's, replayed at live's note times: **not met** — gate − raw *now* +3.1 [−4.0, +10.1] (judged), understanding +0.3 [−2.3, +3.1]; replay reproduces live exactly (648 / 648 notes); next for P3: the observer's registry
- [x] **E93** live prototype on all 14 dev videos: **met, robustly** — live 42.3 % vs simulation 44.3 % (−1.9 [−3.9, −0.1]; bar −8); loss in *now* (judged) and *when*; timing met on all ten new videos
- [x] **E92** live prototype's memory (E75) under the leak-free protocol: **met** — live 44.9 % vs simulation 46.5 % (−1.6; rule −8); *when* is the part live loses (4 of 32 questions)
- [x] **E91** likelihood read: not met — presence has no signal in K2's memory (AUROC 0.49); error weak (0.59), no robust gain
- [x] **E90** "never unknown" for *now*: withdrawn before any answer (only 4 % of *now* answers are "unknown")
- [x] **E89** E88 on the sparse memory: **met** — *when* ±10 s 10.8 → 21.6 % (+10.8 [+5.4, +17.1]); step log's *when* gain under it +4.5 (not robust)
- [x] **E88** *when* with "never unknown": **met** — ±10 s 15.3 → 27.9 % (+12.6 [+6.4, +18.8]), answered 36 → 66 %, same accuracy when answered; adopted for *when*. Step log's *when* gain under it +6.3 (not robust). Blind page `results/understanding/e88_review.html`
- [x] **E87** retrieval by meaning (MiniLM): not met, worse than the full log (−2.6 [−4.7, −0.1]); retrieval line closed (E85–E87): full log stays the reference read
- [x] **E86** the 4B as the live question reader (retrieved): not met (objective −0.9 [−4.7, +2.9], bar −3; median 4.8 s per question, bar 3 s)
- [x] **E85** dual-tier retrieval read: not met, narrowly (−1.2 [−3.6, +1.3]; bar −3), 2.8× faster; order −8.9, presence +6.4 (both robust); K2 v3 alone equal (−0.0)
- [x] **E84** dense memory's step-log gain, one question per call: not met (+2.1 [−0.4, +4.8]); robust parts *now* +9.0 (model-judged) and *when* +7.2 (objective). K2 v3 alone barely leaks (−0.8)
- [x] **E83** step-log gain without the leak: not met (+2.5 [−0.8, +6.3]); only *when* ±10 s robust (+6.3). **E70 restated**: its batched +10 was mostly the leak (order +35.7)
- [x] **E82** by-type read: not a stand-in (−3.03 vs one per call, bar 3; order falls to chance when batched together). Step-log gain by type only +1.7 (not robust) — E70's gain in doubt
- [x] **E81** one question per call: not met (44.0 vs 50.4 %, −6.4 robust). **Batched reading leaks answers across questions** (order / error questions quote present steps with times): presence recall 46 → 9 %. Caveat on every batched score since E29
- [x] **E80** 4B reader with thinking: not met — thinking ran past 16k tokens on 13 / 14 videos (no answers), ~13 min per batch; thinking stays off
- [x] **E79** 9B judges every reader: 4B not met narrowly (−5.3 [−11.2, +0.4]; its `now` 50.3 % self-judged vs 31.7 % by the 9B); blind page `results/understanding/e79_review.html` decides which judge is right
- [x] **E78** smaller reader: **met** for the 4B (objective −2.5 [−9.3, +4.1]; better dating, worse order, more false yes); 2B not usable (−24.5, says yes to 90 % of absent items)
- [x] **E77** K2's notes beside the step log: **met** (full − step only +21.3 [+15.8, +27.4]; − step + action +7.0, robust; − step + food + items +4.8, not); blind page `results/understanding/e77_review.html`
- [x] **E76** observer told the tracker's step: not met (with step log −2.5 [−7.8, +2.3]; without +2.6, not robust); the prototype keeps the plain prompt and the separate step log
- [x] **E75** end to end: memory from the live prototype's own output **met** (47.3 % vs simulation 50.1 %, 4 videos); live timing met on 2 / 4, missed narrowly on 2 (agreement 89.6 %, p95 1.54 s)
- [x] **E74** lag-32 s step log: not met (sparse −1.6, dense −2.0, not robust); the prototype keeps the online log
- [x] **E73** paired video bootstrap: E70's gains robust (dense +10.6 [+1.5, +22.4]; sparse +9.1 [+1.7, +17.6]; vs shifted dense +15.8); sparse + steps ≈ dense; E66 vs E65 not robust
- [x] **E72** second read: identical (local reader at temperature 0), uninformative; noise is across videos (E73)
- [x] **E71** shifted-times control: dense met (E70 − shifted +15.8; shifted below no steps), so the dense gain is timing; sparse +4.5, not decisive
- [x] **E70** tracker step log in K2's memory: **met** — sparse 38.4 → 47.5 % (when ±10 s 6 → 20 %); dense (reading) 45.8 → 56.4 %; blind page `results/understanding/e70_review.html` awaiting the author
- [x] **E69** E68's prototype on 22_2 and 16_40 (600 s): **met** on both (tracker p95 1.38 / 1.16 s, notes p95 4.6 / 4.8 s, agreement 94.5 / 98.5 %)
- [x] **E68** robust tracker that drops to the pair while the observer (at step changes) runs: **met** live on 16_3 (tracker p95 1.15 s, notes p95 4.4 s, 99.3 % same as offline)
- [x] **E67** robust tracker + triggered observer live: not met — faithful (100 %), backlog bounded (max 6.5 s), but tracker p95 5.3 s, notes p95 7.2 s
- [x] **E66** observer on the tracker's step changes at the 25 s budget: primary met by 0.4 (38.4 %, `now` 38.2 %); timing not restored (±10 s 6 % < 10 %)
- [x] **E65** sparse observer: not met — one note per 25 s: understanding 36 % (bar 38), `now` 36 %, *when* ±10 s 0 % (dense 46 / 46 / 19); per 12 s 44 / 40 / 5
- [x] **E64** three-head tracker live: alone met (p95 0.89 s, 100 % faithful); with the observer not real time (backlog 133 s after 5 min)
- [ ] Author decision: on the Mac, robust three-head tracker *or* K2's observer notes live (or the observer far sparser); see E62 / E64
- [x] **E63** video bootstrap: three heads − SigLIP 2 robust (online +8.9, +1.6 … +19.4); pair − SigLIP 2 not robust (−0.4 … +18.8); E59 − pair robust
- [x] **E62** paced live prototype: faithful (100 % same steps as offline), not within limits (tracker p95 1.34 s, note p95 4.7 s)
- [ ] Prototype latency: encoders every 2 s while the observer is busy, or observer every 5 s (pre-register; author: is 1.4 s acceptable?)
- [x] **E60** whether / which split at the pair's cost: not met (K1 phrases +1.2 online, +2.9 lagged; frames +0.4 / +2.7)
- [x] **E59** whether (pair) × which (pair · K1 example frames): not met by 0.9 (56.5 vs 57.4 % online); best so far (lag 32 70.1 % / 9.6 %) — named alternative for the final evaluation
- [x] **E57** cheap pair at matched false steps: **met** — SigLIP 2 + DINOv2 online 53.4 % (vs three heads 54.4 %) at 326 vs 878 ms / s
- [ ] Fusion candidate for K2 v4 / the prototype: three heads (E56) or E59 where the GPU allows (gain robust, E63); the SigLIP 2 + DINOv2 pair (E57) only as the fallback beside the observer (gain not robust); pending the author's E56 / E56b pages
- [x] **E55** local VLM verifies the tracker's least-sure 30 % of calls: not met (56.3 vs 60.6 %); "none" bias, step recall 33 %
- [x] **E54** late fusion of three heads: not met (61.0 %, false steps 7.8 %); agreement AUROC 0.75 ≈ tracker marginal 0.74 (not met)
- [x] **E53** self-training on the test video's own frames: not met (58.4 vs 60.6 %); pseudo-labels echo the tracker
- [x] **E52** Erlang step durations in the DAG tracker: not met (60.8 vs 60.6 %); the decoder is not the lever
- [x] **E51** segment-level evidence (VidParse decoding) on SigLIP 2: not met (57.7 vs 60.6 %; smooth5 60.4 %)
- [x] **E50** memory without "ACTION: none." segments: not met (+2 overall, `now` −10); memory unchanged
- [x] ~~**E46b**~~ dropped by E46c's rule (TCN not a final-test candidate)
- [x] **E45** three encoders concatenated for the step head: not met (61.2 vs 60.6 %, bar 63.6 %); false steps
      11.4 → 7.4 % (not pre-registered). Per-second linear heads plateau at 55–61 % right (E41, E44d, E45)
- [x] **E40b** pan-region drift (OWLv2 pan crop): not met — pan SigLIP 2 within-cook ρ 0.24 vs whole frame 0.59;
      colour has no direction. Doneness is not visible from frozen-encoder pixels here; elapsed time stays the cue
- [x] **FU10a** K1-lite (dataset step list + ingredients / utensils + task graph): rules not met (16 vs 10 %);
      the lists halve false steps (41 → 23 %); only 17 / 76 real order errors break the task graph
- [x] **FU10c** cross-recipe verb head as K1-lite's verb channel: not met (L3 25 % right but 63 % false steps)
- [x] **FU10b** reader with the recipe: not met (48 → 47 %); recipe-error questions at chance (reader says yes)
- [x] **E41** hand-crop features for the step head: not met. Frame + OWLv2 hand crop 55.5 % vs frame 55.7 % (bar 58.7 %);
      fixed lower box worse (49.5 %). Hand crop gives 3 points fewer false steps (not pre-registered). Not adopted
- [x] **E43a** streaming observer (4-turn episodes): not adopted — verb named 70 vs 75 %, lift +24 vs +26,
      median call 4.8 s (> 4 s). Cost cause: mlx-vlm re-prefills every frame when the new turn has an image
      (`mlx_vlm/generate/dispatch.py:969`); an append-only prefill would fix cost, not quality. E43b not run
- [x] **E44 / E44b** author's RAG idea (K1 steps embedded offline, frame matched to the nearest): zero-shot text
      35 % of 7 (chance 14 %) but not trackable; frame prototypes 62 % but no "other" model; rules not met.
      Reference: FU9 trained head on SigLIP 2 = 61 % right, 11 % false steps (best tracker so far, exploratory)
- [x] **E44c (1)** Qwen3.5 4B's own vision tower + FU9 head: 55 % right, 7 % false (rule ≥ 58 %, narrowly not met;
      fewest false steps so far); prototypes + `other` collapse again
- [x] **E44c (2)** Qwen3-VL-Embedding-2B: retrieval with frame + `other` prototypes **meets its rule** (47.8 % right,
      2.5 % false; words 43 / 18 %); zero-shot text 44 % of 7, not trackable; trained head 57.5 % (not met by 1 call)
- [x] **E44d** retrieval × trained head (geometric mean): 56.9 % right, 7.2 % false — not met (≤ 5 %); best detection yet
      (recall ≤ 60 s 36 %, precision 66 %), still under FU4's rule
- [x] **FU11** duration check for alerts (was the parent seen long enough? [T100, T96]): not met (25 % / 63 %); alerts sooner,
      same recall–precision curve — the per-second sensor, not the alert rule, is the limit
- [ ] **Author:** blind check `results/fusion/e44c_review.html` (E44c (2) retrieval tracker vs words)
- [x] **E42** hidden-state probe on the 4B: AUROC 0.74 for false actions, but the note's text alone gives 0.75 and
      within one verb there is no signal — word priors, not "knowing"; not adopted. By-product: "Action: none" always judged wrong
- [ ] **E43** streaming on the Mac: the 4B with a rolling multi-frame KV cache (sees the last few frames
      without recomputing them), or a ≤ 4B streaming video LLM with MLX weights; must fit 16 GB and the 4 s
      cycle. Literature done (T158–T162). Found 2026-11-17: Qwen3.5 is a hybrid — 3 of 4 layers Gated
      DeltaNet (fixed-size recurrent state, `ArraysCache`), every 4th full attention (`KVCache`), see
      mlx_vlm/models/qwen3_5/language.py. So a continuous context costs constant memory in the linear
      layers; only the full-attention KV needs a StreamingVLM-style sink + recent-window trim [T158]

## Weekend plan (2026-11-14 → 11-17, author away; `Notes/21`, `AUTHOR_REVIEW.md` §8)

No API. One GPU job at a time. When nothing promising is left: commit, then Fusion research.
- [x] **E29** local reader: ρ = 0.77, 73 % code-scored agreement → fails the rule; used as a screen (≥ 8 points = real, 91 % of pairs keep order)
- [x] local judge vs the 56 labels: exact 33 / 56 (Flash 27), true-vs-wrong 88 % → relative precision judge
- [~] per-run precision (local judge) for dev21c/_cl, dev24g/_cl, E33, E37 (`queue_weekend6.sh`) → F1, F0.5
- [x] **E30** identity: no items 0–17 %, dev21n 51 %, dev21c 74 % balanced accuracy (partly by construction)
- [~] **E31** recall done (memory names verb + food for ~26 % of steps; merging loses a third); precision: local judge queued
- [x] **E36** claims memory adopted: recall 26 → 33 %, understanding 43 → 50 % (dev21c), action wrong 25 → 22 %
- [x] **E37a** verb list adopted (lift +26, wrong 25 → 17 %); E37c not adopted (recipe prior, worse off-recipe)
- [x] **E37d** 2×2 grid: not adopted (action wrong 15 → 11 % but recall lift +26 → +16; loses brief add / heat / crack)
- [x] **E33** runs done: recall lift none +16 / own +24 / 60 +24 / 114 +18; understanding 43 / 45 / 51 / 45 % (only 60 at the screen line); anchoring unchanged; food precision 66 → 59–63 % → not adopted
- [x] **E32a** self-consistency filter: wrong 22 / 21 / 23 % (judge noise) → not adopted
- [x] **K2 v2 together** (dev37a_cl1 / _cl2): understanding 46 / 45 %, action wrong 10 / 11 %, identity 84 %; support stays 1
- [x] **E36b** (later claims truer: food wrong 6 vs 35 %; claims kept) judge each claim of a joined entry on its own (split on " / then: ", the entry's 3 frames; `queue_weekend11.sh`): is the claims memory a precision loss on food? (found by K2 v2 judge: action wrong 17 → 10 %, food correct 65 → 57 %)
- [x] **E32b** token confidence: AUROC 0.45 action, no flag; replication = word for word (observer deterministic)
- [x] **E38** food line not limited to pan / bowl: adopted (food correct 57 → 77 %, now 34 → 50 %)
- [x] **E38b** pointer stripped from the food line: no measurable change (food 77 %, understanding 46 %); kept
- [ ] **E32** other false-positive filters: k-of-n (offline, dense01), token confidence, SigLIP noun check, second look
- [ ] E33 SigLIP per-frame shortlist arm (only if a list is wanted for deployment)
- [x] **E34** anchoring costs food truth (83 vs 77 % without; understanding 51 vs 46 %)
- [x] **E30b** identity scored by code from the items track (validated: audited run 0 / 11 different); E38 not worse (90 vs 77 %)
- [x] **E34b** Thing line without the menu: not adopted (food 77 %, as with the menu; identity 71 %, 3 / 11 different); the food cost is the Thing line, the menu does identity work
- [x] **E34c** split observer: understanding 50 vs 46 % (+4, under the bar): not adopted; deployment option (food 83 %, identity 90 % at 2 calls per frame)
- [ ] **E35** online re-ID: exemplar bank + hold lock (AMEGO-style): parked 2026-11-17, only 11 "different" questions to judge it and 4 wrong links left (E21c); revisit if Fusion needs carried-object identity
- [x] Score dev21c, dev23f, dev26 with the local reader (screen only, E29): dev21c 43 %, dev23f (MiniCPM 1B) 29 % → out; dev26 39 % vs dev06b 40 % (tie); E26 note truth queued (`queue_weekend7.sh`)
- [~] Then: commit; Fusion research (K1 + K2 in theory, before deployment) — started 2026-11-17, `Notes/22-fusion-research.md`
  - [x] literature (T88–T155), K1 coverage check, design draft
  - [x] FU1 noise model: persistence 30 %, 3-of-4 → 0.43 / 10 min; contradictions do not separate errors (13 vs 9 %)
  - [x] FU2 matching: per channel (B) over one cosine (precision 41 vs 15 %); LLM tie-break +4 (not adopted); no arm ≥ 0.7 per call
  - [x] FU3 tracking prior: online priors +2 at most (evidence is the bottleneck); offline DAG 34–55 %
  - [x] FU4 synthetic deviations: not viable with K2 v3 (best: B 3-of-4, 42 % recall, 0.84 false / 10 min, precision 33 %); oracle 99 % / 0.06; DAG tracker forgives gaps → never alerts on K2 labels
  - [x] FU6 / FU6b noise sweep: rule met only at silence ≤ 0.25 and spurious ≤ 0.04 (K2 v3: 0.64 / 0.072) → the K2 requirement for recipe-order alerts; the gap is the missing verb
  - [x] FU7 pause waiting: K2 "pauses" are no better than chance at marking breaks (88 % inside steps); real breaks within 15 s for 34 % → show non-urgent suggestions at once, visually
  - [x] FU8 wording: template stays (Gemma 83 %, Qwen 92 % pass the code check, 60 % with the missing verb required); blind page for the author
  - [ ] Author: label FU8 wording (`results/fusion/fu8_review.html`, 75 cases × 3) → `AUTHOR_REVIEW.md`
  - [x] FU5a data check: by K1's rules 1 / 26 dev order errors and 0 / 11 missing steps are deviations → FU5 scope is the author's (Notes/22 §5 q1, q4)
  - [x] FU3b fixed lag: DAG + 32 s lag over the LLM matcher 43 vs 33 % (rule met); arm B fallback 33 %
  - [ ] FU5 H3 offline: waits for the author's reference decision (Notes/22 §5 q1, q4)
  - [x] Theoretical deployment write-up: `Notes/23-deployment.md` (what can and cannot alert; study options a / b / c)
  - [ ] Author: study design (a / b / c) and safety path scope (`Notes/23` §6–7)
  - [ ] Author: Fusion eval scope (K1-covered 43 % vs CaptainCook4D graphs), false-alert budget, K1 durations (`Notes/22` §5)

## A. Now

- [x] **E04**: scored (`results/runs/devall01/`); review videos rendered.
- [x] **E06** VLM at key moments vs clock: done. Gate forwards capped at 0.25/s (arm B) best;
      no cap (C) no better at 2.2 × calls. Qwen3.5 4B MLX 44 %.
- [x] **dev08f**: Qwen3.5 4B MLX + gate + `entities`: 35 % < 44 % default. Entities not
      adopted for the 4B.
- [~] **E08** understanding evaluation: result 1 done (`devall01`, 12 VLMs incl. Gemini 3.1
      Pro, 2026-11-12; `EXPERIMENTS.md`). Result 2 done: `entities` better on what for 9B/27B,
      worse on when, and worse overall on the 4B (dev08f). Next: timing fix (per-call times
      inside segments; per-item change marker), tested on the 4B default format.
- [x] Error layer per category (2026-11-12): technique / preparation ~10 %, measurement 2 %,
      temperature 0 %. K2 should write counts, amounts, heat settings as facts.
- [x] Gemini 3.1 Pro: all 14 dev videos, merged into `devall01` (2026-11-12).
- [x] **E08 run 4** (`calls` log): timing better (median 29 → 13 s), false yes worse, overall
      unchanged. Memory should keep evidence times + changed text only.
- [~] **E13–E17**: E13 / E14 / E14c done 2026-11-12, no improvement (36 / 39 / 39 % vs 42 %).
      E16 (onset refinement) deprioritised: timing is not the limit. Next E17 facts prompt.
- [x] Author labelled 56 E20 notes (91 % agreement true-ish; judge too strict) and ranked 16_17 (4B > 2B > Gemma E4B)
- [ ] E20 judge re-prompt to the author's standard, then standing metric; note truth per model (2B: tests the author's "more errors")
- [x] Outside benchmarks referenced and compared pair by pair (`Notes/18`)
- [x] Fill `Notes/18` Qwen3-VL 2B / 4B / 8B row (E23: partly agrees)
- [ ] Author decision: run K2 on a small HD-EPIC set (`Notes/18`, next step)?
- [ ] Change delay into `k2 eval` reports (now ad hoc; in `AUTHOR_REVIEW.md`)
- [x] **E21 anchored memory**: arm B (`dev21n`, names-only menu) adopted provisionally, 46 % vs 42 %
- [x] **Author**: E21 audit (88 % same; storage things are the errors)
- [x] E21c `dev21c`: duplicates 97 → 18, wrong audited links 11 → 4; `anchor_names2` adopted (provisional)
- [ ] E21 + E24: read `dev21c` (3 s rule built in) after the API reset
- [x] E27 offline from dense notes: no gain from more calls (reading dropped unless wanted)
- [x] CaptainCook4D HoloLens pose: 11 / 14 dev videos; E28 pilot: position helps fixtures only
- [-] E28 fixtures-only veto: parked, E21c left no drawer errors on the audited videos
- [ ] **Author (optional)**: audit `dev21c` revive joins (results/runs/dev21c/anchor/review.html)
- [ ] Remaining anchoring errors (carried look-alike containers): appearance re-ID only if Fusion needs it
- [x] **dense01** (4B every second) done; sanity vs dev06b in `results/schedule_explore.md`
- [-] **E22 dropped** (2026-11-12, author: leave experiments that don't make sense now): the 8B ties the 4B blind, is heavier, and its slowness was the memory rule (E24)
- [x] **E23 light challengers** screen: none beats the 4B; MiniCPM-V 1B promoted (`dev23f`, GPU queued; read after the API reset)
- [x] E18 closed: E18g 38 %, E18s 45 % (within noise of 42 %); not adopted
- [x] Author blind moment review `devall01/focus` (18 clips): Flash 1.39 > 8B 1.89 ≈ 4B 1.94 (`AUTHOR_REVIEW.md`)
- [x] **Author: blind page old vs new memory rule** (done: 3 s rule wins 15 / 18) `results/runs/dev24cmp/rules/moments.html` (18 clips, A/B)
- [x] **E24 memory rule**: gated 3-pass 45 vs 42 %, timing better on all counts → merge < 3 s adopted provisionally
- [x] (old) **E24 memory rule** (done, 3 s adopted) (pre-registered): rebuild `devall01` memory with shorter flicker merge / previous-note cosine; CPU + reader only, can run beside the GPU queue
- [ ] Blind moment page MiniCPM-V 1B vs 4B vs 8B if `dev23f` holds within 5 points (after the API reset)
- [ ] Read `dev26` with 2 more passes and run E20b note truth on it after the API reset (1 pass tonight)
- [x] **E15e run 2 (1 fps), E19**: done (EUPE decided; E19 in results/e19_cpu_cost.md) (`scripts/queue_fixes_e15e_e18.sh`)
- [ ] **E09** encoder track + VLM at events vs VLM alone (understanding layers); LaViLa
      narrator as a candidate (`Notes/13` N).
- [ ] **E07 / E08 by hand**: author ranks models on `results/runs/devall01/understanding/`.

## B. Author steps

- [x] **Approve the E15e / E18 / E19 queue** (approved 2026-11-12, queue launched) (`scripts/queue_after_e14.sh`): it installs the
      `light` extra and runs third-party model code (C-RADIOv4 `trust_remote_code`, EUPE and
      V-JEPA 2.1 via torch.hub / git clone from Meta's repos). Blocked by the permission check.

- [ ] **5090 access** (SSH host or login). Needed for Q3 latency, DART, VidOSC, Gemma 4 E4B
      in bf16 / bitsandbytes 4-bit.
- [ ] **Egg-state annotation** (Fusion phase, not K2): for Fusion's state rules and the
      Fusion-side probes.
- [ ] **Own Ray-Ban recordings** (plain scrambled eggs, deliberate burning, `t*`).
- [ ] Review `Notes/14-k2-dataset-choice.md` (thesis text) and the `04` revisions.

## C. To build

- [ ] Fetch CaptainCook4D `error_annotations.json` in `k2 fetch`; score "events that matter"
      (visually checkable categories) as detection (`Notes/15`).
- [ ] Memory-question layer: templated questions from gold, answered from K2 memory only,
      with time tolerance and validity windows (`Notes/15`, ProactEgoMem / EGOSTREAM style).
- [ ] Review K2 memory's segmentation rule (boundaries only modestly above chance, E04).

- [ ] Adapters: DART (CUDA/TensorRT), VidOSC (CUDA).
- [ ] Fusion-side probes (CLIP ⊕ DINOv2, SigLIP 2) once egg-state gold exists on dev.
- [ ] VLM scheduling on the gate's event-driven forwards (E06).
- [ ] Gated-replay option in `k2 eval` (E05).
- [ ] Annotation tool for egg state (`k2 annotate`), same format as `segments.csv`.

## D. Known limitations (state in the dissertation)

- Mac and OpenRouter runs give result quality only; latency comes from the 5090 (Notes/12).
- OpenRouter providers may serve a model at an unstated precision; provider recorded per call.
- Step starts stand in for key moments until egg-state transitions are annotated.
- Dev runs at 4 fps (Mac speed); the PIC capture rate is ~8 fps.
- CaptainCook4D: Indian-style scrambled eggs and a folded omelette, head-mounted GoPro, few
  burnt eggs (Notes/14 Limitations).
- Fusion alignment is a stand-in (text similarity / CLIP text); Fusion proper is its own phase.

## E. Open questions

- VLM call budget at key moments: event-driven only, or with a slower heartbeat?
- Does the settle gate hold on the Ray-Ban glasses (different head motion than a GoPro mount)?

## F. Done and verified

- [x] Evaluation spec (`Notes/12`), candidates (`Notes/13`), dataset choice (`Notes/14`).
- [x] CaptainCook4D egg recordings fetched (33), steps mapped, splits frozen by cook.
- [x] Benchmark: fetch, run, post (K2 memory + Fusion alignment), merge, render, eval,
      review, gate-eval. **15/15 tests pass.**
- [x] K2 / Fusion boundary implemented (E02).
- [x] Gate decision on dev (E03).
