# A formal evaluation protocol for K2 (perception memory) and Fusion (recipe knowledge)

Research note, 2026-11-25. No paid LLM API was used: only web search and reading papers. Repo context read first:
`Notes/12-k2-evaluation.md`, `Notes/05-evaluation.md`, `Notes/15-k2-understanding.md`, `Notes/18-k2-external-benchmarks.md`,
`k2/AUTHOR_REVIEW.md` §10 (onset definition and the 44-clip onset annotation), and the result tables in `k2/results/understanding/*.md`.

**Tags.** **[V]** = checked in the source text for this note (PDF read, line found). **[V-repo]** = taken from the repo's own notes, not
re-checked. **[R]** = my recollection or standard textbook material, not checked here. Section 7 lists the unchecked items.

---

## 0. The main finding: why the "within 10 s of step start" metric is biased

- **[V] CaptainCook4D puts preparation inside each step on purpose.** Peddi et al., *CaptainCook4D* (NeurIPS D&B 2024,
  https://arxiv.org/abs/2312.14556), §"Coarse-Grained Action/Step Annotations": *"to accomplish the step {Chop a tomato}, we include
  (1) Pre-conditional actions: {opening refrigerator, grabbing a polythene bag of tomatoes, taking a tomato, placing the tomato on cutting
  board, close fridge} (2) Post-conditional actions: {placing down the knife, …}"*. So the annotated start is the start of preparation, by
  design. That explains the author's finding (annotation median −9 s against the author's onset; 22 of 26 more than 3 s early,
  Wilson 95 % CI 66–94 %). It is a definitional mismatch, not annotator noise. It will not average out, so it has to be corrected or the
  reference replaced.
- **[V] The same paper gives fine-grained action annotations (pause-and-talk style, Whisper) for 20 % of the recordings**, and a
  two-layer review (annotated by the recorder, checked by a second reviewer). Where these exist, the start of the step's *defining*
  fine-grained action is a ready-made onset that matches the author's §10 definition. Check which of the 14 dev / 19 test videos have them.
- **[V] The literature already names the author's onset definition.** Moltisanti et al., *Trespassing the Boundaries* (ICCV 2017,
  https://arxiv.org/abs/1703.09026) found inconsistent temporal bounds within and across annotators in three egocentric datasets. They
  proposed **Rubicon Boundaries**: a *pre-actional* phase (the last preliminary motion) and an *actional* phase (the motion that achieves
  the goal). With RB, the IoU between pairs of 5 annotators rose from 0.63 ± 0.22 to 0.83 ± 0.11. Ego4D's PNR (point of no return,
  https://arxiv.org/abs/2110.07058) comes from the same Rubicon model. The author's "step onset" (`AUTHOR_REVIEW.md` §10) is the start of
  the actional phase. The thesis can cite it as such, which justifies the definition from outside the project.

---

## 1. Metrics for online and streaming temporal perception

