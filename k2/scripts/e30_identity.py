"""E30: identity questions from the author's anchoring audit (no API; local reader).

Gold = the author's judgement of physical identity (data/author/anchor_dev21n.json), which holds
for any run on the same video, so every run's memory can be asked the same questions:
  "Is the <thing> handled at mm:ss the same physical object as the <thing> at mm:ss?"
- each audited later sighting vs its entry's first sighting (author: same / different);
- each audited duplicate vs the entry it duplicates (author: same; K2 gave two ids).
Answered from the run's memory log by the reader (K2_READER, local by default); scored as
balanced accuracy (yes/no), recall of "different" and of "same", and unknown rate.
Usage: K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/e30_identity.py dev06b dev21n dev21c
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, "src")
os.environ.setdefault("K2_READER", "local:mlx-community/Qwen3.5-9B-MLX-4bit")
from k2_bench import understanding as U  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

M = "qwen35_4b_mlx4"
LAB = json.loads(Path("data/author/anchor_dev21n.json").read_text())
QFILE = Path("results/understanding/questions_identity_dev.jsonl")


def entries(vid):
    """dev21n's live entries: id → (noun, first sighting t)."""
    out = {}
    for line in open(RUNS / "dev21n" / M / f"{vid}.jsonl"):
        r = json.loads(line)
        it = ((r.get("obs") or {}).get("text") or {}).get("item") if r.get("called") else None
        if it:
            eid, _, rest = it.partition(" (")
            out.setdefault(eid, (rest.split("):")[0], r["t"]))
    return out


def build():
    qs = []
    for vid in sorted({k.split("|")[-2] if k.startswith("dup|") else k.split("|")[0] for k in LAB}):
        ent = entries(vid)
        for k, v in LAB.items():
            p = k.split("|")
            if p[0] == "dup" and p[1] == vid and v in ent and p[2] in ent:
                (n1, t1), (n2, t2) = ent[v], ent[p[2]]
                gold, ta, tb, na, nb = "yes", t1, t2, n1, n2
            elif p[0] == vid and v in ("same", "different") and p[1] in ent:
                n, t0 = ent[p[1]]
                gold, ta, tb, na, nb = ("yes" if v == "same" else "no"), t0, float(p[2]), n, n
            else:
                continue
            q = (f"Is the {nb} the person sees or handles at {U.mmss(tb)} the same physical object "
                 f"as the {na} at {U.mmss(ta)}? Answer yes or no from the log's descriptions and "
                 f"item ids; unknown only if the log has nothing about either.")
            qs.append({"qid": f"{vid}/identity/{len(qs)}", "video": vid, "type": "identity",
                       "question": q, "gold": gold, "kind": "dup" if p[0] == "dup" else "link"})
    QFILE.write_text("".join(json.dumps(q) + "\n" for q in qs))
    return qs


def answer(run, qs):
    cfg = U._cfg()
    out = {}
    for vid in sorted({q["video"] for q in qs}):
        f = RUNS / run / M / f"{vid}.identity{cfg.get('slug', '')}.json"
        mem = RUNS / run / M / f"{vid}.memory.json"
        if f.exists():
            out[vid] = json.loads(f.read_text())["answers"]
            continue
        log = U.memory_text(json.loads(mem.read_text()))
        sub = [q for q in qs if q["video"] == vid]
        raw = U._chat(U.READER.format(log=log, questions="\n".join(
            f"{q['qid']}: {q['question']}" for q in sub)))
        ans = {a.get("qid"): a for a in U.parse_json_list(raw)}
        f.write_text(json.dumps({"reader": cfg["model"], "answers": ans, "raw": raw}, indent=1))
        out[vid] = ans
    return out


def score(qs, ans):
    res = {"yes": [0, 0], "no": [0, 0], "unknown": 0}
    for q in qs:
        a = ans.get(q["video"], {}).get(q["qid"], {})
        c = str(a.get("choice") or a.get("answer") or "").strip().lower()
        c = c.split()[0].strip(".,") if c else "unknown"
        res[q["gold"]][1] += 1
        res[q["gold"]][0] += c == q["gold"]
        res["unknown"] += c not in ("yes", "no")
    ry, rn = res["yes"][0] / max(res["yes"][1], 1), res["no"][0] / max(res["no"][1], 1)
    return {"balanced": (ry + rn) / 2, "same_recall": ry, "different_recall": rn,
            "unknown": res["unknown"] / len(qs), "n": len(qs), "n_diff": res["no"][1]}


if __name__ == "__main__":
    qs = build()
    print(len(qs), "questions;", sum(q["gold"] == "no" for q in qs), "different")
    rows = []
    for run in sys.argv[1:]:
        s = score(qs, answer(run, qs))
        rows.append((run, s))
        print(run, s, flush=True)
    if rows:
        lines = ["# E30 — identity questions from the author's audit", "",
                 f"{len(qs)} questions on 22_137, 16_44, 22_26 (`{QFILE}`); gold = the author's "
                 f"judgement of physical identity; reader `{U._cfg()['model']}`.", "",
                 "| Run | Balanced accuracy | Same recall | Different recall | Unknown |",
                 "|---|---|---|---|---|"]
        lines += [f"| {r} | **{s['balanced']:.0%}** | {s['same_recall']:.0%} | "
                  f"{s['different_recall']:.0%} ({s['n_diff']}) | {s['unknown']:.0%} |" for r, s in rows]
        Path("results/e30_identity.md").write_text("\n".join(lines) + "\n")
