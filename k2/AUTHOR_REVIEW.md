# Author review of K2's models

The author's own judgements of what the models write, kept next to the automatic metrics so
both are part of how a model is described. Quotes are the author's words, typos corrected.
Raw files: `results/runs/{run}/author/ranking_{run}_{video}.json` (shown on the review pages),
`results/e20/author_labels.json`. Experiments: `EXPERIMENTS.md`; findings: `Notes/17`.

How to review: `uv run python scripts/serve_review.py`, then open a run's pages at
`http://127.0.0.1:8765/results/runs/{run}/understanding/` (or `/focus/` for three models). At
most three models per page (author: "3 I would say is the max"). Since 2026-11-12 the main
form is the **blind moment review** (`results/runs/{run}/{sub}/moments.html`, `scripts/moment_pages.py`):
short clips at key and random moments across each video, models as A / B / C, because a model
can be better at the start and another in the middle (author).

---

## 1. What K2 is for (framing that sets the metrics)

| Date | Author | Consequence |
|---|---|---|
| 2026-11-11 | K2 is about understanding what is happening (what is in use, what is done, events, what happened when), not step recognition or egg doneness; those are Fusion's, via rules + K1 | Understanding questions (E08) replace step accuracy; doneness out of K2 |
| 2026-11-12 | "In the first tests it seemed our approaches to detect important moments were really good and with only 5 seconds we could catch almost anything; what happened to that?" | Gate chance level; E06 (VLM at key moments) |
| 2026-11-12 | "Why is the vision model doing it every 4 seconds instead of on these important detected moments?" | E06 arm C, E13 (event-priority schedule) |
| 2026-11-12 | "The models are better than the data actually says, because there are things the users are doing that the model detects but are not a step in the recipe, but it is still something the user is doing in the kitchen (e.g. grabbing stuff from the fridge)" | E20 note truth; A16 |
| 2026-11-12 | "If the model could anchor information it could easily remember stuff like: here is the bowl of mixed eggs we previously saw. But in itself the model does not seem that bad" | E21 anchored memory |
| 2026-11-12 | "My slow is detecting that the action or food they are seeing is now different from the previous" | Change delay metric (E22, E23) |
| 2026-11-12 | Light models are the most interesting: can they be better than heavier ones? | E23 light challengers |
| 2026-11-12 | "The objective is not finding the best model for egg recipes; it is finding the best model for awareness in real time in a kitchen environment." Also asked whether the dataset is the limit, and for published kitchen benchmarks where these models were measured | Eggs are test content, not the target; dataset requirement R2 (eggs) weighs less than dense "what is happening" labels; literature search for kitchen / real-time benchmarks |

## 2. Rankings by video

### `dev06b` 16_17 (gate + cap, all three on the Mac)

| Author rank | Model | Author's notes | Understanding (passes) | Now | Change delay (≤ 5 s) | s / call |
|---|---|---|---|---|---|---|
| 1 | Qwen3.5 4B | "Good recognition of what's happening, sometimes fails, and can be a bit slow to detect something is different, but otherwise it actually works really good" | 45 % (3) | 42 % | 3.0 s (77 %) | 1.65 |
| 2 | Qwen3.5 2B | "Fast but makes more errors" | 49 % (1) | 50 % | 2.4 s (73 %) | 0.96 |
| 3 | Gemma 4 E4B | "Slower and makes an amount of errors" | 21 % (1) | 25 % | 2.2 s (82 %) | 1.99 |

### `devall01` 22_137 (same 4 s clock for all; focused page)

| Author rank | Model | Author's notes | Understanding | Now | Change delay (≤ 5 s) | s / call |
|---|---|---|---|---|---|---|
| 1 | Gemini 3.8 Flash (API, ceiling) | "More general descriptions but it is really fast and seems right most of the time" | 52 % | 25 % | 3.9 s (67 %) | 3.45 (API) |
| 2 | Qwen3-VL 8B (API) | "Really slow but really accurate description" | 25 % | 25 % | 9.1 s (50 %) | 1.02 (API) |
| 3 | Qwen3.5 4B | "Faster than Qwen3-VL 8B, but makes way more mistakes" | 20 % | 0 % | 10.0 s (50 %) | 1.51 |

22_137 was picked as the video where the 4B trails most, so it is its worst case. 16_44 and
22_26 were then reviewed blind, clip by clip (below).

### `devall01` blind moment review (22_137, 16_44, 22_26; 2026-11-12)

18 clips of 15 s (`scripts/moment_pages.py`, seed 0): per third of each video one key moment
(gold step start) and one random moment; models as A / B / C in a new order per clip, names
hidden. Raw: `results/runs/devall01/author/moments_devall01_focus.json`; scored by
`scripts/moment_scores.py`. Cells: mean rank (1 best, ties allowed) · clips won · clips with
something false. Author: "covering the names was a great idea".

