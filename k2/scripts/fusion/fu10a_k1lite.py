"""FU10a: Fusion with a K1-lite of the dataset's own recipe (k2/EXPERIMENTS.md FU10). No API.

K1-lite per dev recipe from CaptainCook4D: step texts (L1), + each step's verb family and its
ingredient / utensil nouns, and the recipe's ingredient / utensil list (L2), + the task graph's
precedence edges as REQUIRES (L3, beam tracker). Input: K2 v3's calls (dev38_clean). Measures:
recipe-step calls given the right step, non-step calls given a step, plurality per step, and an
online detector on the dev videos' real order errors and missing steps (errors.csv).
Writes results/fusion/fu10a_k1lite.md. Usage: uv run python scripts/fusion/fu10a_k1lite.py
FU10c: FU10_VERB=head|both takes the verb channel from E39's cross-recipe head (fu10c_k1lite_{mode}.md).
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

import os

import numpy as np
from sentence_transformers import SentenceTransformer

sys.path.insert(0, "scripts")
sys.path.insert(0, "src")
from e31_recall import families, foods, stem, verb_family  # noqa: E402
from k2_bench.memory import _clean  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

RUN, M = "dev38_clean", "qwen35_4b_mlx4"
DEV = "16_3 16_40 22_2 22_31 22_37 22_137 16_17 16_10 16_44 22_13 22_21 22_26 22_30 22_41".split()
D = Path("data/datasets/captaincook4d")
TG = {"16": "scrambledeggs", "22": "herbomeletwithfriedtomatoes"}
UTENSILS = set("""pan skillet bowl plate spatula spoon whisk fork knife board lid pot stove hob burner
cup mug glass jar bottle microwave oven towel sink tap ramekin""".split())
BEAM, DELTA, P_START, P_END_BG, HOLD = 300, 0.02, 0.05, 0.5, (3, 4)
COOL = 15  # calls (~60 s)
VERB = os.environ.get("FU10_VERB", "words")  # FU10c: words | head | both

# ---- K1-lite per recipe ----
lite = {}
for rid, name in TG.items():
    g = json.load(open(D / "annotations" / "task_graphs" / f"{name}.json"))
    steps = {int(k): v for k, v in g["steps"].items() if v not in ("START", "END")}
    req = collections.defaultdict(set)
    for a, b in g["edges"]:
        if a in steps and b in steps:
            req[steps[b]].add(steps[a])
    info = {}
    for s in steps.values():
        verb = s.split("-", 1)[0]
        nouns = foods(s)
        txt = {stem(w) for w in re.findall(r"[a-zA-Z]+", s.lower())}
        info[s] = {"fam": verb_family(verb) or verb_family(s), "food": sorted(nouns - UTENSILS),
                   "tools": sorted({u for u in UTENSILS if u in txt or stem(u) in txt})}
    vocab = sorted({w for i in info.values() for w in i["food"] + i["tools"]})
    lite[rid] = {"steps": list(steps.values()), "req": req, "info": info, "vocab": vocab}

# ---- gold, calls (as FU2) ----
gold = collections.defaultdict(list)
for r in csv.DictReader(open(D / "segments.csv")):
    if r["video_id"] in DEV:
        gold[r["video_id"]].append((float(r["t_start"]), float(r["t_end"]), r["source_label"]))
errs = [r for r in csv.DictReader(open(D / "errors.csv")) if r["video_id"] in DEV]
err_steps = {(r["video_id"], r["step"]) for r in errs}
err_t = collections.defaultdict(list)
for r in errs:
    if r["t_start"] != "-1.000":
        err_t[r["video_id"]].append((float(r["t_start"]), float(r["t_end"])))

calls = []
for v in DEV:
    for r in map(json.loads, open(RUNS / RUN / M / f"{v}.jsonl")):
        if not (r.get("called") and r.get("obs")):
            continue
        tx = r["obs"].get("text") or {}
        t = r["t"]
        g = [(i, s) for i, s in enumerate(gold[v]) if s[0] <= t < s[1]]
        if g:
            gi, s = g[0]
            bad = (v, s[2]) in err_steps or any(a <= t <= b for a, b in err_t[v])
            kind, truth = ("error" if bad else "step"), s[2]
        else:
            gi, kind, truth = None, "between", "bg"
        calls.append({"v": v, "t": t, "gi": gi, "kind": kind, "truth": truth,
                      "action": _clean(tx.get("action", "")), "food": _clean(tx.get("food", "")),
                      "thing": _clean(tx.get("thing", "")), "rid": v.split("_")[0]})

hpost = {}
if VERB != "words":  # FU10c: E39 primary head's per-second family posterior
    for v in DEV:
        z = np.load(f"data/e39_family_post/eupe_vitb16/{v}.npz")
        hpost[v] = (z["t"], z["P"], list(z["classes"]))


def head_sv(c):
    """{family: P / max over real families} at the last second <= the call, and the argmax family."""
    t, P, cls = hpost[c["v"]]
    p = P[max(int(np.searchsorted(t, c["t"], side="right")) - 1, 0)]
    real = {f: p[k] for k, f in enumerate(cls) if f not in ("none", "other")}
    m = max(real.values())
    return {f: x / m for f, x in real.items()}, cls[int(p.argmax())]


st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
for rid, L in lite.items():
    L["E"] = st.encode(L["steps"], normalize_embeddings=True)
    L["V"] = st.encode(L["vocab"], normalize_embeddings=True) if L["vocab"] else None
    L["F"] = {s: st.encode(L["info"][s]["food"], normalize_embeddings=True) if L["info"][s]["food"] else None
              for s in L["steps"]}
note_e = st.encode([f"{c['action']}; {c['food']}" for c in calls], normalize_embeddings=True, batch_size=128)
food_e = st.encode([c["food"] or "none" for c in calls], normalize_embeddings=True, batch_size=128)


def scores(i, level):
    """Score of call i for every step of its recipe (L1: whole-note cosine; L2: per channel)."""
    c, L = calls[i], lite[calls[i]["rid"]]
    if level == "L1":
        return note_e[i] @ L["E"].T
    fam = families(c["action"])
    if VERB != "words":
        hs, top = head_sv(c)
        if VERB == "head":
            fam = set()
        if top not in ("none", "other"):
            fam = set(fam) | {top}
    words = {stem(w) for w in re.findall(r"[a-zA-Z]+", f"{c['food']} {c['thing']}".lower())}
    out = []
    for s in L["steps"]:
        inf = L["info"][s]
        sv = 1.0 if inf["fam"] and inf["fam"] in families(c["action"]) and VERB != "head" else 0.0
        if VERB != "words":
            sv = max(sv, float(hs.get(inf["fam"], 0.0)))
        sf = float((L["F"][s] @ food_e[i]).max()) if L["F"][s] is not None and c["food"] not in ("", "none visible") else 0.0
        su = 1.0 if words & set(inf["tools"]) else 0.0
        out.append(sv + sf + 0.5 * su)
    sc = np.array(out)
    on_list = bool(words & {stem(w) for w in L["vocab"]}) or (L["V"] is not None and c["food"] not in ("", "none visible")
                                                           and float((L["V"] @ food_e[i]).max()) >= 0.6)
    if not on_list and not fam:
        sc = sc * 0.0  # names nothing of the recipe: background evidence
    return sc


SC = {lv: [scores(i, lv) for i in range(len(calls))] for lv in ("L1", "L2")}


def label(i, lv, tau):
    sc = SC[lv][i]
    j = int(sc.argmax())
    return lite[calls[i]["rid"]]["steps"][j] if sc[j] >= tau else "bg"


def fit_tau(lv, train_vs):
    idx = [i for i, c in enumerate(calls) if c["v"] in train_vs and c["kind"] != "error"]
    best, bt = -1, None
    for tau in np.round(np.arange(0.1, 2.51, 0.05), 2):
        ok = sum(label(i, lv, tau) == calls[i]["truth"] for i in idx)
        if ok > best:
            best, bt = ok, tau
    return bt


# ---- L3: beam tracker over (done set, current step) ----
def durations(train_vs):
    d = collections.defaultdict(list)
    for v in train_vs:
        for a, b, s in gold[v]:
            d[s].append(max((b - a) / 4.0, 1.0))  # calls at ~4 s
    return d


def track(seq_idx, rid, T, dur):
    L = lite[rid]
    steps, req = L["steps"], L["req"]
    stay = {s: 1 - 1 / max(np.mean(dur[s]) if dur.get(s) else 3.0, 1.5) for s in steps}
    beam = {(frozenset(), "bg"): 0.0}  # log prob
    est, viol = [], []
    for i in seq_idx:
        sc = SC["L2"][i]
        em = {s: sc[k] / T for k, s in enumerate(steps)}
        em_bg = 1.0 / T * 0.75  # background: as good as a weak match
        new = collections.defaultdict(lambda: -np.inf)
        for (done, cur), lp in beam.items():
            d2 = done | {cur} if cur != "bg" else done
            cand = [s for s in steps if s not in d2]
            w = {s: (1.0 if req[s] <= d2 else DELTA) for s in cand}
            z = sum(w.values()) or 1.0
            moves = []
            if cur == "bg":
                moves.append(((done, "bg"), np.log(1 - P_START) if cand else 0.0))
                moves += [((d2, s), np.log(P_START * ws / z)) for s, ws in w.items()]
            else:
                moves.append(((done, cur), np.log(stay[cur])))
                go = 1 - stay[cur]
                moves.append(((d2, "bg"), np.log(go * (P_END_BG if cand else 1.0))))
                moves += [((d2, s), np.log(go * (1 - P_END_BG) * ws / z)) for s, ws in w.items()]
            for key, lt in moves:
                e = em_bg if key[1] == "bg" else em[key[1]]
                new[key] = np.logaddexp(new[key], lp + lt + e)
        top = sorted(new.items(), key=lambda kv: -kv[1])[:BEAM]
        m = top[0][1]
        beam = {k: v - m for k, v in top}
        p = np.array([np.exp(v) for v in beam.values()])
        p /= p.sum()
        marg = collections.defaultdict(float)
        bad = 0.0
        for (done, cur), pk in zip(beam, p):
            marg[cur] += pk
            if cur != "bg" and not req[cur] <= done:
                bad += pk
        est.append(max(marg, key=marg.get))
        viol.append((bad, {cur for (done, cur) in beam if cur != "bg" and not req[cur] <= done}))
    return est, viol


def metrics(est):
    ok = n = fp = nb = hit = tot = 0
    by = collections.defaultdict(list)
    for i, x in est.items():
        c = calls[i]
        if c["kind"] == "error":
            continue
        if c["kind"] == "step":
            n += 1
            ok += x == c["truth"]
            by[(c["v"], c["gi"])].append(x)
        else:
            nb += 1
            fp += x != "bg"
    for (v, gi), xs in by.items():
        tot += 1
        hit += collections.Counter(xs).most_common(1)[0][0] == gold[v][gi][2]
    return ok / n, fp / nb, hit, tot


def main():
    est = {k: {} for k in ("L1 steps", "L2 + ingredients / utensils", "L3 + order (beam, online)")}
    viol = {}
    for v in DEV:
        train = [u for u in DEV if u != v]
        idx = [i for i, c in enumerate(calls) if c["v"] == v]
        t1, t2 = fit_tau("L1", train), fit_tau("L2", train)
        for i in idx:
            est["L1 steps"][i] = label(i, "L1", t1)
            est["L2 + ingredients / utensils"][i] = label(i, "L2", t2)
        dur = durations(train)
        best = None
        for T in (0.1, 0.2, 0.5):  # leave one out: pick T on the training videos
            okT = 0
            for u in train[:6]:  # a fixed subset keeps the search cheap
                ui = [i for i, c in enumerate(calls) if c["v"] == u]
                e, _ = track(ui, u.split("_")[0], T, dur)
                okT += sum(x == calls[i]["truth"] for i, x in zip(ui, e) if calls[i]["kind"] == "step")
            if best is None or okT > best[0]:
                best = (okT, T)
        e, vl = track(idx, v.split("_")[0], best[1], dur)
        for i, x, w in zip(idx, e, vl):
            est["L3 + order (beam, online)"][i] = x
            viol[i] = w
        print(v, "T", best[1], flush=True)

    out = ["# FU10a — Fusion with a K1-lite of the dataset's recipe (K2 v3 notes, dev38_clean)", "",
           f"Recipes: Scrambled Eggs {len(lite['16']['steps'])} steps, Herb Omelet {len(lite['22']['steps'])}; "
           f"{sum(c['kind'] == 'step' for c in calls)} recipe-step calls, "
           f"{sum(c['kind'] == 'between' for c in calls)} between steps, {sum(c['kind'] == 'error' for c in calls)} on error steps (excluded).", "",
           "| K1-lite level | recipe-step calls right | non-step calls given a step | steps right (plurality) |",
           "|---|---|---|---|"]
    for k, e in est.items():
        a, f, h, t = metrics(e)
        out.append(f"| {k} | {a:.0%} | {f:.0%} | {h} / {t} ({h / t:.0%}) |")
    # the same calls through K1's 7 classes (FU3 / FU3b compare: DAG online B 25 %, D 25 %; lag 32 s D 43 %)
    import yaml
    cmap = yaml.safe_load(open("config/label_map.yaml"))["captaincook4d_steps"]
    cls = lambda s: {"fat_into_pan": "heat_fat"}.get(cmap.get(s, "other"), cmap.get(s, "other")) if s != "bg" else "bg"
    out += ["", "Same calls scored on K1's 7 classes (the K1-lite step mapped through `config/label_map.yaml`; "
            "FU3: K1 DAG online 25 % (arms B, D), lag 32 s 33 % (B) / 43 % (D)):", "",
            "| K1-lite level | K1-class calls right |", "|---|---|"]
    for k, e in est.items():
        n = ok = 0
        for i, x in e.items():
            c = calls[i]
            if c["kind"] == "step" and cls(c["truth"]) not in ("other", "bg"):
                n += 1
                ok += cls(x) == cls(c["truth"])
        out.append(f"| {k} | {ok / n:.0%} ({n} calls) |")
    with open("results/fusion/fu10a_est.jsonl" if VERB == "words" else f"results/fusion/fu10c_est_{VERB}.jsonl", "w") as f:
        for i, c in enumerate(calls):
            f.write(json.dumps({k: c[k] for k in ("v", "t", "gi", "kind", "truth", "action", "food")}
                               | {lv: est[lv].get(i) for lv in est} | {"viol": viol.get(i, (0, set()))[0]}) + "\n")

    # ---- real errors: order errors and missing steps ----
    alerts = collections.defaultdict(list)  # v -> (t, step)
    for v in DEV:
        idx = [i for i, c in enumerate(calls) if c["v"] == v]
        told, last, flags = set(), -10 ** 9, []
        for k, i in enumerate(idx):
            bad, which = viol[i]
            cur = est["L3 + order (beam, online)"][i]
            flags.append(cur != "bg" and bad >= 0.5 and cur in which)
            win = flags[-HOLD[1]:]
            if sum(win) >= HOLD[0] and cur not in told:
                told.add(cur)
                alerts[v].append((calls[i]["t"], cur))
    order = [r for r in errs if r["tag"] == "Order Error"]
    missing = [r for r in errs if r["tag"] == "Missing Step"]
    hits = 0
    for r in order:
        s0 = [a for a, b, s in gold[r["video_id"]] if s == r["step"]]
        t0 = s0[0] if s0 else float(r["t_start"])
        hits += any(t0 - 10 <= t <= t0 + 60 for t, _ in alerts[r["video_id"]])
    miss_hit = 0
    for r in missing:
        L = lite[r["video_id"].split("_")[0]]
        kids = {s for s in L["steps"] if r["step"] in L["req"][s]}
        miss_hit += any(s in kids for _, s in alerts[r["video_id"]])
    n_alerts = sum(len(a) for a in alerts.values())
    good = 0
    for v, al in alerts.items():
        for t, s in al:
            o = [r for r in order if r["video_id"] == v]
            ok = any(abs(t - ([a for a, b, x in gold[v] if x == r["step"]] or [float(r["t_start"])])[0]) <= 60 for r in o)
            ok |= any(s in {x for x in lite[v.split('_')[0]]['steps'] if r['step'] in lite[v.split('_')[0]]['req'][x]}
                      for r in missing if r["video_id"] == v)
            good += ok
    mins = sum((max(c["t"] for c in calls if c["v"] == v) - min(c["t"] for c in calls if c["v"] == v)) / 60 for v in DEV)
    out += ["", "## Real dev errors (errors.csv) with the dataset's own task graph", "",
            f"Detector: L3 tracker, a step starts while a task-graph parent is not done (mass ≥ 0.5, {HOLD[0]} of "
            f"{HOLD[1]} calls, once per step).", "",
            f"- Order errors: {hits} / {len(order)} with an alert within [−10, +60] s ({hits / max(len(order), 1):.0%}).",
            f"- Missing steps: {miss_hit} / {len(missing)} with an alert on a step that requires the missing one.",
            f"- Alerts: {n_alerts} in {mins:.0f} min ({n_alerts / mins * 10:.2f} / 10 min); "
            f"{good} near a real order error or on a child of a missing step (precision {good / max(n_alerts, 1):.0%}).",
            "- How many real order errors violate the task graph at all (gold sequence)?"]
    viol_gold = 0
    for r in order:
        v = r["video_id"]
        L = lite[v.split("_")[0]]
        seq = [s for a, b, s in sorted(gold[v])]
        if r["step"] in seq:
            before = set(seq[:seq.index(r["step"])])
            viol_gold += not (L["req"][r["step"]] <= before)
    out.append(f"  {viol_gold} / {len(order)} (gold step order vs the task graph's edges).")
    Path("results/fusion/fu10a_k1lite.md" if VERB == "words" else f"results/fusion/fu10c_k1lite_{VERB}.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
