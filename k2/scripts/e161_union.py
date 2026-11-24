"""E161: retrieve-then-look over the union of both retrievers' windows (k2/EXPERIMENTS.md E161). CPU; no new calls.

Per wording N (1: E154 / E158 + E160a / E160b; 2, 3: E154b / E154c, E158b / E158c + the SigLIP 2 runs with that
wording), the windows looked at are the union of Qwen3-VL-Embedding's top 5 and SigLIP 2's top 5 (each retriever's own
replies; a window both chose counts once, its Qwen run's reply). *When* (the 33 questions the log lacks): E154's answer
rule over the union (the yes nearest the reader's time, else the reader), within 10 s, scored in points of all 111.
*Order* (the 60 questions with a missing step): E158's (each missing step's earliest yes over the union; both dated: the
earlier; else the reader), accuracy over all 112. Paired video bootstrap (10,000, seed 0) against the reader.
Writes results/understanding/e161_union{_pN}.md.
Usage: uv run python scripts/e161_union.py [N]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from k2_bench.understanding import parse_mmss, questions, score_one  # noqa: E402

RUNS = Path("data/runs")
PW = sys.argv[1] if len(sys.argv) > 1 else "1"
S = "" if PW == "1" else f"_p{PW}"
EXP = {"1": "E161", "2": "E161b"}.get(PW, "E161c")


def union(items, step, q_said, s_said):
    wq, ws = r54.retrieved(items, step, False), r54.retrieved(items, step, True)
    out = {}
    for i in items:
        k = i["qid"]
        rep = dict(zip(wq[k], q_said[k]))
        for w, a in zip(ws[k], s_said[k]):
            rep.setdefault(w, a)
        out[k] = rep
    return out


def boot(per, n):
    vids = sorted(per)
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    d = np.array([sum(x for v in p for x in per[v]) / n for p in picks])
    return np.percentile(d, [2.5, 97.5])


def when_part(logs, rd):
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    step = {q["qid"]: re.search(r'"(.+)"', q["question"])[1] for q in qs}
    miss = [q for q in qs if not any(s["text"] == step[q["qid"]] for s in logs[q["video"]])]
    jq = json.loads((RUNS / f"e154_when_retrieve{S}.json").read_text())
    js = json.loads((RUNS / f"e154_when_retrieve{S}_sig.json").read_text())
    U = union(miss, step, {k: v["said"] for k, v in jq.items()}, {k: v["said"] for k, v in js.items()})
    per, S_, R_ = {}, 0, 0
    for q in miss:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        yes = [w[0] for w, s in U[q["qid"]].items() if s.lower().startswith("yes")]
        ts = tr if not yes else (min(yes, key=lambda t: abs(t - tr)) if tr is not None else yes[0])
        ok_s, ok_r = float(ts is not None and abs(ts - q["t"]) <= 10), float(tr is not None and abs(tr - q["t"]) <= 10)
        per.setdefault(q["video"], []).append(ok_s - ok_r)
        S_, R_ = S_ + ok_s, R_ + ok_r
    lo, hi = boot(per, len(qs))
    return len(qs), len(miss), int(S_), int(R_), (S_ - R_) / len(qs), lo, hi, np.mean([len(u) for u in U.values()])


def order_part(logs, rd):
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    first = {}
    for v in DEV:
        for s in sorted(logs[v], key=lambda s: s["t_start"]):
            first.setdefault((v, s["text"]), int(s["t_start"]))
    pairs = {q["qid"]: re.findall(r'"([^"]+)"', q["question"])[:2] for q in qs}
    jq = json.loads((RUNS / f"e158_order_retrieve{S}.json").read_text())
    js = json.loads((RUNS / f"e158_order_retrieve{S}_sig.json").read_text())
    items = [{"qid": k, "video": k.split("|", 1)[0]} for k in jq]
    U = union(items, {i["qid"]: i["qid"].split("|", 1)[1] for i in items}, jq, js)
    when = dict(first)
    for k, rep in U.items():
        yes = [w[0] for w, s in rep.items() if s.lower().startswith("yes")]
        if yes:
            when[tuple(k.split("|", 1))] = min(yes)
    per, N_, R_ = {}, 0, 0
    for q in qs:
        r = score_one(q, rd[q["video"]]["answers"].get(q["qid"]) or {}, None) or 0
        n = r
        x, y = pairs[q["qid"]]
        tx, ty = when.get((q["video"], x)), when.get((q["video"], y))
        if not ((q["video"], x) in first and (q["video"], y) in first) and tx is not None and ty is not None and tx != ty:
            c = "A" if tx < ty else "B"
            n = score_one(q, {"answer": c, "choice": c}, None) or 0
        per.setdefault(q["video"], []).append(n - r)
        N_, R_ = N_ + n, R_ + r
    lo, hi = boot(per, len(qs))
    return len(qs), N_ / len(qs), R_ / len(qs), (N_ - R_) / len(qs), lo, hi


def main():
    logs, _ = fine_logs()
    rd = {v: merged("e100c_fine", v) for v in DEV}
    n, m, s_, r_, d, lo, hi, nw = when_part(logs, rd)
    no, a, b, do, loo, hio = order_part(logs, rd)
    okw, oko = d >= 0.02 and lo > 0, do >= 0.04 and loo > 0
    L = [f"# {EXP} — retrieve-then-look over the union of both retrievers' windows (wording {PW})", "",
         f"Windows: Qwen3-VL-Embedding's top 5 ∪ SigLIP 2's top 5 (mean {nw:.1f} per *when* question); replies reused. Objective.", "",
         "| Part | union | reader | union − reader (95 % interval) |", "|---|---|---|---|",
         f"| *when* (the {m} the log lacks; points of all {n}) | {s_} / {m} | {r_} / {m} | {d * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}) |",
         f"| *order* (all {no}) | {a:.1%} | {b:.1%} | {do * 100:+.1f} ({loo * 100:+.1f} … {hio * 100:+.1f}) |", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before): *when* by E154's rule: {'met' if okw else 'not met'}; *order* by E158's rule: "
         f"{'met' if oko else 'not met'}."]
    Path(f"results/understanding/e161_union{S}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
