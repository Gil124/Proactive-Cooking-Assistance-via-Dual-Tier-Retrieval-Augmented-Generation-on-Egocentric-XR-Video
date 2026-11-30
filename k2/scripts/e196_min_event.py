"""E196: is the 3 s minimum event length what made denser looks score worse? (k2/EXPERIMENTS.md E196). CPU, no model.

Re-scores E185's 4B looks (every 2 s; the clock = every other look; the gate snapped as in E185) with the K2 v3 merge rule
as is (events shorter than 3 s absorbed) and with no minimum (every look may start an event). F1 at 3 s against
HD-EPIC's narrated action starts, as E185. Writes results/understanding/e196_min_event.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, signflip, videos  # noqa: E402
from k2_bench import textenc  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402
from k2_bench.memory import _clean, _segments  # noqa: E402
from k2_bench.paths import load_config  # noqa: E402


def entries(rows, keep, min_s):
    cfg = load_config("k2_memory")
    items = [(r["t"], _clean(r["text"].get("action", ""))) for r in rows if r["t"] in keep and r["text"].get("action")]
    items = [(t, x) for t, x in items if x]
    if not items:
        return []
    vecs = textenc.embed([x for _, x in items], cfg["text_encoder"])
    return _segments([t for t, _ in items], vecs, [x for _, x in items], cfg["text_new_segment_below"], min_s,
                     rows[-1]["t"] + 2, text="first")


def main():
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    rows = {v: [json.loads(x) for x in open(OUT / "qwen35_4b_mlx4" / f"{v}.jsonl")] for v in V}
    G = {v: json.loads((OUT / "gate" / f"{v}.json").read_text())["looks"] for v in V}
    vf, pooled, nent = {}, {}, {}
    for sched in ("clock 4 s", "every 2 s", "gate"):
        for min_s in (3.0, 0.0):
            for v in V:
                ts = [r["t"] for r in rows[v]]
                keep = set(ts) if sched == "every 2 s" else set(ts[::2]) if sched == "clock 4 s" else \
                    {ts[int(np.abs(np.array(ts) - g).argmin())] for g in G[v]}
                ents = entries(rows[v], keep, min_s)
                m = match(ents, acts[v], 3)
                vf.setdefault((sched, min_s), {})[v] = f1(*m)
                pooled.setdefault((sched, min_s), []).append(m)
                nent.setdefault((sched, min_s), []).append(len(ents))
            print(sched, min_s, flush=True)
    L = ["# E196: the 3 s minimum event length and denser looks (E185's 4B looks, 39 videos; objective)", "",
         "| Schedule | minimum event | events / video | recall 3 s | precision 3 s | F1 3 s |", "|---|---|---|---|---|---|"]
    for k, ms in pooled.items():
        r, n, p, m = np.sum(ms, 0)
        L.append(f"| {k[0]} | {'3 s (K2 v3)' if k[1] else 'none'} | {np.mean(nent[k]):.0f} | {r / n:.3f} | {p / m:.3f} | {f1(r, n, p, m):.3f} |")
    L += ["", "Per-video F1 at 3 s, paired differences (mean, 95 % interval, sign-flip p):"]
    for a, b in [(("every 2 s", 0.0), ("every 2 s", 3.0)), (("every 2 s", 0.0), ("clock 4 s", 3.0)),
                 (("clock 4 s", 0.0), ("clock 4 s", 3.0)), (("gate", 0.0), ("clock 4 s", 3.0))]:
        d = [vf[a][v] - vf[b][v] for v in V]
        lo, hi = boot(d)
        L.append(f"- {a[0]} / {'none' if not a[1] else '3 s'} − {b[0]} / {'none' if not b[1] else '3 s'}: {np.mean(d):+.3f} "
                 f"({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}")
    Path("results/understanding/e196_min_event.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
