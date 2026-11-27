"""E179: K2 alone, live: the observer on the latest frame every 4 s, paced to the wall clock, with no step tracker and
no encoders (they are Fusion) (k2/EXPERIMENTS.md E179). No API; Mac (MLX).

`live V`: 1 fps frames of dev video V decoded as the loop goes (like a camera), the observer (Qwen3.5 4B MLX,
food_any; K2 v3) in a thread on the latest frame every 4 s (missed slots skipped, as proto_live.py). Writes
data/e62/{V}_k2only.jsonl (per-second rows with step "bg", so E75's build reads it, and the notes with their delay).
`build`: K2's memory as E75 builds it, step track removed → run `e179_live`. `compare`: L1 against the author's onsets
(E174's verb classes) for E179, E178 and the simulation `dev38_clean`; the note delay (written − observed) per video;
and L1 counting only entries written within 10 s of the onset (the protocol's L3 condition at a 10 s horizon).
Writes results/understanding/e179_live_k2only.md.
Usage: uv run python scripts/e179_live_k2only.py live V | build | compare
"""
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import numpy as np

os.environ["K2_OBSERVE"] = "food_any"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.paths import RUNS  # noqa: E402

OBS_EVERY, TAG = 4.0, os.environ.get("E179_TAG", "_k2only")  # E181: "_k2only_r2", a repeat
OBS = os.environ.get("E179_MODEL", "qwen35_4b_mlx4")  # E183: the 2B observer
M = "qwen35_4b_mlx4"  # memory folder name (E75 build convention), whatever the observer
VIDS = ["22_30", "22_41", "22_37", "22_26", "22_31", "22_21", "22_137", "22_13", "22_2", "16_44", "16_10", "16_40", "16_17", "16_3"]


