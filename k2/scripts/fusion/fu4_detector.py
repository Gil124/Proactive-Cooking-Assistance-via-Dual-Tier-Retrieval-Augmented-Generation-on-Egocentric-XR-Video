"""FU4: order / omission detector on synthetic K1 deviations (k2/EXPERIMENTS.md FU4). No model.

Streams = FU2's per-call labels (arms B, D) or the gold class (oracle) on the 13 K1-clean dev videos
(FU5a: all but 22_41). One synthetic edit per stream (T90 style): delete a K1 step with a REQUIRES
child later, or move a child's first block before its parent. Detectors: raw per-call violation,
raw 3-of-4, FU3's REQUIRES-DAG tracker online and with a 32 s fixed lag (alert = posterior mass of
"current step with a parent not done" >= 0.5). False alerts / 10 min on unedited streams; recall
within [-10, +30] and [-10, +60] s of the event; alert precision on edited streams.
Writes results/fusion/fu4_detector.md. Usage: uv run python scripts/fusion/fu4_detector.py
"""
import collections
import sys
from pathlib import Path

import numpy as np

sys.argv = sys.argv[:1] + ["B"]  # fu3 reads its arm from argv; set per arm below
sys.path.insert(0, "scripts/fusion")
import fu3_tracking as f3  # noqa: E402

STEPS, REQ = f3.STEPS, f3.REQ
CLEAN = [v for v in f3.DEV if v != "22_41"]
DT, COOL, THETA, LAG = 4.0, 15, 0.5, 8
for r in f3.rows:
    r["O"] = r["gold"]  # oracle label: the gold class


def blocks(seq):
    """Runs of consecutive calls in the same K1 gold step: (class, first index, last index)."""
    out, i = [], 0
    while i < len(seq):
        j = i
        while j + 1 < len(seq) and seq[j + 1]["gi"] == seq[i]["gi"]:
            j += 1
        if seq[i]["truth"] in STEPS:
            out.append((seq[i]["truth"], i, j))
        i = j + 1
    return out


def retime(seq):
    return [dict(r, t=k * DT) for k, r in enumerate(seq)]


def edits(seq):
    """Yield (name, edited stream, event index)."""
    bl = blocks(seq)
    present = [c for c, _, _ in bl]
    for x in ("crack", "heat_fat", "eggs_into_pan", "cook"):
        if x not in present:
            continue
        first_x = min(i for c, i, _ in bl if c == x)
        kids = [(c, i) for c, i, _ in bl if x in REQ.get(c, set()) and i > first_x]
        if not kids:
            continue
        drop = {k for c, i, j in bl if c == x for k in range(i, j + 1)}
        keep = [k for k in range(len(seq)) if k not in drop]
        new = retime([seq[k] for k in keep])
        ev = keep.index(min(i for _, i in kids))
        yield f"delete {x}", new, ev
    for p, c in (("crack", "mix_eggs"), ("eggs_into_pan", "cook")):
        bp = [b for b in bl if b[0] == p]
        bc = [b for b in bl if b[0] == c]
        if not bp or not bc or bc[0][1] < bp[0][1]:
            continue
        _, pi, _ = bp[0]
        _, ci, cj = bc[0]
        order = list(range(pi)) + list(range(ci, cj + 1)) + [k for k in range(pi, len(seq)) if not ci <= k <= cj]
        yield f"swap {c} before {p}", retime([seq[k] for k in order]), pi


def label(r, arm):
    x = r[arm]
    return x if x in STEPS else "other"


def fires(flags, cool=COOL):
    out, last = [], -10 ** 9
    for i, f in enumerate(flags):
        if f and i - last >= cool:
            out.append(i)
            last = i
    return out


def det_raw(seq, arm, k=1, n=1, once=False, min_seen=1):
    seen, flag, steps = set(), [], []
    cnt = collections.Counter()  # FU6b: a parent counts as seen after min_seen labels
    for r in seq:
        s = label(r, arm)
        steps.append(s)
        # every call labelled with a step whose REQUIRES parent was never labelled before (as FU1);
        # a first version flagged only the step's first label, so k-of-n could never fire (fixed
        # before the results were read)
        flag.append(s in STEPS and bool(REQ.get(s, set()) - seen))
        if s in STEPS:
            cnt[s] += 1
            if cnt[s] >= min_seen:
                seen.add(s)
    if n > 1:
        flag = [sum(flag[max(0, i - n + 1):i + 1]) >= k for i in range(len(flag))]
    if not once:
        return fires(flag)
    out, told = [], set()  # FU6: one alert per violated step
    for i, f in enumerate(flag):
        if f and steps[i] in STEPS and steps[i] not in told:
            out.append(i)
            told.add(steps[i])
    return out


