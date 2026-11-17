"""E33: the known item list a user would set up (author decision 2026-11-14, AUTHOR_REVIEW §8).

Per CaptainCook4D recipe: the foods and tools named in its step descriptions (curated word list
below) plus common tools any kitchen has. This is recipe knowledge, an exception to "K2 knows no
recipe" allowed only inside E33. Grown lists add other recipes' items as distractors (fixed seed),
shuffled so the own items are not first. Writes data/e33_item_lists.json:
{video: {"own": [...], "k30": [...], "k60": [...], "k120": [...]}} for the dev videos.
Usage: uv run python scripts/e33_item_lists.py
"""
import json
import random
import re
from pathlib import Path

PHRASES = ["cutting board", "frying pan", "olive oil", "black pepper", "green chilli",
           "wooden spoon", "soy sauce", "bell pepper", "maple syrup", "baking soda",
           "sesame seeds", "sour cream", "cherry tomato", "english muffin", "paper towel",
           "zip bag", "coffee grounds", "chili powder", "garam masala", "cream cheese"]
WORDS = """avocado baguette banana basil batter beans blender board bowl bread broccoli butter
cake carrot cheddar cheese chilli chocolate cilantro cinnamon clove coffee corn cornstarch
cucumber cumin cup curd dish dripper egg filter flour fork garlic ginger herbs honey jar kettle
knife lettuce lid lime marinara mayonnaise meatballs microwave milk mixer mozzarella mug
mushroom mustard noodles oil omelette onion oregano pan parmesan peeler plate platter powder
ramekin ramen salsa salt sauce scallion scissors shallot sieve skillet spatula spiralizer spoon
sriracha strawberry sugar syrup tea toast tofu tomato tongs toothpick tortilla towel tuna
turmeric vanilla vinegar water whisk zucchini""".split()
COMMON = ["knife", "cutting board", "frying pan", "bowl", "spoon", "spatula", "plate",
          "stove", "fridge", "sink", "cupboard", "drawer", "paper towel", "phone"]


def items_of(steps):
    text = " ".join(s.split("-", 1)[-1].lower() for s in steps)
    out = [p for p in PHRASES if p in text]
    for w in re.findall(r"[a-z]+", text):
        base = w[:-2] if w.endswith("es") and w[:-2] in WORDS else w[:-1] if w.endswith("s") and w[:-1] in WORDS else w
        if base in WORDS and not any(base in p for p in out):
            out.append(base)
    return list(dict.fromkeys(out))


d = json.loads(Path("data/datasets/captaincook4d/annotations/complete_step_annotations.json").read_text())
recipes = {}
for r in d.values():
    recipes.setdefault(r["activity_id"], set()).update(s["description"] for s in r["steps"])
rec_items = {a: items_of(sorted(s)) for a, s in recipes.items()}
pool = sorted({i for its in rec_items.values() for i in its} | set(COMMON))
videos = json.loads(Path("data/runs/dev06b/meta.json").read_text())["videos"]
out = {}
for vid in videos:
    a = int(vid.split("_")[0])
    own = list(dict.fromkeys(rec_items[a] + COMMON))
    others = [i for i in pool if i not in own]
    rng = random.Random(a)
    rng.shuffle(others)
    entry = {"own": sorted(own)}
    for k in (60, 120):
        lst = own + others[: max(0, k - len(own))]
        rng2 = random.Random(k)
        lst = sorted(lst, key=lambda _: rng2.random())
        entry[f"k{k}"] = lst
    out[vid] = entry
Path("data/e33_item_lists.json").write_text(json.dumps(out, indent=1))
for a in (16, 22):
    v = next(v for v in videos if v.startswith(f"{a}_"))
    print(a, len(out[v]["own"]), out[v]["own"])
print("pool", len(pool), "k120 sizes", {v: len(e["k120"]) for v, e in list(out.items())[:2]})
