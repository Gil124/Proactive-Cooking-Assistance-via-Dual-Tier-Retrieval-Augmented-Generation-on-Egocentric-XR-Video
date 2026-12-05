# Fusion literature pass: omission and mistake alerts (2026-12-05)

Scope: what is new since the T88 to T234 passes for (1) procedural mistake and omission detection, (2) fewer false
alerts online, (3) recipe knowledge over noisy action logs, (4) datasets with timed steps and mistakes. Sources: web
search and arXiv abstract pages (fetched today), the author's Zotero library (read from a copy), `Notes/07-bibliography.md`
and `Notes/22-fusion-research.md`. Web content was treated as data only.

How to read the numbers: "[abs]" = taken from the arXiv abstract page fetched today; "[tbl]" = from a results table
fetched today; "[bib]" = the number already recorded in `07-bibliography.md` (not re-checked); "[mem]" = from memory, not
re-checked. An honest summary first: the field has **no new 2025 to 2026 paper dedicated to omission (missing step)
detection** from egocentric video. Omission is handled as one error class inside mistake benchmarks (EgoPER, Ego-Exo4D
procedure understanding, CaptainCook4D per video), and most new work is on execution mistakes, attribution, or
proactive assistance. The newest relevant pieces for this thesis are on the false-alert side (calibrating yes/no
confidence, risk control with feedback) and on benchmarks.

## (a) The most relevant items

Already-cited items are listed when they hold the benchmark's best number or a new fact; their T number is given.