| Group | Gemini 3.8 Flash | Qwen3.5 4B | Qwen3-VL 8B |
|---|---|---|---|
| All 18 | **1.39** · 13 won · 2 false | 1.94 · 5 won · 4 false | 1.89 · 6 won · 3 false |
| Key moments (9) | 1.44 · 6 · 1 | 1.89 · 2 · 3 | 2.11 · 3 · 2 |
| Random moments (9) | 1.33 · 7 · 1 | 2.00 · 3 · 1 | 1.67 · 3 · 1 |
| Start third | 1.50 · 4 · 1 | **1.83 · 2 · 0** | 2.33 · 0 · 0 |
| Middle third | 1.33 · 4 · 0 | 1.83 · 3 · 1 | **1.33 · 4 · 0** |
| End third | 1.33 · 5 · 1 | 2.17 · 0 · 3 | 2.00 · 2 · 3 |
| 22_137 | 1.00 · 6 · 0 | 2.33 · 0 · 2 | 2.33 · 0 · 2 |
| 16_44 | 1.33 · 4 · 0 | 1.83 · 3 · 1 | 2.00 · 2 · 1 |
| 22_26 | 1.83 · 3 · 2 | 1.67 · 2 · 1 | **1.33 · 4 · 0** |

Head to head (clips where one is ranked above the other; sign test): Flash beats the 4B 11–4
(3 ties, p = 0.12) and the 8B 11–4 (p = 0.12); 4B vs 8B 5–7 (6 ties, p = 0.77), a tie.

Against the understanding score of the same videos and models (`devall01`, one pass):

| Video | Author order | Score (Flash / 4B / 8B) | Score order | Agree? |
|---|---|---|---|---|
| 22_137 | Flash > 4B = 8B | 52 / 20 / 25 % | Flash > 8B > 4B | Yes (top, and 4B ≈ 8B) |
| 16_44 | Flash > 4B > 8B | 50 / 32 / 48 % | Flash > 8B > 4B | Top yes; 4B vs 8B reversed |
| 22_26 | 8B > 4B > Flash | 40 / 47 / 31 % | 4B > Flash > 8B | **No**: author's best is the score's worst |
| All three | Flash ahead; 4B = 8B | 41 / 37 / 40 % over dev | all within noise | Yes on 4B = 8B; the author separates Flash, the score does not |

What the notes say (A / B / C resolved to models in the raw file):
- **Updating on change is what the author rewards most.** The 8B "was really accurate on the
  first moment but then didn't change the description when the person was doing something
  completely different" (22_137 0:07); Flash "was the only one that changed the states"
  (22_137 2:48); 4B and 8B "better because they say the food correctly and updated" (16_44 11:35).
  Matches the 8B's longer change delay (5.9 s vs 3.1–3.5 s) and its worst third being the start.
- **Staying put when nothing happens is also right**: "nothing happened in this clip, and none
  changed the description, which was the right answer" (22_26 5:19).
- **Specific beats generic when true**: the container named by its colour (22_137 4:05); "only B
  noticed it was actually eggs being stirred" (16_44 15:14); the 8B "the most accurate one, it just
  failed to detect the orange thing is actually tomato, the others don't even go as far as
  detecting there's something orange in the pan" (22_26 6:27).
- **Food identity errors late in the video**: 4B and 8B "confuse the cherry tomatoes with eggs"
  (22_137 9:19); the 4B's end-third errors (3 false, 0 won) are mostly food names.
- **Non-recipe actions are valued but not enough alone**: the 8B "only one that referenced the
  refrigerator but didn't talk about the most important part, which was grabbing the tomato"
  (16_44 3:02).
- **Open scope question (author unsure)**: at 22_26 4:34 one model described what the user did
  but not the food on the counter, "because it was not in the pan/pot which was the focus here,
  I don't know if that's good or bad". Feeds E17 (what K2 should keep track of).

## 3. Note truth (E20): the author's labels vs the judge

56 of Qwen3.5 4B's memory segments (`16_3`, `16_40`, `22_2`), K2's ACTION note against 3 frames.

| | Author | Gemini Flash judge, same segments |
|---|---|---|
| Correct | **61 %** | 11 % |
| Partly | 32 % | 73 % |
| Wrong | **7 %** | 16 % |

Agreement: 24 / 56 exact, 51 / 56 (91 %) on "true or partly true vs wrong". 26 of the 32
disagreements are author *correct*, judge *partly*. Non-recipe activity: author 7 of 11 correct,
1 wrong.

## 4. Where the author's view and the measurements differ

