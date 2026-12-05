"""E221: two yes / no questions about taking and putting at the end of each look (k2/EXPERIMENTS.md E221). GPU, then CPU.

E201 / E208's audit: the observer loses most takes and puts, calling them "holding". VLMs answer a direct yes / no
question better than they choose one verb from a list (E107: a direct question about errors, +17 points). Here
E204's look (two 320 frames 1 s apart, the definitions, the instructions reused, a look every 2 s) gains two answer
lines after Thing: "Took: yes or no" (did a hand pick something up or out between the two views) and "Put: yes or
no" (set something down or in). P(yes) is read from the answer token's probabilities. K2's rule, fixed (no threshold
tuned): if the Action verb is neither taking nor putting and exactly one of the two answers is yes, the verb becomes
taking / putting with the same object. `look V [SECONDS]` → data/e185/e221_probes/V.jsonl; `score` →
results/understanding/e221_probes.md.
"""
import copy
import json
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, verb_class, videos  # noqa: E402
from e189_prefix_cache import MAXTOK  # noqa: E402
from e203_two_frames import SIDE, TwoFrames  # noqa: E402
from e204_verb_defs import DEFS  # noqa: E402

RUN = "e221_probes"
PROBES = DEFS.replace("in exactly three lines, in this order:", "in exactly five lines, in this order:", 1).replace(
    "If the hands are not working with any food or container, write: Thing: none\n",
    "If the hands are not working with any food or container, write: Thing: none\n\n"
    "Took: yes or no: did a hand pick something up or take something out between the two views?\n\n"
    "Put: yes or no: did a hand set something down or put something in between the two views?\n", 1).replace(
    "Answer now for this image, in exactly three lines:", "Answer now for this image, in exactly five lines:", 1).replace(
    "= its number in the list, or = new", "= its number in the list, or = new\nTook: yes or no\nPut: yes or no", 1)
assert PROBES.count("Took:") == 2 and PROBES.count("Put:") == 2 and "three lines" not in PROBES


class Probes(TwoFrames):
    """TwoFrames keeping P(yes) at each yes / no answer token (temperature 0)."""

    pyes = None

    def __call__(self, frame_rgb, question):
        import mlx.core as mx
        from mlx_vlm.generate.ar import generate_step
        from PIL import Image
        img = Image.fromarray(frame_rgb)
        if self.snap is None:
            self.prefix(img)
            self.yes = [i for w in ("yes", " yes", "Yes", " Yes") for i in self.tok.encode(w, add_special_tokens=False)[:1]]
            self.no = [i for w in ("no", " no", "No", " No") for i in self.tok.encode(w, add_special_tokens=False)[:1]]
        i, pv, m, kw = self.inputs(self.template(question), img)
        lm = self.obs.model.language_model
        c = [copy.deepcopy(x) for x in self.snap]
        pos, rd = lm.get_rope_index(i, kw.get("image_grid_thw"), None, m)
        kw = {**kw, "position_ids": pos, "rope_deltas": rd}
        for k, v in (("_rope_deltas", rd), ("_position_ids", pos)):
            if hasattr(lm, k):
                setattr(lm, k, v)
        ids, mask = i[:, self.L:], (m[:, self.L:] if m is not None else None)
        e = getattr(self.tok, "eos_token_ids", None)
        stop = {self.tok.eos_token_id, *([e] if isinstance(e, int) else (e or [])),
                self.tok.convert_tokens_to_ids("<|im_end|>")}
        out, self.pyes = [], []
        for t, lp in generate_step(ids, self.obs.model, pv, mask, max_tokens=MAXTOK + 10, temperature=0.0, prompt_cache=c,
                                   **kw):
            t = int(t.item() if hasattr(t, "item") else t)
            if t in stop:
                break
            if t in self.yes or t in self.no:
                p = mx.exp(lp.reshape(-1))
                y, n = float(p[self.yes].sum()), float(p[self.no].sum())
                self.pyes.append([self.tok.decode(out)[-12:], round(y / (y + n + 1e-12), 4)])
            out.append(t)
        return self.tok.decode(out)


def probe(r, name):
    """P(yes) for the Took / Put line, or None."""
    for ctx, p in r.get("pyes", []):
        if re.search(rf"(?i){name}\s*:\s*$", ctx):
            return p
    return None


