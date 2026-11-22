"""E100 stage B author check: at `when` questions where the 9B reading K2's memory with the fine (sub-step) step log
(`e100_fine`) and with the 7-phase one (`e70_trig_step`) give different start times, which is right? The dataset's
annotation is the third option. Both answers are the never-unknown read (E88). Clip ±6 s around the offered times; only
questions whose times lie within 60 s; up to 3 per video (seed 0). The score is objective (against the annotation); this
page checks the annotation and the answers by eye.
Writes results/understanding/e100s_review_clips.json and e100s_review.html (scripts/claim_review_page.py).
E100c: `e100s_review.py e100c` compares e100c_fine with e93_live (the live memory) → e100c_review.
Usage: uv run python scripts/e100s_review.py [e100c]
"""
import json
import random
import subprocess
import sys

sys.path.insert(0, "src")
from k2_bench.understanding import mmss, parse_mmss, questions  # noqa: E402

TAG = sys.argv[1] if len(sys.argv) > 1 else "e100s"
ARMS = ({"reader on the fine step log": "e100c_fine", "reader on the 7-phase step log": "e93_live"} if TAG == "e100c"
        else {"reader on the fine step log": "e100_fine", "reader on the 7-phase step log": "e70_trig_step"})


def main():
    qs = [q for q in questions("dev") if q["type"] == "when"]
    rng, clips, skipped = random.Random(0), [], 0
    for v in dict.fromkeys(q["video"] for q in qs):
        ans = {n: json.load(open(f"data/runs/{r}/qwen35_4b_mlx4/{v}.understanding.Lqwen359bmlx4bitsw.json"))["answers"]
               for n, r in ARMS.items()}
        cand = []
        for q in (q for q in qs if q["video"] == v):
            tm = {}
            for n in ARMS:
                a = ans[n].get(q["qid"]) or {}
                tm[n] = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
            a, b = tm.values()
            if a is not None and (b is None or abs(a - b) > 2):
                cand.append((q, tm))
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
                    f"results/understanding/{TAG}_review.html", f"When does the step start? ({'E100 stage B' if TAG == 'e100s' else TAG.upper()})",
                    "Each clip covers the start times offered for one step (the video clock is shown on the player). Tick every "
                    "option whose time is within about 10 s of when the step really starts (more than one can be right)."],
                   check=True)
    print(len(clips), "clips;", skipped, "questions skipped (times more than 60 s apart)")


if __name__ == "__main__":
    main()
