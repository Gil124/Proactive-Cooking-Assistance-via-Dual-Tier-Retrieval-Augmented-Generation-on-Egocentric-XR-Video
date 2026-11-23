"""E128: K2 v4 (with E110's error look) plus E125's onset look for *when* (k2/EXPERIMENTS.md E128). CPU; no new calls.

As E110 (v4 + E108's error answers), but for the *when* questions whose log has the asked step, the time is E125's
(the onset moved back by the 4B's look; data/runs/e125_onset_look.json, or …_p{E125_PROMPT}.json). Only those *when*
answers change. Against E110 (primary) and K2 v3 live (`e93_live`); understanding and the objective parts without
presence; paired video bootstrap (10,000, seed 0). Writes results/understanding/e128_v4_onset{suffix}.md.
Usage: [E125_PROMPT=2|3] uv run python scripts/e128_v4_onset.py
"""
import os
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, merged, v4  # noqa: E402
from e125_onset_look import OUT, SUF  # noqa: E402 (reads E125_PROMPT)
from k2_bench.understanding import questions, summarise  # noqa: E402


def cand_onsets():
    """qid → onset: the start of the earliest window in the unbroken run of yes answers ending at s, else s (as E125)."""
    out = {}
    for qid, a in json.loads(OUT.read_text()).items():
        t = a["windows"][0][1] if a["windows"] else None  # s = the first window's end
        for w, said in zip(a["windows"], a["said"]):
            if not said.lower().startswith("yes"):
                break
            t = w[0]
        if t is not None:
            out[qid] = int(t)
    return out


def main():
    qs = [q for q in questions("dev") if q["video"] in DEV]
    look = json.loads(Path("data/runs/e107_error_look_log.json").read_text())
    base = v4()
    err = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in base.items()}
    for q in qs:
        if q["type"] == "error" and not look[q["qid"]].get("fallback"):
            err[q["video"]]["answers"][q["qid"]] = {"answer": look[q["qid"]]["answer"]}
    ons = cand_onsets()
    on = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in err.items()}
    for q in qs:
        if q["qid"] in ons:
            t = ons[q["qid"]]
            on[q["video"]]["answers"][q["qid"]] = {"time": f"{t // 60}:{t % 60:02d}", "answer": "rule"}
    res = {"v4 + error look + onset look": on, "v4 + error look": err, "e93_live": {v: merged("e93_live", v) for v in DEV}}

    def sc(r, pick, obj):
        rq, rr = [], {}
        for k, v in enumerate(pick):
            kk = f"{v}#{k}"
            rr[kk] = {"answers": {f"{kk}|{q}": a for q, a in res[r][v]["answers"].items()},
                      "judged": {f"{kk}|{q}": j for q, j in res[r][v]["judged"].items()}}
            rq += [{**q, "video": kk, "qid": f"{kk}|{q['qid']}"} for q in qs if q["video"] == v]
        s = summarise(rq, rr)
        return float(np.mean([s["when_10s"] or 0, s["order"] or 0, s["error"] or 0])) if obj else s["understanding"]
    keys = ("understanding", "now", "when_10s", "order", "presence", "error")
    L = ["# E128 — K2 v4 (+ E110's error look) plus E125's onset look for *when*" + (f" (wording {SUF[2:]})" if SUF else ""), "",
         f"{len(DEV)} dev videos ({len(qs)} questions); *now* judged by the 9B (model-judged), the rest objective.", "",
         "| Answers | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) |", "|---|---|---|---|"]
    out = {}
    for b in ("v4 + error look", "e93_live"):
        for obj in (False, True):
            d = np.array([sc("v4 + error look + onset look", p, obj) - sc(b, p, obj) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            out[b, obj] = (sc("v4 + error look + onset look", DEV, obj) - sc(b, DEV, obj), lo, hi)
            L.append(f"| + onset look − {b} | {'objective w/o presence' if obj else 'understanding'} | {out[b, obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out["v4 + error look", False]
    L += ["", f"Rule (EXPERIMENTS.md E128, fixed before): the onset look adds to K2 v4 if (+ onset look) − (v4 + error look) on understanding is > 0 with "
          f"the interval excluding 0: {'met' if d > 0 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path(f"results/understanding/e128_v4_onset{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