def look(v, seconds=None):
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames
    out = OUT / (RUN if seconds is None else RUN + "_smoke") / f"{v}.jsonl"
    if seconds is None and out.exists() and out.stat().st_size:
        return
    obs = load_model("qwen35_4b_mlx4", "mps")
    obs.fields = [*obs.fields, "took", "put"]
    obs.prompt = PROBES
    obs._ask = ask = Probes(obs)
    obs.reset()
    rows, prev = [], None
    for t, f in sample_frames(SMALL / f"{v}.mp4", 1.0, max_seconds=seconds):
        f = cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)
        if round(t) % 2 == 0:
            ask.before = prev if prev is not None else f
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "text": getattr(o, "text", {}), "pyes": ask.pyes})
        prev = f
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    ok = np.mean([probe(r, "took") is not None and probe(r, "put") is not None for r in rows])
    print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms, both answers on", f"{ok:.0%}",
          flush=True)


def override(r):
    """K2's fixed rule: a look whose verb is not taking / putting, with exactly one yes, takes that verb."""
    a = r["text"].get("action", "")
    w = a.strip().lower().split(" ")[0].strip(" .:,") if a else ""
    took, put = probe(r, "took"), probe(r, "put")
    if w in ("taking", "putting") or took is None or put is None or (took > 0.5) == (put > 0.5):
        return r
    obj = " ".join(a.split(" ")[1:]) if a else ""
    return {**r, "text": {**r["text"], "action": ("taking " if took > 0.5 else "putting ") + obj}}


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    from sklearn.metrics import roc_auc_score
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    P = {v: [json.loads(x) for x in open(OUT / RUN / f"{v}.jsonl")] for v in V}
    arms = {"E204 (two frames + definitions)": {v: [json.loads(x) for x in open(OUT / "e204_defs" / f"{v}.jsonl")] for v in V},
            "+ Took / Put lines, verb as answered": P,
            "+ Took / Put lines, verb overridden by one yes": {v: [override(r) for r in P[v]] for v in V}}
    T = {v: arms["E204 (two frames + definitions)"][v][-1]["t"] for v in V}
    rng = np.random.default_rng(0)
    L = ["# E221: yes / no questions about taking and putting in each look (4B, 39 dev videos; objective)", "",
         "| Arm | s / look | F1 3 s | above chance 1 s | above chance 3 s | take named during take | put named during put |",
         "|---|---|---|---|---|---|---|"]
    ex = {}
    for name, R in arms.items():
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], T[v], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        k = {0: [0, 0], 1: [0, 0]}
        for v in V:
            for r in R[v]:
                under = [a for a in acts[v] if a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5)]
                if under and under[-1]["c"] in (0, 1):
                    k[under[-1]["c"]][0] += under[-1]["c"] in verb_class(r["text"].get("action", ""))
                    k[under[-1]["c"]][1] += 1
        L.append(f"| {name} | {np.median([r['ms'] for v in V for r in R[v]]) / 1000:.2f} | "
                 f"{f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} | "
                 f"{k[0][0] / max(1, k[0][1]):.1%} | {k[1][0] / max(1, k[1][1]):.1%} |")
    L += ["", "How well P(yes) separates looks during the action from all other looks (AUROC; diagnostic):"]
    for name, c in (("took", 0), ("put", 1)):
        y, s = [], []
        for v in V:
            for r in P[v]:
                p = probe(r, name)
                if p is not None:
                    s.append(p)
                    y.append(any(a["c"] == c and a["t"] <= r["t"] <= max(a["e"], a["t"] + 0.5) for a in acts[v]))
        L.append(f"- {name}: AUROC {roc_auc_score(y, s):.3f}; yes on {np.mean(np.array(s) > 0.5):.1%} of looks "
                 f"({np.mean(np.array(s)[np.array(y)] > 0.5):.1%} during the action)")
    names = list(arms)
    L += ["", "Per-video differences of F1 above chance against E204:"]
    lo = {}
    for b in names[1:]:
        for tau in (1, 3):
            d = [ex[(b, tau)][v] - ex[(names[0], tau)][v] for v in V]
            lw, h = boot(d)
            lo[(b, tau)] = lw
            L.append(f"- {b}, τ {tau} s: {np.mean(d):+.3f} ({lw:+.3f} … {h:+.3f})")
    L += ["", "Rule (EXPERIMENTS.md E221, fixed before): the yes / no lines are proposed if the overridden verb − E204 at 3 s has "
          f"an interval above 0: {'met' if lo[(names[2], 3)] > 0 else 'not met'}. Compute is reported, not limited."]
    Path("results/understanding/e221_probes.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        score()
