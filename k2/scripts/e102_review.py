"""E102 author check: at *now* questions where the rule (the fine step log's sub-step at that time, E100c's log) and the
9B reader on `e100c_fine` answer differently, which describes what the person is doing? The dataset's annotation is the
third option. Clip from 8 s before to 4 s after the asked time; up to 3 per video (seed 0). The score is the 9B judge's
(model-judged); this page checks it by eye.
Writes results/understanding/e102_review_clips.json and e102_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e102_review.py
"""
import json
import random
import subprocess
import sys

sys.path.insert(0, "src")
from k2_bench.understanding import clean, mmss, questions  # noqa: E402


def main():
    rule = json.load(open("data/runs/e102_now_rule.json"))["answers"]
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in rule]
    rng, clips = random.Random(0), []
    for v in dict.fromkeys(q["video"] for q in qs):
        rd = json.load(open(f"data/runs/e100c_fine/qwen35_4b_mlx4/{v}.understanding.Lqwen359bmlx4bits.json"))["answers"]
        cand = []
        for q in (q for q in qs if q["video"] == v):
            a, b = rule[v][q["qid"]]["answer"], str((rd.get(q["qid"]) or {}).get("answer", "unknown"))
            if clean(a) != clean(b):
                cand.append((q, {"fine step log by rule": a, "reader on the memory": b}))
        rng.shuffle(cand)
        for q, tm in sorted(cand[:3], key=lambda x: x[0]["t"]):
            opts = {}
            for n, t in tm.items():
                opts.setdefault(clean(t), (t, []))[1].append(n)
            opts.setdefault(clean(q["gold"]), (q["gold"], []))[1].append("dataset annotation")
            clips.append({"id": q["qid"], "video": v, "t0": max(0.0, q["t"] - 8), "t1": q["t"] + 4,
                          "question": f"At {mmss(q['t'])} (the clip ends 4 s after it), what is the person doing?",
                          "options": [{"src": " + ".join(s), "text": t} for t, s in opts.values()]})
    json.dump(clips, open("results/understanding/e102_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", "results/understanding/e102_review_clips.json",
                    "results/understanding/e102_review.html", "What is the person doing? (E102)",
                    "Each clip ends 4 s after the asked time (the video clock is shown on the player). Tick every option that "
                    "says what the person is doing at that time, with the right food or object (more than one can be right)."],
                   check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
