"""AG01: Fusion's omission alerts replayed through simple intervention policies (Notes/26 §4 AG01). CPU; no model calls.

Inputs (saved, read only): FU12's raw omission alerts on K2 v4's live fine log (CaptainCook4D dev, 14 videos) and FU16's
per-window P(yes) under wordings 1 / 2 / 3 (data/runs/fu16_alert_pyes{,_p2,_p3}.json). Fusion's held-out thresholds
are recomputed exactly as FU16 does. Policies B1 (every raw alert), B2 (every confirmed alert), B3 (fixed-rate
reminder), A1 (B2 + say once + 120 s global refractory), A2 (A1 + wait for the live log's segment end, ≤ 15 s).
Truth (objective): a message is true if a step it names has no gold start before the message; critical moments =
gold step starts while a task-graph parent has no gold start yet; a moment is caught by a message in [m − 10, m + 60].
Writes results/agent/ag01_replay.md and data/runs/ag01_replay.json.
Usage (from k2/): uv run python scripts/agent/ag01_replay.py
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import threshold  # noqa: E402
from fu13_alert_look import DEV, GOLD, clean, named_alerts, parents  # noqa: E402
from fu13_alert_look import fine_logs as _fine_logs  # noqa: E402

RUNS = Path("data/runs")
fine_logs = lru_cache(None)(_fine_logs)
REFRACT, WAIT, REMIND = 120.0, 15.0, (60.0, 120.0, 300.0)
WIN = (-10.0, 60.0)
EDGE = 3.0
COSTS = (1, 2, 4)


def gold_starts(v):
    s = {}
    for g in GOLD[v]:
        s.setdefault(clean(g["source_label"]), []).append(g["t_start"])
    return s


def moments(v, req):
    st = gold_starts(v)
    first = {c: min(ts) for c, ts in st.items()}
    return sorted(t for c, t in first.items() if any(not any(x < t for x in st.get(p, [])) for p in req[c]))


def is_true(names, t, st):
    return any(not any(x < t for x in st.get(p, [])) for p in names)


def mid_step(t, v):
    return any(g["t_start"] + EDGE <= t <= g["t_end"] - EDGE for g in GOLD[v])


def seen_by(log, t):
    return {s["text"] for s in log if s["t_start"] < t}


def pause_after(log, t):
    """First moment ≥ t when no live segment is running (its end), at most WAIT later."""
    run = [s["t_end"] for s in log if s["t_start"] <= t < s["t_end"]]
    return min(max(run), t + WAIT) if run else t


def agent(alerts, log, wait):
    """A1 / A2: say once per named step, one message per REFRACT s, optionally wait for a pause."""
    said, out, last, queue = set(), [], -1e9, []
    events = sorted(alerts, key=lambda a: a["t"])
    i = 0
    while i < len(events) or queue:
        nxt = events[i]["t"] if i < len(events) else np.inf
        ready = max(last + REFRACT, queue[0]["t"]) if queue else np.inf
        if nxt <= ready:
            queue.append(events[i])
            i += 1
            continue
        a = queue.pop(0)
        t = pause_after(log, ready) if wait else ready
        names = [p for p in a["missing"] if p not in said and p not in seen_by(log, t)]
        if not names:
            continue
        out.append({"t": t, "ready": a["t"], "names": names})
        said.update(names)
        last = t
    return out


def score(msgs, v, req, content=True):
    st, ms = gold_starts(v), moments(v, req)
    used, lat, caught = set(), [], 0
    for m in msgs:
        for j, mt in enumerate(ms):
            if j not in used and mt + WIN[0] <= m["t"] <= mt + WIN[1]:
                used.add(j)
                lat.append(m["t"] - mt)
                caught += 1
                break
    tr = sum(is_true(m["names"], m["t"], st) for m in msgs) if content else caught
    return {"n": len(msgs), "true": tr, "false": len(msgs) - tr, "moments": len(ms), "caught": caught, "lat": lat,
            "mid": sum(mid_step(m["t"], v) for m in msgs),
            "delay": [m["t"] - m["ready"] for m in msgs if "ready" in m]}


def run(suf):
    P = parents()
    logs, _ = fine_logs()
    got = json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
    A, mins = {}, {}
    for v in DEV:
        st = [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])]
        A[v] = named_alerts(st, P[v.split("_")[0]])
        gs = gold_starts(v)
        for a in A[v]:
            a["qid"], a["video"] = f"{v}@{a['t']}", v
            a["true"] = is_true(a["missing"], a["t"], gs)
            a["gold"] = "yes" if a["true"] else "no"
        mins[v] = (max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60
    al = [a for v in DEV for a in A[v]]
    ks = {a["qid"]: 1 - min(max(got[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    th = {v: threshold([a for a in al if a["video"] != v], ks) for v in DEV if A[v]}
    conf = {v: [a for a in A[v] if ks[a["qid"]] >= th[v]] for v in DEV}
    pol = {}
    for v in DEV:
        req = P[v.split("_")[0]]
        log = sorted(logs[v], key=lambda s: s["t_start"])
        end = max(s["t_end"] for s in log)
        R = {"B1 every raw alert": score([{"t": a["t"], "names": a["missing"]} for a in A[v]], v, req),
             "B2 every confirmed alert": score([{"t": a["t"], "names": a["missing"]} for a in conf[v]], v, req)}
        for r in REMIND:
            R[f"B3 reminder every {r:.0f} s"] = score([{"t": t} for t in np.arange(r, end, r)], v, req, content=False)
        R["A1 say once + 120 s refractory"] = score(agent(conf[v], log, False), v, req)
        R["A2 A1 + wait for a pause ≤ 15 s"] = score(agent(conf[v], log, True), v, req)
        pol[v] = R
    return pol, mins


def total(pol, mins, k, vids):
    r = [pol[v][k] for v in vids]
    m = sum(mins[v] for v in vids)
    n, tr, fa = sum(x["n"] for x in r), sum(x["true"] for x in r), sum(x["false"] for x in r)
    lat = [y for x in r for y in x["lat"]]
    dl = [y for x in r for y in x["delay"]]
    return {"n": n, "true": tr, "fa10": fa / m * 10, "n10": n / m * 10, "prec": tr / max(n, 1),
            "recall": sum(x["caught"] for x in r) / max(sum(x["moments"] for x in r), 1),
            "caught": sum(x["caught"] for x in r), "moments": sum(x["moments"] for x in r),
            "lat": float(np.median(lat)) if lat else float("nan"), "mid": sum(x["mid"] for x in r) / max(n, 1),
            "delay": float(np.median(dl)) if dl else float("nan"), "U": {c: tr - c * (n - tr) for c in COSTS}}


def boot(pol, mins, a, b, f, n=10000):
    rng = np.random.default_rng(0)
    out = []
    for _ in range(n):
        vs = list(rng.choice(DEV, len(DEV)))
        out.append(f(total(pol, mins, a, vs)) - f(total(pol, mins, b, vs)))
    return np.percentile(out, [2.5, 97.5])


def main():
    Path("results/agent").mkdir(parents=True, exist_ok=True)
    L = ["# AG01: Fusion's omission alerts replayed through simple intervention policies", "",
         "CaptainCook4D dev, 14 videos. Objective truth (gold step starts, the dataset's task graph). A message is true if a step "
         "it names has no gold start before it; for the content-free reminder, 'true' = it falls in a critical moment's window. "
         f"Moment window [m − 10, m + 60] s; mid-step = inside a gold step, ≥ {EDGE:.0f} s from its edges.", ""]
    keep, verdict = {}, {}
    for w, suf in (("1", ""), ("2", "_p2"), ("3", "_p3")):
        pol, mins = run(suf)
        T = {k: total(pol, mins, k, DEV) for k in pol[DEV[0]]}
        keep[w] = {k: {x: y for x, y in r.items()} for k, r in T.items()}
        L += [f"## Wording {w}", "", f"{sum(mins.values()):.0f} min; {T['B1 every raw alert']['moments']} critical moments.", "",
              "| Policy | spoken | / 10 min | false / 10 min | precision | moments caught | median latency (s) | mid-step | median wait (s) | U (c = 1 / 2 / 4) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for k, r in T.items():
            L.append(f"| {k} | {r['n']} | {r['n10']:.2f} | {r['fa10']:.2f} | {r['prec']:.0%} | {r['caught']} / {r['moments']} ({r['recall']:.0%}) | "
                     f"{r['lat']:+.0f} | {r['mid']:.0%} | {r['delay']:.0f} | {' / '.join(str(r['U'][c]) for c in COSTS)} |")
        b2, a1, a2 = T["B2 every confirmed alert"], T["A1 say once + 120 s refractory"], T["A2 A1 + wait for a pause ≤ 15 s"]
        ok1 = a1["fa10"] <= b2["fa10"] + 1e-9 and a1["true"] >= 0.9 * b2["true"]
        ok2 = a1["mid"] - a2["mid"] >= 0.10 and (a2["delay"] <= 10 or np.isnan(a2["delay"])) and a2["caught"] >= a1["caught"]
        verdict[w] = (ok1, ok2)
        ci_fa = boot(pol, mins, "A1 say once + 120 s refractory", "B2 every confirmed alert", lambda r: r["fa10"])
        ci_tr = boot(pol, mins, "A1 say once + 120 s refractory", "B2 every confirmed alert", lambda r: r["true"])
        ci_mid = boot(pol, mins, "A2 A1 + wait for a pause ≤ 15 s", "A1 say once + 120 s refractory", lambda r: r["mid"])
        L += ["", f"A1 − B2: false / 10 min {a1['fa10'] - b2['fa10']:+.2f} [{ci_fa[0]:+.2f}, {ci_fa[1]:+.2f}], true messages "
              f"{a1['true'] - b2['true']:+d} [{ci_tr[0]:+.0f}, {ci_tr[1]:+.0f}]; A1 rule (false not higher, ≥ 90 % of B2's true): "
              f"{'met' if ok1 else 'not met'}.",
              f"A2 − A1: mid-step share {a2['mid'] - a1['mid']:+.0%} [{ci_mid[0]:+.0%}, {ci_mid[1]:+.0%}], median wait {a2['delay']:.0f} s, "
              f"moments {a2['caught']} vs {a1['caught']}; A2 rule (mid-step −10 points, wait ≤ 10 s, recall not lower): "
              f"{'met' if ok2 else 'not met'}.", "", "Bootstrap over videos (10,000, seed 0), 95 % percentile intervals.", ""]
    n1, n2 = sum(v[0] for v in verdict.values()), sum(v[1] for v in verdict.values())
    L += ["## Verdicts (Notes/26 AG01, fixed before running)", "",
          f"- A1 over B2: met under {n1} of 3 wordings: {'adopted' if n1 >= 2 else 'not adopted'}.",
          f"- A2 over A1: met under {n2} of 3 wordings: {'adopted' if n2 >= 2 else 'not adopted'}."]
    Path("results/agent/ag01_replay.md").write_text("\n".join(L) + "\n")
    (RUNS / "ag01_replay.json").write_text(json.dumps(keep, indent=1, default=float))
    print("\n".join(L))


if __name__ == "__main__":
    main()
