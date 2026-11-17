"""E32b: does the observer's own token confidence flag false notes? No API.

The run (K2_CONF=1) stores per call the mean / min log-probability and the top-1 − top-2 margin
of the tokens of each line (`obs.measures`, src/k2_bench/models/vlm.py). The local judge's
verdicts on the run's sampled segments (scripts/e20_note_truth.py) are matched to the call that
opened each segment. Reports AUROC (wrong vs correct / partly) per signal and line, and what a
threshold filter would keep: share of segments kept and their judged "wrong" rate.
Usage: uv run python scripts/e32b_confidence.py dev32b [qwen35_4b_mlx4]
"""
import json
import sys
from pathlib import Path

RUN = sys.argv[1]
M = sys.argv[2] if len(sys.argv) > 2 else "qwen35_4b_mlx4"
J = Path(f"data/e20/judgments_{RUN}_{M}_author_Lqwen359bmlx4bit.jsonl")
calls = {}
for f in Path(f"data/runs/{RUN}/{M}").glob("*.jsonl"):
    if "." in f.stem:
        continue
    calls[f.stem] = [r for r in map(json.loads, open(f)) if r.get("called")]


def at(vid, t):
    rows = calls.get(vid, [])
    return min(rows, key=lambda r: abs(r["t"] - t)) if rows else None


def auroc(pos, neg):  # P(score of a wrong note < score of a right note): low confidence = wrong
    if not pos or not neg:
        return float("nan")
    return sum((p < n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


recs = [json.loads(l) for l in open(J)]
rows = []
for r in recs:
    c = at(r["vid"], r["a"])
    m = (c or {}).get("obs", {}).get("measures", {})
    if m:
        rows.append((r["judge"]["action"], r["judge"]["food"], m))
lines = [f"# E32b — token confidence vs the local judge ({RUN}, {M})", "",
         f"{len(rows)} judged segments with confidence (of {len(recs)}). AUROC: chance 0.5; "
         "> 0.5 = lower confidence on notes the judge calls wrong.", "",
         "| Line | Signal | AUROC | Wrong | Right |", "|---|---|---|---|---|"]
for line, idx in (("action", 0), ("food", 1)):
    for sig in ("lp_mean", "lp_min", "margin"):
        k = f"{line}_{sig}"
        pos = [m[k] for *v, m in rows if v[idx] == "wrong" and k in m]
        neg = [m[k] for *v, m in rows if v[idx] != "wrong" and k in m]
        lines.append(f"| {line} | {sig} | {auroc(pos, neg):.2f} | {len(pos)} | {len(neg)} |")
lines += ["", "Filter on action lp_mean (drop the lowest q of notes):", "",
          "| Dropped | Kept | Wrong among kept | Wrong among dropped |", "|---|---|---|---|"]
xs = sorted((m["action_lp_mean"], v[0] == "wrong") for *v, m in rows if "action_lp_mean" in m)
for q in (0, 0.1, 0.2, 0.3):
    k = int(len(xs) * q)
    kept, drop = xs[k:], xs[:k]
    w = lambda s: sum(b for _, b in s) / max(len(s), 1)
    lines.append(f"| {q:.0%} | {len(kept)} | {w(kept):.0%} | {w(drop):.0%} |")
Path(f"results/e32b_confidence_{RUN}.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
