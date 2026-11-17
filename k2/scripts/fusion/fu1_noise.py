"""FU1: K2 as a noisy sensor for Fusion (Notes/22 §4). No model, no API.

Each VLM call of a K2 run (Food + Action lines, before merging) is turned into K1 evidence by
code: the set of K1 action classes its verb family + food words are compatible with (table
below; verb families as scripts/e31_recall.py). Against the gold step at the call's time:
- support: the gold step's class is in the evidence;
- contradict: evidence names only other K1 classes (what a naive Fusion would read as "the cook
  is doing a different K1 step");
- silent: no K1 evidence (holding, other foods, "none visible").
Measured on correctly executed K1 steps, on `other` steps (K1 does not know them: any K1
evidence there is spurious) and on steps with an error annotation. Persistence: P(contradict |
previous call contradicted) vs the base rate, within the same gold step, and run lengths.
Replay: the real contradiction stream of the 5 clean dev videos through raw / k-of-n / CUSUM
rules (as scripts/fusion/fa_sim.py), spurious firings per 10 min.
Writes results/fusion/fu1_noise.md. Usage: uv run python scripts/fusion/fu1_noise.py [run]
"""
import collections
import csv
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import families, stem  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN = sys.argv[1] if len(sys.argv) > 1 else "dev38_clean"
M = "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
EGG = {"egg", "yolk", "omelet", "omelette", "scrambl", "batter", "mixture"}
# K1 class -> (verb families, required food stems; None = any)
K1 = {
    "crack": ({"crack"}, EGG),
    "mix_eggs": ({"mix"}, EGG),
    "season": ({"add"}, {"salt", "pepper"}),
    "heat_fat": ({"heat", "add"}, {"oil", "butter"}),
    "eggs_into_pan": ({"add"}, EGG),
    "cook": ({"heat", "mix"}, EGG),
    "plate": ({"add", "take"}, {"plate", "garnish", "cilantro"} | EGG),
}


def food_stems(text):
    return {stem(w) for w in re.findall(r"[a-zA-Z]+", text.lower())} | \
        {w for w in EGG if w in text.lower()}


def evidence(action, food):
    fam = families(action)
    fs = food_stems(action + " " + food)
    return {c for c, (vf, need) in K1.items() if fam & vf and (need is None or fs & need)}


gold = collections.defaultdict(list)
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["label"],
                                    r["source_label"]))
err = collections.defaultdict(list)
for r in csv.DictReader(open(D / "errors.csv")):
    if r["video_id"] in DEV and r["t_start"] != "-1.000":
        err[r["video_id"]].append((float(r["t_start"]), float(r["t_end"])))
err_steps = {(r["video_id"], r["step"]) for r in csv.DictReader(open(D / "errors.csv"))}
clean_videos = [v for v in DEV if not any(r["video_id"] == v for r in csv.DictReader(open(D / "errors.csv")))]

rows = []  # (video, t, step index, kind, outcome)
for v in DEV:
    for r in map(json.loads, open(RUNS / RUN / M / f"{v}.jsonl")):
        if not (r.get("called") and r.get("obs")):
            continue
        tx = r["obs"].get("text") or {}
        t = r["t"]
        g = [(i, s) for i, s in enumerate(gold[v]) if s[0] <= t < s[1]]
        if not g:
            kind, gi, cls = "between", None, None
        else:
            gi, s = g[0]
            cls = s[2]
            bad = (v, s[3]) in err_steps or any(a <= t <= b for a, b in err[v])
            kind = "error" if bad else ("other" if cls == "other" else "k1")
        ev = evidence(tx.get("action", ""), tx.get("food", ""))
        if not ev:
            out = "silent"
        elif cls in ev:
            out = "support"
        else:
            out = "contradict"
        rows.append((v, t, gi, kind, out))

by = collections.defaultdict(collections.Counter)
for v, t, gi, kind, out in rows:
    by[kind][out] += 1


def share(c, k):
    n = sum(c.values())
    return f"{c[k] / n:.0%}" if n else "–"


