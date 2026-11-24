"""E153: the live error look over the step's longest segment in the log, not its first (k2/EXPERIMENTS.md E153).
No API; Mac (MLX). A copy of e140_error_allsegs.py with the window changed.

E108 looks at 6 frames evenly spaced over the first segment of the asked step in the live fine log (E100c's). Here the
6 frames are spaced the same way (el.frames) over the step's longest segment (ties: the first). Same prompt as E108
(wording 1), 448 px; where the log lacks the step, the 9B reader's answer on `e100c_fine`. Only the window changes; where
the longest segment is the first, the answer is E108's. Balanced accuracy; paired video bootstrap (10,000, seed 0)
against E108 and the reader. `--stub`: E108's answers (must give +0.0). `--dry`: counts only.
Writes data/runs/e153_error_longest.json and results/understanding/e153_error_longest.md.
Usage: uv run python scripts/e153_error_longest.py [--dry | --stub]
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["E107_ARM"] = "log"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e107_error_look as el  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS = Path("data/runs")
OUT = RUNS / "e153_error_longest.json"


def union_times():
    """(video, step) → (the longest segment's window, or None if it is the first segment, as E108; segment count)."""
    os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                      E100_SRC="e93_live", E100_OUT="e100c_fine")
    from e100_fine_steps import fine_logs
    logs, _ = fine_logs()
    out = {}
    for v, segs in logs.items():
        for st in {s["text"] for s in segs}:
            mine = [s for s in segs if s["text"] == st]
            lg = max(mine, key=lambda s: s["t_end"] - s["t_start"])
            out[v, st] = (None if lg is mine[0] else (int(lg["t_start"]), int(np.ceil(lg["t_end"]))), len(mine))
    return out


def main(dry, stub):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    lw, ut = el.log_windows(), union_times()
    multi = [q for q in qs if el.window(q, lw) and ut[q["video"], el.step_of(q)][0]]
    print(len(qs), "error questions;", sum(bool(el.window(q, lw)) for q in qs), "with the step in the log;", len(multi), "whose longest segment is not the first (frames change)", flush=True)
    if dry:
        q = multi[0]
        print(el.window(q, lw), ut[q["video"], el.step_of(q)])
        return
    e8 = json.loads((RUNS / "e107_error_look_log.json").read_text())
    if stub:
        ans = e8
    else:
        ans = json.loads(OUT.read_text()) if OUT.exists() else {}
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in vids:
            vq = [q for q in multi if q["video"] == v and q["qid"] not in ans]
            if not vq:
                continue
            fr = el.frames(v, {ut[v, el.step_of(q)][0] for q in vq})
            for q in vq:
                ims = fr[ut[v, el.step_of(q)][0]]
                p = m._template(m.processor, m.config, el.prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=ims, max_tokens=16, temperature=0.0, verbose=False)
                raw = str(getattr(out, "text", out)).split("</think>")[-1].strip()
                ans[q["qid"]] = {"answer": raw, "raw": raw}
            OUT.write_text(json.dumps(ans, indent=1))
            print(v, len(vq), "answered", flush=True)
        ans = {**e8, **ans}  # one-segment steps and fallbacks: E108's
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    look = {q["qid"]: read[q["qid"]] if e8[q["qid"]].get("fallback") else score_one(q, ans[q["qid"]], None) for q in qs}
    e108 = {q["qid"]: read[q["qid"]] if e8[q["qid"]].get("fallback") else score_one(q, e8[q["qid"]], None) for q in qs}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    b = {n: el.bal(qs, x, vids) for n, x in (("look", look), ("e108", e108), ("read", read))}
    d8 = np.percentile([el.bal(qs, look, p) - el.bal(qs, e108, p) for p in picks], [2.5, 97.5])
    dr = np.percentile([el.bal(qs, look, p) - el.bal(qs, read, p) for p in picks], [2.5, 97.5])
    L = ["# E153 — the live error look over the step's longest segment in the log" + (" (STUB: E108's answers)" if stub else ""), "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos; {len(multi)} have a longest segment that is not the first (frames changed). Objective.", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| 4B look, longest segment (E153) | {b['look']:.1%} |",
         f"| 4B look, first segment (E108) | {b['e108']:.1%} |", f"| 9B reader on `e100c_fine` | {b['read']:.1%} |", "",
         f"E153 − E108: {(b['look'] - b['e108']) * 100:+.1f} ({d8[0] * 100:+.1f} … {d8[1] * 100:+.1f}); E153 − reader: "
         f"{(b['look'] - b['read']) * 100:+.1f} ({dr[0] * 100:+.1f} … {dr[1] * 100:+.1f}); 95 % intervals, videos resampled.", "",
         f"Rule (EXPERIMENTS.md E153, fixed before): the longest segment helps the error look if E153 − E108 is ≥ +4 points with the interval "
         f"excluding 0: {'met' if b['look'] - b['e108'] >= 0.04 and d8[0] > 0 else 'not met'}."]
    Path(f"results/understanding/e153_error_longest{'_stub' if stub else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