def live(v):
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    obs = load_model(OBS, "mps")
    obs.reset()
    frames = sample_frames(captaincook4d.video_path(v), 1.0, 100000.0)
    first = next(frames)
    obs.observe(first[1])  # warm-up, not timed
    obs.reset()
    latest, notes, stop = {}, [], threading.Event()

    def observer(t0):
        k = 0
        while not stop.is_set():
            due = t0 + k * OBS_EVERY
            if time.perf_counter() < due:
                time.sleep(min(0.05, due - time.perf_counter()))
                continue
            if "f" not in latest:
                k += 1
                continue
            vt, wt, f = latest["t"], latest["wall"], latest["f"]
            obs.t_now = vt
            o = obs.observe(f)
            notes.append({"t": vt, "delay_s": time.perf_counter() - wt, "text": getattr(o, "text", None) or str(o)})
            k = max(k + 1, int((time.perf_counter() - t0) // OBS_EVERY) + 1)

    rows, t0 = [], time.perf_counter()
    th = threading.Thread(target=observer, args=(t0,), daemon=True)
    th.start()
    for i, (vt, f) in enumerate(__import__("itertools").chain([first], frames)):
        wall = t0 + i
        if wall > time.perf_counter():
            time.sleep(wall - time.perf_counter())
        latest.update(t=vt, wall=wall, f=f)
        rows.append({"t": vt, "step": "bg", "delay_s": time.perf_counter() - wall})
    stop.set()
    th.join(timeout=30)
    Path("data/e62").mkdir(parents=True, exist_ok=True)
    with open(f"data/e62/{v}{TAG}.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        for n in notes:
            fh.write(json.dumps({"note": n}, default=str) + "\n")
    d = [n["delay_s"] for n in notes]
    print(v, len(rows), "s,", len(notes), "notes; note delay median / p95 / max", *(f"{x:.1f}" for x in (np.median(d), np.percentile(d, 95), max(d))))


def build():
    os.environ["E75_OUT"], os.environ["E75_SRC"] = "e179_live" + TAG.removeprefix("_k2only"), TAG
    import e75_live_memory as e75
    e75.build(VIDS)
    for v in VIDS:
        p = RUNS / ("e179_live" + TAG.removeprefix("_k2only")) / M / f"{v}.memory.json"
        mem = json.loads(p.read_text())
        mem["tracks"].pop("step", None)
        p.write_text(json.dumps(mem, indent=1))


def compare():
    from e174_onset_rescore import TAUS, obs_class, step_class
    from k2_bench.understanding import questions
    from onset_author_check import EXCLUDE, LAB
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    cls = {i: step_class(re.search(r'"(.+)"', clips[i]["question"])[1]) for i in au}
    obsv = [i for i in au if cls[i]]
    runs = {"e179_live": ("K2 alone, live (E179)", TAG), "e178_live": ("K2 + tracker on one GPU, live (E178)", "_deg_3h"),
            "dev38_clean": ("simulation (dev38_clean)", None)}
    delay = {r: {v: {round(json.loads(x)["note"]["t"], 3): json.loads(x)["note"]["delay_s"]
                     for x in open(f"data/e62/{v}{src}.jsonl") if '"note"' in x} for v in VIDS} for r, (_, src) in runs.items() if src}
    mem = {r: {v: json.loads((RUNS / r / M / f"{v}.memory.json").read_text())["tracks"]["action"] for v in VIDS} for r in runs}
    L = ["# E179 — K2 alone, live (observer every 4 s, no tracker, no encoders)", "",
         f"14 dev videos; the author's {len(obsv)} onsets with a verb in the observer's list. Objective against one annotator.", "",
         "## L1: an ACTION entry of the step's verb class within τ of the onset", "",
         "| Memory | " + " | ".join(f"{t} s" for t in TAUS) + " | 5 s, written ≤ 10 s after the onset |", "|---|" + "---|" * (len(TAUS) + 1)]
    l1, l3 = {}, {}
    for r, (nm, src) in runs.items():
        row = [sum(any(abs(e["t_start"] - au[i]) <= t and obs_class(e["text"]) == cls[i] for e in mem[r][qs[i]["video"]]) for i in obsv) for t in TAUS]
        l1[r] = row[TAUS.index(5)]
        if src:
            l3[r] = sum(any(abs(e["t_start"] - au[i]) <= 5 and obs_class(e["text"]) == cls[i]
                            and e["t_start"] + delay[r][qs[i]["video"]].get(round(e["t_start"], 3), np.inf) - au[i] <= 10
                            for e in mem[r][qs[i]["video"]]) for i in obsv)
        L.append(f"| {nm} | " + " | ".join(f"{x} / {len(obsv)}" for x in row) + (f" | {l3[r]} / {len(obsv)} |" if src else " | – |"))
    L += ["", "## Note delay (written − observed), per video", "", "| Video | " + " | ".join(runs[r][0] + " median / p95 / max" for r in delay) + " |",
          "|---|" + "---|" * len(delay)]
    p95 = {}
    for v in VIDS:
        cells = []
        for r in delay:
            d = np.array(list(delay[r][v].values()))
            cells.append(f"{np.median(d):.1f} / {np.percentile(d, 95):.1f} / {d.max():.1f} s")
            p95.setdefault(r, []).append(np.percentile(d, 95))
        L.append(f"| {v} | " + " | ".join(cells) + " |")
    ok1 = max(p95["e179_live"]) <= 8.0
    ok2 = l1["e179_live"] >= l1["e178_live"] - 3
    L += ["", f"Rule (EXPERIMENTS.md E179, fixed before): K2 alone keeps up live if (i) its note delay p95 is ≤ 8 s on every video "
          f"(worst {max(p95['e179_live']):.1f} s: {'yes' if ok1 else 'no'}) and (ii) its L1 hits at 5 s are ≥ E178's − 3 "
          f"({l1['e179_live']} vs {l1['e178_live']}: {'yes' if ok2 else 'no'}): {'met' if ok1 and ok2 else 'not met'}."]
    Path("results/understanding/e179_live_k2only.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"live": lambda: live(sys.argv[2]), "build": build, "compare": compare}[sys.argv[1]]()
