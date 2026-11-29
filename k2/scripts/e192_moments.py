"""E192 step 2: which rule picks the right moments to look? (k2/EXPERIMENTS.md E192). CPU, no model.

Every rule runs causally on the stored per-frame signals (scripts/e192_frame_signals.py) and outputs look times; the
observer is busy BUSY s after each look, and a trigger while busy is dropped or deferred (looked at as soon as it is
free). No heartbeat, no maximum gap, no clock. Each rule is swept over its parameter: fixed thresholds (percentiles of
its score on the exploration videos) and running quantiles (fires when the score exceeds the (1 - r) quantile of its own
past scores). Looks are scored as E191 (seen = a look inside the unit; early = inside its first 3 s).

`sweep`: P03 only; for each rule / form / busy mode the curve of looks per minute vs each measure, read at 10, 15 and 20
looks per minute against evenly spaced looks at the same rate. Writes results/understanding/e192_sweep_p03.md and
data/e185/e192_sweep.json. `confirm RULE FORM MODE PARAM`: the frozen rule on P04 against evenly spaced looks with the
same number of looks per video (E192 rule). Writes results/understanding/e192_confirm_p04.md.
"""
import bisect
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, signflip, videos  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402
from k2_bench.gate import depth_scores  # noqa: E402

BUSY, FPS, HALF = 2.0, 4.0, 4  # observer seconds per look; signal rate; StreamRAG w / 2 (decision delay, frames)
RATES = (10, 15, 20)  # looks per minute = one every 6, 4, 3 s
SIG = OUT / "signals"


def units(V):
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [(x["start_timestamp"], x["end_timestamp"]) for x in nar if x["video_id"] == v and x["main_action_classes"]
                and x["main_action_classes"][0][0] in CLASSES] for v in V}
    steps = {v: [] for v in V}
    for r in json.load(open(hd_epic.ANN / "high-level" / "complete_recipes.json")).values():
        for c in r["captures"]:
            for segs in c["step_times"].values():
                for s in segs:
                    if s["video"] in steps:
                        steps[s["video"]].append((s["start"], s["end"]))
    return acts, steps


def coverage(looks, U, early=False):
    """Per unit: 1 if a look falls inside it (or inside its first 3 s)."""
    looks = np.asarray(looks)
    out = []
    for a, b in U:
        hi = min(b, a + 3) if early else b
        i = np.searchsorted(looks, a)
        out.append(float(i < len(looks) and looks[i] <= hi))
    return out


MEASURES = {"actions ≥ 2 s seen": lambda A, S, L: coverage(L, [u for u in A if u[1] - u[0] >= 2]),
            "actions seen early": lambda A, S, L: coverage(L, A, True),
            "steps seen": lambda A, S, L: coverage(L, S),
            "steps seen early": lambda A, S, L: coverage(L, S, True)}


# ---- per-frame scores (static rules: the score of frame i uses frames <= i, or i + HALF for depth) ----
def static_scores(z):
    e = z["emb"].astype(np.float32)
    c = np.append((e[:-1] * e[1:]).sum(1), 1.0)  # frame i vs i + 1
    prev_change = np.concatenate([[0.0], 1 - c[:-1]])  # frame i vs i - 1
    f = z["flow"]
    k = 8
    mean_before = np.array([f[max(0, i - k):i].mean() if i else f[0] for i in range(len(f))])
    ema, pe = e[0].copy(), np.zeros(len(e))  # prediction error: next embedding predicted by a moving average (α 0.3)
    for i in range(1, len(e)):
        pe[i] = 1 - float(e[i] @ ema) / (np.linalg.norm(ema) + 1e-9)
        ema = 0.7 * ema + 0.3 * e[i]
    return {"ssim drop": (1 - z["ssim"], 0),
            "prediction error": (pe, 0),
            "embedding change": (prev_change, 0),
            "depth peak (StreamRAG)": (depth_scores(c, 2 * HALF), HALF),
            "motion onset": (f - mean_before, 0),
            "motion stop": (mean_before - f, 0)}


