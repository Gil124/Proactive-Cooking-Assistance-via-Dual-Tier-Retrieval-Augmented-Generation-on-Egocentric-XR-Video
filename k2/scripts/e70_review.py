"""E70 author check: at `now` questions where K2's sparse memory (E66) and the same memory + the tracker's step log (E70)
give different answers, which is right? The `now` score is judged by the local model, so this is the model-judged part of
E70's gain. The dataset's annotation is the third option. Up to 3 clips per video (seed 0, ≥ 30 s apart), 12 s each.
Writes results/understanding/e70_review_clips.json and e70_review.html (scripts/claim_review_page.py).
E77 (env E77=1): the step log alone (e77_step) vs the step log + K2's notes (e76_plain_step) -> e77_review.html.
E79 (env E79=1): the 4B reader vs the 9B reader on the same memory (e76_plain_step) -> e79_review.html ("run@slug").
Usage: uv run python scripts/e70_review.py
"""
import json
import os
import random
import subprocess
import sys

M, F = "qwen35_4b_mlx4", "understanding.Lqwen359bmlx4bit.json"
RUNS = {"K2 sparse memory (E66)": "e66_trig", "K2 sparse memory + tracker steps (E70)": "e70_trig_step"}
STEM, TAG = "e70_review", "E70"
if os.environ.get("E77") == "1":
    RUNS = {"tracker steps only (E77)": "e77_step", "K2 notes + tracker steps (E76 plain)": "e76_plain_step"}
    STEM, TAG = "e77_review", "E77"
if os.environ.get("E79") == "1":
    RUNS = {"reader 9B": "e76_plain_step", "reader 4B (the observer's model)": "e76_plain_step@qwen354bmlx4bit"}
    STEM, TAG = "e79_review", "E79"


def text(a):
    a = a or {}
    words = [str(a.get(k) or "").strip() for k in ("answer", "choice")]
    words = [w for w in words if w and w.lower() not in ("unknown", "none", "")]
    words = list(dict.fromkeys(words))  # the reader sometimes repeats its answer as the choice
    return " — ".join(words) if words else "(no answer: unknown)"


def main():
    qs = [json.loads(x) for x in open("results/understanding/questions_dev.jsonl")]
    vids = list(dict.fromkeys(q["video"] for q in qs))
    rng, clips = random.Random(0), []
    for v in vids:
        ans = {n: json.load(open(f"data/runs/{r.split('@')[0]}/{M}/{v}."
                                 + (f"understanding.L{r.split('@')[1]}.json" if "@" in r else F)))["answers"]
               for n, r in RUNS.items()}
        cand = [q for q in qs if q["video"] == v and q["type"] == "now"
                and text(ans[list(RUNS)[0]].get(q["qid"])).lower() != text(ans[list(RUNS)[1]].get(q["qid"])).lower()]
        rng.shuffle(cand)
        picked = []
        for q in cand:
            if all(abs(q["t"] - p["t"]) >= 30 for p in picked):
                picked.append(q)
            if len(picked) == 3:
                break
        for q in sorted(picked, key=lambda q: q["t"]):
            opts = {}
            for n in RUNS:
                opts.setdefault(text(ans[n].get(q["qid"])), []).append(n)
            opts.setdefault(q["gold"], []).append("dataset annotation")
            clips.append({"id": q["qid"], "video": v, "t0": max(0.0, q["t"] - 6), "t1": q["t"] + 6,
                          "question": "What is the person doing in the middle of this clip, and to which food or object?",
                          "options": [{"src": " + ".join(s), "text": t} for t, s in opts.items()]})
    json.dump(clips, open(f"results/understanding/{STEM}_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/understanding/{STEM}_clips.json",
                    f"results/understanding/{STEM}.html", f"What is happening? ({TAG})",
                    "Each clip is 12 s around a moment where two versions of K2's memory answer differently. Tick every "
                    "option that describes what the person does in the middle of the clip (more than one can be right)."],
                   check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
