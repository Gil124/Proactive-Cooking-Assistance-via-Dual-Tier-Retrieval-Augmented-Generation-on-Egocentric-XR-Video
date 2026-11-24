"""E164 author check: for the recipe's own steps the live log lacks, is the step happening in the first retrieved
window the 4B said yes to (wording 1)? One clip per question with a yes, from 3 s before the window to 6 s after its
start; options: yes (the look) and no. All such questions (≤ 20). The score is objective; this page checks whether the
look found the step or only said yes.
Writes results/understanding/e164_review_clips.json and e164_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e164_review.py
"""
import json
import re
import subprocess
import sys

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from k2_bench.understanding import mmss, questions  # noqa: E402

TAG = "e164"


def main():
    said = json.load(open("data/runs/e164_presence_retrieve.json"))
    qs = [q for q in questions("dev") if q["qid"] in said]
    step = {q["qid"]: re.search(r'"(.+)"', q["question"])[1] for q in qs}
    wins = r54.retrieved(qs, step, False)
    clips = []
    for q in qs:
        yes = [w for w, s in zip(wins[q["qid"]], said[q["qid"]]) if s.lower().startswith("yes")]
        if not yes:
            continue
        t = yes[0][0]
        clips.append({"id": q["qid"], "video": q["video"], "t0": max(0.0, t - 3), "t1": t + 6,
                      "question": f"Is the person doing this step in the clip: \"{step[q['qid']]}\"?",
                      "options": [{"src": "4B look on a retrieved window (E164)", "text": f"yes, around {mmss(t)}"},
                                  {"src": "(the alternative)", "text": "no"}]})
    json.dump(clips, open(f"results/understanding/{TAG}_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/understanding/{TAG}_review_clips.json",
                    f"results/understanding/{TAG}_review.html", f"Is this step happening here? ({TAG.upper()})",
                    "Each clip is a few seconds around a window that retrieval proposed for a recipe step the live log missed. "
                    "Tick the option that is right (the video clock is shown on the player)."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