| Point | Author | Measurement | Reading |
|---|---|---|---|
| Is the 4B any good? | Yes: "actually works really good"; 93 % of notes true or partly true | 42 % understanding; strict judge 17 % fully correct | **Largest gap.** The questions grade recipe steps and the reader's matching; the judge grades completeness over a 17 s span. The author grades whether what is written is true. K2's job is closer to the author's standard; the metrics measure a narrower thing (A16) |
| 4B vs 2B (16_17) | 4B better, 2B makes more errors | 2B 49 % vs 4B 45 %: equal within noise (one 2B pass) | The step questions do not penalise wrong or vague notes much: a wrong note costs only if a question lands on it. Note truth per model (E20 for the 2B) would test the author's "more errors" |
| Speed: 2B fast | Fast | Change delay 2.4 s vs 3.0 s | **Agree** |
| Speed: Gemma E4B slower | Slower | Change delay 2.2 s on 16_17 (fastest); over all dev 3.7 s on the 4 s clock (slowest of the three) but 3.2 s under the gate (same as the others) | **Differ** on this run; the author may weigh long late segments more than the median does, or judge by notes that stay wrong after a change |
| Speed: Flash fast, 8B slow (22_137) | Flash really fast; 8B really slow; 4B faster than 8B | Flash 3.9 s; 8B 9.1 s; 4B 10.0 s on 22_137; over all dev 4B 3.1 s, Flash 3.5 s, 8B 5.9 s | Agree on Flash; on this video the 4B and 8B are equally late, over all videos the author's order holds |
| 8B accuracy | "Really accurate description" | 25 % vs 4B 20 % on 22_137; 40 % vs 37 % over dev (clock) | Same direction, small in the score; side by side the 8B is more specific ("green measuring spoon" vs "a small object") |
| Flash | "More general but right most of the time" | 52 %, but `now` only 25 % | The reader gets more out of Flash's memory than its single notes suggest |
| Blind moments (18 clips) | Flash first (wins 11–4 against each; p = 0.12, not yet significant); 4B = 8B | Over dev 41 / 37 / 40 %, all within noise; per video the score and the author disagree on 22_26 | **Agree** on 4B = 8B; the author sees a Flash lead the score misses; per-video scores (≈ 30 questions) are too noisy to rank by |
| Why the 8B looks slow (E24) | "Didn't change the description" | Its raw notes change every call; the memory rule (merge < 6 s, compare with the first note) holds back more of its changes because its wording is uniform. Lift over chance +12 (worst) → +24 (best) with merge < 3 s; understanding 40 → 44 % | **Explained**: the author saw a real effect, caused by K2's memory rule more than the model |
| Where in the video | 4B best at the start, weakest at the end (food names); 8B weakest at the start (slow to update), best in the middle | Change delay 8B 5.9 s vs 4B 3.1 s | **Agree** on the 8B being slow to update |
| Ranking order overall | 4B > 2B > Gemma; Flash > 8B > 4B | Same order except 4B vs 2B | **Agree at the ends** (Gemma last, Flash first) |

Summary: the author and the metrics agree on *ordering* at the extremes and on *speed*, and
disagree on *how good* the notes are. The automatic numbers under-rate the observer because they
measure answers to recipe-step questions (and a strict span-level judge), not whether what K2 says
is true. Planned fixes: E20 judge re-prompted to the author's standard (is what the note says
true?), note truth reported per model, change delay reported with every run.

## 5. Model profiles (author + metrics)

