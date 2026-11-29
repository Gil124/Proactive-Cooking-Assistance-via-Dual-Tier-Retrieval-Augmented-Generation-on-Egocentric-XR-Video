"""E191: does a schedule look while things happen? (k2/EXPERIMENTS.md E191). CPU, no model.

Look times only, on the 39 HD-EPIC dev videos: the clock (every 4 s), the gate (E185's data/e185/gate looks: config/gate.yaml
with the 4 s cap, not re-tuned), every 2 s, and a clock with the gate's budget (the gate's mean spacing per video, so the
same number of looks). An action (or a recipe step) is *seen* if a look falls inside [start, end], and *seen early* if a
look falls inside [start, min(end, start + 3 s)]. Units: HD-EPIC narrated actions of the 11 verb classes the observer
maps (E185), split by length (< 2 s, 2 to 5 s, ≥ 5 s), and recipe steps (complete_recipes.json step_times). Per-video
paired differences, bootstrap interval, sign-flip test. Writes results/understanding/e191_look_coverage.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, signflip, videos  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

BANDS = (("< 2 s", 0, 2), ("2 to 5 s", 2, 5), ("≥ 5 s", 5, 1e9))


def seen(looks, a, b, early=False):
    hi = min(b, a + 3) if early else b
    i = np.searchsorted(looks, a)
    return i < len(looks) and looks[i] <= hi


def main():
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [(x["start_timestamp"], x["end_timestamp"]) for x in nar if x["video_id"] == v and x["main_action_classes"]
                and x["main_action_classes"][0][0] in CLASSES] for v in V}
    rec = json.load(open(hd_epic.ANN / "high-level" / "complete_recipes.json"))
    steps = {v: [] for v in V}
    for r in rec.values():
        for c in r["captures"]:
            for segs in c["step_times"].values():
                for s in segs:
                    if s["video"] in steps:
                        steps[s["video"]].append((s["start"], s["end"]))
    sched = {}
    for v in V:
        end = max([b for _, b in acts[v]] + [b for _, b in steps[v]] + [4.0])
        g = np.array(sorted(json.load(open(OUT / "gate" / f"{v}.json"))["looks"]))
        gap = end / max(len(g), 1)
        sched[v] = {"clock (every 4 s)": np.arange(0, end + 4, 4.0), "gate": g, "every 2 s": np.arange(0, end + 2, 2.0),
                    "clock, gate's budget": np.arange(0, end + gap, gap)}
    names = list(sched[V[0]])
    units = [(f"actions {n}", {v: [(a, b) for a, b in acts[v] if lo <= b - a < hi] for v in V}) for n, lo, hi in BANDS]
    units = [("actions, all", acts)] + units + [("recipe steps", steps)]
    L = ["# E191: does a schedule look while things happen? (HD-EPIC, 39 dev videos, look times only)", "",
         "Seen = a look inside the action; seen early = a look inside its first 3 s. Objective, no model.", "",
         "| Unit | n | " + " | ".join(f"{n}: seen / early" for n in names) + " |", "|---|---|" + "---|" * len(names)]
    per = {}
    for uname, U in units:
        n = sum(len(U[v]) for v in V)
        cells = []
        for s in names:
            k = sum(seen(sched[v][s], a, b) for v in V for a, b in U[v])
            e = sum(seen(sched[v][s], a, b, True) for v in V for a, b in U[v])
            cells.append(f"{100 * k / max(n, 1):.0f} / {100 * e / max(n, 1):.0f} %")
            per[(uname, s)] = {v: np.mean([seen(sched[v][s], a, b) for a, b in U[v]]) for v in V if U[v]}
        L.append(f"| {uname} | {n} | " + " | ".join(cells) + " |")
    looks = {s: np.mean([len(sched[v][s]) for v in V]) for s in names}
    L += ["", "Looks per video (mean): " + ", ".join(f"{s} {looks[s]:.0f}" for s in names), "",
          "Rule (EXPERIMENTS.md E191, fixed before), on actions ≥ 2 s (2 to 5 s and ≥ 5 s pooled) and recipe steps, "
          "share seen per video:",
          "- (a) the gate places its looks better than evenly spaced ones if gate − (clock, gate's budget) has an interval "
          "above 0 on both units;",
          "- (b) the gate's recall is high enough to stand in for the clock if gate − clock (every 4 s) has a lower end "
          "≥ −0.05 on both units."]
    for unit in ("actions ≥ 2 s", "recipe steps"):
        def rate(s):
            if unit == "recipe steps":
                return per[("recipe steps", s)]
            out = {}
            for v in V:
                xs = [seen(sched[v][s], a, b) for a, b in acts[v] if b - a >= 2]
                if xs:
                    out[v] = np.mean(xs)
            return out
        g = rate("gate")
        for ref in ("clock, gate's budget", "clock (every 4 s)"):
            r = rate(ref)
            d = [g[v] - r[v] for v in g if v in r]
            lo, hi = boot(d)
            L.append(f"- {unit}: gate − {ref} {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}, "
                     f"{len(d)} videos")
    Path("results/understanding/e191_look_coverage.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
