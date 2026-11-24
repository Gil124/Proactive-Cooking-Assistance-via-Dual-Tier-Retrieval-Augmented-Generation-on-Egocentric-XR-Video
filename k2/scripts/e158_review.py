"""E158 author check: at *order* questions where the dated steps change the reader's answer, is the missing step really
happening where the 4B's look (wording 1) put it? Clip: the yes window that dated it, from 3 s before to 6 s after.
Options: the look's yes (step happening) and no. Up to 3 per video (seed 0). The score is objective (against the
annotation); this page checks the look's claim by eye.
Writes results/understanding/e158_review_clips.json and e158_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e158_review.py
"""
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import mmss, questions  # noqa: E402

TAG = "e158"


def main():
    logs, _ = fine_logs()
    said = json.load(open("data/runs/e158_order_retrieve.json"))
    first = {}
    for v in DEV:
        for s in sorted(logs[v], key=lambda s: s["t_start"]):
            first.setdefault((v, s["text"]), int(s["t_start"]))
    items = [{"qid": k, "video": k.split("|", 1)[0]} for k in said]
    wins = r54.retrieved(items, {i["qid"]: i["qid"].split("|", 1)[1] for i in items})
    when = dict(first)
    for i in items:
        yes = [w[0] for w, s in zip(wins[i["qid"]], said[i["qid"]]) if s.lower().startswith("yes")]
        if yes:
            when[tuple(i["qid"].split("|", 1))] = min(yes)
    rng, clips = random.Random(0), []
    for v in DEV:
        rd = merged("e100c_fine", v)
        cand = {}
        for q in (q for q in questions("dev") if q["type"] == "order" and q["video"] == v):
            x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
            tx, ty = when.get((v, x)), when.get((v, y))
            if tx is None or ty is None or tx == ty or ((v, x) in first and (v, y) in first):
                continue
            mine = "A" if tx < ty else "B"
            if mine == str((rd["answers"].get(q["qid"]) or {}).get("choice", "")).strip().upper()[:1]:
                continue
            for st in (x, y):
                if (v, st) not in first:
                    cand[v, st] = when[v, st]
        picked = list(cand.items())
        rng.shuffle(picked)
        for (v_, st), t in sorted(picked[:3], key=lambda c: c[1]):
            clips.append({"id": f"{v_}|{st}", "video": v_, "t0": max(0.0, t - 3), "t1": t + 6,
                          "question": f"Is the person doing this step in the clip: \"{st}\"?",
                          "options": [{"src": "4B look on a retrieved window (E158)", "text": f"yes, around {mmss(t)}"},
                                      {"src": "(the alternative)", "text": "no"}]})
    json.dump(clips, open(f"results/understanding/{TAG}_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/understanding/{TAG}_review_clips.json",
                    f"results/understanding/{TAG}_review.html", f"Is this step happening here? ({TAG.upper()})",
                    "Each clip is a few seconds around where a step the live log missed was found by retrieval and a look. "
                    "Tick the option that is right (the video clock is shown on the player)."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
