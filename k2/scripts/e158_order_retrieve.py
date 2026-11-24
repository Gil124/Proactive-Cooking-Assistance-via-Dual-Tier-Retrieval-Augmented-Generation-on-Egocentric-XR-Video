"""E158: *order* where the live log lacks a step: date it by retrieve-then-look (k2/EXPERIMENTS.md E158). No API; Mac (MLX).

For each *order* question ("Which happened first? A: "<x>" or B: "<y>"") with at least one step missing from the live
fine log (E100c's): each missing step is dated as in E154: the step text's 5 best-matching 3 s windows by
Qwen3-VL-Embedding (starts ≥ 15 s apart), the 4B asks E133's question on each (wording E133_PROMPT), and the step's time
is the earliest yes window's start (none: undated). A step in the log is dated by its first segment's start. If both
steps are dated, the answer is the earlier; otherwise the 9B reader's answer on `e100c_fine`. Other questions keep the
reader's answers. Accuracy over all 112 order questions; paired video bootstrap (10,000, seed 0) against the reader.
`--stub`: no yes anywhere (must reproduce the reader). `--dry`: counts only.
Writes data/runs/e158_order_retrieve{_pN}.json and results/understanding/e158_order_retrieve{_pN}.md.
Usage: [E133_PROMPT=2|3] uv run python scripts/e158_order_retrieve.py [--dry | --stub]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402 (reads E133_PROMPT; sets E107_K=3)
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS = Path("data/runs")
SUF = r54.SUF
EXP = "E160b" if r54.SIG else {"": "E158", "_p2": "E158b"}.get(SUF, "E158c")  # E160b: E154_ENC=siglip2
OUT = RUNS / f"e158_order_retrieve{SUF}.json"


def main(dry, stub):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    first = {}
    for v in DEV:
        for s in sorted(logs[v], key=lambda s: s["t_start"]):
            first.setdefault((v, s["text"]), int(s["t_start"]))
    pairs = {q["qid"]: re.findall(r'"([^"]+)"', q["question"])[:2] for q in qs}
    miss = sorted({(q["video"], x) for q in qs for x in pairs[q["qid"]] if (q["video"], x) not in first})
    items = [{"qid": f"{v}|{x}", "video": v} for v, x in miss]
    wins = r54.retrieved(items, {i["qid"]: i["qid"].split("|", 1)[1] for i in items})
    touched = [q for q in qs if any((q["video"], x) not in first for x in pairs[q["qid"]])]
    print(len(qs), "order;", len(touched), "with a step missing from the log;", len(miss), "missing (video, step);", 5 * len(miss), "looks", flush=True)
    if dry:
        print(items[0], wins[items[0]["qid"]])
        return
    said = {} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            vi = [i for i in items if i["video"] == v and i["qid"] not in said]
            if not vi:
                continue
            fr = frames(v, {w for i in vi for w in wins[i["qid"]]})
            for i in vi:
                got = []
                for w in wins[i["qid"]]:
                    p = m._template(m.processor, m.config, r54.ASK.format(step=i["qid"].split("|", 1)[1]), num_images=3, enable_thinking=False)
                    out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                    got.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
                said[i["qid"]] = got
            OUT.write_text(json.dumps(said, indent=1))
            print(v, len(vi), "steps looked for", flush=True)
    when = dict(first)
    for i in items:
        yes = [w[0] for w, s in zip(wins[i["qid"]], said.get(i["qid"], [])) if s.lower().startswith("yes")]
        if yes:
            when[tuple(i["qid"].split("|", 1))] = min(yes)
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok_r, ok_n, used = {}, {}, 0
    for q in qs:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        ok_r[q["qid"]] = score_one(q, a, None) or 0
        ok_n[q["qid"]] = ok_r[q["qid"]]
        x, y = pairs[q["qid"]]
        tx, ty = when.get((q["video"], x)), when.get((q["video"], y))
        if q in touched and tx is not None and ty is not None and tx != ty:
            ok_n[q["qid"]] = score_one(q, {"answer": "A" if tx < ty else "B", "choice": "A" if tx < ty else "B"}, None) or 0
            used += 1
    per = {v: [(ok_n[q["qid"]] - ok_r[q["qid"]]) for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([np.mean([x for v in p for x in per[v]]) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    R, N = np.mean(list(ok_r.values())), np.mean(list(ok_n.values()))
    L = [f"# {EXP} — *order* where the live log lacks a step: the step dated by retrieve-then-look" + (" (STUB: no yes)" if stub else ""), "",
         f"{len(qs)} *order* questions, {len(DEV)} dev videos; {len(touched)} with a step missing from the log; answered by the dated steps "
         f"for {used} (the rest: the reader). Objective.", "",
         "| Answers | order accuracy (all 112) |", "|---|---|", f"| retrieve-then-look dating ({EXP}) | {N:.1%} |", f"| 9B reader on `e100c_fine` | {R:.1%} |", "",
         f"{EXP} − reader: {(N - R) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E158' else '; E158’s'}): dating the missing steps helps *order* if {EXP} − reader is "
         f"≥ +4 points with the interval excluding 0: {'met' if N - R >= 0.04 and lo > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e158_order_retrieve{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)


def dated_answers(path=OUT):
    """qid → "A" / "B" for the order questions E158 answers by the dated steps (E159's K2 v4 composition)."""
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "order" and q["video"] in DEV]
    first = {}
    for v in DEV:
        for s in sorted(logs[v], key=lambda s: s["t_start"]):
            first.setdefault((v, s["text"]), int(s["t_start"]))
    said = json.loads(Path(path).read_text())
    items = [{"qid": k, "video": k.split("|", 1)[0]} for k in said]
    wins = r54.retrieved(items, {i["qid"]: i["qid"].split("|", 1)[1] for i in items})
    when = dict(first)
    for i in items:
        yes = [w[0] for w, s in zip(wins[i["qid"]], said[i["qid"]]) if s.lower().startswith("yes")]
        if yes:
            when[tuple(i["qid"].split("|", 1))] = min(yes)
    out = {}
    for q in qs:
        x, y = re.findall(r'"([^"]+)"', q["question"])[:2]
        if (q["video"], x) in first and (q["video"], y) in first:
            continue
        tx, ty = when.get((q["video"], x)), when.get((q["video"], y))
        if tx is not None and ty is not None and tx != ty:
            out[q["qid"]] = "A" if tx < ty else "B"
    return out
