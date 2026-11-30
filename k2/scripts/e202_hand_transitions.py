"""E202: take and put from what the hands work with, look to look (k2/EXPERIMENTS.md E202). CPU; re-scores E199's live run.

E201: take and put are 78 % of HD-EPIC's actions of the 11 classes, and the observer almost never names them (10 % and
0 % of looks made during them): a single frame shows a hand holding, not taking or putting. But each look already names
the thing the hands work with (the item registry's id). A change of that thing between consecutive looks is a take of
the new thing and a put of the old one: from none or A to B, "taking B" (and "putting A"); from A to none, "putting A".
These events are added to K2's events (merge rule with no minimum, E197). Variant (descriptive only): the new thing must
persist on the next look too.
Writes results/understanding/e202_hand_transitions.md.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, boot, f1, match, signflip, videos  # noqa: E402
from e196_min_event import entries  # noqa: E402
from k2_bench.datasets import hd_epic  # noqa: E402

RUN = "e199_live"


def held(r):
    item = (r["text"].get("item") or "").strip()
    if not item or (r["text"].get("thing") or "").strip().lower().startswith("none"):
        return None
    return item.split(" ")[0]


def transitions(rows, persist=False):
    out, prev = [], None
    for k, r in enumerate(rows):
        h = held(r)
        if persist and h is not None and h != prev and (k + 1 >= len(rows) or held(rows[k + 1]) != h):
            continue  # not seen on the next look: ignored, `prev` kept
        if h != prev:
            if prev is not None:
                out.append({"t_start": r["t"], "text": f"putting {prev}"})
            if h is not None:
                out.append({"t_start": r["t"], "text": f"taking {h}"})
        prev = h
    return out


def main():
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    rows = {v: [json.loads(x) for x in open(OUT / RUN / f"{v}.jsonl")] for v in V}
    base = {v: entries(rows[v], {r["t"] for r in rows[v]}, 0.0) for v in V}
    arms = {"K2 live (E199)": base,
            "+ hand transitions": {v: sorted(base[v] + transitions(rows[v]), key=lambda e: e["t_start"]) for v in V},
            "+ hand transitions, persisting (descriptive)": {v: sorted(base[v] + transitions(rows[v], True),
                                                                       key=lambda e: e["t_start"]) for v in V}}
    L = ["# E202: take and put from what the hands work with, look to look (E199's live run, 39 dev videos; objective)", "",
         "| Arm | events / video | recall 3 s | precision 3 s | F1 1 s | F1 3 s | F1 5 s | take recall 3 s | put recall 3 s |",
         "|---|---|---|---|---|---|---|---|---|"]
    vf = {}
    for name, ents in arms.items():
        m3 = np.sum([match(ents[v], acts[v], 3) for v in V], 0)
        cls = {c: np.sum([match(ents[v], [a for a in acts[v] if a["c"] == c], 3)[:2] for v in V], 0) for c in (0, 1)}
        vf[name] = {v: f1(*match(ents[v], acts[v], 3)) for v in V}
        L.append(f"| {name} | {np.mean([len(ents[v]) for v in V]):.0f} | {m3[0] / m3[1]:.3f} | {m3[2] / m3[3]:.3f} | " +
                 " | ".join(f"{f1(*np.sum([match(ents[v], acts[v], tau) for v in V], 0)):.3f}" for tau in (1, 3, 5)) +
                 f" | {cls[0][0] / cls[0][1]:.3f} | {cls[1][0] / cls[1][1]:.3f} |")
    names = list(arms)
    L += ["", "Per-video F1 at 3 s, paired differences:"]
    for a in names[1:]:
        d = [vf[a][v] - vf[names[0]][v] for v in V]
        lo, hi = boot(d)
        L.append(f"- {a} − {names[0]}: {np.mean(d):+.3f} ({lo:+.3f} … {hi:+.3f}), p = {signflip(d):.3f}")
    lo = boot([vf[names[1]][v] - vf[names[0]][v] for v in V])[0]
    L += ["", f"Rule (EXPERIMENTS.md E202, fixed before): + hand transitions − K2 live has an interval above 0: "
          f"{'met' if lo > 0 else 'not met'}."]
    Path("results/understanding/e202_hand_transitions.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
