"""E178: a recipe-free live K2 memory: the live prototype's observer on a fixed 4 s clock, no step track
(k2/EXPERIMENTS.md E178). No API.

`build`: from data/e62/{v}_deg_3h.jsonl (proto_live.py, PROTO_HEADS=3 PROTO_DEGRADE=1, PROTO_TRIG=0: observer every 4 s,
whatever the tracker says) K2's memory as E75 builds it, with the tracker's `step` track removed (Fusion). Run
`e178_live`. `compare`: (a) L1 against the author's onsets (E174's verb classes): an ACTION entry of the step's class
observed within τ of the onset, and the delay from the onset to when that entry was written (observed time + the
note's delay); vs the recipe-free simulation `dev38_clean`. (b) *When* answers (9B, never-unknown) against onsets,
Part B. (c) The legacy understanding score (recipe-step questions) vs `dev38_clean`, paired video bootstrap.
Writes results/understanding/e178_live_free.md.
Usage: uv run python scripts/e178_live_free.py build | compare
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
VIDS = ["22_30", "22_41", "22_37", "22_26", "22_31", "22_21", "22_137", "22_13", "22_2", "16_44", "16_10", "16_40", "16_17", "16_3"]


def build():
    import os
    os.environ["E75_OUT"], os.environ["E75_SRC"] = "e178_live", "_deg_3h"
    import e75_live_memory as e75
    e75.build(VIDS)
    for v in VIDS:
        p = RUNS / "e178_live" / M / f"{v}.memory.json"
        mem = json.loads(p.read_text())
        mem["tracks"].pop("step", None)
        p.write_text(json.dumps(mem, indent=1))
    meta = RUNS / "e178_live" / "meta.json"
    meta.write_text(json.dumps({**json.loads(meta.read_text()), "e178": "recipe-free live: observer every 4 s, no step track"}, indent=1))


def compare():
    from e174_onset_rescore import TAUS, obs_class, signflip, step_class, wilson
    from k2_bench.understanding import parse_mmss, questions, summarise
    from onset_author_check import EXCLUDE, LAB
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    cls = {i: step_class(re.search(r'"(.+)"', clips[i]["question"])[1]) for i in au}
    obsv = [i for i in au if cls[i]]
    delay = {}
    for v in VIDS:  # written time of each live note = observed time + its delay
        delay[v] = {round(json.loads(x)["note"]["t"], 3): json.loads(x)["note"]["delay_s"]
                    for x in open(f"data/e62/{v}_deg_3h.jsonl") if '"note"' in x}
    mem = {run: {v: json.loads((RUNS / run / M / f"{v}.memory.json").read_text())["tracks"]["action"] for v in VIDS}
           for run in ("e178_live", "dev38_clean")}
    L = ["# E178 — a recipe-free live K2 memory (observer every 4 s, no step track) vs the recipe-free simulation", "",
         f"{len(VIDS)} dev videos. Onsets: the author's {len(au)} ({len(obsv)} with a verb in the observer's list). Objective against one annotator; "
         "(c) partly model-judged (*now*).", "", "## (a) L1: an ACTION entry of the step's verb class within τ of the onset (strict classes)", "",
         "| Memory | " + " | ".join(f"{t} s" for t in TAUS) + " | median delay onset → entry written (5 s hits) |", "|---|" + "---|" * len(TAUS) + "---|"]
    l1 = {}
    for run, nm in (("e178_live", "live, recipe-free (E178)"), ("dev38_clean", "simulation, recipe-free (dev38_clean)")):
        row = []
        for t in TAUS:
            row.append(sum(any(abs(e["t_start"] - au[i]) <= t and obs_class(e["text"]) == cls[i] for e in mem[run][qs[i]["video"]]) for i in obsv))
        ds = []
        if run == "e178_live":
            for i in obsv:
                v = qs[i]["video"]
                hits = [e for e in mem[run][v] if abs(e["t_start"] - au[i]) <= 5 and obs_class(e["text"]) == cls[i]]
                if hits:
                    e = min(hits, key=lambda e: e["t_start"])
                    ds.append(e["t_start"] + delay[v].get(round(e["t_start"], 3), np.nan) - au[i])
        l1[run] = row[TAUS.index(5)]
        L.append(f"| {nm} | " + " | ".join(f"{x} / {len(obsv)}" for x in row) + f" | {np.nanmedian(ds):+.1f} s |" if ds else f"| {nm} | " + " | ".join(f"{x} / {len(obsv)}" for x in row) + " | – |")
    ids = [i for i in au if clips[i]["part"] == "B"]
    L += ["", "## (b) *When* answers against onsets, Part B (26)", "", "| Memory | " + " | ".join(f"{t} s" for t in TAUS) + " |", "|---|" + "---|" * len(TAUS)]
    for run, nm in (("e178_live", "live, recipe-free (E178)"), ("dev38_clean", "simulation, recipe-free (dev38_clean)")):
        T = {}
        for i in ids:
            a = json.loads((RUNS / run / M / f"{qs[i]['video']}.understanding.Lqwen359bmlx4bitsw.json").read_text())["answers"].get(i) or {}
            T[i] = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        L.append(f"| {nm} | " + " | ".join(str(sum(T[i] is not None and abs(T[i] - au[i]) <= t for i in ids)) for t in TAUS) + " |")
    allq = [q for q in questions("dev") if q["video"] in VIDS]
    res = {run: {v: json.loads((RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bits.json").read_text()) for v in VIDS} for run in ("e178_live", "dev38_clean")}
    s = {run: summarise(allq, res[run]) for run in res}
    picks = np.random.default_rng(0).choice(VIDS, (10000, len(VIDS)), replace=True)
    d = [summarise([q for q in allq if q["video"] in set(p)], {v: res["e178_live"][v] for v in set(p)})["understanding"]
         - summarise([q for q in allq if q["video"] in set(p)], {v: res["dev38_clean"][v] for v in set(p)})["understanding"] for p in picks[:2000]]
    lo, hi = np.percentile(d, [2.5, 97.5])
    L += ["", "## (c) Legacy understanding (recipe-step questions; 9B, one question per call)", "",
          "| Memory | understanding | now | when ±10 s (annotation) | order | presence | error |", "|---|---|---|---|---|---|---|"]
    for run, nm in (("e178_live", "live, recipe-free (E178)"), ("dev38_clean", "simulation, recipe-free (dev38_clean)")):
        x = s[run]
        L.append(f"| {nm} | {x['understanding']:.1%} | {x['now']:.1%} | {x['when_10s']:.1%} | {x['order']:.1%} | {x['presence']:.1%} | {x['error']:.1%} |")
    diff = s["e178_live"]["understanding"] - s["dev38_clean"]["understanding"]
    ok1 = l1["e178_live"] >= l1["dev38_clean"] - 3
    ok2 = diff >= -0.08
    L += ["", f"Live − simulation (understanding): {diff * 100:+.1f} (95 % interval {lo * 100:+.1f} … {hi * 100:+.1f}; 2,000 video resamples).", "",
          f"Rule (EXPERIMENTS.md E178, fixed before): the recipe-free live memory is as good as the simulation if (i) its L1 hits at 5 s are ≥ "
          f"the simulation's − 3 of {len(obsv)} ({l1['e178_live']} vs {l1['dev38_clean']}: {'yes' if ok1 else 'no'}) and (ii) its understanding is ≥ "
          f"the simulation's − 8 points ({'yes' if ok2 else 'no'}): {'met' if ok1 and ok2 else 'not met'}."]
    Path("results/understanding/e178_live_free.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    build() if sys.argv[1] == "build" else compare()
