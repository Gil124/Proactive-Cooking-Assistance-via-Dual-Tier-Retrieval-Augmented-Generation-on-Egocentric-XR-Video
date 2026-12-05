# 26a. Literature: when should a proactive assistant speak?

Full review behind `26-agent-intervention.md` §2 (Agent session, 2026-12-05; web and a copy of the Zotero library). Written before the author's audio-only decision for the first test: where it says "visual suggestion" or "icon", read the audio form in Notes/26 §1.


Scope: the agent layer turns K2 memory entries, Fusion omission / error candidates with a verifier P(yes), and K1 safety bounds into
`D_t` (0 silent, 1 visual suggestion, 2 alert) with cooldowns, with no user query.

Marks: **[V]** checked in the source during this review (full text or HTML, or the abstract where the claim is abstract-level);
**[U]** not checked now (secondary source, or taken from the repo bibliography without re-reading). "Tnnn" = entry in
`Notes/07-bibliography.md`; "[n]" = PIC numbering in the same file; "Z" = already in the author's Zotero library (read from a copy).

Date of review: 2026-12-05. All search was web search; no data left the laptop; no third-party code was run.

## (a) Findings per topic

### 1. Timing and interruptibility

- **Interrupt at coarse breakpoints between subtasks.** Adamczyk & Bailey (CHI 2004, 16 participants) interrupted users at
  model-predicted "best" moments (between subtasks), "worst" moments (mid-execution), random moments, or not at all. The best
  moment gave 56 % less annoyance than the worst and 43 % less than random, and conveyed 43 % more respect than the worst and
  27 % more than random; best points also lowered frustration, time pressure and mental effort. **[V]** (PDF text)
- **Deferring notifications to breakpoints works in practice.** Iqbal & Bailey (CHI 2008): scheduling notifications at
  detected breakpoints lowers frustration and reaction time versus immediate delivery; the right breakpoint *type* (coarse vs
  fine) depends on how relevant the content is to the current task; breakpoint models detect breakpoints well but confuse their
  types. **[V]** (abstract) [T125, Z]
- **Phone version.** Okoshi et al., Attelia (PerCom 2015): notifications at detected breakpoints gave 46 % lower cognitive load
  than random timing in the lab, and 33.3 % lower in a 16-day, 30-person field study (for the more timing-sensitive users).
  **[U]** (abstract via search snippets)
- **Interruptibility is predictable from simple sensors.** Fogarty, Hudson et al. (TOCHI 2005): office workers' "highly
  non-interruptible" state predicted at 82.4 % from (simulated) sensors versus 76.9 % for human estimators, chance 68 %;
  whether the person is talking was a key feature. **[V]** (PDF text)
- **Expected-utility thresholds and a middle option.** Horvitz, "Principles of mixed-initiative user interfaces" (CHI 1999):
  12 principles, among them "considering the status of a user's attention in the timing of services", "inferring ideal action
  in light of costs, benefits and uncertainties", "employing dialog to resolve key uncertainties", "minimizing the cost of poor
  guesses about action and timing", "scoping precision of service to match uncertainty", "maintaining working memory of recent
  interactions" and "continuing to learn by observing". Act when p(G|E) > p*, where p* comes from the four utilities
  u(A,G), u(A,¬G), u(¬A,G), u(¬A,¬G); adding dialog gives two thresholds p*(¬A,D) and p*(D,A), so three regions: do nothing,
  ask/suggest, act. LookOut deferred its offer by a sigmoid function of message length (learned per user), and its wait before
  timing out "is a function of the inferred probability that a user desires the service". **[V]** (PDF text) [T126, Z]
- **JITAI framing.** Nahum-Shani et al. (Ann. Behav. Med. 2018): decision points, intervention options (including providing
  nothing), tailoring variables, decision rules, proximal and distal outcomes; receptivity and burden are tailoring concerns.
  **[U]** (repo note says abstract-level) [T127, Z, also [19] IREC uses it]
- **Wearable, working-memory timing.** ProMemAssist (Pu et al., UIST 2025): utility = (0.6·Importance + 0.4·Relevance) −
  (displacement cost + interference cost); deliver if utility > 0.75, defer to a queue if 0 < utility ≤ 0.75 (re-evaluated at
  later memory updates), discard if ≤ 0. In a 12-person within-subject study it delivered 130 messages versus 332 for an LLM
  baseline, with 24.6 % versus 9.34 % of delivered messages positively engaged, and lower frustration (NASA-TLX 2.32 vs 3.14,
  p = .043); perceived interruption 4.45 vs 5.18 (n.s.). **[V]** (HTML) [T134, Z]

### 2. Alert fatigue, false-alarm budgets, cooldowns, escalation

- **Cry wolf.** Breznitz, *Cry Wolf: The Psychology of False Alarms* (Erlbaum, 1984): each false alarm lowers the credibility
  of the warning source and the willingness to respond. **[U]** (book not read; secondary descriptions; later field evidence
  is mixed)
- **People respond at the alarm's hit rate.** Bliss, Gilson & Deaton (Ergonomics 1995): about 90 % of participants matched
  their response rate to the alarm's true-alarm probability; about 10 % used all-or-none. **[V]** (abstract) [T130, Z]. Bliss &
  Acton (Appl. Ergon. 2003): collision-alarm reliability drives reactions. **[U]** [T131, Z]
- **False alarms cost more than misses, and there is a reliability floor.** Dixon, Wickens & McCarley (Human Factors 2007):
  false-alarm-prone automation hurts both compliance and reliance more than miss-prone automation. **[U]** [T128, Z]. Wickens &
  Dixon (TIES 2007): benefit is linear in reliability; below about 0.70 reliability, diagnostic automation is worse than none.
  **[V]** (abstract via search) [T129, not in Z]
- **Clinical alarm load.** Paine et al. (J. Hosp. Med. 2016, 24 + 8 studies): actionable alarms ranged from < 1 % to 36 %;
  the most promising fixes were widening thresholds, alarm delays, and electrode changes. **[V]** (abstract) [T132, Z].
  Görges, Markewitz & Westenskow (Anesth. Analg. 2009): 41 % of ICU alarms were ignored; a 14 s delay would remove about 50 %
  and a 19 s delay about 67 % of ignored and ineffective alarms (934 → 274 with delay plus context detection). **[U]** (abstract
  via secondary pages; a commentary questions patient safety of delays) [not in T, not in Z]
