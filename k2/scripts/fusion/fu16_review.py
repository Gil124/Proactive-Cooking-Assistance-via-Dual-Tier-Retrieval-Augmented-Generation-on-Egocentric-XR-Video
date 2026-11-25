"""FU16 author check: where FU16 (P(yes), held-out threshold) keeps an omission alert that FU13's text look dropped,
was the look's "yes, already done" right?

For each such alert (wordings 1 and 3, the two that met the rule), the deciding parent (the lowest maximum P(yes)) and
the window where FU13's text look said yes. The page asks whether that clip shows the parent step being done (or
already done). Options: yes (FU13's text look), no (FU16), with the dataset's annotation (a gold segment of the parent
before the alert) merged into the matching one. Up to 3 clips per video, 12 s each. Writes
results/fusion/fu16_review_clips.json and results/fusion/fu16_review.html (scripts/claim_review_page.py).
Usage: uv run python scripts/fusion/fu16_review.py
"""
import json
import random
import subprocess
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e172_error_pyes import threshold  # noqa: E402
from fu13_alert_look import DEV, GOLD, STRIDE, clean, fine_logs, named_alerts, parents  # noqa: E402

RUNS = Path("data/runs")


def alerts():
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
            a["done"] = {p: any(t < a["t"] for t in starts.get(p, [])) for p in a["missing"]}
            a["true"] = not all(a["done"].values())
    return A


def main():
    A = alerts()
    picked = {}
    for suf, ref in (("", "fu13"), ("_p3", "fu13c")):
        got = json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
        old = json.loads((RUNS / f"{ref}_alert_look.json").read_text())
        al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
        ks = {a["qid"]: 1 - min(max(got[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
        th = {v: threshold([a for a in al if a["video"] != v], ks) for v in DEV if A[v]}
        for a in al:
            yes = {p: [t for t, s in old.get(a["qid"], {}).get(p, []) if s.lower().startswith("yes")] for p in a["missing"]}
            dropped13 = all(yes[p] for p in a["missing"])
            kept16 = ks[a["qid"]] >= th[a["video"]]
            if dropped13 and kept16 and a["qid"] not in picked:
                p = min(a["missing"], key=lambda p: max(got[a["qid"]][p] or [0.0]))
                picked[a["qid"]] = {"a": a, "parent": p, "t": yes[p][0]}
    rng = random.Random(0)
    clips = []
    for v in DEV:
        mine = [x for x in picked.values() if x["a"]["video"] == v]
        rng.shuffle(mine)
        for x in sorted(mine[:3], key=lambda x: x["t"]):
            a, p, t = x["a"], x["parent"], x["t"]
            done = a["done"][p]
            yes_src = "FU13 text look" + (" + dataset annotation" if done else "")
            no_src = "FU16 P(yes)" + ("" if done else " + dataset annotation")
            clips.append({"id": f"{a['qid']}|{p}", "video": v, "t0": max(0, t - 4), "t1": t + 8,
                          "question": f"Does this clip show \"{p}\" being done, or already done (e.g. the result is visible)?",
                          "options": [{"src": yes_src, "text": f"Yes: \"{p}\" is being done or is already done here."},
                                      {"src": no_src, "text": f"No: this clip does not show \"{p}\" done."}]})
    out = Path("results/fusion/fu16_review_clips.json")
    out.write_text(json.dumps(clips, indent=1))
    print(len(picked), "alerts kept by FU16 and dropped by FU13 (wordings 1, 3);", len(clips), "clips")
    subprocess.run([sys.executable, "scripts/claim_review_page.py", str(out), "results/fusion/fu16_review.html",
                    "Omission alerts: was the step already done?",
                    "An assistant would warn that a recipe step has not been done yet. A look at this clip decided whether the step was "
                    "already done. Watch the clip and tick the answer that is right; if you cannot tell, tick unsure. Note anything odd."],
                   check=True)


if __name__ == "__main__":
    main()
