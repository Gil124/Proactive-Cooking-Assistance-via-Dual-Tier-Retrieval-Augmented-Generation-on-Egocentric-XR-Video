"""AG07: a timer anchored on the step's first live sighting, stopped by the next step (Notes/26 §4 AG07). CPU.

AG06's instances, truth and margin. Hint at first live start + stated + MARGIN unless a task-graph child of the step
has a live segment starting before then. Writes results/agent/ag07_anchor_timers.md.
Usage (from k2/): uv run python scripts/agent/ag07_anchor_timers.py
"""
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
from ag01_replay import DEV, GOLD, clean, fine_logs, parents  # noqa: E402
from ag06_timers import run, stated  # noqa: E402
from policy import MARGIN  # noqa: E402


def main():
    logs, _ = fine_logs()
    req = parents()["16"]
    rows = []
    for v in [v for v in DEV if v.startswith("16_")]:
        live = [(s["t_start"], s["t_end"], s["text"]) for s in logs[v]]
        gold = [(g["t_start"], g["t_end"], clean(g["source_label"])) for g in GOLD[v]]
        for step in sorted({g[2] for g in gold} | {s[2] for s in live}):
            d = stated(step)
            if d is None:
                continue
            g = run(gold, step)
            over = g is not None and g[1] - g[0] > d + MARGIN
            starts = [s[0] for s in live if s[2] == step]
            hint, t = False, None
            if starts:
                t0 = min(starts)
                due = t0 + d + MARGIN
                kids = [s[0] for s in live if step in req.get(s[2], set()) and t0 < s[0] < due]
                hint, t = not kids, due
            rows.append({"v": v, "step": step, "over": over, "hint": hint,
                         "lag": None if not (hint and over) else t - (g[0] + d + MARGIN)})
    tp = sum(r["hint"] and r["over"] for r in rows)
    nh, no = sum(r["hint"] for r in rows), sum(r["over"] for r in rows)
    prec, rec = tp / max(nh, 1), tp / max(no, 1)
    ok = prec >= 0.7 and rec >= 0.5
    L = ["# AG07: a timer anchored on the step's first live sighting, stopped by the next step", "",
         f"Recipe 16, {len(rows)} timed step instances (AG06's); margin {MARGIN:.0f} s. Objective.", "",
         "| video | step | overrun | hint | hint − gold overrun time (s) |", "|---|---|---|---|---|"]
    for r in rows:
        lag = "" if r["lag"] is None else f"{r['lag']:+.0f}"
        L.append(f"| {r['v']} | {r['step'][:45]} | {'yes' if r['over'] else 'no'} | {'yes' if r['hint'] else 'no'} | {lag} |")
    L += ["", f"Hints {nh}, overruns {no}, both {tp}: precision {prec:.0%}, recall {rec:.0%}.", "",
          f"Rule (Notes/26 AG07, fixed before running; AG06's): precision ≥ 70 % and recall ≥ 50 %: {'met' if ok else 'not met'}."]
    Path("results/agent/ag07_anchor_timers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