- **Repeats are the worst kind of noise.** Ancker et al. (BMC Med. Inform. Decis. Mak. 2017, 112 clinicians, 2010 to 2013):
  odds of accepting a reminder fell about 30 % for each additional reminder per encounter and about 10 % per 5-point rise in
  the share of repeated alerts; no time-based desensitisation for new alerts; workload volume itself had no effect. **[V]**
  (abstract via search) [not in T, not in Z]. Van der Sijs et al. (JAMIA 2006): drug-safety alerts overridden in 49 % to 96 %
  of cases. **[V]** (abstract via search) [not in T, not in Z]
- **Escalation and salience by priority.** IEC 60601-1-8 defines high / medium / low alarm priorities by how fast harm could
  follow, with distinct auditory bursts (high: about 10 fast pulses; medium: 3; low: 1 or 2) and louder sounds for higher
  priority. No escalation-over-time rule was found in accessible text. **[U]** (vendor and patent descriptions only)
- **Cooldowns in proactive AI.** YETI allows at most one intervention per 5-frame episode at 1 fps and a minimum 1 s gap after
  an intervention (m = 1 s). **[V]** (HTML). The Streaming Interventions turn-based baselines keep the last 1 min of feedback in
  the prompt and tell the model not to repeat it. **[V]** (HTML). Dispider: removing its "already answered" token makes the
  model answer too often (TVG F1 36.1 → 20.1). **[V]** (HTML). PrISM-Observer reports no cooldown. **[V]**
- **Duplicates are the dominant failure of learned speakers.** ProactiveVideoQA: 99.4 % of MMDuet's extra replies on EGO
  are duplicates (81.3 to 99.4 % across domains). **[V]** (HTML) [T118, Z]. MMDuet: lowering its threshold from 0.6 to 0.3
  doubles turns (13.7 → 27.0) but after de-duplication only 4.0 → 7.6. **[V]** (HTML) [T116, Z]

### 3. Confidence thresholds and calibrated abstention

- **Selective prediction.** Geifman & El-Yaniv (NeurIPS 2017): threshold the softmax response to guarantee a target risk with
  probability 1 − δ (e.g. 2 % top-5 ImageNet error at 99.9 % confidence with about 60 % coverage). **[V]** (abstract) [not in T,
  not in Z]. Whitehead et al. (ECCV 2022): with its own softmax a VQA model answers < 8 % of questions at 1 % risk; a learned
  selector about 15 to 17 %. **[U]** [T141, Z]. Look Again Before You Abstain (2026): < 5 % VLM hallucination needs > 80 %
  abstention per claim. **[U]** [T142, Z]
- **Conformal risk control (CRC).** Angelopoulos et al. (ICLR 2024): for a loss L_i(λ) non-increasing in λ and bounded by B,
  choose λ̂ = inf{λ : (n/(n+1))·R̂_n(λ) + B/(n+1) ≤ α}; then E[L_{n+1}(λ̂)] ≤ α, and it is not overly conservative
  (≥ α − 2B/(n+1)). Example: FNR at α = 0.1 gives 0.0987 ± 0.0114 over 1000 trials. **[V]** (HTML) [T137, Z]
- **Learn then Test (LTT).** Angelopoulos, Bates, Candès, Jordan, Lei (2021): an (α, δ)-risk-controlling threshold satisfies
  P(R(λ̂) ≤ α) ≥ 1 − δ; framed as multiple testing over a grid of λ with Hoeffding-Bentkus p-values and fixed-sequence testing
  (no multiplicity correction) or Bonferroni; handles non-monotone risks and several risks at once (null = any risk above its
  level, p-value = max of per-risk p-values). **[V]** (HTML) [T138, Z]
- **Distribution shift online.** Adaptive conformal inference (Gibbs & Candès, NeurIPS 2021) updates α_t online after each
  miss / hit. **[U]** [T139, Z]
- **Act on a confident set, else ask.** KnowNo (Ren et al., CoRL 2023): conformal sets over LLM actions; act on a singleton,
  otherwise ask for help. **[U]** [T140]
- **Expected utility with false alarm vs miss vs late.** From Horvitz's equations (above, [V]): act iff
  p > p* = C_FA / (C_FA + C_miss), where C_FA = u(¬A,¬G) − u(A,¬G) and C_miss = u(A,G) − u(¬A,G). Lateness enters as a benefit
  that decays with delay (NAB's sigmoid and ProAssist's |Δt|^1.5 cost, below, are two concrete decay shapes).

### 4. Learning from user reactions

- **HeartSteps micro-randomised trial.** Klasnja et al. (Ann. Behav. Med. 2019, 44 adults, 6 weeks, 5 decision points a day):
  walking suggestions raised steps in the next 30 min by about 24 % (59 steps) on average, with the effect largest at first and
  shrinking over the weeks (habituation or burden); anti-sedentary messages had no detectable effect; abstract-level pooled
  effect 14 % (35 steps), p = .06. **[U]** (search summary of PMC6401341; the numbers differ between abstract and full text)
  [not in T, not in Z]
- **HeartSteps V2 RL.** Liao, Greenewald, Klasnja & Murphy (IMWUT 2020): Bayesian linear Thompson sampling decides five times a
  day whether to send; action-centering guards against a wrong baseline model; a **dosage** variable X_{t+1} = 0.95·X_t + 1{sent}
  feeds a proxy MDP whose term η lowers the send probability when recent dose is high (burden as delayed negative effect);
  send probabilities clipped to [0.1, 0.8] to keep exploring and to keep off-policy evaluation possible; "unavailable" times
  (e.g. driving) force no-send. **[V]** (ar5iv HTML) [not in T, not in Z]
- **Industrial notification RL.** Yuan et al. (LinkedIn, arXiv:2202.03867, 2022): offline Double DQN for sequential
  notification decisions, with state-marginalised importance sampling for off-policy evaluation, launched in production.
  **[V]** (abstract) [not in T, not in Z]. Mehrotra & Musolesi survey of intelligent notification systems (arXiv:1711.10171);
  PrefMiner mines rules from responses including dismissals. **[U]**
- **Welcome-ness models.** ProactiveBench / "Proactive Agent" (Lu et al., arXiv:2410.12361): a reward model of whether
  unsolicited help would be accepted, F1 55 to 66 %. **[U]** [T121, Z]
- **Learning in mixed-initiative UIs.** LookOut fits a per-user timing model from when users invoke the service themselves
  ("continuing to learn by observing"). **[V]** [T126]

