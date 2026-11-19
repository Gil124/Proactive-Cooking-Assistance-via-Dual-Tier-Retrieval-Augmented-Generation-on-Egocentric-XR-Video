"""E62: paced live prototype — the online step tracker every second, K2's observer every 4 s (k2/EXPERIMENTS.md E62).
No API; Mac (MPS + MLX).

1 fps frames of one dev video, paced to the wall clock. Per frame: SigLIP 2 + DINOv2 → FU9's logistic heads (trained on
the other 13 dev videos) → late fusion (normalised geometric mean, E57) → `other` × γ (E57's online γ) → one forward step
of FU9's online DAG tracker. A thread runs K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame every 4 s.
Writes data/e62/{v}.jsonl and results/e62_live.md (agreement with the offline pipeline on stored features, delays).
Usage: uv run python scripts/proto_live.py [video] [seconds]
"""
import json
import os
import sys
import threading
import time
from pathlib import Path

import numpy as np

V = sys.argv[1] if len(sys.argv) > 1 else "16_3"
SECONDS = float(sys.argv[2]) if len(sys.argv) > 2 else 300.0
OBS_EVERY = 4.0
os.environ["K2_OBSERVE"] = "food_any"
sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import fu9_soft as F9  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
LABS = STEPS + ["bg"]
OTHER = LABELS.index("other")
THREE = os.environ.get("PROTO_HEADS") == "3"  # E64: + Qwen3-VL-Embedding-2B (the robust three-head fusion)
WITH_OBS = os.environ.get("PROTO_OBS", "1") == "1"  # E64 (b): no observer
TRIG = float(os.environ.get("PROTO_TRIG", "0"))  # E67: observer on the tracker's step changes (≥ 3 s apart), else every TRIG s
ENCS = ("siglip2_so400m", "dinov2_l14") + (("qwen3vl_emb2b",) if THREE else ())
FUSED = "e54_late3" if THREE else "e57_sig_dino"
DEGRADE = os.environ.get("PROTO_DEGRADE") == "1"  # E68: while the observer runs, only SigLIP 2 + DINOv2 (pair γ)
TAG = ("_deg" if DEGRADE else "") + ("_3h" if THREE else "") + ("" if WITH_OBS else "_noobs") + (f"_trig{TRIG:.0f}" if TRIG else "")
OUT = Path("data/e62")


def head(enc):
    """FU9's lovo logistic head for V on `enc` (as fu9_soft.heads, trained on the other dev videos)."""
    F9.ENC = enc
    tr = [u for u in DEV if u != V]
    data = {u: F9.seconds(u) for u in tr}
    X = np.concatenate([data[u][1] for u in tr])
    y = np.array([r["gold"] if r["gold"] in STEPS else "other" for u in tr for r in data[u][0]])
    sc = StandardScaler().fit(X)
    clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(X), y)

    def predict(e):
        e = e / (np.linalg.norm(e) + 1e-8)
        p = clf.predict_proba(sc.transform(e[None].astype(np.float32)))[0]
        return np.array([p[list(clf.classes_).index(l)] if l in clf.classes_ else 1e-3 for l in LABELS])
    return predict


def fuse(ps, g):
    G = np.exp(np.mean([np.log(np.clip(p, 1e-6, 1)) for p in ps], 0))
    G = G / G.sum()
    G[OTHER] *= g
    return G


class Online:
    """One forward step per second of FU9's DAG tracker (fu9_soft.track with lag 0, β = 1)."""

    def __init__(self, stay):
        F9.f3.P_START = F9.P_START_S
        self.S, self.T = F9.f3.build("dag", stay)
        self.col = [LABELS.index(c if c != "bg" else "other") for _, c in self.S]
        self.a = None

    def step(self, P):
        B = P[self.col] + 1e-6
        if self.a is None:
            pi = np.array([1.0 if (not d and c == "bg") else 0.0 for d, c in self.S])
            a = pi * B
        else:
            a = (self.a @ self.T) * B
        self.a = a / a.sum()
        m = [self.a[[i for i, (_, c) in enumerate(self.S) if c == l]].sum() for l in LABS]
        return LABS[int(np.argmax(m))]


def offline(g):
    """The same tracker on the stored features' fused posteriors (data/e44_post/e57_sig_dino), per stored second."""
    z = np.load(f"data/e44_post/{FUSED}/{V}.npz")
    P = z["P"].copy()
    P[:, OTHER] *= g
    trk = Online(F9.stay_fit([u for u in DEV if u != V]))
    return z["t"], [trk.step(p) for p in P]


