# 24 — Evaluation protocol (proposed 2026-11-25, waiting for the author)

Copy of the author's Obsidian note `Thesis/K2 Evaluation/01 Evaluation protocol`; research behind it in `research-2026-11-25/` (evaluation methods, datasets, decision audit). Re-tests: `k2/EXPERIMENTS.md` E174–E176.

# How we test K2 and Fusion, and why

Proposed 2026-11-25 after the author asked for a formal, well-justified evaluation ([[Author decisions]]).
Sources: research notes `research_eval.md` and `research_datasets.md` (summarised here), the [[03 Decision audit]], and
the first re-tests in [[04 Re-tests]]. **[V]** = checked in the source; **[R]** = standard practice / recollection.

## The short answer

> We test **K2 as a recipe-free memory**: we score its log directly against the moments a person can see an action
> start (the *onset*), over a range of tolerances, by video, with exact paired tests. Only then do we test the reader on
> top of it, with a ceiling run on a perfect log. We test **Fusion separately**, as the gain from adding recipe knowledge
> to the *same frozen* K2 logs, with a shuffled-knowledge control. Ground truth is the onset definition (the
> "actional phase" of Moltisanti et al.), labelled by the author and a second person on a subset; we use model judges
> only where an answer cannot be closed-form, and only after checking them against the author.

## Why the old evaluation was not enough (five reasons)

1. **The ground truth dated the wrong moment.** CaptainCook4D puts "pre-conditional actions" (opening the fridge, taking
   the tomato) inside each step on purpose **[V]** (Peddi et al. 2024, §coarse-grained annotations). The author's 26
   unfiltered onsets confirm it: the annotated start is a median 9 s early, and 22 / 26 are > 3 s early. A metric
   anchored there rewards systems that move answers into the preparation. [[04 Re-tests]] E174: the three *when*
   decisions that won against the annotation (+6 to +13 points) tie against onsets.
2. **K2 was scored with recipe knowledge inside it.** The understanding questions name recipe steps, and K2 v4's best
   parts (the fine step log, *now* / *when* by rule) are classifiers trained on the recipe's own step list. That tests
   Fusion, not the memory. The author's E102 ticks show the log is right almost only when it names the annotated step.
3. **One number mixed three things.** "The reader answered correctly" = the log had the fact × the reader found it ×
   the judge scored it fairly. E174 / E175 show why it matters: the recipe-free log has an entry of the step's action
   within 5 s of 52 % of onsets (9 % at random times), the reader dates 35 % (9 / 26), and a plain matching rule on the
   same log only 23 % (6 / 26). So the moment is in the log, but among several similar entries; the old score could
   not tell the log's share from the reader's.
4. **The judge was the reader's own family.** *now* was judged by the 9B that reads, the setting where LLM judges favour
   their own outputs **[V]** (Zheng et al. 2023, MT-Bench: self-enhancement bias).
5. **The rules were at the edge of what 14 videos can detect.** Back-calculated from the repo's own intervals, the
   smallest detectable effect (80 % power) is ≈ 4–5 points overall and ≈ 10–12 points for one question type; the "+4
   points" rule found a true +4 effect only about half the time, and per-type +4 claims were badly underpowered
   **[V]** (Card et al. 2020, "With Little Power Comes Great Responsibility").

## 1. What K2 is, for testing

K2 = **what is visibly happening, and when**: actions as verb + object, the food in the hands, items and their states,
change events. **No recipe step list, no task graph, no component trained on recipe-step labels.** Anything that uses
them is Fusion (author, 2026-11-25). The recipe-free reference is **K2 v3** (`food_any` observer + `anchor_names2` +
claims + 3 s rule, gate + cap).

## 2. Ground truth

| What | Definition | Who labels | Why |
|---|---|---|---|
| **Onset** of an action / step | first instant its defining action is observably in progress (AUTHOR_REVIEW §10) = the start of the *actional phase* in Rubicon Boundaries **[V]** (Moltisanti et al., ICCV 2017: pairwise IoU rose 0.63 → 0.83 with it) | author; a second person on ≥ 30 | a real-time system can only see the action; this boundary is the one two people agree on |
| Preparation start | CaptainCook4D's start | dataset | kept, reported as "preparation start" |
| Ambiguous / not visible | camera misses it, object unclear | author flags | excluded and counted, as ODAS does **[V]** (Shou et al. 2018: ambiguous starts excluded) |
| Object / state facts | atomic yes/no or closed-list probes at sampled times ("is the egg in the pan liquid?") | author | closed-form = no judge; STEMO-style atomic facts **[V]** (Cao et al. 2026) |

**How many labels.** ±10 % on a hit rate needs ≈ 96 items; spread them over many videos (items in a video are
correlated) **[R]**. Plan: ≈ 100 onsets on the evaluation videos + a second annotator on ≥ 30 (≈ 1–2 h) for the human floor.

## 3. K2 metrics, in three layers

