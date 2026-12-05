"""FU18 check (after the rule, disclosed; k2/EXPERIMENTS.md FU18): is part (a), "E207's balanced accuracy above 0.5",
more than what cutting any ±5 s windows would give? FU18's evidence (an action line with a transfer verb naming X), but
the edit cuts windows of the same lengths at random times (each add span circularly shifted by 30 s … T − 30 s, 20
offsets): the detection rate expected if the add moments carried nothing special. Writes results/fusion/fu18_check.md.
Usage: uv run python scripts/fusion/fu18_check.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import fu17_ingredients as f  # noqa: E402

f.MODE["add"] = True


def main():
    C = f.captures()
    L = ["# FU18 check: real add windows cut vs random windows of the same length (after the rule; objective)", "",
         "| Arm | detected, real add windows cut | detected, random windows cut (mean of 20) | real − random, per capture (95 % interval; sign-flip p) |",
         "|---|---|---|---|"]
    for arm, (d, _) in f.ARMS.items():
        logs = {v: [json.loads(x) for x in open(f.OUT / d / f"{v}.jsonl")] for c in C for v in c["videos"]}
        dur = {v: L_[-1]["t"] + 2 for v, L_ in logs.items()}
        rng = np.random.default_rng(0)
        real, rand, diff = 0, 0.0, []
        n_all = 0
        for c in C:
            rows = [(v, r["t"], f.look_words(r)) for v in c["videos"] for r in logs[v]]
            rr = ra = n = 0
            for x in c["ing"]:
                if not x["add"]:
                    continue
                n += 1
                rr += not f.named(rows, x["keys"], x["add"])
                sh = []
                for _ in range(20):
                    drop = []
                    for v, s, e in x["add"]:
                        o = rng.uniform(30, max(dur[v] - 30, 31))
                        s2 = (s + o) % dur[v]
                        drop.append((v, s2, s2 + (e - s)))
                    sh.append(not f.named(rows, x["keys"], drop))
                ra += np.mean(sh)
            if n:
                real, rand, n_all = real + rr, rand + ra, n_all + n
                diff.append((rr - ra) / n)
        lo, hi = f.boot(diff)
        L.append(f"| {arm} | {real} / {n_all} ({real / n_all:.0%}) | {rand:.1f} / {n_all} ({rand / n_all:.0%}) | "
                 f"{np.mean(diff):+.3f} ({lo:+.3f} … {hi:+.3f}; p {f.signflip(diff):.3f}) |")
    L += ["", "If real ≈ random, FU18 (a)'s 0.522 is what cutting any windows does, not evidence that the add moments are seen."]
    Path("results/fusion/fu18_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
