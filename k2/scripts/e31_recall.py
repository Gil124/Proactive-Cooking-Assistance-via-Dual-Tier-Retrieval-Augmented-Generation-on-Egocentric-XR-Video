"""E31: how much of what happened reaches K2's memory? (recall; no API, no model)

A gold step [s, e] ("Chop-Chop 1/4 tomato") is covered when a memory line overlapping
[s − 4 s, e + 4 s] names it (claim matching in the spirit of AutoDQ / FaithScore, Notes/21):
- verb: an ACTION line has a verb of the same family (chop ~ cut, slice, dice, mince);
- food: an ACTION or FOOD line names one of the step's food words;
- both: verb and food (strict).
Chance: the same memory shifted in time by 90–180 s (circular), so long steps covered by luck
are subtracted; lift = real − shifted. Truth of the lines is not checked here (precision: E31
judge), so this is the recall side only.
Usage: uv run python scripts/e31_recall.py [run[:model] ...]
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, "src")
from k2_bench import segments  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

FAMILIES = {
    "cut": "chop cut mince slice dice julienne",
    "add": "add pour put transfer scoop garnish sprinkle place drop season tip spread empty fill",
    "heat": "heat cook saute sauté fry warm simmer boil toast",
    "mix": "whisk mix stir beat blend combine fold",
    "crack": "crack break",
    "peel": "peel",
    "take": "take grab pick get fetch",
    "stop": "stop off",
}
FAM = {w: f for f, ws in FAMILIES.items() for w in ws.split()}
NOT_FOOD = set("""tsp tbsp cup cups teaspoon tablespoon pinch medium small large big a an the of to in
into on onto from with and or for one two three half quarter whole some piece pieces heavy bottomed
nonstick pan bowl plate pot heat low high it them each mug lid glass jar spoon knife board fresh
peeled chopped minced sliced finely""".split())


def stem(w):
    """cutting → cut, chopped → chop, slices → slice, tomatoes → tomato."""
    w = w.lower()
    for suf in ("ing", "ed", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiousl":
                w = w[:-1]  # doubled consonant: cutt → cut, stirr → stir
            return w
    return w


def verb_family(text):
    for w in re.findall(r"[a-zA-Zé]+", text.lower()):
        s = stem(w)
        for k in (w, s, s + "e"):
            if k in FAM:
                return FAM[k]
    return None


def families(text):
    out = set()
    for w in re.findall(r"[a-zA-Zé]+", text.lower()):
        s = stem(w)
        for k in (w, s, s + "e"):
            if k in FAM:
                out.add(FAM[k])
    return out


def foods(label):
    obj = label.split("-", 2)[-1]
    obj = re.sub(r"^\w+\s", "", obj)  # drop the verb
    return {stem(w) for w in re.findall(r"[a-zA-Z]+", obj) if w.lower() not in NOT_FOOD
            and len(w) > 2}


def call_lines(run, mid, vid):
    """Every VLM note at its own time, held until the next call: what K2 saw before merging."""
    p = RUNS / run / mid / f"{vid}.jsonl"
    if not p.exists():
        return None
    rows = [r for r in map(json.loads, open(p)) if r.get("called") and r.get("obs")]
    out = []
    for i, r in enumerate(rows):
        end = rows[i + 1]["t"] if i + 1 < len(rows) else r["t"] + 4
        for k, txt in ((r["obs"].get("text") or {}).items()):
            if k in ("action", "food", "item") and txt:
                out.append((r["t"], end, "items" if k == "item" else k, txt))
    return out


def lines(run, mid, vid):
    if mid.endswith("@calls"):
        return call_lines(run, mid[:-6], vid)
    p = RUNS / run / mid / f"{vid}.memory.json"
    if not p.exists():
        return None
    tr = json.loads(p.read_text())["tracks"]
    return [(s["t_start"], s["t_end"], k, s.get("text") or "") for k in ("action", "food", "items")
            for s in tr.get(k, []) if s.get("text")]


def covered(step, ls, shift=0.0, dur=1.0):
    a, b = step["t_start"] - 4, step["t_end"] + 4
    fam = verb_family(step["source_label"].split("-")[0])
    fd = foods(step["source_label"])
    near = [(k, {stem(w) for w in re.findall(r"[a-zA-Z]+", txt)}, txt) for s, e, k, txt in ls
            if _overlap(s, e, a, b, shift, dur)]
    v = any(k == "action" and fam in families(txt) for k, _, txt in near)
    f = any(fd & words for _, words, _ in near)
    return v, f, v and f, v or f


def _overlap(s, e, a, b, shift, dur):
    if shift:  # circular shift for the chance baseline
        s, e = (s + shift) % dur, (e + shift) % dur
        if e < s:  # wrapped around the end
            return s <= b or e >= a
    return not (e < a or s > b)


def score(run, mid, gold, videos):
    rng = random.Random(0)
    tot = [0, 0, 0, 0]
    ch = [0, 0, 0, 0]
    n = 0
    for vid in videos:
        ls = lines(run, mid, vid)
        if ls is None:
            continue
        steps = [g for g in gold.get(vid, []) if g["entity_id"] == "action"]
        dur = max([e for _, e, _, _ in ls] + [1.0])
        for st in steps:
            n += 1
            for i, x in enumerate(covered(st, ls)):
                tot[i] += x
            sh = rng.uniform(90, 180)
            for i, x in enumerate(covered(st, ls, sh, dur)):
                ch[i] += x
    return n, [t / max(n, 1) for t in tot], [c / max(n, 1) for c in ch]


if __name__ == "__main__":
    gold = segments.load()
    targets = sys.argv[1:] or ["dev06b:qwen35_4b_mlx4", "dev24b:qwen35_4b_mlx4",
                               "dev21n:qwen35_4b_mlx4", "dev21c:qwen35_4b_mlx4",
                               "dev26:qwen35_4b_mlx4", "dev06b:qwen35_2b_mlx4",
                               "dev24b:qwen3vl_8b_or", "devall01:gemini_flash_ceiling",
                               "dsx_gate_cap_3s:qwen35_4b_mlx4", "dsx_every_1s_3s:qwen35_4b_mlx4",
                               "dev23f:minicpmv47_1b_mlx8", "dev06b:qwen35_4b_mlx4@calls",
                               "dev21c:qwen35_4b_mlx4@calls", "dense01:qwen35_4b_mlx4@calls",
                               "devall01:gemini_flash_ceiling@calls"]
    out = ["# E31 — recall: gold steps that reach K2's memory", "",
           "Covered = a memory line overlapping the step (±4 s) names its verb family / a food word "
           "/ both. Chance = the same memory shifted 90–180 s. Lift = real − chance.", "",
           "`@calls` = every note before merging into memory (what the observer saw).", "",
           "| Run | Model | Steps | Verb | Food | Both | Either | Both, chance | Both, lift |",
           "|---|---|---|---|---|---|---|---|---|"]
    for t in targets:
        run, mid = t.split(":")
        meta = RUNS / run / "meta.json"
        if mid.endswith("@calls") and not (RUNS / run / mid[:-6]).exists():
            continue
        if not meta.exists():
            continue
        vids = json.loads(meta.read_text())["videos"]
        n, r, c = score(run, mid, gold, vids)
        if not n:
            continue
        out.append(f"| {run} | {mid} | {n} | {r[0]:.0%} | {r[1]:.0%} | {r[2]:.0%} | {r[3]:.0%} | {c[2]:.0%} | "
                   f"{r[2] - c[2]:+.0%} |")
        print(out[-1], flush=True)
    name = "e31_recall" if not sys.argv[1:] else "e31_recall_" + sys.argv[1].split(":")[0]
    Path(f"results/{name}.md").write_text("\n".join(out) + "\n")
