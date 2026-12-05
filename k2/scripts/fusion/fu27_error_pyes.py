"""FU27: unprompted error alerts, a look at each finished step scored by first-token P(yes) with a threshold held out by
video (k2/EXPERIMENTS.md FU27). After FU16 (which rescued the omission look this way) and E118 (text replies: chance).

E118's items (every live fine-log segment ≥ 5 s, 14 CaptainCook4D dev videos; gold yes = an annotated visual error of
that step overlapping it) and 6 frames; question: E118's own (wording 1) or two rewordings (FU27_PROMPT=2|3).
`look` (GPU, queued by the K2 session): data/runs/fu27_error_pyes{_pN}.json. `dry`: counts and prompts. `score` (CPU).
Usage: [FU27_PROMPT=2|3] uv run [--with scipy] python scripts/fusion/fu27_error_pyes.py look | dry | score (score needs scipy)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
from e118_detect import items  # noqa: E402
from e118_detect import prompt as prompt1  # noqa: E402
from e172_error_pyes import NO, YES, auroc, bal_of, ids, threshold  # noqa: E402

PW = os.environ.get("FU27_PROMPT", "1")
RUNS = Path("data/runs")
KINDS = "for example a wrong amount, a wrong technique, a wrong or missed preparation, the wrong heat or timing"


def prompt(step, pw=PW):
    if pw == "2":
        return (f"Six frames, oldest first, from a first-person cooking video while the cook does \"{step}\". Is anything "
                f"done wrong in this step ({KINDS})? Reply with yes or no only.")
    if pw == "3":
        return (f"A cooking video filmed from the cook's eyes: 6 of its frames are attached, in order, taken during \"{step}\". "
                f"Has the cook made an error here ({KINDS})? Answer only yes or no.")
    return prompt1(step)


def perm_p(it, P, n=2000, seed=0):
    """AUROC's p-value against chance: the error labels shuffled within each video (keeps each video's error rate)."""
    from scipy.stats import rankdata
    x = np.array([P[q["qid"]] for q in it])
    y = np.array([q["gold"] == "yes" for q in it])
    r = rankdata(x)
    npos = y.sum()

    def auc(yy):
        return (r[yy].sum() - npos * (npos + 1) / 2) / (npos * (len(yy) - npos))

    groups = [np.flatnonzero([q["video"] == v for q in it]) for v in sorted({q["video"] for q in it})]
    rng, obs, hits = np.random.default_rng(seed), auc(y), 0
    for _ in range(n):
        yy = y.copy()
        for g in groups:
            yy[g] = rng.permutation(y[g])
        hits += auc(yy) >= obs - 1e-12
    return (hits + 1) / (n + 1)


def out(pw=PW):
    return RUNS / f"fu27_error_pyes{'' if pw == '1' else '_p' + pw}.json"


def look():
    from e107_error_look import frames
    from e172_error_pyes import p_yes
    from k2_bench.models import load_model
    it = items()
    m = load_model("qwen35_4b_mlx4", "mps")
    tok = getattr(m.processor, "tokenizer", m.processor)
    yi, ni = ids(tok, YES), ids(tok, NO)
    got = json.loads(out().read_text()) if out().exists() else {}
    for v in sorted({x["video"] for x in it}):
        vi = [x for x in it if x["video"] == v and x["id"] not in got]
        if not vi:
            continue
        fr = frames(v, {x["w"] for x in vi})
        for x in vi:
            ims = fr[x["w"]]
            pr = m._template(m.processor, m.config, prompt(x["step"]), num_images=len(ims), enable_thinking=False)
            got[x["id"]] = p_yes(m, pr, ims, yi, ni)[0]
        out().write_text(json.dumps(got, indent=1))
        print(v, len(vi), "segments", flush=True)
    print("== done", flush=True)


def main_score():
    it = [{**x, "qid": x["id"]} for x in items()]
    vids = sorted({x["video"] for x in it})
    L = ["# FU27: unprompted error alerts by first-token P(yes), threshold held out by video (CaptainCook4D dev; objective)", "",
         f"{len(it)} finished steps of the live fine log, {sum(x['gold'] == 'yes' for x in it)} with an annotated visual error "
         "(E118's items). E118 (text replies, wording 1): balanced 48.5 %.", "",
         "| Wording | AUROC | permutation p | balanced (held out) | − 50 (95 % interval, videos resampled) | said yes | precision | rule |",
         "|---|---|---|---|---|---|---|---|"]
    met = 0
    for pw in ("1", "2", "3"):
        P = json.loads(out(pw).read_text())
        th = {v: threshold([x for x in it if x["video"] != v], P) for v in vids}
        said = {x["qid"]: "yes" if P[x["qid"]] >= th[x["video"]] else "no" for x in it}
        b = bal_of(it, said)
        picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
        d = [bal_of([x for v in p for x in it if x["video"] == v], said) - 0.5 for p in picks]
        lo, hi = np.percentile(d, [2.5, 97.5])
        py = sum(s == "yes" for s in said.values())
        tp = sum(said[x["qid"]] == "yes" and x["gold"] == "yes" for x in it)
        pp = perm_p(it, P)
        ok = b - 0.5 >= 0.05 and pp < 0.05
        met += ok
        L.append(f"| {pw} | {auroc(it, P):.3f} | {pp:.4f} | {b:.1%} | {(b - 0.5) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}) | {py} | "
                 f"{tp / max(py, 1):.1%} | {'met' if ok else 'not met'} |")
    L += ["", f"Rule (EXPERIMENTS.md FU27, fixed before): per wording, held-out balanced − 50 ≥ +5 points and AUROC above "
          f"chance (permutation p < 0.05, labels shuffled within video); met in ≥ 2 of 3 wordings: "
          f"{'met' if met >= 2 else 'not met'} ({met} of 3). The video-resampled interval is reported only: a stub of random "
          "scores passed it (it cannot see that a fixed score is a fluke)."]
    Path("results/fusion/fu27_error_pyes.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "dry":
        it = items()
        print(len(it), "items,", sum(x["gold"] == "yes" for x in it), "with an error")
        for pw in "123":
            print(pw, prompt(it[0]["step"], pw))
    else:
        {"look": look, "score": main_score}[sys.argv[1]]()