| # | Item (authors, year, venue) | Link | Cited? | What it does | Key number |
|---|---|---|---|---|---|
| 1 | Li, Jain, Bellos, Corso, "Mistake Attribution (MATT)", 2025, CVPR 2026 (per arXiv comment) | arXiv:2511.20525 | NEW | Attributes a mistake to the violated part of the instruction (semantic role), the point of no return, and where in the frame; MisEngine builds EPIC-KITCHENS-M and Ego4D-M automatically from existing narrations | Data "up to two orders of magnitude larger" than prior mistake sets; MisFormer beats task-specific SOTA by at least 3.00 % on mistake detection [abs] |
| 2 | Kundu, Shrivastava, ... Moon (Meta), "Plan, Watch, Recover" (EgoProactive, Pro²Bench), 2026, arXiv | arXiv:2606.04970 | NEW | Benchmark and architectures for proactive procedural help on smart glasses: when to speak, tracking progress, recovery from deviations | Zero-shot, no model completes more than 26 % of a procedure's interventions before its first error; keeping an explicit plan state that is revised after each intervention lifts completion 20 % to 27 % over three open-weight backbones [abs] |
| 3 | Li, Qiu, Wang et al., "SAVA-X: Ego-to-Exo imitation error detection", 2026, CVPR 2026 (per arXiv comment) | arXiv:2603.12764 | NEW | Localise steps in an ego video and flag erroneous ones against an exo demonstration (EgoMe benchmark) | Improves AUPRC and mean tIoU over all baselines (no values in the abstract) [abs] |
| 4 | Bacharidis, Argyros, "Vision-based mistake analysis in procedural activities: a review", 2025 (CVIU per a third-party post, unverified) | arXiv:2510.19292 | NEW | First systematic review: mistake recognition vs detection vs early recognition, datasets, metrics | Search summary says 11 datasets 2018 to 2025 (not checked in the PDF) |
| 5 | Zou et al., "Mistake detection in egocentric procedural videos via CoT-based action anticipation", IEEE TMM 2026 | doi:10.1109/TMM.2026.3716085; github.com/zou-y23/EgoPV-MD | NEW | PREGO line: recognise, caption, then a chain-of-thought LLM anticipates the next action; mismatch = mistake (HoloAssist, Assembly101) | No numbers on the repo page; paper not read |
| 6 | Guo, Pu, Kong, "Procedural mistake detection via action effect modeling" (AEM), ICLR 2026 (stated in the v2 PDF) | arXiv:2512.03474 | T103 | Judges an action by the object state after it (effect), not only by the motion | CaptainCook4D AUC 62.5 / EDA 71.9 [bib]; venue now confirmed as ICLR 2026 by the paper text (search snippet) |
| 7 | Ozsoy et al., "The unreasonable effectiveness of VLMs for zero-shot procedural mistake detection" (ZeProM), 2026 | arXiv:2606.21579 | T104 | One Qwen3.5 VLM given the step list, zero-shot | EgoPER EDA 84.1; CaptainCook4D EDA 69 to 70 (all methods 69 to 72); a plain list beat a DAG [bib] |
| 8 | Wen et al., "PROVIA: procedure state tracking for online mistake detection", 2026 | arXiv:2609.20638 | T164 | Automaton posterior + sequential test, thresholds calibrated on validation, reports recall at fixed false alarms per minute | CaptainCook4D recall at 0.1 false alarms / min 0.154 vs 0.128 [bib]; also HoloAssist and IndustReal [search] |
| 9 | Huang et al., AMNAR, CVPR 2025 | arXiv:2503.22405 | T102 | Several valid next actions per step | CaptainCook4D EDA 72.3 / AUC 60.2 (random 49.7 / 51.2) [bib]; +7.4 EDA / +6.5 AUC over prior on EgoPER [search snippet] |
| 10 | Khanmohammadi et al., "Grounded or Guessing? LVLM confidence estimation via Blind-Image Contrastive Ranking" (BICR), 2026, AACL 2026 (per ACL Anthology listing) | arXiv:2605.10893 | NEW | Frozen LVLM; a small probe on hidden states trained so the real-image pass is more confident than a blacked-out-image pass; benchmark VLCB compares P(True), Prompt Ensembles, self-probing, etc. | 5 LVLMs, 7 baselines, gains in calibration and discrimination, 4 to 18x fewer parameters than the strongest probe [abs]; Prompt Ensembles cost about ten extra passes, P(True) one [search snippet] |
| 11 | Zhou et al., "Batch Calibration", ICLR 2024 | arXiv:2309.17249 | NEW | Removes a prompt's contextual bias by estimating it from the batch of inputs; zero-shot, inference only | SOTA over prior calibration on 10+ tasks (PaLM 2, CLIP) [abs] |
| 12 | Zhao, Wallace, Feng, Klein, Singh, "Calibrate Before Use", ICML 2021 | arXiv:2102.09690 | NEW | Contextual calibration: measure the answer bias on a content-free input ("N/A") and divide it out | Up to +30.0 points accuracy on GPT-3 / GPT-2 and lower variance across prompts [abs] |
| 13 | Liu, Deng, Zach, "Energy-guided decoding for object hallucination", 2025, arXiv | arXiv:2507.07731 | NEW | Documents a strong yes-ratio imbalance in VLM yes/no answers; picks the layer with minimum energy | +4.82 % accuracy, yes-ratio gap −8.81 % on POPE / MME / MMVP [abs] |
| 14 | Lu, Huo, Ren, Wang, Zou, "Feedback-enhanced online multiple testing with applications to conformal selection" (GAIF), 2025, arXiv | arXiv:2509.03297 | NEW | Online FDR control where each decision's outcome is revealed later (instant or delayed; full or bandit feedback); conformal p-values | Finite-sample FDR / mFDR control [abs]; no empirical numbers in the abstract |
| 15 | Bao, Huo, Ren, Zou, "CAP: online selective conformal prediction with FCR control", JMLR 26, 2025 | arXiv:2403.07728 | NEW | Controls the false coverage rate over a stream of selected decisions | Guarantee only (theory) [search snippet] |
| 16 | Zenotto, Peirone, Pistilli, Averta, "HiERO-StepG", CVPR 2026 Ego4D step-grounding report | arXiv:2605.31227 | NEW (HiERO itself is T166) | Zero-shot step grounding from narration-level features by clustering, with strict temporal order | 56.27 % R@1 at IoU 0.3, 2nd on the leaderboard [abs] |
| 17 | Perrett et al., HD-EPIC, CVPR 2025 | arXiv:2502.04144 | T58 / T225 | Recipe steps with start and end times, 501 timed "adding" segments and 283 weighing segments (spices excluded); 26K VQA | VQA Recipe / Ingredient accuracy: Gemini Pro (video) 60.5 / 46.2, blind Gemini 38.0 / 26.8, LLaVA-Video 36.3 / 33.5, human 96.7 / 96.7; average 37.6 (5-way, chance 20) [tbl] |
| 18 | Loginova, Keller, PIE-V, 2026 (CVPRW 2026 EgoVis per supplement URL) | arXiv:2604.15134 | T232 | Inserts plausible mistakes into clean keystep recordings; audits CaptainCook4D and EgoPER labels; covers 50 Ego-Exo4D scenarios [search] | Label audit numbers in `Notes/research-2026-11-25` (CC4D error validity 74 %, EgoPER 51 %) |
| 19 | Arakawa, Yakura, Goel, PrISM-Observer, UIST 2024 | arXiv:2407.16785 | T100 | Smartwatch step tracker with a "notify if forgotten" mode | Forgotten-step alerts correct in 22 of 25 chances in a 10-person study [search snippet] |
| 20 | Toyooka, Aizawa, recipe dataset with ingredient-state annotation, ACM MM 2025 | arXiv:2507.17232 | NEW | Text-only probing of whether LLMs track ingredient states through a recipe (Japanese recipes) | Training on state knowledge brings open 70B models near commercial ones [search snippet]; text-only, large models |

