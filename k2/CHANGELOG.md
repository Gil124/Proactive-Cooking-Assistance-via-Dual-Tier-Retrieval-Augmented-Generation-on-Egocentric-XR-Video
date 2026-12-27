# Changelog

All notable changes to the K2 benchmark (live perception and state buffer) are documented
here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). K1's changelog
is [`../CHANGELOG.md`](../CHANGELOG.md). Experiments and their results are in
[`EXPERIMENTS.md`](EXPERIMENTS.md); this file records changes to code, configuration and
decisions.

---

## [Unreleased]

### Week plan started (author: free rein, Mac only; K2 reopened), 2026-11-17 → 18

- `TODO.md` "Week plan"; `AUTHOR_REVIEW.md` §9 (direction, objectivity answer, pending blind checks).
- **FU9** `scripts/fusion/fu9_soft.py`: per-second light-model head → REQUIRES-DAG tracker at 1 fps
  (scaled-likelihood emissions); tracking rule met with DINOv2-L (56 vs 43 %), not EUPE; detection not met.
  **FU9c** (`joint`): K2's labels as a second channel add 0–2 points.
- **FU10a** `scripts/fusion/fu10a_k1lite.py`: K1-lite from CaptainCook4D's own recipe (step list, ingredients /
  utensils, task graph); rules not met; the lists halve false steps; 17 / 76 real order errors break the task graph.
- **E40** `scripts/e40_doneness_drift.py`: whole-frame drift since the pour does not see doneness (not met).
- **E39** download + embedding of the 351 other recordings (`scripts/fetch_other_recipes.py`, `e39_embed.py`,
  `queue_week1.sh`); head `scripts/e39_cross_recipe_head.py` (smoke on 34 recordings: 43 % / 83 %, not a result).
- **E39 result** (2026-11-18): cross-recipe verb head (203 recordings, 22 recipes) top-1 44 %, top-3 78 % — rule
  not met narrowly (crack 0 %); E39c not run. **FU9b** (`fu9_soft.py … e39`): not met (37 % right, 45 % false steps).
- **FU10c** (`FU10_VERB=head|both` in `fu10a_k1lite.py`): E39's head as K1-lite's verb channel — not met
  (L3 25 % right, 63 % false steps).
- **FU10b** `scripts/fusion/fu10b_reader.py`: local reader with the recipe's steps / lists — not met (48 / 47 / 47 %);
  99 frozen recipe-error questions (`results/fusion/fu10b_recipe_questions.jsonl`) at chance.
