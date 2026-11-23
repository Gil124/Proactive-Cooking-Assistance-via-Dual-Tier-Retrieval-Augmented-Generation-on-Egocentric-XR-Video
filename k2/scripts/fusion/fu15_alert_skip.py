"""FU15 / FU15b / FU15c: FU13 / FU13b / FU13c without the windows starting later than 12 s before the alert (k2/EXPERIMENTS.md FU15);
a copy of fu13_alert_look.py reusing FU13's / FU13b's replies; scans whose only yes was a skipped window continue.
FU13: FU12's omission alerts confirmed by a 4B look back at the video. No API; Mac (MLX).

Alerts: FU12's detector (FU4's raw, 60 s cooldown, the dataset's task graph) on the unedited live fine log (E100c's),
each with the parents it names as never seen. Truth (objective, from the gold segments): an alert is true if at least
one named parent has no gold segment starting before the alert (really not done yet: a missing step or a step done out
of order), else false. Look: for each named parent, the 4B (thinking off) scans back from the alert in 3 s windows
every 15 s to 0 s (3 frames at 1 fps, 448 px; E125 / E133's question "Do these frames show the person doing this step:
"<step>"? Answer yes or no."), stopping at the first yes (the parent was done; the log missed it). The alert is kept
if any named parent is not found. Measures: alerts, true alerts kept, false alerts / 10 min, precision; raw vs looked.
`--stub`: no yes anywhere (must reproduce the raw alerts). `--dry`: counts only.
Writes data/runs/fu13_alert_look.json and results/fusion/fu13_alert_look.md.
Usage: uv run python scripts/fusion/fu13_alert_look.py [--dry | --stub]
"""
import json
import os
import sys
from pathlib import Path

os.environ["E107_K"] = "3"
os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e100_fine_steps import DEV, GOLD, fine_logs  # noqa: E402
from fu12_fine_alerts import COOL, parents  # noqa: E402
from k2_bench.understanding import clean  # noqa: E402

RUNS = Path("data/runs")
PW = os.environ.get("FU15_PROMPT", "1")
EXP, BASE = {"1": ("FU15", "fu13_alert_look"), "2": ("FU15b", "fu13b_alert_look"), "3": ("FU15c", "fu13c_alert_look")}[PW]
OUT = RUNS / f"{EXP.lower()}_alert_skip.json"
SKIP = 12  # windows starting later than SKIP s before the alert are not used
STRIDE = 15
ASK = {"1": ("These 3 frames, in time order, are from an egocentric cooking video. "
             "Do these frames show the person doing this step: \"{step}\"? Answer yes or no."),
       "2": ("Three frames from a first-person cooking video follow, oldest first. Is the person already working on "
             "\"{step}\" in them? Reply with yes or no only."),
       "3": ("A cooking video, filmed from the cook's eyes: 3 of its frames are attached, in order. Has the step "
             "\"{step}\" begun in these frames? Answer only yes or no.")}[PW]


def yes(got, at):
    return [x for x in got if x[0] <= at - SKIP and x[1].lower().startswith("yes")]


def named_alerts(stream, req):
    seen, out, last = set(), [], -1e9
    for t, s in stream:
        if req[s] - seen and t - last >= COOL:
            out.append({"t": float(t), "step": s, "missing": sorted(req[s] - seen)})
            last = t
        seen.add(s)
    return out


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
    print(sum(len(A[v]) for v in DEV), "alerts,", sum(a["true"] for v in DEV for a in A[v]), "true; at most", nl, "looks", flush=True)
    if dry:
        return
    said = {} if stub else json.loads((OUT if OUT.exists() else RUNS / f"{BASE}.json").read_text())
    if not stub:
        from e107_error_look import frames
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            todo = [a for a in A[v] if any(not yes(g, a["t"]) and g and g[-1][1].lower().startswith("yes") and g[-1][0] > a["t"] - SKIP
                                       for g in said.get(f"{v}@{a['t']}", {}).values())]
            if not todo:
                continue
            fr = frames(v, {(t, t + 3) for a in A[v] for t in range(int(a["t"]) - 3, -1, -STRIDE)})
            for a in A[v]:
                key = f"{v}@{a['t']}"
                if a not in todo:
                    continue
                for p in a["missing"]:
                    got = said[key][p]
                    if yes(got, a["t"]) or not got[-1][1].lower().startswith("yes"):
                        continue
                    for t in range(got[-1][0] - STRIDE, -1, -STRIDE):
                        pr = m._template(m.processor, m.config, ASK.format(step=p), num_images=3, enable_thinking=False)
                        out = m._generate(m.model, m.processor, pr, image=fr[(t, t + 3)], max_tokens=8, temperature=0.0, verbose=False)
                        got.append([t, str(getattr(out, "text", out)).split("</think>")[-1].strip()])
                        if yes(got, a["t"]):
                            break
            OUT.write_text(json.dumps(said, indent=1))
            print(v, len(todo), "alerts' scans continued", flush=True)
    for v in DEV:
        for a in A[v]:
            s = said.get(f"{v}@{a['t']}", {})
            a["kept"] = any(not yes(s.get(p, []), a["t"]) for p in a["missing"])
    al = [a for v in DEV for a in A[v]]
    R = {}
    for k, keep in (("raw (FU12)", lambda a: True), (f"looked, skip 12 s ({EXP})", lambda a: a["kept"])):
        ks = [a for a in al if keep(a)]
        tr = sum(a["true"] for a in ks)
        R[k] = {"n": len(ks), "true": tr, "fa10": (len(ks) - tr) / mins * 10, "prec": tr / max(len(ks), 1)}
    r0, r1 = R["raw (FU12)"], R[f"looked, skip 12 s ({EXP})"]
    ok = r1["fa10"] <= 0.5 * r0["fa10"] and r1["true"] >= 0.8 * r0["true"]
    L = [f"# {EXP} — FU13's omission look (wording {PW}) without the windows in the 12 s before the alert" + (" (STUB: no yes)" if stub else ""), "",
         f"{len(DEV)} dev videos ({mins:.0f} min), unedited live fine log; an alert is true if a parent it names has no gold "
         f"segment before it (objective). Look: 3 s windows every {STRIDE} s back from the alert, first yes = found.", "",
         "| Alerts | all | true | false / 10 min | precision |", "|---|---|---|---|---|"]
    L += [f"| {k} | {r['n']} | {r['true']} | {r['fa10']:.2f} | {r['prec']:.0%} |" for k, r in R.items()]
    L += ["", f"Rule (EXPERIMENTS.md {EXP}, fixed before; FU13's; primary on FU15b): the look confirms alerts if false alerts / 10 min fall to at most half "
          f"and at least 80 % of the true alerts are kept: {'met' if ok else 'not met'}."]
    if not stub:
        Path(f"results/fusion/{EXP.lower()}_alert_skip.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
