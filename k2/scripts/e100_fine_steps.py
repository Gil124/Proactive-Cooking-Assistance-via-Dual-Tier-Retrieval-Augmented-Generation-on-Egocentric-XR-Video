"""E100: a finer step log, the recipe's own sub-steps (k2/EXPERIMENTS.md E100). CPU; no reads here.

Per recipe, leave one video out among the dev recordings of that recipe: a logistic head (standardised SigLIP 2 1 fps
features, C = 0.05, balanced, as FU9) over the recipe's sub-steps + `other`. Decoding (fixed in the pre-registration):
posterior averaged over 9 s, argmax per second, runs ≥ 5 s kept, same-label runs ≤ 5 s apart merged.
build: data/runs/e100_fine (e70_trig_step's memory with this step log in place of the 7-phase one), per-second accuracy.
stageA: *when* by rule from the fine log (first segment with the asked step's text) vs the reader on e70_trig_step.
compare: stage B, e100_fine vs e70_trig_step after the reads (objective parts without presence; bootstrap).
Usage: uv run python scripts/e100_fine_steps.py build | stageA | compare
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench import segments  # noqa: E402
from k2_bench.understanding import clean, parse_mmss, questions, summarise  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
ENCS = os.environ.get("E100_ENCS", "siglip2_so400m").split(",")  # E100b: siglip2_so400m,dinov2_l14,qwen3vl_emb2b
TAG = os.environ.get("E100_TAG") or ("e100b" if len(ENCS) > 1 else "e100")
# E100c: E100_SRC=e93_live E100_OUT=e100c_fine E100_CAUSAL=1 (the live memory; trailing, not centred, average)
SRC, OUT = RUNS / os.environ.get("E100_SRC", "e70_trig_step"), RUNS / os.environ.get("E100_OUT", "e100_fine")
CAUSAL = os.environ.get("E100_CAUSAL") == "1"
DEV = sorted(json.loads((SRC / "meta.json").read_text())["videos"])
SMOOTH, MIN_RUN, GAP = 9, 5, 5
GOLD = segments.load()


def labelled(v, enc="siglip2_so400m"):
    z = np.load(f"data/emb1/{enc}/{v}.npz")
    t, e = z["t"], z["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    y = []
    for ti in t:
        g = [clean(s["source_label"]) for s in GOLD[v] if s["t_start"] <= ti < s["t_end"]]
        y.append(g[0] if g else "other")
    return t, e, np.array(y)


def decode(t, P, classes):
    if CAUSAL:  # E100c: mean of this second and the SMOOTH − 1 before it (no future frames)
        c = np.cumsum(np.vstack([np.zeros((1, P.shape[1])), P]), 0)
        lo = np.maximum(np.arange(len(P)) + 1 - SMOOTH, 0)
        Q = (c[1:] - c[lo]) / (np.arange(len(P)) + 1 - lo)[:, None]
    else:
        k = np.ones(SMOOTH) / SMOOTH
        Q = np.stack([np.convolve(P[:, j], k, mode="same") for j in range(P.shape[1])], 1)
    lab = [classes[j] for j in Q.argmax(1)]
    runs, s = [], 0
    for i in range(1, len(lab) + 1):
        if i == len(lab) or lab[i] != lab[s]:
            runs.append([lab[s], t[s], t[i - 1] + 1.0, i - s])
            s = i
    runs = [r for r in runs if r[0] != "other" and r[3] >= MIN_RUN]
    segs = []
    for r in runs:
        if segs and segs[-1]["text"] == r[0] and r[1] - segs[-1]["t_end"] <= GAP:
            segs[-1]["t_end"], segs[-1]["n"] = r[2], segs[-1]["n"] + r[3]
        else:
            segs.append({"t_start": float(r[1]), "t_end": float(r[2]), "text": r[0], "n": int(r[3])})
    return segs


def fine_logs():
    D = {(v, e): labelled(v, e) for v in DEV for e in ENCS}
    logs, acc = {}, []
    for v in DEV:
        tr = [u for u in DEV if u != v and u.split("_")[0] == v.split("_")[0]]
        t0, _, yt = D[v, ENCS[0]]
        logp, cls = [], None
        for e in ENCS:
            X = np.concatenate([D[u, e][1] for u in tr])
            y = np.concatenate([D[u, e][2] for u in tr])
            sc = StandardScaler().fit(X)
            clf = LogisticRegression(max_iter=500, C=0.05, class_weight="balanced").fit(sc.transform(X), y)
            assert cls is None or list(clf.classes_) == cls
            cls = list(clf.classes_)
            te, Xe, _ = D[v, e]
            k = np.abs(te[None, :] - t0[:, None]).argmin(1)  # E100b: on the first encoder's grid (as E54)
            assert np.abs(te[k] - t0).max() <= 0.6, (e, v)
            logp.append(np.log(np.clip(clf.predict_proba(sc.transform(Xe))[k], 1e-6, 1)))
        P = np.exp(np.mean(logp, 0))
        P /= P.sum(1, keepdims=True)
        acc.append((np.mean(np.array(cls)[P.argmax(1)][yt != "other"] == yt[yt != "other"]), int((yt != "other").sum())))
        logs[v] = decode(t0, P, cls)
    return logs, acc


def build():
    logs, acc = fine_logs()
    (OUT / M).mkdir(parents=True, exist_ok=True)
    for v in DEV:
        for f in (f"{v}.jsonl", f"{v}.aligned.jsonl"):
            if (SRC / M / f).exists():
                shutil.copy(SRC / M / f, OUT / M / f)
        mem = json.loads((SRC / M / f"{v}.memory.json").read_text())
        mem["tracks"]["step"] = logs[v]
        (OUT / M / f"{v}.memory.json").write_text(json.dumps(mem, indent=1))
    meta = json.loads((SRC / "meta.json").read_text())
    (OUT / "meta.json").write_text(json.dumps({**meta, "run_id": OUT.name, "e100": f"{SRC.name} notes + fine (sub-step) step log ({', '.join(ENCS)}{', causal' if CAUSAL else ''})"}, indent=1))
    w = sum(a * n for a, n in acc) / sum(n for _, n in acc)
    print(f"fine head, per-second argmax right on sub-step seconds: {w:.1%}; segments per video: "
          + ", ".join(f"{v} {len(logs[v])}" for v in DEV))
    return logs


def stage_a():
    logs = build() if TAG == "e100" else fine_logs()[0]
    qs = [q for q in questions("dev") if q["type"] == "when"]
    vids = sorted({q["video"] for q in qs})
    ok_r, ok_u, used = [], [], 0
    for q in qs:
        step = re.search(r'"(.+)"', q["question"])[1]
        segs = [s for s in logs[q["video"]] if s["text"] == step]
        a = json.load(open(SRC / M / f"{q['video']}.understanding.Lqwen359bmlx4bitsw.json"))["answers"].get(q["qid"]) or {}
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
    diff = U.mean() - R.mean()
    L = [f"# {TAG.upper()} stage A ({', '.join(ENCS)}) — *when* by rule from the fine (sub-step) step log", "",
         f"{len(qs)} *when* questions; the fine log has the asked step for {used}. Within ±10 s of the gold start (objective).", "",
         "| Answer | within 10 s |", "|---|---|", f"| reader (`e70_trig_step`, never unknown) | {R.mean():.1%} |",
         f"| fine log by rule (reader where absent) | {U.mean():.1%} |", "",
         f"Rule − reader {diff * 100:+.1f}, 95 % interval {lo * 100:+.1f} … {hi * 100:+.1f} (videos resampled, 10,000, seed 0).", "",
         f"Rule (EXPERIMENTS.md E100, fixed before): stage A {'met' if diff >= 0.04 and lo > 0 else 'not met'} (≥ +4 with the interval excluding 0)."]
    Path(f"results/understanding/{TAG}_stageA.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def compare():
    sys.path.insert(0, "scripts")
    from e93_compare import merged
    qs = [q for q in questions("dev") if q["video"] in DEV]
    A, B = OUT.name, SRC.name
    res = {r: {v: merged(r, v) for v in DEV} for r in (A, B)}

    def obj(r, pick):
        rq, rr = [], {}
        for k, v in enumerate(pick):
            key = f"{v}#{k}"
            rr[key] = {"answers": {f"{key}|{q}": a for q, a in res[r][v]["answers"].items()},
                       "judged": {f"{key}|{q}": j for q, j in res[r][v]["judged"].items()}}
            rq += [{**q, "video": key, "qid": f"{key}|{q['qid']}"} for q in qs if q["video"] == v]
        s = summarise(rq, rr)
        return float(np.mean([s["when_10s"], s["order"], s["error"]])), s
    keys = ("understanding", "now", "when_10s", "order", "presence", "error")
    L = [f"# {TAG.upper()}{' stage B' if TAG == 'e100' else ''} — fine step log in K2's memory vs the 7-phase one (`{B}` notes; {', '.join(ENCS)}{', causal' if CAUSAL else ''})", "",
         "| Memory | objective without presence | " + " | ".join(keys) + " |", "|---|---|" + "---|" * len(keys)]
    full = {}
    for r in res:
        o, s = obj(r, DEV)
        full[r] = o
        L.append(f"| {r} | {o:.1%} | " + " | ".join(f"{(s[k] or 0):.1%}" for k in keys) + " |")
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)
    d = np.array([obj(A, p)[0] - obj(B, p)[0] for p in picks])
    lo, hi = np.percentile(d, [2.5, 97.5])
    diff = full[A] - full[B]
    L += ["", f"Fine − 7-phase, objective without presence: {diff * 100:+.1f}, 95 % interval {lo * 100:+.1f} … {hi * 100:+.1f}.",
          "Presence is not used for the verdict (decoys are other recipes' steps; a recipe-specific log rejects them by knowing the recipe).", "",
          f"Rule (EXPERIMENTS.md {'E100, fixed before): stage B' if TAG == 'e100' else TAG.upper() + ', fixed before):'} {'met' if diff > 0 and lo > 0 else 'not met'}."]
    Path(f"results/understanding/{TAG}_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"build": build, "stageA": stage_a, "compare": compare}[sys.argv[1]]()
