"""FU23: does the recipe's step order help date steps on K2's frozen HD-EPIC logs? (k2/EXPERIMENTS.md FU23). CPU.

HD-EPIC dev recipe captures; a multi-video capture is one timeline (its videos end to end). Each look's food + action +
thing text and each step's text embedded with K2's text encoder; a look's score for a step = cosine averaged over the
looks within ±5 s. F0: each step at its peak look. F1: steps at strictly increasing looks in the listed order, maximum
summed score (DP). F1-shuffled: the same with a random step order (5 seeds). Order only: steps spread evenly in order.
Arms: K2 v3 (e189_current), E199 live, E207 live. Writes results/fusion/fu23_step_order.md.
Usage: uv run python scripts/fusion/fu23_step_order.py [--smoke]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e185_hd_epic import OUT, boot, signflip  # noqa: E402
from fu17_ingredients import RECIPES  # noqa: E402
from k2_bench import textenc  # noqa: E402
from k2_bench.paths import load_config  # noqa: E402

ARMS = {"K2 v3 (every 4 s)": "e189_current", "live, one frame (E199)": "e199_live",
        "live, two frames + definitions (E207)": "e207_live_defs"}
SMOOTH, TOLS, SEEDS = 5.0, (10, 30, 60), 5
NONE = {"none", "none visible", ""}


def captures():
    dev = {p.stem for p in (OUT / "e207_live_defs").glob("*.jsonl")}
    C = []
    for rid, r in json.loads(RECIPES.read_text()).items():
        for i, c in enumerate(r["captures"]):
            if not set(c["videos"]) & dev:
                continue
            steps = [(s, r["steps"][s], [(x["video"], x["start"]) for x in c["step_times"].get(s, [])]) for s in r["steps"]]
            C.append({"id": f"{rid}#{i}", "videos": c["videos"], "steps": [x for x in steps if x[2]]})
    return C


def look_text(r):
    t = r["text"]
    return "; ".join(x for x in (t.get(f) or "" for f in ("food", "action", "thing")) if x.strip().lower() not in NONE)


def align(S, order):
    """Strictly increasing look indices for the steps in `order`, maximising the summed score. S: steps × looks."""
    n, m = len(order), S.shape[1]
    D = np.full((n, m), -np.inf)
    B = np.zeros((n, m), int)
    D[0] = S[order[0]]
    for i in range(1, n):
        best, arg = -np.inf, -1
        for j in range(i, m):
            if D[i - 1, j - 1] > best:
                best, arg = D[i - 1, j - 1], j - 1
            D[i, j] = best + S[order[i], j]
            B[i, j] = arg
    j = int(np.argmax(D[n - 1]))
    out = [0] * n
    for i in range(n - 1, -1, -1):
        out[i] = j
        j = B[i, j]
    return {order[i]: out[i] for i in range(n)}


def kendall(x):
    p = [int(a < b) - int(a > b) for i, a in enumerate(x) for b in x[i + 1:]]
    return np.mean(p) if p else np.nan


def main(smoke):
    C = captures()[:2] if smoke else captures()
    enc = load_config("k2_memory")["text_encoder"]
    R, taus = {}, []
    for arm, d in ARMS.items():
        R[arm] = {}
        for c in C:
            off, T, txt = {}, 0.0, []
            for v in c["videos"]:
                rows = [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")]
                off[v] = T
                txt += [(T + r["t"], look_text(r)) for r in rows]
                T += rows[-1]["t"] + 2
            ts = np.array([t for t, _ in txt])
            uniq = sorted({x for _, x in txt if x})
            E = dict(zip(uniq, textenc.embed(uniq, enc))) if uniq else {}
            St = textenc.embed([s[1] for s in c["steps"]], enc)
            raw = np.array([St @ E[x] if x else np.zeros(len(c["steps"])) for _, x in txt]).T  # steps × looks
            lo, hi = np.searchsorted(ts, ts - SMOOTH), np.searchsorted(ts, ts + SMOOTH, side="right")
            cs = np.concatenate([np.zeros((raw.shape[0], 1)), np.cumsum(raw, 1)], 1)
            S = (cs[:, hi] - cs[:, lo]) / (hi - lo)
            onset = np.array([min(off[v] + t for v, t in s[2] if v in off) for s in c["steps"]])
            n = len(c["steps"])
            if arm == next(iter(ARMS)):
                taus.append(kendall(list(onset)))
            pred = {"F0 (no order)": ts[S.argmax(1)],
                    "F1 (recipe order)": ts[[align(S, list(range(n)))[i] for i in range(n)]],
                    "order only (no perception)": np.arange(n) * T / n}
            sh = []
            for seed in range(SEEDS):
                perm = list(np.random.default_rng(seed).permutation(n))
                a = align(S, perm)
                sh.append(ts[[a[i] for i in range(n)]])
            per = {k: {tol: np.mean(np.abs(p - onset) <= tol) for tol in TOLS} | {"mae": np.median(np.abs(p - onset))}
                   for k, p in pred.items()}
            per["F1-shuffled (control)"] = {tol: np.mean([np.mean(np.abs(p - onset) <= tol) for p in sh]) for tol in TOLS} | {
                "mae": np.mean([np.median(np.abs(p - onset)) for p in sh])}
            R[arm][c["id"]] = per | {"n": n}
        print(arm, "done", flush=True)
    ids = [c["id"] for c in C]
    keys = ["F0 (no order)", "F1 (recipe order)", "F1-shuffled (control)", "order only (no perception)"]
    L = ["# FU23: recipe step order on K2's frozen HD-EPIC logs (dev captures; onsets objective)", "",
         f"{len(ids)} captures, {sum(R[next(iter(ARMS))][i]['n'] for i in ids)} timed steps; mean over captures of the share "
         f"of steps dated within the tolerance. Annotated onsets follow the listed order: Kendall τ mean {np.nanmean(taus):.2f} "
         f"(1 = always).", "", "| Log | Prediction | ±10 s | ±30 s | ±60 s | median abs. error (s) |", "|---|---|---|---|---|---|"]
    for arm in ARMS:
        for k in keys:
            L.append(f"| {arm} | {k} | " + " | ".join(f"{np.mean([R[arm][i][k][t] for i in ids]):.0%}" for t in TOLS)
                     + f" | {np.median([R[arm][i][k]['mae'] for i in ids]):.0f} |")
    new = list(ARMS)[2]
    L += ["", "Per-capture differences at ±30 s (bootstrap 95 %; sign-flip p):"]
    lo = {}
    for a, b, lab in ((new, new, "(a) F1 − F0"), (new, new, "(b) F1 − F1-shuffled"), (new, new, "(c) F1 − order only"),
                      (new, list(ARMS)[0], "E207 − K2 v3 under F1 (reported)")):
        ref = {"(a)": "F0 (no order)", "(b)": "F1-shuffled (control)", "(c)": "order only (no perception)"}.get(lab[:3], "F1 (recipe order)")
        d = [R[a][i]["F1 (recipe order)"][30] - R[b][i][ref][30] for i in ids]
        lw, hi = boot(d)
        lo[lab[:3]] = lw
        L.append(f"- {lab}: {np.mean(d):+.3f} ({lw:+.3f} … {hi:+.3f}; p {signflip(d):.3f})")
    met = all(lo[k] > 0 for k in ("(a)", "(b)", "(c)"))
    L += ["", f"Rule (EXPERIMENTS.md FU23, fixed before): (a), (b) and (c) intervals above 0 on E207's log: {'met' if met else 'not met'}."]
    if not smoke:
        Path("results/fusion/fu23_step_order.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--smoke" in sys.argv)
