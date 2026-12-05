"""AG04 blind review page: where the cost threshold (H1) and Fusion's threshold (S-B2) disagree, should the
assistant speak? (Notes/26 AG04; method step 4). CPU.

Wording 1. For every alert that one arm speaks (after say once) and the other does not, a clip of the 60 s before the
alert to 5 s after it; two options with their sources hidden: "say: Did you skip <step>?" and "stay silent".
Writes results/agent/ag04_review_clips.json, the dataset answer per clip in ag04_review_key.json (not in the page), and results/agent/ag04_review.html (claim_review_page.py).
Usage (from k2/): uv run python scripts/agent/ag04_review.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
from ag01_replay import DEV, RUNS, fine_logs, gold_starts, is_true, named_alerts, parents, threshold  # noqa: E402
from ag04_cost_threshold import PSTAR, logit, say_once  # noqa: E402


def main():
    P = parents()
    logs, _ = fine_logs()
    got = json.loads((RUNS / "fu16_alert_pyes.json").read_text())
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
    clips = []
    for v in DEV:
        b2 = {(m["t"], tuple(m["names"])) for m in say_once(A[v], lambda a: ks[a["qid"]] >= th[a["video"]])}
        h1 = {(m["t"], tuple(m["names"])) for m in say_once(A[v], lambda a: cal[a["qid"]] >= PSTAR)}
        for t, names in sorted(b2 ^ h1):
            step = next(a["step"] for a in A[v] if a["t"] == t)
            say = {"text": f"Speak now: \"Did you skip {' and '.join(names)}?\""}
            quiet = {"text": "Stay silent."}
            src_say = "S-B2 (Fusion's threshold)" if (t, names) in b2 else "H1 (cost threshold)"
            src_quiet = "H1 (cost threshold)" if (t, names) in b2 else "S-B2 (Fusion's threshold)"
            clips.append({"id": f"{v}@{t:.0f}", "video": v, "t0": int(max(0, t - 60)), "t1": int(t + 5),
                          "question": f"At the end of this clip the cook is starting \"{step}\". The assistant may say, by "
                                      f"voice, that an earlier step was skipped. Watching the clip (and what you know of the "
                                      f"recipe), which is right here?",
                          "options": [{**say, "src": src_say}, {**quiet, "src": src_quiet}],
                          "truth": "skipped (no gold start before)" if is_true(list(names), t, gold_starts(v)) else "done before"})
    Path("results/agent").mkdir(parents=True, exist_ok=True)
    Path("results/agent/ag04_review_key.json").write_text(json.dumps({c["id"]: c.pop("truth") for c in clips}, indent=1))
    Path("results/agent/ag04_review_clips.json").write_text(json.dumps(clips, indent=1))
    key = json.loads(Path("results/agent/ag04_review_key.json").read_text())
    print(len(clips), "disagreements;", int(np.sum([k.startswith("skipped") for k in key.values()])), "truly skipped")
    subprocess.run([sys.executable, "scripts/claim_review_page.py", "results/agent/ag04_review_clips.json",
                    "results/agent/ag04_review.html", "AG04: should the assistant speak here?",
                    "Each clip ends when the assistant could say a step was skipped. Tick the option that is right "
                    "(speak or stay silent), or unsure. The sources are hidden until you tick reveal."], check=True)


if __name__ == "__main__":
    main()