### 5. Egocentric / AR task-guidance assistants

- **PrISM-Observer** (Arakawa, Yakura, Goel, UIST 2024): step-graph Viterbi over noisy recognisers (smartwatch); start a
  timer only when the step-duration entropy falls below a per-step threshold and stays stable; remind at E[D] − 15 s, notify
  "forgotten" at E[D] + 15 s only if the step was not detected. Cooking timing error 119.5 → 61.5 s (about 49 %, not the
  claimed > 50 %); 22 of 25 forgotten-step notices correct; 20 of 27 interventions rated ≥ 5/7 for timing (N = 10). No
  cooldown or rate limit. **[V]** (HTML) [T100 / T123, Z]. PrISM-Tracker (IMWUT 2022). **[U]** [T124, Z]
- **YETI (title verified: "YETI (YET to Intervene) Proactive Interventions by Multimodal AI Agents in Augmented Reality
  Tasks", Bandyopadhyay et al., arXiv:2501.09355).** Drops static frames (SSIM ≥ 0.9), flags frames where the change in
  PaliGemma's object count is within ±1 of a local extremum, at most one per 5-frame episode, 1 s gap. A detection is a TP if
  within 5 s of a HoloAssist intervention start. YETI Global P 41.86 / R 88.31 / F 56.17 vs HoloAssist best 48.31 / 37.59 /
  42.28. **[V]** (HTML) [[8], Z]. Note: its recall gain comes with lower precision than the HoloAssist baseline.
- **Sensible Agent** (Lee et al., UIST 2025): decides *what* (multi-choice, binary or icon query) and *how* (visual, audio,
  both; gaze / gesture / voice input) from context, social setting included; *when* is only a trigger "such as a pause in
  activity or gaze fixation". N = 10: raw NASA-TLX 20.55 vs 43.27, preference 6.0 vs 3.8, but slower (28.5 s vs 16.4 s).
  **[V]** (HTML) [[9], Z]
- **Satori** (Li et al., CHI 2025): BDI user model; continuously forecasts the next action (GPT-4V, 4 frames at 1 fps) and
  shows the cached guidance when step completion is detected, with user confirmation (pinch or voice) to stop error
  propagation; the naive version made users wait about 3 s after an action. N = 16 within-subject vs a designer
  Wizard-of-Oz; "timing prediction performs similarly to the baseline" (numbers not read). **[V]** (HTML, partial) [not in T, Z]
- **Pro²Assist** (Xu et al., IMWUT 2026): step-aware continuous reasoning on AR glasses; up to 2.29× baseline timing accuracy;
  90 % of 20 users found it useful; no false-intervention rate. **[V]** (abstract) [T122, Z]
- **Vinci2 / EgoServe** (Gong et al., ECCV 2026): > 3,000 service instances over 4 memory horizons, "from immediate safety
  alerts to long-term habit coaching"; EgoMemo decides per timestep by retrieval-augmented reasoning whether help is
  warranted. Timing metric not on the abstract page. **[V]** (abstract) [T15, Z]
- **HoloAssist** (Wang et al., ICCV 2023): about 6 % of actions are mistakes; mistake F 40.2 vs 27.7 random, precision
  10 to 13 %; intervention-type prediction about 48 %. **[U]** [T106, Z]
- **Live cooking guidance on CaptainCook4D.** Bhattacharyya et al., "Can Multi-Modal LLMs Provide Live Step-by-Step Task
  Guidance?" (NeurIPS 2025): Qualcomm Interactive Cooking; scoring within a 30 s window around the ground-truth time;
  LiveMamba speaks via a `<response>` token (no numeric threshold), streaming IC-Acc 31.5, mistake F1 0.13 (P 0.17, R 0.10);
  Gemini 2.5 Flash 23.1 / 0.02. **[V]** (HTML) [T163 / T233, Z]. "Streaming Interventions" (Ego-MC-Bench, arXiv:2606.09547):
  same 30 s window; a binary speak / silent head after every frame; base Qwen3.5-2B mistake P 0.02 / R 0.44 (over-talks),
  QICD-only fine-tune P 0.75 / R 0.06 (under-talks), Ego-CoMist+ P 0.35 / R 0.23 / F1 0.27; Gemini 3 Flash P 0.19 / R 0.30.
  **[V]** (HTML; text and tables disagree on some F1 values) [T55, Z]
- **PROVIA** (arXiv:2609.20638): a sequential test turns per-frame mistake probabilities into alarms; CaptainCook4D recall at
  0.1 false alarms / min (6 / h) 0.154 vs 0.128; warns first-mistake-cut evaluation is solvable by timing alone. **[U]** [T164, Z]
- **Mistake detection as alert input.** PREGO precision only 10.7 to 30.7 even with oracle steps [T88, Z]; EgoPER one-class
  EDA 57.0 [T101]; ZeProM zero-shot Qwen3.5 [T104, Z]. **[U]** (repo notes). All imply low alert precision from perception alone.

### 6. Proactive streaming-video models (details in table (b))

Common pattern: a per-frame or per-clip binary "speak / stay silent" decision, trained with frame-level labels (positive at
or near response times), with an inference threshold picked on validation. Failure modes reported in the sources: duplicates
(MMDuet, ProactiveVideoQA), ~2 s timing error even when learned (VideoLLM-online TimeDiff 2.05 to 2.32 s, LION-FS 2.15 s
[T117]), and low precision of triggers (Em-Garde SSR precision 14.87). EgoLife (Yang et al., CVPR 2025) is a QA assistant
(EgoButler = EgoGPT + EgoRAG); no unprompted when-to-speak mechanism on the abstract page. **[V]** (abstract)

### 7. Offline evaluation of proactive interventions

- **Tolerance windows in use:** 2 s (StreamingBench [T231], Em-Garde appendix), 5 s (YETI), 30 s (Interactive Cooking,
  Streaming Interventions), ±15 s (PrISM-Observer offsets). **[V]**
- **Asymmetric timing cost.** ProAssist matches predicted and reference turns one-to-one (bipartite, LAPJV) with cost =
  semantic cost + |i − j|^p, p = 1.5, allowed only within [−L, R] with L = R/2 (late penalised more), R = 2.5 s for narration
  and 1.5 to 6.0 s for dialogue, 2 fps; semantic match threshold 0.5. Its F1 correlated only r = 0.35 with human judgement;
  the LLM-judge overall score 0.47. **[V]** (HTML) [[26], Z]
- **Silence as a partial score.** PAUC (ProactiveVideoQA): per reply span, area under a polyline from (t_start, 0.5) to the
  judge score, so staying silent beats a wrong reply; ω = 0.5 mixes timing and final correctness. **[V]** [T118, Z]
- **Earliness-weighted windows.** NAB (Lavin & Ahmad 2015): window = 10 % of the file length / number of anomalies; only the
  earliest detection in a window counts; a scaled sigmoid gives more credit to earlier detections and graded penalties to
  false positives after the window; application profiles (standard, reward low FP, reward low FN) weight TP / FP / FN; the
  standard profile is set so random detections 10 % of the time score zero on average. **[V]** (PDF text) [T153, Z]
- **Lead time vs false alarms.** Hoai & De la Torre, max-margin early event detectors (IJCV 2014): AMOC curve (normalised time
  to detection vs false-positive rate). **[U]** (already cited [V] in `Notes/24-evaluation-protocol.md` §5; not in T, not in Z)
- **Range-based P / R** (Tatbul et al., NeurIPS 2018) [T154] and change-point P / R with multiple annotators (van den Burg &
  Williams) [T216]. **[U]**

## (b) Proactive streaming-video models: when to speak

| Model (venue) | When-to-speak mechanism | Training signal | Timing metric | Reported numbers | Mark, refs |
|---|---|---|---|---|---|
| VideoLLM-online / LIVE (CVPR 2024) | LM predicts EOS on each frame's last token = stay silent; inference threshold θ on EOS (0.5 to 0.8 "much better" than none) | streaming EOS loss on silent frames (weight 1.0, plain CE beat focal / OHEM); LLM-generated responses at state changes (Ego4D, COIN) | TimeDiff (s), Fluency, LM-PPL | Ego4D narration TimeDiff 2.32 s (7B), 2.05 s (8B+); 13.5 fps, 18.2 GB on A100 | [V], T12, Z |
| MMDuet (arXiv 2411.17991) | per-frame "informative" and "relevance" heads; respond when accumulated score reaches s = 2 (captioning) or the sum exceeds t (0.3 to 0.6) | MMDuetIT, 109k examples | YouCook2 dense captioning F1; in-span score; turns | YouCook2 F1 19.2 (21.7 with previous replies removed); t 0.6 → 0.3: turns 13.7 → 27.0, 4.0 → 7.6 after dedup | [V], T116, Z |
| Dispider (arXiv 2501.03218) | separate light decision module (Qwen2-1.5B) on scene-change clips (SigLIP cosine); binary head on a `<TODO>` token, `<ANS>` marks past answers; threshold not given | BCE on respond / wait from timestamped data (GroundVQA, ET-Instruct, 50K implicit QA) | StreamingBench Proactive Output; ETBench F1 | PO 25.34; TVG F1 36.1 vs 13.2 (VideoLLM-online); without `<ANS>` 20.1 (answers too often) | [V], not in T, not in Z |
| StreamBridge (NeurIPS 2025) | decoupled activation model (LLaVA-OV 0.5B + score head on an activation token, 16 tokens / frame) runs beside the main Video-LLM; respond when score > α = 0.35 (too low or high α both hurt) | last P % of frames of each clip labelled positive, P ~ U(0, 50 %); 180k samples | ET-Bench F1 averaged over IoU 0.1 to 0.7 | DVC F1 38.3 (Qwen2-VL) vs 33.8 Dispider; TVG 34.3 vs 36.1 Dispider | [V], T160, Z |
| ProAssist (EMNLP 2025) | at each frame, silent if P([EOS]) > θ; θ picked by validation F1 from 0.1, 0.2, ... (chosen 0.2 to 0.5) | 30,135 synthetic dialogues (478.7 h, 6 egocentric datasets); negative frame subsampling ρ = 0.1 | one-to-one matched P / R / F1 with asymmetric window (R 1.5 to 6 s, L = R/2, cost |Δ|^1.5) + LLM judge | dialogue F1 36.25 (P 44.24, R 31.52); F1 vs human r = 0.35 | [V], [26], Z |
| YETI (arXiv 2501.09355) | training-free: SSIM < 0.9 and object-count change at a local extremum (±1); one per 5-frame episode; 1 s gap | none (signals from PaliGemma) | P / R / F within 5 s of HoloAssist intervention start | Global P 41.9 / R 88.3 / F 56.2 vs HoloAssist 48.3 / 37.6 / 42.3 | [V], [8], Z |
| Em-Garde (arXiv 2603.19054) | at query time a 7B VLM writes visual-cue proposals; a 2B embedder matches a 2 s window at 2 fps; trigger when similarity rises > 0.04; a responder MLLM verifies | proposal parser (RL reward window 4 s) | online P / R within 2 s; PAUC | OVO-Bench forward active F1 30.99 vs MMDuet-2 20.51; precision low (SSR 14.87) | [V], [25], Z |
| LiveMamba (NeurIPS 2025) | `<vision>` / `<response>` tokens; external re-planner (Qwen3-32B) on out-of-order feedback | Interactive Cooking (CaptainCook4D) timed instructions and mistake alerts | IC-Acc, mistake P / R / F1 in a 30 s window | IC-Acc 31.5, mistake F1 0.13 (P 0.17, R 0.10); 8.1 fps on H100 | [V], T163, Z |
| Streaming Interventions / Ego-CoMist (arXiv 2606.09547) | binary speak / silent action head after each frame; no threshold given | counterfactual synthetic interventions (Ego-CoMist) | IC-Acc, P / R / F1, 30 s window | Qwen3.5-2B: base P 0.02 / R 0.44; Ego-CoMist+ P 0.35 / R 0.23 / F1 0.27 | [V], T55, Z |
| StreamMind (ICCV 2025) | event-gated "cognition gate" invokes the LLM only on events | | | | [U], T11, Z |
| LION-FS (CVPR 2025) | fast respond / silent heads, slow reasoning | | TimeDiff | TimeDiff 2.15 s | [U], T117, Z |
| Vinci2 / EgoMemo (ECCV 2026) | training-free; per timestep, memory retrieval decides if help is warranted | | EgoServe (not read) | | [V] abstract, T15, Z |
| SensibleAgent (UIST 2025) | not a when model: trigger on pause or gaze fixation; decides what and how | | user study | TLX 20.6 vs 43.3 | [V], [9], Z |
| EgoLife (CVPR 2025) | none found (QA assistant) | | | | [V] abstract, not in T, not in Z |

Benchmarks: ProactiveVideoQA PAUC [T118, Z]; StreamingBench proactive output (2 s) [T231, Z]; OVO-Bench forward active
responding [T119, Z]; EgoPro-Bench [T26, Z]; ProactEgoMem [T7 / T57, Z]; VSAS-Bench [T54, Z].

## (c) Design implications for our policy

Values marked "proposal" are ours, set before any HD-EPIC look, with the evidence that motivates them. They should be
pre-registered (`Notes/26-agent-intervention.md`) and varied in a sensitivity analysis, never tuned to HD-EPIC labels.

1. **Threshold from costs, not from data.** Use Horvitz's rule per channel: deliver iff calibrated p > p* = C_FA / (C_FA + C_miss).
   Proposal: for `D_t = 2` safety alerts (burn, K1 bound exceeded) C_miss : C_FA = 10 : 1 gives p* ≈ 0.09; for `D_t = 1`
   suggestions (minor, reversible) C_miss : C_FA = 1 : 2 gives p* ≈ 0.67. Report results over a grid of cost ratios
   (1:1 to 20:1) so the conclusion does not hinge on one guess. The two-threshold `τ1 / τ2` design in `Notes/04-architecture.md`
   §4.9 is exactly Horvitz's three-region picture (silent, dialog / suggestion, act / alert).
2. **Calibrate P(yes) before thresholding it.** VLM self-confidence is weak (T141, T142). Two options with guarantees:
   (a) CRC with loss = false alerts per video, capped at B, non-increasing in the threshold: E[false alerts / video] ≤ α.
   Caveat: with n = 14 calibration videos and B = 5 the slack B/(n+1) ≈ 0.33 alerts per video, so the cap must be small or n larger
   (CaptainCook4D gives more videos). (b) LTT over a threshold grid with two risks at once (false alerts per hour ≤ α1 and miss
   rate ≤ α2), fixed-sequence testing from strict to loose. Fit on P03, confirm on P04 (a declared participant split), never P08.
3. **False-alert budget.** Evidence: credibility falls per false alarm (Breznitz); users respond at the alarm's precision
   (Bliss 1995); below about 0.70 reliability automation is worse than none (Wickens & Dixon 2007); repeated alerts cut acceptance
   about 30 % each (Ancker 2017); PROVIA reports operating points at 6 false alarms / h. Proposal: `D_t = 2` at most 1 false alert
   per hour of cooking with precision ≥ 0.7; `D_t = 1` at most 6 delivered suggestions per hour in total (true or false) with
   precision ≥ 0.5. Report recall at 1, 3 and 6 false alerts / h so readers can pick their own budget.
4. **Defer suggestions to breakpoints, never alerts.** Evidence: 56 % less annoyance at coarse breakpoints (Adamczyk & Bailey),
   lower frustration (Iqbal & Bailey), 33 to 46 % lower load (Okoshi), YETI / Sensible Agent pause triggers, Satori's delivery at
   step completion, ProMemAssist's defer queue. Proposal: a `D_t = 1` item waits in a queue until a breakpoint (K2 action track
   changes, hands free, or Fusion detects a step boundary), with a maximum wait of 30 s or until the K1 step deadline, whichever
   comes first; re-score it on delivery and drop it if resolved (ProMemAssist discards 57 of 218 candidates). `D_t = 2` is
   delivered immediately (Notes/04 already says so).
