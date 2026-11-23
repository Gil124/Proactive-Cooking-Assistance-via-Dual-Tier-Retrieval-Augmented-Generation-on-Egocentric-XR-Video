"""E112: *now* by looking — the 4B VLM picks the sub-step from the recipe's list (k2/EXPERIMENTS.md E112). No API; Mac.

For each dev *now* question (14 dev videos, asked time t), the observer's VLM (Qwen3.5 4B MLX, thinking off) sees the 4
frames at t − 3, t − 2, t − 1, t (1 fps grid, 448 px wide), in time order, and the recipe's sub-step list (E104's
`steps()`: every distinct annotated sub-step of the recipe, numbered, plus "none of these"); it answers the number.
Greedy, one call per question. Objective: the chosen sub-step equals the gold one (as E102's exact share), against
E102's rule (the live fine log's sub-step at t); paired video bootstrap (10,000, seed 0).
Writes data/runs/e112_now_look.json and results/understanding/e112_now_look.md.
Usage: uv run python scripts/e112_now_look.py [--dry]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e104_zeroshot import steps  # noqa: E402  (sets E100c's env)
from e100_fine_steps import DEV  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.understanding import clean, questions  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

WIDTH = 448
RUNS = Path("data/runs")
OUT = RUNS / "e112_now_look.json"


def frames(v, times):
    need = sorted({max(0, round(t) - k) for t in times for k in range(4)})
    got, k = {}, 0
    for ft, f in sample_frames(captaincook4d.video_path(v), 1.0, max(need) + 2.0):
        while k < len(need) and ft >= need[k] - 0.5:
            im = Image.fromarray(f)
            got[need[k]] = im.resize((WIDTH, round(im.height * WIDTH / im.width)))
            k += 1
        if k == len(need):
            break
    return {t: [got[max(0, round(t) - k)] for k in (3, 2, 1, 0)] for t in times}


def prompt(opts):
    lines = "\n".join(f"{i + 1}. {o}" for i, o in enumerate(opts)) + f"\n{len(opts) + 1}. none of these"
    return ("These 4 frames, 1 s apart, are from an egocentric cooking video; the last one is now. Which step of the recipe "
            f"is the person doing now? Answer with the number of one option only.\n{lines}")


def main(dry):
    S = steps()
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in DEV]
    print(len(qs), "now questions;", sum(clean(q["gold"]) in S[q["video"].split("_")[0]] for q in qs), "golds in the list", flush=True)
    if dry:
        q = qs[0]
        fr = frames(q["video"], [q["t"]])
        print(len(fr[q["t"]]), fr[q["t"]][0].size)
        print(prompt(S[q["video"].split("_")[0]]))
        return
    from k2_bench.models import load_model
    m = load_model("qwen35_4b_mlx4", "mps")
    ans = json.loads(OUT.read_text()) if OUT.exists() else {}
    for v in DEV:
        vq = [q for q in qs if q["video"] == v and q["qid"] not in ans]
        if not vq:
            continue
        opts = S[v.split("_")[0]]
        fr = frames(v, [q["t"] for q in vq])
        for q in vq:
            p = m._template(m.processor, m.config, prompt(opts), num_images=4, enable_thinking=False)
            out = m._generate(m.model, m.processor, p, image=fr[q["t"]], max_tokens=8, temperature=0.0, verbose=False)
            raw = str(getattr(out, "text", out)).split("</think>")[-1].strip()
            n = re.search(r"\d+", raw)
            i = int(n[0]) - 1 if n else -1
            ans[q["qid"]] = {"answer": opts[i] if 0 <= i < len(opts) else "none", "raw": raw}
        OUT.write_text(json.dumps(ans, indent=1))
        print(v, len(vq), "answered", flush=True)
    rule = json.loads((RUNS / "e102_now_rule.json").read_text())["answers"]
    look = {q["qid"]: float(clean(ans[q["qid"]]["answer"]) == clean(q["gold"])) for q in qs}
    rl = {q["qid"]: float(clean(rule[q["video"]][q["qid"]]["answer"]) == clean(q["gold"])) for q in qs}
    per = {v: [(look[q["qid"]], rl[q["qid"]]) for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([np.mean([a - b for v in p for a, b in per[v]]) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    L_, R_ = np.mean(list(look.values())), np.mean(list(rl.values()))
    none = np.mean([ans[q["qid"]]["answer"] == "none" for q in qs])
    L = ["# E112 — *now* by looking: the 4B picks the sub-step from the recipe's list (4 frames up to the asked time)", "",
         f"{len(qs)} *now* questions, {len(DEV)} dev videos. Objective: the answer is exactly the annotated sub-step. "
         f"The VLM chose \"none of these\" for {none:.0%}.", "",
         "| Answer | exact sub-step |", "|---|---|", f"| 4B look (E112) | {L_:.1%} |", f"| fine log by rule (E102) | {R_:.1%} |", "",
         f"Look − rule: {(L_ - R_) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md E112, fixed before): looking beats the log for *now* if look − rule on the exact share is ≥ +4 points with "
         f"the interval excluding 0: {'met' if L_ - R_ >= 0.04 and lo > 0 else 'not met'}."]
    Path("results/understanding/e112_now_look.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
