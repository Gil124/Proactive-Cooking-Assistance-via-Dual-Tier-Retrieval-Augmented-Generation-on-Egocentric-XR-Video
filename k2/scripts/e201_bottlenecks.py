"""E201: where K2 loses the actions, stage by stage (k2/EXPERIMENTS.md E201). CPU, diagnostic; re-scores existing runs.

For every narrated action of the 11 verb classes (39 HD-EPIC dev videos) and each run, the first stage that loses it,
at τ = 3 s (an event of the action's class starting within 3 s of the action's start is a hit, as E185):
1. schedule: no look within 3 s of the action's start;
2. observer: looks there, but none names a verb of the action's class;
3. memory: a look there names it, but no event of that class starts within 3 s (merged into an earlier event, or the
   event says another note);
4. hit.
For K2's events (precision side): matched; an action of another class within 3 s (the verb confused); no action of the
11 classes within 3 s (an unnarrated or ongoing activity, or a late repeat). Also the observer's verb against the action
under each look made during an action (per class), and two ceilings at the same looks: every look its own event, and
every look whose verb is right its own event (the observer at perfect recall of the class).
Writes results/understanding/e201_bottlenecks.md.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, VMAP, f1, match, verb_class, videos  # noqa: E402
from e196_min_event import entries  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

TAU = 3.0
STAGES = ("1 schedule: no look within 3 s", "2 observer: no look names the class", "3 memory: named, but no event starts", "4 hit")
RUNS = {"K2 v3 (every 4 s, 3 s minimum)": ("e189_current", 3.0), "dense (every 2 s, no minimum)": ("e189_cached2_2s", 0.0)}


def class_names():
    import csv
    p = hd_epic.ROOT / "annotations" / "narrations-and-action-segments" / "HD_EPIC_verb_classes.csv"
    with open(p) as f:
        return {int(r["id"]): r["key"] for r in csv.DictReader(f)}


def main():
    names = class_names()
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    L = ["# E201: where K2 loses the actions, stage by stage (39 HD-EPIC dev videos, τ = 3 s; objective, diagnostic)", ""]
    for name, (d, min_s) in RUNS.items():
        rows = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V}
        fate, pfate, conf, per = Counter(), Counter(), Counter(), {}
        ceil_all, ceil_right, real = [], [], []
        for v in V:
            ents = entries(rows[v], {r["t"] for r in rows[v]}, min_s)
            E = [(e["t_start"], verb_class(e["text"])) for e in ents]
            E = [(t, c) for t, c in E if c]
            looks = [(r["t"], verb_class(r["text"].get("action", ""))) for r in rows[v] if r["text"].get("action")]
            for a in acts[v]:
                near = [c for t, c in looks if abs(t - a["t"]) <= TAU]
                if any(abs(t - a["t"]) <= TAU and a["c"] in c for t, c in E):
                    f = "4 hit"
                elif not near:
                    f = "1 schedule: no look within 3 s"
                elif not any(a["c"] in c for c in near):
                    f = "2 observer: no look names the class"
                else:
                    f = "3 memory: named, but no event starts"
                fate[f] += 1
                per.setdefault(a["c"], Counter())[f] += 1
            for t, c in E:
                if any(abs(t - a["t"]) <= TAU and a["c"] in c for a in acts[v]):
                    pfate["matched"] += 1
                elif any(abs(t - a["t"]) <= TAU for a in acts[v]):
                    pfate["another class within 3 s (verb confused)"] += 1
                else:
                    pfate["no action of the 11 classes within 3 s"] += 1
            for t, c in looks:  # observer verb vs the action under the look
                under = [a for a in acts[v] if a["t"] <= t <= max(a["e"], a["t"] + 0.5)]
                if under:
                    a = under[-1]
                    conf[(a["c"], "right" if a["c"] in c else ("none of the list" if not c else "other class"))] += 1
            one = [{"t_start": t, "text": r["text"].get("action", "")} for r in rows[v] for t in [r["t"]] if r["text"].get("action")]
            ceil_all.append(match(one, acts[v], TAU))
            right = [x for x in one if any(abs(x["t_start"] - a["t"]) <= TAU and a["c"] in verb_class(x["text"]) for a in acts[v])]
            ceil_right.append(match(right, acts[v], TAU))
            real.append(match(ents, acts[v], TAU))
        n = sum(fate.values())
        L += [f"## {name}", "", f"F1 at 3 s {f1(*np.sum(real, 0)):.3f}. Every look its own event: {f1(*np.sum(ceil_all, 0)):.3f} "
              f"(recall {np.sum(ceil_all, 0)[0] / n:.3f}). Only the right-verb looks as events (the observer's recall ceiling at "
              f"these looks): recall {np.sum(ceil_right, 0)[0] / n:.3f}.", "",
              f"Actions ({n}), by the first stage that loses them:", "", "| Stage | actions | share |", "|---|---|---|"]
        L += [f"| {k} | {fate[k]} | {fate[k] / n:.1%} |" for k in STAGES]
        m = sum(pfate.values())
        L += ["", f"K2's events with a verb class ({m}):", "", "| Event | count | share |", "|---|---|---|"]
        L += [f"| {k} | {pfate[k]} | {pfate[k] / m:.1%} |" for k in pfate]
        L += ["", "Per class: actions, share lost at each stage (schedule / observer / memory), hit; and the observer's verb on "
              "looks made during an action of the class (right / other class / none of the list):", "",
              "| Class | actions | schedule | observer | memory | hit | looks during | right | other class | none |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for c in sorted(per, key=lambda c: -sum(per[c].values())):
            p, k = per[c], sum(per[c].values())
            g = {x: conf[(c, x)] for x in ("right", "other class", "none of the list")}
            gl = sum(g.values()) or 1
            L.append(f"| {names.get(c, c)} | {k} | " + " | ".join(f"{p[s] / k:.0%}" for s in STAGES) +
                     f" | {sum(g.values())} | {g['right'] / gl:.0%} | {g['other class'] / gl:.0%} | {g['none of the list'] / gl:.0%} |")
        L.append("")
        print(name, dict(fate), flush=True)
    L += [f"Observer verbs → classes: {', '.join(f'{k} {sorted(names.get(c, c) for c in v)}' for k, v in VMAP.items())}."]
    Path("results/understanding/e201_bottlenecks.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
