"""FU17: does K2's newest look make ingredient omission alerts better? (k2/EXPERIMENTS.md FU17). CPU, frozen logs.

HD-EPIC dev recipe captures (P03 / P04); recipe knowledge = the capture's ingredient list. For each (capture, ingredient)
with an annotated add: the unedited log (any end-of-capture alert "X was never named" is false) and a log with every look
within 5 s of X's add spans dropped (an alert is a detection). Arms: K2 v3 (e189_current), live one frame (e199_live),
live two frames + definitions (e207_live_defs). Unit: the capture; bootstrap of per-capture differences.
Writes results/fusion/fu17_ingredients.md. Usage: uv run python scripts/fusion/fu17_ingredients.py [--smoke] [--entries | --add]\n(--entries: FU17 secondary, action track only; --add: FU18, evidence = an action line with a transfer verb naming X)
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts"]
from e185_hd_epic import OUT, boot, signflip  # noqa: E402

RECIPES = Path("data/datasets/hd_epic/annotations/high-level/complete_recipes.json")
ARMS = {"K2 v3 (every 4 s)": ("e189_current", 3.0), "live, one frame (E199)": ("e199_live", 0.0),
        "live, two frames + definitions (E207)": ("e207_live_defs", 0.0)}
W = 5.0
MODS = {"red", "green", "white", "brown", "black", "dried", "ground", "fat", "free", "plant-based", "whole", "wholemeal",
        "instant", "baking", "split", "vine", "spring", "unsweetened", "fresh", "chestnut", "romaine", "mix", "seasoning",
        "stock", "spice", "spicy", "minimum"}


def stem(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if len(w) > 4 and w.endswith("es"):
        return w[:-2]
    return w[:-1] if w.endswith("s") else w


def keys(name):
    words = re.split(r"[\s,&]+|\band\b", name.split("(")[0].lower())
    return {stem(w) for w in words if w.strip() and w.strip() not in MODS} - {""}


ADD = {"adding", "pouring", "putting", "cracking"}
MODE = {"add": False}


def look_words(r):
    t = r["text"]
    if MODE["add"]:  # FU18: only an action line that starts with a transfer verb
        a = (t.get("action") or "").strip().lower()
        if re.split(r"[^a-z]+", a)[0] not in ADD:
            return set()
        return {stem(w) for w in re.split(r"[^A-Za-z-]+", a) if w}
    return {stem(w) for f in ("food", "action", "thing") for w in re.split(r"[^A-Za-z-]+", t.get(f) or "") if w}


def captures():
    dev = {p.stem for p in (OUT / "e207_live_defs").glob("*.jsonl")}
    C = []
    for rid, r in json.loads(RECIPES.read_text()).items():
        for i, c in enumerate(r["captures"]):
            if not set(c["videos"]) & dev:
                continue
            assert set(c["videos"]) <= dev, (rid, c["videos"])
            ing = [{"name": x["name"], "keys": keys(x["name"]), "add": [(a["video"], a["start"], a["end"]) for a in x["add"]]}
                   for x in c["ingredients"].values()]
            C.append({"id": f"{rid}#{i}", "recipe": r["name"], "videos": c["videos"], "ing": ing})
    return C


def named(rows, k, drop=()):
    """Does any look (not within W of a dropped span) name a key stem? rows: (video, t, words)."""
    return any(k & w for v, t, w in rows if not any(v == dv and s - W <= t <= e + W for dv, s, e in drop))


def near(rows, k, v, s, e, T, o):
    """A look naming k within W of the span (s, e) of video v, with every look shifted by o (circularly)."""
    return any(rv == v and s - W <= (t + o) % T <= e + W and k & w for rv, t, w in rows)


def entry_rows(logs, v, min_s):
    """The action track's memory entries (e196_min_event.entries) as (video, t_start, words)."""
    from e196_min_event import entries
    L = logs[v]
    return [(v, e["t_start"], {stem(w) for w in re.split(r"[^A-Za-z-]+", e["text"]) if w})
            for e in entries(L, {r["t"] for r in L}, min_s)]


ROWS = {}