- **E44 / E44b** `scripts/fusion/e44_retrieval.py` (author's idea: K1 steps embedded offline, nearest step per frame):
  SigLIP 2 zero-shot 35 % of 7 classes, prototypes 62 %; tracked, no arm meets the rule (no calibrated "other").
  FU9 head on SigLIP 2 (reference): 61 % right, 11 % false steps. `fu9_soft.py` head `post:<dir>`. T182.
- **E44c (1)** `scripts/e44c_qwen_embed.py`, `queue_week4.sh`: Qwen3.5 4B's own vision tower (1 fps, 244 ms/frame) +
  FU9 head: 55 % right, 7 % false steps — rule (≥ 58 %) narrowly not met; `e44_retrieval.py` accepts encoders without a text tower.
- **E44c (2)** `scripts/e44c_qwen3vl_embed.py`, `queue_week5.sh` (Qwen3-VL-Embedding-2B via sentence-transformers, MPS):
  frame + `other` prototypes meet the retrieval rule (47.8 % right, 2.5 % false steps); trained head 57.5 % (not met).
  `fu9_soft.py` prints exact counts; `fu9_review.py [enc head stem]` builds the blind page `results/fusion/e44c_review.html`.
- **FU11** `fu9_soft.py` `det_dur` (env `FU11=1`, outputs `_fu11`): prerequisite-evidence duration check; not met. T184.
- **E44d** `fu9_soft.py` head `ens:<dir>` (geometric mean of the trained head and saved posteriors): 56.9 % / 7.2 %, not met.
- **E42** `scripts/e42_probe_states.py` (exact teacher-forced replay of K2 v3's calls, hidden states via mlx-vlm's
  `capture_layer_ids`), `e42_probe.py`, `e42_text_control.py`: hidden-state truth probe 0.74 AUROC = text-only 0.75; not adopted.
- **Routine** `PROBLEM_STATE.md` (after Pro² Agent, arXiv 2611.25357): problems, evidence, candidate fixes with belief *b* and priority *b* / (*N* + 1); `scripts/chain.sh` starts the next pre-registered queue when the running one ends cleanly (three idle gaps of 43–56 min on 2026-11-21).
- **E104** `scripts/e104_zeroshot.py`, `queue_week47.sh` (Qwen3-VL-Embedding text ↔ cached frame features, no training): not met (+1.8 [−3.7, +7.1]).
- **E102b** `scripts/e102b_judge.py`, `queue_week46.sh` (E102's answers re-judged by the 4B): met (+23.3 [+13.5, +33.6]).
- **E105** `scripts/e105_reader.py`, `queue_week48.sh` (4B reader on E100c's live memories): met (+7.8 [+3.0, +12.5]; 4B = 9B on the fine memory).
- **E106** `scripts/e106_v4.py` (K2 v4 candidate: *now* / *when* by rule from the fine log, reader for the rest; CPU): met (+6.8 [+5.1, +8.5] understanding); K2 v4 candidate, pending the author's blind checks.
- **E115** `scripts/e115_latency.py`, `queue_week57.sh` (latency of the looks): met (2.5 s / 1.4 s median; 3.8 GB). **E116** `scripts/e116_one_model.py` (K2 v4 with the 4B reader; CPU): met (−0.2 [−2.1, +1.6]).
- **E122** `K2_PARA` (`READER_PARA` in `src/k2_bench/understanding.py`, off by default), `scripts/e122_reader_wording.py`, `queue_week62.sh` (4B reader reworded): met (−1.1 [−2.3, +0.0]). **E123** `scripts/e123_reader_wording.py`, `queue_week63.sh` (9B): met (+1.6 [+0.6, +2.5]). **E124** `scripts/e124_judge_wording.py`, `queue_week64.sh` (*now* judge reworded): met (+32.9 [+23.5, +41.4]). **E125** `scripts/e125_onset_look.py`, `queue_week65.sh` (*when* onset look backwards): met (+6.3 [+2.8, +9.8]); blind page `scripts/e125_review.py` → `e125_review.html`. **E126** / **E127** `E125_PROMPT=2` / `3`, `queue_week66.sh` / `67.sh`: E126 met (+5.4 [+2.7, +8.9]), E127 met (+6.3 [+2.8, +9.8]). **E128** `scripts/e128_v4_onset.py` (K2 v4 + onset look; CPU): met (64.1 %, +1.3 [+0.6, +2.0]). **E129** `scripts/e129_error_onset.py`, `queue_week68.sh` (error look over the moved window): not met (−2.1). **E130** `E125_LOG=centred`, `queue_week69.sh` (onset look on the offline log): not met (+3.6; the lag is not the whole story). **E131** `scripts/e131_error_onset_p3.py`, `queue_week70.sh` (E129 under E121's wording): not met (+1.1). **E132** `E125_BACK=24`, `queue_week71.sh` (reach 24 s): not met (−3.6). **E133** `scripts/e133_when_scan.py`, `queue_week72.sh` (scan for steps the log lacks): met (+3.6 [+0.9, +6.3]); blind page `scripts/e133_review.py`. **E134** / **E135** `E133_PROMPT=2` / `3`, `queue_week73.sh` / `74.sh`: E134 not met (+2.7 [+0.0, +7.2]); E135 not met (+2.7): the scan is out. **E137** `scripts/e137_order_rule.py` (order by rule; CPU): not met (−1.8). **E138** `scripts/e138_error_vote.py` (error look as the vote of three wordings; CPU): met (+9.6). **E139** `scripts/e139_v4_vote.py` (K2 v4 with the vote; CPU): not met (+0.4). Bibliography T182 (ODAS), T183 (StartNet). **E140** `scripts/e140_error_allsegs.py`, `queue_week75.sh` (error look over all the step's segments): not met (−1.1). **FU12** `scripts/fusion/fu12_fine_alerts.py` (FU4's omission detector on the live fine log, dataset task graph; CPU): not met (2.90 false alerts / 10 min). **E141** / **E142** `scripts/e141_now_verify.py` (`E141_PROMPT`), `queue_week76.sh` / `77.sh` (*now* checked by a look): E141 not met (−2.8); E142 not met (−11.5). **E143** `scripts/e143_live_reader.py`, `queue_week78.sh` (live reader: incremental prefill of the growing log, 4B): met on latency (appends ≤ 0.96 s, answers 2.9 s median), accuracy 74.1 vs 85.2 %. **E144** `E143_MODE=once_end|once_start`, `queue_week79.sh`: unexplained (the loop loses 11 points in one piece). **E145** `E143_MODE=once_ids`, `queue_week80.sh`: not met (79.6 %, 94 % agreement). **E146** `scripts/e143_live_reader.py all`, `queue_week81.sh` (live reader, 14 videos): not met (−4.8 [−7.9, −1.6]). **E147** `E143_DECODE=generate`, `queue_week82.sh` (mlx-vlm's decoding from the live cache): not met (−4.4 [−7.5, −1.6]; 18 replies cut at 120 tokens). **E148** `+ E143_MODE=once_start`, `queue_week83.sh` (cost of the end-time order): not met (−4.8 [−8.3, −1.2]). **E149** `E143_MAXTOK=8000`, `queue_week84.sh` (the batch read's reply limit): not met, narrowly (−0.4 [−3.2, +2.4]). **E150** `scripts/e150_now_shift.py`, `queue_week85.sh` (*now* by rule at t + 4 s): not met (+4.3 [+0.0, +9.0]). **FU13** `scripts/fusion/fu13_alert_look.py`, `queue_week86.sh` (omission alerts confirmed by a look): not met (false 1.43 → 0.04 / 10 min, 66 % of true alerts kept). **FU13b** `scripts/fusion/fu13b_alert_look.py`, `queue_week87.sh` (E126's wording): not met (75 % of true alerts kept). **FU14** `scripts/fusion/fu14_alert_look2.py`, `queue_week88.sh` (two yes windows to drop an alert): not met (78 %). **FU15 / FU15b** `scripts/fusion/fu15_alert_skip.py`, `queue_week89.sh` (skip the 12 s before the alert): not met (69 / 78 %). **FU13c / FU15c** `scripts/fusion/fu13c_alert_look.py`, `queue_week90.sh` (third wording): not met (66 / 69 %); the omission look is not adopted. **E151** `scripts/e151_salvage.py` (CPU: cut replies read for their choice): not met by the letter (+0.8 [−1.2, +3.2]). **E152** `E125_SEG=longest` in `scripts/e125_onset_look.py`, `queue_week91.sh` (*when* from the longest segment): not met (+4.5 [−0.9, +9.9]); the script's E125 comparison arm fixed (started from the wrong segment; E132 unchanged). **E153** `scripts/e153_error_longest.py`, `queue_week92.sh` (error look over the longest segment): not met (+3.2 [−1.6, +10.0]). **E154** `scripts/e154_when_retrieve.py`, `queue_week93.sh` (*when*: retrieve 5 windows by embedding, then look): met (+3.6 [+0.9, +6.3]); **E154b / E154c** `queue_week94.sh`: E154c met, E154b not (2 of 3: adopted). **E155** `E136_SRC=retrieve` in `scripts/e136_v4_scan.py` (K2 v4 + retrieved looks; CPU): met (64.9 %, +0.7 [+0.2, +1.4]). Blind page `scripts/e154_review.py` → `e154_review.html`. **E156 / E156b / E156c** `scripts/e156_error_retrieve.py`, `queue_week95.sh` (error look on a retrieved window where the log lacks the step): not met (+5.3 [−0.8, +11.8], −1.1, +3.2). **E157** `E125_SEG=retrieve` in `scripts/e125_onset_look.py`: withdrawn before running (stub). **E158 / E158b / E158c** `scripts/e158_order_retrieve.py`, `queue_week96.sh` (*order*: missing steps dated by retrieve-then-look): met on 2 of 3 (+8.0 [+0.9, +17.0]; E158c +7.1; E158b +6.2). **E159** `E136_ORDER=retrieve` in `scripts/e136_v4_scan.py` (K2 v4 + dated order; CPU): met (66.5 %, +1.6 [+0.2, +3.4]). Blind page `scripts/e158_review.py` → `e158_review.html`. **E160** `E154_ENC=siglip2`, `scripts/e160_siglip_text.py`, `queue_week97.sh` (SigLIP 2 as the retriever): not met (*order* +9.8 met, *when* +1.8 not). **E161** `scripts/e161_union.py`, `queue_week98.sh` (union of both retrievers' windows): met (*when* 2 of 3, *order* 3 of 3). **E162** `scripts/e162_order_longest.py` (CPU: *order* by longest segments): (a) not met, (b) met (93.8 %, +6.2 [+1.8, +11.6]); blind page `scripts/e162_review.py` → `e162_review.html`. **E163** `E136_ORDER=longest` in `scripts/e136_v4_scan.py` (K2 v4 + E162b; CPU): met (67.7 %, +2.9 [+0.9, +5.4]). **E164 / E164b / E164c** `scripts/e164_presence_retrieve.py`, `queue_week99.sh` (*presence* by retrieve-then-look for the recipe's own missing steps): met 3 of 3 (+8.6 [+3.6, +15.0]; yes-for-all +7.1). **E165** `E136_PRES=retrieve` in `scripts/e136_v4_scan.py` (K2 v4 + E164; CPU): met (69.4 %, +1.7 [+0.7, +3.0]). Blind page `scripts/e164_review.py` → `e164_review.html`. **E166 / E166b / E166c** `scripts/e166_error_after.py`, `queue_week100.sh` (error look on the 12 s after the step): not met (−1.1, −10.6, −2.1). Bibliography T210 (Loginova, structure first). **E167** `E150_MODE=gapnext` in `scripts/e150_now_shift.py`, `queue_week101.sh` (*now*: gap → next segment within 12 s): not met (+1.6 [−2.6, +6.0]). **E168** `scripts/e168_missing_probe.py`, `queue_week102.sh` (looks on the 18 annotated missing steps vs E164's done steps): not met (balanced 63.9 / 66.3 / 69.4 %): presence by the recipe prior. **E169** `scripts/e169_order_logs.py` (CPU: longest-segment order on four logs): not met (three heads +5.4; SigLIP 2 alone +2.7, +1.8). `retrieved(…, sig=)` in `scripts/e154_when_retrieve.py`. **E170** `scripts/e170_when_verify.py`, `queue_week103.sh` (*when*: first segment checked by a look, else the next): not met (−0.9, +2.7, +2.7). **E171** `scripts/e171_when_reject_retrieve.py`, `queue_week104.sh` (*when*: rejected first segment → retrieve-then-look): not met (−1.8, −2.7, −0.9). **E172** `scripts/e172_error_pyes.py`, `queue_week105.sh` (error look by first-token P(yes), leave-one-video-out threshold): not met (+1.1, +0.0, +6.4); report row on E119 corrected (reply format). **E173** `scripts/e173_missing_pyes.py`, `queue_week106.sh` (E168's test by first-token P(yes)): not met, 1 of 3 (69.0 / 80.2 / 51.8 %). **FU16** `scripts/fusion/fu16_alert_pyes.py`, `queue_week107.sh` (omission-alert look by P(yes)): met 2 of 3 (81 / 69 / 81 % true kept, 0.13–0.26 false / 10 min); adopted in the omission path; blind page `scripts/fusion/fu16_review.py`. Bibliography T211 (Huang et al., yes / no grounding). **E136** `scripts/e136_v4_scan.py` (K2 v4 + scan; CPU): met (64.9 %, +0.7).
- **Onset labels** `scripts/onset_annotation_page.py` (the author marks step onsets, no system times shown) and `scripts/onset_author_check.py` (K2 v4, E125 and the annotation against them; CPU); labels `data/author/onset_annotation.json`; AUTHOR_REVIEW.md §10.
- **E102 author check** `data/author/e102_review.json`: log 20, reader 10, annotation 33 of 42 by eye; AUTHOR_REVIEW.md §11; report §4.
- **E174** `scripts/e174_onset_rescore.py` (past *when* / gate / L1 log decisions re-scored against the author's onsets; CPU): decisions not supported at this n; the log has the step's verb near onsets (52 vs 9 % at 5 s); E175: choosing the entry is the hard part.
- **E175** `scripts/e175_when_match.py` (*when* by verb-and-noun matching on the recipe-free log; CPU): not met (6 vs the reader's 9 of 26).
- **E176** `scripts/e176_judge_check.py`, `queue_week108.sh` (*now* judges vs the author's E102 ticks): not met; 9B κ 0.59, 4B 0.30, Gemma 4 E4B 0.51; the 9B stays; rule > reader under all three.
- **E194** `scripts/e194_hand_signals.py`, `scripts/e194_moments.py` (hand-zone / camera-motion-removed flow, local change; selection inside P03 halves): no candidate; stop signals find starts, coverage lost. **E195** `scripts/e195_snap.py` (grid looks nudged ±Δ toward a stop moment): not met on P04 (no effect).
- **E196** `scripts/e196_min_event.py`: met; the 3 s minimum event absorbed every one-look event at 2 s spacing; without it every 2 s beats the clock (F1 0.183 vs 0.146, +0.043, +0.033 … +0.054). Proposal: express the minimum in looks.
- **E197** (`e189_prefix_cache.py` arm `cached2_2s`, `scripts/e197_dense.py`, `queue_week119.sh`): met; reused-instructions prompt, a look every 2 s, no minimum, 39 videos: F1 at 3 s 0.172 vs K2 v3 0.139 (+0.039, +0.026 … +0.052), median look 1.83 s; every other look of the same run ties K2 v3 (+0.002), so the rate is the lever. 27 % of looks take over 2 s: the live form is looking whenever free (E199).
- **E198** `scripts/e198_skip_static.py` (skip dense looks when the thumbnail barely changed since the last kept look): met narrowly at 50 % saved (+0.010, +0.001 … +0.019 over even dropping, P04) but steps seen 70.9 vs 90.4 %; at 25 % saved nearly free (−0.003 vs all dense looks). Needs a longest gap (E200).
- **E199** `scripts/e199_live.py`, `queue_week120.sh`: met; looking whenever the observer is free, in real time: 584 looks per video, 1.83 s per look, F1 at 3 s 0.174 vs K2 v3 0.139 (above chance +0.022, +0.012 … +0.033); the frame signals beside it cost 2.1 ms per frame, all frames on time.
- **E200** `scripts/e200_skip_gap.py`: met; skip unchanged looks with a 4 s longest gap keeps 70 % of looks with step coverage held (F1 +0.012 over even dropping; above chance only at 1 s).
- **E201** `scripts/e201_bottlenecks.py` (stage-by-stage loss audit): the observer loses 75.5 % of actions, memory 8 %, schedule 0 %; take and put (78 % of actions) are almost never named.
- **E202** `scripts/e202_hand_transitions.py`, `scripts/e202_chance.py`: take / put from changes of the thing in the hands: met by the rule (F1 0.507) but nothing above chance (+0.005); **rules now use F1 above chance** (events shifted to random times); E197 / E199 hold under it.
- **E203** `scripts/e203_two_frames.py`, `queue_week121.sh` (two frames per look, 1 s apart, 320 each): not met narrowly (+0.009 above chance, −0.001 … +0.018; 1.82 s per look); the observer still says "holding" during takes and puts.
- **E204** `scripts/e204_verb_defs.py`, `queue_week122.sh` (E203 + taking / putting / holding defined by the change between the views): met; above chance at 3 s +0.032 over E203 (+0.024 … +0.041), +0.041 over one frame; raw F1 at 3 s 0.268 (0.172 one frame); 1.81 s per look; take named during takes 26 % (11 %), put 9 % (2.5 %).
- **E205** `scripts/e205_rewordings.py`, `queue_week123.sh` (two rewordings of E204's definitions; adoption needs 2 of 3): met, 3 of 3 wordings (+0.031 / +0.042 / +0.028 above chance over E203, all intervals above 0); proposed to the author; E204's wording stays the reference.
- **E206** `scripts/e206_one_frame_defs.py`, `queue_week124.sh` (one frame at 448 + the definitions: is the second frame needed?): yes; two frames + definitions beat one frame + definitions by +0.027 above chance (+0.012 … +0.042); definitions alone +0.014, two frames alone +0.009, both +0.041.
- **E207** `scripts/e207_live_defs.py`, `queue_week125.sh` (the proposed look live, whenever the observer is free): met; above chance at 3 s 0.135 vs E199 live 0.092 (+0.044, +0.031 … +0.057) and K2 v3 0.067; raw F1 0.278; 1.81 s per look, newest frame 0.13 s old. Audit of the run: observer 60 %, memory 13 %, hit 27 %.
- **E208** `scripts/e208_hands_line.py`, `queue_week126.sh` (a Hands line, what the hands hold in each view, before the verb; take / put from it): aborted after 14 of 39 videos (median look 2.20 s, the ≤ 2.0 s rule could not be met; GPU to E209).
- **E209** `scripts/e209_2b_live.py`, `queue_week127.sh` (author: the 2B in K2's newest form, live, against the 4B, with GPU share): not met, worse; the 4B stays. 2B 0.91 s per look; above chance at 3 s whenever free 0.105 vs 0.134 (−0.029), at equal GPU share 0.084 vs 0.105 (−0.020).
- `results/understanding/e210_compute_research.md`: research pass on keeping the results with less computing (ranked options).
- **E210** `scripts/e210_clip.py`, `queue_week128.sh` (the two frames as one 2-frame video clip: half the image tokens): not met; 17 % faster (1.50 vs 1.81 s) but above chance at 3 s 0.083 vs 0.132 (−0.049), below one frame; the two images stay.
- **E211** `scripts/e211_look_parts.py` (where the proposed look's time goes): vision 12 %, reading 51 % (332 tokens), writing 37 % (23 tokens at 38 per s).
- **E212** `scripts/e212_mtp.py`, `queue_week129.sh` (the 4B writing with its own MTP head, speculative decoding): not met; 80.9 % identical answers, 5.2 % faster; plain decoding stays; `.gitignore` adds `data/models/` (the MTP layer split from Qwen/Qwen3.5-4B).
- **E213** `scripts/e213_cascade.py`, `queue_week130.sh` (the 2B first, the 4B on its least sure 30 % of looks): not met narrowly; 84 % of the compute, −0.015 above chance (−0.030 … −0.001); the confidence beats a random 30 % by +0.012.
- **E214** `scripts/e214_skip_new_look.py` (E200's skip rule on the proposed look): not met at 3 s (+0.008 over evenly, −0.002 … +0.018), met at 1 s; keeps the full score with 70 % of the looks (+0.000 against all).
- **E215** `scripts/e215_live_skip.py`, `queue_week131.sh` (the proposed look live with the skip rule; GPU share measured): pre-registered and running.
- **E215** result: not met narrowly. Live, the skip rule uses 62 % of the GPU (374 looks per video vs 589) and scores 0.115 above chance at 3 s against 0.135 whenever free (−0.020, −0.035 … −0.005; bar −0.02); +0.048 over K2 v3. Whenever free stays the proposal; the skip rule is its lighter setting. CPU overlap from the other sessions disclosed (overlapped videos 64 % vs 62 % GPU share).
- **E219** (exploratory, `scripts/e219_e208_partial.py`): E208's 14 finished videos scored: the Hands line's take / put raises raw F1 (0.283 → 0.392) but lowers F1 above chance at 3 s (−0.028, −0.046 … −0.010); its events are no better placed than random ones. E208 is not finished.
- **E226** pre-registered and queued (`scripts/e226_live_vjepa.py`, `queue_week145.sh`): the 4B and V-JEPA 2 live on one GPU.
- **E225** met (`scripts/e225_vjepa_carryover.py`, CPU): V-JEPA 2's take / put also helps with both other wordings (+0.025, +0.039) and both other observers (Qwen3-VL 2B +0.063, Gemma 4 E2B +0.027).
- **E224** stopped by a GPU timeout after 2 of 10 videos, no score read; now saves every look and resumes after E226 (`queue_week146.sh`).
- **E224** pre-registered and running (`scripts/e224_27b_observer.py`, `queue_week144.sh`): Qwen3.8 27B at 2 bits as the observer, 10 videos, behind a speed gate.
- **E223** met: V-JEPA 2 as take / put specialist, +0.040 above chance at 3 s (+0.029 … +0.052); puts named 9.0 → 26.8 %, takes 25.6 → 33.6 %; 0.65 s a clip. Not live yet.
- **E223** pre-registered and running (`scripts/e223_vjepa_motion.py`, `queue_week143.sh`): Meta's V-JEPA 2 with its ready Something-Something head as a take / put specialist beside the 4B.
- **Live receiver** `scripts/live_glasses.py`: K2 on frames sent over the local network, lines to speak sent back; tested with a replayed dataset video (145 looks in 4 min, 1.65 s a look, answer 1.77 s after its frame). `data/live/` is git-ignored. Research and what the live test still needs: `Notes/27`.
- **E222** (closing audit): the observer is the biggest bottleneck (met: perfect verbs +0.283 above chance at 3 s, +0.257 … +0.309; the observer loses 61.6 % of actions, memory 12.7 %, the schedule 0 %); model-bound **not met**: the 9B is no better (−0.026, −0.058 … +0.002, 10 videos).
- **E216** met: K2's newest look helps two swapped observers by name only (Qwen3-VL 2B +0.022, +0.009 … +0.035; Gemma 4 E2B +0.026, +0.011 … +0.041); the 4B stays the best.
- **E220** not met: the two views plus the same views zoomed on the hand zone (four images a look) do not help (above chance at 3 s −0.007, −0.019 … +0.005, sign-flip p 0.27); puts named during puts 9.0 → 6.9 %; 2.47 s a look (GPU share 125 % at a look every 2 s). Three pipeline fixes for take / put (E217, E220, E221) fail.
- **E221** not met: yes / no lines about taking and putting in each look (P(yes), fixed override by one yes) triple puts named during puts (9 → 30 %) and raise raw F1 (0.281 → 0.324), but the yeses are poorly placed (AUROC 0.65 / 0.63), so chance rises more and F1 above chance falls (−0.027 at 3 s, −0.047 … −0.008, sign-flip p 0.009); 2.13 s a look against 1.81. Evidence the take / put loss is in the model.
- **E217** not met: after skipped looks, comparing now with the previous kept look instead of 1 s ago does not help (above chance at 3 s −0.006, −0.019 … +0.006, sign-flip p 0.35; at 1 s −0.013, −0.025 … −0.002); take / put named no more often (22.7 / 8.5 % vs 24.1 / 8.8 %). Two views 1 s apart stay.
- **E218** not met: a learned gate (logistic regression on cheap signals, trained on the observer's own verb changes, cross-participant) equals the hand skip rule (−0.002, −0.009 … +0.004 at 3 s, same 70 % of looks); the hand rule stays.
- Smoke tests passed (E217, E220, E221); E216's reuse check: Qwen3-VL 2B and Gemma 4 E2B cannot use K2's instruction reuse (10 % / 0 % same answers), so they read the whole prompt. `queue_week140.sh` queues E217, E221, E220, E216 after the other sessions' jobs.
- **E216** `scripts/e216_swap.py`, `queue_week132.sh` (swapping the observer: Qwen3-VL 2B and Gemma 4 E2B in K2's simplest and proposed looks, by model name only; generic stop tokens; the instruction reuse kept only where it gives the same answers): pre-registered, queued after E215. Author 2026-12-05: the observer must be easy to change; the pipeline is the contribution.
- **E217** `scripts/e217_look_back.py` (after skipped looks, the earlier image from the last kept look) and **E218** `scripts/e218_learned_gate.py` (a logistic-regression gate trained on the observer's own verb changes, cross-participant) pre-registered; `queue_week133.sh` runs E218 once E215 has ended and E217 after E216. Author 2026-12-05: test whether the research ideas (buffer and look back, learned gate) matter for K2.
- **Observer-bottleneck programme** (author 2026-12-05: fix take / put around the observer until what remains is the model or compute): E219 (E208's 14 videos scored, exploratory), E220 `scripts/e220_hand_zoom.py` (views zoomed on the hand zone), E221 `scripts/e221_probes.py` (yes / no take / put lines with P(yes)), E222 (closing audit with a 9B and a perfect-verb ceiling) pre-registered; order E218, E219, E217, E221, E220, E216, E222; `queue_week134.sh` (smoke tests + E218) replaces `queue_week132.sh` / `queue_week133.sh`, stopped before either started any work.
- **Agent** (Agent session, 2026-12-05): `Notes/26-agent-intervention.md` started (the agent layer now: inputs from K2, Fusion and K1; audio-only outputs for the first test on Ray-Ban Meta, per the author on 2026-12-05); literature review in `Notes/26a` (58 sources).
- **AG01** (CPU, CaptainCook4D dev): Fusion's omission alerts replayed through simple policies; rules not met (0 of 3 wordings). "Say once + 120 s refractory" names every distinct missed step that "speak every confirmed alert" names (34 / 34) with 9 fewer messages; the pre-registered count of true messages was inflated by repeats. Waiting for a step-log segment end does not reduce mid-step speech. A fixed 120 s reminder: precision 7 %, 4.3 false per 10 min.
- **AG02** (CPU, HD-EPIC P03 / P04): K2's action words (none / holding, verb change) do not find moments when the hands are free: 20 to 22 % against 19.8 % for speaking at once and the same for shuffled waits; 0 of 3 wordings, not adopted.
- **AG04** (CPU, CaptainCook4D dev): speaking an omission hint iff the calibrated P(true) ≥ 2/3 (a cost ratio of 2 : 1 for spoken hints, Horvitz 1999; the calibration is fitted on the other videos, the threshold is not fitted) names 32 / 31 / 30 distinct missed steps against 34 / 29 / 33 for Fusion's FU16 threshold, at 0.26 / 0.78 / 0.26 false spoken messages per hour (FU16: 0.78 / 1.30 / 0.26). Rule met under 3 of 3 wordings; adopted provisionally. Blind review page: `k2/results/agent/ag04_review.html` (4 clips).
- **AG05** (Agent session, CPU): the agent's cost threshold on Fusion's three-wording stream (FU19) meets its parity rule (31 missed steps, 0.52 false per hour) but adds nothing over one wording (30 to 32) at 3× the looks; one wording proposed.
- **AG06 / AG07** (CaptainCook4D, recipe 16): timers for steps with a stated duration, driven by the live step log, do not work (AG06: 0 of 4 overruns, 1 false; AG07 start-anchored: precision 25 %). The log fragments and misdates long static cooking steps.
- **AG08** (HD-EPIC P03 / P04): K2 detects food going into a pan or pot only 10 to 15 % of the time (precision 23 to 31 %, chance 2 %): not met.
- **AG09** (HD-EPIC): K2's FOOD state ("eggs in the pan", 2 of 3 looks) catches 73 to 77 % of cooking steps at their start (median onset error about 0 s), precision 69 % against a 19 % base rate (chance 36 to 38 %, post hoc): met, 3 of 3 wordings.
- **AG10** (HD-EPIC): the state outlives cooking by more than 60 s in about a third of episodes (food stays in the pan): not met. Timer messages become a spoken D_t = 1 check, not an alarm.
- Agent policy module (`k2/scripts/agent/policy.py`): hints capped to one step in 6 words (median 2.9 s spoken, was up to 12 s); a pan check from the food-in-pan state.
- Agent (Agent session): audio-only literature (`Notes/26b`, 33 sources) and agency literature (`Notes/26c`, 44 sources). The policy now uses no sound before a hint (chime as the pilot A/B), an urgency earcon for alarms, and hints of at most about 9 words (median 2.5 s). Author's goal recorded as a design principle: proactive, but the cook is not a "meat robot" (hints ask, said once, about 5 per hour, no step dictation). Fusion FU28 makes the alerts branch-aware; compound K1 steps are held from speech until K1 is atomic.
- `Notes/26` §5: home pilot protocol, agent side (scripted mistakes, since an error-free 5 to 10 min session would usually hear nothing).
- **AG03** (Agent session, HD-EPIC P03 / P04; GPU embeddings via `queue_week135.sh`, 26 ms per frame): waiting for a light-model boundary (EUPE ViT-B, E15's rule) before speaking lands in a free moment 23.5 % of the time against 19.8 % at once and 19.4 % for shuffled waits (+3.7 [+0.8, +6.2] and +4.1 [+2.2, +6.4] points). The first pause signal above chance, but under the +10 / +5 bars and slow (median wait at the 15 s cap): not met. Hints stay spoken when ready, at step transitions where Fusion's alerts already fire.
- **FU17** not met (Fusion session): on HD-EPIC's dev recipes (19 captures, 112 ingredients), the end-of-recipe check "ingredient X was never named" is at chance for every K2 look (balanced 0.50 to 0.52); the log names an ingredient while it is handled as often as when it goes in. The newest look names it within 5 s of its add 46 % of the time vs 17 % at random times (K2 v3 34 vs 14 %).
- **FU18** not met: counting only adding / pouring / putting / cracking lines gives a weak signal (balanced 0.522, 0.507 to 0.541); the newest look halves false alerts against K2 v3 (41 vs 73 % of ingredients) but loses detections with them.
- **FU19** met: the omission-alert look as the mean P(yes) of its three wordings keeps 84 % of true alerts at 0.30 false / 10 min, and every pair of wordings passes (wording 2 alone did not). Robustness, not better ranking (AUROC 0.937 vs 0.933).
- **FU20** not met: a Learn-then-Test threshold holds a stated budget (0.13 false / 10 min on held-out videos, 0.8 per hour) but keeps only 66 % of true alerts.
- **FU21** not met: counted by critical moment (AG01's definition), the confirming look keeps 10 of the 15 moments raw catches (7 of 10 counting true alerts only); its failure is a confident yes on look-alike work before the step is really done. FU16's claim restated: about 80 % of false alerts removed, 85 % of distinct missed steps kept, 70 % of critical moments.
- Fusion literature pass 2026-12-05 (`results/fusion/fu_research_2026-12-05.md`): no new omission-specific work; calibration of yes / no answers and online risk control are the new tools.
- **FU22** (K2's newest look on CaptainCook4D dev, `scripts/fusion/fu22_cc4d_look.py`) queued on the GPU: `queue_week136.sh`, after AG03.
- **FU22** not met (Fusion session): K2's newest look (E207 live) run on the 14 CaptainCook4D dev videos (3.96 h, GPU share 1.00) and labelled by FU2's matcher. Silence during K1 steps did not fall (s 0.644 → 0.665; per video +0.084, interval −0.010 … +0.212). It is more precise: wrong step 0.357 → 0.235 (−0.113, −0.175 … −0.045) and K1 labels outside steps 0.069 → 0.043 (−0.061, −0.098 … −0.028), almost FU6b's 0.04. Best word-based detector: 63 % recall, 1.05 false / 10 min, precision 32 % (rule needs 70 %). Objective (timed labels).
- **FU23** not met (Fusion session): on HD-EPIC's dev recipes (19 captures, 107 timed steps), matching K2's words to the recipe's step texts dates about 10 % of steps within 30 s on any log, and the recipe's order adds nothing on the newest look's log (F1 − F0 −0.004, −0.059 … +0.048; the shuffled-order and order-only controls are not beaten either). K2's words are not a recipe-step sensor on HD-EPIC either; the newest look's gain is in takes and puts, which step texts rarely name.
- **FU24** (content-free calibration of the omission-alert look) pre-registered; queued on the GPU after FU22 (`queue_week137.sh`).
- **FU24** met by the rule's letter, not adopted (Fusion session): the omission-alert look calibrated by its own answer over black frames (logit P(yes) minus logit P_blind(yes)) gives more true alerts at no more false alerts in 2 of 3 wordings (26 → 29 at 0.22 / 10 min; 22 → 24 at 0.26 → 0.22; 26 → 24 at 0.13 → 0.17). The same offsets shuffled across questions pass as often (30 of 500, p ≈ 0.06), and calibrating before the three-wording mean is worse than FU19 (23 true at 0.22 against 27 at 0.30). FU19 stays the confirming look. Objective. Disclosed: FU24's chance check (CPU, 2 min) overlapped FU25's GPU looks (22:25 to 22:27).
- **FU25** pre-registered (Fusion session): the omission-alert look as a choice between the missing step and the step the live fine log shows at that moment (targets FU21's confident yeses on look-alike work); queued after FU24 (`queue_week138.sh`).
- **FU25** not met (Fusion session, 0 of 3 wordings): the omission-alert look as a choice, "A) the missing step or B) the step the fine log shows", instead of yes / no, is worse in every wording (AUROC 0.84 / 0.76 / 0.80 against 0.93 / 0.90 / 0.93; the mean of three keeps 22 true alerts at 0.26 false / 10 min against FU19's 27 at 0.30; critical moments 10 of 23 for both). FU19 stays the confirming look; both fixes for its confident wrong yeses (FU24, FU25) failed. Objective. Disclosed: scoring (CPU, under a minute) overlapped FU27's looks.
- **FU26** not met (Fusion session): making an omission alert wait until its trigger segment has lasted k s removes true alerts as fast as false ones; held out, every video chooses k = 0. Closed.
- **FU27** pre-registered: unprompted error alerts by first-token P(yes) with a held-out threshold (FU16's method; E118's text replies were at chance), three wordings, permutation test against chance; queued after FU25 (`queue_week139.sh`).
- **FU27** not met (Fusion session, 0 of 3 wordings): unprompted error alerts scored by first-token P(yes) with a threshold held out by video, on 413 finished fine-log steps (63 with an annotated visual error): AUROC 0.528 / 0.523 / 0.559, permutation p 0.56 / 0.15 / 0.07; held-out balanced 55.2 / 52.4 / 52.6 %. Wording 1's +5.2 points has an AUROC at chance, the fluke the permutation rule guards against. Unprompted error alerts stay out of Fusion (at chance with text replies, E118, and with P(yes), FU27). Objective. Disclosed: scoring (CPU, about 1 min) overlapped FU30's looks.
- FU18 check (Fusion session; disclosed, after the rule): against cuts at random times, only about 4 points of the ingredient signal are specific to the add moments (+0.039, p 0.032).
- **FU28** not met: branch-aware omission / order alerts from K1's own rule_ids ("role groups": a rule is met by any K1 parent under it) cut false alerts on valid K1 branches from 416 to 121 and keep all 463 real omissions (oracle labels). The rest come from K1 compound steps: cracking folded into whisking / pouring in 4 recipes, and continente without REQUIRES edges.
- **FU29** not met (Fusion session, CPU, 0 of 3 wordings): the confirming look scoring a parent step by its second-highest window P(yes) instead of the highest (the step must be seen twice): 26 → 26 true at 0.22 → 0.35 false / 10 min; 22 → 22 at 0.26 → 0.22; 26 → 24 at 0.13 → 0.30. The three-wording mean trades 4 more true alerts for 0.09 more false per 10 min (31 at 0.39 against FU19's 27 at 0.30), the same trade-off, not past it. Three scoring fixes for the look's confident wrong yeses have failed (FU24, FU25, FU29); FU19 stays. Objective. Disclosed: run on the CPU (about 1 min) during FU27's looks.
- **FU30** (Fusion session, the confirming look's doubtful window seen wider: 6 frames over 12 s) queued on the GPU after FU27 (`queue_week141.sh`, ≈ 30 min). `queue_week140.sh` (E217 → E216) was stopped while still waiting, before any work, and restarted to wait for `queue_week141`.
- **FU30** not met (Fusion session, 1 of 3 wordings): the confirming look's doubtful window seen wider, 6 frames over 12 s (ending no later than the alert) instead of 3 over 3 s: 26 → 27 true at 0.22 → 0.39 false / 10 min; 22 → 26 at 0.26 → 0.26; 26 → 26 at 0.13 → 0.17. Mean of three: 27 true at 0.22 against FU19's 27 at 0.30 (two false alerts in 230 min, outside the rule). GPU: 291 looks in about 15 min. Four fixes for the confirming look's wrong yeses (FU24, FU25, FU29, FU30) fail; FU19 (84 % of true alerts, 0.30 false / 10 min) is the 4B's limit on look-alike work and stays. Objective.
- **E192** `scripts/e192_frame_signals.py`, `scripts/e192_moments.py` (per-frame SSIM / DINOv2 / flow for the 39 dev videos; 9 moment rules × 3 forms swept on P03, frozen rule checked on P04): not met; no rule alone beats even spacing for coverage; motion stop finds action starts (+0.060 seen early on P04, +0.034 … +0.089) but looks in bursts (steps seen −0.140).
- **E193** `scripts/e193_spread.py` (moments plus spreading: hazard, max gap, window): not met; hazard + novelty catches more starts than even spacing on P04 (+0.032, +0.015 … +0.049) and holds action coverage, but steps seen's lower end −0.058 misses −0.05. The clock stays.
- **E191** `scripts/e191_look_coverage.py` (the schedule alone: does a look fall inside each action / recipe step?): (a) and (b) not met; actions 2 to 5 s seen by the clock 73 %, the gate 57 %, an evenly spaced clock with the gate's budget 60 %; recipe steps 93 / 92 / 90 %. The clock stays; the gate does not find moments better than even spacing.
- **E190** result: not met; restating the format keeps quality (F1 at 3 s 0.139 both, +0.005, −0.007 … +0.017, 39 videos) but a look is only 22 % faster (1.82 vs 2.34 s; 25 % needed). K2 v3's prompt stays.
- **E189** result: not met; reusing the instructions makes a look 28 % faster (1.66 vs 2.32 s) but F1 at 3 s 0.131 vs 0.145 (−0.012, −0.033 … +0.010); K2 v3's prompt stays. **E190** (arm `cached2`, format restated after the image, all 39 videos; `queue_week118.sh`) pre-registered and running.
- **E188** result: reading the prompt is 77 % of a look (511 tokens, 1.44 of 1.88 s), writing the answer 18 %; the fixed instructions are about half the prompt. **E189** `scripts/e189_prefix_cache.py`, `data/runs/queue_week117.sh` (instructions first, their model state reused across looks), pre-registered and running.
- **E187** result: not met; 320 × 320 saves 14 % of a look, 224 × 224 19 % (25 % needed); F1 at 3 s 0.148 / 0.143 / 0.131. 448 × 448 stays. **E188** `scripts/e188_look_profile.py` (where a look's time goes), pre-registered.
- **E185** result (HD-EPIC, 39 dev videos, objective): (a) not met, 2B − 4B F1 at 3 s −0.029 (−0.040 … −0.019): **the 4B stays K2's observer** (E182's switch reversed); (b) gate − clock −0.018 (−0.029 … −0.006): **the clock stays**. Delay action start → entry: 4B clock +2.4 s, 2B +1.4 s. Progress report §4, §4.1 and §5 updated.
- **E182** result: met; Qwen3.5 2B 44.8 vs 4B 45.0 % understanding (−0.3, −2.3 … +1.6), 1.30 vs 2.54 s per look. Decision: the 2B becomes K2's observer, pending E185 (a) on HD-EPIC. `scripts/e182_review.py` (blind page, 28 moments).
- **E186** `scripts/e186_emeans_proto.py` (e-means running average per thing): not met; AUROC 0.86 vs the plain mean's 0.87; the plain mean stays.
- **E184** `scripts/e184_anchor_embedding.py` (appearance per thing vs the author's link labels): met; AUROC 0.87 (hand crop), 0.91 (SigLIP 2); wrong links blocked 7 → 9 of 11 with the storage rule, right links kept 74 → 70.
- **E183** `scripts/e183_live_2b.py`, `queue_week115.sh`; `e179_live_k2only.py` takes `E179_MODEL` (2B live; queued). **E182** `scripts/e182_models.py`, `queue_week114.sh` (running).
- **E181** `scripts/e181_repeat.py`, `queue_week113.sh`; `e179_live_k2only.py` takes `E179_TAG` (E179 repeated): met; 14 vs 12 / 33 at 5 s, 8 onsets flip; live L1 to be averaged over ≥ 2 runs.
- **E180** `scripts/e180_read_k2only.py`, `queue_week112.sh` (the 9B reads E179's live log): met; understanding 43.7 vs 44.2 %; *when* vs onsets 8 vs 9 / 26. E179 + E180 = the recipe-free live K2 reference.
- **E179** `scripts/e179_live_k2only.py`, `queue_week111.sh` (K2 alone live: observer every 4 s, no tracker / encoders): met; note delay p95 ≤ 3.8 s on every video; L1 at 5 s 12 / 33 (E178 15); written within 10 s of the onset 12 vs 0.
- **E178** `scripts/e178_live_free.py`, `queue_week110.sh` (recipe-free live K2: observer every 4 s, no step track): met on content (L1 at 5 s 15 vs 17 / 33; understanding 44.2 vs 45.0 %); the Mac lags the wall clock (median 69–450 s per video).
- **E177** `scripts/e177_note_judge_check.py`, `queue_week109.sh` (note-truth judges vs the author's 56 labels): not met; weighted κ 9B 0.22, Gemma 0.29, API 0.26.
- **E114** `scripts/e114_when_look.py`, `queue_week56.sh` (*when*: a 4B yes / no look picks among the log's segments): not met (+5.4 [+0.0, +10.9]). **E117** `E107_REFN` (second reference video), `queue_week58.sh`: not met (+6.4 [−2.8, +16.7]). **E118** `scripts/e118_detect.py`, `queue_week59.sh` (unprompted error detection per finished step): not met (48.5 %). **E119** `E107_PROMPT=2` (paraphrased error look), `queue_week60.sh`: not met (47.9 %); E110's error look suspended. **E120 / E121** `E107_PROMPT` 2 on the look arm, 3 on the log arm, `queue_week61.sh`: E120 met (+17.0), E121 met (+6.4); the error look stays in K2 v4. **E122** `K2_PARA` / `READER_PARA` in `src/k2_bench/understanding.py` (off by default), `scripts/e122_reader_wording.py`, `queue_week62.sh`: pre-registered, running. **E123** `scripts/e123_reader_wording.py`, `queue_week63.sh` (9B reader reworded): pre-registered, chained after E122.
- **E112** `scripts/e112_now_look.py`, `queue_week54.sh` (*now* by looking, 4B, recipe's sub-step list): not met (exact 12.4 vs 57.8 %). **E113** `E107_ARM=ref` (reference frames), `queue_week55.sh`: not met (+6.4 [−1.6, +16.4]); scoring crash (missing title) fixed, re-scored from saved answers.
- **E110** `scripts/e110_v4_error.py` (K2 v4 + E108's error answers; CPU): met (+1.5 [+0.6, +2.4]). **E111** `E107_K` in `scripts/e107_error_look.py`, `queue_week52.sh` (12 frames): not met (−2.1).
- **E107** `scripts/e107_error_look.py`, `queue_week49.sh` (4B VLM on 6 frames of each error question's window): met (balanced 67.0 %, +17.0 [+11.3, +23.9]); `scripts/e107_review.py` (blind page). `E107_ARM` text / log (E107b, E108), `queue_week50.sh`: E107b met (+16.0 over text only), E108 met (+7.4 [+2.8, +12.0]); `e107_review.py e108` (blind page). `E107_VLM` (E109, 9B), `queue_week51.sh`: not met (−14.9; replies cut by the 16-token cap). `E107_TOK` (E109b), `queue_week53.sh`: not met (42.6 % again).
- **E103** `scripts/e103_reader.py`, `queue_week45.sh` (4B reader on E100 stage B's memories): met (+7.3 [+2.6, +12.2]).
- **E102** `scripts/e102_now_rule.py`, `queue_week44.sh` (*now* by rule from E100c's fine log, judged by the local 9B): met (+31.1); `scripts/e102_review.py` (blind page).
- **E95b** `E95_RUNS` in `scripts/e95_now.py`, `queue_week42.sh` (E95's instruction on `e94_gate`): not met (+0.3); E95's live gain does not replicate.
- **E100c** `E100_SRC` / `E100_OUT` / `E100_CAUSAL` / `E100_TAG` in `scripts/e100_fine_steps.py` (another memory, trailing average), `queue_week43.sh`: met (+7.5); `scripts/e100s_review.py e100c` (blind page).
- **E101** `scripts/e101_context.py`, `queue_week41.sh` (E94's raw replay with the registry brought up to the dense run's state): not met (*now* +6.8, interval includes 0); P3 bound.
- **E94** result: not met; P3's frame candidate closed in `PROBLEM_STATE.md`.
- **E100b** `E100_ENCS` in `scripts/e100_fine_steps.py` and `scripts/e100_review.py` (three-head late fusion for the sub-step heads): met, 37.8 %.
- **E100** `scripts/e100_fine_steps.py` (recipe sub-step heads on SigLIP 2, CPU; build / stageA / compare), `scripts/e100_review.py`, `queue_week40.sh`: stage A met (+10.8); stage B met (+9.7 [+7.1, +12.4]); `scripts/e100s_review.py` (blind page).
- **E98** `scripts/e98_when_ceiling.py` (CPU): *when* reader-bound by the rule, ceiling loose (notes near any time by chance).
- **E99** `scripts/e99_when_rule.py` (CPU, MiniLM): *when* from the step log by rule, not met (−6.3).
- **E97** arm `sharp` in `scripts/e94_frames.py`, `scripts/e97_compare.py`, `queue_week39.sh`, `scripts/chain_after.sh` (chain on a process id): not met (*now* +5.6, interval includes 0).
- **E96** `fu9_soft.py vjepa21_vitl|cradio4_so400m lovo` (cached E15e features, CPU): V-JEPA 2.1 not a candidate; C-RADIOv4 a candidate by 1 point, not run live (762 ms).
- **Reading list** `Notes/07-bibliography.md` T188–T205: the author's 2026-11-22 list, each item marked tested / testable / out of scope.
- **E95** `NOW_LATEST` / `K2_NOW=2` in `src/k2_bench/understanding.py` (cache `.L…sm`), `scripts/e95_now.py`, `queue_week38.sh`: not met on the simulation (−3.1); live +8.4, re-tested in E95b.
- **E94** `scripts/e94_frames.py`, `queue_week37.sh`, `E75_SRC` in `scripts/e75_live_memory.py` (observer replayed at live's note times on the raw vs the settle gate's frame): not met (gate − raw *now* +3.1, interval includes 0); the replay reproduces live exactly.
- **E93** `queue_week36.sh`, `scripts/e93_compare.py`, `E75_OUT` in `scripts/e75_live_memory.py` (live prototype on the other ten dev videos, memory on all 14, leak-free read, paired bootstrap): met, robustly (−1.9 [−3.9, −0.1]).
- **E92** `queue_week35.sh`, `scripts/e92_live_clean.py` (E75's live memory, one question per call + E88's *when* read): met (live 44.9 % vs 46.5 %).
- **E91** `K2_LIKELY=1` in `src/k2_bench/understanding.py` (presence / error only, `likelihood` field in the reply template; cache `.L…sp`), `scripts/e91_likely.py`, `queue_week34.sh`: not met (presence AUROC 0.49).
- **E90** `K2_NOW=1` (`now` only, `NOW_GUESS`; cache `.L…sn`): withdrawn before any answer (premise wrong: 4 % unknown).
- **E89** `queue_week33.sh` (E88 on the sparse memory): met (+10.8 on *when*).
- **E88** `K2_WHEN=1` in `src/k2_bench/understanding.py` (`when` questions only, `WHEN_GUESS` sentence in the reader prompt; cache `.L…sw`), `queue_week32.sh`: met (+12.6 on *when*); blind page via `scripts/e88_review.py` → `results/understanding/e88_review.html`.
- **E87** `K2_RETRIEVE=emb` in `src/k2_bench/understanding.py` (content tier by all-MiniLM-L6-v2 similarity, `_embed`; cache `.L…sre`), `queue_week31.sh`, `E73_PAIRS=e87`: not met (−2.6, robust); retrieval line closed.
- **E86** `queue_week30.sh`, `E73_PAIRS=e86`; reader seconds per one-question call saved as `reader_secs` in each understanding result: not met (−0.9 [−4.7, +2.9]; 4.8 s per question).
- **E85** `K2_RETRIEVE=1` in `src/k2_bench/understanding.py` (`retrieve()`: every STEP line + K2 notes near the question's times or matching its quoted steps; own cache `.L…sr`), `queue_week29.sh`, `E73_PAIRS=e85`: not met narrowly (−1.2; order −8.9, presence +6.4).
- **E84** `queue_week28.sh`, `E73_PAIRS=e84`; prefix-cache reuse for one-question local reads (`_prefix_state`, `_clone_cache` in `src/k2_bench/understanding.py`; ~10× faster on dense logs, scored answers identical): not met (+2.1); *now* and *when* robust.
- **E83** `queue_week27.sh`, `E73_PAIRS=e83`, `scripts/e83_types.py` (per-type paired bootstrap): not met; E70 restated (*when* only).
- **E82** `K2_BYTYPE=1` in `src/k2_bench/understanding.py` (one reader call per question type, own cache), `queue_week26.sh`, `E73_PAIRS=e82`: not met (−3.03).
- **E81** `K2_SINGLE=1` in `src/k2_bench/understanding.py` (one question per reader call, own cache), `queue_week25.sh`, `E73_PAIRS=e81`: not met; found the batch leak.
- **E80** `K2_THINK=1` in `src/k2_bench/understanding.py` (local reader thinking on, own cache), `queue_week24.sh`, `E73_PAIRS=e80`, `E73_OBJ=1`: not met (out of tokens).
- **E79** `scripts/e79_rejudge.py`, `queue_week23.sh`, `E73_PAIRS=e79`; blind page via `E79=1 scripts/e70_review.py` → `results/understanding/e79_review.html`: not met (−5.3).
- **E78** `queue_week22.sh`, `E73_PAIRS=e78` (objective-only score, `run@slug` for other local readers) in `scripts/e73_paired.py`: met (4B).
- **E77** `scripts/e77_tracks.py`, `queue_week21.sh`, `E73_PAIRS=e77`; blind page via `E77=1 scripts/e70_review.py` → `results/understanding/e77_review.html`: met.
- **E76** `scripts/e76_hint.py`, `queue_week20.sh`, `E73_PAIRS=e76` (observer with the tracker's step in its prompt): not met.
- **E75** `scripts/e75_live_memory.py`, `queue_week19.sh` (memory from the live prototype's own output): met; live timing 2 / 4.
- **E74** `E70_LAG=32` in `scripts/e70_steps.py`, `queue_week18.sh`, `E73_PAIRS=e74` in `e73_paired.py`: not met.
- **E73** `scripts/e73_paired.py` → `results/understanding/e73_paired.md` (paired video bootstrap of memory differences): E70 robust.
- **E72** `scripts/queue_week17.sh` (second read, `--passes 2`, of dev38_clean and e70_dense_step): identical reads (temperature 0).
- **E71** `E70_SHIFT=1` in `scripts/e70_steps.py`, `queue_week16.sh` (step track with shifted times, control): dense met (timing), sparse not decisive.
- **E70** `scripts/e70_steps.py`, `queue_week15.sh` (tracker step track added to K2 memories e66_trig, dev38_clean): met; `scripts/e70_review.py` → blind page `results/understanding/e70_review.html`.
- **E69** `scripts/queue_week14.sh` (E68 on 22_2, 16_40, 600 s): met on both.
- **E68** `PROTO_DEGRADE=1` in `scripts/proto_live.py` (pair only while the observer runs): met on 16_3.
- **E67** `PROTO_TRIG=F` in `scripts/proto_live.py` (observer woken at tracker step changes ≥ 3 s apart, or after F s): not met (tracker p95 5.3 s, bounded).
- **E66** `scripts/e66_triggered.py`, `queue_week13.sh` (observer called on the three-head tracker's step changes, 25 s budget): primary met by 0.4, timing not restored.
- **E65** `scripts/e65_sparse.py`, `queue_week12.sh` (dev38_clean thinned to ≥ 25 / 12 s between calls): not met; a note per 25 s costs 10 points, mostly timing.
- **E64** `PROTO_HEADS=3` / `PROTO_OBS=0` in `scripts/proto_live.py`: three heads live alone met; with the observer not real time.
- **E63** `scripts/fusion/e63_bootstrap.py` (video bootstrap of matched-false-step gains): three-head gain robust, pair gain not.
- **E62** `scripts/proto_live.py` (paced live prototype: pair tracker each second + K2 observer every 4 s): faithful, not within the delay limits.
- **E61** `scripts/e61_share.py`, `queue_week11.sh` (observer alone / encoders alone / both, 16_3 300 s): not met as ruled; both within budget.
- **E60** `E59_WHICH` / `E59_OUT` in `e59_whether_which.py`, `E58=4` in `e56_matched.py`: not met (+1.2 online with K1 phrases).
- **E59** `scripts/fusion/e59_whether_which.py`, `E58=3` in `e56_matched.py`: not met by 0.9 (56.5 vs 57.4 % online); best tracker so far.
- **E58b** `E58=2` (log γ grid on the eight retrieval heads): no candidate; retrieval does not separate step moments.
- **E58** `E58=1` in `e56_matched.py` (screen of 14 saved heads at matched false steps): no candidate; retrieval heads unmatched.
- **E57** `E54_ENCS` / `E54_OUT` in `e54_late.py`, `E57=1` in `e56_matched.py` (pairs of heads): **met**, SigLIP 2 + DINOv2
  online 53.4 % at 326 ms / s vs three heads 54.4 % at 878 ms / s.
- **E56b** `E56B=1|2 scripts/fusion/e56_matched.py` (online / lag-32 wide grid), `E56B=1 e56_review.py` (blind page
  `results/fusion/e56b_review.html`, 35 clips): **met** online, 54.4 % vs 47.4 % at fewer false steps.
- **E56** `scripts/fusion/e56_matched.py` (`other` bias γ chosen leave one out at SigLIP 2's false-step rate), `e56_review.py`
  (blind page `results/fusion/e56_review.html`, 32 clips): **met**, late fusion 69.9 % vs 57.3 % at matched false steps.
- **E55** `scripts/fusion/e55_verify.py`, `queue_week10.sh` (Qwen3.5 4B multiple choice on two frames at the tracker's least-sure calls): not met (56.3 vs 60.6 %).
- **E50** `scripts/e50_none_filter.py` (K2 v3 memory without "ACTION: none." segments, local 9B reader): not met (+2 overall, `now` −10).
- **E54** `scripts/fusion/e54_late.py` (lovo heads saved to `data/e44_post/lovo_{enc}`, geometric-mean fusion, call-confidence AUROC): both rules not met.
- **E53** `scripts/fusion/e53_selftrain.py` (one round of pseudo-labels ≥ 0.9 from the lag-32 tracker, head refit): not met (58.4 vs 60.6 %).
- **E52** `scripts/fusion/e52_erlang.py` (wraps FU9: Erlang sub-state chains, k by method of moments ≤ 4): not met (60.8 vs 60.6 %).
- **E51** `scripts/fusion/e51_segments.py` (segment / 5 s geometric-mean pooling of FU9's posteriors, `data/e44_post/e51_*`):
  not met (57.7 vs 60.6 %).
- **E49** `scripts/e49_anchored.py`, `queue_week9.sh` (DINOv2 patch tokens pooled in E41's hand boxes, `data/emb1/dinov2_l14_{anc,cls_anc}`):
  not met (47.0 vs 55.7 %).
- **E47** `scripts/fusion/e47_pretrain_tcn.py` (TCN pretrained on other recipes' verb families): not met; `queue_week8.sh`
  (SigLIP 2 of other recordings) stopped. **E48** `scripts/e48_doneness_prompts.py` (prompt pairs on E40b's crops, T185): not met.
- **E46c** `scripts/fusion/e46c_cross_recipe.py` (`e46_tcn.run` takes a training list): TCN beats logistic across
  recipes by + 14.2 / + 4.2 points; rule (+ 5 both ways) not met; E46b dropped.
- **E46** `scripts/fusion/e46_tcn.py` (causal dilated TCN, leave one video out, 3 seeds → `data/e44_post/tcn_*`):
  tracker rule not met (57.9 %); per-second argmax 53 → 62 %.
- **E45** `scripts/fusion/e45_concat.py` (`data/emb1/cat_*`: unit-norm encoders concatenated at SigLIP 2's times): not met
  (61.2 % right, 7.4 % false steps vs SigLIP 2 60.6 / 11.4 %).
- **E40b** `scripts/e40b_pan_drift.py`, `queue_week7.sh` (OWLv2 pan crop → SigLIP 2 / DINOv2 / CIELAB drift since the pour):
  not met (within-cook ρ 0.24 vs whole frame 0.59).
- **E41** `scripts/e41_hand_crops.py` (fixed lower box and OWLv2 hand box → DINOv2-L, `data/emb1/dinov2_l14_{lowc,hand,fr_*}`),
  `queue_week6.sh`: no crop helps (best 55.5 vs 55.7 %); not adopted.
- **E43a result**: streaming observer not adopted (verb named 70 vs 75 %, lift +24 vs +26, 4.8 s per call).
- **E43a** streaming observer: `MlxVisionLanguage._ask_stream` (episode of 4 chat turns with frames, mlx-vlm
  prompt cache), variant `food_any_stream4`; **E39c** variant `food_any_hint39`; `scripts/queue_week2.sh`.
- `scripts/claim_review_page.py` (blind clip page, ≤ 3 options, sources hidden); `scripts/fusion/fu9_review.py`.
- References T158–T181 (`Notes/07`): streaming VLM memory, step tracking / CaptainCook4D alerts, verb heads,
  state change, hallucination probes, hands. Qwen3.5 found to be a hybrid (Gated DeltaNet + attention).

### Added — deployment write-up (theory), 2026-11-17

- `Notes/23-deployment.md`: pipeline as measured, compute budget (Mac measured, 5090 estimated), departures
  from the PIC with evidence, alert classes that work / do not (order not viable with K2 v3; doneness has no
  K2 input), requirements on K2, three study options for the author.

### Measured — FU8 (suggestion wording), 2026-11-17

- `scripts/fusion/fu8_wording.py` → `results/fusion/fu8_wording.md`, `fu8_messages.jsonl`: Gemma 4 E4B 83 %,
  Qwen3.5 4B 92 % pass the code check (60–61 % with the missing step's verb required); template kept.
- `scripts/fusion/fu8_review_page.py` → `results/fusion/fu8_review.html`: blind page for the author's labels.

### Measured — FU7 (waiting for a pause), 2026-11-17

- `scripts/fusion/fu7_pause.py` → `results/fusion/fu7_pause.md`: K2's steady-memory / idle-note signals
  are on 38–66 % of the time and fall inside gold steps as often as chance; not adopted. Decision:
  non-urgent suggestions are visual and immediate; audio only for K1 safety bounds.

### Measured — FU6 / FU6b (how good must K2 be), 2026-11-17

- `scripts/fusion/fu6_noise_sweep.py`, `fu6b_spurious.py` → `results/fusion/fu6_noise_sweep.md`, `fu6b_spurious.md`:
  detectors once per violated step; a parent counts as seen after two labels (FU6b). Order / omission alerts
  meet the rule only at silence ≤ 0.25 and spurious ≤ 0.04 per call; K2 v3 is at 0.64 / 0.072.
  `fu4_detector.py`, `fu6_noise_sweep.py` made importable.

### Measured — FU4 (synthetic order / omission deviations), 2026-11-17

- `scripts/fusion/fu4_detector.py` → `results/fusion/fu4_detector.md`: with K2 v3's labels no detector meets
  the rule (best 42 % recall at 0.84 false alerts / 10 min, precision 33 %); oracle labels 99 %. The DAG tracker
  explains violations as unseen parents. `scripts/fusion/fu3_tracking.py` made importable (output unchanged).

### Measured — FU5a (dev errors that are K1 deviations), 2026-11-17

- `scripts/fusion/fu5a_k1_deviations.py` → `results/fusion/fu5a_k1_deviations.md`: 1 / 26 order errors and
  0 / 11 missing steps on K1 steps break K1's REQUIRES; FU5 needs an author decision on the reference.

### Measured — FU2, FU3, FU3b (Fusion matching and step tracking), 2026-11-17

- `scripts/fusion/fu2_llm.py` (Qwen3.5 9B local, one answer per distinct note; named options after a
  position-bias fix), `scripts/fusion/fu2_matching.py` → `results/fusion/fu2_matching.md`: per-channel
  matching adopted (precision 41 vs 15 %); LLM tie-break not (+4); no arm reaches 0.7 per call.
- `scripts/fusion/fu3_tracking.py` → `results/fusion/fu3_tracking_{B,C,D}.md`: online HMM / chain /
  REQUIRES-DAG priors +2 at most; fixed-lag 32 s DAG over the LLM matcher 43 vs 33 % (FU3b rule met).
- Decision: Fusion's step belief = REQUIRES DAG + 32 s fixed lag; LLM matcher on the 5090, arm B on the Mac.

### Measured — FU1 (Fusion noise model), 2026-11-17

- `scripts/fusion/fu1_noise.py` → `results/fusion/fu1_noise.md`: wrong K1 evidence persists 30 %
  (base 6 %); 3-of-4 gives 0.43 spurious conflicts / 10 min on clean videos (raw 6.2); contradictions
  13 % on error steps vs 9 % on correct ones: errors must come from the step tracker.

### Added — Fusion research started, 2026-11-17

- `Notes/22-fusion-research.md`: two literature passes (T88–T155 in `Notes/07`), K1 coverage of
  CaptainCook4D dev (43 % of steps, 68 / 164 errors), design (per-channel matching, step belief over
  REQUIRES, CUSUM per expectation, budget-calibrated policy), FU1–FU8 offline plan.
- `scripts/fusion/fa_sim.py`: false-alarm back-of-envelope (raw vs k-of-n vs CUSUM).

### Decided — E34c not adopted (option), E35 parked; K2 experiments closed for now, 2026-11-17

- E34c understanding 50 vs 46 % (+4 < 5): K2 v3 stays on the Mac; the split observer is the deployment option
  (food 83 %, identity 90 %, twice the calls).
- E35 parked (11 test questions, 4 wrong links); no promising K2 experiment left → commit, Fusion research.

### Added — E34c split observer (offline), 2026-11-17

- `scripts/e34c_split_observer.py`: dev34 notes + dev38_clean items → `dev34c`; `scripts/queue_weekend17.sh`.

### Decided — E34b not adopted, 2026-11-17

- `thing_nomenu` (Thing line, no menu, code matcher): food correct 77 % (same as with the menu,
  83 % with no Thing line), recall lift +27, E30b identity 71 % and 3 / 11 "different" (K2 v3: 90 %,
  6 / 11). The food cost comes from the Thing line; the menu does identity work. K2 v3 stays.

### Measured — E34, E30b; queued E34b, 2026-11-17

- E34: without anchoring, food correct 83 vs 77 %, action wrong 12 vs 15 %, understanding 51 vs
  46 %; the menu pulls food notes towards known things.
- E30b `scripts/e30b_identity_code.py`: identity from item ids by code; the reader-scored drop
  (84 → 46 %) was the reader; by code E38 is not worse (90 vs 77 %), coverage fell with E37a.
- E34b `thing_nomenu` (Thing line, no menu, code matcher); `scripts/queue_weekend16.sh`.

### Decided — E37d not adopted, 2026-11-16

- 2×2 grid of t−3…t: action wrong 15 → 11 %, "holding" 27 → 18 %, but recall lift +26 → +16
  (add 74 → 61, heat 13 → 0 steps named): the grid favours ongoing motion and loses brief actions.

### Added — E34 no-anchor arm, 2026-11-16

- `food_noanchor` variant (no menu, no Thing line); `scripts/queue_weekend15.sh` runs `dev34`, scores,
  identity for dev21c / dev38_clean / dev34.

### Added — E37d grid observer, 2026-11-16

- `grid4` variant: frames at t−3, t−2, t−1, t tiled 2×2 into one image (`vlm._tile`,
  `bench._with_history`), IG-VLM style [T83]; `scripts/queue_weekend14.sh` (smoke, run, scores).
- E38b: pointer strip changes nothing measurable (lift +26, understanding 46 vs 48 %, food
  correct 77 % both); kept for cleaner memory text.

### Decided — E38 adopted (observer `food_any`), 2026-11-16

- Food line asks for the food the hands work with, not only the pan or bowl: "none visible"
  46 → 20 %, food correct (local judge) 57 → 77 %, now 34 → 50 %, understanding 46 → 48 %,
  action wrong 10 → 13 % (at the rule's limit), recall lift +28 → +26.
- `memory._clean` strips a registry pointer ("= 3") copied into the food line (28 % of lines);
  `dev38_clean` re-scored by `scripts/queue_weekend13.sh` (E38b).

### Decided — E36b: claims memory kept, 2026-11-16

- Each claim judged alone: later claims are true more often than first ones (food wrong 6 vs 35 %,
  action 7 vs 14 %); claim-level food truth 76 %. The entry-level drop was the judge on long lines.
- Local reader deterministic: `dev32b` understanding identical to `dev37a_cl1`.

### Decided — E32b not adopted; E38 queued, 2026-11-16

- Token confidence does not flag false notes: action AUROC 0.45 (rule ≥ 0.65); food 0.26, an
  artefact of "none visible" (92 of 111 food notes judged wrong).
- Cause: the food line asks only about the pan or bowl. New variant `food_any` in
  `config/k2_observe.yaml`; `scripts/queue_weekend12.sh` runs `dev38` + recall, judge, understanding.

### Changed — report, 2026-11-16

- `results/report/index.html` + PDF (18 pages): weekend bottom line (K2 v2), three answered
  questions (local scoring E29, precision vs recall E31/E37a, item lists E33), an E29–E37 card,
  open questions (E23 / E26 closed; E36b, E32b, E35 added). Sources T65–T87.
- E32b smoke passed (confidence logged); full `dev32b` run started 12:14.
- `dev32b` = `dev37a` word for word (2,759 / 2,759 calls): the observer is deterministic at
  temperature 0; observer run-to-run noise is zero on one machine.

### Measured — K2 v2 understanding, 2026-11-16

- `dev37a_cl1` (verb list + claims memory), local reader: 46 % (dev37a 47 %, dev21c_cl 50 %);
  within noise. Local judge: action wrong 17 → 10 %, food correct 65 → 57 % (one verdict per joined
  entry; per-claim judging E36b added to TODO). `_cl2` (support 2): 45 %, action wrong 11 %, food 61 %, no different: support stays 1.
  Identity (E30): dev37a_cl1 84 % balanced vs dev21c 74 % (11 "different" items: not worse).

### Added — E32b, 2026-11-16
- `vlm.py`: `K2_CONF=1` logs per-line token confidence (MLX, `obs.measures`); `scripts/e32b_confidence.py`,
  `scripts/queue_weekend9.sh` (K2 v2 eval), `scripts/queue_weekend10.sh` (dev32b).

### Decided — E32a, 2026-11-16
- Self-consistency filter on claims not adopted (judge "wrong" 22 / 21 / 23 %, verdict flips both ways).

### Decided — E37, 2026-11-16
- Observer = `verb_list` (anchor_names2 + a 13-verb list): recall lift +16 → +26, judge
  "wrong" 25 → 17 %, understanding not worse. Verb-head hints (E37c) not adopted.
- E26 `kitchen` prompt: met its rule (non-recipe false 40 → 30 %) but superseded by `verb_list`.

### Decided — E33, 2026-11-16
- Known item list not adopted: recall up (lift +16 → +24 / +24 / +18) but food precision down
  (66 → 63 / 59 / 61 %); net F1 gain only for the recipe's own list.

### Decided — E36, 2026-11-16
- `config/k2_memory.yaml`: `segment_text: claims` (was `first`): recall 26 → 33 %, local understanding
  43 → 50 % / 47 → 47 %, local-judge action wrong 25 → 22 % on the same segments.

### Added — E32a, 2026-11-16
- `memory.py`: `claims_min_support` / `claims_support_cos` (self-consistency filter for the claims
  memory; default off). Rebuilt `dev21c_cl2`, `dev21c_cl3`; `scripts/queue_weekend8.sh`.

### Decided — E29 / E30 / E31 judge, 2026-11-15
- Local vision judge (Qwen3.5 9B MLX) adopted for relative note precision (author agreement
  33 / 56 exact, 88 % true-vs-wrong; over-counts "wrong" ×2). `scripts/queue_weekend6.sh`.
- E23 follow-up: MiniCPM-V 4.7 1B dropped (local score 29 % vs the 4B's 47 % on the same gate + 3 s rule).
- E30 identity questions: anchoring (dev21c) 74 % balanced accuracy vs 0–17 % without items.
- Local reader (Qwen3.5 9B MLX 4-bit, thinking off) **not adopted** as the understanding reference
  (Spearman 0.77 < 0.8, code-scored agreement 73 % < 75 % over 20 run-models); kept as a screen:
  local gaps ≥ 8 points read as real, smaller ones wait for DeepSeek after the reset.
- `understanding.py`: tolerant `parse_json_list`; `scripts/e29_reparse.py`, `scripts/e29_compare.py`.

### Changed — E21 / E23, night of 2026-11-13
- E21 Thing prompt: worked example on its own line instead of `<placeholders>` (smoke 2: copied
  14 / 35 times); empty menu reads "(nothing yet: anything you see now is new)".
- `anchor.py`: parser rejects copies of the instruction or example and strips `< >`; pointer veto
  also on colour or material conflict (checked separately; words of the state count, `attrs_of`);
  "hand" things become `none`; `menu_state` option (names-only menu, variant `anchor_names`).
- `scripts/e21_anchor_audit.py`: echo / frozen rates, replay vs live agreement, refs vetoed column,
  `results/e21_anchor_{run}.json`.
- Queues: `queue_overnight2.sh` stopped (smoke 2 failed in a way its check missed);
  `queue_overnight3.sh` ran smoke 3 then was replaced by `queue_overnight4.sh` (dev21 → dev21n →
  read the less-echoing arm, 2 passes → dev26, 1 pass → dense01 → dev23f). Reader passes cut to
  fit the OpenRouter key ($4.05 left).

### Added — E27 offline, E28 pilot (2026-11-13 afternoon)
- `scripts/schedule_explore.py`: calling schedules from dense notes × memory rule, E24 metrics
  (`results/schedule_explore.md`); runs `dsx_*`.
- `src/k2_bench/hololens.py` (CaptainCook4D HoloLens pickles with an allow-list),
  `scripts/e28_align.py` (pose ↔ GoPro offset per window); pose files for 22_137, 16_44 in
  `data/datasets/hololens/`; downloader repo in `data/vendor/cc4d_downloader` (read, not run).

### Added — report PDF and 3D note (2026-11-13)
- `scripts/report_pdf.py`: A4 PDF of the report for sending (`results/report/K2_results_report.pdf`;
  print version without the experiment details; headless Chrome; page numbers with
  `uv run --with pypdf --with reportlab`).
- Report: anchoring examples (`img/anchor_16_44_*.jpg`), E24 / E21 answered rows, the author's two
  reviews, E26 partial result, E27 and E28 rows, figure 1 bars for E21 and E26.
- `Notes/20-k2-spatial-anchoring.md` (3D anchoring: evidence, routes, next steps); bibliography T64;
  EXPERIMENTS E27 (free calling with the 3 s rule) and E28 (3D position veto) planned.

### Added — weekend experiments (2026-11-14, no API)
- Local reader / judge: `K2_READER=local:<hf id>` (understanding, separate cache files) and
  `e20_note_truth.py --judge local:<hf id>` (vision judge, mlx-vlm); Qwen3.5 9B MLX 4-bit downloaded.
- `scripts/e29_compare.py` (local vs DeepSeek), `scripts/e30_identity.py` (identity questions from
  the author's audit), `scripts/e31_recall.py` (step recall vs chance), `scripts/rebuild_memory.py`
  (memory under other settings into a new run).
- `memory._segments(text="claims")` / config `segment_text` (E36; default stays `first`).
- Queues: `queue_e29.sh`, `queue_weekend2.sh`, `queue_weekend3.sh`.
- `Notes/21` (precision, item lists, online re-ID) and references T65–T80 in `Notes/07`.

### Decided — E21c (2026-11-13, provisional)
- Anchoring variant `anchor_names2` (revive retired non-storage things; storage things link only
  with a shared colour / material or within 10 s) replaces `anchor_names`: duplicates 97 → 18 on
  dev, 7 / 11 of the author's wrong links blocked, 4 / 78 right ones split. Understanding read
  after the API reset.
- `scripts/e21c_counterfactual.py`: checks a registry rule against the author's audit labels.

### Decided — author reviews (2026-11-13)
- E24: `min_segment_s` 6.0 → 3.0 in `config/k2_memory.yaml` (blind page: new rule wins 15 / 18).
- E21c: `Registry(revive=, storage_strict=)`, `STORAGE` heads, variant `anchor_names2`,
  `scripts/queue_e21c.sh` (from the anchoring audit: 88 % same; wrong links all storage things).
- Author labels kept in `data/author/`.

### Decided — E21 anchored items, arm B (2026-11-13, provisional)
- Observer variant `anchor_names` (names-only menu) adopted for K2: 46 % vs 42 % understanding,
  echo 26 → 4 %. `anchor.py`: an established vague entry ("item", "object") is no longer renamed
  by a specific pointer (dev21 merged a food item into the cutting board); `e21_anchor_audit.py`
  builds the author page from the run's stored items.

### Added — E23 result (2026-11-13)
- `scripts/subset_understanding.py`: a run's understanding on a subset of videos from cached
  answers (no API). Decision: Qwen3.5 4B stays; MiniCPM-V 4.7 1B promoted to a full dev run.

### Added — overnight 2026-11-12/13
- E21 anchored memory: `src/k2_bench/anchor.py`, observer variant `anchor`, `items` memory track,
  runner passes video time to stateful observers, `scripts/e21_anchor_audit.py` (statistics +
  author audit page).
- `scripts/dense_select.py` (schedules from dense notes), `scripts/queue_overnight.sh`
  (smoke21 → E23 → dev21 → dense01; replaces `queue_e23.sh` as the launcher).
- E20b: `scripts/e20_note_truth.py --run --model --standard author --only-author-keys`; per-model
  note truth on `devall01`.
- `memory._segments(compare=first|previous)`, `text_compare` key (E24); `scripts/e24_memory_rule.py`.
- Results report `results/report/index.html` with figures (`scripts/report_figures.py`).
- `Notes/19-k2-design.md`: K2 design v1 (decided / provisional / open).

### Removed — E22 (2026-11-12)
- Qwen3-VL 8B MLX dev run dropped from the queue (author prefers efficient models; 8B ties the
  4B blind). E23 now starts right after E15e / E19.

### Added — E24 pre-registered (2026-11-12)
- From the author's blind review: the memory's 6 s flicker merge hides one-call changes on a
  4 s clock; memory-only rebuild arms in `EXPERIMENTS.md` E24.

### Added — blind moment review (2026-11-12, author)
- `scripts/moment_scores.py` scores a review (mean rank, wins, false, by kind / third / video).
  First result: Flash 1.39, Qwen3-VL 8B 1.89, Qwen3.5 4B 1.94 (`AUTHOR_REVIEW.md`).
- `scripts/moment_pages.py`: the author ranks ≤ 3 models at 15 s clips (per third of a video:
  one key moment, one random; seed 0), models shown as A / B / C in a new order per clip,
  names hidden until revealed; ranks, "says something false" and notes download as JSON.
  First page: `results/runs/devall01/focus/moments.html` (18 clips, 22_137 / 16_44 / 22_26).

### Results — E18s (2026-11-12)
- Look again with SigLIP 2 retrieval: 45 % vs 42 % (within noise), false yes 20 % vs 15 %.
  E18 closed, not adopted (with E18g 38 %).

### Added — published kitchen / real-time benchmarks (2026-11-12)
- `Notes/18-k2-external-benchmarks.md`: outside benchmarks vs ours, pair by pair (8 of 9 agree
  or tie, 1 pending E22/E23); update with every new model.
- `Notes/07` T54–T59: VSAS-Bench, Ego-MC-Bench, EgoStream, ProactEgoMem, HD-EPIC VQA and
  others, with the scores of our models' relatives. No paper tests Qwen3.5 4B on kitchen
  awareness; none uses CaptainCook4D for VLM evaluation.

### Changed — objective restated by the author (2026-11-12)
- K2's goal is the best model for real-time awareness in a kitchen, not the best model for egg
  recipes; eggs are only the test content. Recorded in `AUTHOR_REVIEW.md` §1.

### Results — E13 / E14 / E14c (2026-11-12)
- 3-pass scores 36 / 39 / 39 % vs 42 % reference: no improvement; defaults unchanged (`cap`
  schedule, default observer). Tables in `EXPERIMENTS.md`.

### Changed — E21 design from the anchoring literature (2026-11-12)
- VLM picks from a numbered menu (`REF / NEW / NONE`), code owns identities, bounded registry
  with decay, deterministic matcher, optional container re-ID; anchoring metrics. Papers
  [T45]–[T53] in `Notes/07`, summary `Notes/17` D12.

### Added — author review (2026-11-12)
- `AUTHOR_REVIEW.md`: every author comment, ranking and label so far, with the metrics for the
  same videos and where they differ; linked from `EXPERIMENTS.md`, `Notes/13`, `Notes/17`.
- Review pages show a saved author ranking (`results/runs/{run}/author/`) and pre-fill the form
  with it.

### Added — E23 setup (2026-11-12)
- Six light MLX VLMs in `config/models.yaml` (Qwen3-VL 4B / 2B, LFM2.5-VL 1.6B, MiniCPM-V 4.7
  1B, SmolVLM2 2.2B, Ministral 3 3B); `scripts/queue_e23.sh` screens them after E22.

### Added — E22 setup (2026-11-12)
- Model `qwen3vl_8b_mlx4` (`mlx-community/Qwen3-VL-8B-Instruct-4bit`); `scripts/queue_e22.sh`
  runs `dev22` in `dev06b`'s setting once the GPU queue is empty. Author ranking of
  `devall01` 22_137 saved in `results/runs/devall01/author/`.

### Added — focused review pages (2026-11-12)
- `scripts/focus_pages.py`: per-video pages for up to 3 models of a run from cached answers
  (`write_pages(..., sub, grid)`); `devall01/focus/`: Qwen3.5 4B, Qwen3-VL 8B, Gemini Flash.
  Author: 3 models is the most worth comparing by eye.

### Added — E20 note truth (2026-11-12)
- `scripts/e20_note_truth.py`: vision judge rates K2's notes against frames, blind to the
  recipe; author check page `results/e20/review.html`. Results in `EXPERIMENTS.md` E20.
- Author labels (`results/e20/author_labels.json`) and ranking of `16_17`
  (`results/runs/dev06b/author/`) saved; E21 anchored memory pre-registered.

### Fixed — E15e / E18 / E19 (2026-11-12)
- Per-video understanding pages play the original CaptainCook4D video when the run has no
  rendered overlays (was: no video); `dev06b` pages rebuilt from cached answers. The page uses
  `data/review_video/{vid}.mp4`: the 360p file remuxed with the index first and only video +
  audio (`ffmpeg -map 0:v:0 -map '0:a:0?' -c copy -movflags +faststart`), because the browser
  did not play the original from disk.
- `scripts/serve_review.py`: serves `k2/` on 127.0.0.1:8765 with byte ranges; Safari plays no
  video from a `file://` page, so open the review pages through it.
- `CRadioEncoder` snaps the input to a supported resolution; `EupeEncoder` accepts `.pt`;
  `VJepaClipEncoder` downloads the official checkpoint (the hub code points at localhost);
  SigLIP 2 `embed_text` truncates at 64 tokens.
- `scripts/e15e_light_models.py --uniform`: 1 fps stream (`data/emb1/`), baselines from
  `devmac02`. `scripts/queue_fixes_e15e_e18.sh` re-runs E18s, E15e and E19; E18s run 1
  moved to `data/runs/invalid/`.

### Added — E15e / E18 / E19 machinery, not yet run (2026-11-12)
- Encoders `cradio4_so400m` (C-RADIOv4, `trust_remote_code`), `eupe_vits16`, `eupe_vitb16`
  (EUPE: clones `facebookresearch/eupe` into `data/vendor/`, torch.hub local),
  `VJepaClipEncoder` (V-JEPA 2.1 via torch.hub `facebookresearch/vjepa2`).
- `boundaries.score` (F1 vs shifted chance, shared by E15 / E15e).
- Reader-log mode `look` (`K2_READER_LOG=look`): memory + `{video}.look.json` lines.
- Optional extra `light` (`sentence-transformers`, `einops`) for EmbeddingGemma 2 and V-JEPA.
- Scripts `e15e_light_models.py`, `e18_look_again.py`, `e19_cpu_cost.py`,
  `queue_after_e14.sh` (3-pass scoring of E13/E14/E14c, then E15e, E19, E18).
- Test `test_look_text_adds_looked_again_lines` (27 tests).
- Not launched: running the queue (third-party model code + new packages) needs the
  author's approval.

### Added — reader passes; light-model boundaries (2026-11-12)
- `k2 understand --passes N`: N independent reader passes of the same memory, every metric
  averaged, per-pass understanding in the report (cached as `{video}.understanding.pN.json`;
  pass 1 keeps the old file name). Reason: the reader is not repeatable (test-retest `dev06r`).
- `src/k2_bench/boundaries.py`: embedding prediction-error boundaries (E15).
  `memory.segments_at`, `memory.build_with_cuts` (E15b), `memory.snap_starts` (E15c).
  Scripts `e15_vision_boundaries.py`, `e15b_build.py`, `e15c_build.py`, `e15d_build.py`.
- Tests: cut-based segments, vision boundaries, snapping (26 tests).

### Added — E13–E15 machinery (2026-11-12)
- `k2 run --schedule events [--max-idle 8]` (E13): within the call cap, gate *event* frames
  first; a heartbeat frame only after `max_idle_s` without a call. Default `cap` unchanged;
  the run records its schedule in `meta.json` and keeps it on resume.
- Prompt variant `change` (E14, `config/k2_observe.yaml`): the VLM sees its previous note and
  answers Food / Action / Changed. `_VLM.reset()` per video; such models run sequentially.
  `memory.py`: when a `changed` field exists, segments start on "yes" (`_segments_by_flag`),
  no wording threshold or flicker merge; `changed` is not a memory track.
- Understanding: `when_onset` (answer within −5 / +10 s of the true start, EgoSDQES) and a
  presence recall / false yes column in the report.
- `scripts/gate_chance.py` (gate event recall vs its own shifted frames),
  `scripts/e15_vision_boundaries.py` (E15), `scripts/run_e13_e14.sh`.
- Tests: event-priority schedule, change-flag segments (23 tests).

### Added — reader-log variant `calls` (2026-11-12, E08 run 4)
- `K2_READER_LOG=calls k2 understand`: the reader sees every VLM observation at its own time
  instead of K2's merged segments (which keep only their first text). Answers cached as
  `{video}.understanding.calls.json`; the tag records the log mode. Default unchanged.
- Test `test_calls_text_keeps_each_observation` (21 tests).

### Added — `K2_DEVICE` override (2026-11-12)
- `pick_device()` honours `K2_DEVICE` (e.g. `cpu`), so `k2 understand` / `k2 eval` can
  post-process on the CPU while an MLX run holds the GPU (one-GPU-job rule).

### Changed — Gemini 3.1 Pro merged into devall01 (2026-11-12)
- `devapi02` resumed under its stored PIC gate; all 14 dev videos done; `devall01` re-merged
  (`devmac02, devapi02, devmlx02`), re-scored (`k2 eval`) and understanding report rebuilt with
  CIs and answered-only columns (E08 result 1).

### Added — prompt variants, generic memory tracks, CIs (2026-11-11, E08)
- `k2 run --observe NAME`: VLM prompt variants in `config/k2_observe.yaml` (`entities`: up to
  4 items in use, each "item: its state", plus action). The run records its variant and keeps
  it on resume, like its gate.
- K2 memory builds one text track per answer field (food / action, or items / action).
- `split_fields`: multi-line fields, labels after ";" on one line, unlabelled leading text.
- Understanding report: 95 % bootstrap interval over videos; order and when accuracy among
  answered questions (separates "not recorded" from "recorded wrongly").
- Judge check on 25 `now` judgements: 22 / 25 exact agreement
  (`results/understanding/judge_check_dev.md`). Tests 20/20.

### Changed — egg doneness is Fusion's, not K2's (2026-11-11, author decision)
- `Notes/15`, `12` Q1, `16` (E09 rescoped, egg-state timeline moved to Fusion), `17`, TODO.

### Added — understanding evaluation (2026-11-11, E08)
- `k2 understand`: frozen questions from gold (now / when / order / presence / error), answered
  by a fixed reader from K2's memory only; per-model scores in `results/runs/{run}/
  understanding.md`; per-video pages for judging and ranking by hand.
- CaptainCook4D error annotations fetched (`errors.csv`, `convert_errors`).
- `config/understanding.yaml` (reader model, reasoning). Tests 19/19.

### Added — next-experiment plan with real-time precedents (2026-11-11)
- `Notes/16-k2-next-experiments.md`: real-time systems (StreamMind, VideoLLM-online,
  ProVideLLM, Vinci / Vinci2, Egocentric Co-Pilot, CookAR, Em-Garde, YETI) and the experiments
  that fix the K2 architecture (E06, E08–E10) and hardware (H1–H5); references `[T11]`–`[T17]`.

### Changed — K2 is evaluated on understanding, not step recognition (2026-11-11, author decision)
- `Notes/15-k2-understanding.md` (thesis text): why (PIC §2.1, §3.1, §4.7), what the
  literature scores, and the new primary layers: entity-state timeline, memory questions,
  CaptainCook4D error events. Step macro-F1 and boundary F1 become diagnostics.
- `Notes/07-bibliography.md`: references added after the PIC, `[T1]`–`[T10]`, each with where
  it is used. `Notes/12` Q1 revision; `EXPERIMENTS.md` reading note; TODO updated.

### Added — boundary precision, F1 and chance level (2026-10-27, E04)
- `k2 eval` K2-alone table: boundaries per minute, recall ±2 / 5 / 10 s, precision and F1 at
  ±5 s, and a chance level (the model's own boundaries shifted at random within each video,
  200 seeded shifts). Recall alone rewarded over-segmentation. Test added (18/18).
- E04 figures read `results/runs/devall01/metrics.json`; `e04_boundary_recall.png` replaced by
  `e04_boundary_vs_chance.png`.

### Fixed — one shared heartbeat in the depth + settle gate (2026-10-26, E03b)
- Depth score and settle each ran their own heartbeat: twice the heartbeat frames, events
  masked as `heartbeat`, settle novelty reference reset by heartbeat frames. Now
  `gate.union_reasons` runs the detectors without heartbeats and applies one heartbeat to the
  combined stream. Dev: 80 → 87 % dropped, event recall ±2 s 91 → 93 %, gap unchanged (3.24 s).
- `k2 gate-eval` reports event recall at ±0.5 / 1 / 1.5 / 2 / 3 / 5 s; figure
  `e03_recall_by_tolerance.png`.

### Added — figures (2026-10-26)
- `scripts/figures.py` → `results/figures/*.png`: E03 view stability around step starts and per
  step, gate trade-off, gate variants; E04 provisional boundary recall, step recognition, egg
  state during `cook` (from `results/analysis/e04_preview_dev.json`, 8 models under E04's
  gate). matplotlib via `uv run --with` (not a project dependency).

### Fixed — resumed runs keep their own gate (2026-10-26, E04)
- `k2 run --resume` recomputed gate decisions from the current `gate.yaml` while the run's
  metadata kept the gate it started with. A run now always uses the gate in its `meta.json`
  (warning if `gate.yaml` differs). Gate mode `ssim_or_depth` (name before E03) is read as
  `pic`. Test added (16/16).

### Fixed — SigLIP 2 on transformers 5 (2026-10-25, E04)
- `get_image_features` / `get_text_features` return a model output in transformers 5; the
  encoder now takes `pooler_output` (tensor still accepted for 4.x).
- Between models the runner also clears MLX's buffer cache (Mac out of memory, E04).

### Added — experiment records (2026-10-25, author request)
- `EXPERIMENTS.md` (one entry per experiment, aborted ones included), `TODO.md`, this file.
- `k2 eval` and `k2 gate-eval` also write to `results/` (committed): report, metrics and run
  metadata. `scripts/view_stability.py` writes `results/analysis/`.

### Changed — gate: depth score + settle + heartbeat (2026-10-25, E03)
- `config/gate.yaml` `mode: depth_settle`, `max_gap_s: 3.0` (was `pic`, 2.0). Settle gate:
  forward the first steady frame after head movement if the view is new (CPU SSIM).
- Every gate records why it forwarded a frame (`first`, `ssim`, `depth`, `settle`,
  `heartbeat`); `k2 gate-eval` compares variants, with recall counted on event-driven
  forwards only. `--sweep` tunes settle parameters, dev only.
- Notes: `04` §4.4 erratum (PIC states SSIM backwards) and "when to look / when to speak";
  `04` §4.9 pause signal for the policy; `12` Q2 metrics; `13` settle gate added.

### Changed — K2 does not know K1 (2026-10-25, author decision)
- Models are **observers**: `observe(frame) -> Observation` (text in their own words, image
  embedding, or measures). Removed every K1 label from K2 prompts (`config/k2_observe.yaml`).
- `memory.py` (K2): food / action / scene segments and SES transitions in K2's own terms
  (`config/k2_memory.yaml`).
- `fusion_align.py` (Fusion side): maps observations to K1 labels using
  `config/fusion_vocab.yaml` (was `prompts.yaml`); smoothing moved here.
- Report scores K2 alone (boundary recall ±2 / 5 / 10 s, segments per minute) and K2 +
  alignment (step recognition, egg view) separately; overlay panel shows K2, Fusion, gold.
- `dinov2_l14` observer added (embeddings for a later probe). Probes are now Fusion-side.
- Notes: `04` §4.5 / §4.7 / §4.8 revisions; `12` bias control "K2 independence" and the two
  scoring layers; `13` K1-constrained decoding removed.
- E01 aborted (see EXPERIMENTS.md).

### Added — quality runs without the 5090 (2026-10-25)
- MLX 4-bit backend (`MlxVisionLanguage`, `uv sync --extra mlx`): Gemma 4 E4B / E2B,
  Qwen3.5 4B / 2B, Molmo2 8B on the Mac.
- OpenRouter backend for VLMs (Qwen3-VL 8B, Qwen3.5 9B, Gemma 4 26B / 31B, Qwen3.6 27B, Gemini
  Flash / Pro): parallel calls, provider recorded per call, retries with Retry-After, failed
  calls recorded instead of crashing, `--resume`.
- Frames of non-public datasets are never sent to APIs (`datasets.yaml` `public`).
- `k2 merge` combines runs from different machines; the report has a "Ran on" column.
- Notes: `12` "Quality before runtime".

### Changed — one public dataset (2026-10-25, author decision)
- CaptainCook4D is the only public dataset for the thesis; Ego-Exo4D removed. Rationale:
  `Notes/14-k2-dataset-choice.md`.

### Added — benchmark scaffold (2026-10-25)
- `k2` CLI: `fetch`, `convert`, `run`, `render`, `eval`, `review`, `models`.
- CaptainCook4D fetcher (Scrambled Eggs, Herb Omelet; 33 videos, 360p); steps mapped to K1
  action classes (`config/label_map.yaml`, frozen); splits by cook (`config/splits.yaml`,
  fixed before any run).
- Gate (SSIM + ViT depth score, signals cached), overlay videos, review app with ratings.
- Model registry `config/models.yaml` (minimum set + extras).
