"""E99: *when* answered from the step log by rule, no reader (k2/EXPERIMENTS.md E99). CPU.

The question's quoted step is matched to the step log's 7 phrases (e75_live_memory.PHRASE) by MiniLM cosine; the answer
is the start of the first step-log segment with that phrase, else the reader's (never-unknown read, `.Lqwen359bmlx4bitsw`).
Hybrid: the rule only when the cosine ≥ the median over questions. Paired video bootstrap (10,000, seed 0).
Writes results/understanding/e99_when_rule.md.
Usage: uv run python scripts/e99_when_rule.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e75_live_memory import PHRASE  # noqa: E402
from k2_bench.understanding import _embed, parse_mmss, questions  # noqa: E402

RUNS, M, TOL = Path("data/runs"), "qwen35_4b_mlx4", 10.0
MEMS = ("e70_trig_step", "e93_live", "e70_dense_step")


def main():
    qs = [q for q in questions("dev") if q["type"] == "when"]
    vids = sorted({q["video"] for q in qs})
    phr = list(PHRASE.values())
    step = [re.search(r'"(.+)"', q["question"])[1] for q in qs]
    S = _embed(step) @ _embed(phr).T
    best, cos = S.argmax(1), S.max(1)
    med = float(np.median(cos))
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    L = ["# E99 — *when* from the step log by rule (MiniLM match of the asked step to the 7 step phrases)", "",
         f"{len(qs)} *when* questions; hybrid threshold = median cosine {med:.2f}. Within ±{TOL:.0f} s of the gold start (objective).", "",
         "| Memory | reader | rule | hybrid | rule answered from the step log | rule − reader (95 % interval) | hybrid − reader (95 % interval) |",
         "|---|---|---|---|---|---|---|"]
    verdict = None
    for run in MEMS:
        ok = {"reader": [], "rule": [], "hybrid": []}
        used = 0
        for i, q in enumerate(qs):
            mem = json.load(open(RUNS / run / M / f"{q['video']}.memory.json"))
            segs = sorted((s for s in mem["tracks"].get("step", []) if s["text"] == phr[best[i]]), key=lambda s: s["t_start"])
            a = json.load(open(RUNS / run / M / f"{q['video']}.understanding.Lqwen359bmlx4bitsw.json"))["answers"].get(q["qid"]) or {}
            tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
            tu = segs[0]["t_start"] if segs else tr
            used += bool(segs)
            th = tu if segs and cos[i] >= med else tr
            for k, t in (("reader", tr), ("rule", tu), ("hybrid", th)):
                ok[k].append(t is not None and abs(t - q["t"]) <= TOL)
        vi = np.array([vids.index(q["video"]) for q in qs])
        O = {k: np.array(v, float) for k, v in ok.items()}

        def boot(k):
            per = np.array([[O[k][vi == j].sum(), O["reader"][vi == j].sum(), (vi == j).sum()] for j in range(len(vids))])
            idx = np.array([[vids.index(v) for v in p] for p in picks])
            d = per[idx, 0].sum(1) / per[idx, 2].sum(1) - per[idx, 1].sum(1) / per[idx, 2].sum(1)
            return np.percentile(d, [2.5, 97.5])
        cells = []
        for k in ("rule", "hybrid"):
            lo, hi = boot(k)
            cells.append(f"{(O[k].mean() - O['reader'].mean()) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f})")
            if run == "e70_trig_step" and k == "rule":
                verdict = (O[k].mean() - O["reader"].mean(), lo, hi)
        L.append(f"| {run} | {O['reader'].mean():.1%} | {O['rule'].mean():.1%} | {O['hybrid'].mean():.1%} | {used} / {len(qs)} | "
                 + " | ".join(cells) + " |")
    L += ["", "Matched phrase per asked step (cosine), for reading:", ""]
    L += [f"- {s} → {phr[b]} ({c:.2f})" for s, b, c in sorted(zip(step, best, cos), key=lambda x: -x[2])[:: max(1, len(qs) // 15)]]
    d, lo, hi = verdict
    L += ["", f"Rule (EXPERIMENTS.md E99, fixed before): adopt the rule for *when* if, on `e70_trig_step`, rule − reader ≥ +4 points "
          f"with the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e99_when_rule.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
