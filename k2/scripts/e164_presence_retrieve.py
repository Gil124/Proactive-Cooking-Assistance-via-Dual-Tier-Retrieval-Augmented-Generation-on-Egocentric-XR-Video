"""E164: *presence* for the recipe's own steps the live log lacks: retrieve-then-look (k2/EXPERIMENTS.md E164). No API.

For each *presence* question ("Did the person do this: "<step>"?") whose step is one of the video's recipe sub-steps
(the recipe's step list, as E104's: every annotated sub-step of that recipe in the dev recordings) and missing from the
live fine log (E100c's): the step text's 5 best-matching 3 s windows by Qwen3-VL-Embedding (E154's retrieval), the 4B
asks E133's question on each (wording E133_PROMPT); the answer is yes if any window says yes, else no. Other questions
keep the 9B reader's answers on `e100c_fine`. Accuracy over all 140 presence questions (score_one); paired video
bootstrap (10,000, seed 0) against the reader. `--stub`: no yes anywhere. `--dry`: counts only.
Writes data/runs/e164_presence_retrieve{_pN}.json and results/understanding/e164_presence_retrieve{_pN}.md.
Usage: [E133_PROMPT=2|3] uv run python scripts/e164_presence_retrieve.py [--dry | --stub]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402 (reads E133_PROMPT; sets E107_K=3)
from e100_fine_steps import GOLD  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import clean, questions, score_one  # noqa: E402

RUNS = Path("data/runs")
SUF = r54.SUF
EXP = {"": "E164", "_p2": "E164b"}.get(SUF, "E164c")
OUT = RUNS / f"e164_presence_retrieve{SUF}.json"


def main(dry, stub):
    logs, _ = fine_logs()
    rec = {}
    for v in DEV:
        rec.setdefault(v.split("_")[0], set()).update(clean(s["source_label"]) for s in GOLD[v])
    qs = [q for q in questions("dev") if q["type"] == "presence" and q["video"] in DEV]
    step = {q["qid"]: re.search(r'"(.+)"', q["question"])[1] for q in qs}
    look = [q for q in qs if step[q["qid"]] in rec[q["video"].split("_")[0]]
            and not any(s["text"] == step[q["qid"]] for s in logs[q["video"]])]
    wins = r54.retrieved(look, step, False)
    print(len(qs), "presence;", len(look), "recipe steps missing from the log;", 5 * len(look), "looks", flush=True)
    if dry:
        return
    said = {} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            vq = [q for q in look if q["video"] == v and q["qid"] not in said]
            if not vq:
                continue
            fr = frames(v, {w for q in vq for w in wins[q["qid"]]})
            for q in vq:
                got = []
                for w in wins[q["qid"]]:
                    p = m._template(m.processor, m.config, r54.ASK.format(step=step[q["qid"]]), num_images=3, enable_thinking=False)
                    out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                    got.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
                said[q["qid"]] = got
            OUT.write_text(json.dumps(said, indent=1))
            print(v, len(vq), "questions looked at", flush=True)
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok_r = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]) or {}, None) or 0 for q in qs}
    ok_n = dict(ok_r)
    for q in look:
        c = "yes" if any(s.lower().startswith("yes") for s in said.get(q["qid"], [])) else "no"
        ok_n[q["qid"]] = score_one(q, {"answer": c, "choice": c}, None) or 0
    per = {v: [ok_n[q["qid"]] - ok_r[q["qid"]] for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    lo, hi = np.percentile([np.mean([x for v in p for x in per[v]]) for p in picks], [2.5, 97.5])
    N, R = np.mean(list(ok_n.values())), np.mean(list(ok_r.values()))
    gy = [q for q in look if q["gold"] == "yes"]
    L = [f"# {EXP} — *presence* for the recipe's own steps the live log lacks: retrieve-then-look" + (" (STUB: no yes)" if stub else ""), "",
         f"{len(qs)} *presence* questions, {len(DEV)} dev videos; {len(look)} recipe steps missing from the log ({len(gy)} gold yes) answered "
         "by the looks (yes if any of 5 retrieved windows says yes); the rest: the reader. Objective.", "",
         "| Answers | presence accuracy (all 140) | on the looked-at questions |", "|---|---|---|",
         f"| retrieve-then-look ({EXP}) | {N:.1%} | {sum(ok_n[q['qid']] for q in look):.0f} / {len(look)} |",
         f"| 9B reader on `e100c_fine` | {R:.1%} | {sum(ok_r[q['qid']] for q in look):.0f} / {len(look)} |", "",
         f"{EXP} − reader: {(N - R) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E164' else '; E164’s'}): the looks help *presence* if {EXP} − reader is ≥ +4 "
         f"points with the interval excluding 0: {'met' if N - R >= 0.04 and lo > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e164_presence_retrieve{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
