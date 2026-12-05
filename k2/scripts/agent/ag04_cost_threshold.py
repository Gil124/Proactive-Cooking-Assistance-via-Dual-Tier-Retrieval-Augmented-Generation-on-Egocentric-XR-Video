"""AG04: a speak threshold from costs on a calibrated P(yes) (Notes/26 §4 AG04). CPU; no model calls.

CaptainCook4D dev, FU12's 65 raw omission alerts, FU16's keep score (1 − max P(yes) a named parent was done), wordings
1 / 2 / 3. Every arm says each missing step once. S-B2: keep ≥ FU16's held-out threshold. H0: raw keep ≥ 2/3. H1:
calibrated P(true) ≥ 2/3, calibration = logistic regression on logit(keep) fitted on the other videos' alerts.
Unit: distinct true omissions (video, step named while not yet started); false spoken / hour; spoken / hour; moments.
Reported: the operating curve over all keep thresholds (say once), recall at 1 / 3 / 6 false per hour.
Writes results/agent/ag04_cost_threshold.md.
Usage (from k2/): uv run python scripts/agent/ag04_cost_threshold.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
from ag01_replay import DEV, RUNS, fine_logs, gold_starts, is_true, moments, named_alerts, parents, threshold  # noqa: E402

PSTAR = 2 / 3
WIN = (-10.0, 60.0)


def logit(x):
    x = np.clip(np.asarray(x, float), 1e-4, 1 - 1e-4)
    return np.log(x / (1 - x))


def say_once(alerts, keep):
    said, out = set(), []
    for a in sorted(alerts, key=lambda a: a["t"]):
        if not keep(a):
            continue
        names = [p for p in a["missing"] if p not in said]
        if names:
            out.append({"t": a["t"], "names": names})
            said.update(names)
    return out


def tally(msgs, P):
    dist, false, n, caught, mom, ctrue = set(), 0, 0, 0, 0, 0
    for v, ms in msgs.items():
        st = gold_starts(v)
        good = {(v, p) for m in ms for p in m["names"] if not any(x < m["t"] for x in st.get(p, []))}
        dist |= good
        false += sum(not is_true(m["names"], m["t"], st) for m in ms)
        n += len(ms)
        mm = moments(v, P[v.split("_")[0]])
        mom += len(mm)
        for only_true in (False, True):
            used = set()
            for m in ms:
                if only_true and not is_true(m["names"], m["t"], st):
                    continue
                j = next((j for j, x in enumerate(mm) if j not in used and x + WIN[0] <= m["t"] <= x + WIN[1]), None)
                if j is not None:
                    used.add(j)
                    ctrue += only_true
                    caught += not only_true
    return {"distinct": len(dist), "false": false, "n": n, "caught": caught, "caught_true": ctrue, "moments": mom}


def run(suf, P, logs, hours, got=None):
    got = got or json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
    A = {}
    for v in DEV:
        st = [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])]
        A[v] = named_alerts(st, P[v.split("_")[0]])
        gs = gold_starts(v)
        for a in A[v]:
            a["qid"], a["video"] = f"{v}@{a['t']}", v
            a["true"] = is_true(a["missing"], a["t"], gs)
            a["gold"] = "yes" if a["true"] else "no"
    al = [a for v in DEV for a in A[v]]
    ks = {a["qid"]: 1 - min(max(got[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    th = {v: threshold([a for a in al if a["video"] != v], ks) for v in DEV if A[v]}
    cal = {}
    for v in DEV:
        tr = [a for a in al if a["video"] != v]
        m = LogisticRegression(C=1e6).fit(logit([ks[a["qid"]] for a in tr])[:, None], [a["true"] for a in tr])
        for a in A[v]:
            cal[a["qid"]] = float(m.predict_proba(logit([ks[a["qid"]]])[:, None])[0, 1])
    arms = {"S-B2 Fusion's held-out threshold, say once": lambda a: ks[a["qid"]] >= th[a["video"]],
            "H0 raw keep score ≥ 2/3, say once": lambda a: ks[a["qid"]] >= PSTAR,
            "H1 calibrated P(true) ≥ 2/3, say once": lambda a: cal[a["qid"]] >= PSTAR}
    R = {k: tally({v: say_once(A[v], f) for v in DEV}, P) for k, f in arms.items()}
    curve = []
    for c in sorted(set(ks.values())) + [1.01]:
        r = tally({v: say_once(A[v], lambda a, c=c: ks[a["qid"]] >= c) for v in DEV}, P)
        curve.append((r["false"] / hours, r["distinct"], r["n"] / hours, c))
    return R, curve, sorted(cal.values())


def main():
    P = parents()
    logs, _ = fine_logs()
    hours = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 3600 for v in DEV)
    L = ["# AG04: a speak threshold from costs on a calibrated P(yes)", "",
         f"CaptainCook4D dev, 14 videos ({hours:.2f} h); p* = 2/3 (C_FA : C_miss = 2 : 1). Objective truth; every arm says "
         "each missing step once.", ""]
    ok = {}
    for w, suf in (("1", ""), ("2", "_p2"), ("3", "_p3")):
        R, curve, cal = run(suf, P, logs, hours)
        L += [f"## Wording {w}", "", "| Arm | spoken / h | false / h | distinct true omissions | moments caught |",
              "|---|---|---|---|---|"]
        for k, r in R.items():
            L.append(f"| {k} | {r['n'] / hours:.1f} | {r['false'] / hours:.2f} | {r['distinct']} | {r['caught']} / {r['moments']} |")
        b, h = R["S-B2 Fusion's held-out threshold, say once"], R["H1 calibrated P(true) ≥ 2/3, say once"]
        ok[w] = h["false"] / hours <= 1 and h["distinct"] >= 0.9 * b["distinct"]
        L += ["", f"Calibrated P(true) over the alerts: median {np.median(cal):.2f}, max {max(cal):.2f}. "
              f"H1 rule (≤ 1 false / h and ≥ 90 % of S-B2's distinct omissions): {'met' if ok[w] else 'not met'}.", "",
              "Operating curve (say once; keep-score threshold swept; reported, not tested): best distinct omissions at a false-per-hour budget:", "",
              "| budget (false / h) | distinct true omissions | spoken / h |", "|---|---|---|"]
        for bud in (0, 1, 3, 6):
            pts = [c for c in curve if c[0] <= bud + 1e-9]
            best = max(pts, key=lambda c: (c[1], -c[2]))
            L.append(f"| ≤ {bud} | {best[1]} | {best[2]:.1f} |")
        L.append("")
    n = sum(ok.values())
    L += ["## Verdict (Notes/26 AG04, fixed before running)", "", f"- H1 over S-B2: met under {n} of 3 wordings: {'adopted' if n >= 2 else 'not adopted'}."]
    Path("results/agent/ag04_cost_threshold.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
