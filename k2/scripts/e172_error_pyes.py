"""E172: the error look scored by the 4B's first-token P(yes), thresholded leave-one-video-out (k2/EXPERIMENTS.md E172).
No API; Mac (MLX). After Huang et al. 2026 (T211: first-token yes / no probability as a ranking signal, frozen VLM).

E108 / E119 / E121 (E107_PROMPT=1 / 2 / 3, E107_ARM=log) ask the 4B, on 6 frames of the live log's segment of the step,
whether the error happened, and read the reply's text. Here the same prompt and frames; the score is
P(yes) = Σ p(yes forms) / (Σ p(yes forms) + Σ p(no forms)) over the first generated token's distribution. For each video,
the threshold is the one maximising balanced accuracy on the other 13 videos' looked-at questions (ties: nearest 0.5);
yes (error) if P(yes) ≥ it. Questions whose log lacks the step keep the reader's answer, as E108. Balanced accuracy;
paired video bootstrap (10,000, seed 0) against the same wording's stored replies read by their first word (yes, else
no: a reply that does not start with yes / no, e.g. "Based on the provided frames…" cut at 16 tokens, counts as no, not
as unknown as in E108 / E119 / E121's own scoring). Reported, not tested: against that own scoring, AUROC of P(yes), the
fixed 0.5 threshold, and the mean yes + no mass. `--stub`: P(yes) = 1 / 0 from the first word (must give +0.0).
`--dry`: counts and the yes / no token ids.
Writes data/runs/e172_error_pyes{_pN}.json and results/understanding/e172_error_pyes{_pN}.md.
Usage: [E107_PROMPT=2|3] uv run python scripts/e172_error_pyes.py [--dry | --stub]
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
SUF = f"_p{el.PW}" if el.P2 else ""
EXP = {"": "E172", "_p2": "E172b"}.get(SUF, "E172c")
REF = {"": "E108", "_p2": "E119", "_p3": "E121"}[SUF]
OUT = RUNS / f"e172_error_pyes{SUF}.json"
YES, NO = ("yes", "Yes", " yes", " Yes", "YES"), ("no", "No", " no", " No", "NO")


def ids(tok, forms):
    return sorted({tok.encode(f, add_special_tokens=False)[0] for f in forms})


def p_yes(m, prompt, ims, yi, ni):
    import mlx.core as mx
    from mlx_vlm import stream_generate
    for r in stream_generate(m.model, m.processor, prompt, image=ims, max_tokens=1, temperature=0.0):
        if r.logprobs is None:
            continue
        p = mx.exp(r.logprobs.reshape(-1).astype(mx.float32))
        y, n = float(p[mx.array(yi)].sum().item()), float(p[mx.array(ni)].sum().item())
        return y / (y + n + 1e-12), y + n, r.text
    return 0.5, 0.0, ""


def bal_of(qs, pred):
    s = {"yes": [], "no": []}
    for q in qs:
        s[q["gold"]].append(float(pred[q["qid"]] == q["gold"]))
    return (np.mean(s["yes"]) + np.mean(s["no"])) / 2 if s["yes"] and s["no"] else 0.5


def threshold(qs, p):
    cs = sorted(set(p[q["qid"]] for q in qs))
    cand = [0.5] + [(a + b) / 2 for a, b in zip(cs, cs[1:])] + [cs[0] - 1e-9, cs[-1] + 1e-9]
    return max(cand, key=lambda t: (bal_of(qs, {q["qid"]: "yes" if p[q["qid"]] >= t else "no" for q in qs}), -abs(t - 0.5)))


def auroc(qs, p):
    pos = [p[q["qid"]] for q in qs if q["gold"] == "yes"]
    neg = [p[q["qid"]] for q in qs if q["gold"] == "no"]
    return np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg]) if pos and neg else 0.5


def main(dry, stub):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    lw = el.log_windows()
    look = [q for q in qs if el.window(q, lw)]
    stored = json.loads((RUNS / f"e107_error_look_log{SUF}.json").read_text())
    print(EXP, len(qs), "error questions;", len(look), "looked at;", len(qs) - len(look), "keep the reader", flush=True)
    if stub:
        got = {q["qid"]: {"p": float(str(stored[q["qid"]]["answer"]).strip().lower().startswith("yes")), "mass": 1.0} for q in look}
    else:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        tok = getattr(m.processor, "tokenizer", m.processor)
        yi, ni = ids(tok, YES), ids(tok, NO)
        print("yes ids", yi, "no ids", ni, flush=True)
        if dry:
            return
        got = json.loads(OUT.read_text()) if OUT.exists() else {}
        for v in vids:
            vq = [q for q in look if q["video"] == v and q["qid"] not in got]
            if not vq:
                continue
            fr = el.frames(v, {el.window(q, lw) for q in vq})
            for q in vq:
                ims = fr[el.window(q, lw)]
                pr = m._template(m.processor, m.config, el.prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
                p, mass, t = p_yes(m, pr, ims, yi, ni)
                got[q["qid"]] = {"p": p, "mass": mass, "first": t}
            OUT.write_text(json.dumps(got, indent=1))
            print(v, len(vq), "scored", flush=True)
    p = {k: x["p"] for k, x in got.items()}
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    text = {q["qid"]: score_one(q, stored[q["qid"]], None) if q in look else read[q["qid"]] for q in qs}
    first = {q["qid"]: float(("yes" if str(stored[q["qid"]]["answer"]).strip().lower().startswith("yes") else "no") == q["gold"])
             if q in look else read[q["qid"]] for q in qs}
    th = {v: threshold([q for q in look if q["video"] != v], p) for v in vids}
    new, half = dict(read), dict(read)
    for q in look:
        new[q["qid"]] = float(("yes" if p[q["qid"]] >= th[q["video"]] else "no") == q["gold"])
        half[q["qid"]] = float(("yes" if p[q["qid"]] >= 0.5 else "no") == q["gold"])
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    b = {k: el.bal(qs, x, vids) for k, x in (("new", new), ("first", first), ("text", text), ("half", half), ("read", read))}
    lo, hi = np.percentile([el.bal(qs, new, pk) - el.bal(qs, first, pk) for pk in picks], [2.5, 97.5])
    d = b["new"] - b["first"]
    L = [f"# {EXP} — the error look scored by first-token P(yes), threshold chosen leaving the video out" + (" (STUB: P from the text answers)" if stub else ""), "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos; {len(look)} looked at over the live log's segment ({REF}'s prompt and frames), "
         f"the rest: the reader. Objective. Mean yes + no mass of the first token: {np.mean([x['mass'] for x in got.values()]):.3f}; "
         f"thresholds {min(th.values()):.3f} … {max(th.values()):.3f}; AUROC of P(yes) on the looked-at questions {auroc(look, p):.3f}.", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| P(yes) ≥ leave-one-video-out threshold ({EXP}) | {b['new']:.1%} |",
         f"| P(yes) ≥ 0.5 (reported, not tested) | {b['half']:.1%} |", f"| the reply's first word, else no ({REF}'s replies) | {b['first']:.1%} |",
         f"| the reply as {REF} scored it (unanswered = wrong; reported) | {b['text']:.1%} |",
         f"| 9B reader on `e100c_fine` | {b['read']:.1%} |", "",
         f"{EXP} − first word: {d * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E172' else '; E172’s'}): P(yes) with a held-out threshold helps the error look if "
         f"{EXP} − first word is ≥ +4 points with the interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e172_error_pyes{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
