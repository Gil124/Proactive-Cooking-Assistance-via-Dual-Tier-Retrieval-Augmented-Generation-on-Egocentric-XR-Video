"""E102b: does E102's *now* gain survive another judge? (k2/EXPERIMENTS.md E102b). No API; local judge (K2_READER).

The rule's answers (data/runs/e102_now_rule.json) and the 9B reader's on `e100c_fine` are re-judged by the judge in
K2_READER (the 4B), with E102's protocol: `JUDGE`, per video, one call per answer set. Paired video bootstrap (10,000
resamples, seed 0). Writes results/understanding/e102b_judge.md and data/runs/e102b_judge.json.
Usage: K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run python scripts/e102b_judge.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e94_frames import _now  # noqa: E402
from k2_bench.understanding import JUDGE, _chat, parse_json_list, questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def main():
    rule = json.load(open(RUNS / "e102_now_rule.json"))["answers"]
    vids = sorted(rule)
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in rule]
    ans = {"rule": rule, "reader on e100c_fine": {v: json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json"))["answers"] for v in vids}}
    res = {}
    for k, A in ans.items():
        res[k] = {}
        for v in vids:
            items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {(A[v].get(q['qid']) or {}).get('answer', 'unknown')}"
                              for q in qs if q["video"] == v)
            res[k][v] = {"answers": A[v], "judged": {j.get("qid"): j for j in parse_json_list(_chat(JUDGE.format(items=items)))}}
    Path(RUNS / "e102b_judge.json").write_text(json.dumps({k: {v: r["judged"] for v, r in x.items()} for k, x in res.items()}, indent=1))
    full = {k: summarise(qs, res[k])["now"] or 0.0 for k in res}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    d = np.array([_now(qs, res["rule"], p, summarise) - _now(qs, res["reader on e100c_fine"], p, summarise) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    diff = full["rule"] - full["reader on e100c_fine"]
    L = ["# E102b — E102's *now* answers re-judged by another judge", "", f"{len(qs)} *now* questions; judge: the model in K2_READER.", "",
         "| Answer | *now* (this judge) |", "|---|---|"] + [f"| {k} | {full[k]:.1%} |" for k in res]
    L += ["", f"Rule − reader: {diff * 100:+.1f}, 95 % interval {lo * 100:+.1f} … {hi * 100:+.1f}.", "",
          f"Rule (EXPERIMENTS.md E102b, fixed before): the gain survives the other judge if rule − reader ≥ +4 points with the "
          f"interval excluding 0: {'met' if diff >= 0.04 and lo > 0 else 'not met'}."]
    Path("results/understanding/e102b_judge.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
