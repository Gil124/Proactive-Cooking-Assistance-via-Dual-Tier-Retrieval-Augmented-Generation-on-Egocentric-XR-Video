"""E66: K2 v3's memory with an observer called when the step tracker changes, at E65's 25 s budget (k2/EXPERIMENTS.md E66).
Offline, no VLM calls.

Tracker: the robust three-head late fusion (data/e44_post/e54_late3, E56b's online γ), FU9's online DAG tracker (lag 0).
From dev38_clean's notes, keep a call if it is the first call at or after a change of the tracker's step (≥ 3 s after the
last kept call), or if no call was kept in the last F s (a causal clock floor). Per video F is the smallest whole second
whose total is within e65_s25's kept count for that video (same budget); if the triggers alone exceed it, the 3 s minimum
gap between triggered calls is raised first. Rebuilds the memory with memory.build; writes
data/runs/e66_trig/ for `k2 understand --run e66_trig`.
Usage: uv run python scripts/e66_triggered.py
"""
import json
import sys

import numpy as np

sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
import fu9_soft as F9  # noqa: E402
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
SRC, REF, OUT = RUNS / "dev38_clean", RUNS / "e65_s25", RUNS / "e66_trig"
LABS = F9.STEPS + ["bg"]
OTHER = F9.LABELS.index("other")


def changes(v, g):
    z = np.load(f"data/e44_post/e54_late3/{v}.npz")
    P = z["P"].copy()
    P[:, OTHER] *= g
    S, post = F9.track(P, F9.stay_fit([u for u in F9.DEV if u != v]), 1.0, 0)
    lab = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1).argmax(1)
    return z["t"][1:][np.diff(lab) != 0]


def select(ts, ch, F, gap):
    keep, last, j = [], None, 0
    for t in ts:
        trig = False
        while j < len(ch) and ch[j] <= t:
            trig, j = True, j + 1
        if last is None or (trig and t - last >= gap) or t - last >= F:
            keep.append(t)
            last = t
    return keep


def main():
    F9.f3.P_START = F9.P_START_S
    g = json.load(open("results/fusion/e57_e56b_online_gamma.json"))["e54_late3"]
    meta = json.loads((SRC / "meta.json").read_text())
    (OUT / M).mkdir(parents=True, exist_ok=True)
    info, kept, total = {}, 0, 0
    for v in meta["videos"]:
        rows = [json.loads(x) for x in open(SRC / M / f"{v}.jsonl")]
        ts = [r["t"] for r in rows if r.get("called")]
        budget = sum(1 for x in open(REF / M / f"{v}.jsonl") if json.loads(x).get("called"))
        ch = changes(v, g[v])
        gap, F = next((a, f) for a in range(3, 121) for f in (*range(25, 3601), 10 ** 6)
                      if len(select(ts, ch, f, a)) <= budget)
        keep = set(select(ts, ch, F, gap))
        out = [r if not r.get("called") or r["t"] in keep else {"t": r["t"], "forwarded": r.get("forwarded", True), "called": False}
               for r in rows]
        with open(OUT / M / f"{v}.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in out)
        memory.build(OUT / M, v)
        info[v] = {"changes": len(ch), "trigger_gap_s": gap, "floor_s": F, "kept": len(keep), "budget": budget}
        kept, total = kept + len(keep), total + len(ts)
        print(v, info[v], flush=True)
    (OUT / "meta.json").write_text(json.dumps({**meta, "run_id": OUT.name, "e66_thinned_from": "dev38_clean", "per_video": info},
                                              indent=1))
    print(f"wrote {OUT}: kept {kept} of {total} calls ({kept / total:.0%})")


if __name__ == "__main__":
    main()