def main():
    import torch

    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    G = json.load(open("results/fusion/e57_e56b_online_gamma.json"))
    g, g2 = G[FUSED][V], G["e57_sig_dino"][V]
    heads = [head(e) for e in ENCS]
    F9.ENC = "siglip2_so400m"
    enc = [load_model(e, "mps") for e in ENCS if e != "qwen3vl_emb2b"]
    if THREE:
        from e44c_qwen3vl_embed import load as load_qwen  # sentence-transformers, as E44c's stored features

        class _Q:
            def __init__(self):
                self.m = load_qwen()

            def observe(self, f):
                from PIL import Image
                return type("O", (), {"emb": self.m.encode([Image.fromarray(f)], convert_to_numpy=True)[0]})()
        enc.append(_Q())
    obs = load_model("qwen35_4b_mlx4", "mps") if WITH_OBS else None
    if obs:
        obs.reset()
    frames = sample_frames(captaincook4d.video_path(V), 1.0, SECONDS)  # decoded as the loop goes, like a camera (16 GB Mac)
    first = next(frames)
    for m in enc:  # warm-up, not timed
        m.observe(first[1])
    trk = Online(F9.stay_fit([u for u in DEV if u != V]))
    latest, notes, stop, wake, busy = {}, [], threading.Event(), threading.Event(), threading.Event()

    def triggered():
        """E67: one call per wake (set by the main loop at a step change or after TRIG s without a call)."""
        while not stop.is_set():
            if not wake.wait(0.05):
                continue
            wake.clear()
            busy.set()
            vt, wt, f = latest["t"], latest["wall"], latest["f"]
            obs.t_now = vt
            o = obs.observe(f)
            busy.clear()
            notes.append({"t": vt, "delay_s": time.perf_counter() - wt, "trigger": latest.get("why"),
                          "text": getattr(o, "text", None) or str(o)})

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
            k = max(k + 1, int((time.perf_counter() - t0) // OBS_EVERY) + 1)  # skip slots missed while busy

    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    t0 = time.perf_counter()
    th = threading.Thread(target=triggered if TRIG else observer, **({} if TRIG else {"args": (t0,)}), daemon=True)
    prev, last_call = None, -1e9
    if WITH_OBS:
        th.start()
    for i, (vt, f) in enumerate(__import__("itertools").chain([first], frames)):
        wall = t0 + i
        wait = wall - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        latest.update(t=vt, wall=wall, f=f)
        deg = DEGRADE and busy.is_set()
        ps = []
        for m, h in list(zip(enc, heads))[:2 if deg else None]:
            ps.append(h(np.asarray(m.observe(f).emb, dtype=np.float32)))
        torch.mps.synchronize()
        step = trk.step(fuse(ps, g2 if deg else g))
        if TRIG and WITH_OBS and ((prev is not None and step != prev and vt - last_call >= 3.0) or vt - last_call >= TRIG):
            latest["why"] = "change" if prev is not None and step != prev else "floor"
            last_call = vt
            wake.set()  # a trigger while the observer is busy is served at its next free moment, on the latest frame
        prev = step
        rows.append({"t": vt, "step": step, "delay_s": time.perf_counter() - wall, "degraded": deg})
    stop.set()
    if WITH_OBS:
        th.join(timeout=30)
    with open(OUT / f"{V}{TAG}.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        for n in notes:
            fh.write(json.dumps({"note": n}, default=str) + "\n")
    score(rows, notes, g)


def score(rows, notes, g):
    ot, oc = offline(g)
    k = np.abs(ot[None, :] - np.array([r["t"] for r in rows])[:, None]).argmin(1)
    same = np.mean([r["step"] == oc[j] for r, j in zip(rows, k)])
    near = np.abs(ot[k] - np.array([r["t"] for r in rows])).max()
    d = np.array([r["delay_s"] for r in rows])
    nd = np.array([n["delay_s"] for n in notes]) if notes else np.array([np.nan])
    ok = same >= 0.95 and np.percentile(d, 95) <= 1.0 and (not WITH_OBS or np.nanpercentile(nd, 95) <= 4.0)
    if DEGRADE:  # E68's rule
        ok = same >= 0.90 and np.percentile(d, 95) <= 1.5 and d.max() <= 5.0 and np.nanpercentile(nd, 95) <= 6.0
    elif TRIG:  # E67's rule
        ok = same >= 0.95 and np.percentile(d, 95) <= 2.0 and d.max() <= 10.0 and np.median(d[-60:]) <= 1.0 and np.nanpercentile(nd, 95) <= 6.0
    L = [f"# {'E68' if DEGRADE else 'E67' if TRIG else 'E64' if THREE or not WITH_OBS else 'E62'} — paced live prototype on {V} (first {SECONDS:.0f} s){TAG}", "",
         f"Encoders {' + '.join(ENCS)} (MPS) → lovo heads → late fusion → `other` × γ = {g} → online DAG tracker, one frame per "
         f"wall-clock second; " + (f"K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame at each tracker step change (≥ 3 s apart) or after {TRIG:.0f} s without a call." if TRIG else f"K2 v3's observer (Qwen3.5 4B MLX, food_any) on the latest frame every {OBS_EVERY:.0f} s." if WITH_OBS else "no observer."), "",
         "| Measure | Value | Rule |", "|---|---|---|",
         f"| live vs offline step, same second | {same:.1%} of {len(rows)} s (time match ≤ {near:.2f} s) | ≥ {90 if DEGRADE else 95} % |",
         f"| tracker update after its frame: median / p95 / max / last-60 s median | {np.median(d):.2f} / {np.percentile(d, 95):.2f} / {d.max():.2f} / {np.median(d[-60:]):.2f} s | " + ("p95 ≤ 1.5, max ≤ 5 s |" if DEGRADE else "p95 ≤ 2.0, max ≤ 10, last-60 median ≤ 1.0 s |" if TRIG else "p95 ≤ 1.0 s |"),
         f"| observer note after its frame: median / p95 ({len(notes)} notes{', ' + str(sum(n.get('trigger') == 'change' for n in notes)) + ' at step changes' if TRIG else ''}) | {np.nanmedian(nd):.2f} / {np.nanpercentile(nd, 95):.2f} s | p95 ≤ {6.0 if TRIG else 4.0} s |",
         f"| seconds on the pair while the observer ran | {sum(r.get('degraded', False) for r in rows)} of {len(rows)} | – |",
         f"| steps called (live) | {sum(r['step'] != 'bg' for r in rows)} of {len(rows)} s | – |", "",
         f"Rule (EXPERIMENTS.md {'E68' if DEGRADE else 'E67' if TRIG else 'E64' if THREE or not WITH_OBS else 'E62'}, fixed before): {'met' if ok else 'not met'}.", "",
         "First observer notes (for reading):", ""] + [f"- {n['t']:.0f} s (+{n['delay_s']:.1f} s): {str(n['text'])[:120]}" for n in notes[:5]]
    Path(f"results/e62_live{TAG}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
