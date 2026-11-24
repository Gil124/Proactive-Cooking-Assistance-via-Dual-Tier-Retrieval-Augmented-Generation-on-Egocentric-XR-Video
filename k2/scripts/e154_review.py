"""E154 author check (a copy of e133_review.py): at `when` questions the live log lacks, where E154's retrieved looks and the reader (K2 v4's fallback) give
different start times, which is right? The dataset's annotation is the third option. Clip ±6 s around the offered
times; only questions whose times lie within 60 s; up to 3 per video (seed 0). The score is objective (against the
annotation); this page checks the annotation and the answers by eye.
Writes results/understanding/e154_review_clips.json and e154_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e154_review.py
"""
import json
import os
import random
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
os.environ["E136_SRC"] = "retrieve"  # scan_times → E154's answers
from e136_v4_scan import scan_times  # noqa: E402
from e93_compare import merged  # noqa: E402
from k2_bench.understanding import mmss, parse_mmss, questions  # noqa: E402

TAG = "e154"


def main():
    look = json.load(open("data/runs/e154_when_retrieve.json"))
    qs = [q for q in questions("dev") if q["type"] == "when" and q["qid"] in look]
    rd = {v: merged("e100c_fine", v) for v in {q["video"] for q in qs}}
    sca = scan_times(qs, rd)
    rng, clips, skipped = random.Random(0), [], 0
    for v in dict.fromkeys(q["video"] for q in qs):
        cand = []
        for q in (q for q in qs if q["video"] == v):
            a = rd[v]["answers"].get(q["qid"]) or {}
            tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
            t = sca.get(q["qid"])
            if t is not None and tr is not None and abs(t - tr) > 2:
                cand.append((q, {"reader (K2 v4's fallback)": tr, "retrieved looks (E154)": t}))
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