def det_dag(seq, arm, E, stay, lag, once=False):
    S, post = f3.track(seq, "dag", E, stay, lag=lag, return_post=True)
    bad = np.array([c in STEPS and bool(REQ.get(c, set()) - d) for d, c in S])
    mass = post[:, bad].sum(1)
    if not once:
        return [i + lag for i in fires(mass >= THETA)]  # an alert for call i is known lag calls later
    out, told = [], set()
    for st in STEPS:
        cols = np.array([b and c == st for b, (d, c) in zip(bad, S)])
        if not cols.any():
            continue
        hit = np.nonzero(post[:, cols].sum(1) >= THETA)[0]
        if len(hit):
            out.append(int(hit[0]) + lag)
    return sorted(out)


def run(arm, only=None, once=False):
    f3.ARM = arm
    dets = {"raw": lambda s, E, st: det_raw(s, arm, once=once),
            "raw 3-of-4": lambda s, E, st: det_raw(s, arm, 3, 4, once=once),
            "raw 3-of-4, parent seen twice": lambda s, E, st: det_raw(s, arm, 3, 4, once=once, min_seen=2),
            "DAG online": lambda s, E, st: det_dag(s, arm, E, st, 0, once=once),
            "DAG lag 32 s": lambda s, E, st: det_dag(s, arm, E, st, LAG, once=once)}
    if only:
        dets = {k: f for k, f in dets.items() if k in only}
    res = {d: {"fa": 0, "min": 0.0, "hit30": 0, "hit60": 0, "ev": 0, "delay": [], "in": 0, "all": 0,
               "per_video": collections.defaultdict(lambda: [0, 0])} for d in dets}
    kinds = collections.Counter()
    for v in CLEAN:
        train = [r for r in f3.rows if r["v"] != v]
        E, stay = f3.fit(train)
        seq = retime([r for r in f3.rows if r["v"] == v])
        for d, fn in dets.items():
            res[d]["fa"] += len(fn(seq, E, stay))
            res[d]["min"] += len(seq) * DT / 60
        for name, new, ev in edits(seq):
            kinds[name.split()[0]] += 1
            for d, fn in dets.items():
                al = fn(new, E, stay)
                rr = res[d]
                rr["ev"] += 1
                rr["all"] += len(al)
                win = [a for a in al if ev - 10 / DT <= a <= ev + 60 / DT]
                rr["in"] += len(win)
                h60 = bool(win)
                h30 = any(a <= ev + 30 / DT for a in win)
                rr["hit60"] += h60
                rr["hit30"] += h30
                rr["per_video"][v][0] += h60
                rr["per_video"][v][1] += 1
                if win:
                    rr["delay"].append((min(win) - ev) * DT)
    return res, kinds


def boot(pv, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    vs = list(pv)
    xs = []
    for _ in range(n):
        pick = rng.choice(len(vs), len(vs))
        h = sum(pv[vs[k]][0] for k in pick)
        t = sum(pv[vs[k]][1] for k in pick)
        xs.append(h / t if t else 0)
    return np.percentile(xs, [2.5, 97.5])


def main():
    L = ["# FU4 — order / omission detector on synthetic K1 deviations", "",
         f"13 K1-clean dev videos (all but 22_41); θ = {THETA}, cooldown 60 s, lag {LAG * DT:.0f} s; "
         "tracker as FU3 (leave-one-video-out). Recall window [−10, +30] / [−10, +60] s.", "",
         "| Labels | Detector | false alerts / 10 min (unedited) | recall ≤ 30 s | recall ≤ 60 s (95 % CI over videos) | median time to alert | precision (edited) |",
         "|---|---|---|---|---|---|---|"]
    names = {"B": "B per channel", "D": "D local LLM", "O": "oracle (gold)"}
    for arm in ("B", "D", "O"):
        res, kinds = run(arm)
        for d, rr in res.items():
            lo, hi = boot(rr["per_video"])
            md = f"{np.median(rr['delay']):.0f} s" if rr["delay"] else "–"
            L.append(f"| {names[arm]} | {d} | {rr['fa'] / rr['min'] * 10:.2f} | {rr['hit30'] / rr['ev']:.0%} | "
                     f"{rr['hit60'] / rr['ev']:.0%} ({lo:.0%}–{hi:.0%}) | {md} | "
                     f"{rr['in'] / rr['all']:.0%} ({rr['in']} / {rr['all']}) |" if rr["all"] else
                     f"| {names[arm]} | {d} | {rr['fa'] / rr['min'] * 10:.2f} | 0% | 0% | – | – |")
    L += ["", f"Edited streams per arm: {sum(kinds.values())} ({', '.join(f'{k} {n}' for k, n in kinds.items())}); "
          f"unedited: {sum(rr['min'] for rr in [res['raw']]):.0f} min."]
    out = Path("results/fusion")
    (out / "fu4_detector.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
