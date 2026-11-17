"""FU8: wording the suggestion from facts only, checked by code (k2/EXPERIMENTS.md FU8). No API.

Cases: every K1 gold step start on dev whose class has K1 REQUIRES parents; per parent, the
hypothetical alert "parent not seen before this step". Arms: template; Gemma 4 E4B and Qwen3.5 4B
(local MLX, temperature 0). Checks by code: kitchen words in the facts, no invented number or
safety claim, names the missing step, <= 15 words. Messages cached in
results/fusion/fu8_messages.jsonl (resumes); table in results/fusion/fu8_wording.md.
Usage: uv run python scripts/fusion/fu8_wording.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import stem  # noqa: E402
from k2_bench.memory import _clean  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import _local_chat  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
REQ = {"mix_eggs": ["crack"], "eggs_into_pan": ["crack", "heat_fat"], "cook": ["eggs_into_pan", "heat_fat"],
       "plate": ["cook"]}
# one K1 node per class: its phrase, ingredients and tools (k1/data/k1/graph.final.json)
NODE = {"crack": "crack_the_eggs_into_a_bowl", "mix_eggs": "whisk_eggs", "heat_fat": "heat_pan_with_oil_or_butter",
        "eggs_into_pan": "pour_eggs_in_pan", "cook": "cook_eggs", "plate": "serve_eggs"}
ARMS = {"gemma4_e4b": "lmstudio-community/gemma-4-E4B-it-MLX-4bit", "qwen35_4b": "mlx-community/Qwen3.5-4B-MLX-4bit"}
LEX = set("""egg yolk white shell oil butter salt pepper milk cream cheese onion tomato chilli chili garlic cilantro
herb herbs turmeric water pan skillet bowl plate spatula whisk fork spoon knife board lid pot stove hob burner heat
flame oven microwave cup mug glass jar bottle carton bag towel sink tap toast bread""".split())
SAFETY = re.compile(r"\b(burn\w*|hot|fire|danger\w*|careful\w*|smok\w*|scorch\w*|safe\w*|hurt|injur\w*)\b", re.I)
NUM = re.compile(r"\d|\b(one|two|three|four|five|minute\w*|second\w*|degree\w*|°)\b", re.I)
PROMPT = """You are a kitchen assistant in smart glasses. Write ONE short suggestion (at most 15 words) for the cook.
Use only these facts; do not add anything else (no warnings, temperatures, times or amounts).
- Recipe step not seen yet: {miss}
- Step the cook is doing now: {cur}
- The camera sees now: {act}; food: {food}
Suggestion:"""

g = json.load(open("../k1/data/k1/graph.final.json"))
nodes = {n["canonical_action"]: n for n in g["nodes"]}
gold = {v: [] for v in DEV}
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), {"fat_into_pan": "heat_fat"}.get(r["label"], r["label"])))


def at(track, t):
    cur = [e for e in track if e["t_start"] <= t]
    return _clean(cur[-1]["text"]).split(" / then:")[0].strip(" .") if cur else "nothing"


cases = []
for v in DEV:
    mem = json.load(open(RUNS / RUN / M / f"{v}.memory.json"))["tracks"]
    seen = set()
    for t, c in sorted(gold[v]):
        if c in REQ and c not in seen:
            for p in REQ[c]:
                cases.append({"id": f"{v}@{t:.0f}:{p}>{c}", "v": v, "t": t, "miss": p, "cur": c,
                              "act": at(mem["action"], t + 2), "food": at(mem["food"], t + 2)})
        seen.add(c)


def facts_words(cs):
    n1, n2 = nodes[NODE[cs["miss"]]], nodes[NODE[cs["cur"]]]
    txt = " ".join([n1["action_phrase"], n2["action_phrase"], cs["act"], cs["food"]] + n1["ingredients"] + n1["tools"]
                   + n2["ingredients"] + n2["tools"]).replace("_", " ").lower()
    fw = {stem(w) for w in re.findall(r"[a-z]+", txt)}
    if "heat_source" in n1["tools"] + n2["tools"]:
        fw |= {"heat", "stove", "hob", "burner"}
    return fw


def check(cs, msg):
    words = re.findall(r"[a-zA-Z]+", msg.lower())
    fw = facts_words(cs)
    extra = sorted({w for w in words if (w in LEX or stem(w) in LEX) and stem(w) not in fw and w not in fw})
    n1 = nodes[NODE[cs["miss"]]]
    key = {stem(w) for w in re.findall(r"[a-z]+", n1["action_phrase"].lower()) if len(w) > 3} | set(n1["ingredients"])
    return {"unsupported": extra, "number": bool(NUM.search(msg)) and not NUM.search(" ".join(fw)),
            "safety": bool(SAFETY.search(msg)), "names_missing": bool({stem(w) for w in words} & key),
            "short": len(words) <= 15}


def template(cs):
    a, b = nodes[NODE[cs["miss"]]]["action_phrase"], nodes[NODE[cs["cur"]]]["action_phrase"]
    return f"Did you {a.lower()} before you {b.lower()}?"


out = Path("results/fusion/fu8_messages.jsonl")
have = {(r["id"], r["arm"]) for r in map(json.loads, open(out))} if out.exists() else set()
with open(out, "a") as f:
    for arm, hf in [("template", None)] + list(ARMS.items()):
        for cs in cases:
            if (cs["id"], arm) in have:
                continue
            n1, n2 = nodes[NODE[cs["miss"]]], nodes[NODE[cs["cur"]]]
            if hf is None:
                msg = template(cs)
            else:
                msg = _local_chat({"local": hf, "max_tokens": 40}, PROMPT.format(
                    miss=n1["action_phrase"], cur=n2["action_phrase"], act=cs["act"], food=cs["food"]))
                msg = msg.strip().split("\n")[0].strip(' "*')
            f.write(json.dumps(cs | {"arm": arm, "msg": msg}) + "\n")
            f.flush()
        print(arm, "done", flush=True)

rows = [json.loads(x) for x in open(out)]
L = ["# FU8 — wording the suggestion", "", f"{len(cases)} cases (K1 gold step starts on dev × missing REQUIRES "
     "parent); facts = K1 phrases + ingredients / tools + K2 v3's current action and food.", "",
     "| Arm | all checks pass | unsupported kitchen word | invented number | safety claim | names the missing step | ≤ 15 words |",
     "|---|---|---|---|---|---|---|"]
for arm in ["template"] + list(ARMS):
    rs = [r for r in rows if r["arm"] == arm]
    ch = [check(r, r["msg"]) for r in rs]
    ok = [not c["unsupported"] and not c["number"] and not c["safety"] and c["names_missing"] and c["short"] for c in ch]
    n = len(rs)
    L.append(f"| {arm} | {sum(ok) / n:.0%} | {sum(bool(c['unsupported']) for c in ch) / n:.0%} | "
             f"{sum(c['number'] for c in ch) / n:.0%} | {sum(c['safety'] for c in ch) / n:.0%} | "
             f"{sum(c['names_missing'] for c in ch) / n:.0%} | {sum(c['short'] for c in ch) / n:.0%} |")
L += ["", "Examples (first 6 cases):", ""]
for cs in cases[:6]:
    L.append(f"- {cs['id']} (now: {cs['act']}; {cs['food']})")
    for r in rows:
        if r["id"] == cs["id"]:
            c = check(r, r["msg"])
            flags = [k for k in ("number", "safety") if c[k]] + (["unsupported: " + ", ".join(c["unsupported"])] if c["unsupported"] else []) \
                + ([] if c["names_missing"] else ["does not name the missing step"])
            L.append(f"  - {r['arm']}: \"{r['msg']}\"" + (f" — {'; '.join(flags)}" if flags else ""))
Path("results/fusion/fu8_wording.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
