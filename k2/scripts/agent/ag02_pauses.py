"""AG02: can K2's live entries find a pause to speak in? (Notes/26 §4 AG02). CPU; no model calls.

HD-EPIC dev (P03, P04). A suggestion is ready every 30 s from 15 s. P0 speaks at once; P1 waits for a look whose action
is `none` / `holding`; P2 waits for a look whose verb differs from the previous look's; at most 15 s; delivery = look
time + the look's latency. C1 / C2 shuffle P1 / P2's waits across the same video's ready times (seed 0). Free moment =
no narrated action in progress; coarse = within 5 s after a high-level activity ends. Bootstrap over videos.
Writes results/agent/ag02_pauses.md.
Usage (from k2/): uv run python scripts/agent/ag02_pauses.py
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.datasets import hd_epic  # noqa: E402

RUNS = {"wording 1 (e204_defs)": "e204_defs", "wording 2 (e205_A)": "e205_A", "wording 3 (e205_B)": "e205_B",
        "live (e207_live_defs, reported)": "e207_live_defs"}
EVERY, FIRST, WAIT, AFTER = 30.0, 15.0, 15.0, 5.0
IDLE = {"none", "holding", ""}
HL = hd_epic.ROOT / "annotations" / "high-level" / "activities"


def verb(row):
    a = (row["text"].get("action") or "").strip().lower()
    return a.replace(":", ",").split(",")[0].split(" ")[0].strip(" .")


def busy_intervals():
    out = {}
    for n in hd_epic.narrations():
        if n["participant_id"] in ("P03", "P04"):
            out.setdefault(n["video_id"], []).append((n["start_timestamp"], n["end_timestamp"]))
    return out


def activity_ends():
    out = {}
    for p in ("P03", "P04"):
        for r in csv.DictReader(open(HL / f"{p}_recipe_timestamps.csv")):
            if r["end_time"] != "end":  # "end" = runs to the end of the video: no boundary inside it
                out.setdefault(r["video_id"], []).append(float(r["end_time"]))
    return out


def policy(looks, t, kind):
    prev = None
    for r in looks:
        if r["t"] < t:
            prev = verb(r)
            continue
        if r["t"] > t + WAIT:
            break
        v = verb(r)
        if (kind == "P1" and v in IDLE) or (kind == "P2" and prev is not None and v != prev):
            return r["t"] + r.get("ms", 0) / 1000
        prev = v
    return t + WAIT


def score(times, busy, ends):
    free = [not any(a <= t <= b for a, b in busy) for t in times]
    coarse = [any(e <= t <= e + AFTER for e in ends) for t in times]
    return np.array(free, float), np.array(coarse, float)


def boot(per, a, b, n=10000):
    rng = np.random.default_rng(0)
    vids = list(per)
    d = []
    for _ in range(n):
        vs = rng.choice(vids, len(vids))
        x = np.concatenate([per[v][a] for v in vs])
        y = np.concatenate([per[v][b] for v in vs])
        d.append(x.mean() - y.mean())
    return np.percentile(d, [2.5, 97.5])


def main():
    busy, ends = busy_intervals(), activity_ends()
    L = ["# AG02: can K2's live entries find a pause to speak in?", "",
         f"HD-EPIC dev (P03, P04). A suggestion ready every {EVERY:.0f} s; longest wait {WAIT:.0f} s. Free = no narrated action "
         f"in progress (objective); coarse = within {AFTER:.0f} s after a high-level activity ends.", ""]
    verdict = {}
    for name, run in RUNS.items():
        rng = np.random.default_rng(0)
        per, waits, base, nv = {}, {"P1": [], "P2": []}, [], 0
        for f in sorted(Path(f"data/e185/{run}").glob("P0[34]-*.jsonl")):
            v = f.stem
            looks = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
            if v not in busy or not looks:
                continue
            nv += 1
            end = looks[-1]["t"]
            ready = np.arange(FIRST, end - WAIT, EVERY)
            if not len(ready):
                continue
            grid = np.arange(0, end, 0.5)
            base.append(score(grid, busy[v], ends.get(v, []))[0].mean())
            T = {"P0": ready}
            for k in ("P1", "P2"):
                T[k] = np.array([policy(looks, t, k) for t in ready])
                w = T[k] - ready
                waits[k] += list(w)
                T["C" + k[1]] = ready + rng.permutation(w)
            per[v] = {}
            for k, ts in T.items():
                fr, co = score(ts, busy[v], ends.get(v, []))
                per[v][k], per[v][k + "c"] = fr, co
        tot = {k: np.concatenate([per[v][k] for v in per]).mean() for k in per[next(iter(per))]}
        L += [f"## {name}", "", f"{nv} videos, {sum(len(per[v]['P0']) for v in per)} ready times; free share of video time "
              f"(mean per video) {np.mean(base):.0%}.", "",
              "| Policy | free at delivery | coarse breakpoint | median wait (s) |", "|---|---|---|---|"]
        lab = {"P0": "P0 immediately", "P1": "P1 wait for none / holding", "C1": "C1 P1's waits shuffled",
               "P2": "P2 wait for a verb change", "C2": "C2 P2's waits shuffled"}
        for k in ("P0", "P1", "C1", "P2", "C2"):
            w = np.median(waits[k[0].replace("C", "P") + k[1]] if k != "P0" else [0.0])
            L.append(f"| {lab[k]} | {tot[k]:.1%} | {tot[k + 'c']:.1%} | {w:.1f} |")
        ok = {}
        for k in ("P1", "P2"):
            c = "C" + k[1]
            i0, ic = boot(per, k, "P0"), boot(per, k, c)
            d0, dc = tot[k] - tot["P0"], tot[k] - tot[c]
            mw = float(np.median(waits[k]))
            ok[k] = (d0 >= 0.10 and i0[0] > 0 and dc >= 0.05 and ic[0] > 0 and mw <= 10, mw)
            L.append(f"\n{k} − P0 {d0:+.1%} [{i0[0]:+.1%}, {i0[1]:+.1%}]; {k} − {c} {dc:+.1%} [{ic[0]:+.1%}, {ic[1]:+.1%}]; "
                     f"median wait {mw:.1f} s: rule {'met' if ok[k][0] else 'not met'}.")
        verdict[name] = ok
        L.append("")
    L += ["## Verdict (Notes/26 AG02, fixed before running; the live run is reported, not counted)", ""]
    for k in ("P1", "P2"):
        n = sum(verdict[nm][k][0] for nm in list(RUNS)[:3])
        L.append(f"- {k}: met under {n} of 3 wordings: {'adopted' if n >= 2 else 'not adopted'}.")
    Path("results/agent/ag02_pauses.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
