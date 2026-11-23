"""E138: the live error look as a majority of its three wordings (k2/EXPERIMENTS.md E138). CPU; no new calls. No API.

E108 (wording 1), E119 (wording 2) and E121 (wording 3) asked the 4B the same error questions over the live log's
first segment of the step. Here the answer is the majority of the three (the first yes / no word of each reply; a reply
with neither counts as no); where the log lacks the step, the 9B reader's answer on `e100c_fine` (as E108). Balanced
accuracy; paired video bootstrap (10,000, seed 0) against the reader and against E108. Writes
results/understanding/e138_error_vote.md.
Usage: uv run python scripts/e138_error_vote.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e107_error_look import bal  # noqa: E402
from e93_compare import merged  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS = Path("data/runs")


def yn(a):
    m = re.match(r"\W*(yes|no)\b", str(a.get("answer") or ""), re.I)
    return m[1].lower() if m else "no"


def main():
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    W = [json.loads((RUNS / f"e107_error_look_log{s}.json").read_text()) for s in ("", "_p2", "_p3")]
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    sc = {}
    for name, f in (("vote", lambda q: {"answer": max(("yes", "no"), key=[yn(w[q["qid"]]) for w in W].count)}),
                    ("E108", lambda q: W[0][q["qid"]]), ("E119", lambda q: W[1][q["qid"]]), ("E121", lambda q: W[2][q["qid"]])):
        sc[name] = {q["qid"]: read[q["qid"]] if W[0][q["qid"]].get("fallback") else score_one(q, f(q), None) for q in qs}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    b = {k: bal(qs, x, vids) for k, x in {**sc, "reader": read}.items()}
    dr = np.percentile([bal(qs, sc["vote"], p) - bal(qs, read, p) for p in picks], [2.5, 97.5])
    d8 = np.percentile([bal(qs, sc["vote"], p) - bal(qs, sc["E108"], p) for p in picks], [2.5, 97.5])
    L = ["# E138 — the live error look as the majority of its three wordings (E108, E119, E121)", "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos; the log lacks the step for "
         f"{sum(bool(W[0][q['qid']].get('fallback')) for q in qs)} (the reader's answer). Objective.", "",
         "| Answers | balanced accuracy |", "|---|---|"] + [f"| {k} | {v:.1%} |" for k, v in b.items()]
    L += ["", f"Vote − reader: {(b['vote'] - b['reader']) * 100:+.1f} ({dr[0] * 100:+.1f} … {dr[1] * 100:+.1f}); vote − E108: "
          f"{(b['vote'] - b['E108']) * 100:+.1f} ({d8[0] * 100:+.1f} … {d8[1] * 100:+.1f}); 95 % intervals, videos resampled.", "",
          f"Rule (EXPERIMENTS.md E138, fixed before): the vote is a wording-robust error look if vote − reader is ≥ +5 points with the "
          f"interval excluding 0: {'met' if b['vote'] - b['reader'] >= 0.05 and dr[0] > 0 else 'not met'}."]
    Path("results/understanding/e138_error_vote.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
