"""E198: skip looks when the view has not changed (k2/EXPERIMENTS.md E198). CPU, no model; re-scores E197's dense run.

E197: a look every 2 s beats K2 v3, and every other look of the same run only ties it, so the rate is the lever. Here the
gate is turned around: instead of choosing when to look, it chooses which of the dense looks to skip. A look is skipped
when the frame differs little from the last kept look: change at or below the running `save` quantile of the change
values seen at the last 10 min of candidate looks (the first 20 looks always kept). Signals: local change between 32 × 32
thumbnails (E194) and DINOv2 CLS change (E192). Compared with evenly dropping the same number of looks per video.
F1 at 3 s (merge rule with no minimum, E197) and E192's coverage measures.
`select`: P03, picks the signal (mean F1 gain over even dropping at 50 % saved). `confirm SIGNAL`: P04, once.
"""
import bisect
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, signflip, videos  # noqa: E402
from e192_moments import MEASURES, units  # noqa: E402
from e194_moments import local_change  # noqa: E402
from e196_min_event import entries  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

SIGNALS = ("thumbnail change", "embedding change")
SAVES = (0.25, 0.5)


def data(V):
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    rows = {v: [json.loads(x) for x in open(OUT / "e189_cached2_2s" / f"{v}.jsonl")] for v in V}
    sig = {v: dict(np.load(OUT / "signals" / f"{v}.npz")) | {"thumb": np.load(OUT / "signals_hand" / f"{v}.npz")["thumb"]}
           for v in V}
    return acts, rows, sig


def kept(rows, z, signal, save):
    ts = np.array([r["t"] for r in rows])
    idx = np.abs(z["t"][None, :] - ts[:, None]).argmin(1)  # the 4 fps frame of each look
    emb = z["emb"].astype(np.float32)
    emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9
    win, order, keep, ref = deque(), [], [], idx[0]
    for k, i in enumerate(idx):
        c = local_change(z["thumb"][i], z["thumb"][ref]) if signal == "thumbnail change" else 1 - float(emb[i] @ emb[ref])
        thr = order[min(len(order) - 1, int(save * (len(order) - 1)))] if len(order) >= 20 else -np.inf
        if k < 20 or c > thr:
            keep.append(ts[k])
            ref = i
        win.append(c)
        bisect.insort(order, c)
        if len(win) > 300:
            del order[bisect.bisect_left(order, win.popleft())]
    return keep


def evenly(rows, n):
    ts = [r["t"] for r in rows]
    return [ts[i] for i in sorted(set(np.round(np.linspace(0, len(ts) - 1, n)).astype(int)))]


def compare(V, signal, save, acts, rows, sig, A=None, S=None):
    out = {}
    for v in V:
        k = kept(rows[v], sig[v], signal, save)
        e = evenly(rows[v], len(k))
        out[v] = {"n": len(k), "N": len(rows[v]), "skip": match(entries(rows[v], set(k), 0.0), acts[v], 3),
                  "even": match(entries(rows[v], set(e), 0.0), acts[v], 3), "k": k, "e": e}
        if A is not None:
            out[v]["cov"] = {m: (np.mean(f(A[v], S[v], k)) if f(A[v], S[v], k) else np.nan,
                                 np.mean(f(A[v], S[v], e)) if f(A[v], S[v], e) else np.nan) for m, f in MEASURES.items()}
    return out


def select():
    V = [v for v in videos() if v.startswith("P03")]
    acts, rows, sig = data(V)
    L = ["# E198 selection on P03 (21 videos): skip dense looks when the view has not changed (objective)", "",
         "| Signal | saved | looks kept | F1 3 s skip | F1 3 s even | per-video skip − even (95 % interval) |", "|---|---|---|---|---|---|"]
    best = {}
    for signal in SIGNALS:
        for save in SAVES:
            r = compare(V, signal, save, acts, rows, sig)
            d = [f1(*r[v]["skip"]) - f1(*r[v]["even"]) for v in V]
            lo, hi = boot(d)
            kept_share = np.sum([r[v]["n"] for v in V]) / np.sum([r[v]["N"] for v in V])
            pool = lambda a: f1(*np.sum([r[v][a] for v in V], 0))  # noqa: E731
            L.append(f"| {signal} | {save:.0%} | {kept_share:.0%} | {pool('skip'):.3f} | {pool('even'):.3f} | "
                     f"{np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}) |")
            if save == 0.5:
                best[signal] = np.mean(d)
            print(signal, save, round(np.mean(d), 3), flush=True)
    pick = max(best, key=best.get)
    L += ["", f"Frozen for P04 (the higher mean gain at 50 % saved): {pick}."]
    Path("results/understanding/e198_select_p03.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(signal):
    V = [v for v in videos() if v.startswith("P04")]
    acts, rows, sig = data(V)
    A, S = units(V)
    L = [f"# E198 confirmation on P04 ({len(V)} videos): skip dense looks when the {signal} is small (objective)", ""]
    met = None
    for save in SAVES:
        r = compare(V, signal, save, acts, rows, sig, A, S)
        d = [f1(*r[v]["skip"]) - f1(*r[v]["even"]) for v in V]
        lo, hi = boot(d)
        full = [f1(*match(entries(rows[v], {x["t"] for x in rows[v]}, 0.0), acts[v], 3)) for v in V]
        dl = [f1(*r[v]["skip"]) - full[i] for i, v in enumerate(V)]
        lo2, hi2 = boot(dl)
        kept_share = np.sum([r[v]["n"] for v in V]) / np.sum([r[v]["N"] for v in V])
        pool = lambda a: f1(*np.sum([r[v][a] for v in V], 0))  # noqa: E731
        L += [f"## {save:.0%} of looks saved (target)", "", f"Looks kept: {kept_share:.0%}. F1 at 3 s: skip {pool('skip'):.3f}, "
              f"even dropping {pool('even'):.3f}, all dense looks {np.mean(full):.3f} (per-video mean).", "",
              f"- skip − even: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}",
              f"- skip − all dense looks: {np.mean(dl):+.3f} ({lo2:+.3f} … {hi2:+.3f})", "",
              "| Coverage measure | skip | even |", "|---|---|---|"]
        for m in MEASURES:
            L.append(f"| {m} | {100 * np.nanmean([r[v]['cov'][m][0] for v in V]):.1f} % | "
                     f"{100 * np.nanmean([r[v]['cov'][m][1] for v in V]):.1f} % |")
        L.append("")
        if save == 0.5:
            met = lo > 0
    L += [f"Rule (EXPERIMENTS.md E198, fixed before): at 50 % saved, skip − even has an interval above 0: "
          f"{'met' if met else 'not met'}."]
    Path("results/understanding/e198_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    select() if sys.argv[1] == "select" else confirm(sys.argv[2])
