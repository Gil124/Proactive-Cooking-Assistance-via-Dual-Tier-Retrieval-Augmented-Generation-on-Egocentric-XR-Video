"""Score a blind moment review (scripts/moment_pages.py): mean rank, clips won (rank 1, ties
count), clips with something false, by model, kind (key / random), video and third; notes
printed with A / B / C resolved to model names.
Usage: uv run python scripts/moment_scores.py results/runs/devall01/author/moments_devall01_focus.json
"""
import json
import sys
from collections import defaultdict

d = json.load(open(sys.argv[1]))
labels = d["labels"]
by_video = defaultdict(list)
for m in d["moments"]:
    by_video[m["video"]].append(m)
rows = defaultdict(lambda: defaultdict(list))  # group -> model -> [(rank, wrong)]
notes = []
for v, ms in by_video.items():
    for i, m in enumerate(sorted(ms, key=lambda x: x["t"])):
        lab = labels.get(m["id"])
        if not lab or not lab["rank"]:
            continue
        third = ["start", "start", "middle", "middle", "end", "end"][min(i, 5)] if len(ms) == 6 \
            else "all"
        for mod in m["order"]:
            r = int(lab["rank"].get(mod) or 0)
            w = bool(lab["wrong"].get(mod))
            for g in ("all", m["kind"], v, third):
                rows[g][mod].append((r, w))
        if lab.get("note"):
            names = ", ".join(f"{'ABC'[j]}={mod}" for j, mod in enumerate(m["order"]))
            notes.append(f"- `{m['id']}` ({m['kind']}; {names}): {lab['note']}")
models = sorted({mod for m in d["moments"] for mod in m["order"]})
print("| Group | " + " | ".join(models) + " |")
print("|---|" + "---|" * len(models))
for g, per in rows.items():
    cells = []
    for mod in models:
        xs = per[mod]
        rk = [r for r, _ in xs if r]
        cells.append(f"{sum(rk) / len(rk):.2f} · {sum(r == 1 for r in rk)}/{len(xs)} won · "
                     f"{sum(w for _, w in xs)} false" if xs else "")
    print(f"| {g} | " + " | ".join(cells) + " |")
print("\n" + "\n".join(notes))
