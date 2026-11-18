"""E39: a verb head that has never seen the egg recipes (k2/EXPERIMENTS.md E39). No VLM, no API.

Train: 1 fps features (data/emb1/{enc}/) of CaptainCook4D recordings outside Scrambled Eggs and Herb
Omelet; label per second = verb family of the active step (e31_recall.verb_family of the step's verb),
`none` outside steps, `other` for verbs outside the families. Primary: persons not in dev (3, 4, 6);
secondary: all persons. Test: the 14 dev videos, in-step seconds, as E37b (e37_verb_head.label_at).
Writes results/e39_cross_recipe_head.md, data/e39_verb_hints.json (top-3 per second, E39c) and
data/e39_family_post/{enc}/{video}.npz (per-second family posteriors, FU9b).
Usage: uv run python scripts/e39_cross_recipe_head.py [encoder]
"""
import collections
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import verb_family  # noqa: E402
from e37_verb_head import label_at, videos, windows  # noqa: E402

ENC = sys.argv[1] if len(sys.argv) > 1 else "eupe_vitb16"
DEV_PERSONS = {3, 4, 6}
EGGS = {"Scrambled Eggs", "Herb Omelet with Fried Tomatoes"}
ann = json.loads(Path("data/datasets/captaincook4d/annotations/complete_step_annotations.json").read_text())


def train_set(exclude_dev_persons):
    X, y, n_rec, recipes = [], [], 0, collections.Counter()
    for rid, rec in ann.items():
        if rec["activity_name"] in EGGS or (exclude_dev_persons and rec["person_id"] in DEV_PERSONS):
            continue
        f = Path(f"data/emb1/{ENC}/{rid}.npz")
        if not f.exists():
            continue
        z = np.load(f)
        t, e = z["t"], z["e"].astype(np.float32)
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
        steps = [(s["start_time"], s["end_time"], s["description"]) for s in rec["steps"] if s["start_time"] >= 0]
        lab = []
        for ti in t:
            on = [d for a, b, d in steps if a <= ti < b]
            lab.append((verb_family(on[0].split("-")[0]) or verb_family(on[0]) or "other") if on else "none")
        X.append(e)
        y += lab
        n_rec += 1
        recipes[rec["activity_name"]] += 1
    return np.concatenate(X), np.array(y), n_rec, recipes


def main():
    test = {v: windows(ENC, v, 1, "concat") for v in videos}
    L = [f"# E39 — verb head trained without the egg recipes ({ENC})", "",
         "Test: 14 dev videos, in-step seconds (as E37b). E37b in-recipe head (EUPE): top-1 49 %, top-3 81 %; "
         "always 'heat' 32 %; three commonest 77 %.", "",
         "| Training set | recordings | recipes | seconds | top-1 | top-3 | rule (≥ 40 % / ≥ 80 %) |", "|---|---|---|---|---|---|---|"]
    keep = None
    for name, excl in (("other recipes, no dev person (primary)", True), ("other recipes, all persons", False)):
        X, y, n, rec = train_set(excl)
        sc = StandardScaler().fit(X)
        clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(X), y)
        h1 = h3 = m = 0
        per = collections.Counter()
        tot = collections.Counter()
        post = {}
        for v, (Xt, yt, ts) in test.items():
            P = clf.predict_proba(sc.transform(Xt))
            post[v] = (ts, P)
            for p, g in zip(P, yt):
                if g in ("none", "other"):
                    continue
                order = [c for c in clf.classes_[np.argsort(-p)] if c not in ("none", "other")]
                m += 1
                tot[g] += 1
                h1 += order[0] == g
                h3 += g in order[:3]
                per[g] += order[0] == g
        ok = h1 / m >= 0.40 and h3 / m >= 0.80
        L.append(f"| {name} | {n} | {len(rec)} | {len(y)} | {h1 / m:.0%} | {h3 / m:.0%} | {'met' if ok else 'not met'} |")
        L.append("|   per family (top-1) | " + ", ".join(f"{g} {per[g] / tot[g]:.0%} ({tot[g]})" for g in sorted(tot))
                 + " | | | | | |")
        if keep is None:
            keep = (clf, post)
    clf, post = keep  # the primary head feeds E39c and FU9b
    hints, d = {}, Path(f"data/e39_family_post/{ENC}")
    d.mkdir(parents=True, exist_ok=True)
    for v, (ts, P) in post.items():
        hints[v] = [[float(t), [c for c in clf.classes_[np.argsort(-p)] if c != "other"][:3]] for t, p in zip(ts, P)]
        np.savez(d / f"{v}.npz", t=ts, P=P, classes=np.array(clf.classes_))
    Path("data/e39_verb_hints.json").write_text(json.dumps(hints))
    Path(f"results/e39_cross_recipe_head_{ENC}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