# persistence within the same gold step (k1 + other), consecutive calls
pairs = collections.Counter()
runs = []
for v in DEV:
    seq = [(gi, kind, out) for vv, t, gi, kind, out in rows if vv == v]
    cur = 0
    for (g0, k0, o0), (g1, k1, o1) in zip(seq, seq[1:]):
        if g0 is None or g0 != g1 or k0 not in ("k1", "other"):
            continue
        pairs[(o0 == "contradict" or (k0 == "other" and o0 != "silent"),
               o1 == "contradict" or (k1 == "other" and o1 != "silent"))] += 1
    for gi, kind, out in seq:
        bad = out == "contradict" or (kind == "other" and out != "silent")
        if bad:
            cur += 1
        elif cur:
            runs.append(cur)
            cur = 0
    if cur:
        runs.append(cur)
base = (pairs[(True, True)] + pairs[(False, True)]) / max(sum(pairs.values()), 1)
stick = pairs[(True, True)] / max(pairs[(True, True)] + pairs[(True, False)], 1)
rl = collections.Counter(min(x, 5) for x in runs)


# replay on clean videos: a "spurious conflict" call = K1 evidence against the gold step
def fires_kofn(x, k, n, cool=15):
    cnt, last = 0, -10 ** 9
    for i in range(len(x)):
        if i - last >= cool and sum(x[max(0, i - n + 1):i + 1]) >= k:
            cnt, last = cnt + 1, i
    return cnt


def fires_cusum(x, q0, q1=0.6, h=3.5, cool=15):
    lc, la = math.log(q1 / q0), math.log((1 - q1) / (1 - q0))
    S, cnt, last = 0.0, 0, -10 ** 9
    for i, b in enumerate(x):
        S = max(0.0, S + (lc if b else la))
        if S >= h and i - last >= cool:
            cnt, last, S = cnt + 1, i, 0.0
    return cnt


streams, minutes = [], 0.0
for v in clean_videos:
    seq = [(t, kind, out) for vv, t, gi, kind, out in rows if vv == v]
    streams.append([out == "contradict" or (kind == "other" and out != "silent")
                    for t, kind, out in seq])
    minutes += (seq[-1][0] - seq[0][0]) / 60
q0 = sum(map(sum, streams)) / max(sum(map(len, streams)), 1)
rules = {"raw (every such call)": lambda x: sum(x),
         "2 of 3": lambda x: fires_kofn(x, 2, 3),
         "3 in a row": lambda x: fires_kofn(x, 3, 3),
         "3 of 4": lambda x: fires_kofn(x, 3, 4),
         "4 of 5": lambda x: fires_kofn(x, 4, 5),
         "CUSUM h = 3.5 (q1 = 0.6)": lambda x: fires_cusum(x, max(q0, 1e-3))}

L = [f"# FU1 — K2 as a noisy sensor for Fusion ({RUN}, {M})", "",
     "Each VLM call's Action + Food lines → the K1 action classes they are compatible with (code, "
     "`scripts/fusion/fu1_noise.py`), compared with the gold step at that time. Dev split only.", "",
     "| Calls during | n | support | contradict (other K1 class) | silent |", "|---|---|---|---|---|"]
names = {"k1": "K1 steps done right", "other": "`other` steps (K1 does not know them)",
         "error": "steps with an error annotation", "between": "between gold steps"}
for k in ("k1", "other", "error", "between"):
    c = by[k]
    L.append(f"| {names[k]} | {sum(c.values())} | {share(c, 'support')} | {share(c, 'contradict')} | {share(c, 'silent')} |")
L += ["", "For `other` and between-step calls every K1 evidence is spurious (`contradict`; `support` is "
      "impossible since the gold class is not a K1 class).", "",
      f"**Persistence** (consecutive calls in the same gold step, spurious = contradict, or any K1 "
      f"evidence in an `other` step): base rate {base:.0%}, P(spurious | previous spurious) "
      f"**{stick:.0%}** over {sum(pairs.values())} pairs. Run lengths (calls): " +
      ", ".join(f"{k if k < 5 else '5+'}: {rl[k]}" for k in sorted(rl)), "",
      f"**Replay on the 5 clean dev videos** ({', '.join(clean_videos)}; {minutes:.0f} min; "
      f"spurious share q0 = {q0:.1%} of calls; 60 s cooldown for the rules):", "",
      "| Rule | Spurious conflicts | per 10 min |", "|---|---|---|"]
for name, f in rules.items():
    n = sum(f(x) for x in streams)
    L.append(f"| {name} | {n} | {n / minutes * 10:.2f} |")
out = Path("results/fusion")
out.mkdir(parents=True, exist_ok=True)
(out / f"fu1_noise{'' if RUN == 'dev38_clean' else '_' + RUN}.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