Not used as a row but worth knowing: EgoOops (T115, five non-cooking domains), IndustReal (T105), Ego-Exo4D procedure
understanding (missing / next / mistake keysteps, cAP; no 2025 leaderboard found; IJCV 2025 journal version), Assembly101-O
(aggregator lists precision 78.2 for a 2024 BERT-based method; not checked), HoloAssist mistake challenge 2025 (DR-MoE,
arXiv:2509.12990, and arXiv:2506.06174; no numbers in abstracts), EgoTV (2023, synthetic task verification),
Ego-MC-Bench (T55), EgoErrorVQA (T27), ProcObject-10K (T19). No dedicated 2025 to 2026 cooking-mistake dataset beyond
these was found.

### What the literature now says, in one paragraph per question

1. **Mistakes and omissions.** The best CaptainCook4D numbers sit in a narrow band: EDA 69 to 72, AUC around 60 (AMNAR,
   AEM, ZeProM), close to random on AUC. Zero-shot VLMs with the step list are competitive (ZeProM), and a plain list beat a
   DAG as input. The new direction is *attribution* (MATT: which part of the instruction was broken) and *proactive
   recovery* (Plan, Watch, Recover: an explicit, revisable plan state is what helps). Nothing new targets omissions
   specifically; omissions are still scored per video (CaptainCook4D) or as "missing keystep" (Ego-Exo4D).
2. **False alerts.** PROVIA (T164) is still the only mistake paper that reports recall at fixed false alarms per minute.
   The new useful pieces come from outside the area: (a) yes/no VLM answers are biased towards "yes" and the bias depends
   on the wording (Energy-guided decoding; Calibrate Before Use; Batch Calibration); (b) comparing a real-image pass with a
   blacked-out-image pass separates grounded from guessed answers (BICR; related to VCD, T72); (c) Prompt Ensembles
   (averaging P over paraphrases) is a standard baseline for LVLM confidence; (d) online FDR control with delayed feedback
   (GAIF) matches the deployed setting where the user confirms or dismisses an alert.
3. **Recipe knowledge with noisy logs.** Zero-shot narration-to-step grounding works when steps keep their order
   (HiERO-StepG: strict monotonicity helps), matching T99's finding that priors help in ordered tasks and not in loosely
   ordered egocentric ones. Ingredient-state tracking from text exists (Toyooka and Aizawa) but with large models. OSCAR
   (T176) matches frames to LLM-extracted ingredient states and reports "missing" steps, but did not evaluate that part.
4. **Datasets.** For "was X added", HD-EPIC is the strongest objective resource: timed adding segments and step
   segments, on the dev participants already used by K2 (FU17 already uses `complete_recipes.json`). Even Gemini Pro gets
   only 46.2 % on HD-EPIC's ingredient questions, so a 4B observer will miss many adds.

## (b) Ideas for this thesis, testable mostly on CPU

