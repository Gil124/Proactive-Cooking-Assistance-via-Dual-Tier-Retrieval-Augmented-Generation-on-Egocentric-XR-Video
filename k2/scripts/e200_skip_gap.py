"""E200: skip unchanged dense looks, but never leave a gap longer than G s (k2/EXPERIMENTS.md E200). CPU; re-scores E197.

E198: skipping dense looks whose thumbnail barely changed beats dropping looks evenly (+0.010 F1 at half the looks) but
skips through long quiet stretches (steps seen 71 vs 90 %). Here the same rule (thumbnail change, frozen in E198) keeps a
look whenever G s have passed since the last kept one (a heartbeat). G 4 / 6 / 8 / 12 s, at 50 % saved (target).
`select`: P03, picks G. `confirm G`: P04, once, against evenly dropping the same number of looks per video.
"""
import bisect
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import boot, f1, match, signflip, videos  # noqa: E402
from e192_moments import MEASURES, units  # noqa: E402
from e194_moments import local_change  # noqa: E402
from e196_min_event import entries  # noqa: E402
from e198_skip_static import data, evenly  # noqa: E402

SAVE, GAPS = 0.5, (4, 6, 8, 12)


def kept(rows, z, G, save=SAVE):
    """E198's thumbnail rule, plus a look whenever G s have passed since the last kept look."""
    ts = np.array([r["t"] for r in rows])
    idx = np.abs(z["t"][None, :] - ts[:, None]).argmin(1)
    win, order, keep, ref = deque(), [], [], idx[0]
    for k, i in enumerate(idx):
        c = local_change(z["thumb"][i], z["thumb"][ref])
        thr = order[min(len(order) - 1, int(save * (len(order) - 1)))] if len(order) >= 20 else -np.inf
        if k < 20 or c > thr or ts[k] - keep[-1] >= G:
            keep.append(ts[k])
            ref = i
        win.append(c)
        bisect.insort(order, c)
        if len(win) > 300:
            del order[bisect.bisect_left(order, win.popleft())]
    return keep


def compare(V, G, acts, rows, sig, A, S):
    out = {}
    for v in V:
        k = kept(rows[v], sig[v], G)
        e = evenly(rows[v], len(k))
        cov = {}
        for m, f in MEASURES.items():
            a, b = f(A[v], S[v], k), f(A[v], S[v], e)
            cov[m] = (np.mean(a), np.mean(b)) if a else (np.nan, np.nan)
        out[v] = {"n": len(k), "N": len(rows[v]), "skip": f1(*match(entries(rows[v], set(k), 0.0), acts[v], 3)),
                  "even": f1(*match(entries(rows[v], set(e), 0.0), acts[v], 3)), "cov": cov}
    return out


def diff(r, V, key):
    if key == "F1":
        return [r[v]["skip"] - r[v]["even"] for v in V]
    return [r[v]["cov"][key][0] - r[v]["cov"][key][1] for v in V if not np.isnan(r[v]["cov"][key][0])]


def select():
    V = [v for v in videos() if v.startswith("P03")]
    (acts, rows, sig), (A, S) = data(V), units(V)
    L = ["# E200 selection on P03 (21 videos): skip unchanged dense looks, longest gap G (objective)", "",
         "Each cell: skip-with-gap minus evenly dropping the same number of looks, per-video mean. Candidate: steps seen and "
         "actions ≥ 2 s seen not lower than −2 points; the candidate with the highest F1 gain is frozen.", "",
         "| G | looks kept | F1 3 s | actions ≥ 2 s seen | actions seen early | steps seen | steps seen early | candidate |",
         "|---|---|---|---|---|---|---|---|"]
    best = None
    for G in GAPS:
        r = compare(V, G, acts, rows, sig, A, S)
        d = {k: np.mean(diff(r, V, k)) for k in ["F1", *MEASURES]}
        ok = d["steps seen"] >= -0.02 and d["actions ≥ 2 s seen"] >= -0.02
        share = np.sum([r[v]["n"] for v in V]) / np.sum([r[v]["N"] for v in V])
        L.append(f"| {G} | {share:.0%} | {d['F1']:+.3f} | " + " | ".join(f"{100 * d[m]:+.1f}" for m in MEASURES) +
                 f" | {'yes' if ok else ''} |")
        if ok and (best is None or d["F1"] > best[1]):
            best = (G, d["F1"])
        print(G, round(d["F1"], 3), flush=True)
    L += ["", f"Frozen for P04: G {best[0]} s." if best else "No candidate: P04 is not touched."]
    Path("results/understanding/e200_select_p03.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def confirm(G):
    V = [v for v in videos() if v.startswith("P04")]
    (acts, rows, sig), (A, S) = data(V), units(V)
    r = compare(V, G, acts, rows, sig, A, S)
    share = np.sum([r[v]["n"] for v in V]) / np.sum([r[v]["N"] for v in V])
    L = [f"# E200 confirmation on P04 ({len(V)} videos): skip unchanged dense looks, longest gap {G:g} s (objective)", "",
         f"Looks kept: {share:.0%} of the dense looks. Against evenly dropping the same number of looks per video.", "",
         "| Measure | skip with gap | even | per-video difference (95 % interval), p |", "|---|---|---|---|"]
    lo = {}
    for k in ["F1", *MEASURES]:
        d = diff(r, V, k)
        a, b = boot(d)
        lo[k] = a
        if k == "F1":
            vals = (np.mean([r[v]["skip"] for v in V]), np.mean([r[v]["even"] for v in V]))
            cells = f"{vals[0]:.3f} | {vals[1]:.3f}"
        else:
            cells = " | ".join(f"{100 * np.nanmean([r[v]['cov'][k][j] for v in V]):.1f} %" for j in (0, 1))
        L.append(f"| {'F1 at 3 s' if k == 'F1' else k} | {cells} | {np.mean(d):+.3f} ({a:+.3f} … {b:+.3f}), p = {signflip(d):.3f} |")
    met = lo["F1"] > 0 and lo["steps seen"] >= -0.05 and lo["actions ≥ 2 s seen"] >= -0.05
    L += ["", "Rule (EXPERIMENTS.md E200, fixed before): F1 interval above 0, and lower ends ≥ −0.05 for steps seen and "
          f"actions ≥ 2 s seen: {'met' if met else 'not met'}."]
    Path("results/understanding/e200_confirm_p04.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    select() if sys.argv[1] == "select" else confirm(float(sys.argv[2]))
