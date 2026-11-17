"""FU2: matching K2 notes to K1 steps (Notes/22 §4, k2/EXPERIMENTS.md FU2). No API.

Each VLM call's Action + Food lines get one label: a K1 action class (config/label_map.yaml) or
`other`. Gold = the class of the CaptainCook4D step at the call's time (`other` between steps).
Arms: A whole-note MiniLM cosine to K1 node phrases, `other` below τ (leave-one-video-out);
B per channel: verb family by code + food by stems or MiniLM cosine (FU1 table), ties by A's
cosine; C = B with ties broken by the local LLM (scripts/fusion/fu2_llm.py); D = the LLM alone.
Scoring merges fat_into_pan into heat_fat: CaptainCook4D's "Heat 2 tbsp oil in a pan" step covers
both. Writes results/fusion/fu2_matching.md. Usage: uv run python scripts/fusion/fu2_matching.py
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import families, stem  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else "dev38_clean"
M = "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
MERGE = {"fat_into_pan": "heat_fat"}
DEV_CLASSES = ["crack", "mix_eggs", "season", "heat_fat", "eggs_into_pan", "cook", "plate", "other"]
# K1 node (canonical_action) -> action class, by hand
NODE_CLASS = {
    "crack_the_eggs_into_a_bowl": "crack",
    "whisk_eggs": "mix_eggs", "whisk_salt_and_pepper_in_eggs": "mix_eggs",
    "add_salt": "season",
    "pour_oil_into_pan": "fat_into_pan", "spread_butter_in_pan": "fat_into_pan",
    "melt_butter": "heat_fat", "heat_pan_with_oil_or_butter": "heat_fat",
    "move_pan_to_heat_source": "pan_to_heat",
    "pour_eggs_in_pan": "eggs_into_pan",
    "stir_with_a_spatula": "cook", "cook_eggs_folding_and_stirring": "cook",
    "push_spatula_through_eggs": "cook", "cook_eggs": "cook", "cook_egg_white": "cook",
    "stir_eggs_to_incorporate_butter": "cook", "break_egg_yolks": "cook",
    "remove_pan_from_heat": "remove_from_heat", "remove_pan_from_heat_source": "remove_from_heat",
    "remove_eggs_from_heat": "remove_from_heat",
    "finish_cooking_eggs": "finish_off_heat",
    "transfer_eggs_to_plate": "plate", "serve_scrambled_eggs_with_black_pepper": "plate",
    "sprinkle_eggs_with_pepper": "plate", "serve_eggs": "plate",
}
EGG = {"egg", "yolk", "omelet", "omelette", "scrambl", "batter", "mixture"}
# FU1 table: K1 class -> (verb families, food words)
K1 = {
    "crack": ({"crack"}, EGG),
    "mix_eggs": ({"mix"}, EGG),
    "season": ({"add"}, {"salt", "pepper"}),
    "heat_fat": ({"heat", "add"}, {"oil", "butter"}),
    "eggs_into_pan": ({"add"}, EGG),
    "cook": ({"heat", "mix"}, EGG),
    "plate": ({"add", "take"}, {"plate", "garnish", "cilantro"} | EGG),
}
FOOD_COS = 0.5
T_SOFT = 0.05

# ---- gold, as FU1 ----
gold = collections.defaultdict(list)
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["label"], r["source_label"]))
err = collections.defaultdict(list)
for r in csv.DictReader(open(D / "errors.csv")):
    if r["video_id"] in DEV and r["t_start"] != "-1.000":
        err[r["video_id"]].append((float(r["t_start"]), float(r["t_end"])))
err_steps = {(r["video_id"], r["step"]) for r in csv.DictReader(open(D / "errors.csv"))}

calls = []  # dict per call
for v in DEV:
    for r in map(json.loads, open(RUNS / RUN / M / f"{v}.jsonl")):
        if not (r.get("called") and r.get("obs")):
            continue
        tx = r["obs"].get("text") or {}
        t = r["t"]
        g = [(i, s) for i, s in enumerate(gold[v]) if s[0] <= t < s[1]]
        if not g:
            kind, gi, cls = "between", None, "other"
        else:
            gi, s = g[0]
            cls = s[2]
            bad = (v, s[3]) in err_steps or any(a <= t <= b for a, b in err[v])
            kind = "error" if bad else ("other" if cls == "other" else "k1")
        calls.append({"v": v, "t": t, "gi": gi, "kind": kind, "gold": MERGE.get(cls, cls),
                      "action": tx.get("action", ""), "food": tx.get("food", "")})

# ---- embeddings (CPU: the GPU runs one job at a time) ----
st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
graph = json.load(open("../k1/data/k1/graph.final.json"))
phr, phr_cls = [], []
for n in graph["nodes"]:
    c = NODE_CLASS[n["canonical_action"]]
    for p in [n["action_phrase"]] + list(n.get("variant_phrases") or []):
        phr.append(p.replace("heat_source", "heat source"))
        phr_cls.append(c)
CLASSES = sorted(set(phr_cls))
P = st.encode(phr, normalize_embeddings=True)
notes = st.encode([f"{c['action']}; {c['food']}" for c in calls], normalize_embeddings=True,
                  batch_size=128)
S = notes @ P.T
COS = np.stack([S[:, [j for j, pc in enumerate(phr_cls) if pc == c]].max(1) for c in CLASSES], 1)
food_words = sorted({w for _, fw in K1.values() for w in fw})
FW = st.encode(food_words, normalize_embeddings=True)
FOODCOS = st.encode([c["food"] for c in calls], normalize_embeddings=True, batch_size=128) @ FW.T


def soft(x):
    e = np.exp((x - x.max()) / T_SOFT)
    return e / e.sum()


# ---- arm A: whole note, one cosine, τ leave-one-video-out ----
def arm_a(i, tau):
    j = int(COS[i].argmax())
    return CLASSES[j] if COS[i, j] >= tau else "other"


def macro_f1(pairs):
    f = []
    for c in DEV_CLASSES:
        tp = sum(p == c and g == c for p, g in pairs)
        fp = sum(p == c and g != c for p, g in pairs)
        fn = sum(p != c and g == c for p, g in pairs)
        f.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return float(np.mean(f))


clean_idx = [i for i, c in enumerate(calls) if c["kind"] != "error"]
grid = np.round(np.arange(0.20, 0.81, 0.02), 2)
tau_of = {}
for v in DEV:
    tr = [i for i in clean_idx if calls[i]["v"] != v]
    scores = [macro_f1([(MERGE.get(arm_a(i, t), arm_a(i, t)), calls[i]["gold"]) for i in tr]) for t in grid]
    tau_of[v] = float(grid[int(np.argmax(scores))])

# ---- arm B: per channel ----
def fits(i):
    c = calls[i]
    fam = families(c["action"])
    text = (c["action"] + " " + c["food"]).lower()
    fs = {stem(w) for w in re.findall(r"[a-zA-Z]+", text)} | {w for w in EGG if w in text}
    fs |= {w for k, w in enumerate(food_words) if FOODCOS[i, k] >= FOOD_COS}
    return {k for k, (vf, need) in K1.items() if fam & vf and fs & need}


llm = {}
lp = Path("results/fusion") / f"fu2_llm_{RUN}.jsonl"
if lp.exists():
    for r in map(json.loads, open(lp)):
        llm[(r["action"], r["food"])] = r["class"]

pred = {k: [] for k in "ABCD"}
conf = {"A": [], "B": []}
nties = 0
for i, c in enumerate(calls):
    a = arm_a(i, tau_of[c["v"]])
    j = CLASSES.index(a) if a in CLASSES else None
    pred["A"].append(MERGE.get(a, a))
    conf["A"].append(float(soft(COS[i])[j]) if j is not None else None)
    fset = fits(i)
    if not fset:
        b, cb = "other", None
    else:
        cand = sorted(fset, key=lambda k: -COS[i, CLASSES.index(k)])
        b = cand[0]
        sub = soft(np.array([COS[i, CLASSES.index(k)] for k in cand]))
        cb = float(sub[0])
    pred["B"].append(b)
    conf["B"].append(cb)
    d = llm.get((c["action"], c["food"]))
    d = MERGE.get(d, d) if d else None
    pred["D"].append(d if d else "other")
    if len(fset) >= 2:
        nties += 1
        pred["C"].append(d if d in fset else b)
    else:
        pred["C"].append(b)


def score(arm, idx):
    p = [pred[arm][i] for i in idx]
    g = [calls[i]["gold"] for i in idx]
    lab = [(x, y) for x, y in zip(p, g) if x != "other"]
    prec = sum(x == y for x, y in lab) / max(len(lab), 1)
    k1 = [(x, y) for x, y in zip(p, g) if y != "other"]
    cov = sum(x == y for x, y in k1) / max(len(k1), 1)
    oth = [(x, y) for x, y in zip(p, g) if y == "other"]
    orec = sum(x == "other" for x, _ in oth) / max(len(oth), 1)
    return prec, cov, orec, macro_f1(list(zip(p, g))), len(lab)


def ece(arm, idx, bins=10):
    pts = [(conf[arm][i], pred[arm][i] == calls[i]["gold"]) for i in idx
           if pred[arm][i] != "other" and conf[arm][i] is not None]
    if not pts:
        return float("nan")
    e = 0.0
    for b in range(bins):
        sel = [(p, ok) for p, ok in pts if b / bins < p <= (b + 1) / bins or (b == 0 and p == 0)]
        if sel:
            e += len(sel) / len(pts) * abs(np.mean([p for p, _ in sel]) - np.mean([ok for _, ok in sel]))
    return e


def steps(arm, kind):
    by = collections.defaultdict(list)
    for i, c in enumerate(calls):
        if c["kind"] == kind:
            by[(c["v"], c["gi"])].append(i)
    hit = none = spur = 0
    for (v, gi), idx in by.items():
        labs = collections.Counter(pred[arm][i] for i in idx if pred[arm][i] != "other")
        if not labs:
            none += 1
        elif kind == "k1" and labs.most_common(1)[0][0] == calls[idx[0]]["gold"]:
            hit += 1
        if kind == "other" and labs and labs.most_common(1)[0][1] >= 2:
            spur += 1
    return hit, none, spur, len(by)


names = {"A": "A whole note, one cosine (τ LOVO)", "B": "B per channel (verb code + food)",
         "C": "C = B + local LLM tie-break", "D": "D local LLM alone (reference)"}
L = [f"# FU2 — matching K2 notes to K1 steps ({RUN}, {M})", "",
     f"Calls on dev steps without an error annotation: {len(clean_idx)} "
     f"(K1 steps {sum(c['kind'] == 'k1' for c in calls)}, `other` {sum(c['kind'] == 'other' for c in calls)}, "
     f"between {sum(c['kind'] == 'between' for c in calls)}). τ per held-out video: "
     f"{', '.join(f'{v} {t:.2f}' for v, t in tau_of.items())}. B has ≥ 2 fitting classes on {nties} calls. "
     f"LLM answers cached: {len(llm)} distinct notes.", "",
     "| Arm | precision of K1 labels | K1 labels given | coverage (K1-step calls right) | `other` recall | macro-F1 (8) | ECE |",
     "|---|---|---|---|---|---|---|"]
for k in "ABCD":
    pr, cv, orc, f1, n = score(k, clean_idx)
    e = ece(k, clean_idx) if k in conf else float("nan")
    L.append(f"| {names[k]} | {pr:.0%} | {n} | {cv:.0%} | {orc:.0%} | {f1:.2f} | "
             f"{'–' if np.isnan(e) else f'{e:.2f}'} |")
err_idx = [i for i, c in enumerate(calls) if c["kind"] == "error"]
L += ["", f"Error-annotated steps ({len(err_idx)} calls; gold = the intended step):", "",
      "| Arm | precision | coverage |", "|---|---|---|"]
for k in "ABCD":
    pr, cv, _, _, _ = score(k, err_idx)
    L.append(f"| {k} | {pr:.0%} | {cv:.0%} |")
L += ["", "Step level (K1 steps done right: the most frequent K1 label among the step's calls is the "
      "gold class; `other` steps: some K1 class on ≥ 2 calls):", "",
      "| Arm | K1 steps right | K1 steps with no K1 label | `other` steps with a spurious class |",
      "|---|---|---|---|"]
for k in "ABCD":
    h, nn, _, n = steps(k, "k1")
    _, _, sp, no = steps(k, "other")
    L.append(f"| {k} | {h} / {n} ({h / n:.0%}) | {nn} / {n} | {sp} / {no} ({sp / no:.0%}) |")
# confusion of the best-precision arm, K1-step calls
L += ["", "Confusions on calls without an error annotation (gold → predicted K1 class, top 12, arms B / D):", ""]
for k in "BD":
    cc = collections.Counter((calls[i]["gold"], pred[k][i]) for i in clean_idx
                             if pred[k][i] != calls[i]["gold"] and pred[k][i] != "other")
    L.append(f"- {k}: " + ", ".join(f"{g} → {p} {n}" for (g, p), n in cc.most_common(12)))
out = Path("results/fusion")
out.mkdir(parents=True, exist_ok=True)
(out / f"fu2_matching{'' if RUN == 'dev38_clean' else '_' + RUN}.md").write_text("\n".join(L) + "\n")
with open(out / f"fu2_pred_{RUN}.jsonl", "w") as f:  # per-call labels for FU3
    for i, c in enumerate(calls):
        f.write(json.dumps({k: c[k] for k in ("v", "t", "gi", "kind", "gold")} |
                           {k: pred[k][i] for k in "ABCD"}) + "\n")
print("\n".join(L))
