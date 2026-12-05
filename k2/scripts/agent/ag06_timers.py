"""AG06: timer hints from a step's stated duration, driven by the live step log (Notes/26 §4 AG06). CPU.

Recipe 16, dev videos; the steps whose text states a duration. A run of a step = its first segment, extended by later
segments of the same step starting ≤ 5 s after the run's end (live fine log, E100c; gold segments alike). Timer hint
at live start + stated + MARGIN if the live run is still going then. Truth: the gold run is longer than stated + MARGIN.
Writes results/agent/ag06_timers.md.
Usage (from k2/): uv run python scripts/agent/ag06_timers.py
"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
from ag01_replay import DEV, GOLD, clean, fine_logs  # noqa: E402
from policy import MARGIN  # noqa: E402

GAP = 5.0
NUM = {"a": 1, "one": 1, "two": 2, "three": 3}
DUR = re.compile(r"\b(\d+(?:\.\d+)?|one|two|three|a)\s*(minute|min|second|sec)s?\b", re.I)


def stated(step):
    m = DUR.search(step)
    if not m:
        return None
    n = float(NUM.get(m.group(1).lower(), m.group(1)))
    return n * (60 if m.group(2).lower().startswith("min") else 1)


def run(segs, step):
    ss = sorted((s for s in segs if s[2] == step), key=lambda s: s[0])
    if not ss:
        return None
    a, b = ss[0][0], ss[0][1]
    for s in ss[1:]:
        if s[0] <= b + GAP:
            b = max(b, s[1])
    return a, b


def main():
    logs, _ = fine_logs()
    rows = []
    for v in [v for v in DEV if v.startswith("16_")]:
        live = [(s["t_start"], s["t_end"], s["text"]) for s in logs[v]]
        gold = [(g["t_start"], g["t_end"], clean(g["source_label"])) for g in GOLD[v]]
        for step in sorted({g[2] for g in gold} | {s[2] for s in live}):
            d = stated(step)
            if d is None:
                continue
            g, lv = run(gold, step), run(live, step)
            over = g is not None and g[1] - g[0] > d + MARGIN
            hint = lv is not None and lv[1] > lv[0] + d + MARGIN
            rows.append({"v": v, "step": step, "d": d, "gold": g, "live": lv, "over": over, "hint": hint,
                         "dstart": None if g is None or lv is None else lv[0] - g[0],
                         "dhint": None if not (hint and over) else (lv[0] + d + MARGIN) - (g[0] + d + MARGIN)})
    tp = sum(r["hint"] and r["over"] for r in rows)
    nh, no = sum(r["hint"] for r in rows), sum(r["over"] for r in rows)
    prec, rec = tp / max(nh, 1), tp / max(no, 1)
    ok = prec >= 0.7 and rec >= 0.5
    L = ["# AG06: timer hints from a step's stated duration, driven by the live step log", "",
         f"Recipe 16, {len({r['v'] for r in rows})} dev videos, {len(rows)} timed step instances; margin {MARGIN:.0f} s. Objective (gold segments).", "",
         "| video | step | stated (s) | gold run (s) | live run (s) | live start − gold start (s) | overrun | hint |", "|---|---|---|---|---|---|---|---|"]
    f = lambda x: "absent" if x is None else f"{x[0]:.0f}–{x[1]:.0f} ({x[1] - x[0]:.0f})"  # noqa: E731
    for r in rows:
        ds = "" if r["dstart"] is None else f"{r['dstart']:+.0f}"
        L.append(f"| {r['v']} | {r['step'][:45]} | {r['d']:.0f} | {f(r['gold'])} | {f(r['live'])} | {ds} | "
                 f"{'yes' if r['over'] else 'no'} | {'yes' if r['hint'] else 'no'} |")
    ds = [abs(r["dstart"]) for r in rows if r["dstart"] is not None]
    L += ["", f"Hints {nh}, overruns {no}, both {tp}: precision {prec:.0%}, recall {rec:.0%}; median |live − gold start| "
          f"{np.median(ds) if ds else float('nan'):.0f} s.", "",
          f"Rule (Notes/26 AG06, fixed before running): precision ≥ 70 % and recall ≥ 50 %: {'met' if ok else 'not met'}."]
    Path("results/agent/ag06_timers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
