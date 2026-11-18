"""FU9 author check: where the soft-evidence tracker (DINOv2 head, DAG lag 32 s) and the word tracker
(FU3b: K2 notes → LLM matcher D → DAG lag 32 s) disagree on the current K1 step, which one is right?

The dataset's annotation is the third option, so the page also checks the gold. Up to 3 clips per
video at disagreeing calls (seed fixed, ≥ 30 s apart), 12 s each. Writes
results/fusion/fu9_review_clips.json and results/fusion/fu9_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/fusion/fu9_review.py [enc head stem]
  E44c (2): fu9_review.py qwen3vl_emb2b post:data/e44_post/qwen3vl_emb2b_b2 e44c_review (retrieval tracker vs words).
"""
import json
import random
import subprocess
import sys

import numpy as np

ENC, HEAD, STEM = (sys.argv[1:4] if len(sys.argv) > 3 else ("dinov2_l14", "lovo", "fu9_review"))
SOFT = "soft tracker (FU9)" if STEM == "fu9_review" else "retrieval tracker (E44c)"
sys.argv = [sys.argv[0], ENC, HEAD]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as f9  # noqa: E402

f3 = f9.f3
PHRASE = {"crack": "cracking eggs", "mix_eggs": "whisking / beating the eggs", "season": "adding salt or pepper",
          "heat_fat": "heating oil or butter in the pan", "eggs_into_pan": "pouring the eggs into the pan",
          "cook": "cooking / stirring the eggs in the pan", "plate": "putting the food on a plate / serving",
          "bg": "none of these egg steps (something else: chopping, tomatoes, fetching, …)"}
P = f9.heads()
f9.f3.P_START = f9.P_START_S
rng = random.Random(0)
clips = []
for v in f9.DEV:
    train = [r for r in f3.rows if r["v"] != v]
    f3.ARM, f3.P_START = "D", 0.05
    E, stay = f3.fit(train)
    seq = [r for r in f3.rows if r["v"] == v]
    words = f3.track(seq, "dag", E, stay, lag=8)
    f3.P_START = f9.P_START_S
    S, post = f9.track(P[v], f9.stay_fit([u for u in f9.DEV if u != v]), 1.0, f9.LAG)
    labs = f9.STEPS + ["bg"]
    marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in labs], 1)
    soft = [labs[j] for j in marg.argmax(1)]
    ts = np.array([r["t"] for r in f9.data[v][0]])
    cand = []
    for r, w in zip(seq, words):
        k = max(int(np.searchsorted(ts, r["t"], side="right")) - 1, 0)
        if soft[k] != w and r["kind"] != "error":
            cand.append((r["t"], soft[k], w, r["truth"]))
    rng.shuffle(cand)
    picked = []
    for c in cand:
        if all(abs(c[0] - p[0]) >= 30 for p in picked):
            picked.append(c)
        if len(picked) == 3:
            break
    for t, s, w, g in sorted(picked):
        opts = {}
        for src, lab in ((SOFT, s), ("word tracker (FU3b)", w), ("dataset annotation", g)):
            opts.setdefault(lab, []).append(src)
        clips.append({"id": f"{v}@{t:.1f}", "video": v, "t0": max(0.0, t - 6), "t1": t + 6,
                      "question": "Which describes what the person is doing in the middle of this clip?",
                      "options": [{"src": " + ".join(srcs), "text": PHRASE[lab]} for lab, srcs in opts.items()]})
json.dump(clips, open(f"results/fusion/{STEM}_clips.json", "w"), indent=1)
subprocess.run([sys.executable, "scripts/claim_review_page.py", f"results/fusion/{STEM}_clips.json",
                f"results/fusion/{STEM}.html", "Which step is it?" if STEM != "fu9_review" else "FU9 — which step is it?",
                "Each clip is 12 s around a moment where two step trackers disagree. Tick every option that "
                "describes what the person does in the middle of the clip (more than one can be right)."], check=True)
