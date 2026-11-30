"""E197: denser looks end to end (k2/EXPERIMENTS.md E197). Scores the observer runs; CPU.

Arms on the 39 HD-EPIC dev videos, 4B at 448: K2 v3 (E190 `current`: K2 v3 prompt every 4 s, K2 v3 merge rule) and
dense (`cached2_2s`: E190's reused-instructions prompt, a look every 2 s, the merge rule with no minimum event length).
Also dense-subsampled (every other look of the dense run, no minimum) to separate looking more often from the run itself.
F1 at 1 / 3 / 5 s against narrated action starts (E185), per-video paired differences; median look time.
Writes results/understanding/e197_dense.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, signflip, videos  # noqa: E402
from e196_min_event import entries  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402


def main():
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    runs = {"current": {v: [json.loads(x) for x in open(OUT / "e189_current" / f"{v}.jsonl")] for v in V},
            "dense": {v: [json.loads(x) for x in open(OUT / "e189_cached2_2s" / f"{v}.jsonl")] for v in V}}
    arms = {"K2 v3 (every 4 s, 3 s minimum)": ("current", 1, 3.0), "dense (every 2 s, reused prompt, no minimum)": ("dense", 1, 0.0),
            "dense run, every other look (no minimum)": ("dense", 2, 0.0)}
    vf, L = {}, ["# E197: denser looks end to end (4B, 448, 39 HD-EPIC dev videos; objective)", "",
                 "| Arm | looks / video | s / look (median) | F1 1 s | F1 3 s | F1 5 s |", "|---|---|---|---|---|---|"]
    for name, (run, step, min_s) in arms.items():
        ents = {}
        for v in V:
            rows = runs[run][v]
            keep = {r["t"] for r in rows[::step]}
            ents[v] = entries(rows, keep, min_s)
        cells = [f"{f1(*np.sum([match(ents[v], acts[v], tau) for v in V], 0)):.3f}" for tau in (1, 3, 5)]
        vf[name] = {v: f1(*match(ents[v], acts[v], 3)) for v in V}
        ms = np.median([r["ms"] for v in V for r in runs[run][v][::step]]) / 1000
        L.append(f"| {name} | {np.mean([len(runs[run][v][::step]) for v in V]):.0f} | {ms:.2f} | " + " | ".join(cells) + " |")
    names = list(arms)
    L += ["", "Per-video F1 at 3 s, paired differences:"]
    for a, b in [(names[1], names[0]), (names[2], names[0]), (names[1], names[2])]:
        d = [vf[a][v] - vf[b][v] for v in V]
        lo, hi = boot(d)
        L.append(f"- {a} − {b}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}")
    dense_ms = np.median([r["ms"] for v in V for r in runs["dense"][v]]) / 1000
    d = [vf[names[1]][v] - vf[names[0]][v] for v in V]
    lo, _ = boot(d)
    L += ["", "Rule (EXPERIMENTS.md E197, fixed before): dense replaces K2 v3's schedule if (a) dense − K2 v3 has an interval "
          f"above 0: {'met' if lo > 0 else 'not met'}; and (b) its median look time is ≤ 2.0 s, so it can keep up live on this "
          f"laptop: {dense_ms:.2f} s, {'met' if dense_ms <= 2.0 else 'not met'}."]
    Path("results/understanding/e197_dense.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
