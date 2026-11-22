"""E107: are the annotated errors visible to the local VLM at all? (k2/EXPERIMENTS.md E107). No API; Mac (MLX).

For each dev *error* question (14 dev videos; each annotated error, gold yes, is paired with another video's error of the
same category, gold no, over the same step window), the observer's VLM (Qwen3.5 4B MLX, `qwen35_4b_mlx4`) sees K = 6
frames evenly spaced over the question's own window (its stated start–end; 1 fps grid; resized to 448 px wide), in time
order, with the question asked of the frames instead of the record. No memory, no notes: an upper reference for what a
look at the right moment can tell. Greedy, one call per question. Scored as the benchmark (`score_one`; balanced
accuracy, chance 50 %); paired video bootstrap (10,000 resamples, seed 0), against chance and against the 9B reader on
`e100c_fine`. Writes data/runs/e107_error_look.json and results/understanding/e107_error_look.md.
Usage: uv run python scripts/e107_error_look.py [--dry]   (--dry: frames and prompts only, no model)
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.understanding import parse_mmss, questions, score_one  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

K, WIDTH = 6, 448
RUNS = Path("data/runs")
OUT = RUNS / "e107_error_look.json"


def window(q):
    a, b = re.search(r"\(around (\d+:\d{2})–(\d+:\d{2})\)", q["question"]).groups()
    return parse_mmss(a), parse_mmss(b)


def frames(v, wins):
    want = {w: list(np.linspace(w[0], max(w[0], w[1] - 1), K).round()) for w in wins}
    need = sorted({t for ts in want.values() for t in ts})
    got, k = {}, 0
    for t, f in sample_frames(captaincook4d.video_path(v), 1.0, max(need) + 2.0):
        while k < len(need) and t >= need[k] - 0.5:
            im = Image.fromarray(f)
            got[need[k]] = im.resize((WIDTH, round(im.height * WIDTH / im.width)))
            k += 1
        if k == len(need):
            break
    return {w: [got[t] for t in ts if t in got] for w, ts in want.items()}


def prompt(q, k):
    return (f"These {k} frames, in time order, are from an egocentric cooking video. "
            + q["question"].replace("does the record show this", "do these frames show this"))


def bal(qs, ok, pick):
    s = {"yes": [], "no": []}
    for v in pick:
        for q in qs:
            if q["video"] == v:
                s[q["gold"]].append(ok[q["qid"]])
    return (np.mean(s["yes"]) + np.mean(s["no"])) / 2 if s["yes"] and s["no"] else 0.5


def main(dry):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    print(len(qs), "error questions,", len({window(q) for q in qs}), "windows", flush=True)
    if dry:
        v = qs[0]["video"]
        fr = frames(v, {window(q) for q in qs if q["video"] == v})
        for q in qs[:2]:
            print(window(q), len(fr[window(q)]), fr[window(q)][0].size, "|", prompt(q, K))
        return
    from k2_bench.models import load_model
    m = load_model("qwen35_4b_mlx4", "mps")
    ans = json.loads(OUT.read_text()) if OUT.exists() else {}
    for v in vids:
        vq = [q for q in qs if q["video"] == v and q["qid"] not in ans]
        if not vq:
            continue
        fr = frames(v, {window(q) for q in vq})
        for q in vq:
            ims = fr[window(q)]
            p = m._template(m.processor, m.config, prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
            out = m._generate(m.model, m.processor, p, image=ims, max_tokens=16, temperature=0.0, verbose=False)
            ans[q["qid"]] = {"answer": str(getattr(out, "text", out)).split("</think>")[-1].strip()}
        OUT.write_text(json.dumps(ans, indent=1))
        print(v, len(vq), "answered", flush=True)
    look = {q["qid"]: score_one(q, ans[q["qid"]], None) for q in qs}
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    dc = np.array([bal(qs, look, p) - 0.5 for p in picks])
    dr = np.array([bal(qs, look, p) - bal(qs, read, p) for p in picks])
    b_l, b_r = bal(qs, look, vids), bal(qs, read, vids)
    (cl, ch), (rl, rh) = np.percentile(dc, [2.5, 97.5]), np.percentile(dr, [2.5, 97.5])
    yes = np.mean([str(ans[q["qid"]]["answer"]).lower().startswith("yes") for q in qs])
    tags = sorted({q["tag"] for q in qs})
    L = ["# E107 — the annotated errors, looked at directly: 4B VLM on 6 frames of the question's window", "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos (gold yes = the video's annotated error, no = another video's error of the same "
         f"category, same window). Objective. The VLM answered yes to {yes:.0%}.", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| 4B VLM, 6 frames of the window (E107) | {b_l:.1%} |",
         f"| 9B reader on `e100c_fine` (memory) | {b_r:.1%} |", "", "| Tag | n | VLM accuracy |", "|---|---|---|"]
    L += [f"| {t} | {sum(q['tag'] == t for q in qs)} | {np.mean([look[q['qid']] for q in qs if q['tag'] == t]):.1%} |" for t in tags]
    L += ["", f"VLM − chance: {(b_l - 0.5) * 100:+.1f} ({cl * 100:+.1f} … {ch * 100:+.1f}); VLM − reader: {(b_l - b_r) * 100:+.1f} "
          f"({rl * 100:+.1f} … {rh * 100:+.1f}); 95 % intervals, videos resampled.", "",
          f"Rule (EXPERIMENTS.md E107, fixed before): the errors are visible to the local VLM if its balanced accuracy − 50 % is ≥ +5 points "
          f"with the interval excluding 0: {'met' if b_l - 0.5 >= 0.05 and cl > 0 else 'not met'}."]
    Path("results/understanding/e107_error_look.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