These avoid what has been done (task-graph checks, the fixed-lag HMM, CUSUM / k-of-n, the P(yes) look with a held-out
threshold) and build on FU16 / FU17.

### Idea 1: average the three wordings' P(yes) (prompt ensemble), CPU only
- **What changes.** FU16 already computed first-token P(yes) for every window under three wordings (FU13 / FU13b /
  FU13c). Instead of three separate thresholds, score each alert by the mean (or the mean of per-wording ranks) over the
  three wordings, then apply the same held-out-by-video threshold and FU13's rule.
- **Expected effect.** Lower variance across wordings, which is the known weak point ("small VLM yes/no is
  wording-sensitive"). Prompt Ensembles are a standard confidence baseline in the BICR benchmark (row 10). It answers the
  adoption rule's "2 of 3 wordings" by construction, and it costs no GPU because the looks exist.
- **Risk.** If the wordings fail on the same alerts (shared look-alike errors), averaging gains nothing. Deployed, it
  triples the look cost per alert (about 3 extra looks per window), though alerts are rare so GPU share stays small.

### Idea 2: remove each wording's "yes" bias (Batch Calibration or a blind look), CPU first, then a cheap GPU check
- **What changes.** (a) CPU: Batch Calibration (row 11) on existing FU16 outputs: subtract each wording's mean logit of
  P(yes) over all windows of the other videos (held out) before thresholding. (b) Cheap GPU: Calibrate Before Use / BICR
  style: one extra 4B pass per question with black frames (content-free input); score = logit P(yes | frames) minus logit
  P(yes | black). The blind pass depends only on the text, so it is one look per (wording, step question), not per window.
- **Expected effect.** Yes-bias is wording-dependent (rows 12 and 13), so removing it should make the three wordings
  agree and the threshold transfer across videos. (b) also targets look-alike false alerts where the answer comes from the
  question's prior, not the image.
- **Risk.** If most errors are genuine visual confusions (sustained look-alike activity, as the E52 finding suggests), a
  bias shift moves all scores together and the AUROC does not change; only threshold stability improves. BICR's own
  method needs a trained probe; the training-free difference used here is a simplification, not their method.

### Idea 3: a threshold with a stated guarantee on false alerts (conformal risk control), CPU only
- **What changes.** Replace "the threshold that maximises balanced accuracy on the other videos" with Learn-then-Test or
  conformal risk control (T137, T138, in Zotero and cited but not yet run): pick the most permissive threshold whose upper
  bound on false alerts per 10 min, computed on the other videos, stays below a target (for example 0.2 per 10 min) with
  probability 1 − δ. Report the recall that the guarantee costs.
- **Expected effect.** The same operating point as FU16 but with a defensible statement ("at most X false alerts per
  10 min with 90 % confidence"), the form PROVIA uses for reporting. Directly matches the human-factors findings on
  false-alarm cost (T128 to T131).
- **Risk.** With 14 dev videos and about 65 alerts, the bound will be loose and the guaranteed threshold conservative
  (recall may drop well under 80 %). Exchangeability across videos and participants is an assumption to state. The
  deployed extension with user feedback (GAIF, row 14) is a design note, not a test.

### Idea 4: open-vocabulary ingredient matching for FU17, with the verb as a gate, CPU only
- **What changes.** FU17's matcher is exact stem equality on ingredient names. Add a second arm, fixed before scoring:
  match K2's Food / Thing words to the ingredient list by a small local text embedding (the MiniLM already used in FU2)
  with a single similarity cut chosen on P03 and confirmed on P04 (declared split), and count a look as an "add" only when
  its Action verb is a transfer verb (put / pour / add / sprinkle) or the ingredient appears in a Thing line next to a
  container. Score against HD-EPIC's 501 timed adding segments exactly as FU17 does.
- **Expected effect.** More true detections where the observer names an ingredient differently ("courgette" vs
  "zucchini", "oil bottle" vs "olive oil"), fewer false "added" signals from merely seeing the ingredient on the counter.
  This follows the effect / state idea of AEM (row 6) in its simplest text form.
- **Risk.** Embedding matches add false links between look-alikes (salt / sugar, flour / rice flour), which is exactly the
  known false-alert source; requiring a transfer verb may drop true adds the observer called "holding" (E207 still loses
  many puts). Must be run after FU17's own result so the change is one variable.

### Idea 5: confirm omission alerts by the end state, not the action (a cheap 4B look)
- **What changes.** For an ingredient-omission alert, instead of asking "did the person add X?" over windows looking back
  (FU13 to FU16), ask once about the current state: "Is there X in the pan / bowl?" on two current frames of the active
  container. One look per alert.
- **Expected effect.** Fewer looks per alert (one instead of a window sweep), and a question about something visible now
  rather than about a past event, which is what AEM argues carries the signal (row 6) and what MATT's point-of-no-return
  framing suggests (row 1). A smoke test on a few HD-EPIC dev alerts would show whether the 4B can answer it at all.
- **Risk.** Many ingredients become invisible once mixed in (salt, spices, oil): the answer would be "no" for a true add,
  turning into false alerts. Probably only usable for visible ingredients; needs a per-ingredient "visible after adding"
  flag in K1, which is a K1 change and needs a version entry.

Order to try: 1 and 2a (both pure re-scoring of FU16 outputs), then 3 (re-scoring), then 4 (after FU17 reports), then 2b
and 5 (each needs a short GPU slot through the K2 session's queue).

## (c) What is in the author's Zotero library

Read from a copy of `zotero.sqlite` (621 items). In Zotero and relevant here:
CaptainCook4D; EgoPER ("Error detection in egocentric procedural task videos"); Ego4D Goal-Step; IndustReal; EgoOops;
HoloAssist; PREGO; TI-PREGO; Differentiable Task Graph Learning; Task Graph MLE; Video-Mined Task Graphs; GTG2Vid ("Error
recognition in procedural videos using generalized task graph"); AMNAR; AEM; ZeProM; MistExit; PROVIA; Transparent and
Coherent Procedural Mistake Detection (Storks); Gazing Into Missteps; PIE-V ("How to Correctly Make Mistakes");
EgoErrorVQA; Streaming Interventions; ProcObject-10K; Building Egocentric Procedural AI Assistant (survey); Pro²Assist;
YETI; Training-free Online Video Step Grounding (BaGLM); HiERO; Learning to Recognize Procedural Activities with Distant
Supervision; Conformal Risk Control; Learn then Test; Adaptive Conformal Inference; Look Again Before You Abstain;
Reliable VQA (abstain); Numenta Anomaly Benchmark; Online Action Detection; SPOC; VidOSC; OSCaR; ObjChangeVR; the
object-state papers (Souček multi-task, Tateno, Kanazawa cooking-robot state recognition).

From the table, **in Zotero**: rows 6, 7, 8, 9, 17 (HD-EPIC, with its two VQA challenge reports), 18, 19 (PrISM-Observer,
also PrISM-Tracker), and HiERO (base of row 16). **Not in Zotero** (all NEW): rows 1 MATT, 2 Plan Watch Recover, 3 SAVA-X, 4 the
review, 5 Zou TMM, 10 BICR, 11 Batch Calibration, 12 Calibrate Before Use, 13 Energy-guided decoding, 14 GAIF, 15 CAP,
16 HiERO-StepG, 20 Toyooka and Aizawa. Also not in Zotero: EgoTV, Ego-Exo4D, Assembly101, Epic-Tent.

Suggested Zotero additions if the author wants them (Zotero adds are allowed; never edit or delete): 2511.20525,
2606.04970, 2605.10893, 2309.17249, 2102.09690, 2509.03297, 2510.19292.

## Sources (fetched or searched 2026-12-05)
- arxiv.org/abs/2511.20525, /2603.12764, /2606.04970, /2605.10893, /2509.03297, /2507.07731, /2605.31227, /2309.17249,
  /2102.09690, /2509.12990; arxiv.org/html/2502.04144v2 (HD-EPIC tables); github.com/zou-y23/EgoPV-MD
- Search snippets only (not opened): 2510.19292, 2512.03474v2, 2403.07728, 2507.17232, 2407.16785, 2609.20638,
  2503.22405, 2604.15134, wizwand.com Assembly101-O and EgoPER pages
