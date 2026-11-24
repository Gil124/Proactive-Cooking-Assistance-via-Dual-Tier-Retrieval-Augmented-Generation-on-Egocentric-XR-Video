"""E170: *when*: check the log's first segment with a look; if the look says no, the next segment (k2/EXPERIMENTS.md E170).
No API; Mac (MLX).

E125 takes the asked step's first segment in the live fine log (E100c's) and looks backwards from its start. 27 of the
78 logged steps start > 10 s before the annotated onset (a short early segment, E152's note). Here, before E125's look:
the 4B (thinking off, 448 px) looks at 3 frames at 1 fps around the middle of each of the step's segments, oldest
first, with E125's question (wording E125_PROMPT); the chosen segment is the first one whose look says yes (up to 4
segments; none says yes: the first segment). E125's backward look then runs from the chosen segment's start (E125's
stored replies reused when the chosen segment is the first). Within 10 s over all 111 *when* questions (the rest: the
reader, as E125); paired video bootstrap (10,000, seed 0) against E125 (the same wording's run).
`--stub`: every check says yes (must reproduce E125). `--dry`: counts only.
Writes data/runs/e170_when_verify{_pN}.json and results/understanding/e170_when_verify{_pN}.md.
Usage: [E125_PROMPT=2|3] uv run python scripts/e170_when_verify.py [--dry | --stub]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e125_onset_look as ol  # noqa: E402 (sets E107_K=3; reads E125_PROMPT)
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS = Path("data/runs")
SUF = "" if ol.PW == "1" else f"_p{ol.PW}"
EXP = {"1": "E170", "2": "E170b"}.get(ol.PW, "E170c")
OUT = RUNS / f"e170_when_verify{SUF}.json"
MAXSEG = 4


def mid(s):
    m = int((s["t_start"] + s["t_end"]) / 2)
    return (max(0, m - 1), max(0, m - 1) + 3)


def yes(x):
    return x.lower().startswith("yes")


def main(dry, stub):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    old = json.loads(ol.E125.read_text())
    cand = {}
    for q in qs:
        step = re.search(r'"(.+)"', q["question"])[1]
        segs = sorted((s for s in logs[q["video"]] if s["text"] == step), key=lambda s: s["t_start"])
        if segs:
            cand[q["qid"]] = (step, segs[:MAXSEG])
    print(len(qs), "when;", len(cand), "logged;", sum(len(c[1]) > 1 for c in cand.values()), "with more than one segment", flush=True)
    if dry:
        return
    st = {} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    m = None
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")

    def look(fr, step, w):
        p = m._template(m.processor, m.config, ol.ask(step), num_images=3, enable_thinking=False)
        out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
        return str(getattr(out, "text", out)).split("</think>")[-1].strip()
    for v in DEV:
        vq = [q for q in qs if q["video"] == v and q["qid"] in cand and q["qid"] not in st]
        if not vq:
            continue
        if stub:
            for q in vq:
                st[q["qid"]] = {"checks": ["yes"], "chosen": 0, "windows": old[q["qid"]]["windows"], "said": old[q["qid"]]["said"]}
            continue
        fr = frames(v, {mid(s) for q in vq for s in cand[q["qid"]][1]})
        for q in vq:
            step, segs = cand[q["qid"]]
            checks, k = [], 0
            for i, s in enumerate(segs):  # stop at the first yes
                checks.append(look(fr, step, mid(s)))
                if yes(checks[-1]):
                    k = i
                    break
            s0 = int(segs[k]["t_start"])
            ws = [(s0 - b, s0 - b + 3) for b in ol.BACK if s0 - b >= 0]
            if k == 0:
                said = old[q["qid"]]["said"]
            else:
                fb, said = frames(v, set(ws)), []
                for w in ws:
                    said.append(look(fb, step, w))
                    if not yes(said[-1]):
                        break
            st[q["qid"]] = {"checks": checks, "chosen": k, "windows": ws, "said": said}
        OUT.write_text(json.dumps(st, indent=1))
        print(v, len(vq), "questions checked", flush=True)

    def onset(r):
        t = r["windows"][0][1] if r["windows"] else None
        for w, s in zip(r["windows"], r["said"]):
            if not yes(s):
                break
            t = w[0]
        return t
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok = {"new": {}, "e125": {}}
    moved = 0
    for q in qs:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        tn = te = tr
        if q["qid"] in cand:
            segs = cand[q["qid"]][1]
            r, o = st[q["qid"]], old[q["qid"]]
            tn = onset(r) if r["windows"] else int(segs[r["chosen"]]["t_start"])
            te = onset(o) if o["windows"] else int(segs[0]["t_start"])
            moved += r["chosen"] != 0
        ok["new"][q["qid"]] = float(tn is not None and abs(tn - q["t"]) <= 10)
        ok["e125"][q["qid"]] = float(te is not None and abs(te - q["t"]) <= 10)
    per = {v: [ok["new"][q["qid"]] - ok["e125"][q["qid"]] for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    lo, hi = np.percentile([np.mean([x for v in p for x in per[v]]) for p in picks], [2.5, 97.5])
    N, E = np.mean(list(ok["new"].values())), np.mean(list(ok["e125"].values()))
    L = [f"# {EXP} — *when*: the first segment checked by a look, else the next" + (" (STUB: every check yes)" if stub else ""), "",
         f"{len(qs)} *when* questions, {len(DEV)} dev videos; {len(cand)} logged, checked segment by segment (up to {MAXSEG}); "
         f"{moved} moved to a later segment. Objective.", "",
         "| Answer | within 10 s |", "|---|---|", f"| checked segment + onset look ({EXP}) | {N:.1%} |",
         f"| first segment + onset look (E125{'' if ol.PW == '1' else ', wording ' + ol.PW}) | {E:.1%} |", "",
         f"{EXP} − E125: {(N - E) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E170' else '; E170’s'}): checking the segment helps *when* if {EXP} − E125 "
         f"is ≥ +4 points with the interval excluding 0: {'met' if N - E >= 0.04 and lo > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e170_when_verify{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
