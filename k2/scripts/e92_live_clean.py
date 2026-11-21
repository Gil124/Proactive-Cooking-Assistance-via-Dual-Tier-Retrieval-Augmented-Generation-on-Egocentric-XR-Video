"""E92: the live prototype's memory (E75) under the leak-free protocol (k2/EXPERIMENTS.md E92). CPU, no reads.

The reference read since E81 / E88: one question per call (`.Lqwen359bmlx4bits`), with E88's "never unknown" read for
`when` questions (`.Lqwen359bmlx4bitsw`) replacing the `when` answers. Live (`e75_live`) vs offline sparse + steps
(`e70_trig_step`) on E75's four videos; per video too. Writes results/understanding/e92_compare.md.
Usage: uv run python scripts/e92_live_clean.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
VIDS = ("22_30", "22_41", "22_37", "22_26")
ARMS = {"live prototype (E75)": "e75_live", "offline sparse + steps (E70)": "e70_trig_step"}
KEYS = ("understanding", "now", "when_10s", "order", "presence", "error")


def merged(run, v):
    r = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bits.json"))
    w = json.load(open(RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bitsw.json"))
    return {"answers": {**r["answers"], **w["answers"]}, "judged": r["judged"]}


def main():
    qs = [q for q in questions("dev") if q["video"] in VIDS]
    L = ["# E92 — live prototype memory vs offline simulation, leak-free protocol", "",
         f"Videos: {', '.join(VIDS)} ({len(qs)} questions); 9B reader, one question per call, `when` with E88's "
         "\"never unknown\" instruction.", "",
         "| Memory | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    tot = {}
    for name, run in ARMS.items():
        s = summarise(qs, {v: merged(run, v) for v in VIDS})
        tot[run] = s["understanding"]
        L.append(f"| {name} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in KEYS) + " |")
    L += ["", "| Video | live | offline | difference |", "|---|---|---|---|"]
    for v in VIDS:
        q1 = [q for q in qs if q["video"] == v]
        a, b = (summarise(q1, {v: merged(r, v)})["understanding"] for r in ARMS.values())
        L.append(f"| {v} | {a:.1%} | {b:.1%} | {(a - b) * 100:+.1f} |")
    ok = tot["e75_live"] >= tot["e70_trig_step"] - 0.08
    L += ["", f"Rule (EXPERIMENTS.md E92, fixed before): live ≥ offline − 8 points pooled: {'met' if ok else 'not met'} "
          f"({(tot['e75_live'] - tot['e70_trig_step']) * 100:+.1f})."]
    Path("results/understanding/e92_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
