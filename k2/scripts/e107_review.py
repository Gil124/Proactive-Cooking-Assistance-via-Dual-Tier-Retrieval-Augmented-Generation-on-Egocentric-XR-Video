"""E107 author check: over an error question's stated window, which description does the clip show — the video's
annotated error or another video's error of the same category (E107's yes / no pair)? Up to 3 pairs per video (seed 0).
The VLM's yes / no answers for both are kept in the clips file (not on the page), to compare with the author's ticks.
Writes results/understanding/e107_review_clips.json and e107_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/e107_review.py
"""
import json
import random
import re
import subprocess
import sys

sys.path.insert(0, "src")
from k2_bench.understanding import parse_mmss, questions  # noqa: E402


def main():
    ans = json.load(open("data/runs/e107_error_look.json"))
    qs = [q for q in questions("dev") if q["type"] == "error" and q["qid"] in ans]
    rng, clips = random.Random(0), []
    for v in dict.fromkeys(q["video"] for q in qs):
        vq = [q for q in qs if q["video"] == v]
        pairs = [(y, n) for y, n in zip(vq, vq[1:]) if y["gold"] == "yes" and n["gold"] == "no"
                 and re.sub(r'show this: ".*', "", y["question"]) == re.sub(r'show this: ".*', "", n["question"])]
        rng.shuffle(pairs)
        for y, n in pairs[:3]:
            step, a, b = re.search(r'During "(.+?)" \(around (\d+:\d{2})–(\d+:\d{2})\)', y["question"]).groups()
            desc = lambda q: re.search(r'show this: "(.+)"\?', q["question"])[1]
            clips.append({"id": y["qid"], "video": v, "t0": float(parse_mmss(a)), "t1": float(parse_mmss(b)),
                          "question": f"During \"{step}\" ({a}–{b}), which of these does the clip show?",
                          "options": [{"src": "annotated error of this video", "text": desc(y)},
                                      {"src": "another video's error (decoy)", "text": desc(n)}],
                          "vlm": {"annotated": ans[y["qid"]]["answer"], "decoy": ans[n["qid"]]["answer"]}})
    json.dump(clips, open("results/understanding/e107_review_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", "results/understanding/e107_review_clips.json",
                    "results/understanding/e107_review.html", "Which error does the clip show? (E107)",
                    "Each clip spans the step's annotated window. Tick every description the clip shows (none, one or both); "
                    "tick unsure if it cannot be told from the video."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
