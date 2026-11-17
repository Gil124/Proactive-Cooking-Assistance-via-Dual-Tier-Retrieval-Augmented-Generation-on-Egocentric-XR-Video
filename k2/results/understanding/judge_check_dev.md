# Judge check — `now` questions, dev (2026-11-11)

The understanding evaluation (E08) uses `deepseek/deepseek-v4-pro` to score "what is happening"
answers 0 / 1 / 2 against the gold step description. Before trusting it, a random sample of
25 of its first 72 judgements (seed 1; all from `qwen3vl_8b_or`, the first model finished)
was checked by the coding assistant against the rubric. **Not a human check**: the author
should spot-check on the per-video pages (`results/runs/{run}/understanding/`).

- Exact agreement: **22 / 25 (88 %)**. All 3 disagreements are one point apart.
- Disagreements:
  - 22_37/now/0: gold "Chop 2 tbsp cilantro", answer "chopping green vegetable with knife":
    judged 1; 22_31/now/0 "chopping green vegetables …" judged 2. Inconsistent on the same
    vagueness (rubric says 1 for "correct but much vaguer").
  - 22_37/now/6: gold "Beat the contents of the bowl", answer "stirring with blue-handled
    spoon": judged 0; stirring is close to beating, 1 is defensible.
  - 22_2/now/10: gold "Stop stirring when it's nearly cooked…", answer "stirring contents":
    judged 0; defensible either way (the gold is the *end* of stirring).
- Bias direction: none clear; one too generous relative to another, one too strict.
- Consequence: `now` scores carry about ±1 point noise on borderline wording. Differences
  between models smaller than a few points on `now` should not be read as real.
