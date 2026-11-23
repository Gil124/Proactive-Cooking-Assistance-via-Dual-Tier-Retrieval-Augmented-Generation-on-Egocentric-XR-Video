"""E137: *order* by rule from the live fine log (k2/EXPERIMENTS.md E137). CPU; no new calls. No API.

K2 v4 answers "Which happened first? A: "<a>" or B: "<b>"" with the 9B reader on `e100c_fine`. Here, when the live fine
log (E100c's) has both steps, the answer is the one whose first segment starts earlier; otherwise the reader's answer.
Only *order* answers change. Scored as the benchmark (`score_one`); paired video bootstrap (10,000, seed 0) against the
reader. Writes results/understanding/e137_order_rule.md.
Usage: uv run python scripts/e137_order_rule.py
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402


def main():
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok_r, ok_u, used = {}, {}, 0
    for q in qs:
        a, b = re.search(r'A: "(.+?)" or B: "(.+?)"', q["question"]).groups()
        first = {}
        for k, st in (("A", a), ("B", b)):
            segs = [s["t_start"] for s in logs[q["video"]] if s["text"] == st]
            if segs:
                first[k] = min(segs)
        ra = rd[q["video"]]["answers"].get(q["qid"])
        ua = {"choice": min(first, key=first.get)} if len(first) == 2 and first["A"] != first["B"] else ra
        used += ua is not ra
        ok_r[q["qid"]] = float(score_one(q, ra, None) or 0)
        ok_u[q["qid"]] = float(score_one(q, ua, None) or 0)
    per = {v: [(ok_u[q["qid"]], ok_r[q["qid"]]) for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([np.mean([x - y for v in p for x, y in per[v]]) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    U, R = np.mean(list(ok_u.values())), np.mean(list(ok_r.values()))
    agree = [ok_u[q["qid"]] for q in qs if ok_u[q["qid"]] != ok_r[q["qid"]]]
    L = ["# E137 — *order* by rule from the live fine log (earlier first segment)", "",
         f"{len(qs)} *order* questions, {len(DEV)} dev videos; the log has both steps for {used}. Objective.", "",
         "| Answer | order correct |", "|---|---|", f"| rule, else reader (E137) | {U:.1%} |", f"| reader (K2 v4) | {R:.1%} |", "",
         f"Rule − reader: {(U - R) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled); "
         f"{len(agree)} answers differ in correctness, the rule right on {int(sum(agree))}.", "",
         f"Rule (EXPERIMENTS.md E137, fixed before): order by rule helps if rule − reader is ≥ +3 points with the interval excluding 0: "
         f"{'met' if U - R >= 0.03 and lo > 0 else 'not met'}."]
    Path("results/understanding/e137_order_rule.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
