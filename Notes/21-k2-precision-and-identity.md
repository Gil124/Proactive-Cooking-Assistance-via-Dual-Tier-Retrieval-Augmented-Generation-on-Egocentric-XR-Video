# 21 — K2: true notes first, known item lists, online re-identification

Started 2026-11-14 from the author's weekend direction (`k2/AUTHOR_REVIEW.md` §8). Sources are
in `07-bibliography.md` (T65–T80); experiments in `k2/EXPERIMENTS.md` (E29–E35).

## The questions

1. **Can scoring be local, and is the local scorer right?** (E29) Four of the five question
   types are scored by code against CaptainCook4D gold, so a local reader is "right" when it
   reads the log correctly; only `now` needs a judge. Checks: rank agreement with DeepSeek on
   runs it already scored, per-question agreement, and the local judge against the author's 56
   note labels. Thinking off: with thinking the 9B runs past 12k tokens (smoke, 2026-11-14).
   **Answer (2026-11-15):** not right enough to replace DeepSeek (ρ = 0.77, 73 % of code-scored
   answers the same; lenient, compresses gaps); good enough to screen: gaps ≥ 8 points.
2. **Are the measurements blind to what anchoring does?** (E30) The 618 questions rarely ask
   about identity. New questions from the author's audit: "is the <thing> at mm:ss the same one
   as at mm:ss?", "what state is <thing> in at mm:ss?".
3. **Precision or recall?** (E31) Note precision from the author's labels (strict 61 %,
   half-credit ≈ 77 %, lenient 93 %); recall = share of gold steps covered by at least one true
   claim within ±4 s that matches the step's verb or main food (FaithScore / AutoDQ style claim
   units [T73]). F1 and F0.5 (precision weighted, the author's priority).
4. **Which filters remove false notes in real time, and what do they cost in recall?** (E32)
   Ranked by cost: temporal k-of-n admission (0 calls, offline from `dense01`), token
   confidence and a hidden-state probe [T69], SigLIP noun check [T70], a second-look yes/no for
   new claims [T71], an explicit "not food preparation" output for non-recipe activity [T74].
   Contrastive decoding is low priority [T72].
5. **A known item list: with, without, growing.** (E33) The literature says a list helps when
   short and hurts as it grows (LLaVA-7B 94 % at 2 → 47 % at 100 [T65]); look-alike
   distractors are the worst case [T66], and listing absent things invites mentions [T67]. The
   fix is a per-frame shortlist retrieved by an image–text model (RAR, k≈5 [T68]). Arms: no
   list; the recipe's ingredients + common tools (author-approved exception to "K2 knows no
   recipe", only in this experiment); the same list grown with other recipes' items
   (K = 10, 20, 50, 100); a SigLIP shortlist from the full list.
6. **Does anchoring correct partly wrong notes?** (E34) The author's idea: once K2 knows "this is
   bowl-1", the description can be held to what bowl-1 is; a thing seen again keeps its id but
   gets a new state. Measure note truth with and without anchoring on the same frames.
7. **Online re-identification for the carried look-alikes.** (E35) No single published model
   re-identifies objects online; the working pattern (AMEGO [T75], Lift-Match-Keep [T48]) is
   hand-object crop → frozen DINOv2 embedding → online join to the best prototype above a cosine
   threshold (0.6, stable 0.4–0.8), else a new id; a carried object stays one track while held.
   Encoders alone find look-alikes, not identity (34–53 mAP zero-shot [T76]), so embeddings
   break ties and a **hold lock** (an object in hand keeps its id until put down) does the rest.
   Design: per-id exemplar bank (16–32 crop embeddings), re-ID only at pickup, accept the best
   id only with a margin over the runner-up, otherwise keep the VLM's pick flagged as unsure.
   Crops from a light open-vocabulary detector prompted with the VLM's noun (YOLOE [T79]).

8. **The missing verb** (E37; found by E31). The memory names the step's verb for ~45 % of
   steps; one frame shows "holding a tomato", not chopping. Options, cheapest first: a short,
   distinct verb list in the prompt [T81]; 2–4 frames per call at one image's token cost (2×2
   grid [T83], Qwen's temporal patches); a small verb head on the 1 fps encoder features [T84]
   or hand motion [T85], whose top-3 the VLM then confirms (specialist proposes, VLM picks);
   motion overlays last [T86]. Most video LLMs barely use time [T82], so the head is the likelier
   big gain.

## Order

E29 (running) → E30 + E31 (use E29's reader) → E36 (claims memory) → E32 offline filters →
E33 / E34 (GPU reruns) → E37 (verbs) → E35. After that, if nothing promising is left: Fusion research (K1 + K2).

**Status 2026-11-17.** Done: E29–E34c, E36–E38 (`k2/EXPERIMENTS.md`). K2 v3 = `food_any` observer
+ claims memory + `anchor_names2`. E34 / E34b / E34c: the Thing line costs food truth and the menu
does identity work; a split observer (two prompts per frame) is the deployment option. E35 parked
(11 "different" questions, 4 wrong links left). Next: Fusion research, `Notes/22-fusion-research.md`.
