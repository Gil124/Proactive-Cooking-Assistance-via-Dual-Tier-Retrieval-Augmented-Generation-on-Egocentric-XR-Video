"""E150: *now* by rule, reading the fine log 4 s later than the asked time (k2/EXPERIMENTS.md E150). No API; the judge
is the local 9B (K2_READER), as E102.

E100c's log is decoded with a trailing 9 s average (this second and the 8 before it), which delays each change by ~4 s.
Rule, fixed: E102's rule at t + SHIFT (SHIFT = 4 s, half the trailing window), i.e. the log moved 4 s earlier; else the
reader's answer on `e100c_fine`, as E102. The answer needs the log 4 s past the asked time (a memory question; asked
live, the answer is 4 s late). Compared with E102's rule (its stored answers and 9B judgements,
data/runs/e102_now_rule.json); paired video bootstrap (10,000 resamples, seed 0). Objective companion: exact sub-step.
Writes results/understanding/e150_now_shift.md and data/runs/e150_now_shift.json.
E167: E150_MODE=gapnext: no shift; at a time between segments, the next segment if it starts within 12 s (outputs …_gapnext).
Usage: [E150_MODE=gapnext] uv run python scripts/e150_now_shift.py [--dry | --stub]   (--dry: no judge; --stub: a fake judge, CPU only)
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
from e102_now_rule import rule  # noqa: E402
from k2_bench.understanding import clean, questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
SHIFT = 4.0
GAPNEXT = os.environ.get("E150_MODE") == "gapnext"  # E167: in a gap, the next segment if it starts within 12 s; no shift
REACH = 12
EXP = "E167" if GAPNEXT else "E150"
SUF = "_gapnext" if GAPNEXT else ""


def rule2(segs, t):
    """E167: E102's rule, except at a time between segments: the next segment if it starts within REACH s."""
    if not any(s["t_start"] <= t < s["t_end"] for s in segs):
        nxt = [s for s in segs if t < s["t_start"] <= t + REACH]
        if nxt:
            return str(min(nxt, key=lambda s: s["t_start"])["text"])
    return rule(segs, t)


def main(dry, stub):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in DEV]
    e102 = json.load(open(RUNS / "e102_now_rule.json"))
    ref = {v: json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json")) for v in DEV}
    ans, fell, exact, ex0, changed = {v: {} for v in DEV}, 0, 0, 0, 0
    for q in qs:
        a, a0 = (rule2(logs[q["video"]], q["t"]) if GAPNEXT else rule(logs[q["video"]], q["t"] + SHIFT)), rule(logs[q["video"]], q["t"])
        exact += a is not None and clean(a) == clean(q["gold"])
        ex0 += a0 is not None and clean(a0) == clean(q["gold"])
        changed += a != a0
        if a is None:
            fell += 1
            a = str((ref[q["video"]]["answers"].get(q["qid"]) or {}).get("answer", "unknown"))
        ans[q["video"]][q["qid"]] = {"answer": a}
    n = len(qs)
    print(f"{n} now questions; shift changed {changed}; fell back {fell}; exact {exact / n:.1%} (E102's rule {ex0 / n:.1%})")
    if dry:
        return
    if stub:
        judged = {v: {q: {"qid": q, "correct": True} for q in ans[v]} for v in DEV}
    else:
        from k2_bench.understanding import JUDGE, _chat, parse_json_list
        judged = {}
        for v in DEV:
            items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {ans[v][q['qid']]['answer']}" for q in qs if q["video"] == v)
            judged[v] = {j.get("qid"): j for j in parse_json_list(_chat(JUDGE.format(items=items)))}
    Path(RUNS / f"e150_now_shift{SUF}.json").write_text(json.dumps({"answers": ans, "judged": judged}, indent=1))
    from e94_frames import _now
    res = {"shift": {v: {"answers": ans[v], "judged": judged[v]} for v in DEV},
           "e102": {v: {"answers": e102["answers"][v], "judged": e102["judged"][v]} for v in DEV}}
    full = {k: summarise(qs, res[k])["now"] or 0.0 for k in res}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([_now(qs, res["shift"], p, summarise) - _now(qs, res["e102"], p, summarise) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    df = full["shift"] - full["e102"]
    L = [("# E167 — *now* by rule, the next segment for times in a gap (≤ 12 s before it)" if GAPNEXT else "# E150 — *now* by rule, the fine log read 4 s after the asked time (the trailing average's delay)"), "",
         f"{n} *now* questions, {len(DEV)} dev videos; scored by the 9B judge (model-judged). The shift changed {changed} answers; "
         f"fell back to the reader for {fell}. Objective companion: exact sub-step {exact} / {n} ({exact / n:.1%}) vs E102's rule "
         f"{ex0} / {n} ({ex0 / n:.1%}).", "",
         "| Answer | *now* (judged) |", "|---|---|",
         f"| {'gap → next segment (E167)' if GAPNEXT else f'rule at t + {SHIFT:.0f} s (E150)'} | {full['shift']:.1%} |", f"| rule at t (E102, stored) | {full['e102']:.1%} |", "",
         f"{EXP} − E102: {df * 100:+.1f} (95 % interval, videos resampled: {lo * 100:+.1f} … {hi * 100:+.1f}).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before; E150's): adopt it if shift − E102 ≥ +4 points with the interval excluding 0 "
         f"and the exact sub-step share not lower: {'met' if df >= 0.04 and lo > 0 and exact >= ex0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e150_now_shift{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