class Trigger:
    """Fire decision for one score stream. threshold: s >= thr. quantile: s >= the (1 - q) quantile of the last 10 min of
    scores. controller: the same, with q steered after every frame so the long-run look rate approaches `target` looks
    per minute (stochastic approximation of the threshold, after event-triggered sampling under a rate constraint)."""

    def __init__(self, form, p):
        self.form, self.p, self.win, self.order = form, p, deque(), []
        self.q = p if form == "quantile" else 0.1
        self.per_frame = p / 60 / FPS if form == "controller" else None

    def fire(self, s):
        if self.form == "threshold":
            return s >= self.p
        self.win.append(s)
        bisect.insort(self.order, s)
        if len(self.win) > 2400:
            old = self.win.popleft()
            del self.order[bisect.bisect_left(self.order, old)]
        if len(self.win) < 40:  # 10 s of history before the quantile is trusted
            return False
        k = min(len(self.order) - 1, max(0, int((1 - self.q) * (len(self.order) - 1))))
        return s >= self.order[k]

    def looked(self, did):
        if self.per_frame is not None:  # one step per frame
            self.q = float(np.clip(self.q + 0.002 * (self.per_frame - did) * 4, 0.001, 0.9))


def run_static(t, score, delay, thr, mode, quantile=None, form=None):
    """Looks from a per-frame score: fire when score >= thr (or the running quantile), respecting BUSY."""
    trig = Trigger(form or ("quantile" if quantile is not None else "threshold"),
                   thr if thr is not None else quantile)
    looks, free, pending = [], -1.0, False
    for i in range(len(t)):
        j = i - delay  # the score that becomes known at frame i
        fire = trig.fire(score[j]) if j >= 0 else False
        ti, did = t[i], 0
        if ti >= free:
            if fire or (mode == "defer" and pending):
                looks.append(ti)
                free, pending, did = ti + BUSY, False, 1
        elif fire and mode == "defer":
            pending = True
        trig.looked(did)
    return looks


def run_novelty(t, e, thr, mode, ref="last", quantile=None, form=None):
    """Embedding novelty vs the last looked-at frame (ref=last) or the mean since the last look (ref=segment)."""
    trig = Trigger(form or ("quantile" if quantile is not None else "threshold"),
                   thr if thr is not None else quantile)
    looks, free, pending = [], -1.0, False
    anchor, acc, n = e[0], e[0].copy(), 1
    looks.append(t[0])
    free = t[0] + BUSY
    for i in range(1, len(t)):
        r = anchor if ref == "last" else acc / np.linalg.norm(acc)
        s = 1 - float(e[i] @ r)
        acc, n = acc + e[i], n + 1
        fire, did = trig.fire(s), 0
        if t[i] >= free:
            if fire or (mode == "defer" and pending):
                looks.append(t[i])
                free, pending, anchor, acc, n, did = t[i] + BUSY, False, e[i], e[i].copy(), 1, 1
        elif fire and mode == "defer":
            pending = True
        trig.looked(did)
    return looks


def even(t_end, n):
    return list(np.linspace(0, t_end, max(n, 1), endpoint=False)) if n else []


def load(V):
    return {v: dict(np.load(SIG / f"{v}.npz")) for v in V}


def schedules(Z, rule, form, mode, p):
    out = {}
    for v, z in Z.items():
        t = z["t"]
        if rule.startswith("novelty"):
            e = z["emb"].astype(np.float32)
            ref = "segment" if "segment" in rule else "last"
            out[v] = run_novelty(t, e, p if form == "threshold" else None, mode, ref,
                                 p if form != "threshold" else None, form)
        elif rule == "random":
            rng = np.random.default_rng(hash(v) % 2**32)
            out[v] = run_static(t, rng.random(len(t)), 0, 1 - p, mode)
        else:
            sc, d = static_scores(z)[rule]
            out[v] = run_static(t, sc, d, p if form == "threshold" else None, mode, p if form != "threshold" else None, form)
    return out


def evaluate(Z, A, S, looks):
    mins = sum(z["t"][-1] for z in Z.values()) / 60
    rate = sum(len(L) for L in looks.values()) / mins
    res = {"rate": rate}
    for m, f in MEASURES.items():
        xs = [x for v in Z for x in f(A[v], S[v], looks[v])]
        res[m] = float(np.mean(xs)) if xs else float("nan")
    return res


RULES = ["ssim drop", "embedding change", "prediction error", "depth peak (StreamRAG)", "motion onset", "motion stop", "novelty vs last look",
         "novelty vs segment mean", "random"]