| Model | Author | Metrics | Status |
|---|---|---|---|
| **Qwen3.5 4B MLX 4-bit** | Works really well; sometimes fails; a bit slow on changes; more mistakes and vaguer than the 8B; blind: ties the 8B (1.94 vs 1.89), good at the start, food-name errors late | 42 % (3 passes, gate); change delay 3.1 s; 1.6 s / call on the Mac; notes 93 % true or partly (author) | **Current K2 observer** |
| Qwen3.5 2B MLX 4-bit | Fast, more errors | 38 % (gate, dev); delay 2.8 s; 1.0 s / call | Light fallback |
| Gemma 4 E4B MLX 4-bit | Slower, a fair number of errors | 21 % (gate, dev), 27 % (clock); delay 3.2–3.7 s; 2.0 s / call | Dropped |
| Qwen3-VL 8B (API; MLX in E22) | Slow on changes, really accurate; blind: ties the 4B, slow to update at the start, most specific | 40 % (clock); delay 5.9 s | Candidate: E22 (local, gate) |
| Gemini 3.8 Flash (API) | General, fast, right most of the time; blind: best (1.39, won 13 / 18) | 41 % (clock); delay 3.5 s | Ceiling only (API, never the author's recordings) |

## 6. Memory rule, old vs new (blind, 2026-11-13; `data/author/moments_dev24cmp_rules.json`)

18 clips (3 videos × key / random × start / middle / end), A / B hidden; old rule = merge entries
< 6 s, new = < 3 s, same 4B notes (`devall01`).

| | New rule (3 s) | Old rule (6 s) |
|---|---|---|
| Mean rank (1 = best) | **1.17** | 1.56 |
| Clips won (ties count for both) | **15 / 18** | 8 / 18 |
| Clips with a false note | 3 | 0 |
| Random moments | 9 / 9 won | 4 / 9 |
| Key moments | 6 / 9 won, 3 false | 4 / 9 |

Author's words: "a lot more detail … which can be useful", "A was never wrong and it ended up
understanding what the person was peeling", "noticing when the user started using the tablet",
"B notices the food sooner". The cost, all at key moments: "B had an additional action but it was
wrong", "A describes the herb as chopped which is not true yet", "said that the user was holding a
knife and cutting board but only looked at it". Six clips "exactly the same". Also seen: both rules
fuse two things into one false object ("holding something black, which was a measuring cup, and
… a frying pan … into a false small frying pan").
**Vs metrics:** agrees with E24 (gate 42 → 45 %, clock 37 → 48 %, change delay better on every
count). The new rule shows one-call notes the old one hid, so it shows one-call *errors* too:
3 false clips. **Decision: 3 s adopted** (`config/k2_memory.yaml`).

## 7. Anchoring audit (E21 arm B, 2026-11-13; `data/author/anchor_dev21n.json`)

47 things on 22_137, 16_44, 22_26; for each later sighting: same physical thing or not.

| | Result |
|---|---|
| Later sightings that are the same thing | **78 / 89 (88 %)**; 11 different, 0 "can't tell" |
| Things always linked right | 39 / 47 |
| Things with a wrong link | 8: containers (white; small blue), drawers (×3), a bottle, a plastic bag, a plate |
| Duplicates (one object, two ids) | 4: pan-1 / pan-2, spoon-1 / spoon-2, laptop-1 / laptop-3, garlic bulb / food item |

**Reading.** Every wrong link is a look-alike *storage* thing (drawer, container, bottle, bag,
plate); food, pans, cutting boards, bowls, spoons, the laptop were never linked wrongly. Three of
the four duplicates come back after 6–17 min unseen, past the 3 min retirement. **Vs literature:**
small VLMs judging "same object?" directly reach 54–71 % (Notes/17 D12); with code owning identity
and the VLM only naming and pointing, 88 %. **Next:** E21c (`dev21c`): retired things can be
revived (not storage), storage things link only with a shared colour / material or within 10 s.

## 8. Direction for the weekend (2026-11-14, author's words summarised)

- **Scoring locally.** Do the understanding score locally; also show that the local scorer is
  *right*, not only that it agrees with DeepSeek.
- **Questions.** Add questions on object identity and "what is happening now", which the 618 barely test.
- **Known item set.** In use, the user has a defined set of utensils and ingredients, so new
  objects outside it cannot appear. K2 alone does not have that list: test **both** (with a list,
  without), and with a list that keeps **growing** (precision may fall as it grows). Research how
  to fix that.
- **Precision over completeness.** "Partly right" is not a total problem. Descriptions need not
  be perfect, but they must be **true**. The objective is F1: find out whether recall or
  precision is the bigger problem, and research ways to filter out **false positives**. Idea:
  anchoring can correct a partly wrong statement (the model knows it is definitely this thing,
  so the description should be x, not y), while a thing seen again keeps its id but gets a new
  state / task / food description.
- **Deployment.** Not yet: run every experiment first, draw the conclusions, then answer how it
  *could* be deployed in theory (not claim it runs).
- **Re-identification.** Research a real-time re-ID for objects, by analogy with person re-ID
  (PersonViT lighter than TransReID): normally one keeps an array of embeddings per object and
  clusters in post-processing, but here it has to run online.
- **Kept from the plan:** better notes (prompt fixes, second-look confirmation, a local judge
  checked against the 56 labels) and identity questions from the audit.

## 9. Direction for the week (2026-11-17, author's words summarised)

- **Free rein.** "Free liberty to test all your theories and make breakthroughs of stuff that has never
  been tested"; paper / web research allowed; work through the week. K2 is reopened (E39+, FU9+).
- **Mac only.** All experiments on the Mac, designed as if there were no stronger hardware; a streaming
  variant still has to be tried on the Mac ("can't you still do it on mac?").
- **K1-lite.** K1 is not prepared for the dataset's recipes (more steps, more utensils): test whether a
  simpler K1 — the recipe's step list and its ingredients / utensils — already improves on K2 alone (FU10).
- **Objectivity.** "Is the evaluation completely objective?" Answer (2026-11-17): code-scored measures
  against CaptainCook4D's annotations are objective but rest on that annotation and on dev-only
  pre-registered parameters; the local judge and reader are model-scored (validated, screen only);
  the hypotheses and tests are mine. So the claimed improvements get a **blind video check by the
  author** (pages below).

### Pending author checks (blind; sources hidden; ≤ 3 options)

| Page | Claim it checks | Labels file to send |
|---|---|---|
| `results/fusion/fu9_review.html` (41 clips) | FU9: the soft-evidence tracker names the current step better than the word tracker (also checks the dataset's own annotation) | `fu9_review.json` |
| `results/fusion/e44c_review.html` (41 clips) | E44c (2), the author's RAG idea: K1 steps indexed offline as example frames (+ "nothing of the recipe" frames) in Qwen3-VL-Embedding-2B space names the current step better than the word tracker (also checks the annotation) | `e44c_review.json` |
| `results/fusion/e56_review.html` (32 clips) | E56: the late-fused tracker (three encoders' heads, `other` bias matched to the reference's false-step rate) names the current step better than FU9's SigLIP 2 tracker (also checks the annotation) | `e56_review.json` |
| `results/fusion/e56b_review.html` (35 clips) | E56b: the same, for the live (online) trackers | `e56b_review.json` |
| `results/understanding/e70_review.html` (38 clips) | E70: with the robust tracker's step log written into K2's sparse memory, the reader says better what is happening (`now`, scored by the local judge) than with the sparse memory alone (also checks the annotation) | `e70_review.json` |
| `results/understanding/e77_review.html` (42 clips) | E77: K2's own notes beside the step log make the reader say better what is happening (`now`, scored by the local judge) than the step log alone (also checks the annotation) | `e77_review.json` |
| `results/understanding/e79_review.html` (42 clips) | E79: which reader says better what is happening (`now`), the 9B or the observer's 4B, on the same memory? The 9B judge says the 9B (48 vs 32 %), the 4B judging itself says the 4B (50 %); your ticks decide (also checks the annotation) | `e79_review.json` |
| `results/understanding/e88_review.html` (24 clips) | E88: when does a step start? The reader told never to say "unknown" dates steps within 10 s 27.9 % of the time vs 15.3 % (objective, against the annotation); your ticks check the guessed times and the annotation itself | `e88_review.json` |
| `results/understanding/e100_review.html` (35 clips) | E100: when does a step start? Dating from a step log of the recipe's own sub-steps gets within 10 s 32.4 % of the time vs the reader's 21.6 % (objective, against the annotation); your ticks check the start times and the annotation by eye | – |
| `results/understanding/e100b_review.html` (37 clips) | E100b: as E100, with the sub-step log from three fused encoders: within 10 s 37.8 % vs the reader's 21.6 % (objective) | – |
| `results/understanding/e100s_review.html` (37 clips) | E100 stage B: the 9B reading K2's memory with the fine step log vs the 7-phase one: when does the step start? Within 10 s 34.2 % vs 21.6 % (objective) | – |
| `results/understanding/e100c_review.html` (33 clips) | E100c: the 9B reading the live prototype's memory with the fine step log vs without: when does the step start? Within 10 s 25.2 % vs 15.3 % (objective) | – |
| `results/understanding/e102_review.html` (42 clips) | E102: what is the person doing at this time? The fine step log's sub-step vs the reader's answer vs the annotation; 62.4 % vs 31.4 % (judged by the 9B). The rule's wording matches the annotations', so its option may be recognisable | – |
| `results/understanding/e107_review.html` (26 pairs) | E107: over an error question's annotated window, which description does the clip show: this video's annotated error or another video's error of the same kind? The 4B VLM scored 67.0 % balanced; its answers are in `e107_review_clips.json`, not on the page | – |
| `results/understanding/e108_review.html` (21 pairs) | E108: the same question over where the live fine step log put the step (not the annotated window). The 4B VLM scored 57.4 % balanced (with the reader's answers where the log lacks the step); its answers are in `e108_review_clips.json` | – |
| `results/understanding/e125_review.html` (34 clips) | E125: when does the step start? The live fine log's first segment vs that start moved back by the 4B's onset look vs the annotation; within 10 s 34.2 % vs 27.9 % (objective) | – |
| `results/understanding/e133_review.html` (7 clips) | E133: when does the step start, for steps the live log never shows? The reader's guess vs the 4B's scan of the video vs the annotation; within 10 s 5 / 33 vs 1 / 33 (objective) | – |
| `results/understanding/e154_review.html` (4 clips) | E154: when does the step start, for steps the live log never shows? The reader's guess vs the 4B's look at the 5 retrieved windows vs the annotation; within 10 s 5 / 33 vs 1 / 33 (objective) | – |
| `results/understanding/e158_review.html` (16 clips) | E158: is a step the live log missed really happening where the 4B's look on a retrieved window dated it? (*order* 87.5 vs 79.5 %, objective) | – |
| `results/understanding/e162_review.html` (12 clips) | E162b: is each step happening at the start of its longest segment in the live log? (*order* 93.8 vs 87.5 %, objective) | – |
| `results/understanding/e164_review.html` (18 clips) | E164: is a recipe step the live log missed happening in the window the 4B's look said yes to? (presence 95.7 vs 87.1 %; yes-for-all gives 94.3 %, objective) | – |
| `results/understanding/e182_review.html` (28 clips) | E182: at moments where the 2B's and the 4B's memories differ, which entry describes the clip? (2B met the rule: 44.8 vs 45.0 % understanding, model-judged; 1.30 vs 2.54 s per look, objective) | – |
| `results/fusion/fu16_review.html` (12 clips) | FU16: where the P(yes) look keeps an omission alert that FU13's text look dropped, was the step already done in the clip the look said yes to? (true alerts kept 81 vs 66 %, objective against early annotated starts) | – |

Open at `http://127.0.0.1:8765/results/fusion/<page>` (E70, E77, E79, E88: `results/understanding/<page>`) while `scripts/serve_review.py` runs.

## 10. What counts as a step's start (onset), 2026-11-24

CaptainCook4D's annotation starts a step when the preparation for it starts. The author's reviews of the
*when* pages (E125) showed that this is not the start the author sees, so the definition below is what
every *when* label, check and metric in this work uses from now on (glossary: *step onset*).

> **Step onset.** A step begins at the first instant at which the defining action of that step is
> observably in progress and can be identified by a human observer from the visible evidence alone,
> without inference about the actor's intent. Preparation (retrieving ingredients or utensils, opening
> containers, measuring or filling a utensil) is not part of the step it precedes, and neither is the
> point at which the upcoming step becomes predictable from context.

Three moments are kept apart (example `16_3/when/1`, the milk): **preparation** 13:56 (opens the fridge)
→ **guessable** 14:09 (a bowl of milk and a tablespoon: "I could try to guess he's doing this") →
**onset** 14:21 (the milk goes in). Only the onset is ground truth. The guessable moment depends on the
observer (the same bowl and spoon could be tea or pancakes), so it is not a boundary.

**Why this and not the others.** The aim is to know the exact moment something happened, in real time.
A real-time detector can only see what is visibly happening, so the label must be an observable event two
annotators can point at; a boundary at the preparation or at the guessable moment cannot be checked.

**Anticipation is measured, not labelled.** If a model recognises the step before the onset, that is
better (predicting, not reacting). It is scored as *lead time* = onset − the first correct, stable detection,
reported with the rate of early false alarms (a detection at 14:09 that flips to another action at 14:15
does not count as a lead). Retrospective start times (the E125 files) cannot give a lead time; that needs
the time a **live** run first detected the step.

**Edge rules, from the author's notes.**
- *Interrupted start* (`22_37/when/2`, `16_44/when/7`, `22_2/when/1`): the notes said the sustained action
  (02:20, 15:26), but the times marked on the onset page are the first genuine attempt (02:18.7, 15:08.8, and
  03:05 for the crack). **The onset is the first genuine attempt, even if interrupted and resumed** (confirmed by
  the author 2026-11-27: "first real attempt").
- *Several items* (`22_30/when/3`, `22_41/when/2`): the first item going in is the onset; the later ones are the same step.
- *Overlapping steps* (`16_10/when/7`): the earlier of the two actions starts at its own onset (mixing 17:44; pouring ends 17:53).
- *Ambiguous objects* (`22_21/when/0`): onset waits until the action can be identified (tomato at 00:14, not 00:11).
- *Measuring* (`22_31/when/3`, `22_37/when/0`): filling or levelling the spoon is preparation; the step starts when the amount is added or heated.
- *Action not in the clip* (`22_30/when/1`, `22_137/when/2`, `22_21/when/4`): no onset; reported apart from timing errors.

### E125 author check (34 clips, 14 videos; `e125_review.json`, 2026-11-24)

The page showed three start times per step: the live log's first segment (K2 v4), that start moved back by
E125's onset look, and the dataset's annotation; ticks asked for options "within about 10 s".

- **Ticks:** K2 v4's first segment 9, E125 6, annotation 4; none of the options 16 (of which 3 are
  steps not shown in the clip, and 1 has no usable time). Notes carry the author's own onset in 18 clips.
- **Against the author's onset (n = 18, medians; error = option − author, s):**

| Option | Median \|error\| | Median signed | Within 3 s | Within 10 s | Early > 3 s / late > 3 s |
|---|---|---|---|---|---|
| K2 v4 first segment | 6.0 | +1.0 | 7 / 18 | 11 / 18 | 5 / 6 |
| E125 onset look | 9.5 | −5.0 | 5 / 18 | 10 / 18 | 10 / 3 |
| Dataset annotation | 8.0 | −8.0 | 6 / 18 | 10 / 18 | 12 / 0 |

  (Reading 16_44, 22_21 and 22_37/2 as the sustained action: K2 median 5.0 / +0.0, E125 9.0 / −6.0,
  annotation 10.0 / −10.0.)
- **Reading.** The annotation is early in 12 of 18 and late in none, consistent with it dating the start
  of the preparation. E125 moves the start earlier (median −6 s from K2), into the preparation: it
  overshoots where the log's segment was already right (`16_3/when/1`, `22_13/when/2`, `22_41/when/5`:
  9–12 s early). K2 v4's first segment is the best centred (median +1 s) but late up to 32 s when the
  step is entered late (`22_41/when/2`, `16_44/when/7`).
- **What it means for E125's objective result.** E125 beats the first segment by +6.3 points within 10 s
  against the annotation, and a fixed 4 s shift gets +5.4. Both move the start toward an annotation the
  author finds early, so the gain may come from the annotation, not from a better start. The result is
  kept, but it should be read as "closer to the annotation" until the same comparison is made against
  onsets dated by the definition above.
- **All 30 clips with an onset** (the 34 minus 3 where the step is not in the clip and `16_3/when/0`; the
  author's time where a note gives one, else the ticked option counts as right, within about 2 s): within
  3 s of the author's onset K2 v4's first segment 12 / 30 (40 %), E125 9 / 30 (30 %), the annotation 9 / 30
  (30 %); at least one of the three is right in 24 / 30. The author's notes are taken as the correct
  moment (author: "in my notes is the correct moment most of the times").
- **Limits.** Small (30 clips, 18 with a written time); the early / late direction above is only known for
  those 18, which are mostly clips where no option was right, so use the signs, not the sizes. Clips are
  only the questions where E125 moved the start and the options lie within 60 s of each other (up to 3 per video).
- **Open for the author.** (1) The tolerance: ticks were tighter than the page's 10 s (the six ticked
  options were all within 2 s of the author's time), yet 6 clips were marked *none* with an option within
  2 s (`22_2/when/1`, `22_37/when/6`, `16_44/when/7`, `22_21/when/0`, `22_30/when/3`, `22_41/when/2`);
  fix a tolerance (±2 s, ±5 s) and recheck them. (2) `16_3/when/0`: the note gives the action at 00:57
  but the clip ends at 00:46; which time is meant?

### Onset annotation (44 clips; `data/author/onset_annotation.json`, 2026-11-24)

The author marked the onset by the definition above with no system times shown (`scripts/onset_annotation_page.py`):
Part A, 18 clips from the E125 review that needed a time; Part B, an unfiltered sample of 26 dev *when* questions
(up to 2 per video, seed 0, 90 s windows with a jittered start). None marked absent; 2 excluded by the author's notes
(`22_30/when/5`, `22_30/when/7`: "the camera does not catch it"). `16_3/when/0` is settled at 00:57.6 (open item 2).
`22_41/when/3` keeps its time with the note that the action was "more like just shaking the bowl a bit with the hand".
Scored by `scripts/onset_author_check.py` → `results/understanding/onset_author_check.md` (objective against one
annotator; Part A was seen before, so Part B is the clean test).

| Part B (unfiltered, 26 clips) | median \|error\| s | median signed s | within 3 s | within 10 s | early > 3 s / late > 3 s |
|---|---|---|---|---|---|---|
| K2 v4 (log's first segment, else reader; 2 no time) | 66.1 | −40.1 | 3 / 26 | 7 / 26 | 20 / 1 |
| E125 onset look (else reader) | 66.1 | −40.1 | 3 / 26 | 7 / 26 | 20 / 1 |
| Dataset annotation | 9.2 | −9.1 | 3 / 26 | 14 / 26 | 22 / 1 |

- **The annotation is early, as the E125 check said:** 22 of 26 more than 3 s before the author's onset, median 9 s,
  consistent with it dating the preparation. Within 10 s it is still the closest of the three.
- **K2 v4's problem on unfiltered questions is the wrong segment, not the boundary.** Its first segment of the step
  is far too early (17 of the 20 logged steps > 3 s early, median 66 s): the log names the step once long before it
  happens (e.g. `22_137/when/1` first segment 00:12, onset 04:28). The log does have a segment within 10 s of the
  onset in 13 of those 20 (the first segment: 6): choosing the right segment is the open part. Where the first
  segment is the right one (Part A, picked from clips with options close together) it is the best centred
  (median +1.8 s, 7 / 16 within 3 s).
- **E125's onset look moves starts earlier** (Part A median −4.5 s vs K2's +1.8 s), toward the preparation, so its
  objective gain against the annotation (+6.3) is not a gain against the onset (within 3 s: 5 vs 7 of 16).
- **Limits.** One annotator, 42 usable clips (20 logged in Part B); medians and counts only, no test.

### More onsets (Part C) and a second annotator (pages ready 2026-11-25)

Protocol (Notes/24 §2) asks for ≈ 100 onsets and a second annotator on ≈ 30 for the human floor. Pages:
`results/understanding/onset_annotation_c.html` (49 clips, every remaining dev *when* question, up to 7 per video;
same rule and page as before; labels download as `onset_annotation_c.json`) and `onset_annotation_c2.html` (30 of those
clips, 2–3 per video, for a second person; its own storage key, nothing of the author's shown). Dev videos only.

## 11. Blind checks returned

### E102 author check (42 clips; `data/author/e102_review.json`, 2026-11-25)

The page asked, at a time in the clip, which descriptions of what the person is doing are right: the fine log's sub-step
by rule (K2 v4's *now*), the 9B reader's answer on the memory, and the dataset's annotation (identical texts shown as
one option).

- **Ticks:** log 20 / 42, reader 10 / 42, annotation 33 / 42; none 4, unsure 3. Log right and reader wrong 13, the
  reverse 3. E102's judged result (62.4 vs 31.4 % on all 161) keeps its direction by eye, at a lower level.
- **Where the log's credit comes from.** In 21 clips the log's text equals the annotation's (one option); 19 of the log's
  20 ticks are there. Where the log named another sub-step it was right in 1 of 21. The rule's strength is naming the
  annotated sub-step (objective companion 57.8 %); when it is off, it is off. The annotation itself is wrong to the author
  in 9 of 42.
- **Judges vs the author** (judge score ≥ 1 = right; unsure clips left out): 9B on the log's answers 33 / 39 agree,
  4B on the log's 29 / 39, 4B on the reader's 19 / 38.
- **Author's notes** (summarised): several clips are between steps (`16_10/now/5` finished washing, moving to the board;
  `22_30/now/4` "just organising himself, there's no real action"; `22_41/now/7` holding a measuring spoon); some answers
  are right "a few seconds after" (`22_2/now/6`, `22_137/now/2`); camera problems on `22_30/now/3` and `/10`;
  `22_26/now/1` "take a tomato is a weird verb but it's the most correct".
- **Limits.** One annotator, 42 clips; the merged option means the log and the annotation cannot be told apart in half
  the clips, as the page's listing warned.

## 12. K2 architecture document: the author's view on open decisions (2026-11-26 →)

The author (2026-11-26): "throughout the creation of this pdf I will give you input and ask you questions about the
architecture and therefore you can use this pdf as a tool to understand my opinion in some of the decisions that need to
be made." The document is `results/report/K2_architecture.pdf` (`scripts/k2_architecture_pdf.py`); its §11 table
reads `data/author/k2_architecture_input.json`, where each answer is recorded with its date (D1–D8 open as of
2026-11-26). Questions asked while building it: what the reader is vs K2; what the judge does and how the judge is
itself evaluated (answered in §9 of the document).

Author's input on the document (2026-11-26): no dates in it; write for a reader without context (no experiment ids or
"author's onset" in the text — explain in words); every decision backed by a comparison table or chart; a chart showing
that bigger models are not the answer and the memory is the bottleneck; "head-mounted camera" only; audio not ruled
out ("might be something I explore in the future"); the merge rule must be formalised for the thesis; questioned whether
the light model is needed (→ moved to "tried and left out", D2 = remove, pending the author); asked about multi-frame
input, stored embeddings for anchoring (→ D9) and the real-time delay (→ §7 of the document).

Author's input, second pass (2026-11-27): remove the "How to read the evidence" box; the 2 × 2 grid test is not what
they meant by several frames — their idea is merging the last 4+ frames, e.g. averaging their embeddings (→ D10); add
research references; explain why the 8B row is shown; use charts where tables are hard to read; state for each part the
problem it solves; asked whether model comparisons were repeated after the memory changes (they were not on the final
setup → E182 running); "not totally sold" on the heartbeat-only look and suspects CaptainCook4D pointed the wrong way
(→ D1 reopened; the gate's cost was overstated in the first draft: 17 ms per frame on CPU); asked whether the dataset
has been chosen (no: waiting for the author's pick).

### Author's answers on scoring onsets (2026-11-27)

- **Interrupted start:** the first real attempt counts (edge rule above).
- **Tolerance:** ±2 s is the headline ("2 seconds"), always reported with the looser ones (1, 3, 5, 10, 20 s), "to
  understand how metrics improve and are for less strict environments" (`scripts/onset_author_check.py`, `TOLS`).
- **`22_41/when/3` left out** ("just shaking the bowl a bit with the hand", not the step), with the two camera clips.
- **Second annotator:** the author has someone. Page `results/understanding/onset_annotation_c2.html` (30 clips, the
  one-sentence rule only); agreement within ±2 s to be reported.
- At ±2 s on all 41 clips: K2 v4 8, E125 8, the dataset annotation 6 (`results/understanding/onset_author_check.md`).

## Change log
- 2026-11-27: §12 XR device for the user test: the author will ask the professors which devices are available (Notes/25; PDF §6 ends with that question).
- 2026-11-27: §10 the author's answers: first real attempt, ±2 s headline with a tolerance sweep, `22_41/when/3` out, a second annotator.
- 2026-11-25: §10 onset pages Part C (49 clips) and second annotator (30 clips).
- 2026-11-27: §9 blind page `e182_review.html` (E182: 2B vs 4B memory).
- 2026-11-25: §9 blind page `fu16_review.html` (FU16: was the step already done where the look said yes?).
- 2026-11-25: §11 E102 author check (log 20, reader 10, annotation 33 of 42).
- 2026-11-24: §10 onset annotation (44 clips) read against K2 v4, E125 and the annotation.
- 2026-11-24: §10 step onset defined (glossary: step onset, preparation, guessable moment, lead time); E125 author check read against it.
- 2026-11-22: §9 blind pages `e100c_review.html` (E100c: start times on the live memory with vs without the fine log) and `e102_review.html` (E102: *now* by rule vs reader vs annotation).
- 2026-11-23: §9 blind page `e107_review.html` (E107: annotated error vs another video's error over the step's window).
- 2026-11-23: §9 blind page `e108_review.html` (E108: the same pairs over the live log's windows).
- 2026-11-22: §9 blind page `e100s_review.html` (E100 stage B: the 9B's start times on the fine vs the 7-phase memory, and the annotation).
- 2026-11-22: §9 blind page `e100b_review.html` (E100b: start times from the three-head fine step log vs the reader, and the annotation).
- 2026-11-22: §9 blind page `e100_review.html` (E100: start times from the fine step log vs the reader, and the annotation).
- 2026-11-21: §9 blind page `e88_review.html` (E88: start times with vs without "never unknown", and the annotation).
- 2026-11-20: §9 blind page `e79_review.html` (E79: 9B vs 4B reader's `now` answers; the two judges disagree).
- 2026-11-19: §9 blind page `e77_review.html` (E77: step log alone vs step log + K2's notes).
- 2026-11-19: E70 blind page (`now` answers, sparse memory with vs without the tracker's step log).
- 2026-11-19: E56b blind page (online trackers).
- 2026-11-19: E56 blind page (late fusion at matched false steps vs SigLIP 2 tracker).
- 2026-11-18: E44c blind page (retrieval tracker vs words).
- 2026-11-17: week direction (§9); FU9 blind page.
- 2026-11-14: weekend direction (§8): local scorer, known item set, precision / F1, online re-ID.
- 2026-11-13: blind page old vs new memory rule (new wins 15 / 18, 3 false clips); anchoring audit (88 % same).

- 2026-11-13: E24 explains the 8B's slowness; note truth per model (E20b) agrees with the blind ranking (Flash 57 % true, 9 % false).
- 2026-11-12: blind moment review of `devall01` (18 clips) and its comparison with the scores.
- 2026-11-12: objective restated (real-time kitchen awareness); dataset question.
- 2026-11-12: created; rankings of `dev06b` 16_17 and `devall01` 22_137; E20 labels; comments
  of 2026-11-11/12; author vs metrics comparison.
- 2026-11-23: §9 blind page `e125_review.html` (E125: start times, log's first segment vs the onset look vs the annotation).
- 2026-11-23: §9 blind page `e133_review.html` (E133: start times, reader vs scan vs annotation).
- 2026-11-24: §9 blind page `e154_review.html` (E154: start times, reader vs retrieved looks vs annotation).
- 2026-11-24: §9 blind page `e158_review.html` (E158: is the dated missing step happening there?).
- 2026-11-24: §9 blind page `e162_review.html` (E162b: is each step happening at its longest segment's start?).
- 2026-11-24: §9 blind page `e164_review.html` (E164: is the missed recipe step happening in the look's yes window?).
