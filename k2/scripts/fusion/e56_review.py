"""E56 author check: where FU9's SigLIP 2 tracker and the late-fused tracker with its matched `other` bias (E56) disagree
on the current K1 step, which one is right? The dataset's annotation is the third option (so the page also checks the
gold). As fu9_review.py: up to 3 clips per video at disagreeing non-error calls (seed fixed, ≥ 30 s apart), 12 s each.
Writes results/fusion/e56_review_clips.json and e56_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/fusion/e56_review.py   (E56B=1: online trackers -> e56b_review.html)
"""
import json
import os
import random
import subprocess
import sys

import numpy as np

sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402

PHRASE = {"crack": "cracking eggs", "mix_eggs": "whisking / beating the eggs", "season": "adding salt or pepper",
          "heat_fat": "heating oil or butter in the pan", "eggs_into_pan": "pouring the eggs into the pan",
          "cook": "cooking / stirring the eggs in the pan", "plate": "putting the food on a plate / serving",
          "bg": "none of these egg steps (something else: chopping, tomatoes, fetching, …)"}  # as fu9_review.py

STEPS, DEV, LABS = F9.STEPS, F9.DEV, F9.STEPS + ["bg"]
OTHER = F9.LABELS.index("other")
ONLINE = os.environ.get("E56B") == "1"  # E56b: the online trackers (lag 0), γ from e56b_online_gamma.json
GAMMA = json.load(open("results/fusion/e56b_online_gamma.json" if ONLINE else "results/fusion/e56_gamma.json"))["e54_late3"]
STEM = "e56b_review" if ONLINE else "e56_review"


def calls(P, v):
    ts = np.array([r["t"] for r in F9.data[v][0]])
    S, post = F9.track(P, F9.stay_fit([u for u in DEV if u != v]), 1.0, 0 if ONLINE else F9.LAG)
    marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1)
    return [LABS[marg[max(int(np.searchsorted(ts, r["t"], side="right")) - 1, 0)].argmax()] for r in rows(v)]


def rows(v):
    return [r for r in F9.f3.rows if r["v"] == v and r["kind"] != "error"]


def main():
    F9.f3.P_START = F9.P_START_S
    rng = random.Random(0)
    clips = []
    for v in DEV:
        ref = calls(np.load(f"data/e44_post/lovo_siglip2_so400m/{v}.npz")["P"], v)
        Q = np.load(f"data/e44_post/e54_late3/{v}.npz")["P"].copy()
        Q[:, OTHER] *= GAMMA[v]
        new = calls(Q, v)
        cand = [(r["t"], a, b, r["truth"]) for r, a, b in zip(rows(v), ref, new) if a != b]
        rng.shuffle(cand)
        picked = []
        for c in cand:
            if all(abs(c[0] - p[0]) >= 30 for p in picked):
                picked.append(c)
            if len(picked) == 3:
                break
        for t, a, b, g in sorted(picked):
            opts = {}
            for src, lab in (("SigLIP 2 tracker (FU9)", a), ("late fusion + matched bias (E56)", b), ("dataset annotation", g)):
                opts.setdefault(lab, []).append(src)
            clips.append({"id": f"{v}@{t:.1f}", "video": v, "t0": max(0.0, t - 6), "t1": t + 6,
                          "question": "Which describes what the person is doing in the middle of this clip?",
                          "options": [{"src": " + ".join(s), "text": PHRASE[lab]} for lab, s in opts.items()]})
    json.dump(clips, open(f"results/fusion/{STEM}_clips.json", "w"), indent=1)
    subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/fusion/{STEM}_clips.json",
                    f"results/fusion/{STEM}.html", "Which step is it? (4)" if ONLINE else "Which step is it? (3)",
                    "Each clip is 12 s around a moment where two step trackers disagree. Tick every option that "
                    "describes what the person does in the middle of the clip (more than one can be right)."], check=True)
    print(len(clips), "clips")


if __name__ == "__main__":
    main()