def sweep():
    V = [v for v in videos() if v.startswith("P03")]
    Z, (A, S) = load(V), units(V)
    rows = []
    # evenly spaced reference at many rates
    for r in np.arange(4, 31, 1.0):
        looks = {v: even(z["t"][-1], int(round(z["t"][-1] / 60 * r))) for v, z in Z.items()}
        rows.append({"rule": "evenly spaced", "form": "-", "mode": "-", "p": float(r), **evaluate(Z, A, S, looks)})
    pct = (50, 60, 70, 75, 80, 85, 90, 93, 95, 97, 98, 99, 99.5)
    for rule in RULES:
        forms = [("quantile", [0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]),
                 ("controller", [6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 20.0, 24.0])]
        if rule == "random":
            forms = [("threshold", [0.02, 0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.3, 0.5])]
        else:
            if rule.startswith("novelty"):
                grid = [0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2, 0.25, 0.3, 0.4]
            else:
                allsc = np.concatenate([static_scores(z)[rule][0] for z in Z.values()])
                grid = [float(np.percentile(allsc, q)) for q in pct]
            forms.append(("threshold", grid))
        for form, grid in forms:
            for mode in ("drop", "defer"):
                for p in grid:
                    rows.append({"rule": rule, "form": form, "mode": mode, "p": float(p),
                                 **evaluate(Z, A, S, schedules(Z, rule, form, mode, p))})
                print(rule, form, mode, "done", flush=True)
    (OUT / "e192_sweep.json").write_text(json.dumps(rows))
    report(rows)


def at_rate(pts, rate, m):
    """Measure m read at `rate` looks per minute, by linear interpolation on the curve (None outside it)."""
    pts = sorted((p["rate"], p[m]) for p in pts)
    xs, ys = [x for x, _ in pts], [y for _, y in pts]
    if not xs or rate < xs[0] or rate > xs[-1]:
        return None
    return float(np.interp(rate, xs, ys))


def report(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r["rule"], r["form"], r["mode"]), []).append(r)
    ev = groups[("evenly spaced", "-", "-")]
    L = ["# E192 sweep on P03 (20 videos): which rule picks the right moments? (look times only, no model)", "",
         f"Observer busy {BUSY:g} s per look. No heartbeat, no maximum gap. Each cell: the rule's value read at that rate "
         "minus evenly spaced looks at the same rate, in points (− = worse than even spacing; blank = the rule never "
         "reaches that rate).", ""]
    for m in MEASURES:
        L += [f"## {m}", "", "| Rule | form | busy | " + " | ".join(f"{r}/min" for r in RATES) + " |",
              "|---|---|---|" + "---|" * len(RATES)]
        L.append("| evenly spaced (value) | – | – | " + " | ".join(f"{100 * at_rate(ev, r, m):.1f} %" for r in RATES) + " |")
        for k, pts in groups.items():
            if k[0] == "evenly spaced":
                continue
            cells = []
            for r in RATES:
                x = at_rate(pts, r, m)
                cells.append("" if x is None else f"{100 * (x - at_rate(ev, r, m)):+.1f}")
            L.append(f"| {k[0]} | {k[1]} | {k[2]} | " + " | ".join(cells) + " |")
        L.append("")
    Path("results/understanding/e192_sweep_p03.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(rule, form, mode, p):
    V = [v for v in videos() if v.startswith("P04")]
    Z, (A, S) = load(V), units(V)
    looks = schedules(Z, rule, form, mode, p)
    evl = {v: even(Z[v]["t"][-1], len(looks[v])) for v in V}
    L = [f"# E192 confirmation on P04 ({len(V)} videos): {rule}, {form}, {mode}, parameter {p:g}", "",
         f"Looks per minute: {evaluate(Z, A, S, looks)['rate']:.1f}. Against evenly spaced looks with the same number of "
         "looks per video.", "", "| Measure | rule | evenly spaced | per-video difference (95 % interval), p |", "|---|---|---|---|"]
    diffs = {}
    for m, f in MEASURES.items():
        a = {v: f(A[v], S[v], looks[v]) for v in V}
        b = {v: f(A[v], S[v], evl[v]) for v in V}
        d = [np.mean(a[v]) - np.mean(b[v]) for v in V if a[v]]
        lo, hi = boot(d)
        diffs[m] = (lo, hi)
        pa = np.mean([x for v in V for x in a[v]])
        pb = np.mean([x for v in V for x in b[v]])
        L.append(f"| {m} | {100 * pa:.1f} % | {100 * pb:.1f} % | {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f} |")
    ok_a = diffs["actions ≥ 2 s seen"][0] > 0
    ok_b = diffs["steps seen early"][0] >= -0.05
    L += ["", "Rule (EXPERIMENTS.md E192, fixed before): (a) actions ≥ 2 s seen beats evenly spaced looks with an interval "
          f"above 0: {'met' if ok_a else 'not met'}; (b) steps seen early, lower end ≥ −0.05: {'met' if ok_b else 'not met'}. "
          f"Overall: {'met' if ok_a and ok_b else 'not met'}."]
    Path("results/understanding/e192_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "sweep":
        sweep()
    else:
        confirm(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]))
