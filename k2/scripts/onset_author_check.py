"""The author's step onsets (AUTHOR_REVIEW.md §10, `data/author/onset_annotation.json`) against K2 v4, E125 and the
dataset's annotation. No model; CPU.

Each labelled *when* question gets three start times: K2 v4 (the live fine log's first segment of the step, else the
9B reader on `e100c_fine`), E125 (that start moved back by the onset look, else the reader) and CaptainCook4D's
annotation. Error = time − the author's onset (s). Clips the author marks absent, or whose note says the camera
does not show the action (excluded by the author), are reported apart. Part A was picked from the E125 review
(seen before); Part B is the unfiltered sample, so B is the clean test.
Writes results/understanding/onset_author_check.md.
Usage: uv run python scripts/onset_author_check.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e125_onset_look as ol  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

LAB = json.loads(Path("data/author/onset_annotation.json").read_text())
# author: "the camera does not catch it", "camera is pointing too upward"; and (2026-11-27) 22_41/when/3, "more like just
# shaking the bowl a bit with the hand", not the step
EXCLUDE = {"22_30/when/5", "22_30/when/7", "22_41/when/3"}


def starts():
    logs, _ = fine_logs()
    qs = {q["qid"]: q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV}
    old = json.loads(ol.E125.read_text())
    rd = {v: merged("e100c_fine", v) for v in DEV}
    out = {}
    for k, q in qs.items():
        step = re.search(r'"(.+)"', q["question"])[1]
        a = rd[q["video"]]["answers"].get(k) or {}
        r = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        segs = [s for s in sorted(logs[q["video"]], key=lambda s: s["t_start"]) if s["text"] == step]
        k2 = segs[0]["t_start"] if segs else r
        e = k2
        if k in old:
            o = old[k]
            e = o["windows"][0][1] if o["windows"] else segs[0]["t_start"]
            for w, s in zip(o["windows"], o["said"]):
                if not s.lower().startswith("yes"):
                    break
                e = w[0]
        out[k] = {"K2 v4 (log's first segment, else reader)": k2, "E125 (onset look, else reader)": e,
                  "dataset annotation": q["t"], "logged": bool(segs)}
    return out


TOLS = (1, 2, 3, 5, 10, 20)  # author 2026-11-27: ±2 s is the headline, the rest show how it loosens


def table(ids, S, au):
    L = ["| Start time | n | median \\|error\\| s | median signed s | " + " | ".join(f"≤ {t} s" for t in TOLS) + " | early > 2 s / late > 2 s |",
         "|---|---|---|---|" + "---|" * (len(TOLS) + 1)]
    for arm in [a for a in next(iter(S.values())) if a != "logged"]:
        e = np.array([S[i][arm] - au[i] for i in ids if S[i][arm] is not None])
        miss = sum(S[i][arm] is None for i in ids)
        L.append(f"| {arm} | {len(e)}{f' (+{miss} no time)' if miss else ''} | {np.median(abs(e)):.1f} | {np.median(e):+.1f} | "
                 + " | ".join(f"{(abs(e) <= t).sum()} / {len(ids)}" for t in TOLS) + f" | {(e < -2).sum()} / {(e > 2).sum()} |")
    return L


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    S = starts()
    lab = {i: v for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    au = {i: v["t"] for i, v in lab.items()}
    L = ["# The author's step onsets vs K2 v4, E125 and the annotation", "",
         f"`data/author/onset_annotation.json` (2026-11-24): {len(LAB['labels'])} clips labelled, "
         f"{sum(v['absent'] for v in LAB['labels'].values())} marked absent, {len(EXCLUDE)} excluded by the author's notes "
         "(camera does not show the action). Error = start time − the author's onset. Objective against the author's labels "
         "(one annotator, AUTHOR_REVIEW.md §10's definition)."]
    for part, name in (("A", "Part A: clips picked from the E125 review (seen before)"),
                       ("B", "Part B: unfiltered sample (up to 2 per video, seed 0)"), (None, "All")):
        ids = [i for i in au if part is None or clips[i]["part"] == part]
        L += ["", f"## {name}: {len(ids)} clips ({sum(S[i]['logged'] for i in ids)} with the step in the live log)", ""]
        L += table(ids, S, au)
    ids = [i for i in au if clips[i]["part"] == "B" and S[i]["logged"]]
    L += ["", f"## Part B, steps in the live log only: {len(ids)} clips (where K2 v4 and E125 use the log, not the reader)", ""]
    L += table(ids, S, au)
    L += ["", "Per clip (s): author, K2 v4, E125, annotation.", "", "| clip | part | author | K2 v4 | E125 | annotation | note |", "|---|---|---|---|---|---|---|"]
    f = lambda x: "–" if x is None else f"{x:.1f}"
    for i, v in LAB["labels"].items():
        s = S[i]
        L.append(f"| {i} | {clips[i]['part']} | {f(v['t'])}{' (excl.)' if i in EXCLUDE else ''} | " + " | ".join(f(x) for k, x in s.items() if k != "logged")
                 + f" | {v['note']} |")
    Path("results/understanding/onset_author_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
