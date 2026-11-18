"""FU10b: does the fixed reader understand more with the recipe? (k2/EXPERIMENTS.md FU10b). No API.

Reader: K2_READER=local:<hf id> (E29), K2 v3's log (dev38_clean, segments). Conditions: (i) log only,
(ii) log + the recipe's step list, (iii) + ingredients / utensils. Questions: the frozen 618 + recipe
errors (order errors, missing steps from errors.csv, one decoy each), all in one prompt per video.
Writes results/fusion/fu10b_reader.md; answers cached in data/runs/dev38_clean/<model>/{v}.fu10b_{cond}{slug}.json.
Usage: K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run python scripts/fusion/fu10b_reader.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import stem  # noqa: E402
from k2_bench import segments, understanding as U  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
D = Path("data/datasets/captaincook4d")
TG = {"16": "scrambledeggs", "22": "herbomeletwithfriedtomatoes"}
NAME = {"16": "Scrambled Eggs", "22": "Herb Omelet with Fried Tomatoes"}
UTENSILS = set("""pan skillet bowl plate spatula spoon whisk fork knife board lid pot stove hob burner
cup mug glass jar bottle microwave oven towel sink tap ramekin""".split())  # as FU10a
QFILE = Path("results/fusion/fu10b_recipe_questions.jsonl")
CONDS = ("log", "steps", "lists")
# (iii) lists: read by hand off the task graph's own step texts (the dataset ships no ingredient list)
INGREDIENTS = {"16": "eggs, milk, salt, oil, onion, garlic, green chilli, tomato, turmeric, cilantro",
               "22": "egg, black pepper, cilantro, oil, tomato"}


def recipe_block(rid, cond):
    g = json.load(open(D / "annotations" / "task_graphs" / f"{TG[rid]}.json"))
    steps = [v for v in g["steps"].values() if v not in ("START", "END")]
    rows = [f"RECIPE: {NAME[rid]} — the plan the person was meant to follow. It is NOT evidence that "
            "any step was done; only the LOG says what happened. Steps (any order the recipe allows):"]
    rows += [f"- {U.clean(s)}" for s in steps]
    if cond == "lists":
        txt = {stem(w) for s in steps for w in re.findall(r"[a-zA-Z]+", s.lower())}
        tools = sorted({u for u in UTENSILS if u in txt or stem(u) in txt})
        rows += [f"Ingredients: {INGREDIENTS[rid]}", f"Utensils: {', '.join(tools)}"]
    return "\n".join(rows)


def recipe_questions():
    if QFILE.exists():
        return [json.loads(x) for x in open(QFILE)]
    rng = np.random.default_rng(0)
    gold, errs = segments.load(), U._errors()
    vids = U.load_config("splits")["captaincook4d"]["dev"]
    qs = []
    for v in vids:
        done = {s["source_label"] for s in gold.get(v, [])}
        bad = {e["step"] for e in errs.get(v, [])}
        for tag, ask in (("Order Error", 'Was "{s}" done out of the recipe\'s order? Answer yes or no.'),
                         ("Missing Step", 'Did the person skip "{s}" (in the recipe, never done)? Answer yes or no.')):
            mine = [e["step"] for e in errs.get(v, []) if e["tag"] == tag]
            mine = list(dict.fromkeys(mine))[:6] if tag == "Order Error" else list(dict.fromkeys(mine))
            pool = sorted({e["step"] for u, es in errs.items() if u != v and u.split("_")[0] == v.split("_")[0]
                           for e in es if e["tag"] == tag} & (done - bad))
            for k, s in enumerate(mine):
                qs.append({"qid": f"{v}/recipe_error/{len(qs)}", "video": v, "type": "recipe_error",
                           "question": ask.format(s=U.clean(s)), "gold": "yes", "tag": tag})
                if pool:
                    d = pool[int(rng.integers(len(pool)))]
                    qs.append({"qid": f"{v}/recipe_error/{len(qs)}", "video": v, "type": "recipe_error",
                               "question": ask.format(s=U.clean(d)), "gold": "no", "tag": tag})
    QFILE.write_text("".join(json.dumps(q) + "\n" for q in qs))
    return qs


def answer(v, cond, qs):
    cfg = U._cfg()
    md = RUNS / RUN / M
    out = md / f"{v}.fu10b_{cond}{cfg.get('slug', '')}.json"
    tag = {"q": U._qhash(qs), "model": cfg["model"], "cond": cond}
    if out.exists() and json.loads(out.read_text()).get("tag") == tag:
        return json.loads(out.read_text())
    log = U.memory_text(json.loads((md / f"{v}.memory.json").read_text()))
    if cond != "log":
        log = recipe_block(v.split("_")[0], cond) + "\n\n" + log
    qtext = "\n".join(f"{q['qid']}: {q['question']}" for q in qs)
    raw = U._chat(U.READER.format(log=log, questions=qtext))
    answers = {a.get("qid"): a for a in U.parse_json_list(raw)}
    now = [q for q in qs if q["type"] == "now"]
    items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {answers.get(q['qid'], {}).get('answer', 'unknown')}"
                      for q in now)
    judged = {j.get("qid"): j for j in U.parse_json_list(U._chat(U.JUDGE.format(items=items)))} if now else {}
    r = {"tag": tag, "answers": answers, "judged": judged, "raw_reader": raw}
    out.write_text(json.dumps(r, indent=1))
    print(v, cond, len(answers), "answers", flush=True)
    return r


def main():
    base, rq = U.questions("dev"), recipe_questions()
    vids = sorted({q["video"] for q in base})
    L = ["# FU10b — the reader with the recipe (K2 v3 log, local reader)", "",
         f"Reader `{U._cfg()['model']}`; {len(base)} standard questions + {len(rq)} recipe-error questions "
         f"({sum(q['gold'] == 'yes' for q in rq)} real). K2 v3 standard run (no recipe questions): 46 %.", "",
         "| Condition | understanding | now | when ≤ 10 s | order | presence | presence false-yes | error | "
         "recipe errors (balanced) | order err. yes / no right | missing yes / no right |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for cond in CONDS:
        res = {v: answer(v, cond, [q for q in base + rq if q["video"] == v]) for v in vids}
        s = U.summarise(base, res)
        ci = U.bootstrap(base, res)
        sc = {}
        for q in rq:
            sc.setdefault((q["tag"], q["gold"]), []).append(U.score_one(q, res[q["video"]]["answers"].get(q["qid"]), None))
        m = lambda t, g: np.mean(sc.get((t, g), [np.nan]))
        bal = np.nanmean([np.mean([x for (t, g), xs in sc.items() if g == "yes" for x in xs]),
                          np.mean([x for (t, g), xs in sc.items() if g == "no" for x in xs])])
        f = lambda x: "–" if x is None or x != x else f"{x:.0%}"
        L.append(f"| {cond} | {f(s['understanding'])} ({f(ci[0])}–{f(ci[1])}) | {f(s['now'])} | {f(s['when_10s'])} | "
                 f"{f(s['order'])} | {f(s['presence'])} | {f(s['presence_false_yes'])} | {f(s['error'])} | {f(bal)} | "
                 f"{f(m('Order Error', 'yes'))} / {f(m('Order Error', 'no'))} | "
                 f"{f(m('Missing Step', 'yes'))} / {f(m('Missing Step', 'no'))} |")
    L += ["", "Rule (EXPERIMENTS.md FU10b): the recipe helps if steps or lists ≥ log + 5 overall with presence "
          "false-yes not worse by more than 5 points; E29 screen ≥ 8 points reads as real."]
    Path("results/fusion/fu10b_reader.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
