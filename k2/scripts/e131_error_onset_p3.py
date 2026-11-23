"""E131: E129 under E121's wording (k2/EXPERIMENTS.md E131). A copy of scripts/e129_error_onset.py: the onsets are E129's
(data/runs/e129_error_onset.json, reused, no new onset looks); the error look's prompt is E121's (E107_PROMPT=3), and
the comparison is E121 (the same wording over the log's segment, data/runs/e107_error_look_log_p3.json). No API; Mac.

E129's description, for reference:

E108 looks at 6 frames over the first segment (s, e) of the asked step in the live fine log. Here s is first moved back
by E125's look (wording 1: 3 s windows back to s − 12, the earliest start of the unbroken run of yes answers ending at s),
then the error look is E108's (same prompt, 6 frames evenly spaced over the new window, 448 px). Only the window's start
changes; where the log lacks the step, the 9B reader's answer on `e100c_fine` (as E108). Balanced accuracy; paired
video bootstrap (10,000, seed 0) against E108 (primary) and the reader.
Here: `--stub` uses E121's answers and no moves (must give E131 − E121 = +0.0; no model). `--dry`: windows only.
Writes data/runs/e131_error_onset_p3.json and results/understanding/e131_error_onset_p3.md.
Usage: uv run python scripts/e131_error_onset_p3.py [--dry | --stub]   (after E129)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["E107_ARM"] = "log"
os.environ["E107_PROMPT"] = "3"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e107_error_look as el  # noqa: E402
from k2_bench.understanding import questions, score_one  # noqa: E402

RUNS = Path("data/runs")
OUT = RUNS / "e131_error_onset_p3.json"
SRC = RUNS / "e129_error_onset.json"
BACK = (3, 6, 9, 12)
ASK = ("These 3 frames, in time order, are from an egocentric cooking video. "
       "Do these frames show the person doing this step: \"{step}\"? Answer yes or no.")  # E125's wording


def main(dry, stub):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    lw = el.log_windows()
    keys = sorted({(q["video"], el.step_of(q)) for q in qs if el.window(q, lw)})
    print(len(qs), "error questions;", len(keys), "(video, step) windows;", sum(sum(lw[k][0] - b >= 0 for b in BACK) for k in keys), "onset looks at most", flush=True)
    if dry:
        print(keys[0], lw[keys[0]])
        return
    e8 = json.loads((RUNS / "e107_error_look_log_p3.json").read_text())
    if stub:
        st = {"onset": {f"{v}|{s}": lw[v, s][0] for v, s in keys}, "answers": e8}
    else:
        st = json.loads(OUT.read_text()) if OUT.exists() else {"onset": json.loads(SRC.read_text())["onset"], "answers": {}}
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        el.K = 3
        for v in vids:
            todo = [k for k in keys if k[0] == v and f"{v}|{k[1]}" not in st["onset"]]
            if todo:
                wins = {k: [(lw[k][0] - b, lw[k][0] - b + 3) for b in BACK if lw[k][0] - b >= 0] for k in todo}
                fr = el.frames(v, {w for ws in wins.values() for w in ws})
                for k in todo:
                    t, said = lw[k][0], []
                    for w in wins[k]:
                        p = m._template(m.processor, m.config, ASK.format(step=k[1]), num_images=3, enable_thinking=False)
                        out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                        said.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
                        if not said[-1].lower().startswith("yes"):
                            break
                        t = w[0]
                    st["onset"][f"{v}|{k[1]}"] = t
                    st.setdefault("said", {})[f"{v}|{k[1]}"] = said
            OUT.write_text(json.dumps(st, indent=1))
        el.K = 6
        for v in vids:
            vq = [q for q in qs if q["video"] == v and q["qid"] not in st["answers"]]
            if not vq:
                continue
            win = {q["qid"]: (st["onset"][f"{v}|{el.step_of(q)}"], el.window(q, lw)[1]) if el.window(q, lw) else None for q in vq}
            fr = el.frames(v, set(win.values()) - {None})
            for q in vq:
                if win[q["qid"]] is None:
                    st["answers"][q["qid"]] = {"answer": None, "fallback": True}
                    continue
                ims = fr[win[q["qid"]]]
                p = m._template(m.processor, m.config, el.prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=ims, max_tokens=16, temperature=0.0, verbose=False)
                raw = str(getattr(out, "text", out)).split("</think>")[-1].strip()
                st["answers"][q["qid"]] = {"answer": raw, "raw": raw, "window": win[q["qid"]]}
            OUT.write_text(json.dumps(st, indent=1))
            print(v, len(vq), "answered", flush=True)
    ans = st["answers"]
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    look = {q["qid"]: read[q["qid"]] if ans[q["qid"]].get("fallback") else score_one(q, ans[q["qid"]], None) for q in qs}
    e108 = {q["qid"]: read[q["qid"]] if e8[q["qid"]].get("fallback") else score_one(q, e8[q["qid"]], None) for q in qs}
    moved = [lw[k][0] - st["onset"][f"{k[0]}|{k[1]}"] for k in keys]
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    b = {n: el.bal(qs, x, vids) for n, x in (("look", look), ("e108", e108), ("read", read))}
    d8 = np.percentile([el.bal(qs, look, p) - el.bal(qs, e108, p) for p in picks], [2.5, 97.5])
    dr = np.percentile([el.bal(qs, look, p) - el.bal(qs, read, p) for p in picks], [2.5, 97.5])
    L = ["# E131 — E129 under E121's wording: the live error look over the moved window" + (" (STUB: E108's answers)" if stub else ""), "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos; {len(keys)} (video, step) windows, {sum(x > 0 for x in moved)} moved back "
         f"(median {np.median(moved):.0f} s). Objective.", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| 4B look, moved window (E131) | {b['look']:.1%} |",
         f"| 4B look, log's segment (E121) | {b['e108']:.1%} |", f"| 9B reader on `e100c_fine` | {b['read']:.1%} |", "",
         f"E131 − E121: {(b['look'] - b['e108']) * 100:+.1f} ({d8[0] * 100:+.1f} … {d8[1] * 100:+.1f}); E131 − reader: "
         f"{(b['look'] - b['read']) * 100:+.1f} ({dr[0] * 100:+.1f} … {dr[1] * 100:+.1f}); 95 % intervals, videos resampled.", "",
         f"Rule (EXPERIMENTS.md E131, fixed before): the moved window helps under a second wording if E131 − E121 is ≥ +4 points with the interval "
         f"excluding 0: {'met' if b['look'] - b['e108'] >= 0.04 and d8[0] > 0 else 'not met'}."]
    Path(f"results/understanding/e131_error_onset_p3{'_stub' if stub else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
