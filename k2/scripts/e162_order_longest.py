"""E162: *order* with logged steps dated by their longest segment (k2/EXPERIMENTS.md E162). CPU; no new calls. No API.

(a) E158 (wording 1: its retrieved looks for the missing steps) with a logged step dated by the start of its longest
segment instead of its first. (b) Also the questions with both steps in the log, answered by their longest segments'
order (E158 leaves these to the reader). Accuracy over all 112 *order* questions; paired video bootstrap (10,000, seed 0)
against E158. Writes results/understanding/e162_order_longest.md.
Usage: uv run python scripts/e162_order_longest.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS = Path("data/runs")


def main(choices=False):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    first, longest = {}, {}
    for v in DEV:
        for s in sorted(logs[v], key=lambda s: s["t_start"]):
            first.setdefault((v, s["text"]), int(s["t_start"]))
            k = (v, s["text"])
            if k not in longest or s["t_end"] - s["t_start"] > longest[k][1]:
                longest[k] = (int(s["t_start"]), s["t_end"] - s["t_start"])
    longest = {k: t for k, (t, _) in longest.items()}
    said = json.loads((RUNS / "e158_order_retrieve.json").read_text())
    items = [{"qid": k, "video": k.split("|", 1)[0]} for k in said]
    wins = r54.retrieved(items, {i["qid"]: i["qid"].split("|", 1)[1] for i in items}, False)
    found = {}
    for i in items:
        yes = [w[0] for w, s in zip(wins[i["qid"]], said[i["qid"]]) if s.lower().startswith("yes")]
        if yes:
            found[tuple(i["qid"].split("|", 1))] = min(yes)
    rd = {v: merged("e100c_fine", v) for v in DEV}

    def answer(q, logged, both):
        x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
        r = score_one(q, rd[q["video"]]["answers"].get(q["qid"]) or {}, None) or 0
        inlog = (q["video"], x) in logged and (q["video"], y) in logged
        if inlog and not both:
            return r
        tx, ty = [logged.get((q["video"], s), found.get((q["video"], s))) for s in (x, y)]
        if tx is None or ty is None or tx == ty:
            return r
        c = "A" if tx < ty else "B"
        return score_one(q, {"answer": c, "choice": c}, None) or 0
    if choices:  # E163: qid → "A" / "B" where E162b answers by the dates (else the reader stands)
        out = {}
        for q in qs:
            x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
            tx, ty = [longest.get((q["video"], s), found.get((q["video"], s))) for s in (x, y)]
            if tx is not None and ty is not None and tx != ty:
                out[q["qid"]] = "A" if tx < ty else "B"
        return out
    arms = {"E158 (first segments)": (first, False), "E162a (longest segments)": (longest, False),
            "E162b (longest, both-logged questions too)": (longest, True)}
    ok = {k: {q["qid"]: answer(q, *a) for q in qs} for k, a in arms.items()}
    ok["reader"] = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]) or {}, None) or 0 for q in qs}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)

    def boot(a, b):
        per = {v: [ok[a][q["qid"]] - ok[b][q["qid"]] for q in qs if q["video"] == v] for v in DEV}
        d = np.array([np.mean([x for v in p for x in per[v]]) for p in picks])
        return np.mean(list(ok[a].values())) - np.mean(list(ok[b].values())), *np.percentile(d, [2.5, 97.5])
    L = ["# E162 — *order* with logged steps dated by their longest segment", "",
         f"{len(qs)} *order* questions, {len(DEV)} dev videos; missing steps dated by E158's retrieved looks (wording 1). Objective.", "",
         "| Answers | order accuracy |", "|---|---|"] + [f"| {k} | {np.mean(list(v.values())):.1%} |" for k, v in ok.items()]
    res = {}
    for a in ("E162a (longest segments)", "E162b (longest, both-logged questions too)"):
        res[a] = boot(a, "E158 (first segments)")
        d, lo, hi = res[a]
        L.append(f"\n{a} − E158: {d * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).")
    (da, la, _), (db, lb, _) = res.values()
    L += ["", f"Rule (EXPERIMENTS.md E162, fixed before): (a) longest-segment dating helps if E162a − E158 ≥ +2 points with the interval excluding 0: "
          f"{'met' if da >= 0.02 and la > 0 else 'not met'}; (b) answering both-logged questions too helps if E162b − E158 ≥ +2 points "
          f"with the interval excluding 0: {'met' if db >= 0.02 and lb > 0 else 'not met'}."]
    Path("results/understanding/e162_order_longest.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
