"""FU5a: which CaptainCook4D dev errors on K1 steps are deviations by K1's own rules? No model.

CaptainCook4D tags order errors against its own task graph, which includes steps K1 does not know
(chopping, tomatoes, milk). For each dev video, the gold sequence of K1 action classes (fat_into_pan
merged into heat_fat) is checked against K1's REQUIRES edges projected onto classes (as FU3); each
Order Error / Missing Step on a K1 step is listed with whether K1 would see a deviation.
Writes results/fusion/fu5a_k1_deviations.md. Usage: uv run python scripts/fusion/fu5a_k1_deviations.py
"""
import collections
import csv
import re
from pathlib import Path

DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
MERGE = {"fat_into_pan": "heat_fat"}
REQ = {"mix_eggs": {"crack"}, "eggs_into_pan": {"crack", "heat_fat"}, "cook": {"eggs_into_pan", "heat_fat"},
       "plate": {"cook"}}
lm = {}
for line in open("config/label_map.yaml"):
    m = re.match(r'\s+"(.+)":\s*(\w+)', line)
    if m:
        lm[m.group(1)] = MERGE.get(m.group(2), m.group(2))

seq = collections.defaultdict(list)
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV and r["label"] != "other":
        seq[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), MERGE.get(r["label"], r["label"])))
viol = collections.defaultdict(list)  # video -> (t_start, t_end, class, missing parents)
for v in DEV:
    seq[v].sort()
    done = set()
    for a, b, c in seq[v]:
        miss = REQ.get(c, set()) - done
        if miss and c not in done:
            viol[v].append((a, b, c, miss))
        done.add(c)

rows, n = [], collections.Counter()
for r in csv.DictReader(open(D / "errors.csv")):
    c = lm.get(r["step"], "other")
    if r["video_id"] not in DEV or c == "other" or r["tag"] not in ("Order Error", "Missing Step"):
        continue
    if r["tag"] == "Order Error":
        a, b = float(r["t_start"]), float(r["t_end"])
        k1 = any(c == vc and a <= vb and va <= b for va, vb, vc, _ in viol[r["video_id"]])
    else:  # a skipped step K1 needs: a REQUIRES child of it happened
        did = {x for _, _, x in seq[r["video_id"]]}
        k1 = any(c in REQ.get(x, set()) for x in did)
    n[(r["tag"], k1)] += 1
    rows.append(f"| {r['video_id']} | {r['tag']} | {c} | {'yes' if k1 else 'no'} | {r['description'][:70]} |")

L = ["# FU5a — dev errors on K1 steps that K1 itself would call deviations", "",
     f"Order errors: {n[('Order Error', True)]} of {n[('Order Error', True)] + n[('Order Error', False)]} "
     f"break a K1 REQUIRES edge. Missing steps: {n[('Missing Step', True)]} of "
     f"{n[('Missing Step', True)] + n[('Missing Step', False)]} are a step whose K1 REQUIRES child was done.", "",
     "| Video | Tag | K1 class | K1 deviation | CaptainCook4D description |", "|---|---|---|---|---|"] + rows
L += ["", "Gold K1-class sequences:", ""] + [f"- {v}: {' → '.join(c for _, _, c in seq[v])}" for v in DEV]
out = Path("results/fusion")
(out / "fu5a_k1_deviations.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:3]))
