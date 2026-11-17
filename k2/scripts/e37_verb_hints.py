"""E37c: per-second verb suggestions for the observer, from the E37b head (no VLM, no API).

For each dev video, a head trained on the OTHER 13 videos (leave one video out, as E37b) on
EUPE ViT-B/16 1 fps features (K2's light model, Notes/19) predicts the top-3 verb families every
second; "none" (outside any step) is a class too. Writes data/e37_verb_hints.json:
{video: [[t, [verb, verb, verb]], ...]}. The observer variant `verb_hint` shows the top-3 at
the call's time (nearest earlier second).
Usage: uv run python scripts/e37_verb_hints.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, "scripts")
from e37_verb_head import label_at, videos, windows  # noqa: E402

ENC = "eupe_vitb16"
WORDS = {"cut": "cutting", "add": "adding", "heat": "cooking", "mix": "stirring",
         "crack": "cracking", "peel": "peeling", "take": "taking", "stop": "stopping",
         "none": "other", "other": "other"}
data = {v: windows(ENC, v, 1, "concat") for v in videos}
out, hit3 = {}, []
for test in videos:
    Xtr = np.concatenate([data[v][0] for v in videos if v != test])
    ytr = np.concatenate([data[v][1] for v in videos if v != test])
    sc = StandardScaler().fit(Xtr)
    clf = LogisticRegression(max_iter=300, C=0.05, class_weight="balanced").fit(sc.transform(Xtr), ytr)
    X, y, ts = data[test]
    P = clf.predict_proba(sc.transform(X))
    rows = []
    for t, p, yt in zip(ts, P, y):
        top = [c for c in clf.classes_[np.argsort(-p)] if c != "other"][:3]
        rows.append([t, top])
        if yt not in ("none", "other"):
            hit3.append(yt in top)
    out[test] = rows
    print(test, len(rows), flush=True)
Path("data/e37_verb_hints.json").write_text(json.dumps(out))
print(f"top-3 holds the gold family in {np.mean(hit3):.0%} of {len(hit3)} in-step seconds")
