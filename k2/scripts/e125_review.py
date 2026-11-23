"""E125 author check: at `when` questions where E125's onset look moved the start back from the live fine log's first
segment (K2 v4's rule), which start is right? The dataset's annotation is the third option. Clip ±6 s around the offered
times; only questions whose times lie within 60 s; up to 3 per video (seed 0). The score is objective (against the
annotation); this page checks the annotation and the answers by eye.
Writes results/understanding/e125_review_clips.json and e125_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e125_review.py
"""
import json
import random
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.understanding import mmss, questions  # noqa: E402

TAG = "e125"


def main():
    look = json.load(open("data/runs/e125_onset_look.json"))
    qs = [q for q in questions("dev") if q["type"] == "when" and q["qid"] in look]
    rng, clips, skipped = random.Random(0), [], 0
    for v in dict.fromkeys(q["video"] for q in qs):
        cand = []
        for q in (q for q in qs if q["video"] == v):
            a = look[q["qid"]]
            s, t = a["windows"][0][1], a["windows"][0][1]
            for w, said in zip(a["windows"], a["said"]):
                if not said.lower().startswith("yes"):
                    break
                t = w[0]
            if t != s:
                cand.append((q, {"first segment (K2 v4)": s, "onset look (E125)": t}))
        rng.shuffle(cand)
        picked = []
        for q, tm in cand:
            ts = list(tm.values()) + [q["t"]]
            if max(ts) - min(ts) > 60:
                skipped += 1
                continue
            picked.append((q, tm, min(ts), max(ts)))
            if len(picked) == 3:
                break
        for q, tm, lo, hi in sorted(picked, key=lambda x: x[0]["t"]):
            opts = {}
            for n, t in tm.items():
                opts.setdefault(f"starts at {mmss(t)}", []).append(n)
            opts.setdefault(f"starts at {mmss(q['t'])}", []).append("dataset annotation")
            clips.append({"id": q["qid"], "video": v, "t0": max(0.0, lo - 6), "t1": hi + 6,
                          "question": q["question"].split("?")[0].replace("When did this start", "When does this start") + "?",
                          "options": [{"src": " + ".join(s), "text": t} for t, s in opts.items()]})
    json.dump(clips, open(f"results/understanding/{TAG}_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/understanding/{TAG}_review_clips.json",
                    f"results/understanding/{TAG}_review.html", f"When does the step start? ({TAG.upper()})",
                    "Each clip covers the start times offered for one step (the video clock is shown on the player). Tick every "
                    "option whose time is within about 10 s of when the step really starts (more than one can be right)."],
                   check=True)
    print(len(clips), "clips;", skipped, "questions skipped (times more than 60 s apart)")


if __name__ == "__main__":
    main()
