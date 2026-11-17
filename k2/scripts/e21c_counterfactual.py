"""E21c against the author's audit (no VLM, no API).

Replays dev21n (arm B rules, so the menus match what the model saw) and asks, at each sighting the
author labelled in data/author/anchor_dev21n.json, whether E21c's storage rule (a storage thing
links only with a shared colour / material or within 10 s) would have kept that link.
Prints the disagreements and {label: [kept, blocked]}.
Usage: uv run python scripts/e21c_counterfactual.py
"""
import json, sys
sys.path.insert(0, "src")
from k2_bench.anchor import Registry, parse_thing, head_noun, attrs_of, STORAGE, SIZES
lab = json.load(open("data/author/anchor_dev21n.json"))
M = "qwen35_4b_mlx4"
res = {"same": [0, 0], "different": [0, 0]}  # [kept, blocked]
for vid in ("22_137", "16_44", "22_26"):
    reg = Registry(menu_state=False)
    strict = Registry(menu_state=False, storage_strict=True)
    for line in open(f"data/runs/dev21n/{M}/{vid}.jsonl"):
        r = json.loads(line)
        txt = (r.get("obs") or {}).get("text") or {}
        if not r.get("called") or "thing" not in txt:
            continue
        t = r["t"]
        reg.menu(t)
        before = {e.id: (e.last_t, set(e.attrs)) for e in reg.entries}
        e = reg.update(t, txt["thing"])
        if not e:
            continue
        key = next((k for k in lab if k.startswith(f"{vid}|{e.id}|") and abs(float(k.split("|")[2]) - t) < 0.6), None)
        if not key or lab[key] not in res or e.id not in before:
            continue
        kind, k2, state, name = parse_thing(txt["thing"])
        attrs = (head_noun(name)[1] if name else set()) | attrs_of(state)
        last_t, eattrs = before[e.id]
        ok = e.head not in STORAGE or bool((eattrs - SIZES) & (attrs - SIZES)) or t - last_t <= 10
        res[lab[key]][0 if ok else 1] += 1
        if (lab[key] == "same") != ok:
            print(vid, e.id, t, lab[key], "kept" if ok else "BLOCKED", "|", txt["thing"], "| entry attrs", eattrs, "gap", round(t - last_t, 1))
print(res)
