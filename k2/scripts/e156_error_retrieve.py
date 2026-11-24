"""E156: the error look where the live log lacks the step, on a window retrieved for the step text (k2/EXPERIMENTS.md
E156). No API; Mac (MLX).

E108 looks at the asked step's first segment in the live fine log; where the log lacks the step it falls back to the 9B
reader on `e100c_fine`. Here, for those questions only, the window is retrieved as in E154: per second, cosine of the
cached Qwen3-VL-Embedding frame feature with the step text's embedding (E104's), averaged over each 12 s window
[t, t + 12); the best window. The 4B then answers E108's question on 6 frames evenly spaced over it (wording 1, 448 px).
The other questions keep E108's answers. Balanced accuracy; paired video bootstrap (10,000, seed 0) against E108.
`--stub`: the reader's answers (must give +0.0). `--dry`: counts only.
Writes data/runs/e156_error_retrieve.json and results/understanding/e156_error_retrieve.md.
E156b / E156c: E107_PROMPT=2 / 3 (outputs …_p2 / …_p3), counted only if E156 meets its rule.
Usage: [E107_PROMPT=2|3] uv run python scripts/e156_error_retrieve.py [--dry | --stub]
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
SUF = f"_p{el.PW}" if el.P2 else ""  # E156b / E156c: E107_PROMPT=2 / 3 (E119's / E121's wordings)
EXP = {"": "E156", "_p2": "E156b"}.get(SUF, "E156c")
OUT = RUNS / f"e156_error_retrieve{SUF}.json"
W = 12


def best_window(v, step, tx):
    f = np.load(f"data/emb1/qwen3vl_emb2b/{v}.npz")
    e = f["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    c = e @ tx[step]
    sc = [c[i:i + W].mean() for i in range(max(1, len(c) - W + 1))]
    t0 = int(round(f["t"][int(np.argmax(sc))]))
    return t0, t0 + W


def main(dry, stub):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    lw = el.log_windows()
    z = np.load("data/e104_text.npz")
    tx = {str(t): e for t, e in zip(z["texts"], z["e"])}
    fb = [q for q in qs if not el.window(q, lw)]
    have = [q for q in fb if el.step_of(q) in tx]
    print(len(qs), "error questions;", len(fb), "where the log lacks the step;", len(have), "with a step text embedding", flush=True)
    win = {q["qid"]: best_window(q["video"], el.step_of(q), tx) for q in have}
    if dry:
        print(have[0]["qid"], win[have[0]["qid"]], el.prompt(have[0], 6))
        return
    e8 = json.loads((RUNS / "e107_error_look_log.json").read_text())
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    ans = {} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in vids:
            vq = [q for q in have if q["video"] == v and q["qid"] not in ans]
            if not vq:
                continue
            fr = el.frames(v, {win[q["qid"]] for q in vq})
            for q in vq:
                ims = fr[win[q["qid"]]]
                p = m._template(m.processor, m.config, el.prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=ims, max_tokens=16, temperature=0.0, verbose=False)
                raw = str(getattr(out, "text", out)).split("</think>")[-1].strip()
                ans[q["qid"]] = {"answer": raw, "raw": raw, "window": win[q["qid"]]}
            OUT.write_text(json.dumps(ans, indent=1))
            print(v, len(vq), "answered", flush=True)
    e108 = {q["qid"]: read[q["qid"]] if e8[q["qid"]].get("fallback") else score_one(q, e8[q["qid"]], None) for q in qs}
    look = {q["qid"]: score_one(q, ans[q["qid"]], None) if q["qid"] in ans else e108[q["qid"]] for q in qs}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    b = {n: el.bal(qs, x, vids) for n, x in (("look", look), ("e108", e108), ("read", read))}
    d8 = np.percentile([el.bal(qs, look, p) - el.bal(qs, e108, p) for p in picks], [2.5, 97.5])
    L = [f"# {EXP} — the error look where the live log lacks the step, on a window retrieved for the step text" + (" (STUB: the reader's answers)" if stub else ""), "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos; {len(fb)} where the log lacks the step, {len(have)} looked at over the best "
         f"{W} s window by Qwen3-VL-Embedding (the rest: E108's answers). Objective.", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| E108 + retrieved-window looks ({EXP}) | {b['look']:.1%} |",
         f"| E108 (reader where the log lacks the step) | {b['e108']:.1%} |", f"| 9B reader on `e100c_fine` | {b['read']:.1%} |", "",
         f"{EXP} − E108: {(b['look'] - b['e108']) * 100:+.1f} ({d8[0] * 100:+.1f} … {d8[1] * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before; E156's): retrieved windows help the error look if {EXP} − E108 is ≥ +4 points with the interval "
         f"excluding 0: {'met' if b['look'] - b['e108'] >= 0.04 and d8[0] > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e156_error_retrieve{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
