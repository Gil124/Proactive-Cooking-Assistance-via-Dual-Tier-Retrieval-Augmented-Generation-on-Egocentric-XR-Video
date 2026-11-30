"""E193: moments plus spreading (k2/EXPERIMENTS.md E193). CPU, no model; look times only, scored as E191 / E192.

E192: motion stop finds action starts (+6 points seen early on P04) but looks in bursts. Designs that keep the moment
signal and spread the looks, all with the observer busy 2 s per look (triggers while busy dropped):
- hazard: fire when u × Δ ≥ θ, where u is the score's percentile among its last 10 min of values and Δ the seconds since
  the last look; θ is steered after every frame toward the target rate (no clock, no fixed period).
- maxgap G: the E192 controller rule, plus a forced look after G s without one (G 5 / 6 / 8 / 10 / 12); the controller
  counts every look, so the total rate stays at the target.
- window: one look per window of 60 / rate s, at the first frame whose score is ≥ the median of past windows' maxima
  (prophet-inequality rule), else at the window's last frame.
Signals: motion stop (main), and ssim drop, depth peak, novelty vs last look in the hazard design for comparison.

`sweep`: P03, at 10 / 15 / 20 looks per minute, each design minus evenly spaced looks at its realised rate.
`confirm DESIGN SIGNAL RATE [G]`: the frozen design on P04 against evenly spaced looks with the same count per video.
"""
import bisect
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import boot, signflip, videos  # noqa: E402
from e192_moments import BUSY, FPS, MEASURES, Trigger, even, evaluate, load, static_scores, units  # noqa: E402

RATES = (10, 15, 20)


class Rank:
    """Percentile of a value among the last 10 min of values (causal)."""

    def __init__(self):
        self.win, self.order = deque(), []

    def __call__(self, s):
        self.win.append(s)
        bisect.insort(self.order, s)
        if len(self.win) > 2400:
            old = self.win.popleft()
            del self.order[bisect.bisect_left(self.order, old)]
        return bisect.bisect_left(self.order, s) / max(len(self.order) - 1, 1)


def score_stream(z, signal):
    if signal == "novelty vs last look":
        return None  # computed inside the loop (depends on the last look)
    sc, d = static_scores(z)[signal]
    return sc, d


def hazard(z, signal, rate):
    t, e = z["t"], z["emb"].astype(np.float32)
    ss = score_stream(z, signal)
    rank, logth, per_frame = Rank(), np.log(4.0), rate / 60 / FPS
    looks, free, last, anchor = [], -1.0, -1e9, e[0]
    for i in range(len(t)):
        if ss is None:
            s = 1 - float(e[i] @ anchor)
        else:
            j = i - ss[1]
            s = ss[0][j] if j >= 0 else 0.0
        u = rank(s)
        did = 0
        if t[i] >= free and u * (t[i] - last if looks else 4.0) >= np.exp(logth):
            looks.append(t[i])
            free, last, anchor, did = t[i] + BUSY, t[i], e[i], 1
        logth += 0.05 * (did - per_frame)
    return looks


def maxgap(z, signal, rate, G):
    t = z["t"]
    sc, d = static_scores(z)[signal]
    trig = Trigger("controller", rate)
    looks, free, last = [], -1.0, 0.0
    for i in range(len(t)):
        j = i - d
        fire = trig.fire(sc[j]) if j >= 0 else False
        did = 0
        if t[i] >= free and (fire or t[i] - last >= G):
            looks.append(t[i])
            free, last, did = t[i] + BUSY, t[i], 1
        trig.looked(did)
    return looks


def window(z, signal, rate):
    t = z["t"]
    sc, d = static_scores(z)[signal]
    P = 60.0 / rate
    looks, maxima, free = [], [], -1.0
    w0, wmax, done = 0.0, -np.inf, False
    for i in range(len(t)):
        if t[i] >= w0 + P:  # window closes
            maxima.append(wmax)
            w0, wmax, done = w0 + P, -np.inf, False
        j = i - d
        s = sc[j] if j >= 0 else -np.inf
        wmax = max(wmax, s)
        last_frame = t[i] + 1 / FPS >= w0 + P
        thr = np.median(maxima[-150:]) if maxima else np.inf
        if not done and t[i] >= free and (s >= thr or last_frame):
            looks.append(t[i])
            free, done = t[i] + BUSY, True
    return looks


def run(Z, design, signal, rate, G=None):
    f = {"hazard": lambda z: hazard(z, signal, rate), "maxgap": lambda z: maxgap(z, signal, rate, G),
         "window": lambda z: window(z, signal, rate)}[design]
    return {v: f(z) for v, z in Z.items()}


