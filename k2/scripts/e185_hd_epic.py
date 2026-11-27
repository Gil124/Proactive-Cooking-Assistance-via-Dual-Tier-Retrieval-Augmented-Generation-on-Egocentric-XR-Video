"""E185: K2 on HD-EPIC (k2/EXPERIMENTS.md E185). No API; Mac (MLX + MPS).

`look MODEL V`: the observer (K2 v3: food_any prompt with the item list) on the frame every 2 s of HD-EPIC video V
(data/datasets/hd_epic/small, 448 × 448), writing data/e185/MODEL/V.jsonl (one row per look: t, ms, text).
`gate V`: the K2 gate (config/gate.yaml, depth + settle + heartbeat) on the 4 fps stream, then the 4 s cap (first
forwarded frame after 4 s), written as look times to data/e185/gate/V.json.
`score`: for each schedule (every 2 s; every 4 s = the clock; the gate's looks snapped to the nearest 2 s look) and each
model, K2's action memory (memory._segments, the K2 v3 merge rule) against HD-EPIC's narrated actions of the 11 verb
classes the observer's list maps to: recall (an action whose start has an entry of its class starting within τ),
precision (entries with an action of their class starting within τ) and F1, τ ∈ {1, 2, 3, 5, 10} s; chance = the same
entries shifted by a random offset per video (100 shifts); per-video paired differences, sign-flip test (100,000
random flips), bootstrap 95 % interval. Writes results/understanding/e185_hd_epic.md.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

os.environ["K2_OBSERVE"] = "food_any"
sys.path.insert(0, "src")
from k2_bench.datasets import hd_epic  # noqa: E402

OUT = Path("data/e185")
SMALL = hd_epic.ROOT / "small"
DEV = ("P03", "P04")
TAUS = (1, 2, 3, 5, 10)
# observer verb (config/k2_observe.yaml food_any) -> HD-EPIC verb classes (HD_EPIC_verb_classes.csv ids)
VMAP = {"cutting": {7}, "peeling": {19}, "cracking": {30}, "stirring": {10}, "whisking": {10}, "pouring": {9},
        "adding": {46, 42}, "taking": {0}, "putting": {1, 5}, "opening": {3}, "washing": {2}, "holding": {34}}
CLASSES = set().union(*VMAP.values())


def videos():
    return sorted(p.stem for p in SMALL.glob("*.mp4") if p.stem.split("-")[0] in DEV)


def look(model, v, size=448, every=2.0):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    tag = model if size == 448 else f"{model}_{size}"
    out = OUT / tag / f"{v}.jsonl"
    if out.exists() and out.stat().st_size:
        return
    obs = load_model(model, "mps")
    obs.reset()
    rows = []
    import cv2
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0 / every):
        if size != 448:
            f = cv2.resize(f, (size, size), interpolation=cv2.INTER_AREA)
        obs.t_now = t
        t0 = time.perf_counter()
        o = obs.observe(f)
        rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {})})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(v, tag, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def gate(v):
    from k2_bench.gate import compute_signals, gate_reasons
    from k2_bench.paths import load_config
    from k2_bench.video import sample_frames
    out = OUT / "gate" / f"{v}.json"
    if out.exists():
        return
    cfg = load_config("gate")
    path = SMALL / f"{v}.mp4"
    sig = compute_signals(sample_frames(path, 4.0), cfg, "mps")
    reasons = gate_reasons(sig, lambda: sample_frames(path, 4.0), cfg)
    looks, last = [], -1e9
    for t, r in zip(sig.t, reasons):
        if r and t - last >= 4.0:
            looks.append(t)
            last = t
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"looks": looks, "forwarded": sum(r is not None for r in reasons), "frames": len(reasons)}))
    print(v, "gate", len(looks), "looks of", len(reasons), "frames", flush=True)


def verb_class(text):
    w = (text or "").strip().lower().split(",")[0].split(" ")[0].strip(" .:")
    return VMAP.get(w, set())


def entries(rows, keep):
    """K2 v3 action memory from the kept looks."""
    from k2_bench import textenc
    from k2_bench.memory import _clean, _segments
    from k2_bench.paths import load_config
    cfg = load_config("k2_memory")
    items = [(r["t"], _clean(r["text"].get("action", ""))) for r in rows if r["t"] in keep and r["text"].get("action")]
    items = [(t, x) for t, x in items if x]
    if not items:
        return []
    vecs = textenc.embed([x for _, x in items], cfg["text_encoder"])
    return _segments([t for t, _ in items], vecs, [x for _, x in items], cfg["text_new_segment_below"], cfg["min_segment_s"],
                     rows[-1]["t"] + 2, text="first")


def match(ents, acts, tau, shift=0.0):
    """(recall hits, actions, precision hits, entries) for one video."""
    E = [(e["t_start"] + shift, verb_class(e["text"])) for e in ents]
    E = [(t, c) for t, c in E if c]
    rec = sum(any(abs(t - a["t"]) <= tau and a["c"] in c for t, c in E) for a in acts)
    pre = sum(any(abs(t - a["t"]) <= tau and a["c"] in c for a in acts) for t, c in E)
    return rec, len(acts), pre, len(E)


def f1(r, n, p, m):
    R, Pp = r / max(n, 1), p / max(m, 1)
    return 0.0 if R + Pp == 0 else 2 * R * Pp / (R + Pp)


def signflip(d, n=100_000, seed=0):
    d = np.asarray(d)
    s = np.random.default_rng(seed).choice([-1, 1], (n, len(d)))
    return float(np.mean(np.abs((s * d).mean(1)) >= abs(d.mean()) - 1e-12))


def boot(d, n=10_000, seed=0):
    d = np.asarray(d)
    m = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return np.percentile(m, [2.5, 97.5])


def score():
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    V = videos()
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    models = [m for m in ("qwen35_4b_mlx4", "qwen35_2b_mlx4") if all((OUT / m / f"{v}.jsonl").exists() for v in V)]
    rows = {m: {v: [json.loads(x) for x in open(OUT / m / f"{v}.jsonl")] for v in V} for m in models}
    G = {v: json.loads((OUT / "gate" / f"{v}.json").read_text()) for v in V}
    arms, per, delays = {}, {}, {}
    for m in models:
        for sched in ("every 2 s", "clock 4 s", "gate"):
            for v in V:
                ts = [r["t"] for r in rows[m][v]]
                if sched == "every 2 s":
                    keep = set(ts)
                elif sched == "clock 4 s":
                    keep = set(ts[::2])
                else:
                    T = np.array(ts)
                    keep = {ts[int(np.abs(T - g).argmin())] for g in G[v]["looks"]}
                ents = entries(rows[m][v], keep)
                ms = {r["t"]: r["ms"] for r in rows[m][v]}
                for a in acts[v]:
                    hit = [e for e in ents if abs(e["t_start"] - a["t"]) <= 5 and a["c"] in verb_class(e["text"])]
                    if hit:
                        e = min(hit, key=lambda e: e["t_start"])
                        delays.setdefault((m, sched), []).append(e["t_start"] + ms.get(e["t_start"], 0) / 1000 - a["t"])
                for tau in TAUS:
                    per.setdefault((m, sched, tau), {})[v] = match(ents, acts[v], tau)
                rng = np.random.default_rng(hash(v) % 2**32)
                dur = ts[-1] + 2
                ch = [match(ents, acts[v], 3, shift=float(rng.uniform(30, dur - 30)) if dur > 60 else 0.0) for _ in range(20)]
                per.setdefault((m, sched, "chance3"), {})[v] = tuple(np.mean(ch, 0))
                arms[(m, sched)] = len(keep)
    L = ["# E185 — K2 on HD-EPIC (P03 + P04, development)", "",
         f"{len(V)} videos; {sum(map(len, acts.values()))} narrated actions of the 11 verb classes the observer's verb list maps to "
         "(start times set by ≥ 3 annotators). Objective (no model judge).", "",
         "| Observer | Schedule | looks / video | " + " | ".join(f"F1 {t} s" for t in TAUS) + " | recall / precision 3 s | F1 3 s, chance | "
         "action start → entry written, median (5 s hits) | s / look |",
         "|---|---|---|" + "---|" * len(TAUS) + "---|---|---|---|"]

    def pooled(key):
        x = np.sum(list(per[key].values()), 0)
        return x
    vf = {}
    for m in models:
        for sched in ("every 2 s", "clock 4 s", "gate"):
            cells = []
            for tau in TAUS:
                r, n, p, k = pooled((m, sched, tau))
                cells.append(f"{f1(r, n, p, k):.3f}")
            r, n, p, k = pooled((m, sched, 3))
            cr, cn, cp, ck = pooled((m, sched, "chance3"))
            vf[(m, sched)] = {v: f1(*per[(m, sched, 3)][v]) for v in V}
            nl = np.mean([len(rows[m][v]) if sched == "every 2 s" else len(rows[m][v][::2]) if sched == "clock 4 s" else len(G[v]["looks"]) for v in V])
            L.append(f"| {m} | {sched} | {nl:.0f} | " + " | ".join(cells) + f" | {r / n:.3f} / {p / max(k, 1):.3f} | {f1(cr, cn, cp, ck):.3f} | "
                     f"{np.median(delays.get((m, sched), [np.nan])):+.1f} s | {np.median([x['ms'] for v in V for x in rows[m][v]]) / 1000:.2f} |")
    L += ["", "Per-video F1 at 3 s, paired differences (mean, 95 % interval, sign-flip p):", ""]
    res = {}
    for name, a, b in (("2B − 4B (clock 4 s)", ("qwen35_2b_mlx4", "clock 4 s"), ("qwen35_4b_mlx4", "clock 4 s")),
                       ("gate − clock (4B)", ("qwen35_4b_mlx4", "gate"), ("qwen35_4b_mlx4", "clock 4 s")),
                       ("every 2 s − clock (4B)", ("qwen35_4b_mlx4", "every 2 s"), ("qwen35_4b_mlx4", "clock 4 s"))):
        if a in vf and b in vf:
            d = [vf[a][v] - vf[b][v] for v in V]
            lo, hi = boot(d)
            res[name] = (np.mean(d), lo, hi, signflip(d))
            L.append(f"- {name}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {res[name][3]:.3f}")
    ok_2b = "2B − 4B (clock 4 s)" in res and res["2B − 4B (clock 4 s)"][1] >= -0.02
    g = res.get("gate − clock (4B)")
    L += ["", "Rules (EXPERIMENTS.md E185, fixed before):",
          f"- (a) the 2B replaces the 4B if the lower end of the 2B − 4B interval is ≥ −0.02 F1: {'met' if ok_2b else 'not met'}.",
          f"- (b) the gate replaces the clock if gate − clock > 0 with an interval above 0: "
          f"{'met' if g and g[1] > 0 else 'not met'}; the clock replaces the gate in the reverse case; otherwise the cheaper schedule (fewer looks) is kept."]
    Path("results/understanding/e185_hd_epic.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def score187():
    """E187: image size per look (448 / 320 / 224 px), 4B, every 4 s, on the E187 videos."""
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    V = sorted(json.loads((OUT / "e187_videos.json").read_text()))
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    arms = {448: "qwen35_4b_mlx4", 320: "qwen35_4b_mlx4_320", 224: "qwen35_4b_mlx4_224"}
    vf, msd = {}, {}
    L = ["# E187 — smaller images per look (4B, every 4 s, HD-EPIC)", "", f"{len(V)} videos.", "",
         "| Image | s / look (median) | F1 1 s | F1 3 s | F1 5 s |", "|---|---|---|---|---|"]
    for size, tag in arms.items():
        rows = {v: [json.loads(x) for x in open(OUT / tag / f"{v}.jsonl")] for v in V}
        if size == 448:
            rows = {v: r[::2] for v, r in rows.items()}
        ents = {v: entries(rows[v], {r["t"] for r in rows[v]}) for v in V}
        cells = []
        for tau in (1, 3, 5):
            x = np.sum([match(ents[v], acts[v], tau) for v in V], 0)
            cells.append(f"{f1(*x):.3f}")
        vf[size] = {v: f1(*match(ents[v], acts[v], 3)) for v in V}
        msd[size] = np.median([r["ms"] for v in V for r in rows[v]])
        L.append(f"| {size} × {size} | {msd[size] / 1000:.2f} | " + " | ".join(cells) + " |")
    L += ["", "Rule (EXPERIMENTS.md E187, fixed before): a smaller image replaces 448 × 448 if its time per look is ≥ 25 % lower and the "
          "lower end of its F1-at-3-s difference interval (per video) is ≥ −0.02:"]
    for size in (320, 224):
        d = [vf[size][v] - vf[448][v] for v in V]
        lo, hi = boot(d)
        ok = msd[size] <= 0.75 * msd[448] and lo >= -0.02
        L.append(f"- {size}: time {msd[size] / msd[448] - 1:+.0%}, F1 {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}: {'met' if ok else 'not met'}")
    Path("results/understanding/e187_image_size.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "look":
        look(sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:5]), *(float(x) for x in sys.argv[5:6]))
    elif cmd == "score187":
        score187()
    elif cmd == "gate":
        gate(sys.argv[2])
    else:
        score()