| Layer | What is scored | Metric | Why this one |
|---|---|---|---|
| **L1 — the log itself** | each log entry (verb, object, time observed, time written) | **event recall / precision with one-to-one matching** at τ ∈ {1, 2, 3, 5, 10} s, **headline 3 s**; median signed error; lift over random times | point-level, offset-swept, one-to-one is the online-action-start protocol **[V]** (Shou et al. 2018, ODAS); a curve shows bias that one 10 s number hides; 3 s ≈ what a proactive assistant needs (StreamingBench uses 2 s, YETI 5 s) **[V]** |
| L1 — segments | the log's segments | segmental F1@{10, 25, 50} and edit score | robust to small boundary shifts, penalises fragmentation **[V]** (Lea et al. 2017) |
| L1 — objects / states | probes at sampled times | accuracy per probe type | no judge needed |
| **L2 — reader ceiling** | the reader on a *perfect* log (gold events written in K2's format) | accuracy per question type | separates reader errors from memory errors (PREGO's oracle setting **[V]**) |
| **L3 — system** | the reader on K2's real log | accuracy per type, **only entries written before the question** (t_write ≤ q) | the formal meaning of "real-time" **[V]** (Li, Wang & Ramanan 2020, streaming perception) |

**Matching words without recipe knowledge.** The log says "cutting tomato", the gold says "chop 1/4 tomato". Map both to
generic verb / noun classes (EPIC-KITCHENS-100's 97 verb / 300 noun classes **[V]**, made by hand for kitchens, not for
any recipe), report a strict and a lenient level, and measure the matcher itself on ≈ 200 author-labelled pairs so it is
an instrument with known error, not a hidden judge. (E174 used a provisional 9-class map, fixed before scoring.)

**Questions** stay closed-form wherever possible (times in seconds, yes / no, order, a state from a list). One question
per reader call (E81–E84: batches leak answers).

## 4. Judges (only where unavoidable)

- A judge from a **different model family** than the reader; position swapped when comparing two answers.
- Checked against **≥ 100 author labels per judged type**; report % agreement **and** chance-corrected agreement
  (Cohen's κ / Scott's π) **[V]** (Thakur et al. 2024: high agreement can still give very different scores).
- Report judged accuracy **corrected with the author's labels** (prediction-powered inference) **[V]** (Angelopoulos et
  al. 2023): the judge scores everything, the human sample removes its bias and gives a valid interval.

## 5. Fusion: the gain from knowledge, on the same perception

| Variant | Perception | Recipe knowledge | Purpose |
|---|---|---|---|
| F0 | frozen K2 log | none | what perception alone gives |
| **F1** | frozen K2 log | K1 task graph / step list | **the claim: F1 − F0** |
| F1-shuffled | frozen K2 log | wrong recipe / permuted graph | control: right knowledge, not just more text |
| F-oracle / F0-oracle | gold events as a log | with / without | how much knowledge helps when perception is perfect |

Metrics: step onsets (the L1 curve); omission alerts by precision / recall, **false alarms per hour**, **lead time**
(onset − first stable correct alert) and the lead-time-vs-false-alarm curve over thresholds **[V]** (Hoai & De la Torre
2014); errors by P / R / F1 / AUC per category; egg state by macro-F1 and transition-time error (as Ego4D's PNR **[V]**).
The thesis's dual-tier argument is then testable: if F-oracle − F0-oracle is large but F1 − F0 small, knowledge helps
and perception limits it.

## 6. Statistics

- **The unit is the video.** Paired per-video differences; **exact sign-flip test** over all 2^n sign patterns (n = 14
  → 16,384, exact and free) and a t / BCa interval; wins / losses / ties. (The plain percentile bootstrap is ≈ 13 % too
  narrow at n = 14 **[R]**.)
- **Live runs are not deterministic** (which frame the observer gets depends on timing): E181 found 8 of 33 onsets hit in
  only one of two identical runs (totals 12 vs 14). Live L1 is the mean of ≥ 2 runs.
- **Compute the smallest detectable effect before a run** and set rules above it (≈ 5 points overall, ≈ 12 per type
  at 14 videos), or use continuous scores (signed seconds, P(yes)) that need fewer videos **[V]** (Miller 2024).
- **Dev = exploratory**: every rule still written before the run, and the report says how many rules were tried and met.
  **Test = confirmatory**: at most 5 frozen hypotheses, Holm-corrected, run once. "2 of 3 wordings" kept as a robustness check.

## 7. Data

See [[02 Datasets]]. Proposed: choose the K2 architecture on **HD-EPIC** (Aria glasses like the study headset; every
action timed by ≥ 3 annotators and kept only where they agree; CC BY 4.0), a 2–3-participant subset (≈ 10–15 h),
downloaded only after the author's pick. CaptainCook4D stays for errors / omissions and the egg recipes, scored with
onsets and tolerance curves. The final user test stays an egg recipe.

## 8. What the author needs to decide

1. Adopt this protocol (or change parts). 2. The dataset (HD-EPIC subset, or stay on CaptainCook4D with ≈ 100 more
onsets). 3. Who is the second annotator for ≈ 30 onsets. 4. The headline tolerance (3 s proposed; ±2 s and ±5 s also reported).

Related: [[00 Start here]] · [[03 Decision audit]] · [[04 Re-tests]] · [[K2 - Real-time memory]] · [[Fusion]] · [[Lessons learned]]
