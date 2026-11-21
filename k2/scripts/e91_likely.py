"""E91: does K2's memory carry presence / error signal the yes/no answer hides? (k2/EXPERIMENTS.md E91). CPU, no reads.

From the likelihood read (`.Lqwen359bmlx4bitsp`, K2_LIKELY=1): AUROC of the 0-100 likelihood against the gold yes/no
(missing likelihood -> 0 if the choice is "no", 100 if "yes"), and balanced accuracy with the threshold chosen on the other
13 videos (leave one video out), against E84's yes/no read (`.Lqwen359bmlx4bits`). 2,000 resamples of the 14 videos
(seed 0). Writes results/understanding/e91_likely.md.
Usage: uv run python scripts/e91_likely.py
"""
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score

M = "qwen35_4b_mlx4"
RUNS = ("e70_dense_step", "dev38_clean")
THR = np.arange(0, 101, 5)


def rows(run, slug, typ):
    qs = [json.loads(x) for x in open("results/understanding/questions_dev.jsonl")]
    out = []
    for v in dict.fromkeys(q["video"] for q in qs):
        f = Path(f"data/runs/{run}/{M}/{v}.understanding.L{slug}.json")
        a = json.loads(f.read_text())["answers"]
        for q in (q for q in qs if q["video"] == v and q["type"] == typ):
            x = a.get(q["qid"]) or {}
            ch = str(x.get("choice") or x.get("answer") or "").strip().lower()
            try:
                p = float(x.get("likelihood"))
            except (TypeError, ValueError):
                p = 100.0 if ch.startswith("yes") else 0.0
            out.append((v, q["gold"] == "yes", p, ch.startswith("yes")))
    return out


def bal(y, s):
    y, s = np.asarray(y, bool), np.asarray(s, bool)
    return 0.5 * (s[y].mean() + (~s[~y]).mean()) if y.any() and (~y).any() else np.nan


def lovo(R):
    vids = sorted({r[0] for r in R})
    pred = {}
    for v in vids:
        tr = [r for r in R if r[0] != v]
        t = max(THR, key=lambda t: (bal([r[1] for r in tr], [r[2] >= t for r in tr]), -abs(t - 50)))
        pred.update({i: R[i][2] >= t for i in range(len(R)) if R[i][0] == v})
    return np.array([pred[i] for i in range(len(R))])


def main():
    L = ["# E91 — likelihood read for presence and error questions (9B, one question per call, full log)", "",
         "AUROC of the 0–100 likelihood vs gold; balanced accuracy at the threshold chosen on the other 13 videos, "
         "against E84's yes/no answers on the same questions. 95 % intervals: 2,000 resamples of the 14 videos (seed 0).", "",
         "| Memory | Type | AUROC (95 %) | balanced acc., likelihood LOVO | E84 yes/no | difference (95 %) | robust |",
         "|---|---|---|---|---|---|---|"]
    rng = np.random.default_rng(0)
    for run in RUNS:
        for typ in ("presence", "error"):
            R = rows(run, "qwen359bmlx4bitsp", typ)
            B = rows(run, "qwen359bmlx4bits", typ)
            y, p, lo_pred = np.array([r[1] for r in R]), np.array([r[2] for r in R]), lovo(R)
            yb, sb = np.array([r[1] for r in B]), np.array([r[3] for r in B])
            vids = sorted({r[0] for r in R})
            vi, vb = np.array([r[0] for r in R]), np.array([r[0] for r in B])
            auc, dif = [], []
            for _ in range(2000):
                pick = rng.choice(vids, len(vids))
                ia = np.concatenate([np.where(vi == v)[0] for v in pick])
                ib = np.concatenate([np.where(vb == v)[0] for v in pick])
                if len(set(y[ia])) == 2:
                    auc.append(roc_auc_score(y[ia], p[ia]))
                dif.append(bal(y[ia], lo_pred[ia]) - bal(yb[ib], sb[ib]))
            A, D = roc_auc_score(y, p), bal(y, lo_pred) - bal(yb, sb)
            (a0, a1), (d0, d1) = np.nanpercentile(auc, [2.5, 97.5]), np.nanpercentile(dif, [2.5, 97.5])
            L.append(f"| {run} | {typ} | {A:.2f} ({a0:.2f} … {a1:.2f}) | {bal(y, lo_pred):.1%} | {bal(yb, sb):.1%} | "
                     f"{D * 100:+.1f} ({d0 * 100:+.1f} … {d1 * 100:+.1f}) | {'yes' if d0 > 0 or d1 < 0 else 'no'} |")
    L += ["", "Rule (EXPERIMENTS.md E91, fixed before): (i) presence signal if AUROC ≥ 0.65 with the interval's lower bound "
          "> 0.5 on e70_dense_step; (ii) adopt the likelihood read for presence if its LOVO balanced accuracy − E84's > 0 "
          "with the interval excluding 0. Error reported the same way."]
    Path("results/understanding/e91_likely.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
