"""E42 control (post hoc, recorded as such): is the probe reading truth or just the note's words?
Same probe, same folds, on (i) a sentence embedding of the line's text (MiniLM, as FU2) and (ii) the
line's first word (verb) one-hot; and the hidden-state probe within frequent verbs only.
Usage: uv run python scripts/e42_text_control.py
"""
import json
import re
import sys

import numpy as np
from sklearn.metrics import roc_auc_score

sys.path.insert(0, "scripts")
import e42_probe as P  # noqa: E402
from sentence_transformers import SentenceTransformer  # noqa: E402

raw = {}
for vid in {m["vid"] for m in P.meta}:
    rows = [json.loads(x) for x in open(f"data/runs/dev38_clean/qwen35_4b_mlx4/{vid}.jsonl")]
    for m in P.meta:
        if m["vid"] == vid:
            raw[(vid, m["row"])] = rows[m["row"]]["obs"]["text"]
st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
for line in ("action", "food"):
    idx, y, g, ok = P.rows(line)
    idx, y, g = idx[ok], y[ok], g[ok]
    txt = [raw[(P.meta[k]["vid"], P.meta[k]["row"])].get(line, "") for k in idx]
    E = st.encode(txt, normalize_embeddings=True)
    first = [re.split(r"[\s:,.]+", t.strip().lower())[0] if t.strip() else "" for t in txt]
    vocab = sorted(set(first))
    W = np.array([[f == w for w in vocab] for f in first], float)
    H = P.Z[f"{line}_16"].astype(np.float32)[idx]
    a = lambda F: roc_auc_score(y, P.lovo(F, y, g))
    print(f"| {line} | text MiniLM {a(E):.2f} | first word {a(W):.2f} | hidden L16 {a(H):.2f} | "
          f"hidden L16 + first word {a(np.hstack([H, W * 10])):.2f} |")
    if line == "action":
        for w in ("holding", "taking", "cutting", "stirring", "putting"):
            m = np.array([f == w for f in first])
            if m.sum() >= 20 and 0 < y[m].sum() < m.sum():
                s = P.lovo(H[m], y[m], g[m])
                print(f"|  within '{w}' | n {m.sum()} wrong {y[m].sum()} | hidden L16 AUROC {roc_auc_score(y[m], s):.2f} |")
        print("first words:", {w: (int(sum(f == w for f in first)), int(sum(y[i] for i, f in enumerate(first) if f == w))) for w in vocab})