def main(smoke, track):
    C = captures()
    if smoke:
        C = C[:1]
    R, share = {}, {}
    for arm, (d, min_s) in ARMS.items():
        ROWS[arm] = {}
        logs = {v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for c in C for v in c["videos"]}
        dur = {v: L[-1]["t"] + 2 for v, L in logs.items()}
        share[arm] = sum(r["ms"] for L in logs.values() for r in L) / 1000 / sum(dur.values())
        rng = np.random.default_rng(0)
        per = {}
        for c in C:
            if track:
                rows = [x for v in c["videos"] for x in entry_rows(logs, v, min_s)]
            else:
                rows = [(v, r["t"], look_words(r)) for v in c["videos"] for r in logs[v]]
            ROWS[arm][c["id"]] = rows
            det = fa = n = loc = ch = n_sp = 0
            for x in c["ing"]:
                if not x["add"]:
                    continue
                n += 1
                fa += not named(rows, x["keys"])
                det += not named(rows, x["keys"], x["add"])
                for v, s, e in x["add"]:
                    n_sp += 1
                    loc += near(rows, x["keys"], v, s, e, dur[v], 0.0)
                    ch += np.mean([near(rows, x["keys"], v, s, e, dur[v], o) for o in rng.uniform(30, max(dur[v] - 30, 31), 20)])
            mins = sum(dur[v] for v in c["videos"]) / 60
            per[c["id"]] = {"n": n, "det": det, "fa": fa, "mins": mins, "spans": n_sp, "loc": loc, "chance": ch,
                            "bal": (det / n + 1 - fa / n) / 2 if n else np.nan}
        R[arm] = per
    ids = [c["id"] for c in C if R[next(iter(ARMS))][c["id"]]["n"]]
    L = ["# FU17: ingredient omission alerts on HD-EPIC dev recipes, by K2 look (objective)"
         + (" (secondary: action-track memory entries only)" if track else "")
         + (" (FU18: evidence = an action line with a transfer verb naming X)" if MODE["add"] else ""), "",
         f"{len(ids)} recipe captures (P03 / P04), {sum(R[next(iter(ARMS))][i]['n'] for i in ids)} (capture, ingredient) pairs "
         f"with an annotated add. Alert at the capture's end: \"X was never named\" (food, action or thing line). Edited log: "
         f"looks within {W:.0f} s of X's add spans dropped.", "",
         "| Arm | GPU share | detected (edited) | false alerts (unedited) | false / 10 min | balanced acc. | named within 5 s of an add | at random shifts |",
         "|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        P = [R[arm][i] for i in ids]
        n, det, fa = sum(p["n"] for p in P), sum(p["det"] for p in P), sum(p["fa"] for p in P)
        sp = sum(p["spans"] for p in P)
        L.append(f"| {arm} | {share[arm]:.0%} | {det} / {n} ({det / n:.0%}) | {fa} / {n} ({fa / n:.0%}) | "
                 f"{fa / sum(p['mins'] for p in P) * 10:.2f} | {np.mean([p['bal'] for p in P]):.3f} | "
                 f"{sum(p['loc'] for p in P) / sp:.0%} | {sum(p['chance'] for p in P) / sp:.0%} |")
    v3, e199, new = ARMS
    L += ["", "Per-capture differences (bootstrap 95 % interval; sign-flip p):"]
    lo = {}
    for ref in (v3, e199):
        for k, lab in (("bal", "balanced accuracy"), ("det", "detection rate"), ("fa", "false-alert rate")):
            d = [(R[new][i][k] - R[ref][i][k]) / (1 if k == "bal" else R[new][i]["n"]) for i in ids]
            lw, hi = boot(d)
            lo[(ref, k)] = lw
            L.append(f"- E207 − {ref}, {lab}: {np.mean(d):+.3f} ({lw:+.3f} … {hi:+.3f}; p {signflip(d):.3f})")
    met = lo[(v3, "bal")] > 0
    if MODE["add"]:
        b = [R[new][i]["bal"] for i in ids]
        bl, bh = boot(b)
        met = met and bl > 0.5
        L += ["", f"E207 balanced accuracy {np.mean(b):.3f} ({bl:.3f} … {bh:.3f})."]
        L += ["", f"Rule (EXPERIMENTS.md FU18, fixed before): (a) E207 interval above 0.5 ({'yes' if bl > 0.5 else 'no'}); (b) E207 − K2 v3 "
              f"interval above 0 ({'yes' if lo[(v3, 'bal')] > 0 else 'no'}): {'met' if met else 'not met'}."]
    else:
        L += ["", f"Rule (EXPERIMENTS.md FU17, fixed before): balanced accuracy E207 − K2 v3, interval above 0: {'met' if met else 'not met'}."]
    L += ["", "Listed ingredients without an annotated add (reported, not tested): \"never named\" alert per arm:"]
    for c in C:
        for x in c["ing"]:
            if not x["add"]:
                got = ["alert" if not named(ROWS[arm][c["id"]], x["keys"]) else "named" for arm in ARMS]
                L.append(f"- {c['recipe']} ({c['id']}): {x['name']} → " + ", ".join(got))
    if not smoke:
        suf = "_entries" if track else "_add" if MODE["add"] else ""
        Path(f"results/fusion/fu17_ingredients{suf}.md").write_text("\n".join(L) + "\n")
        Path(f"data/runs/fu17_ingredients{suf}.json").write_text(json.dumps(R, indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    MODE["add"] = "--add" in sys.argv
    main("--smoke" in sys.argv, "--entries" in sys.argv)
