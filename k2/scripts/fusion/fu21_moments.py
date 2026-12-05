"""FU21: the omission-alert look scored by critical moment and by distinct missed step (k2/EXPERIMENTS.md FU21). CPU.

Moments and the catch window are AG01's (scripts/agent/ag01_replay.py), copied so its later edits cannot change these
numbers: a critical moment = a gold step's first start while a task-graph parent has no gold start yet; caught by an alert
in [m − 10, m + 60] s, one alert per moment. Arms: raw (FU12), wordings 1 / 2 / 3 (FU16, b, c), their mean (FU19).
Writes results/fusion/fu21_moments.md. Usage: uv run python scripts/fusion/fu21_moments.py
"""
import json
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import threshold  # noqa: E402
from fu13_alert_look import DEV, GOLD, clean, fine_logs, parents  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, mean_win  # noqa: E402

WIN = (-10.0, 60.0)


def gold_starts(v):
    s = {}
    for g in GOLD[v]:
        s.setdefault(clean(g["source_label"]), []).append(g["t_start"])
    return s


def moments(v, req):
    st = gold_starts(v)
    first = {c: min(ts) for c, ts in st.items()}
    return sorted((t, c) for c, t in first.items() if any(not any(x < t for x in st.get(p, [])) for p in req[c]))


def caught(kept, ms):
    used = {}
    for a in sorted(kept, key=lambda a: a["t"]):
        for j, (mt, _) in enumerate(ms):
            if j not in used and mt + WIN[0] <= a["t"] <= mt + WIN[1]:
                used[j] = a
                break
    return used


def main():
    P = parents()
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    M = {v: moments(v, P[v.split("_")[0]]) for v in DEV}
    n_m = sum(len(m) for m in M.values())
    arms = {"raw (FU12)": None, **{f"wording {w} (FU16{'' if w == '1' else 'b' if w == '2' else 'c'})": G[w] for w in W},
            "mean of the three wordings (FU19)": mean_win(G, list(W), al)}
    L = ["# FU21: omission alerts scored by critical moment and by distinct missed step (CaptainCook4D dev; truth objective)", "",
         f"{n_m} critical moments (a gold step starts while a task-graph parent has no gold start yet; AG01's definition); "
         f"caught by an alert in [m − 10, m + 60] s. {mins:.0f} min.", "",
         "| Arm | alerts | moments caught | distinct missing steps named by true alerts | false / 10 min |", "|---|---|---|---|---|"]
    caught_by, ks_by, true_caught = {}, {}, {}
    for name, win in arms.items():
        if win is None:
            kept, ks = al, None
        else:
            ks = {a["qid"]: 1 - min(max(win[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
            th = {v: threshold([a for a in al if a["video"] != v], ks) for v in {a["video"] for a in al}}
            kept = [a for a in al if ks[a["qid"]] >= th[a["video"]]]
        ks_by[name] = (win, ks)
        c = {(v, j) for v in DEV for j in caught([a for a in kept if a["video"] == v], M[v])}
        caught_by[name] = c
        ct = {(v, j) for v in DEV for j in caught([a for a in kept if a["video"] == v and a["true"]], M[v])}
        true_caught[name] = len(ct)
        st = {v: gold_starts(v) for v in DEV}
        distinct = {(a["video"], p) for a in kept if a["true"] for p in a["missing"] if not any(x < a["t"] for x in st[a["video"]].get(p, []))}
        fa = sum(not a["true"] for a in kept) / mins * 10
        L.append(f"| {name} | {len(kept)} | {len(c)} / {n_m} | {len(distinct)} | {fa:.2f} |")
    raw = caught_by["raw (FU12)"]
    ens = caught_by["mean of the three wordings (FU19)"]
    win, ks = ks_by["mean of the three wordings (FU19)"]
    L += ["", "Moments raw catches and the three-wording mean loses (each raw alert in the window: its parents' max P(yes) "
          "over the windows; the parent's first gold start):", ""]
    for v, j in sorted(raw - ens):
        mt, step = M[v][j]
        st = gold_starts(v)
        for a in [a for a in al if a["video"] == v and mt + WIN[0] <= a["t"] <= mt + WIN[1]]:
            par = ", ".join(f"\"{p}\" P {max(win[a['qid']][p] or [0.0]):.2f}, first gold start "
                            f"{'never' if p not in st else f'{min(st[p]):.0f} s'}" for p in a["missing"])
            L.append(f"- {v}, moment {mt:.0f} s (\"{step}\"), alert {a['t']:.0f} s, keep {ks[a['qid']]:.2f}: {par}")
    met = len(ens) >= 0.8 * len(raw)
    L += ["", f"Rule (EXPERIMENTS.md FU21, fixed before): the three-wording mean catches ≥ 80 % of the moments raw catches "
          f"({len(ens)} of {len(raw)}): {'met' if met else 'not met'}."]
    L += ["", "Exploratory, after the rule (disclosed): moments caught only by *true* alerts (the alert names a step with no gold "
          "start yet), since a wrong alert can fall in a moment's window by timing: "
          + "; ".join(f"{k} {n}" for k, n in true_caught.items()) + "."]
    Path("results/fusion/fu21_moments.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
