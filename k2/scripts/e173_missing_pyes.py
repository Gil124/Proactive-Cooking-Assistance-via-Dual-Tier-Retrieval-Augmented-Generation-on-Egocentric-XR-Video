"""E173: done vs annotated-missing recipe steps (E168's test), the looks scored by first-token P(yes) (k2/EXPERIMENTS.md
E173). No API; Mac (MLX). After T211, as E172.

E168's 35 items: 17 done steps (E164's gold-yes presence questions) and 18 steps CaptainCook4D annotates as missing.
For each, the same 5 retrieved 3 s windows (Qwen3-VL-Embedding, E154's retrieval) and E133's question (E133_PROMPT);
here the 4B's first-token P(yes) (e172_error_pyes.p_yes) on each window, the item's score the maximum over its 5. Per
video, the threshold maximising balanced accuracy on the other videos' items (ties: nearest 0.5); done if score ≥ it.
Balanced accuracy over the 35; video bootstrap (10,000, seed 0), as E168. Reported, not tested: AUROC, the 0.5 threshold.
`--stub`: P = 1 / 0 from E164's / E168's stored text replies (must reproduce E168). `--dry`: counts.
Writes data/runs/e173_missing_pyes{_pN}.json and results/understanding/e173_missing_pyes{_pN}.md.
Usage: [E133_PROMPT=2|3] uv run python scripts/e173_missing_pyes.py [--dry | --stub]
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
import e154_when_retrieve as r54  # noqa: E402
from e106_v4 import DEV  # noqa: E402
from e107_error_look import frames  # noqa: E402
from e172_error_pyes import NO, YES, auroc, ids, p_yes, threshold  # noqa: E402
from k2_bench.understanding import clean, questions  # noqa: E402

RUNS = Path("data/runs")
SUF = r54.SUF
EXP = {"": "E173", "_p2": "E173b"}.get(SUF, "E173c")
OUT = RUNS / f"e173_missing_pyes{SUF}.json"


def items():
    E = json.load(open("data/datasets/captaincook4d/annotations/error_annotations.json"))
    neg = [{"qid": f"{r['recording_id']}|miss|{clean(st['description'])}", "video": r["recording_id"], "step": clean(st["description"]), "gold": "no"}
           for r in E if r["recording_id"] in DEV for st in r["step_annotations"]
           if any("Missing" in (e.get("tag", "") + e.get("description", "")) for e in st.get("errors", []) or [])]
    pos_said = json.loads((RUNS / f"e164_presence_retrieve{SUF}.json").read_text())
    qs = {q["qid"]: q for q in questions("dev")}
    pos = [{"qid": k, "video": qs[k]["video"], "step": re.search(r'"(.+)"', qs[k]["question"])[1], "gold": "yes"}
           for k in pos_said if qs[k]["gold"] == "yes"]
    return pos, neg


def main(dry, stub):
    pos, neg = items()
    its = pos + neg
    wins = r54.retrieved(its, {i["qid"]: i["step"] for i in its}, False)
    print(len(pos), "done,", len(neg), "missing;", 5 * len(its), "looks", flush=True)
    if dry:
        return
    if stub:
        txt = {**json.loads((RUNS / f"e164_presence_retrieve{SUF}.json").read_text()),
               **json.loads((RUNS / f"e168_missing_probe{SUF}.json").read_text())}
        got = {i["qid"]: [float(s.lower().startswith("yes")) for s in txt[i["qid"]]] for i in its}
    else:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        tok = getattr(m.processor, "tokenizer", m.processor)
        yi, ni = ids(tok, YES), ids(tok, NO)
        got = json.loads(OUT.read_text()) if OUT.exists() else {}
        mass = []
        for v in DEV:
            vi = [i for i in its if i["video"] == v and i["qid"] not in got]
            if not vi:
                continue
            fr = frames(v, {w for i in vi for w in wins[i["qid"]]})
            for i in vi:
                ps = []
                for w in wins[i["qid"]]:
                    pr = m._template(m.processor, m.config, r54.ASK.format(step=i["step"]), num_images=3, enable_thinking=False)
                    p, ms, _ = p_yes(m, pr, fr[w], yi, ni)
                    ps.append(p)
                    mass.append(ms)
                got[i["qid"]] = ps
            OUT.write_text(json.dumps(got, indent=1))
            print(v, len(vi), "items scored", flush=True)
        print("mean yes + no mass", np.mean(mass) if mass else "n/a", flush=True)
    sc = {i["qid"]: max(got[i["qid"]]) for i in its}
    vids = sorted({i["video"] for i in its})
    th = {v: threshold([i for i in its if i["video"] != v], sc) for v in vids}
    pred = {i["qid"]: sc[i["qid"]] >= th[i["video"]] for i in its}
    half = {i["qid"]: sc[i["qid"]] >= 0.5 for i in its}

    def bal(rows, pr):
        tp = [pr[i["qid"]] for i in rows if i["gold"] == "yes"]
        tn = [not pr[i["qid"]] for i in rows if i["gold"] == "no"]
        return (np.mean(tp) + np.mean(tn)) / 2 if tp and tn else np.nan
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    lo, hi = np.nanpercentile([bal([i for v in p for i in its if i["video"] == v], pred) for p in picks], [2.5, 97.5])
    b = bal(its, pred)
    L = [f"# {EXP} — done vs annotated-missing recipe steps, the retrieved looks scored by first-token P(yes)" + (" (STUB: P from the text)" if stub else ""), "",
         f"{len(pos)} done steps and {len(neg)} annotated missing (E168's items); score = max P(yes) over the 5 retrieved windows; threshold "
         f"chosen on the other videos ({min(th.values()):.3f} … {max(th.values()):.3f}). Objective (annotations). AUROC {auroc(its, sc):.3f}.", "",
         "| Measure | value |", "|---|---|",
         f"| done called done | {np.mean([pred[i['qid']] for i in pos]):.0%} |", f"| missing called done | {np.mean([pred[i['qid']] for i in neg]):.0%} |",
         f"| balanced accuracy, held-out threshold | {b:.1%} ({lo:.1%} … {hi:.1%}; 95 % interval, videos resampled) |",
         f"| balanced accuracy, P(yes) ≥ 0.5 (reported) | {bal(its, half):.1%} |", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before{'' if EXP == 'E173' else '; E173’s'}): P(yes) discriminates if the balanced accuracy is ≥ 70 % "
         f"with the interval's lower end > 50 %: {'met' if b >= 0.7 and lo > 0.5 else 'not met'}."]
    if not stub:
        Path(f"results/understanding/e173_missing_pyes{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
