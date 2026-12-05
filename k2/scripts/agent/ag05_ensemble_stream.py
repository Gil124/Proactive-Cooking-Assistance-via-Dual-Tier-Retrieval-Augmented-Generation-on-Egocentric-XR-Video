"""AG05: AG04's cost threshold on Fusion's three-wording stream (FU19 mean P(yes)) (Notes/26 §4 AG05). CPU.

Per-window P(yes) = the plain mean over wordings 1 / 2 / 3 (fu19_ensemble.mean_win, calib off); then AG04's arms.
Moments are also counted by true messages only (FU21's correction). Writes results/agent/ag05_ensemble_stream.md.
Usage (from k2/): uv run python scripts/agent/ag05_ensemble_stream.py
"""
import json
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
from ag01_replay import DEV, RUNS, fine_logs, gold_starts, is_true, named_alerts, parents  # noqa: E402
from ag04_cost_threshold import run  # noqa: E402
from fu19_ensemble import mean_win  # noqa: E402

H1 = "H1 calibrated P(true) ≥ 2/3, say once"


def main():
    P = parents()
    logs, _ = fine_logs()
    hours = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 3600 for v in DEV)
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in (("1", ""), ("2", "_p2"), ("3", "_p3"))}
    al = []
    for v in DEV:
        st = [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])]
        for a in named_alerts(st, P[v.split("_")[0]]):
            al.append({**a, "qid": f"{v}@{a['t']}", "video": v, "true": is_true(a["missing"], a["t"], gold_starts(v))})
    streams = {"wording 1": None, "wording 2": G["2"], "wording 3": G["3"], "mean of the three (FU19)": mean_win(G, ["1", "2", "3"], al)}
    L = ["# AG05: the cost threshold on Fusion's three-wording stream", "",
         f"CaptainCook4D dev, 14 videos ({hours:.2f} h), 23 critical moments; every arm says each missing step once; p* = 2/3.", "",
         "| Stream | arm | looks per window | spoken / h | false / h | distinct true omissions | moments (any / true messages) |",
         "|---|---|---|---|---|---|---|"]
    res = {}
    for name, got in streams.items():
        R, _, _ = run("", P, logs, hours, got=got)
        res[name] = R
        for k, r in R.items():
            L.append(f"| {name} | {k.split(',')[0]} | {3 if 'FU19' in name else 1} | {r['n'] / hours:.1f} | {r['false'] / hours:.2f} | "
                     f"{r['distinct']} | {r['caught']} / {r['caught_true']} of {r['moments']} |")
    h = res["mean of the three (FU19)"][H1]
    ok = h["distinct"] >= 31 and h["false"] / hours <= 1
    L += ["", f"Rule (Notes/26 AG05, fixed before running): H1 on the FU19 stream names ≥ 31 distinct true omissions with ≤ 1 false "
          f"spoken message per hour: {h['distinct']} at {h['false'] / hours:.2f} / h: {'met' if ok else 'not met'}."]
    Path("results/agent/ag05_ensemble_stream.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
