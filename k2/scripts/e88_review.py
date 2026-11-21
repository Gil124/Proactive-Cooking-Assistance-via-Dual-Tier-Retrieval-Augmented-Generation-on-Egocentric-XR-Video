"""E88 author check: at `when` questions where the reader's start time changes once it is told never to answer "unknown"
(E88, `.Lqwen359bmlx4bitsw`) against the plain read (E84, `.Lqwen359bmlx4bits`), both on e70_dense_step, which start
time is right? The dataset's annotation is the third option. The clip covers every offered time (±6 s), so only
questions whose times lie within 60 s of each other are used; up to 3 per video (seed 0). The score is objective
(against the annotation); this page checks the annotation and the answers by eye.
Writes results/understanding/e88_review_clips.json and e88_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e88_review.py
"""
import json
import random
import subprocess
import sys

sys.path.insert(0, "src")
from k2_bench.understanding import mmss, parse_mmss  # noqa: E402

M = "qwen35_4b_mlx4"
RUNS = {"reader may say unknown (E84)": "qwen359bmlx4bits", "reader told to always give a time (E88)": "qwen359bmlx4bitsw"}


def main():
    qs = [json.loads(x) for x in open("results/understanding/questions_dev.jsonl")]
    rng, clips, skipped = random.Random(0), [], 0
    for v in dict.fromkeys(q["video"] for q in qs):
        ans = {n: json.load(open(f"data/runs/e70_dense_step/{M}/{v}.understanding.L{s}.json"))["answers"] for n, s in RUNS.items()}
        tm = {n: {q: parse_mmss((a or {}).get("time")) for q, a in A.items()} for n, A in ans.items()}
        cand = [q for q in qs if q["video"] == v and q["type"] == "when"
                and tm[list(RUNS)[0]].get(q["qid"]) != tm[list(RUNS)[1]].get(q["qid"])]
        rng.shuffle(cand)
        picked = []
        for q in cand:
            ts = [t for t in (tm[n].get(q["qid"]) for n in RUNS) if t is not None] + [q["t"]]
            if max(ts) - min(ts) > 60:
                skipped += 1
                continue
            picked.append((q, min(ts), max(ts)))
            if len(picked) == 3:
                break
        for q, lo, hi in sorted(picked, key=lambda x: x[0]["t"]):
            opts = {}
            for n in RUNS:
                t = tm[n].get(q["qid"])
                opts.setdefault(f"starts at {mmss(t)}" if t is not None else "(no answer: unknown)", []).append(n)
            opts.setdefault(f"starts at {mmss(q['t'])}", []).append("dataset annotation")
            clips.append({"id": q["qid"], "video": v, "t0": max(0.0, lo - 6), "t1": hi + 6,
                          "question": q["question"].split("?")[0].replace("When did this start", "When does this start") + "?",
                          "options": [{"src": " + ".join(s), "text": t} for t, s in opts.items()]})
    json.dump(clips, open("results/understanding/e88_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", "results/understanding/e88_review_clips.json",
                    "results/understanding/e88_review.html", "When does the step start? (E88)",
                    "Each clip covers the start times offered for one step (the video clock is shown on the player). Tick every "
                    "option whose time is within about 10 s of when the step really starts (more than one can be right)."],
                   check=True)
    print(len(clips), "clips;", skipped, "questions skipped (times more than 60 s apart)")


if __name__ == "__main__":
    main()
