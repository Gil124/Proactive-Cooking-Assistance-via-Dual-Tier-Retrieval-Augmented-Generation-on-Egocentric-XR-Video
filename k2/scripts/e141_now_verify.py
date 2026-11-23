"""E141: *now* by rule, checked by a 4B look (k2/EXPERIMENTS.md E141). No API; Mac (MLX); no new judgements.

K2 v4 answers "what is the person doing at mm:ss?" with the live fine log's sub-step at t (E102's rule). Here the 4B
(observer's model, thinking off) looks at 3 frames at t − 2, t − 1, t (1 fps, 448 px) with E125's question: "Do these
frames show the person doing this step: "<the rule's sub-step>"? Answer yes or no." If no, the answer is the 9B reader's
on `e100c_fine` instead (its own judgement from that read); if yes, the rule's (E102's judgement). Questions where the
rule already fell back to the reader are unchanged. Judged by the 9B as every *now* score (model-judged; no new
judging: both answers were judged before). Paired video bootstrap (10,000, seed 0) against the rule (E102).
`--stub`: every look yes (must reproduce E102). Writes data/runs/e141_now_verify.json and
results/understanding/e141_now_verify.md.
E142: E141_PROMPT=2: E126's wording (outputs …_p2).
Usage: [E141_PROMPT=2] uv run python scripts/e141_now_verify.py [--dry | --stub]
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

os.environ["E107_K"] = "3"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e102_now_rule import rule  # noqa: E402  (sets E100c's env: the live fine log)
from e100_fine_steps import DEV, fine_logs  # noqa: E402
from e107_error_look import frames  # noqa: E402
from e94_frames import _now  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
PW = os.environ.get("E141_PROMPT", "1")  # E142: "2" (E126's wording); own files …_p2
SUF = "" if PW == "1" else f"_p{PW}"
EXP = "E141" if PW == "1" else "E142"
OUT = RUNS / f"e141_now_verify{SUF}.json"
ASK = {"1": ("These 3 frames, in time order, are from an egocentric cooking video. "
             "Do these frames show the person doing this step: \"{step}\"? Answer yes or no."),
       "2": ("Three frames from a first-person cooking video follow, oldest first. Is the person already working on "
             "\"{step}\" in them? Reply with yes or no only.")}[PW]


def main(dry, stub):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in DEV]
    e102 = json.loads((RUNS / "e102_now_rule.json").read_text())
    rd = {v: json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json")) for v in DEV}
    look = {q["qid"]: (q["video"], rule(logs[q["video"]], q["t"]), int(q["t"])) for q in qs if rule(logs[q["video"]], q["t"]) is not None}
    print(len(qs), "now questions;", len(look), "answered by the rule (looked at)", flush=True)
    if dry:
        print(next(iter(look.values())))
        return
    said = {k: "yes" for k in look} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            vq = [k for k, x in look.items() if x[0] == v and k not in said]
            if not vq:
                continue
            fr = frames(v, {(max(0, look[k][2] - 2), max(0, look[k][2] - 2) + 3) for k in vq})
            for k in vq:
                w = (max(0, look[k][2] - 2), max(0, look[k][2] - 2) + 3)
                p = m._template(m.processor, m.config, ASK.format(step=look[k][1]), num_images=len(fr[w]), enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                said[k] = str(getattr(out, "text", out)).split("</think>")[-1].strip()
            OUT.write_text(json.dumps(said, indent=1))
            print(v, len(vq), "looked at", flush=True)
    res = {"rule (E102)": {v: {"answers": e102["answers"][v], "judged": e102["judged"][v]} for v in DEV}, f"checked ({EXP})": {}}
    swapped = 0
    for v in DEV:
        A, J = dict(e102["answers"][v]), dict(e102["judged"][v])
        for q in qs:
            if q["video"] == v and q["qid"] in look and not said[q["qid"]].lower().startswith("yes"):
                A[q["qid"]] = rd[v]["answers"].get(q["qid"]) or {"answer": "unknown"}
                J[q["qid"]] = rd[v]["judged"].get(q["qid"], {})
                swapped += 1
        res[f"checked ({EXP})"][v] = {"answers": A, "judged": J}
    res["reader on e100c_fine"] = {v: {"answers": rd[v]["answers"], "judged": rd[v]["judged"]} for v in DEV}
    full = {k: summarise(qs, r)["now"] or 0.0 for k, r in res.items()}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([_now(qs, res[f"checked ({EXP})"], p, summarise) - _now(qs, res["rule (E102)"], p, summarise) for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    diff = full[f"checked ({EXP})"] - full["rule (E102)"]
    L = ["# E141 — *now* by rule, checked by a 4B look (reader's answer where the look says no)" + (" (STUB: all yes)" if stub else "")
         + ("" if PW == "1" else f" — {EXP}: wording {PW}"), "",
         f"{len(qs)} *now* questions, {len(DEV)} dev videos; {len(look)} answered by the rule and looked at; the look said no to {swapped} "
         "(the reader's answer used). Judged by the 9B (model-judged; the judgements are E102's and the read's own).", "",
         "| Answer | *now* (judged) |", "|---|---|"] + [f"| {k} | {x:.1%} |" for k, x in full.items()]
    L += ["", f"Checked − rule: {diff * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
          f"Rule (EXPERIMENTS.md {EXP}, fixed before): the check helps *now* if checked − rule is ≥ +4 points with the interval excluding 0: "
          f"{'met' if diff >= 0.04 and lo > 0 else 'not met'}."]
    Path(f"results/understanding/e141_now_verify{SUF}{'_stub' if stub else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
