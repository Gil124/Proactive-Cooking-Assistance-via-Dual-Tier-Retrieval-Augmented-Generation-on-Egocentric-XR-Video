"""E168: do the retrieved looks tell a done recipe step from a really missing one? (k2/EXPERIMENTS.md E168). No API; Mac.

Negatives: the 18 recipe steps CaptainCook4D annotates as missing in the 14 dev videos (error_annotations.json, tag
"Missing Step"; really not done). Positives: E164's 17 gold-yes questions (the recipe's own steps the live log lacks; its
replies, same wording). For each negative, E164's procedure: the step text's 5 best 3 s windows by Qwen3-VL-Embedding
(E154's retrieval) and E133's question (wording E133_PROMPT); yes if any window says yes. Balanced accuracy over the 35
(yes for all: 50 % by construction); video bootstrap (10,000, seed 0) of the balanced accuracy.
Writes data/runs/e168_missing_probe{_pN}.json and results/understanding/e168_missing_probe{_pN}.md.
Usage: [E133_PROMPT=2|3] uv run python scripts/e168_missing_probe.py [--dry]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import clean, questions  # noqa: E402

RUNS = Path("data/runs")
SUF = r54.SUF
EXP = {"": "E168", "_p2": "E168b"}.get(SUF, "E168c")
OUT = RUNS / f"e168_missing_probe{SUF}.json"


def main(dry):
    E = json.load(open("data/datasets/captaincook4d/annotations/error_annotations.json"))
    neg = [{"qid": f"{r['recording_id']}|miss|{clean(st['description'])}", "video": r["recording_id"], "step": clean(st["description"])}
           for r in E if r["recording_id"] in DEV for st in r["step_annotations"]
           if any("Missing" in (e.get("tag", "") + e.get("description", "")) for e in st.get("errors", []) or [])]
    pos_said = json.loads((RUNS / f"e164_presence_retrieve{SUF}.json").read_text())
    gold = {q["qid"]: q["gold"] for q in questions("dev")}
    pos = [{"qid": k, "video": k.split("/")[0]} for k in pos_said if gold[k] == "yes"]
    wins = r54.retrieved(neg, {n["qid"]: n["step"] for n in neg}, False)
    print(len(neg), "missing steps (negatives);", len(pos), "positives (E164's gold yes);", 5 * len(neg), "looks", flush=True)
    if dry:
        return
    said = json.loads(OUT.read_text()) if OUT.exists() else {}
    from k2_bench.models import load_model
    m = load_model("qwen35_4b_mlx4", "mps")
    for v in DEV:
        vn = [n for n in neg if n["video"] == v and n["qid"] not in said]
        if not vn:
            continue
        fr = frames(v, {w for n in vn for w in wins[n["qid"]]})
        for n in vn:
            got = []
            for w in wins[n["qid"]]:
                p = m._template(m.processor, m.config, r54.ASK.format(step=n["step"]), num_images=3, enable_thinking=False)
                out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                got.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
            said[n["qid"]] = got
        OUT.write_text(json.dumps(said, indent=1))
        print(v, len(vn), "missing steps looked for", flush=True)
    yes = lambda g: any(s.lower().startswith("yes") for s in g)  # noqa: E731
    items = [(p["video"], 1, yes(pos_said[p["qid"]])) for p in pos] + [(n["video"], 0, yes(said[n["qid"]])) for n in neg]

    def bal(rows):
        tp = [y for _, g, y in rows if g == 1]
        tn = [not y for _, g, y in rows if g == 0]
        return (np.mean(tp) + np.mean(tn)) / 2 if tp and tn else np.nan
    vids = sorted({v for v, _, _ in items})
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    bs = np.array([bal([r for v in p for r in items if r[0] == v]) for p in picks])
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    b = bal(items)
    tpr = np.mean([y for _, g, y in items if g == 1])
    fpr = np.mean([y for _, g, y in items if g == 0])
    L = [f"# {EXP} — do the retrieved looks tell a done recipe step from a missing one?", "",
         f"{len(pos)} done steps (E164's gold-yes presence questions) and {len(neg)} steps annotated as missing; yes if any of the "
         "step's 5 retrieved windows gets a yes. Objective (annotations).", "",
         "| Measure | value |", "|---|---|", f"| yes on done steps | {tpr:.0%} |", f"| yes on missing steps | {fpr:.0%} |",
         f"| balanced accuracy (yes for all: 50 %) | {b:.1%} ({lo:.1%} … {hi:.1%}; 95 % interval, videos resampled) |", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E168' else '; E168’s'}): the looks discriminate if the balanced accuracy is "
         f"≥ 70 % with the interval's lower end > 50 %: {'met' if b >= 0.7 and lo > 0.5 else 'not met'}."]
    Path(f"results/understanding/e168_missing_probe{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
