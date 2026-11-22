"""E104: a zero-shot fine step log, no recordings of the recipe (k2/EXPERIMENTS.md E104). No API.

embed (GPU, MPS): Qwen3-VL-Embedding-2B (sentence-transformers, as E44c; default prompt) embeds each recipe's sub-step
texts (the recipe's step list: every distinct annotated sub-step of that recipe) and one `other` text, OTHER below.
Writes data/e104_text.npz.
eval (CPU): per second, cosine of the cached frame features (data/emb1/qwen3vl_emb2b, E44c) with each text of the
video's recipe + OTHER; P = softmax(100 · cosine); decoded as E100c (trailing 9 s average, runs ≥ 5 s, merge gaps ≤ 5 s).
Then as E100 stage A on the live memory: *when* by rule (first segment of the asked step, else the reader's answer on
`e93_live`, never-unknown read) vs the reader, within 10 s; paired video bootstrap (10,000, seed 0). Reported: the same
for E100c's trained log, per-second accuracy, and the *now* exact sub-step share (objective, as E102's companion).
Writes results/understanding/e104_zeroshot.md.
Usage: uv run python scripts/e104_zeroshot.py embed | eval
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                  E100_SRC="e93_live", E100_OUT="e100c_fine")
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e100_fine_steps import DEV, GOLD, decode, fine_logs  # noqa: E402
from e102_now_rule import rule as now_rule  # noqa: E402
from k2_bench.understanding import clean, parse_mmss, questions  # noqa: E402

OTHER = "A person in a kitchen, not doing any cooking step."
TEXT = Path("data/e104_text.npz")
RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"


def steps():
    out = {}
    for v in DEV:
        out.setdefault(v.split("_")[0], set()).update(clean(s["source_label"]) for s in GOLD[v])
    return {r: sorted(s) for r, s in out.items()}


def embed():
    from e44c_qwen3vl_embed import load
    model = load()
    S = steps()
    texts = sorted({t for r in S.values() for t in r}) + [OTHER]
    e = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    np.savez(TEXT, texts=np.array(texts), e=e.astype(np.float32))
    print(len(texts), "texts embedded", e.shape)


def zs_logs():
    z = np.load(TEXT)
    tx = {str(t): e for t, e in zip(z["texts"], z["e"])}
    S, logs, acc = steps(), {}, []
    for v in DEV:
        f = np.load(f"data/emb1/qwen3vl_emb2b/{v}.npz")
        t, e = f["t"], f["e"].astype(np.float32)
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
        cls = S[v.split("_")[0]] + ["other"]
        T = np.stack([tx[c] for c in cls[:-1]] + [tx[OTHER]])
        c = 100 * e @ T.T
        P = np.exp(c - c.max(1, keepdims=True))
        P /= P.sum(1, keepdims=True)
        y = np.array([next((clean(s["source_label"]) for s in GOLD[v] if s["t_start"] <= ti < s["t_end"]), "other") for ti in t])
        acc.append((np.mean(np.array(cls)[P.argmax(1)][y != "other"] == y[y != "other"]), int((y != "other").sum())))
        logs[v] = decode(t, P, cls)
    return logs, acc


def scores(logs):
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    vids = sorted({q["video"] for q in qs})
    ok_r, ok_u, used = [], [], 0
    for q in qs:
        step = re.search(r'"(.+)"', q["question"])[1]
        segs = [s for s in logs[q["video"]] if s["text"] == step]
        a = json.load(open(RUNS / "e93_live" / M / f"{q['video']}.understanding.Lqwen359bmlx4bitsw.json"))["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        tu = segs[0]["t_start"] if segs else tr
        used += bool(segs)
        ok_r.append(tr is not None and abs(tr - q["t"]) <= 10)
        ok_u.append(tu is not None and abs(tu - q["t"]) <= 10)
    vi = np.array([vids.index(q["video"]) for q in qs])
    R, U = np.array(ok_r, float), np.array(ok_u, float)
    per = np.array([[U[vi == j].sum(), R[vi == j].sum(), (vi == j).sum()] for j in range(len(vids))])
    idx = np.random.default_rng(0).integers(0, len(vids), (10000, len(vids)))
    d = per[idx, 0].sum(1) / per[idx, 2].sum(1) - per[idx, 1].sum(1) / per[idx, 2].sum(1)
    lo, hi = np.percentile(d, [2.5, 97.5])
    nq = [q for q in questions("dev") if q["type"] == "now" and q["video"] in DEV]
    ex = np.mean([(a := now_rule(logs[q["video"]], q["t"])) is not None and clean(a) == clean(q["gold"]) for q in nq])
    return {"n": len(qs), "used": used, "reader": R.mean(), "rule": U.mean(), "d": U.mean() - R.mean(), "lo": lo, "hi": hi, "now_exact": ex}


def evaluate():
    zl, za = zs_logs()
    tl, ta = fine_logs()
    w = lambda a: sum(x * n for x, n in a) / sum(n for _, n in a)
    z, t = scores(zl), scores(tl)
    L = ["# E104 — zero-shot fine step log (Qwen3-VL-Embedding text ↔ frame), no recordings of the recipe", "",
         f"{z['n']} *when* questions, 14 dev videos, the live memory's reader (`e93_live`, never unknown) as fallback and baseline. Objective.", "",
         "| Step log | per-second accuracy (sub-step seconds) | log has the asked step | *when* by rule within 10 s | rule − reader (95 % interval) | *now* exact sub-step |",
         "|---|---|---|---|---|---|",
         f"| zero-shot (E104) | {w(za):.1%} | {z['used']} / {z['n']} | {z['rule']:.1%} | {z['d'] * 100:+.1f} ({z['lo'] * 100:+.1f} … {z['hi'] * 100:+.1f}) | {z['now_exact']:.1%} |",
         f"| trained, three heads (E100c) | {w(ta):.1%} | {t['used']} / {t['n']} | {t['rule']:.1%} | {t['d'] * 100:+.1f} ({t['lo'] * 100:+.1f} … {t['hi'] * 100:+.1f}) | {t['now_exact']:.1%} |",
         f"| reader only | – | – | {z['reader']:.1%} | – | – |", "",
         f"Rule (EXPERIMENTS.md E104, fixed before): a zero-shot log dates steps if its rule − reader ≥ +4 points with the interval "
         f"excluding 0: {'met' if z['d'] >= 0.04 and z['lo'] > 0 else 'not met'}."]
    Path("results/understanding/e104_zeroshot.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"embed": embed, "eval": evaluate}[sys.argv[1]]()
