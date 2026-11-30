"""E195: even grid, each look nudged toward a stop moment (k2/EXPERIMENTS.md E195). CPU, no model; look times only.

Grid every 4 s; for grid time g the look fires at the first frame in [g − Δ, g + Δ] whose stop score is ≥ the median of
past windows' maxima, else at g + Δ (observer busy 2 s). Δ 0.5 / 1.0 / 1.5 s; signals motion stop (E192), residual stop
and hand stop (E194). Selection on P03 halves against the plain grid; `confirm` on P04.
Usage: uv run python scripts/e195_snap.py select | confirm SIGNAL DELTA
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, boot, signflip, videos  # noqa: E402
from e192_moments import BUSY, MEASURES, evaluate, static_scores, units  # noqa: E402
from e194_moments import static  # noqa: E402

P = 4.0
SIGNALS = ["motion stop", "residual stop", "hand stop"]


def load(V):
    out = {}
    for v in V:
        z = dict(np.load(OUT / "signals_hand" / f"{v}.npz"))
        z["motion stop"] = static_scores(dict(np.load(OUT / "signals" / f"{v}.npz")))["motion stop"][0]
        out[v] = z
    return out


def snap(z, signal, delta):
    t = z["t"]
    sc = z["motion stop"] if signal == "motion stop" else static(z, signal)
    looks, maxima, free = [], [], -1.0
    g = 0.0
    while g < t[-1]:
        lo, hi = np.searchsorted(t, g - delta), np.searchsorted(t, g + delta, side="right")
        idx = range(max(lo, 0), min(hi, len(t)))
        thr = np.median(maxima[-150:]) if maxima and delta > 0 else -np.inf
        pick = None
        for i in idx:
            if t[i] >= free and sc[i] >= thr:
                pick = i
                break
        if pick is None and len(idx):
            cand = [i for i in idx if t[i] >= free]
            pick = cand[-1] if cand else None
        if pick is not None:
            looks.append(float(t[pick]))
            free = t[pick] + BUSY
        if len(idx):
            maxima.append(float(np.max(sc[list(idx)])))
        g += P
    return looks


def gains(Z, A, S, signal, delta):
    a = {v: snap(z, signal, delta) for v, z in Z.items()}
    b = {v: snap(z, signal, 0.0) for v, z in Z.items()}
    r, e = evaluate(Z, A, S, a), evaluate(Z, A, S, b)
    return {m: r[m] - e[m] for m in MEASURES} | {"rate": r["rate"]}


def ok(g):
    return g["actions seen early"] > 0 and g["actions ≥ 2 s seen"] >= -0.02 and g["steps seen"] >= -0.02


def select():
    Pv = [v for v in videos() if v.startswith("P03")]
    data = {h: (load(V), units(V)) for h, V in {"odd": Pv[0::2], "even": Pv[1::2]}.items()}
    L = ["# E195: even grid, each look nudged toward a stop moment; selection inside P03 (look times only, no model)", "",
         "Each cell: design minus the plain 4 s grid, in points, on that half.", "",
         "| Signal | Δ s | looks/min | early odd | ≥ 2 s odd | steps odd | early even | ≥ 2 s even | steps even | candidate |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    cands = []
    for signal in SIGNALS:
        for delta in (0.5, 1.0, 1.5):
            g = {h: gains(Z, A, S, signal, delta) for h, (Z, (A, S)) in data.items()}
            c = ok(g["odd"]) and ok(g["even"])
            f = lambda h, m: f"{100 * g[h][m]:+.1f}"  # noqa: E731
            L.append(f"| {signal} | {delta} | {g['odd']['rate']:.1f} | {f('odd', 'actions seen early')} | {f('odd', 'actions ≥ 2 s seen')} | "
                     f"{f('odd', 'steps seen')} | {f('even', 'actions seen early')} | {f('even', 'actions ≥ 2 s seen')} | "
                     f"{f('even', 'steps seen')} | {'yes' if c else ''} |")
            if c:
                cands.append((np.mean([g[h]["actions seen early"] for h in g]), signal, delta))
    L += ["", (f"Best candidate (frozen for P04): {max(cands)[1]}, Δ {max(cands)[2]}" if cands
               else "No candidate: P04 is not touched (E195 protocol).")]
    Path("results/understanding/e195_p03_halves.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(signal, delta):
    V = [v for v in videos() if v.startswith("P04")]
    Z, (A, S) = load(V), units(V)
    a = {v: snap(z, signal, delta) for v, z in Z.items()}
    b = {v: snap(z, signal, 0.0) for v, z in Z.items()}
    L = [f"# E195 confirmation on P04 ({len(V)} videos): {signal}, Δ {delta} s, against the plain 4 s grid", "",
         "| Measure | nudged | plain grid | per-video difference (95 % interval), p |", "|---|---|---|---|"]
    lo_ = {}
    for m, f in MEASURES.items():
        x = {v: f(A[v], S[v], a[v]) for v in V}
        y = {v: f(A[v], S[v], b[v]) for v in V}
        d = [np.mean(x[v]) - np.mean(y[v]) for v in V if x[v]]
        lo, hi = boot(d)
        lo_[m] = lo
        pool = lambda q: 100 * np.mean([w for v in V for w in q[v]])  # noqa: E731
        L.append(f"| {m} | {pool(x):.1f} % | {pool(y):.1f} % | {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f} |")
    met = lo_["actions seen early"] > 0 and lo_["actions ≥ 2 s seen"] >= -0.05 and lo_["steps seen"] >= -0.05
    L += ["", f"Rule (E193's, fixed before, against the plain grid): {'met' if met else 'not met'}."]
    Path("results/understanding/e195_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "select":
        select()
    else:
        confirm(sys.argv[2], float(sys.argv[3]))
