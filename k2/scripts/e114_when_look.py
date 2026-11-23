"""E114: *when* by choosing among the fine log's segments of the step with a look (k2/EXPERIMENTS.md E114). No API; Mac.

K2 v4's *when* (E106) takes the first segment of the asked step in the live fine log (E100c's), else the 9B reader's
never-unknown answer on `e100c_fine`. Here, when the log has two or more segments of the step, the 4B VLM (observer's
model, thinking off) looks at each of the first 4 by time: 3 frames evenly spaced over the segment (as E107's frames,
448 px), asked "Do these frames show the person doing this step: "<step>"? Answer yes or no." The answer is the start
of the earliest segment answered yes; if none, the first segment (as v4). Within 10 s; paired video bootstrap (10,000,
seed 0) against v4's *when*. Writes data/runs/e114_when_look.json and results/understanding/e114_when_look.md.
Usage: uv run python scripts/e114_when_look.py [--dry]
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ["E107_K"] = "3"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS = Path("data/runs")
OUT = RUNS / "e114_when_look.json"
MAXC = 4


def main(dry):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    cand = {}
    for q in qs:
        step = re.search(r'"(.+)"', q["question"])[1]
        segs = [s for s in logs[q["video"]] if s["text"] == step]
        cand[q["qid"]] = (step, [(int(s["t_start"]), int(np.ceil(s["t_end"]))) for s in segs])
    multi = [q for q in qs if len(cand[q["qid"]][1]) > 1]
    print(len(qs), "when;", len(multi), "with 2+ segments;", sum(min(MAXC, len(cand[q["qid"]][1])) for q in multi), "looks", flush=True)
    if dry:
        q = multi[0]
        print(cand[q["qid"]])
        return
    from k2_bench.models import load_model
    m = load_model("qwen35_4b_mlx4", "mps")
    ans = json.loads(OUT.read_text()) if OUT.exists() else {}
    for v in DEV:
        vq = [q for q in multi if q["video"] == v and q["qid"] not in ans]
        if not vq:
            continue
        fr = frames(v, {w for q in vq for w in cand[q["qid"]][1][:MAXC]})
        for q in vq:
            step, ws = cand[q["qid"]]
            said = []
            for w in ws[:MAXC]:
                p = m._template(m.processor, m.config, f"These 3 frames, in time order, are from an egocentric cooking video. "
                                f"Do these frames show the person doing this step: \"{step}\"? Answer yes or no.",
                                num_images=3, enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                said.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
            ans[q["qid"]] = {"windows": ws[:MAXC], "said": said}
        OUT.write_text(json.dumps(ans, indent=1))
        print(v, len(vq), "questions looked at", flush=True)
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok_v4, ok_lk = {}, {}
    for q in qs:
        step, ws = cand[q["qid"]]
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        t4 = ws[0][0] if ws else tr
        tl = t4
        if q["qid"] in ans:
            yes = [w for w, s in zip(ans[q["qid"]]["windows"], ans[q["qid"]]["said"]) if s.lower().startswith("yes")]
            tl = yes[0][0] if yes else t4
        ok_v4[q["qid"]] = float(t4 is not None and abs(t4 - q["t"]) <= 10)
        ok_lk[q["qid"]] = float(tl is not None and abs(tl - q["t"]) <= 10)
    per = {v: [(ok_lk[q["qid"]], ok_v4[q["qid"]]) for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([np.mean([a - b for v in p for a, b in per[v]]) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    A, B = np.mean(list(ok_lk.values())), np.mean(list(ok_v4.values()))
    moved = sum(ok_lk[q["qid"]] != ok_v4[q["qid"]] for q in qs)
    L = ["# E114 — *when*: choose among the fine log's segments of the step with a 4B look", "",
         f"{len(qs)} *when* questions, {len(DEV)} dev videos; {len(multi)} have 2+ segments of the asked step (looked at). Objective.", "",
         "| Answer | within 10 s |", "|---|---|", f"| look among segments (E114) | {A:.1%} |", f"| first segment (K2 v4, E106) | {B:.1%} |", "",
         f"Look − first: {(A - B) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled); {moved} questions changed.", "",
         f"Rule (EXPERIMENTS.md E114, fixed before): the look improves *when* if look − first is ≥ +4 points with the interval excluding 0: "
         f"{'met' if A - B >= 0.04 and lo > 0 else 'not met'}."]
    Path("results/understanding/e114_when_look.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
