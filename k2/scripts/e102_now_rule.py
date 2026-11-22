"""E102: *now* by rule from the fine (sub-step) step log, no reader (k2/EXPERIMENTS.md E102). No API; the judge is the
local 9B (K2_READER), as every *now* score.

The log is E100c's (three fused heads, trailing 9 s average: the live prototype's). Rule, fixed: at the asked time t, the
text of the fine segment whose range contains t, else of the last segment that ended before t; if there is none, the
reader's answer on `e100c_fine`. The 9B judge scores the rule's answers per video in one call, as the reference reads do
(`JUDGE` in src/k2_bench/understanding.py). Compared with the reader on `e100c_fine` (primary) and on `e93_live`;
paired video bootstrap (10,000 resamples, seed 0). Objective companion: the rule's segment text equals the gold sub-step.
Writes results/understanding/e102_now_rule.md (and data/runs/e102_now_rule.json, the answers and judgements).
Usage: uv run python scripts/e102_now_rule.py [--dry]   (--dry: no judge; CPU only)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e100_fine_steps import DEV, fine_logs  # noqa: E402
from k2_bench.understanding import clean, questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
READ = ("e100c_fine", "e93_live")


def rule(segs, t):
    inside = [s for s in segs if s["t_start"] <= t < s["t_end"]]
    if inside:
        return str(inside[-1]["text"])
    before = [s for s in segs if s["t_end"] <= t]
    return str(before[-1]["text"]) if before else None


def main(dry):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in DEV]
    ref = {r: {v: json.load(open(RUNS / r / M / f"{v}.understanding.Lqwen359bmlx4bits.json")) for v in DEV}
           for r in READ if (RUNS / r / M / f"{DEV[0]}.understanding.Lqwen359bmlx4bits.json").exists()}
    ans, fell, exact = {v: {} for v in DEV}, 0, 0
    for q in qs:
        a = rule(logs[q["video"]], q["t"])
        exact += a is not None and clean(a) == clean(q["gold"])
        if a is None:
            fell += 1
            a = str(((ref.get("e100c_fine") or {}).get(q["video"], {}).get("answers", {}).get(q["qid"]) or {}).get("answer", "unknown"))
        ans[q["video"]][q["qid"]] = {"answer": a}
    print(f"{len(qs)} now questions; rule answered {len(qs) - fell}, fell back {fell}; exact sub-step {exact / len(qs):.1%}")
    if dry:
        for q in qs[:5]:
            print(" ", q["qid"], "| gold:", q["gold"], "| rule:", ans[q["video"]][q["qid"]]["answer"])
        return
    from k2_bench.understanding import JUDGE, _chat, parse_json_list
    judged = {}
    for v in DEV:
        items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {ans[v][q['qid']]['answer']}" for q in qs if q["video"] == v)
        judged[v] = {j.get("qid"): j for j in parse_json_list(_chat(JUDGE.format(items=items)))}
    Path(RUNS / "e102_now_rule.json").write_text(json.dumps({"answers": ans, "judged": judged}, indent=1))
    res = {"rule": {v: {"answers": ans[v], "judged": judged[v]} for v in DEV}, **ref}
    sys.path.insert(0, "scripts")
    from e94_frames import _now
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L = ["# E102 — *now* by rule from the fine step log (E100c's: three heads, causal), no reader", "",
         f"{len(qs)} *now* questions, {len(DEV)} dev videos; scored by the 9B judge (model-judged). The rule answered "
         f"{len(qs) - fell}, fell back to the reader on `e100c_fine` for {fell}. Objective companion: the rule's sub-step equals "
         f"the gold one for {exact} of {len(qs)} ({exact / len(qs):.1%}).", "",
         "| Answer | *now* (judged) |", "|---|---|"]
    full = {k: summarise(qs, res[k])["now"] or 0.0 for k in res}
    L += [f"| {k if k == 'rule' else 'reader on ' + k} | {full[k]:.1%} |" for k in res]
    L += ["", "| Rule − reader on | difference | 95 % interval (videos resampled) | excludes 0 |", "|---|---|---|---|"]
    out = {}
    for r in ref:
        d = np.array([_now(qs, res["rule"], p, summarise) - _now(qs, res[r], p, summarise) for p in picks])
        lo, hi = np.percentile(d, [2.5, 97.5])
        out[r] = (full["rule"] - full[r], lo, hi)
        L.append(f"| {r} | {out[r][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    d, lo, hi = out.get("e100c_fine", (0, 0, 0))
    L += ["", f"Rule (EXPERIMENTS.md E102, fixed before): adopt *now* by rule if rule − reader on `e100c_fine` ≥ +4 points with "
          f"the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path("results/understanding/e102_now_rule.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