5. **Persistence before first delivery.** Görges et al.: a 14 to 19 s delay removed 50 to 67 % of ignored ICU alarms; Paine et
   al. list delays among the most effective fixes. Proposal: a `D_t = 1` candidate must persist over 2 verifier looks or 15 s
   (PrISM-Observer also uses 15 s offsets); `D_t = 2` needs only one look above its threshold (safety first) or a K1 bound breach.
   A sequential test (CUSUM / SPRT, T135 / T136, as in PROVIA) is the principled version of "persist".
6. **Cooldowns.** Proposal, three levels: (a) per item: no repeat of the same message until K2 shows the state changed or
   120 s pass (Ancker: within-item repeats drive fatigue; ProactiveVideoQA / MMDuet: duplicates dominate); (b) global: at least
   30 s between any two `D_t = 1` deliveries (Streaming Interventions keeps 1 min of "do not repeat" memory; YETI's 1 s is too
   short for a cook); (c) none across severities: an alert on another item is never blocked by a suggestion cooldown. Keep a
   working memory of what was said (Horvitz principle 11; Dispider's `<ANS>` token halves the false responses).
7. **Dosage-aware threshold.** Borrow HeartSteps V2: keep dose x_{t+1} = 0.95·x_t + 1{delivered} per decision point and raise the
   `D_t = 1` threshold with dose (p*_t = p* + k·x_t), so a burst of suggestions makes the next one harder. HeartSteps' effect
   shrank over weeks (habituation), so budgets should be conservative from the start.
8. **Escalation.** Horvitz's middle region and IEC priority levels: an unresolved `D_t = 1` escalates to `D_t = 2` only if
   (a) evidence grows (CUSUM statistic crosses the higher bound) or (b) the K1 safety bound is approached (time-to-bound below a
   margin), as in the scrambled-egg example of Notes/04 §4.9. Escalation changes salience (audio, central placement), not only the
   text. Never de-escalate silently: log resolution.
9. **Learning from dismissals (deployment, not offline).** With no users in the offline replay, learning cannot be scored now.
   For the prototype: log each delivery's outcome (acted on, dismissed, ignored); keep a Beta posterior of usefulness per
   message type and sample it (Thompson) to scale the type's threshold; clip the delivery probability to [0.1, 0.8] for
   `D_t = 1` as HeartSteps did, so the policy keeps exploring and stays evaluable off-policy; never learn on `D_t = 2` safety
   alerts (they stay rule-based). Treat a dismissal as weak negative evidence (it may be "already knew", not "wrong").
10. **What, not only when.** Sensible Agent's result (much lower workload, slower interaction) argues for icon / binary-choice
    cues for `D_t = 1` and short audio only for `D_t = 2`; ProAssist and Streaming Interventions show the text itself is a
    separate, model-judged quality, so score timing and content separately.

## (d) Evaluation metrics for the offline replay

Replay the frozen K2 log + Fusion candidates through the policy, as the Notes/24 protocol does for Fusion. Objective (timed
labels) vs model-judged is stated per metric.

| Metric | Definition | Why / source | Objective? |
|---|---|---|---|
| Alert P / R / F1 at a tolerance | one-to-one matching of deliveries to labelled moments within an asymmetric window: early up to 30 s before (for omissions, before the K1 deadline), late up to 15 s after | YETI 5 s, Interactive Cooking 30 s, ProAssist L = R/2 | yes |
| Above-chance F1 | F1 minus that of a random policy with the same number of deliveries per video (`e202_chance.excess`) | repo rule; Em-Garde shows always-yes games accuracy | yes |
| False alerts per hour | unmatched deliveries / video hours, per severity | Notes/24; PROVIA reports recall at 6 / h | yes |
| Recall at fixed FA / h | recall at 1, 3, 6 false alerts / h; full lead-time vs FA curve (AMOC) | PROVIA, Hoai & De la Torre | yes |
| Lead time | signed seconds from label to delivery (negative = early); median and per-video interval | VideoLLM-online TimeDiff, PrISM timing error | yes |
| NAB-style score (reward-low-FP profile) | earliest delivery per window, sigmoid earliness credit, graded FP penalty, scaled 0 (null policy) to 100 (perfect) | NAB | yes |
| Duplicate rate | share of deliveries repeating an earlier message on the same item before its state changed | ProactiveVideoQA | yes (rule-based) |
| Interventions per minute | all deliveries / video minutes, per severity | burden, Ancker | yes |
| Severity confusion | 3 × 3 table of delivered `D_t` vs labelled severity; under-escalation (2 → 1) reported separately | IEC priorities | partly (severity labels are ours) |
| Breakpoint compliance and deferral delay | share of `D_t = 1` delivered at a breakpoint; seconds deferred; items dropped as resolved | Iqbal & Bailey, ProMemAssist | yes, given K2 breakpoints |
| Expected-utility score | Σ benefit(TP, decayed by delay) − C_FA·FP − C_miss·FN, over a grid of cost ratios | Horvitz | yes, given stated costs |
| PAUC-like silence-aware score | per labelled span, silence scores 0.5, wrong message 0, right message 1 to 2 | ProactiveVideoQA | content part model-judged |
| Content quality | judge-scored correctness of the message on TPs only | ProAssist, Streaming Interventions | model-judged (validate on a human sample, PPI T218) |

Always report the GPU share (verifier looks / video time) next to each score, per-video bootstrap intervals, and the unit is
the video.

## (e) References

| # | Title | Authors | Year | Venue | URL / DOI | Mark | Repo T / PIC | Zotero |
|---|---|---|---|---|---|---|---|---|
| 1 | If Not Now, When?: The Effects of Interruption at Different Moments Within Task Execution | P. D. Adamczyk, B. P. Bailey | 2004 | CHI | https://doi.org/10.1145/985692.985727 (DOI not checked) | V | none | no |
| 2 | Effects of intelligent notification management on users and their tasks | S. T. Iqbal, B. P. Bailey | 2008 | CHI | https://doi.org/10.1145/1357054.1357070 | V (abs) | T125 | yes |
| 3 | Predicting human interruptibility with sensors | J. Fogarty, S. E. Hudson, C. G. Atkeson, D. Avrahami, J. Forlizzi, S. Kiesler, J. C. Lee, J. Yang | 2005 | ACM TOCHI 12(1) | https://doi.org/10.1145/1057237.1057243 | V | none | no |
| 4 | Principles of mixed-initiative user interfaces | E. Horvitz | 1999 | CHI | https://doi.org/10.1145/302979.303030 | V | T126 | yes |
| 5 | Just-in-time adaptive interventions (JITAIs) in mobile health: key components and design principles for ongoing health behavior support | I. Nahum-Shani, S. N. Smith, B. J. Spring, L. M. Collins, K. Witkiewitz, A. Tewari, S. A. Murphy | 2018 | Ann. Behav. Med. 52(6) | https://doi.org/10.1007/s12160-016-9830-8 | U | T127 | yes |
| 6 | Attelia: Reducing user's cognitive load due to interruptive notifications on smart phones | T. Okoshi, J. Ramos, H. Nozaki, J. Nakazawa, A. K. Dey, H. Tokuda | 2015 | PerCom | https://julian-ramos.github.io/papers/Okoshi2015.pdf | U | none | no |
| 7 | ProMemAssist: Exploring Timely Proactive Assistance Through Working Memory Modeling in Multi-Modal Wearable Devices | K. Pu, T. Zhang, N. Sendhilnathan, S. Freitag, R. Sodhi, T. Jonker | 2025 | UIST | https://arxiv.org/abs/2507.21378 | V | T134 | yes |
| 8 | Cry Wolf: The Psychology of False Alarms | S. Breznitz | 1984 | Lawrence Erlbaum (book) | ISBN not checked | U | none | no |
| 9 | Human probability matching behaviour in response to alarms of varying reliability | J. P. Bliss, R. D. Gilson, J. E. Deaton | 1995 | Ergonomics 38(11) | https://doi.org/10.1080/00140139508925269 | V (abs) | T130 | yes |
| 10 | Alarm mistrust in automobiles: how collision alarm reliability affects driving | J. P. Bliss, S. A. Acton | 2003 | Applied Ergonomics 34(6) | https://doi.org/10.1016/j.apergo.2003.07.003 | U | T131 | yes |
| 11 | On the independence of compliance and reliance: Are automation false alarms worse than misses? | S. R. Dixon, C. D. Wickens, J. S. McCarley | 2007 | Human Factors 49(4) | https://doi.org/10.1518/001872007X215656 (DOI not checked) | U | T128 | yes |
| 12 | The benefits of imperfect diagnostic automation: a synthesis of the literature | C. D. Wickens, S. R. Dixon | 2007 | Theor. Issues Ergon. Sci. 8(3) | https://doi.org/10.1080/14639220500370105 (DOI not checked) | V (abs) | T129 | no |
| 13 | Systematic review of physiologic monitor alarm characteristics and pragmatic interventions to reduce alarm frequency | C. W. Paine, V. V. Goel, E. Ely, C. D. Stave, S. Stemler, M. Zander, C. P. Bonafide | 2016 | J. Hosp. Med. 11(2) | https://doi.org/10.1002/jhm.2520 | V (abs) | T132 | yes |
| 14 | Improving alarm performance in the medical intensive care unit using delays and clinical context | M. Görges, B. A. Markewitz, D. R. Westenskow | 2009 | Anesth. Analg. 108(5) | https://psnet.ahrq.gov/issue/improving-alarm-performance-medical-intensive-care-unit-using-delays-and-clinical-context | U | none | no |
| 15 | Effects of workload, work complexity, and repeated alerts on alert fatigue in a clinical decision support system | J. S. Ancker et al. | 2017 | BMC Med. Inform. Decis. Mak. 17:36 | https://doi.org/10.1186/s12911-017-0430-8 | V (abs) | none | no |
| 16 | Overriding of drug safety alerts in computerized physician order entry | H. van der Sijs, J. Aarts, A. Vulto, M. Berg | 2006 | JAMIA 13(2) | https://pmc.ncbi.nlm.nih.gov/articles/PMC1447540 | V (abs) | none | no |
| 17 | IEC 60601-1-8: Medical electrical equipment, alarm systems | IEC | 2006, ed. 2.2 2020 | standard | https://webstore.iec.ch (not read) | U | none | no |
| 18 | Selective classification for deep neural networks | Y. Geifman, R. El-Yaniv | 2017 | NeurIPS | https://arxiv.org/abs/1705.08500 | V (abs) | none | no |
| 19 | Conformal Risk Control | A. N. Angelopoulos, S. Bates, A. Fisch, L. Lei, T. Schuster | 2024 | ICLR | https://arxiv.org/abs/2208.02814 | V | T137 | yes |
| 20 | Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control | A. N. Angelopoulos, S. Bates, E. J. Candès, M. I. Jordan, L. Lei | 2021 | arXiv (Ann. Appl. Stat. version not checked) | https://arxiv.org/abs/2110.01052 | V | T138 | yes |
| 21 | Adaptive Conformal Inference Under Distribution Shift | I. Gibbs, E. Candès | 2021 | NeurIPS | https://arxiv.org/abs/2106.00170 | U | T139 | yes |
| 22 | Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners (KnowNo) | A. Z. Ren et al. | 2023 | CoRL | https://arxiv.org/abs/2307.01928 | U | T140 | not found |
| 23 | Reliable Visual Question Answering: Abstain Rather Than Answer Incorrectly | S. Whitehead, S. Petryk, V. Shakib, J. Gonzalez, T. Darrell, A. Rohrbach, M. Rohrbach | 2022 | ECCV | https://arxiv.org/abs/2204.13631 | U | T141 | yes |
| 24 | Look Again Before You Abstain: Budgeted Conformal Evidence Acquisition for Reliable Vision-Language Model | Xu et al. | 2026 | arXiv | https://arxiv.org/abs/2606.16667 | U | T142 | yes |
| 25 | Efficacy of Contextually Tailored Suggestions for Physical Activity: A Micro-randomized Optimization Trial of HeartSteps | P. Klasnja et al. | 2019 | Ann. Behav. Med. 53(6) | https://pmc.ncbi.nlm.nih.gov/articles/PMC6401341 | U | none | no |
| 26 | Personalized HeartSteps: A Reinforcement Learning Algorithm for Optimizing Physical Activity | P. Liao, K. Greenewald, P. Klasnja, S. Murphy | 2020 | IMWUT 4(1) | https://arxiv.org/abs/1909.03539 | V | none | no |
| 27 | Offline Reinforcement Learning for Mobile Notifications | Y. Yuan, A. Muralidharan, P. Nandy, M. Cheng, P. Prabhakar | 2022 | arXiv | https://arxiv.org/abs/2202.03867 | V (abs) | none | no |
| 28 | Intelligent Notification Systems: A Survey of the State of the Art and Research Challenges | A. Mehrotra, M. Musolesi | 2017 | arXiv | https://arxiv.org/abs/1711.10171 | U | none | no |
| 29 | Proactive Agent: Shifting LLM Agents from Reactive Responses to Active Assistance | Y. Lu et al. | 2024 | arXiv (ICLR 2025 not checked) | https://arxiv.org/abs/2410.12361 | U | T121 | yes |
| 30 | PrISM-Observer: Intervention Agent to Help Users Perform Everyday Procedures Sensed using a Smartwatch | R. Arakawa, H. Yakura, M. Goel | 2024 | UIST | https://arxiv.org/abs/2407.16785 | V | T100 / T123 | yes |
| 31 | PrISM-Tracker: A Framework for Multimodal Procedure Tracking Using Wearable Sensors and State Transition Information with User-Driven Handling of Errors and Uncertainty | R. Arakawa et al. | 2022 | IMWUT 6(4) | https://doi.org/10.1145/3569504 | U | T124 | yes |
| 32 | YETI (YET to Intervene) Proactive Interventions by Multimodal AI Agents in Augmented Reality Tasks | S. Bandyopadhyay, V. Bahirwani, L. Aggarwal, B. Guda, L. Li, A. Colaco | 2025 | arXiv | https://arxiv.org/abs/2501.09355 | V | [8] | yes |
| 33 | Sensible Agent: A Framework for Unobtrusive Interaction with Proactive AR Agents | G. Lee, M. Xia, N. Numan, X. Qian, D. Li, Y. Chen, A. Kulshrestha, I. Chatterjee, Y. Zhang, D. Manocha, D. Kim, R. Du | 2025 | UIST | https://arxiv.org/abs/2509.09255 | V | [9] | yes |
| 34 | Satori: Towards Proactive AR Assistant with Belief-Desire-Intention User Modeling | C. Li et al. | 2025 | CHI | https://arxiv.org/abs/2410.16668, doi 10.1145/3706598.3714188 | V (partial) | none | yes |
| 35 | Pro²Assist: Continuous Step-aware Proactive Assistance with Multi-modal Egocentric Perception for Long-horizon Procedural Tasks | L. Xu, B. Yang, S. Jiang, K. Liu, K. Hou, Y. Fan, H. Chen, Z. Yan, X. Jiang | 2026 | IMWUT (to appear) | https://arxiv.org/abs/2605.04227 | V (abs) | T122 | yes |
| 36 | Vinci2: Providing Proactive Assistance in Continuous Egocentric Videos | S. Gong, T. Yan, C. Kang, B. Zheng, X. Ruan, H. Lu, K. Zhang, Y. Sato, Y. Huang | 2026 | ECCV | https://arxiv.org/abs/2607.11523 | V (abs) | T15 | yes |
| 37 | HoloAssist: an Egocentric Human Interaction Dataset for Interactive AI Assistants in the Real World | X. Wang et al. | 2023 | ICCV | https://arxiv.org/abs/2309.17024 | U | T106 / T120 | yes |
| 38 | Can Multi-Modal LLMs Provide Live Step-by-Step Task Guidance? | A. Bhattacharyya, B. Xu, S. Haresh, R. Pourreza, L. Liu, S. Panchal, P. Madan, L. Sigal, R. Memisevic | 2025 | NeurIPS | https://arxiv.org/abs/2511.21998 | V | T163 / T233 | yes |
| 39 | Streaming Interventions: Can Video Large Language Models Correct Mistakes as They Occur? | A. Bhattacharyya, S. Mahajan, S. Haresh, R. Yasarla, R. Pourreza, L. Liu, R. Garrepalli, R. Memisevic | 2026 | arXiv | https://arxiv.org/abs/2606.09547 | V | T55 | yes |
| 40 | PROVIA: Procedure State Tracking for Online Mistake Detection in Egocentric Videos | Wen et al. | 2026 | arXiv | https://arxiv.org/abs/2609.20638 | U | T164 | yes |
| 41 | PREGO: online mistake detection in PRocedural EGOcentric videos | A. Flaborea et al. | 2024 | CVPR | https://arxiv.org/abs/2404.01933 | U | T88 / T230 | yes |
| 42 | Proactive Assistant Dialogue Generation from Streaming Egocentric Videos (ProAssist) | Y. Zhang, X. L. Dong, Z. Lin, A. Madotto, A. Kumar, B. Damavandi, J. Chai, S. Moon | 2025 | EMNLP | https://arxiv.org/abs/2506.05904, doi 10.18653/v1/2025.emnlp-main.605 | V | [26] | yes |
| 43 | VideoLLM-online: Online Video Large Language Model for Streaming Video | J. Chen et al. | 2024 | CVPR | https://arxiv.org/abs/2406.11816 | V | T12 / T74 | yes |
| 44 | VideoLLM Knows When to Speak: Enhancing Time-Sensitive Video Comprehension with Video-Text Duet Interaction Format (MMDuet) | Y. Wang, X. Meng, Y. Wang, J. Liang, J. Wei, H. Zhang, D. Zhao | 2024 | arXiv | https://arxiv.org/abs/2411.17991 | V | T116 | yes |
| 45 | Dispider: Enabling Video LLMs with Active Real-Time Interaction via Disentangled Perception, Decision, and Reaction | R. Qian, S. Ding, X. Dong, P. Zhang, Y. Zang, Y. Cao, D. Lin, J. Wang | 2025 | arXiv (CVPR 2025 not checked) | https://arxiv.org/abs/2501.03218 | V | none | no |
| 46 | StreamBridge: Turning Your Offline Video Large Language Model into a Proactive Streaming Assistant | H. Wang, B. Feng, Z. Lai, M. Xu, S. Li, W. Ge, A. Dehghan, M. Cao, P. Huang | 2025 | NeurIPS | https://arxiv.org/abs/2505.05467 | V | T160 | yes |
| 47 | Em-Garde: A Propose-Match Framework for Proactive Streaming Video Understanding | Y. Zheng et al. | 2026 | arXiv | https://arxiv.org/abs/2603.19054 | V | [25] | yes |
| 48 | StreamMind: Unlocking Full Frame Rate Streaming Video Dialogue through Event-Gated Cognition | X. Ding et al. | 2025 | ICCV | https://arxiv.org/abs/2503.06220 | U | T11 | yes |
| 49 | LION-FS: Fast & Slow Video-Language Thinker as Online Video Assistant | W. Li et al. | 2025 | CVPR | https://arxiv.org/abs/2503.03663 | U | T117 | yes |
| 50 | ProactiveVideoQA: A Comprehensive Benchmark Evaluating Proactive Interactions in Video Large Language Models | Y. Wang, X. Meng, Y. Wang, H. Zhang, D. Zhao | 2025 | arXiv | https://arxiv.org/abs/2507.09313 | V | T118 | yes |
| 51 | EgoLife: Towards Egocentric Life Assistant | J. Yang et al. (22 authors) | 2025 | CVPR | https://arxiv.org/abs/2503.03803 | V (abs) | none | no |
| 52 | StreamingBench: Assessing the Gap for MLLMs to Achieve Streaming Video Understanding | J. Lin et al. | 2024 | arXiv | https://arxiv.org/abs/2411.03628 | U | T231 | yes |
| 53 | OVO-Bench: How Far is Your Video-LLMs from Real-World Online Video Understanding? | J. Niu et al. | 2025 | CVPR | https://arxiv.org/abs/2501.05510 | U | T119 | yes |
| 54 | EgoPro-Bench: Benchmarking Personalized Proactive Interaction in Egocentric Video Streams | D. Ran et al. | 2026 | arXiv | https://arxiv.org/abs/2605.07299 | U | T26 | yes |
| 55 | Evaluating Real-time Anomaly Detection Algorithms: the Numenta Anomaly Benchmark | A. Lavin, S. Ahmad | 2015 | IEEE ICMLA | https://arxiv.org/abs/1510.03336 | V | T153 | yes |
| 56 | Max-Margin Early Event Detectors | M. Hoai, F. De la Torre | 2014 | IJCV (CVPR 2012) | https://doi.org/10.1007/s11263-013-0683-3 (DOI not checked) | U | cited in Notes/24, no T | no |
| 57 | Precision and Recall for Time Series | N. Tatbul et al. | 2018 | NeurIPS | https://arxiv.org/abs/1803.03639 | U | T154 | not found |
| 58 | Sequential Tests of Statistical Hypotheses (SPRT) / Continuous Inspection Schemes (CUSUM) | A. Wald / E. S. Page | 1945 / 1954 | Ann. Math. Stat. / Biometrika | classic | U | T135 / T136 | not found |

Notes on the reference list:
- Zotero status was read from a copy of `zotero.sqlite` (621 items, 353 titled, excluding trash). "not found" = no title match.
- Items already in Zotero but not in the repo bibliography: Satori (#34). Items in neither: #1, #3, #6, #8, #14 to #18, #25 to
  #28, #45, #51, #56. These are the ones to add if cited.
- Venue / DOI fields marked "not checked" were written from memory and must be verified before citing.
- Bibliography detail to fix (for the K2 session, owner of shared files): T163 says "±15 s"; the paper states a 30 s window around
  the ground-truth time, which is consistent but should name the 30 s window.
