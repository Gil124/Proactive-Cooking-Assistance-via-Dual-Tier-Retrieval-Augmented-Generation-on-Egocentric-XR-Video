"""E177: the note-truth judges against the author's 56 labels (k2/EXPERIMENTS.md E177). No model here; CPU.

Reads the judges' cached verdicts on `dev06b` (author's standard, E20b) for the 56 segments the author labelled
(`results/e20/author_labels.json`): the local 9B (`_Lqwen359bmlx4bit`), Gemma 4 E4B (`_Lgemma4e4bitmlx4b`, E177's run
of scripts/e20_note_truth.py) and, reported only, the 2026-11-12 API judge (`_author`, historical, not re-run).
Exact agreement, true-or-partly vs wrong agreement, linear-weighted κ over correct / partly / wrong.
Writes results/understanding/e177_note_judge_check.md.
Usage: uv run python scripts/e177_note_judge_check.py
"""
import json
from pathlib import Path

import numpy as np

LEV = {"correct": 2, "partly": 1, "wrong": 0}
J = {"9B local (E20b / E31 judge)": "data/e20/judgments_dev06b_qwen35_4b_mlx4_author_Lqwen359bmlx4bit.jsonl",
     "Gemma 4 E4B local (other family; E177)": "data/e20/judgments_dev06b_qwen35_4b_mlx4_author_Lgemma4e4bitmlx4b.jsonl",
     "API judge 2026-11-12 (historical; reported only)": "data/e20/judgments_dev06b_qwen35_4b_mlx4_author.jsonl"}


def wkappa(a, b, k=3):
    a, b = np.array(a), np.array(b)
    w = 1 - np.abs(np.subtract.outer(range(k), range(k))) / (k - 1)
    o = np.zeros((k, k))
    for x, y in zip(a, b):
        o[x, y] += 1
    o /= o.sum()
    e = np.outer(o.sum(1), o.sum(0))
    return ((w * o).sum() - (w * e).sum()) / (1 - (w * e).sum())


def main():
    au = json.load(open("results/e20/author_labels.json"))
    L = ["# E177 — the note-truth judges against the author's 56 labels (author's standard)", "",
         f"{len(au)} ACTION segments of `dev06b` (3 videos) labelled by the author: correct {sum(v == 'correct' for v in au.values())}, "
         f"partly {sum(v == 'partly' for v in au.values())}, wrong {sum(v == 'wrong' for v in au.values())}. Objective comparison with one annotator.", "",
         "| Judge | judged | exact | true-or-partly vs wrong | weighted κ | judge correct / partly / wrong |", "|---|---|---|---|---|---|"]
    k = {}
    for name, f in J.items():
        p = Path(f)
        if not p.exists():
            L.append(f"| {name} | missing | | | | |")
            continue
        got = {}
        for line in p.read_text().splitlines():
            r = json.loads(line)
            v = (r.get("judge") or {}).get("action")
            if r["key"] in au and v in LEV:
                got[r["key"]] = LEV[v]
        ks = [x for x in au if x in got]
        a, j = [LEV[au[x]] for x in ks], [got[x] for x in ks]
        k[name] = wkappa(a, j)
        L.append(f"| {name} | {len(ks)} | {np.mean(np.array(a) == j):.0%} | {np.mean((np.array(a) > 0) == (np.array(j) > 0)):.0%} | "
                 f"{k[name]:.2f} | {sum(x == 2 for x in j)} / {sum(x == 1 for x in j)} / {sum(x == 0 for x in j)} |")
    n9, ng = list(J)[:2]
    ok = ng in k and k[ng] >= k[n9] and k[ng] >= 0.4
    L += ["", f"Rule (EXPERIMENTS.md E177, fixed before): Gemma replaces the 9B as the note-truth judge if its weighted κ is at least the "
          f"9B's and ≥ 0.40: {k.get(ng, float('nan')):.2f} vs {k.get(n9, float('nan')):.2f}: {'met' if ok else 'not met'}."]
    Path("results/understanding/e177_note_judge_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
