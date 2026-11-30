"""E194 step 2: hand-oriented signals for picking moments (k2/EXPERIMENTS.md E194). CPU, no model; look times only.

Scores per frame from scripts/e194_hand_signals.py: residual motion / hand-zone motion as onset (rise over the last 2 s)
and stop (fall), and local change vs the last look (mean of the top quarter of 4 × 4-pixel cell differences between the
32 × 32 thumbnails). Designs at 15 looks/min, observer busy 2 s: alone (E192 controller), hazard (E193), maxgap G 6 / 8.
Selection inside P03 (odd / even halves, both directions); the best candidate, if any, is checked once on P04 with
scripts/e193_spread.py's rule. Writes results/understanding/e194_p03_halves.md (and e194_confirm_p04.md).
Usage: uv run python scripts/e194_moments.py select | confirm DESIGN SIGNAL [G]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import OUT, boot, signflip, videos  # noqa: E402
from e192_moments import BUSY, FPS, MEASURES, Trigger, even, evaluate, units  # noqa: E402
from e193_spread import Rank  # noqa: E402

RATE = 15.0
SIGNALS = ["residual onset", "residual stop", "hand onset", "hand stop", "local change vs last look"]


def load(V):
    return {v: dict(np.load(OUT / "signals_hand" / f"{v}.npz")) for v in V}


def static(z, name):
    x = z["residual"] if name.startswith("residual") else z["hand"]
    k = 8
    before = np.array([x[max(0, i - k):i].mean() if i else x[0] for i in range(len(x))])
    return x - before if name.endswith("onset") else before - x


def local_change(a, b):
    d = np.abs(a.astype(np.int16) - b.astype(np.int16)).reshape(8, 4, 8, 4).mean((1, 3)).ravel()
    return float(np.sort(d)[-16:].mean())


def schedule(z, signal, design, G=None):
    t = z["t"]
    st = None if signal == "local change vs last look" else static(z, signal)
    trig, rank, logth, per_frame = Trigger("controller", RATE), Rank(), np.log(4.0), RATE / 60 / FPS
    looks, free, last, ref = [], -1.0, 0.0, z["thumb"][0]
    for i in range(len(t)):
        s = local_change(z["thumb"][i], ref) if st is None else st[i]
        did = 0
        if design == "hazard":
            u = rank(s)
            if t[i] >= free and u * (t[i] - last if looks else 4.0) >= np.exp(logth):
                did = 1
        else:
            fire = trig.fire(s)
            if t[i] >= free and (fire or (design == "maxgap" and t[i] - last >= G)):
                did = 1
        if did:
            looks.append(t[i])
            free, last, ref = t[i] + BUSY, t[i], z["thumb"][i]
        if design == "hazard":
            logth += 0.05 * (did - per_frame)
        else:
            trig.looked(did)
    return looks


DESIGNS = [(d, s, G) for s in SIGNALS for d, G in (("alone", None), ("hazard", None), ("maxgap", 6), ("maxgap", 8))]


def gains(Z, A, S, design, signal, G):
    looks = {v: schedule(z, signal, design, G) for v, z in Z.items()}
    ev = {v: even(Z[v]["t"][-1], len(looks[v])) for v in Z}
    r, e = evaluate(Z, A, S, looks), evaluate(Z, A, S, ev)
    return {m: r[m] - e[m] for m in MEASURES} | {"rate": r["rate"]}


def ok(g):
    return g["actions seen early"] > 0 and g["actions ≥ 2 s seen"] >= -0.02 and g["steps seen"] >= -0.02


def select():
    P = [v for v in videos() if v.startswith("P03")]
    halves = {"odd": P[0::2], "even": P[1::2]}
    data = {h: (load(V), units(V)) for h, V in halves.items()}
    rows = []
    for design, signal, G in DESIGNS:
        g = {h: gains(Z, A, S, design, signal, G) for h, (Z, (A, S)) in data.items()}
        rows.append({"design": design, "signal": signal, "G": G, **{h: g[h] for h in g}})
        print(design, signal, G, {h: round(100 * g[h]["actions seen early"], 1) for h in g}, flush=True)
    Path(OUT / "e194_select.json").write_text(json.dumps(rows))
    L = ["# E194: hand-oriented signals, selection inside P03 (odd / even halves; look times only, no model)", "",
         "Each cell: design minus evenly spaced looks with the same count, in points, on that half. A candidate must have "
         "actions seen early > 0 and the two coverage measures ≥ −2 points on both halves.", "",
         "| Design | signal | G | looks/min (odd) | early odd | ≥ 2 s odd | steps odd | early even | ≥ 2 s even | steps even | candidate |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    cands = []
    for r in rows:
        c = ok(r["odd"]) and ok(r["even"])
        f = lambda h, m: f"{100 * r[h][m]:+.1f}"  # noqa: E731
        L.append(f"| {r['design']} | {r['signal']} | {r['G'] or '–'} | {r['odd']['rate']:.1f} | {f('odd', 'actions seen early')} | "
                 f"{f('odd', 'actions ≥ 2 s seen')} | {f('odd', 'steps seen')} | {f('even', 'actions seen early')} | "
                 f"{f('even', 'actions ≥ 2 s seen')} | {f('even', 'steps seen')} | {'yes' if c else ''} |")
        if c:
            cands.append((np.mean([r[h]["actions seen early"] for h in ("odd", "even")]), r))
    if cands:
        best = max(cands, key=lambda x: x[0])[1]
        L += ["", f"Best candidate (frozen for P04): {best['design']}, {best['signal']}" + (f", G {best['G']}" if best["G"] else "")]
    else:
        L += ["", "No candidate: P04 is not touched (E194 protocol)."]
    Path("results/understanding/e194_p03_halves.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(design, signal, G=None):
    V = [v for v in videos() if v.startswith("P04")]
    Z, (A, S) = load(V), units(V)
    looks = {v: schedule(z, signal, design, G) for v, z in Z.items()}
    evl = {v: even(Z[v]["t"][-1], len(looks[v])) for v in V}
    L = [f"# E194 confirmation on P04 ({len(V)} videos): {design}, {signal}" + (f", G {G:g}" if G else ""), "",
         f"Looks per minute: {evaluate(Z, A, S, looks)['rate']:.1f}. Against evenly spaced looks with the same count per video.", "",
         "| Measure | design | evenly spaced | per-video difference (95 % interval), p |", "|---|---|---|---|"]
    d_lo = {}
    for m, f in MEASURES.items():
        a = {v: f(A[v], S[v], looks[v]) for v in V}
        b = {v: f(A[v], S[v], evl[v]) for v in V}
        d = [np.mean(a[v]) - np.mean(b[v]) for v in V if a[v]]
        lo, hi = boot(d)
        d_lo[m] = lo
        pool = lambda x: 100 * np.mean([y for v in V for y in x[v]])  # noqa: E731
        L.append(f"| {m} | {pool(a):.1f} % | {pool(b):.1f} % | {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f} |")
    met = d_lo["actions seen early"] > 0 and d_lo["actions ≥ 2 s seen"] >= -0.05 and d_lo["steps seen"] >= -0.05
    L += ["", f"Rule (E193's, fixed before): {'met' if met else 'not met'}."]
    Path("results/understanding/e194_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "select":
        select()
    else:
        confirm(sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else None)
