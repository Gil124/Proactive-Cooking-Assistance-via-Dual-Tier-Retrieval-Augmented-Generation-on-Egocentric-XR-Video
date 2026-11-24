"""E136: E128's K2 v4 plus E133's scan for the *when* questions the log lacks (k2/EXPERIMENTS.md E136). CPU; no new calls.

As E128 below, then the 33 *when* questions whose log lacks the asked step take E133's scan answer (data/runs/
e133_when_scan.json: the yes window nearest the reader's time). Against E128 (primary). Writes
results/understanding/e136_v4_scan.md. E155: E136_SRC=retrieve: E154's retrieved looks instead of the scan (outputs …_ret).
Usage: [E136_SRC=retrieve] uv run python scripts/e136_v4_scan.py

E128's description:
E128: K2 v4 (with E110's error look) plus E125's onset look for *when* (k2/EXPERIMENTS.md E128). CPU; no new calls.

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
from k2_bench.understanding import parse_mmss, questions, summarise  # noqa: E402
import e133_when_scan as sc33  # noqa: E402
RET = os.environ.get("E136_SRC") == "retrieve"  # E155: E154's retrieved looks (wording 1) instead of E133's scan
ORD = os.environ.get("E136_ORDER") in ("retrieve", "longest")  # E159: + E158's dated *order* answers (wording 1)
PRES = os.environ.get("E136_PRES") == "retrieve"  # E165: + E164's presence answers (wording 1)
LONGO = os.environ.get("E136_ORDER") == "longest"  # E163: + E162b's (longest segments, both-logged questions too)


def scan_times(qs, rd):
    """qid → E133's answer for the questions whose log lacks the step (as E133's scoring)."""
    ans = json.loads((Path("data/runs/e154_when_retrieve.json") if RET else sc33.OUT).read_text())
    if RET:
        import e154_when_retrieve as r54
        step = {q["qid"]: r54.re.search(r'"(.+)"', q["question"])[1] for q in qs if q["qid"] in ans}
        rw = r54.retrieved([q for q in qs if q["qid"] in ans], step)
    out = {}
    for q in qs:
        if q["qid"] not in ans:
            continue
        wins = rw[q["qid"]] if RET else [(t, t + 3) for t in range(0, max(0, sc33.length(q["video"]) - 3), sc33.STRIDE)]
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        yes = [w[0] for w, s in zip(wins, ans[q["qid"]]["said"]) if s.lower().startswith("yes")]
        ts = tr if not yes else (min(yes, key=lambda t: abs(t - tr)) if tr is not None else yes[0])
        if ts is not None:
            out[q["qid"]] = int(ts)
    return out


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
    sca = scan_times([q for q in qs if q["type"] == "when"], {v: merged("e100c_fine", v) for v in DEV})
    sn = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in on.items()}
    for q in qs:
        if q["qid"] in sca:
            t = sca[q["qid"]]
            sn[q["video"]]["answers"][q["qid"]] = {"time": f"{t // 60}:{t % 60:02d}", "answer": "scan"}
    if ORD:  # E159: the rows' "+ scan" is then E155 + dated order; E155 itself is kept as "E155"
        from e158_order_retrieve import dated_answers
        e155 = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in sn.items()}
        if LONGO:
            from e162_order_longest import main as e162
            dated_answers = lambda: e162(choices=True)  # noqa: E731
        for qid, c in dated_answers().items():
            sn[qid.split("/")[0]]["answers"][qid] = {"answer": c, "choice": c}
    if PRES:  # E165: E163 kept as "E155" (the comparison row); "+ scan" = E163 + E164; "always yes" for reference
        e155 = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in sn.items()}
        said = json.loads(Path("data/runs/e164_presence_retrieve.json").read_text())
        ally = {v: {"answers": dict(r["answers"]), "judged": r["judged"]} for v, r in sn.items()}
        for qid, got in said.items():
            c = "yes" if any(x.lower().startswith("yes") for x in got) else "no"
            sn[qid.split("/")[0]]["answers"][qid] = {"answer": c, "choice": c}
            ally[qid.split("/")[0]]["answers"][qid] = {"answer": "yes", "choice": "yes"}
    res = {"+ scan": sn, **({"E155": e155} if ORD else {}), **({"always yes for the 20 (reference)": ally} if PRES else {}), "v4 + error look + onset look": on, "v4 + error look": err, "e93_live": {v: merged("e93_live", v) for v in DEV}}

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
    L = ["# E136 — K2 v4 (E128: + error look + onset look) plus E133's scan for the *when* questions the log lacks"
         + (" — E155: E154's retrieved looks in place of the scan (rows say “scan”)" if RET else "") + (" — E165: + E164's presence answers (“+ scan” = E163 + E164; the row “E155” is E163)" if PRES else "") + ((" — E163: + E162b's order answers (“+ scan” = E155 + E162b)" if LONGO else " — E159: + E158's dated order answers (“+ scan” = E155 + dated order)") if ORD else ""), "",
         f"{len(DEV)} dev videos ({len(qs)} questions); *now* judged by the 9B (model-judged), the rest objective.", "",
         "| Answers | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    for r in res:
        s = summarise(qs, res[r])
        L.append(f"| {r} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) |", "|---|---|---|---|"]
    out = {}
    for b in (("E155",) if ORD else ()) + ("v4 + error look + onset look", "e93_live"):
        for obj in (False, True):
            d = np.array([sc("+ scan", p, obj) - sc(b, p, obj) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            out[b, obj] = (sc("+ scan", DEV, obj) - sc(b, DEV, obj), lo, hi)
            L.append(f"| + scan − {b} | {'objective w/o presence' if obj else 'understanding'} | {out[b, obj][0] * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} |")
    d, lo, hi = out["E155" if ORD else "v4 + error look + onset look", False]
    L += ["", f"Rule (EXPERIMENTS.md {'E165' if PRES else 'E163' if LONGO else 'E159' if ORD else 'E155' if RET else 'E136'}, fixed before): the {'dated order answers add' if ORD else 'retrieved looks add' if RET else 'scan adds'} to K2 v4 if (+ scan) − {'E155' if ORD else 'E128'} on understanding is > 0 with "
          f"the interval excluding 0: {'met' if d > 0 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f})."]
    Path(f"results/understanding/e136_v4_scan{'_ret' if RET else ''}{'_ord' if ORD else ''}{'long' if LONGO else ''}{'_pres' if PRES else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
