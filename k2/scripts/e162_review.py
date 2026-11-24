"""E162 author check: at *order* questions with both steps in the live log, where ordering their longest segments
(E162b) changes the reader's answer, is each step really happening at the start of its longest segment? One clip per
step, from 3 s before to 6 s after that start; options: yes (the log's segment) and no. Up to 2 questions per video
(seed 0). The score is objective (against the annotation); this page checks the dating by eye.
Writes results/understanding/e162_review_clips.json and e162_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e162_review.py
"""
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import mmss, questions  # noqa: E402

TAG = "e162"


def main():
    logs, _ = fine_logs()
    longest = {}
    for v in DEV:
        for s in logs[v]:
            k = (v, s["text"])
            if k not in longest or s["t_end"] - s["t_start"] > longest[k][1]:
                longest[k] = (int(s["t_start"]), s["t_end"] - s["t_start"])
    rng, clips = random.Random(0), []
    for v in DEV:
        rd = merged("e100c_fine", v)
        cand = []
        for q in (q for q in questions("dev") if q["type"] == "order" and q["video"] == v):
            x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
            if (v, x) not in longest or (v, y) not in longest or longest[v, x][0] == longest[v, y][0]:
                continue
            mine = "A" if longest[v, x][0] < longest[v, y][0] else "B"
            if mine != str((rd["answers"].get(q["qid"]) or {}).get("choice", "")).strip().upper()[:1]:
                cand.append((q, x, y))
        rng.shuffle(cand)
        for q, x, y in cand[:2]:
            for st in (x, y):
                t = longest[v, st][0]
                clips.append({"id": f"{q['qid']}|{st}", "video": v, "t0": max(0.0, t - 3), "t1": t + 6,
                              "question": f"Is the person doing this step in the clip: \"{st}\"?",
                              "options": [{"src": "live log's longest segment of the step (E162b)", "text": f"yes, around {mmss(t)}"},
                                          {"src": "(the alternative)", "text": "no"}]})
    json.dump(clips, open(f"results/understanding/{TAG}_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/understanding/{TAG}_review_clips.json",
                    f"results/understanding/{TAG}_review.html", f"Is this step happening here? ({TAG.upper()})",
                    "Each clip is a few seconds around where the live step log's longest stretch of a step begins. "
                    "Tick the option that is right (the video clock is shown on the player)."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
