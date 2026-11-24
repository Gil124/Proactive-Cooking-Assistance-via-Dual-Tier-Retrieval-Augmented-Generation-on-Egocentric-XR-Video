"""FU16: FU13's omission-alert look scored by first-token P(yes), threshold held out by video (k2/EXPERIMENTS.md FU16).
No API; Mac (MLX). After T211, as E172 / E173.

FU13 / FU13b / FU13c drop an alert when a 3 s window scanned back from it (every 15 s) gets a text yes for each named
parent; they remove most false alerts but keep only 66–78 % of true ones. Here: the same alerts, truth, windows and
question (E125_PROMPT = FU13 / FU13b / FU13c's wording), with no early stop: every window's first-token P(yes)
(e172_error_pyes.p_yes). A parent's score is its maximum over the windows; an alert's keep score is 1 − the minimum
over its named parents. Per video, the threshold maximising balanced accuracy (true kept, false dropped) on the other
videos' alerts (ties: nearest 0.5); kept if the keep score ≥ it. Measures as FU13. Reported, not tested: P(yes) ≥ 0.5,
AUROC. `--stub`: P = 1 / 0 from FU13's stored text replies, windows after its first yes = 0 (the 0.5 arm must
reproduce FU13). `--dry`: counts only.
Writes data/runs/fu16_alert_pyes{_pN}.json and results/fusion/fu16_alert_pyes{_pN}.md.
Usage: [E125_PROMPT=2|3] uv run python scripts/fusion/fu16_alert_pyes.py [--dry | --stub]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import e125_onset_look as ol  # noqa: E402 (sets E107_K=3; reads E125_PROMPT)
from e172_error_pyes import NO, YES, auroc, ids, p_yes, threshold  # noqa: E402
from fu13_alert_look import DEV, GOLD, STRIDE, clean, fine_logs, named_alerts, parents  # noqa: E402

RUNS = Path("data/runs")
SUF = "" if ol.PW == "1" else f"_p{ol.PW}"
EXP = {"1": "FU16", "2": "FU16b"}.get(ol.PW, "FU16c")
REF = {"1": "fu13", "2": "fu13b"}.get(ol.PW, "fu13c")
OUT = RUNS / f"fu16_alert_pyes{SUF}.json"


def main(dry, stub):
    P = parents()
    logs, _ = fine_logs()
    A = {}
    for v in DEV:
        st = [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])]
        A[v] = named_alerts(st, P[v.split("_")[0]])
        starts = {}
        for g in GOLD[v]:
            starts.setdefault(clean(g["source_label"]), []).append(g["t_start"])
        for a in A[v]:
            a["true"] = any(not any(t < a["t"] for t in starts.get(p, [])) for p in a["missing"])
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    nl = sum(len(range(int(a["t"]) - 3, -1, -STRIDE)) * len(a["missing"]) for v in DEV for a in A[v])
    print(EXP, sum(len(A[v]) for v in DEV), "alerts,", sum(a["true"] for v in DEV for a in A[v]), "true;", nl, "looks", flush=True)
    if dry:
        return
    if stub:
        old = json.loads((RUNS / f"{REF}_alert_look.json").read_text())
        got = {}
        for v in DEV:
            for a in A[v]:
                key = f"{v}@{a['t']}"
                got[key] = {p: [float(any(s.lower().startswith("yes") for _, s in old.get(key, {}).get(p, [])))] for p in a["missing"]}
    else:
        from e107_error_look import frames
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        tok = getattr(m.processor, "tokenizer", m.processor)
        yi, ni = ids(tok, YES), ids(tok, NO)
        got = json.loads(OUT.read_text()) if OUT.exists() else {}
        for v in DEV:
            if not A[v] or all(f"{v}@{a['t']}" in got for a in A[v]):
                continue
            fr = frames(v, {(t, t + 3) for a in A[v] for t in range(int(a["t"]) - 3, -1, -STRIDE)})
            for a in A[v]:
                key = f"{v}@{a['t']}"
                if key in got:
                    continue
                got[key] = {}
                for p in a["missing"]:
                    pr = m._template(m.processor, m.config, ol.ask(p), num_images=3, enable_thinking=False)
                    got[key][p] = [p_yes(m, pr, fr[(t, t + 3)], yi, ni)[0] for t in range(int(a["t"]) - 3, -1, -STRIDE)]
            OUT.write_text(json.dumps(got, indent=1))
            print(v, len(A[v]), "alerts scored", flush=True)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    ks = {a["qid"]: 1 - min(max(got[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    vids = [v for v in DEV if A[v]]
    th = {v: threshold([a for a in al if a["video"] != v], ks) for v in vids}
    R = {}
    for k, keep in (("raw (FU12)", lambda a: True), (f"text look ({REF.upper()}, = P ≥ 0.5 on the stub)", lambda a: ks[a["qid"]] >= 0.5),
                    (f"P(yes), held-out threshold ({EXP})", lambda a: ks[a["qid"]] >= th[a["video"]])):
        kept = [a for a in al if keep(a)]
        tr = sum(a["true"] for a in kept)
        R[k] = {"n": len(kept), "true": tr, "fa10": (len(kept) - tr) / mins * 10, "prec": tr / max(len(kept), 1)}
    r0, r1 = R["raw (FU12)"], list(R.values())[2]
    ok = r1["fa10"] <= 0.5 * r0["fa10"] and r1["true"] >= 0.8 * r0["true"]
    L = [f"# {EXP} — FU13's omission-alert look scored by first-token P(yes), threshold held out by video" + (" (STUB: P from FU13's text)" if stub else ""), "",
         f"{len(DEV)} dev videos ({mins:.0f} min), unedited live fine log; an alert is true if a parent it names has no gold segment before it "
         f"(objective). Every 3 s window every {STRIDE} s back from the alert scored; thresholds {min(th.values()):.3f} … {max(th.values()):.3f}; "
         f"AUROC of the keep score {auroc(al, ks):.3f}.", "",
         "| Alerts | all | true | false / 10 min | precision |", "|---|---|---|---|---|"]
    L += [f"| {k} | {r['n']} | {r['true']} | {r['fa10']:.2f} | {r['prec']:.0%} |" for k, r in R.items()]
    L += ["", f"Rule (EXPERIMENTS.md {EXP}, fixed before; FU13's): the look confirms alerts if false alerts / 10 min fall to at most half "
          f"and at least 80 % of the true alerts are kept: {'met' if ok else 'not met'}."]
    if not stub:
        Path(f"results/fusion/fu16_alert_pyes{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
