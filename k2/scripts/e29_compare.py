"""E29: does a local reader score K2's memory like DeepSeek does? (no API)

For every run / model / video with both a DeepSeek answer file ({vid}.understanding.json) and a
local one ({vid}.understanding.<slug>.json), on the same videos: understanding per run-model
under each reader, rank agreement (Spearman, Kendall), per-question agreement on the code-scored
types, mean |difference|, and parse failures (questions with no answer).
Usage: uv run python scripts/e29_compare.py [--slug .Lqwen359bmlx4bit]
"""
import argparse
import json
import sys
from pathlib import Path

from scipy.stats import kendalltau, spearmanr

sys.path.insert(0, "src")
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import questions, score_one, summarise  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--slug", default=".Lqwen359bmlx4bit")
ap.add_argument("--out", default="results/e29_local_reader.md")
args = ap.parse_args()
qs = questions("dev")
rows, agree, n_obj, missing, n_q = [], 0, 0, 0, 0
per_type = {}
seen = set()  # some runs link another run's model folders
for run_dir in sorted(RUNS.glob("*")):
    if not (run_dir / "meta.json").exists():
        continue
    for mdir in sorted(p for p in run_dir.iterdir() if p.is_dir()):
        if mdir.resolve() in seen:
            continue
        seen.add(mdir.resolve())
        both = {}
        for f in mdir.glob(f"*.understanding{args.slug}.json"):
            vid = f.name.split(".")[0]
            ds = mdir / f"{vid}.understanding.json"
            if ds.exists():
                both[vid] = (json.loads(ds.read_text()), json.loads(f.read_text()))
        if not both:
            continue
        sub = [q for q in qs if q["video"] in both]
        s_ds = summarise(sub, {v: d for v, (d, _) in both.items()})
        s_lo = summarise(sub, {v: l for v, (_, l) in both.items()})
        rows.append((run_dir.name, mdir.name, len(both), s_ds, s_lo))
        for q in sub:
            d, l = both[q["video"]]
            n_q += 1
            missing += q["qid"] not in l["answers"]
            if q["type"] in ("order", "presence", "error"):
                a = score_one(q, d["answers"].get(q["qid"]), None)
                b = score_one(q, l["answers"].get(q["qid"]), None)
                n_obj += 1
                agree += a == b
                t = per_type.setdefault(q["type"], [0, 0])
                t[0] += a == b
                t[1] += 1
keys = ["understanding", "now", "when_10s", "order", "presence", "error", "presence_false_yes",
        "abstain_rate"]
lines = ["# E29 — local reader vs DeepSeek V4 Pro on the same memories", "",
         f"Local reader `{args.slug}` (thinking off). Same frozen questions, same videos per row.", "",
         "| Run | Model | Videos | " + " | ".join(f"{k} DS / local" for k in keys) + " |",
         "|---|---|---|" + "---|" * len(keys)]
for run, m, nv, a, b in rows:
    lines.append(f"| {run} | {m} | {nv} | " + " | ".join(
        f"{a[k]:.0%} / {b[k]:.0%}" if a.get(k) is not None and b.get(k) is not None else "-"
        for k in keys) + " |")
if len(rows) >= 3:
    x = [a["understanding"] for *_, a, _ in rows]
    y = [b["understanding"] for *_, _, b in rows]
    sp, kt = spearmanr(x, y), kendalltau(x, y)
    diff = sum(abs(i - j) for i, j in zip(x, y)) / len(x)
    lines += ["", f"Rank agreement over {len(rows)} run-models: Spearman ρ = {sp.statistic:.2f} "
              f"(p = {sp.pvalue:.3f}), Kendall τ = {kt.statistic:.2f}; mean |DS − local| = "
              f"{diff:.1%}; mean DS {sum(x) / len(x):.1%}, local {sum(y) / len(y):.1%}."]
lines += [f"Code-scored answers (order, presence, error) scored the same: {agree} / {n_obj} "
          f"({agree / max(n_obj, 1):.0%}); per type: " + ", ".join(
              f"{k} {v[0] / v[1]:.0%}" for k, v in per_type.items()) +
          f". Questions without a local answer: {missing} / {n_q}."]
Path(args.out).write_text("\n".join(lines) + "\n")
print("\n".join(lines[-2:]))
for run, m, nv, a, b in rows:
    print(run, m, nv, f"{a['understanding']:.3f} {b['understanding']:.3f}")
