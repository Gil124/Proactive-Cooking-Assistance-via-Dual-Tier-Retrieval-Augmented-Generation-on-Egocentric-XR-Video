"""AG03: does the light model's boundary score find a pause to speak in? (Notes/26 §4 AG03).

`embed` (GPU, queued by the K2 session): EUPE ViT-B/16 (K2's light model, E15e) on a steady 1 fps stream of every
HD-EPIC P03 / P04 video (data/datasets/hd_epic/small), written as data/agent/emb1_hd/eupe_vitb16/V.npz (t, e, ms), as
E15e's --uniform. `--smoke`: the first 120 s of one video only, to data/agent/emb1_hd_smoke/.
`score` (CPU): AG02's design (a suggestion ready every 30 s, longest wait 15 s, free = no narrated action in progress,
shuffled-wait control) with P3 = wait for a light-model boundary (k2_bench.boundaries, E15's fixed rule w = 2 s,
z = 3), delivered when the boundary is known (its time + the rule's 1 s look-ahead). Writes results/agent/ag03_light_pauses.md.
Usage (from k2/): uv run --extra light python scripts/agent/ag03_light_pauses.py embed [--smoke]
                  uv run python scripts/agent/ag03_light_pauses.py score
"""
import sys
import time
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts/agent"]
from ag02_pauses import EVERY, FIRST, WAIT, activity_ends, boot, busy_intervals, score  # noqa: E402
from k2_bench.boundaries import boundaries  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

ENC, LOOK = "eupe_vitb16", 1.0
SMALL = hd_epic.ROOT / "small"


def videos():
    return sorted(p.stem for p in SMALL.glob("P0[34]-*.mp4"))


def embed(smoke):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    root = Path("data/agent/emb1_hd_smoke" if smoke else "data/agent/emb1_hd") / ENC
    model = load_model(ENC, "mps")
    for v in videos()[:1] if smoke else videos():
        dest = root / f"{v}.npz"
        if dest.exists():
            continue
        ts, es, ms = [], [], []
        for t, frame in sample_frames(SMALL / f"{v}.mp4", 1.0):
            if smoke and t > 120:
                break
            t0 = time.perf_counter()
            es.append(model.observe(frame).emb)
            ms.append((time.perf_counter() - t0) * 1000)
            ts.append(t)
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez(dest, t=np.array(ts), e=np.array(es), ms=np.array(ms))
        print(ENC, v, len(ts), f"{np.median(ms):.0f} ms", flush=True)
    print("== done", flush=True)


def main_score():
    busy, ends = busy_intervals(), activity_ends()
    rng = np.random.default_rng(0)
    per, waits, nb = {}, [], []
    for f in sorted(Path(f"data/agent/emb1_hd/{ENC}").glob("P0[34]-*.npz")):
        v = f.stem
        z = np.load(f)
        t, e = z["t"], z["e"].astype(np.float32)
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
        b = boundaries(t, e) + LOOK
        nb.append(len(b) / (t[-1] / 60))
        ready = np.arange(FIRST, t[-1] - WAIT, EVERY)
        if v not in busy or not len(ready):
            continue
        d = np.array([next((x for x in b if r <= x <= r + WAIT), r + WAIT) for r in ready])
        w = d - ready
        waits += list(w)
        T = {"P0": ready, "P3": d, "C3": ready + rng.permutation(w)}
        per[v] = {}
        for k, ts in T.items():
            fr, co = score(ts, busy[v], ends.get(v, []))
            per[v][k], per[v][k + "c"] = fr, co
    tot = {k: np.concatenate([per[v][k] for v in per]).mean() for k in per[next(iter(per))]}
    i0, ic = boot(per, "P3", "P0"), boot(per, "P3", "C3")
    d0, dc, mw = tot["P3"] - tot["P0"], tot["P3"] - tot["C3"], float(np.median(waits))
    ok = d0 >= 0.10 and i0[0] > 0 and dc >= 0.05 and ic[0] > 0 and mw <= 10
    L = ["# AG03: does the light model's boundary score find a pause to speak in?", "",
         f"HD-EPIC dev (P03, P04), {len(per)} videos, {sum(len(per[v]['P0']) for v in per)} ready times; EUPE ViT-B/16 at 1 fps, "
         f"E15's rule (w = 2 s, z = 3); {np.median(nb):.1f} boundaries per minute (median per video).", "",
         "| Policy | free at delivery | coarse breakpoint | median wait (s) |", "|---|---|---|---|",
         f"| P0 immediately | {tot['P0']:.1%} | {tot['P0c']:.1%} | 0.0 |",
         f"| P3 wait for a light-model boundary | {tot['P3']:.1%} | {tot['P3c']:.1%} | {mw:.1f} |",
         f"| C3 P3's waits shuffled | {tot['C3']:.1%} | {tot['C3c']:.1%} | {mw:.1f} |", "",
         f"P3 − P0 {d0:+.1%} [{i0[0]:+.1%}, {i0[1]:+.1%}]; P3 − C3 {dc:+.1%} [{ic[0]:+.1%}, {ic[1]:+.1%}].", "",
         f"Rule (Notes/26 AG03, fixed before running; AG02's): {'met' if ok else 'not met'}."]
    Path("results/agent/ag03_light_pauses.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "embed":
        embed("--smoke" in sys.argv)
    else:
        main_score()
