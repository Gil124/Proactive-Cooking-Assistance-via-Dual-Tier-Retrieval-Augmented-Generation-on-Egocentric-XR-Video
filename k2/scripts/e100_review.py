"""E100 author check: at `when` questions where the fine step log (by rule, E100 stage A) and the reader (E88's
never-unknown read on e70_trig_step) give different start times, which is right? The dataset's annotation is the third
option. Clip ±6 s around the offered times; only questions whose times lie within 60 s; up to 3 per video (seed 0). The
score is objective (against the annotation); this page checks the annotation and the answers by eye.
Writes results/understanding/e100_review_clips.json and e100_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e100_review.py
"""
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e100_fine_steps import TAG, fine_logs  # noqa: E402  (E100b: E100_ENCS=… → e100b_review)
from k2_bench.understanding import mmss, parse_mmss, questions  # noqa: E402


def main():
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when"]
    rng, clips, skipped = random.Random(0), [], 0
    for v in dict.fromkeys(q["video"] for q in qs):
        ans = json.load(open(f"data/runs/e70_trig_step/qwen35_4b_mlx4/{v}.understanding.Lqwen359bmlx4bitsw.json"))["answers"]
        cand = []
        for q in (q for q in qs if q["video"] == v):
            segs = [s for s in logs[v] if s["text"] == re.search(r'"(.+)"', q["question"])[1]]
            a = ans.get(q["qid"]) or {}
            tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
            if segs and (tr is None or abs(segs[0]["t_start"] - tr) > 2):
                cand.append((q, {"reader (E88 read)": tr, f"fine step log ({TAG.upper()})": segs[0]["t_start"]}))
        rng.shuffle(cand)
        picked = []
        for q, tm in cand:
            ts = [t for t in tm.values() if t is not None] + [q["t"]]
            if max(ts) - min(ts) > 60:
                skipped += 1
                continue
            picked.append((q, tm, min(ts), max(ts)))
            if len(picked) == 3:
                break
        for q, tm, lo, hi in sorted(picked, key=lambda x: x[0]["t"]):
            opts = {}
            for n, t in tm.items():
                opts.setdefault(f"starts at {mmss(t)}" if t is not None else "(no answer)", []).append(n)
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