def designs():
    out = [("hazard", s, None) for s in ("motion stop", "ssim drop", "depth peak (StreamRAG)", "novelty vs last look")]
    out += [("maxgap", "motion stop", G) for G in (5, 6, 8, 10, 12)]
    out += [("window", "motion stop", None)]
    return out


def sweep():
    V = [v for v in videos() if v.startswith("P03")]
    Z, (A, S) = load(V), units(V)
    rows = []
    for rate in RATES:
        for design, signal, G in designs():
            looks = run(Z, design, signal, rate, G)
            r = evaluate(Z, A, S, looks)
            ev = {v: even(Z[v]["t"][-1], len(looks[v])) for v in V}
            e = evaluate(Z, A, S, ev)
            rows.append({"target": rate, "design": design, "signal": signal, "G": G, "rule": r, "even": e})
            print(rate, design, signal, G, round(r["rate"], 1), flush=True)
    Path("data/e185/e193_sweep.json").write_text(json.dumps(rows))
    L = ["# E193 sweep on P03 (21 videos): moments plus spreading (look times only, no model)", "",
         f"Observer busy {BUSY:g} s per look. Each cell: design minus evenly spaced looks with the same number of looks per "
         "video, in points. Primary (fixed before): actions seen early, with actions ≥ 2 s seen and steps seen not lower "
         "than −2 points.", ""]
    for rate in RATES:
        L += [f"## target {rate} looks/min", "", "| Design | signal | G | looks/min | " + " | ".join(MEASURES) + " |",
              "|---|---|---|---|" + "---|" * len(MEASURES)]
        for r in rows:
            if r["target"] != rate:
                continue
            cells = [f"{100 * (r['rule'][m] - r['even'][m]):+.1f}" for m in MEASURES]
            L.append(f"| {r['design']} | {r['signal']} | {r['G'] or '–'} | {r['rule']['rate']:.1f} | " + " | ".join(cells) + " |")
        L.append("| evenly spaced (value, last row's count) | – | – | – | " +
                 " | ".join(f"{100 * rows[-1]['even'][m]:.1f} %" for m in MEASURES) + " |")
        L.append("")
    Path("results/understanding/e193_sweep_p03.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(design, signal, rate, G=None):
    V = [v for v in videos() if v.startswith("P04")]
    Z, (A, S) = load(V), units(V)
    looks = run(Z, design, signal, rate, G)
    evl = {v: even(Z[v]["t"][-1], len(looks[v])) for v in V}
    clock = {v: list(np.arange(0, Z[v]["t"][-1], 4.0)) for v in V}
    L = [f"# E193 confirmation on P04 ({len(V)} videos): {design}, {signal}, {rate} looks/min" + (f", G {G}" if G else ""), "",
         f"Looks per minute: {evaluate(Z, A, S, looks)['rate']:.1f} (the 4 s clock: {evaluate(Z, A, S, clock)['rate']:.1f}). "
         "Against evenly spaced looks with the same number of looks per video.", "",
         "| Measure | design | evenly spaced | 4 s clock | per-video difference vs evenly spaced (95 % interval), p |",
         "|---|---|---|---|---|"]
    diffs = {}
    for m, f in MEASURES.items():
        a = {v: f(A[v], S[v], looks[v]) for v in V}
        b = {v: f(A[v], S[v], evl[v]) for v in V}
        c = {v: f(A[v], S[v], clock[v]) for v in V}
        d = [np.mean(a[v]) - np.mean(b[v]) for v in V if a[v]]
        lo, hi = boot(d)
        diffs[m] = (lo, hi)
        pool = lambda x: 100 * np.mean([y for v in V for y in x[v]])  # noqa: E731
        L.append(f"| {m} | {pool(a):.1f} % | {pool(b):.1f} % | {pool(c):.1f} % | {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), "
                 f"p = {signflip(d):.3f} |")
    ok = (diffs["actions seen early"][0] > 0, diffs["actions ≥ 2 s seen"][0] >= -0.05, diffs["steps seen"][0] >= -0.05)
    L += ["", "Rule (EXPERIMENTS.md E193, fixed before): (a) actions seen early beats evenly spaced looks with an interval "
          f"above 0: {'met' if ok[0] else 'not met'}; (b) lower end ≥ −0.05 for actions ≥ 2 s seen: "
          f"{'met' if ok[1] else 'not met'}, and for steps seen: {'met' if ok[2] else 'not met'}. "
          f"Overall: {'met' if all(ok) else 'not met'}."]
    Path("results/understanding/e193_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "sweep":
        sweep()
    else:
        confirm(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else None)