### 1.1 Online action detection, per-frame (m)AP and calibrated AP
- **[V] De Geest et al., *Online Action Detection*** (ECCV 2016, https://arxiv.org/abs/1604.06506). Per-frame AP per class, and
  **calibrated precision** cPrec = w·TP / (w·TP + FP) with w = #neg / #pos frames, giving cAP = Σ_k cPrec(k)·I(k) / P. Under cAP a random
  scorer gets 50 % whatever the class balance. The paper also reports cAP within each 10 % slice of an action's duration, which shows
  early-in-action detection.
- **Fit for K2: low.** K2 writes text, not per-frame class scores. cAP needs a closed label set and a confidence for every frame. It only
  fits if K2's log is mapped to a fixed verb/noun set with confidences (§5). Skip it, or use it as a diagnostic on the "now" layer.

### 1.2 Online detection of action start (ODAS)
- **[V] Shou et al., ECCV 2018** (https://arxiv.org/abs/1802.06822). **Point-level AS detection AP**: a predicted start is a TP when its
  class is right and |t̂ − t| < offset threshold. **Duplicates of the same GT start are FPs.** AP per class, averaged to mAP. Thresholds
  run **1–10 s** on THUMOS'14 and 10–100 s on ActivityNet, *"to compare ODAS systems under the different user tolerances or application
  requirements"*. They also report "AP depth at recall X %". Footnote: on THUMOS'14, 97 % of starts were agreed by several human
  annotators; **instances with ambiguous start times are excluded from evaluation.**
- **Fit for K2: high, for "when did X start".** The thesis needs exactly the point-level, offset-swept, one-to-one matching protocol.
  Recommended changes from the current "within 10 s":
  1. Report a **curve over offsets {1, 2, 3, 5, 10, 15} s** and its mean, not one 10 s number. The 10 s point hides the −9 s bias.
  2. **One-to-one matching** (each GT onset claims at most one log segment) so that a dense log cannot win by being everywhere.
  3. **Signed error** (median and IQR of t̂ − t) next to the hit rate. A systematic offset is a calibration problem, not a detection miss.
  4. **Exclude ambiguous onsets** in the ODAS style. The author's §10 already marks "action not in the clip" and "ambiguous object". Report
     the count left out.

### 1.3 Generic Event Boundary Detection (Kinetics-GEBD)
- **[V] Shou et al., ICCV 2021** (https://arxiv.org/abs/2101.10511). **Rel.Dis** = |t̂ − t| / length of the video or instance. A
  detection is correct if Rel.Dis ≤ threshold. **F1 at thresholds 0.05, 0.10, …, 0.50**, plus their average. No duplicate detections.
  **Five annotators per video.** Inter-annotator consistency = F1 between pairs of annotators at **absolute** thresholds 0.2–1.0 s,
  averaged. Videos with consistency < 0.3 are dropped and ≥ 3 annotations are required. **At evaluation the detection is scored against
  each annotator and the highest F1 is kept.** Boundaries closer than 0.1 s are merged.
- **Fit for K2: medium.** A relative tolerance suits steps whose length varies from 10 s to several minutes. A ±10 s window is strict for
  a 3-minute "cook" step and generous for a 5 s "crack egg". Report Rel.Dis F1 (normalised by **step** length) as a secondary view.
  **Do not copy the max-over-annotators rule**: with two references (dataset annotation and author onset) it rewards whichever bias the
  system has. Use the TCPDBench rule instead (§3.2).

### 1.4 Ego4D PNR / object state change keyframe localisation
- **[V] Grauman et al., Ego4D** (CVPR 2022, https://arxiv.org/abs/2110.07058). PNR temporal localisation is *"evaluated only on the
  videos that contain object state change, and is measured by the absolute temporal error of PNR prediction in seconds"* inside an
  8 s clip. Moltisanti's earlier work is cited as showing that PNR annotations are more consistent.
- **Fit: high for Fusion's state-change times (egg liquid→coagulating→solid) and K2's change events.** Use **absolute error in seconds**
  (median, p90), on events that occurred, with detection (did a change event happen?) reported separately. That is what
  `12-k2-evaluation.md` Q1 "transition-time error" already does.

### 1.5 Temporal action localisation, mAP@tIoU; multi-step localisation
- **[V] Ego4D Moment Queries**: mAP at tIoU {0.1, …, 0.5} plus their average, and Recall@k at tIoU m. **[V] CaptainCook4D MSL**
  reports R@K and mAP at several tIoU values.
- **Fit: low for K2's main score.** tIoU needs start and end. The end of a step is even less well defined than the start (**[V]**
  Sigurdsson et al. 2017, below: humans disagree more on ends, 1.4 ± 1.4 s vs 0.9 ± 0.8 s on Charades). Keep it as a diagnostic for the
  step-segment layer only.

### 1.6 Latency-aware: streaming accuracy and detection delay
- **[V] Li, Wang & Ramanan, *Towards Streaming Perception*** (ECCV 2020, https://arxiv.org/abs/2005.10420). Ground truth at time t_i is
  compared with **the most recent output finished before t_i**: φ(t) = argmax_j s_j < t, L_streaming = L({(y_i, ŷ_φ(t_i))}). This is a
  zero-order hold of the outputs. Latency counts as error automatically.
- **Fit for K2: high, and cheap.** Every K2 log entry should carry two times: **t_obs** (the video time it describes) and **t_write**
  (when it became available, i.e. capture + gate + VLM latency). A "now" or "has X happened" question at query time q may only use entries
  with t_write ≤ q. This is the formal version of "real-time". It also links quality (Mac/OpenRouter routes) to runtime (5090): replay with
  the measured latency distribution.
- **Detection delay** (from change-point detection) = t_detect − t_onset for true detections, with false alarms counted separately
  (**[R]** Basseville & Nikiforov 1993). The gate evaluation in `12` already uses "median delay from key moment to first forward".

### 1.7 Early detection and anticipation: lead time against false alarms
- **[V] Hoai & De la Torre, *Max-Margin Early Event Detectors*** (IJCV 2014,
  https://www3.cs.stonybrook.edu/~minhhoai/papers/MMED_IJCV14.pdf), §4.1:
  - FPR = fraction of series in which the detector fires **before** the event starts.
  - **NTtoD** (normalised time to detection) = (t − s + 1)/(e − s + 1) for s ≤ t ≤ e. It is 0 for a false detection (t < s) and ∞ for a
    miss.
  - **AMOC** = NTtoD against FPR over the threshold sweep (Fawcett & Provost 1999).
  - An F1 curve as the event unfolds.
- **[V] StreamingBench Proactive Output** (https://arxiv.org/abs/2411.03628): the model is polled every second, *"Is it the right time to
  output?"*. A PO answer is correct only if the output time is **within 2 s** of the GT time.
- **[V] OVO-Bench Forward Active Responding** (https://arxiv.org/abs/2501.05510): dense polling along the time axis. Score-based metric
  that discounts late answers by a factor 2^(−Δ·p) with p = 0.5, and the response F(R, A) is judged by GPT-4o. Only partly read; see §7.
- **[V] YETI** (Zotero; Bandyopadhyay et al. 2025): intervention TP if within a **5 s window** of the HoloAssist GT intervention
  timestamp. Following HoloAssist, they reason that *"there is no empiric measurement of when the 'best' precise moment to intervene
  is."* Reports accuracy, P, R, F1.
- **Fit: high for Fusion's omission and safety alerts, and for the author's "lead time" (§10).** Score an alert stream with:
  1. Event-level P/R/F1 at tolerance windows (curve).
  2. **False alarms per hour** of cooking (users perceive a rate, not a precision).
  3. **Lead time** = onset (or the deadline t*) − first correct, stable alert, as a distribution.
  4. An **AMOC-style curve**: lead time (or NTtoD) against false alarms per hour across the alert threshold. This replaces one threshold
     chosen on held-out data by a whole operating curve and makes FU16-style threshold choices visible.

---

## 2. Evaluating the memory independently of the reader

### 2.1 Why separate them
A K2 score from "reader answers questions" mixes three things: (a) the log has the fact, (b) the reader finds and uses it, (c) the judge
scores it fairly. The repo already saw (b) leak: batched reads answer *when* and presence questions from order or error questions (E81).
The literature handles this in two ways:

- **[V] STEMO-Bench / *Tracking the Truth*** (Zotero; Cao et al. 2026): splits each target question into atomic **sub-questions** about
  observable facts. It reports A_target, A_sub and **A_cons** (the share of sub-questions right *given* the target is right). *"A model
  with high A_target but low A_cons is likely relying on spurious correlations."* Facts are annotated by 50 trained annotators,
  **Cohen's κ = 0.88**. Significance by **paired bootstrap, 10,000 resamples**.
- **[V] PREGO** (CVPR 2024, https://arxiv.org/abs/2404.01933): reports an **Oracle** setting (GT step labels fed to the anticipation
  branch) as the upper bound *"without step detection bias"*, next to the realistic setting with predicted steps.
- **[V] Minerva-Ego** (Zotero; Nagrani et al.): grades reasoning traces with an LLM rubric (MiRA, 3-point Likert on perceptual
  correctness, temporal grounding, logic, completeness). *"To check for scorer bias, we re-evaluated using GPT-5; the relative model
  ordering is preserved."* It also reports **object recall and noun recall** of GT objects in the trace, i.e. scoring the intermediate
  representation directly.

### 2.2 Recommended decomposition for K2

| Layer | Input | Scored against | Metric | Needs a judge? |
|---|---|---|---|---|
| **L1 Log, events** | K2 log entries (verb, object, t_obs, t_write) | Gold action events: onsets per §10, CaptainCook4D fine-grained actions where they exist | Event P/R/F1 with one-to-one matching at offset τ (ODAS / TCPDBench); curve over τ ∈ {1, 2, 3, 5, 10} s; signed error | No (verb/noun matching, §5) |
| **L1 Log, segments** | K2 segments | Gold steps (relabelled onsets) | Segmental F1@{10, 25, 50} and Edit score (Lea et al.) | No |
| **L1 Log, objects / states** | Objects in view / hand, food-state words | Sparse human probes at sampled times (STEMO-style atomic facts) | Accuracy per probe type; noun recall (Minerva-Ego style) | No, if probes are closed-form |
| **L2 Reader with oracle memory** | Gold annotations rendered in K2's log format | Same questions | Accuracy per question type | Only for free text |
| **L3 System** | K2 log + reader | Same questions | Accuracy per type; streaming rule (t_write ≤ q) | As L2 |

- L2 − L3 is the **memory gap** and L2 itself is the **reader ceiling**. This is PREGO's oracle logic applied to memory. A reader change
  is then judged on L2, a memory change on L1 and L3.
- **Segmental F1@k [V] (Lea et al., CVPR 2017, https://arxiv.org/abs/1611.05267)**: predicted segment = TP if IoU with a GT segment of the
  same class ≥ τ (k = 10, 25, 50 %). Only one TP per GT segment. P and R from TP/FP/FN summed over all videos. Designed to *"not penalize
  minor temporal shifts … caused by annotator variability"* and to penalise over-segmentation.
- **Edit score [R]** (Lea et al., ECCV 2016): (1 − Levenshtein(seq_pred, seq_gt) / max(|pred|, |gt|)) × 100 over the segment label
  sequences. It measures order and fragmentation independent of time. It suits the "in what order" questions directly at L1.
- **Ego4D NLQ [V]**: Recall@k at tIoU m, k ∈ {1, 5}, m ∈ {0.3, 0.5}. Ego4D notes it leans to low m because windows are about 2 % of clip
  length. This fits K2 only if K2 answers "when" with an interval. Useful if `when` answers become [start, end].

### 2.3 Streaming video QA benchmarks (format lessons)

| Benchmark | Format | Lesson for K2 |
|---|---|---|
| StreamingBench [V] (https://arxiv.org/abs/2411.03628) | 900 videos, 4,500 QA, each question has a **timestamp**; 4-option MC; PO task within 2 s | Ask at a time, only the past visible; MC or closed answers avoid a judge |
| OVO-Bench [V] (https://arxiv.org/abs/2501.05510) | Backward tracing / real-time perception / forward active responding; MC for the first two; dense polling for forward | K2's when / now / alert split maps onto these three modes |
| EgoLife / EgoLifeQA [V] (https://arxiv.org/abs/2503.03803) | EntityLog, EventRecall, HabitInsight, RelationMap, TaskMaster; MC with distractors; evidence ≥ 5 min before the question | "EntityLog" and "EventRecall" are K2's object and event memory |
| LifeEval [V] (Zotero, CVPR 2026) | 4,075 QA; MC + open-ended; open-ended judged by **GPT-5, 0–1 in 0.25 steps**; no human–judge agreement reported in what I read | An example of the weakness to avoid |
| StreamRAG [V] (Zotero, CVPR 2026) | Evaluated on OVO-Bench and StreamingBench; accuracy with **latency** next to it (e.g. 15.24 s → 8.43 s) | Report accuracy with latency, always |
| ODV-Bench [V, web only] | Introduced in StreamForest (https://arxiv.org/abs/2509.24871); **autonomous driving**, streaming | Not relevant to cooking; mention only for completeness |
| ProactEgoMem, EgoStream [V-repo] | Start@0.2, detection P/R/F1; answer validity window | Already in `15` |
| QaEgo4D [R] (Bärmann & Waibel 2022) | Episodic memory QA on Ego4D NLQ | Closest "memory QA on egocentric" precedent |

### 2.4 LLM-as-judge: known biases and what agreement studies recommend
- **[V] Zheng et al., MT-Bench / Chatbot Arena** (NeurIPS 2023, https://arxiv.org/abs/2306.05685): GPT-4 reaches **> 80 % agreement with
  humans, the same as human–human**, but shows **position bias, verbosity bias, self-enhancement bias** (favours its own outputs) and
  limited reasoning. Fixes: swap positions, few-shot, reference-guided grading.
- **[V] Thakur et al., *Judging the Judges*** (https://arxiv.org/abs/2406.12624): of 13 judges, only the largest align reasonably with
  humans, and they still differ by up to 5 points. *"High agreement can still assign vastly different scores."* Recommends **chance-
  corrected agreement (Scott's π) beside percent agreement**. Judges show **leniency bias** and sensitivity to prompt complexity. Small
  models and the lexical "contains" metric still rank exam-takers reasonably.
- **[V] Bavaresco et al., JUDGE-BENCH** (ACL 2025, https://arxiv.org/abs/2406.18403): 20 tasks, 11 LLMs, large variance by task and
  property. *"LLMs should be carefully validated against human judgments before being used as evaluators."*
- **[V] Angelopoulos et al., *Prediction-Powered Inference*** (Science 2023, https://arxiv.org/abs/2301.09633), and **Boyeau et al.,
  *AutoEval Done Right*** (https://arxiv.org/abs/2403.07008): θ̂_PP = (1/N) Σ f(X̃_i) − (1/n) Σ (f(X_i) − Y_i). The judge f scores all
  N items, and n human-labelled items measure and remove its bias. The result is unbiased with valid confidence intervals. This is the
  principled way to use a local judge plus a small author-labelled set.
- **[V] Miller, *Adding Error Bars to Evals*** (https://arxiv.org/abs/2411.00640): CLT standard errors; **clustered SEs** when questions
  come in groups (here, videos), which can be up to 3× the naive SE; **paired differences**; resampling answers and using next-token
  probabilities to reduce variance (the repo's first-token P(yes) is this); and **power analysis / MDE before running**.

**Recommendation for K2 and Fusion.**
1. Make every question type that can be closed-form **objective**: times (seconds), yes/no presence, order (Kendall τ or exact), state
   from a closed list. Keep a judge only for "now" and free-text error descriptions.
2. The repo's `now` is judged by the **same 9B family that reads**. That is the self-enhancement setting. Use a judge from another model
   family, or a closed-form "now" (verb + noun from a list, scored by the §5 matcher).
3. Validate the judge on an **author-labelled set** (≥ 100 items per judged type, §3.3). Report percent agreement **and Cohen's κ /
   Scott's π**, and the confusion (lenient or strict). Then report judged accuracies **PPI-corrected** with their CI.
4. Re-judge with a second judge and report whether the model ranking holds (Minerva-Ego practice). Swap answer order when comparing pairs.

---

## 3. Annotation reliability and ground truth

### 3.1 How unreliable temporal boundaries are

| Source | Finding |
|---|---|
| [V] Sigurdsson et al., ICCV 2017 (https://arxiv.org/abs/1708.02696) | Re-annotation agreed with GT at only **72.5 % IoU (Charades), 58.7 % (MultiTHUMOS)**. Median start error 0.9 ± 0.8 s, end error 1.4 ± 1.4 s (Charades). Agreement rises with activity length (ρ = 0.50). *"Evaluation metrics must account for this."* |
| [V] Moltisanti et al., ICCV 2017 | Conventional egocentric bounds: pairwise IoU 0.63 ± 0.22. With Rubicon Boundaries: 0.83 ± 0.11. Shifting bounds changes recognition accuracy by up to 10 % |
| [V] Shou et al. 2018 (THUMOS'14) | 97 % of starts agreed by several annotators; the rest excluded |
| [V] Kinetics-GEBD | 5 annotators; consistency F1 at 0.2–1.0 s; videos < 0.3 consistency dropped |
| [V] EPIC-KITCHENS-100 (https://arxiv.org/abs/2006.13256) | Start and end refined from a narration timestamp by **5 annotators per segment**, *"which resulted in higher agreements"* |
| [V] STEMO-Bench | κ = 0.88 on object identities and state transitions after training |

### 3.2 How benchmarks handle ambiguity (and which to use)
1. **A tolerance window or relative threshold, swept**: ODAS, GEBD, TCPDBench.
2. **Several annotators**:
   - GEBD takes the best F1 over annotators: lenient, do not use.
   - **[V] TCPDBench** (van den Burg & Williams 2020, https://arxiv.org/abs/2003.06222), BSDS-style: P = |TP(∪_k T_k, X)| / |X|
     (a detection is a false alarm only if it matches **no** annotator); R = (1/K) Σ_k |TP(T_k, X)| / |T_k| (averaged over annotators, so
     no annotator is favoured). One-to-one within margin M. Five annotators per series, M = 5 points.
   - **Recommended for K2** with references {CaptainCook4D start, author onset} or {author, second annotator}.
3. **Exclude or flag ambiguous instances** (ODAS, SPOC: **[V]** SPOC's annotators exclude clips where states cannot be told apart, and
   SPOC does not report boundary F-measure because OSC contours are ill-defined).
4. **A sharper definition** (Rubicon / PNR) instead of more annotators.

**Recommendation for the onset problem.**
- **Primary "when" reference = the author's onset** (Rubicon actional start, §10), on an audited set. Where CaptainCook4D fine-grained
  annotations exist, derive the onset from the defining fine-grained action and check it against the author's onset on the overlap.
- **Secondary = CaptainCook4D step start**, reported, but explicitly as "preparation start".
- **Correction model option:** estimate the annotation→onset offset per step type on dev (median −9 s overall; it will differ by step
  type: "crack egg" vs "cook"), and check it on the test audit. Report scores on raw and corrected references. Do not tune the system on
  the corrected reference *and* evaluate on it with the same videos.
- **Tolerance:** the curve over {1, 2, 3, 5, 10} s. The headline is the tolerance a user needs: for a proactive assistant, about **3 s**
  (similar to StreamingBench PO's 2 s and YETI's 5 s window). Also report Rel.Dis F1 at 0.1 / 0.2 of step length. The **floor** is the
  human–human disagreement: once a second annotator labels a subset, the median inter-annotator onset difference is the smallest
  tolerance worth reporting, as `12` already states.

### 3.3 How much human relabelling is needed
- **Estimating a proportion to ±e (95 %)** [R, standard]: n = z²·p(1−p)/e². At worst case p = 0.5: **±5 → 384, ±10 → 96, ±15 → 43** items
  (computed). Use Wilson intervals for small n (e.g. the author's 22/26 "annotation early" → 66–94 %, computed).
- **Clustering** [R, Kish design effect]: items from the same video are correlated. Effective n = n / (1 + (m−1)·ICC) for m items per video.
  So **spread the audit over many videos** (e.g. 5–10 onsets from each of 20+ videos) rather than many from a few.
- **Judge validation**: to estimate κ within about ±0.1 you need on the order of 100–200 items [R]. With PPI, even n ≈ 100–200 human
  labels give valid intervals for the judged metric on all items.
- **Concrete budget:**
  - Onsets: about **100 onsets on test** (≈ 5 per test video × 19) plus the 44 dev clips already done gives ±10 % on hit rates and a
    per-step-type offset estimate.
  - Judge: **100 "now" answers and 100 error-evidence answers** labelled blind by the author.
  - Agreement: a **second annotator on ≥ 30 onsets** (≈ 1–2 h) gives a human floor for the tolerance and an ICC/κ for the thesis
    "limits" section.

---

## 4. Statistical protocol for few videos

### 4.1 Unit, test, interval
- **The unit is the video** (or the cook; CaptainCook4D splits by cook). Questions inside a video are clustered, which is Miller's clustered
  SE case. The repo already resamples videos, which is right.
- **Paired.** Every variant runs on the same videos. Compare per-video differences d_v = score_A(v) − score_B(v), with each video
  weighted by its number of questions or equally; decide which before the run. **[V] Miller** recommends paired differences. **[V] Dror et
  al., ACL 2018** (https://aclanthology.org/P18-1128.pdf) recommends the paired bootstrap or approximate randomisation (permutation)
  when distributional assumptions fail.
- **For n = 14, use the exact paired sign-flip permutation test**: there are only 2^14 = 16,384 sign patterns, so it is exact and costs
  nothing. Report a **BCa or studentised bootstrap CI** [R] or a t-interval on d_v. The plain percentile bootstrap undercovers at
  n ≈ 14 [R, Hesterberg 2015]: it is roughly 1.96 vs t₁₃ = 2.16 and √(13/14) narrower, so about **13 % too narrow**.
- **Effect size**: report the mean d in points with its CI. Optionally d_z = mean(d)/sd(d). Also report "wins / losses / ties out of 14
  videos". It is readable and robust.

### 4.2 Power and MDE with 14 dev videos (computed from the repo's own result tables)
Back-calculated from the 95 % video-bootstrap interval widths in `k2/results/understanding/*.md`:

| Measure | Mean CI width (n tables) | Implied SE of mean diff | Implied sd of per-video diff | MDE, 80 % power, α = 0.05 two-sided, paired t (n = 14) |
|---|---|---|---|---|
| Overall understanding | 5.2 pts (28) | ≈ 1.33 | ≈ 5.0 | ≈ (2.16 + 0.87) × 1.33 ≈ **4.0 pts** (≈ 4.6 after the small-n correction) |
| A single type (`now`, `when_10s`) | ≈ 13–14 pts (7+) | ≈ 3.4 | ≈ 12.7 | ≈ **10–12 pts** |

- The pre-registered "+4 points with the interval excluding 0" therefore sits **right at the MDE for the overall score**. A true +4 effect
  is found only about half the time (power ≈ 50 %). **Per-type claims of +4 are badly underpowered**: they need ≈ 10–12 points.
- This matches **[V] Card et al., *With Little Power Comes Great Responsibility*** (EMNLP 2020, https://arxiv.org/abs/2010.06595):
  underpowered comparisons are common, and significant results from them **exaggerate effect sizes**. They warn against post-hoc power;
  compute the MDE before the run, from pilot variance like the table above.
- **Ways to gain power without new videos:**
  1. Objective scoring (removes judge noise).
  2. More questions per video only help up to the between-video variance (the clustering).
  3. Use the 19 test videos only for confirmation: **n = 33 pooled is not allowed** under the split discipline.
  4. Continuous scores instead of hit/miss: signed onset error (s) or first-token P(yes) (Miller's variance reduction).
  5. Repeated runs (K samples) for stochastic decoding (Miller: K = 2 cuts the conditional variance a lot).

### 4.3 Multiple comparisons and forking paths
- The repo has run 170+ pre-registered dev experiments. Each has its own rule, but the **family** is large. Over many +4 / CI rules,
  some will pass by chance at the 5 % rate.
- **Recommended:**
  - (a) Label dev results **exploratory** and do not adjust them, but report how many rules were tried and met (a "pass rate" of
    rules, e.g. "E1xx: 23 of 60 met").
  - (b) Freeze a **small confirmatory family** for test, e.g. at most 5 hypotheses: K2 v-final vs baseline on understanding; L1 onset F1
    at 3 s; Fusion with vs without graph on omission F1; and so on. Apply **Holm–Bonferroni** [R].
  - (c) Benjamini–Hochberg FDR if many secondary tables are given [R].
- **"2 of 3 prompt wordings"** is a good robustness rule (a sensitivity analysis, not a multiplicity fix). Keep it and state that the 3
  wordings are fixed in advance.
- **Pre-registration in ML** [V web]: NeurIPS 2020 workshop *"The pre-registration experiment: an alternative publication model for ML"*
  (Bertinetto, Henriques, Albanie, Paganini, Varol; https://neurips.cc/virtual/2020/protected/workshop_16158.html). Hofman et al.,
  *Pre-registration for Predictive Modeling* (2023, https://arxiv.org/abs/2311.18807) gives a lightweight template. Cite both for the
  repo's EXPERIMENTS.md practice.
- **Dev/test discipline**: the 19-video test set is run **once per frozen variant**, as `12` says. Check that no test-video onset or
  question was looked at during the author's §10 work. If some were, move those videos to a "contaminated" column.

---

## 5. Keeping the perception test free of task knowledge, and testing Fusion's added value

### 5.1 Recipe-agnostic labels and open-vocabulary matching
- **[V] EPIC-KITCHENS-100**: free-form narrations were parsed with spaCy into verbs and nouns and **manually grouped into 97 verb and 300 noun
  classes** (13 verb and 21 noun categories; e.g. *wash, dry, scrape, scrub, rub, soak, brush* → "clean"). The same paper defines a
  retrieval **relevance** R(x, c) = ½ (|x^v ∩ c^v| / |x^v ∪ c^v| + |x^N ∩ c^N| / |x^N ∪ c^N|), the mean IoU of the verb-class and
  noun-class sets. This is a ready-made **soft match score between a K2 log entry and a gold event**.
- **Recommended matcher (frozen before test, recipe-agnostic):**
  1. Lemmatise K2's verb and object (spaCy).
  2. Map them to **EPIC-100 verb and noun classes** with the published class lists. That vocabulary is generic kitchen vocabulary, not the
     recipe's.
  3. Fall back to **WordNet** synset or hypernym distance [R] (Miller 1995; e.g. *whisk* ~ *beat* ~ *stir*), then a sentence-embedding
     similarity threshold [R].
  4. **Calibrate the threshold on ~200 author-labelled (log entry, gold event) pairs from dev** and report the matcher's own P/R against
     the author. The matcher is then a measured instrument, not a hidden judge.
  5. Gold events are written in the same generic vocabulary (verb + noun, EPIC classes). CaptainCook4D step names ("Whisk the eggs") are
     converted to (verb, noun) once, in the label map, so no step or recipe name enters K2's prompts or K2's scoring.
- **Open-vocabulary pitfall**: a matcher that is too lenient rewards vague logs ("handling food"). Report scores at two matcher strictness
  levels (exact EPIC class; class or WordNet neighbour), and the **specificity** of the log (the share of entries that map to a
  non-generic class).

### 5.2 Fusion's added value: ablation with the same perception
**[V] PREGO** is the pattern: the same perception, an oracle variant, and the knowledge component switched. **[V] CaptainCook4D error
recognition** reports accuracy, P, R, F1, AUC. **[V web] EgoPER** (Lee et al., CVPR 2024) uses EDA and AUC; omission is one of its five
error types.

| Variant | Perception | Recipe graph | Purpose |
|---|---|---|---|
| F0 | K2 log (frozen) | none (generic reader / rules) | Baseline: what perception alone gives |
| F1 | K2 log (frozen) | K1 task graph | **The claim: F1 − F0** |
| F1-shuffled | K2 log | graph with permuted or wrong-recipe edges | Control: a gain from *any* text vs from the *right* knowledge |
| F-oracle | Gold events rendered as a log | K1 graph | Upper bound: Fusion without perception error |
| F0-oracle | Gold events | none | Shows how much the graph helps when perception is perfect |

- Run all variants on the **same frozen K2 logs**: the same file hash, the same t_write times.
- **Metrics:**
  - *Step recognition*: online, per step onset, with the ODAS-style point AP or hit-rate curve over {1, 2, 3, 5, 10} s against the
    author onset; plus segmental F1@{10, 25, 50} and Edit.
  - *Omission alerts*: event-level P/R/F1 (an alert is TP if the named step is truly missing and the alert fires before the step's
    deadline, or within τ of the moment it became overdue); **false alarms per hour**; **lead time** distribution; and the
    **AMOC-style curve** (lead time against FA/h over the threshold).
  - *Error (event) detection*: P/R/F1 and AUC per CaptainCook4D category, visually checkable categories in K2, order and missing in
    Fusion.
  - *Egg state*: macro-F1 and transition-time absolute error (PNR style), as `12` already specifies.
- **Statistics:** paired, per video; F1 − F0 is the confirmatory test; the shuffled control must *not* show the gain.
- **Interpretation:**
  - F-oracle − F0-oracle large but F1 − F0 small → knowledge helps but perception limits it. This is the thesis's dual-tier argument.
  - Both small → the graph adds little.

---

## 6. The protocol in one page (proposed for `Notes/12` revision)

**K2 (memory, recipe-agnostic)**
1. *L1 log vs gold, no reader:*
   - Event P/R/F1 with one-to-one matching, swept tolerance {1, 2, 3, 5, 10} s, headline at 3 s, against the **author onset** (Rubicon
     actional start). The CaptainCook4D start is reported as "preparation start". TCPDBench-style multi-reference P/R when both are used.
   - Signed error median and IQR.
   - Segmental F1@{10, 25, 50} and Edit.
   - Object and state probes accuracy.
   - Streaming rule t_write ≤ query time.
   - Verb/noun matching by EPIC-100 classes, then WordNet, with the matcher's measured P/R.
2. *L2 reader on oracle memory* (ceiling) and *L3 system* questions, by type: now, when, order, presence, error. Closed-form wherever
   possible. One question per call (E81).
3. *Judge (only where needed):* a different family from the reader. Validated on ≥ 100 author labels per type with κ / π. PPI-corrected
   accuracy.
4. *Runtime beside quality*: accuracy with latency (StreamRAG / VSAS practice), and streaming accuracy with the measured 5090 latency.

**Fusion (knowledge)**: the F0 / F1 / F1-shuffled / oracle ablation on frozen K2 logs; step-onset curve, omission P/R/F1 + FA/h + lead
time + AMOC; error P/R/F1/AUC; egg-state macro-F1 + PNR-style error.

**Statistics**
- Video is the unit; paired per-video differences; exact sign-flip permutation p (2^14) and a BCa / t CI; mean difference + wins/losses.
- MDE ≈ 4–5 pts overall, ≈ 10–12 pts per type with 14 dev videos. Do not pre-register per-type +4 rules as confirmatory.
- Dev = exploratory with a reported rule pass-rate. Test = ≤ 5 confirmatory hypotheses with Holm. 2-of-3 wordings kept as robustness.

**Ground truth**
- Author onsets on ≈ 100 test onsets spread across videos.
- A second annotator on ≥ 30 for the human floor.
- CaptainCook4D fine-grained actions used where available.
- Ambiguous onsets excluded and counted.

---

## 7. Claims not verified from source here (recollection or partial)
- The edit score formula (Lea et al., ECCV 2016): taken from memory and the common MS-TCN implementation; the TCN paper only cites it.
- OVO-Bench's exact score-based formula (the late-answer discount 2^(−Δ·p), p = 0.5): seen in a garbled PDF extraction; check the
  supplement before quoting it.
- EgoPER's EDA / AUC definitions: from a web search summary of later papers, not the EgoPER PDF.
- QaEgo4D (Bärmann & Waibel 2022): not checked.
- Kish design effect, Holm, Benjamini–Hochberg, Wilson interval, BCa, and percentile-bootstrap undercoverage at small n (Hesterberg 2015):
  standard statistics, not re-read.
- The κ precision claim (100–200 items for about ±0.1): rule of thumb; the exact n depends on the prevalence.
- WordNet (Miller 1995) and sentence-embedding matching for verb synonyms: a design proposal, not a cited benchmark practice. EPIC
  grouped its classes by hand, not with WordNet.
- Basseville & Nikiforov (detection delay), Fawcett & Provost 1999 (AMOC origin): cited via Hoai & De la Torre, not read.
- PPI: the mean estimator was read in the PDF; validity conditions (i.i.d. labelled subset drawn from the same distribution) are from
  memory. **The human-labelled subset must be a random sample of the judged items.**
- The MDE table assumes the observed bootstrap CI widths reflect the true between-video sd. With n = 14 the sd estimate itself is noisy
  (±~20 %).
- ProactEgoMem and EgoStream metrics are from the repo's `Notes/15`, not re-read.
- Whether the CaptainCook4D fine-grained (20 %) subset overlaps the 14 dev / 19 test egg videos: not checked; look at the dataset's
  annotation files.
