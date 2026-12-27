# K2 / Fusion problem state

What stands between K2 and its goal (the best real-time kitchen-awareness model on the Mac), what might fix each
problem, and the evidence. Adapted from Pro² Agent (Chen et al., arXiv 2611.25357, 2026): the problem state, not the
code, chooses the next experiment. Updated with every result; `EXPERIMENTS.md` keeps the full records.

**How the next experiment is chosen.** Each candidate fix has a belief *b* (0–1, my judgement, not measured) that it
helps. Its priority is *b* / (*N* + 1), where *N* is the number of experiments already spent on that problem. Ties go to
the cheaper run. After a result, *b* rises if the rule is met and falls if not. A problem that keeps failing for a
reason outside my control (the data, the Mac, the author) is marked **bound** and leaves the queue. Every experiment
changes one variable and holds the rest fixed (the design states both), and a smoke test runs before the queue.
**The queue is never empty:** the next experiment is pre-registered before the running one ends, and `scripts/chain.sh`
starts it.

Status: **open** (being worked), **bound** (limited by data / hardware / author), **resolved**, **closed** (line
stopped, not solved).

## Problems

| # | Problem | Evidence | Status | N |
|---|---|---|---|---|
| P1 | *Presence* and *error* questions sit at chance (balanced 50–55 %) | E84; E91 (presence AUROC 0.49: notes never name recipe steps); E76 (observer told the step: −2.5); E100 stage B (fine step log: presence *yes* 53 / 70 vs 10 / 70, but decoys are other recipes' steps; error +3.2, not robust); E107 (the VLM on 6 frames of the annotated window: errors 67.0 % balanced, +17.0) ; E107b (text only 51.1 %), E108 (live log's window 57.4 %, +7.4) ; E118 (unprompted: 48.5 %); E119 (E108 reworded: 47.9 %) ; E120, E121 (2 of 3 wordings pass); E129, E131 (moved window: no gain); E172 (P(yes): not met; E119's drop was reply format, first-word 61.7 %) | open (errors visible; the live look is modest and wording-sensitive) | 12 |
| P2 | *When* dating is weak (15–28 % within 10 s) | E66, E70, E74 (lag-32 log: no gain), E88 (never unknown: +12.6, adopted), E89; E98 (reader 32 % of a loose ceiling), E99 (step log by rule −6.3: 7 phases coarser than the questions); E100 (fine log: by rule 32.4 %, in the memory 34.2 %, +12.6); E114 (+5.4, not met); E125 (onset look: live 34.2 %, +6.3), E126, E127; E130 (offline log: +3.6); E132, E133 (scan: +3.6); E152 (longest segment +4.5, not met); E154 (retrieve 5 windows, then look: +3.6, 2 of 3 wordings; E155: K2 v4 64.9 %); E170 (segment checked by a look: −0.9 … +2.7); E171 (rejected → retrieve: −2.7 … −0.9) | open (improving) | 19 |
| P3 | Live memory slightly below the simulation (−1.9, robust), on *now* (−7.5, judged) and *when* (−6.3) | E92, E93; not stale notes (live has more, fresher ones); not the frame (E94: gate's frame changes 576 / 648 notes, *now* +3.1 [−4.0, +10.1]); nor the sharpest frame (E97: +5.6 [−0.6, +11.5]); nor the running context (E101: +6.8 [−2.1, +15.1]); understanding unchanged by all three ; E100c (live + fine log 54.6 % > simulation's 44.3 %: the gap is outweighed) | bound (no single cause found; outweighed by E100c) | 4 |
| P4 | *Now* is low everywhere (24–38 %, model-judged) | E65, E66, E93; denser notes do not raise it (E75: dense 39 % vs sparse 51 %, batched read); E95 (latest-lines instruction: simulation −3.1, live +8.4), E95b (live gain not replicated: +0.3); E102 (*now* by rule from the fine log: 62.4 %, judged), E102b (4B judge: +23.3, survives) | open (much improved) | 4 |
| P5 | Step heads are trained on the same two recipes; a new recipe needs its own examples | E39, E70–E75 caveat; E96 (V-JEPA 2.1 33.4 %, C-RADIOv4 46.4 % vs SigLIP 2 47.4 % online); E104 (zero-shot from step texts: 31.3 % per second, *when* +1.8, not met) | bound (data: CaptainCook4D dev) | 2 |
| P6 | Prototype latency on the 16 GB Mac | E62, E64, E67, E68 (design), E69, E93 (12 / 14 met) | resolved | — |
| P7 | Reader protocol leaks across questions | E81–E84 (one question per call) | resolved | — |
| P8 | A cheaper dual-tier read (retrieve, then read) | E85–E87 (not met; retrieval by meaning robustly worse) | closed | — |
| P9 | Whether claimed gains are real by eye (blind pages) | e88, e77, e79, e70, e56, e56b, fu9, e44c pages | bound (author) | — |

## Candidate fixes (open problems)

| Fix | For | b | priority | cost | Status |
|---|---|---|---|---|---|
| Observer sees the settle gate's frame, not the newest raw one | P3 | 0.05 | – | ~6 h | not met (E94); replay reproduces live exactly |
| Observer sees the sharpest frame of the last 4 s (variance of the Laplacian; author's library) | P3 / P4 | 0.05 | – | ~3 h | not met (E97: *now* +5.6 [−0.6, +11.5]) |
| Observer's running context (item registry): first the dense run's (E101), then cheap extra calls between triggers if that helps | P3 | 0.05 | – | ~3.5 h, replay | not met (E101: *now* +6.8 [−2.1, +15.1], understanding −0.2) |
| Reader told to answer *now* from the latest note(s) before the asked time first | P4 | 0.1 | – | ~1.2 h, reads only | not met on the simulation (E95) |
| The same instruction for the live memory only | P3 / P4 | 0.05 | – | ~40 min, reads only | not met (E95b: +0.3 [−11.4, +11.4]) |
| Zero-shot fine step log: step texts ↔ frames (no recordings of the recipe) | P5 | 0.1 | – | minutes | not met (E104: *when* +1.8 [−3.7, +7.1]; 31.3 % per second) |
| The fine step log's gain with a smaller reader (4B) | P2 / P6 | 0.8 | – | ~2.5 h reads | met (E103: +7.3 [+2.6, +12.2]; 4B 6 points below the 9B) |
| K2 v4 answering: *now* and *when* by rule from the fine log, the reader for the rest | P2 / P4 | 0.8 | – | CPU | met (E106: understanding +6.8 [+5.1, +8.5], mostly *now*; K2 v4 candidate, pending the author's blind checks) |
| Errors looked at directly: the VLM on frames of the error's window (is P1's error half bound by the model?) | P1 | 0.3 | 0.08 | ~1 h | met (E107: balanced 67.0 %, +17.0 [+11.3, +23.9]); E107b met (text only 51.1 %); E108 met (live log's window: 57.4 %, +7.4 [+2.8, +12.0]) |
| K2 v4 on one model (the 4B reads too) | P6 | 0.6 | – | CPU | met (E116: −0.2 [−2.1, +1.6]; one 4B model) |
| A live reader: the growing log prefilled incrementally, questions from the cache | P6 | 0.7 | – | ~10 min | met on latency (E143: appends ≤ 0.96 s per 30 s, answers 2.9 s, 3.8 GB); accuracy 74.1 vs 85.2 % (E144, E145: the loop's decoding and the order, 3–6 answers of 54 each); E146 (14 videos): −4.8 [−7.9, −1.6], a real loss; E147 not met (−4.4), E148 not met (start order −4.8: not the order); 18 / 252 replies cut at 120 tokens ≈ the gap; E149: −0.4 [−3.2, +2.4] with 8,000 tokens (narrowly not met; no worse); runaway replies need a stop; E151 (CPU): cut replies read for their choice +0.8 [−1.2, +3.2]: short limit + parse proposed (rule not met by the letter; author's call) |
| Latency of K2 v4's looks (≤ 10 s median) | P6 | 0.7 | – | ~10 min | met (E115: 2.5 s / 1.4 s median; 3.8 GB) |
| K2 v4's reader under reworded instructions | P6 / P9 | 0.8 | – | ~2 h reads | met (E122 4B: −1.1 [−2.3, +0.0]; E123 9B: +1.6 [+0.6, +2.5]) |
| *Now*'s judge under reworded instructions (E102's gain) | P4 / P9 | 0.8 | – | ~15 min | met (E124: +32.9 [+23.5, +41.4]) |
| The error look under a paraphrased prompt (robustness of E108) | P1 | 0.6 | – | ~10 min | not met (E119: 47.9 %); E120 met (annotated window holds), E121 met (third wording +6.4): 2 of 3 |
| Unprompted error detection: a look at each finished step | P1 | 0.3 | 0.04 | ~25 min | not met (E118: 48.5 %, precision 14.5 %) |
| *When*: a look backwards from the first segment's start moves the onset (the trailing average's lag) | P2 | 0.7 | – | ~5 min | met (E125: +6.3 [+2.8, +9.8]; E126 +5.4, E127 +6.3: 3 of 3 wordings; E128: K2 v4 64.1 %) |
| Mechanism check: the onset look on the centred (offline, no-lag) log | P2 | – | – | ~5 min | not met (E130: +3.6 on the offline log; the lag is part of the reason only) |
| *When* from the step's longest segment (20 of 78 answers > 2 min early from a short first segment) | P2 | 0.4 | 0.03 | ~10 min | not met (E152: +4.5 [−0.9, +9.9]) |
| The onset look reaching back 24 s | P2 | – | – | ~6 min | not met (E132: −3.6) |
| *When* where the log lacks the step: a 4B scan of the video (33 of 111; reader 1 / 33) | P2 | 0.5 | – | ~45 min | met (E133: +3.6 [+0.9, +6.3]; E136: K2 v4 64.9 %); not adopted: E134, E135 not met (+2.7 each; 1 of 3 wordings); ~80 s of looks per question |
| *When* where the log lacks the step: 5 windows retrieved by embedding, then a look | P2 | 0.4 | 0.03 | ~5 min | met (E154 +3.6 [+0.9, +6.3], E154c +3.6, E154b +2.7: 2 of 3); E155: K2 v4 64.9 % (+0.7 [+0.2, +1.4]); adopted; blind page e154_review |
| *Order* where the log lacks a step (60 of 112): date it by retrieve-then-look | P2 | 0.4 | 0.02 | ~30 min | met (E158 +8.0 [+0.9, +17.0], E158c +7.1, E158b +6.2: 2 of 3); E159: K2 v4 66.5 % (+1.6 [+0.2, +3.4]); adopted; blind page e158_review |
| Retrieve-then-look with SigLIP 2 as the retriever (*when*, *order*) | P2 | 0.5 | – | ~15 min | not met (E160: *order* +9.8 [+2.7, +18.8] met, *when* +1.8 [−1.8, +5.4] not); E161 (union): *when* 2 of 3, *order* 3 of 3, adopted (K2 v4 unchanged) |
| *Presence* for the recipe's own steps the log lacks (20 of 140; reader 7 / 20): retrieve-then-look | P1 | 0.4 | 0.03 | ~10 min | met 3 of 3 (E164 +8.6 [+3.6, +15.0]), but yes-for-all gives +7.1 (the recipe prior); E165: K2 v4 69.4 %; blind page e164_review; E168 not met (balanced 63.9–69.4 % on 18 annotated missing steps): presence by the recipe prior (K2 v4 69.1 %) |
| *Order* by the log's longest segments (and retrieved dates for missing steps) | P2 | 0.5 | – | CPU | met (E162b: 93.8 %, +6.2 [+1.8, +11.6]); E163: K2 v4 67.7 %; blind page e162_review; E169 not met (SigLIP-2-only logs +2.7, +1.8: depends on log quality) |
| *When*: check each of the step's segments with a look; the first yes (27 of 78 first segments > 10 s early) | P2 | 0.4 | 0.03 | ~20 min | not met (E170: −0.9, +2.7, +2.7; intervals include 0) |
| *When*: a rejected first segment (E170's check) → date by retrieve-then-look | P2 | 0.3 | 0.02 | ~20 min | not met (E171: −1.8, −2.7, −0.9) |
| The error look scored by first-token P(yes), threshold held out by video (T211); E119's loss was reply format (first-word reading 61.7 %) | P1 | 0.3 | 0.03 | ~15 min | not met (E172: +1.1, +0.0, +6.4 [+0.0, +12.7]; AUROC 0.67–0.79) |
| Done vs missing recipe steps by first-token P(yes) (E168's test) | P1 | 0.3 | 0.02 | ~10 min | not met (E173: 1 of 3; 69.0 / 80.2 / 51.8 %, AUROC 0.71–0.80) |
| Fusion: the omission-alert look by first-token P(yes), held-out threshold (FU13 keeps 66–78 % of true alerts) | Fusion | 0.3 | 0.02 | ~5 h | met 2 of 3 (FU16: 81 / 69 / 81 % true kept, 0.13–0.26 false / 10 min); adopted, pending the author's blind page |
| Past *when* / gate / log decisions against the author's onsets (protocol 2026-11-25) | P2 / P5 | – | – | CPU | done (E174: decisions not supported at n = 26; log has the step's verb near onsets 52 vs 9 %; E175: choosing the entry is the hard part) |
| An other-family judge for *now*, checked against the author (protocol 2026-11-25) | P4 | – | – | ~10 min | not met (E176: Gemma κ 0.51 vs 9B 0.59; ranking holds) |
| Observer size on the final K2 v3 setup: the 2B (faster looks) | P5 | – | – | ~9 h | met (E182: 44.8 vs 45.0 %, −0.3 [−2.3, +1.6]; 1.30 vs 2.54 s per look); the 2B replaces the 4B pending E185 (a); blind page e182_review. **Reversed by E185**: on HD-EPIC's timed actions the 2B catches fewer (F1 at 3 s −0.029, −0.040 … −0.019); the 4B stays |
| Clock vs gate and 2B vs 4B on HD-EPIC's timed actions (objective) | P5 | – | – | ~13 h | done (E185): 4B stays; clock stays (gate −0.018, −0.029 … −0.006); delay action start → entry 4B +2.4 s, 2B +1.4 s |
| Smaller images per look (speed) | P5 | – | – | ~3 h | not met (E187: 320 −14 %, 224 −19 % time, 25 % needed; F1 0.148 / 0.143 / 0.131) |
| Where a look's time goes: reading vs writing | P5 | – | – | ~10 min | done (E188): reading 77 %, writing 18 % |
| Reuse the fixed prompt text between looks (speed) | P5 | – | – | ~3 h | not met (E189: −28 % time, F1 −0.012, −0.033 … +0.010) |
| Reused instructions + format restated after the image (speed) | P5 | – | – | ~10 h | not met (E190: −22 % time, 25 % needed; F1 +0.005, −0.007 … +0.017) |
| Does the gate look while things happen (recall of the schedule alone) | P5 | – | – | CPU | not met (E191: actions 2 to 5 s seen: clock 73 %, gate 57 %, equal-budget clock 60 %; steps 93 / 92 / 90 %) |
| Which rule picks the right moments (rules alone, no clock) | P5 | – | – | GPU 40 min + CPU | not met (E192: none beats even spacing for coverage; motion stop +6 points on starts, P04) |
| Moments plus spreading (hazard / max gap / window) | P5 | – | – | CPU | not met (E193: hazard + novelty +3.2 points on starts, steps lower end −0.058 vs −0.05) |
| Hand-oriented signals for moments | P5 | – | – | CPU | no candidate (E194) |
| Grid looks nudged toward stop moments | P5 | – | – | CPU | not met (E195: no effect) |
| Does the 3 s minimum event confound denser looks? | P5 | – | – | CPU | met (E196: every 2 s without it F1 0.183 vs clock 0.146) |
| Dense looks with the fast prompt, end to end | P5 | – | – | ~11 h | met (E197: F1 0.172 vs K2 v3 0.139, +0.039; 1.83 s per look) |
| Skip dense looks when the view has not changed | P5 | – | – | CPU | met narrowly (E198: +0.010 over even dropping at 50 % saved; steps seen 71 vs 90 %) |
| Look whenever free, live, signals beside the observer | P5 | – | – | ~12 h | met (E199: F1 0.174, above chance +0.022; signals 2 ms/frame) |
| Skip rule plus a longest gap (heartbeat) | P5 | – | – | CPU | met (E200: G 4 s, 70 % of looks, coverage held) |
| Where K2 loses actions, stage by stage | P5 | – | – | CPU | done (E201: observer 75 %, memory 8 %, schedule 0 %) |
| Take / put from changes of the thing in the hands | P5 | – | – | CPU | no gain above chance (E202; metric amended) |
| Two frames per look, 1 s apart, same image budget (observer sees motion) | P5 | 0.4 | – | ~11 h | not met narrowly (E203: +0.009, −0.001 … +0.018) |
| Two frames + motion verbs defined by the change between views | P5 | 0.35 | – | ~11 h | met (E204: +0.032 above chance, +0.024 … +0.041; F1 0.268) |
| Two rewordings of the motion-verb definitions (2 of 3 wordings) | P5 | 0.6 | – | ~22 h | met (E205: 3 of 3 wordings) |
| One frame + the definitions (is the second frame needed?) | P5 | 0.5 | – | ~11 h | needed (E206: +0.027, +0.012 … +0.042) |
| The proposed look live, whenever free | P5 | 0.6 | – | ~11 h | met (E207: +0.044 over E199 live, +0.068 over K2 v3) |
| Hands line (what the hands hold in each view) before the verb; take / put from it | P5 | 0.3 | – | ~11 h | aborted (E208: 2.20 s per look) |
| The 2B in K2's newest form, live (less compute) | P5 | 0.4 | – | ~11 h | worse (E209: −0.029; −0.020 at equal GPU share) |
| Two frames as one 2-frame video clip (half the image tokens) | P5 | 0.5 | – | ~9 h | not met (E210: 17 % faster, −0.049 above chance) |
| Where the proposed look's time goes | P5 | – | – | 10 min | done (E211: vision 12 %, reading 51 %, writing 37 %) |
| The 4B writing with its own MTP head (lossless speculative decoding) | P5 | 0.5 | – | ~1.5 h | not met (E212: 80.9 % identical, 5.2 % faster) |
| Verb scored from next-token probabilities (decode less, confidence) | P5 | 0.4 | – | ~9 h | proposed |
| Cascade: 2B first, 4B when unsure | P5 | 0.25 | – | ~6 h | not met narrowly (E213: 84 % compute, −0.015, −0.030 … −0.001) |
| Skip rule on the proposed look (re-scored) | P5 | – | – | CPU | not met at 3 s (E214: +0.008 vs evenly; = all looks at 70 %) |
| Skip rule live on the proposed look (GPU share measured) | P5 | – | – | ~11 h | not met narrowly (E215: 62 % GPU, −0.020 vs whenever free, lower end −0.035); the lighter setting |
| Take / put from a Hands line (what each hand holds, before / after) | P5 | – | – | CPU (14 videos) | not met (E219: −0.028 above chance at 3 s; more events, no better placed than random) |
| A learned gate in place of the hand skip rule (StreamBridge-style activation model) | P5 | – | – | CPU | not met (E218: −0.002 vs the hand rule at equal looks) |
| Proposed look live with the skip rule (GPU share ≤ 70 %) | P5 | 0.5 | – | ~11 h | done: see E215 above |
| A ready video classifier of hand motions beside the 4B (V-JEPA 2, Something-Something) | P5 | – | – | ~4 h | met (E223: +0.040 at 3 s, +0.029 … +0.052; E225: 3 of 3 wordings, 2 of 2 other observers) |
| The same live, both models on one GPU | P5 | 0.6 | – | ~13 h | running (E226) |
| A much larger observer: Qwen3.8 27B at 2 bits (ceiling check) | P5 | 0.3 | – | ≤ 18 h | stopped by a GPU timeout, resumes after E226 (E224) |
| Closing audit: is the observer the bottleneck, and is it the model's size? | P5 | – | – | ~6 h | observer: yes (E222: perfect verbs +0.283); size: not shown (9B −0.026) |
| Swapping the observer by name only | P5 | – | – | ~32 h | met (E216: the newest look helps Qwen3-VL 2B and Gemma 4 E2B) |
| The two views plus the same views zoomed on the hands (hand-focused crop, Dexterous Focus) | P5 | – | – | ~14 h | not met (E220: −0.007 at 3 s; 2.47 s a look) |
| Direct yes / no questions about take and put in each look (P(yes), fixed override) | P5 | – | – | ~12 h | not met (E221: −0.027 at 3 s; puts named 9 → 30 % but poorly placed, AUROC 0.63) |
| After skipped looks, compare with the last kept look (buffer look-back, ReKV / StreamBridge) | P5 | – | – | ~15 h | not met (E217: −0.006 at 3 s, −0.013 at 1 s; take / put not named more) |
| Each thing's appearance as an e-means running average | P3 | – | – | CPU | not met (E186: 0.86 vs mean 0.87) |
| Appearance per thing for anchoring (image embedding averaged over sightings) | P3 | – | – | CPU | met (E184: AUROC 0.87; wrong links blocked 7 → 9 of 11, right kept 74 → 70 of 78) |
| Run-to-run noise of a live K2 run (E179 repeated) | P5 | – | – | ~4 h | met (E181: 14 vs 12 / 33 at 5 s; 8 of 33 onsets flip) |
| The 9B reads K2-alone's live log (E179) | P5 | – | – | ~5.5 h | met (E180: understanding 43.7 vs 44.2 %; *when* vs onsets 8 vs 9 / 26) |
| K2 alone live (no tracker / encoders): does it keep up with the wall clock? | P5 | – | – | ~4.5 h | met (E179: note delay p95 ≤ 3.8 s; L1 5 s 12 vs 15 / 33; in time 12 vs 0) |
| A recipe-free live K2 memory (observer every 4 s, no step track) vs the simulation (protocol 2026-11-25) | P5 | – | – | ~6 h | met on content (E178: L1 5 s 15 vs 17 / 33; understanding −0.9); lag up to 15 min on the Mac |
| The note-truth judge checked against the author (protocol 2026-11-25) | P5 | – | – | ~5 min | not met (E177: weighted κ 0.22–0.29 for all judges) |
| *When* from the step's segment best matching the step text | P2 | – | – | – | withdrawn (E157 stub: 23.4 % alone vs 27.9 %) |
| The error look on a retrieved window where the log lacks the step (28 of 94 fall back to the reader) | P1 | 0.4 | 0.03 | ~5 min | not met (E156 +5.3 [−0.8, +11.8]; −1.1; +3.2) |
| The error look on the 12 s after the step (its effects; AEM, T103) | P1 | 0.3 | 0.02 | ~10 min | not met (E166: −1.1, −10.6, −2.1) |
| The error look over the step's longest segment | P1 | 0.3 | 0.02 | ~5 min | not met (E153: +3.2 [−1.6, +10.0]) |
| The error look over all of the step's segments (50 of 66 steps are split) | P1 | – | – | ~5 min | not met (E140: −1.1) |
| *Now* by rule checked by a 4B look (reader where it says no) | P4 | – | – | ~5 min | not met (E141: −2.8; E142: −11.5; judged) |
| Fusion: FU4's omission detector on the live fine log (dataset task graph) | Fusion | 0.3 | – | CPU | not met (FU12: recall 93 %, 2.90 false alerts / 10 min, precision 15 %) |
| Fusion: FU12's alerts confirmed by a 4B look back at the video (real omissions) | Fusion | 0.4 | – | ~1 h | not met (FU13: false 1.43 → 0.04 / 10 min, true kept 66 %); FU13b 75 %, FU14 (two yes windows) 78 %: not met; FU15–FU15c not met (66–78 %): no wording passes; closed |
| The error look as the majority of its three wordings | P1 | 0.6 | – | CPU | met (E138: +9.6 [+2.9, +17.6]); E139 not met in K2 v4 (+0.4) |
| *Order* by rule from the fine log (earlier first segment) | P2 | – | – | CPU | not met (E137: −1.8) |
| The error look over the log's segment with the onset moved back | P1 | 0.1 | – | ~15 min | not met (E129: −2.1; E131: +1.1) |
| *When*: a look picks among the log's segments of the step (ceiling +15 questions) | P2 | 0.35 | 0.04 | ~20 min | not met (E114: +5.4 [+0.0, +10.9]) |
| Error look with a reference of the step done correctly (another dev video) | P1 | 0.3 | 0.04 | ~15 min | not met (E113: +6.4 [−1.6, +16.4]); E117 not met (+6.4 again [−2.8, +16.7]) |
| *Now* by looking: the VLM picks the sub-step from the recipe's list | P4 | 0.3 | 0.06 | ~20 min | not met (E112: exact 12.4 vs 57.8 %) |
| More frames for the error look (12, not 6) | P1 | 0.3 | 0.04 | ~30 min | not met (E111: −2.1) |
| K2 v4 + the error look | P1 | 0.7 | – | CPU | met (E110: +1.5 [+0.6, +2.4]); kept after E119–E121 (2 of 3 wordings) |
| The 9B as the error-looking VLM (same windows) | P1 | 0.3 | 0.04 | ~30 min | not met (E109: −14.9, replies cut at 16 tokens); E109b not met (still no answer for 28 / 66); closed |
| The live prototype's fine log read by the 4B (one model observes and answers) | P6 | 0.7 | 0.7 | ~5 h reads | met (E105: +7.8 [+3.0, +12.5]; 4B = 9B on the fine memory) |
| *Now* by rule from the fine step log (no reader) | P4 | 0.6 | 0.30 | minutes, judge only | met (E102: 62.4 vs 31.4 %, +31.1 judged; exact 57.8 %); E102b met (4B judge: +23.3 [+13.5, +33.6]) |
| *Now* by rule read 4 s after the asked time (the trailing average's delay) | P4 | 0.4 | 0.08 | ~5 min judge | not met (E150: +4.3 [+0.0, +9.0], judged) |
| *Now* by rule: a time between segments takes the next segment if it starts within 12 s | P4 | 0.4 | 0.07 | ~5 min judge | not met (E167: +1.6 [−2.6, +6.0], judged) |
| Answer *when* from the step log by rule (no reader) | P2 | 0 | – | CPU | closed (E99) |
| C-RADIOv4 as a fourth head, late fusion at matched false steps (offline only: 762 ms / frame) | P5 | 0.1 | 0.05 | CPU, ~1 h | candidate (E96 screen passed by 1 point) |
| Finer step vocabulary in the step log (recipe sub-steps, not 7 phases) | P1 / P2 | 0.8 | – | CPU heads + 2.5 h reads | E100 stage A met (+10.8); E100b 37.8 %; stage B met (memory +9.7 [+7.1, +12.4]) |
| The fine step log in the live prototype (three heads, causal decoding) | P2 / P3 | 0.6 | 0.09 | 2.5 h reads | met (E100c: +7.5 [+2.4, +12.5]; understanding 54.6 %) |

## Lessons (engineering)

- Tests against chance need a permutation test, not a video bootstrap (Fusion session, FU27's stub test, 2026-12-05): random scores with a held-out threshold gave balanced accuracy − 50 = +8.3 (+4.0 … +12.2) on one wording of three, because resampling 14 videos keeps a fixed score's fluke and the percentile bootstrap is narrow at small n. Shuffle labels within video instead (three random stubs then passed 1, 0, 0 wordings). E118-style "interval excluding 0" chance tests may be optimistic; run a stub check first. K2's paired arm − arm bootstraps over 39 videos are a different test, but the next K2 scoring adds `signflip` (already in `e185_hd_epic`) beside `boot` as a check.
- A chain needs a job behind every short one: E125 (5 min) ended at 12:04 with nothing after it; the GPU sat idle 40 min.
- A small VLM's yes / no gain can be one prompt's: test a second wording before adopting a look (E119). Chain the queue's next job in the same turn as the current one — twice now a short last job left the GPU idle.
- Chain the next job before the running one can end; a short job left last idles the GPU (E117 → 45 min).
- A new arm needs every per-arm table entry (titles, rules); dry runs stop before scoring, so run the scorer on a stub too (E113 lost 50 min of GPU).
- A reply cap that fits one model's answers can cut another's: check the raw replies before reading a score (E109: the 9B explains first).
- A batched read leaks answers across questions; read one question per call (E81).
- A new field in the reader's reply needs a slot in the reply template, or the reader ignores the instruction (E91 first start).
- Check a premise against the right subset before pre-registering (E90 withdrawn: "unknown" rate was for all types, not *now*).
- Sharper-looking frames need not give better captions: measure the downstream score, and gate frames rather than deblur (author's library; TaskGuard).
- Queues started with `&` inside a command are not tracked; check them by hand.
- Editing a running zsh script can change what it runs; never edit a queue while it runs.
- When a new path is compared with a reference read, match every generation setting first, the reply limit too (E143–E148: a 120-token cap against the batch read's 8,000 cost ≈ 5 points, found only in E147's raw replies after four runs).
- A comparison arm built from shared variables must be checked against the stored number it stands for (E152's E125 arm printed +0.0 against a 4.5-point gap).
- Check that a robustness arm is independent before fixing its rule (E169: the centred log is the causal log shifted 4 s, so the order cannot change).
- `chain_after.sh` takes bare queue names (`queue_week84`), not paths: with a path it never finds the log's `== done` and does not start the next job.
- Read a reply's yes / no from its first word and report unanswered replies before calling a prompt wording-sensitive (E119 → E172: 21 of 66 replies cut before answering).
