"""E171: *when*: where E170's look rejects the log's first segment, date the step by retrieve-then-look (k2/EXPERIMENTS.md
E171). No API; Mac (MLX).

E170 checked the asked step's first segment in the live fine log with a 4B look; it said no on most of the first
segments that start > 10 s early, but the step's later segments were rarely within 10 s. Here, for each logged *when*
question whose first-segment check (E170's stored reply, same wording) said no: the step is dated as E154 dates the steps
the log lacks: the step text's 5 best-matching 3 s windows by Qwen3-VL-Embedding (starts ≥ 15 s apart), the 4B asks the
same question on each, and the answer is the earliest yes window's start; none says yes: E125's answer. Other questions
keep E125's answers (onset look from the first segment; the reader where the log lacks the step). Within 10 s over all 111;
paired video bootstrap (10,000, seed 0) against E125 (same wording). `--stub`: no yes anywhere (must reproduce E125).
Writes data/runs/e171_when_reject_retrieve{_pN}.json and results/understanding/e171_when_reject_retrieve{_pN}.md.
Usage: [E125_PROMPT=2|3] uv run python scripts/e171_when_reject_retrieve.py [--dry | --stub]
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ["E133_PROMPT"] = os.environ.get("E125_PROMPT", "1")  # E154's ASK = E125's question, same wording
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e125_onset_look as ol  # noqa: E402
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS = Path("data/runs")
SUF = "" if ol.PW == "1" else f"_p{ol.PW}"
EXP = {"1": "E171", "2": "E171b"}.get(ol.PW, "E171c")
OUT = RUNS / f"e171_when_reject_retrieve{SUF}.json"


def yes(x):
    return x.lower().startswith("yes")


def main(dry, stub):
    assert r54.ASK.format(step="X") == ol.ask("X"), "E154's and E125's questions differ"
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    old = json.loads(ol.E125.read_text())
    chk = json.loads((RUNS / f"e170_when_verify{SUF}.json").read_text())
    step = {q["qid"]: re.search(r'"(.+)"', q["question"])[1] for q in qs}
    rej = [q for q in qs if q["qid"] in chk and not yes(chk[q["qid"]]["checks"][0])]
    wins = r54.retrieved(rej, step)
    print(len(qs), "when;", len(chk), "logged;", len(rej), "first segment rejected;", 5 * len(rej), "looks", flush=True)
    if dry:
        return
    said = {} if stub else (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            vq = [q for q in rej if q["video"] == v and q["qid"] not in said]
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
    ok = {"new": {}, "e125": {}}
    used = 0
    for q in qs:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        te = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        if q["qid"] in old:
            o = old[q["qid"]]
            segs = [s for s in logs[q["video"]] if s["text"] == step[q["qid"]]]
            te = o["windows"][0][1] if o["windows"] else int(segs[0]["t_start"])
            for w, s in zip(o["windows"], o["said"]):
                if not yes(s):
                    break
                te = w[0]
        tn = te
        y = [w[0] for w, s in zip(wins.get(q["qid"], []), said.get(q["qid"], [])) if yes(s)]
        if y:
            tn, used = min(y), used + 1
        ok["new"][q["qid"]] = float(tn is not None and abs(tn - q["t"]) <= 10)
        ok["e125"][q["qid"]] = float(te is not None and abs(te - q["t"]) <= 10)
    per = {v: [ok["new"][q["qid"]] - ok["e125"][q["qid"]] for q in qs if q["video"] == v] for v in DEV}
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    lo, hi = np.percentile([np.mean([x for v in p for x in per[v]]) for p in picks], [2.5, 97.5])
    N, E = np.mean(list(ok["new"].values())), np.mean(list(ok["e125"].values()))
    L = [f"# {EXP} — *when*: where a look rejects the log's first segment, the step dated by retrieve-then-look" + (" (STUB: no yes)" if stub else ""), "",
         f"{len(qs)} *when* questions, {len(DEV)} dev videos; {len(rej)} first segments rejected by E170's check; {used} dated by a retrieved "
         "yes window (the rest: E125). Objective.", "",
         "| Answer | within 10 s |", "|---|---|", f"| rejected → retrieve-then-look ({EXP}) | {N:.1%} |",
         f"| first segment + onset look (E125{'' if ol.PW == '1' else ', wording ' + ol.PW}) | {E:.1%} |", "",
         f"{EXP} − E125: {(N - E) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E171' else '; E171’s'}): retrieval after a rejected segment helps *when* if "
         f"{EXP} − E125 is ≥ +4 points with the interval excluding 0: {'met' if N - E >= 0.04 and lo > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e171_when_reject_retrieve{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
