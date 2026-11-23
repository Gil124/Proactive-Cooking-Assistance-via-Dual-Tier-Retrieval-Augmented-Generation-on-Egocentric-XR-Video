"""E124: does E102's *now* gain survive a reworded judge? (k2/EXPERIMENTS.md E124). No API; local judge (K2_READER).

As E102b (scripts/e102b_judge.py), but the judge is the 9B of every *now* score and only its instructions are reworded
(JUDGE_PARA below, fixed before running; the ITEMS block and the reply template verbatim). The rule's answers
(data/runs/e102_now_rule.json) and the 9B reader's on `e100c_fine` are re-judged per video, one call per answer set.
Paired video bootstrap (10,000 resamples, seed 0). Writes results/understanding/e124_judge_wording.md and
data/runs/e124_judge_wording.json. `--stub` scores E102's own judgements in both slots (scorer check; no model).
Usage: K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e124_judge_wording.py [--stub]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e94_frames import _now  # noqa: E402
from k2_bench.understanding import _chat, parse_json_list, questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
JUDGE_PARA = """A human annotator wrote a GOLD description of what the person in a cooking video is doing. Rate each \
ANSWER by how closely it agrees with that GOLD description.

2 = it names the same action and the same food or object (other words for them, or more detail, are fine)
1 = it gets only the action or only the food/object right, or it is right but far less specific than the gold
0 = it is wrong, or it says "unknown"

ITEMS
{items}

Reply with a JSON list only: [{{"qid": "...", "score": 0|1|2, "why": "<a few words>"}}]"""


def main(stub):
    old = json.load(open(RUNS / "e102_now_rule.json"))["judged"] if stub else None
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
            res[k][v] = {"answers": A[v], "judged": old[v] if stub and k == "rule" else
                         json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json"))["judged"] if stub else
                         {j.get("qid"): j for j in parse_json_list(_chat(JUDGE_PARA.format(items=items)))}}
    stub or Path(RUNS / "e124_judge_wording.json").write_text(json.dumps({k: {v: r["judged"] for v, r in x.items()} for k, x in res.items()}, indent=1))
    full = {k: summarise(qs, res[k])["now"] or 0.0 for k in res}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    d = np.array([_now(qs, res["rule"], p, summarise) - _now(qs, res["reader on e100c_fine"], p, summarise) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    diff = full["rule"] - full["reader on e100c_fine"]
    L = ["# E124 — E102's *now* answers re-judged by the 9B under reworded judge instructions" + (" (STUB: E102's own judgements)" if stub else ""), "",
         f"{len(qs)} *now* questions; judge: the model in K2_READER, `JUDGE_PARA` (model-judged). E102 under the original wording: "
         "rule 62.4 %, reader on e100c_fine 31.4 %, +31.1.", "",
         "| Answer | *now* (this judge) |", "|---|---|"] + [f"| {k} | {full[k]:.1%} |" for k in res]
    L += ["", f"Rule − reader: {diff * 100:+.1f}, 95 % interval {lo * 100:+.1f} … {hi * 100:+.1f}.", "",
          f"Rule (EXPERIMENTS.md E124, fixed before): the gain survives the reworded judge if rule − reader ≥ +4 points with the "
          f"interval excluding 0: {'met' if diff >= 0.04 and lo > 0 else 'not met'}."]
    (Path("results/understanding/e124_judge_wording_stub.md") if stub else Path("results/understanding/e124_judge_wording.md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--stub" in sys.argv)
