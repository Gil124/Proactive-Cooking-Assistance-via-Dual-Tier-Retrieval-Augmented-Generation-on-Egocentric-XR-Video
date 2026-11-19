"""E47: does pretraining on the other recipes lift the step sensor? (k2/EXPERIMENTS.md E47). No API; CPU.

Pretrain E46's TCN body on every non-egg CaptainCook4D recording (persons outside dev, as E39's primary) with
E39's per-second verb-family labels; then train on the egg dev videos from that initialisation (new output
layer, all weights trained, E46's settings). Compared with the same TCN from scratch on the same features
(EUPE ViT-B/16 until SigLIP 2 of the other recordings exists), under E46c's cross-recipe protocol (train 16 →
test 22 and back). Writes results/fusion/e47_pretrain_tcn_{enc}.md.
Usage: uv run python scripts/fusion/e47_pretrain_tcn.py eupe_vitb16
"""
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, "scripts")
sys.path.insert(0, "scripts/fusion")
import e46_tcn as E  # noqa: E402  (sets sys.argv for fu9_soft with argv[1] = encoder)
import json  # noqa: E402
from e31_recall import verb_family  # noqa: E402

F9, LABELS, STEPS, DEV, ENC = E.F9, E.LABELS, E.STEPS, E.DEV, E.ENC
PRE_EPOCHS = 10
# as e39_cross_recipe_head (not imported: it imports e37_verb_head, which runs E37 at import)
DEV_PERSONS = {3, 4, 6}
EGGS = {"Scrambled Eggs", "Herb Omelet with Fried Tomatoes"}
ann = json.loads(Path("data/datasets/captaincook4d/annotations/complete_step_annotations.json").read_text())


def other_recordings():
    out = []
    for rid, rec in ann.items():
        if rec["activity_name"] in EGGS or rec["person_id"] in DEV_PERSONS:
            continue
        f = Path(f"data/emb1/{ENC}/{rid}.npz")
        if not f.exists():
            continue
        z = np.load(f)
        t, e = z["t"], z["e"].astype(np.float32)
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
        steps = [(s["start_time"], s["end_time"], s["description"]) for s in rec["steps"] if s["start_time"] >= 0]
        lab = []
        for ti in t:
            on = [d for a, b, d in steps if a <= ti < b]
            lab.append((verb_family(on[0].split("-")[0]) or verb_family(on[0]) or "other") if on else "none")
        out.append((e, lab))
    return out


def pretrain():
    recs = other_recordings()
    fams = sorted({l for _, lab in recs for l in lab})
    Xall = np.concatenate([e for e, _ in recs])
    mu, sd = Xall.mean(0), Xall.std(0) + 1e-6
    ys = [np.array([fams.index(l) for l in lab]) for _, lab in recs]
    cnt = np.bincount(np.concatenate(ys), minlength=len(fams)).astype(float)
    w = torch.tensor(cnt.sum() / (len(fams) * np.maximum(cnt, 1)), dtype=torch.float32)
    torch.manual_seed(0)
    m = E.TCN(Xall.shape[1], len(fams))
    opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-3)
    loss = nn.CrossEntropyLoss(weight=w)
    rng = np.random.default_rng(0)
    for ep in range(PRE_EPOCHS):
        m.train()
        tot = 0
        for i in rng.permutation(len(recs)):
            x = torch.tensor(((recs[i][0] - mu) / sd).T[None], dtype=torch.float32)
            opt.zero_grad()
            l = loss(m(x)[0].T, torch.tensor(ys[i]))
            l.backward()
            opt.step()
            tot += l.item()
        print("pretrain epoch", ep, f"loss {tot / len(recs):.3f}", flush=True)
    return m.state_dict(), mu, sd, len(recs), fams


def fit_predict(tr, te, init=None):
    """E46's training on dev videos `tr`, optionally from pretrained body `init`; returns argmax per test video."""
    X = {u: F9.data[u][1] for u in DEV}
    y = {u: np.array([LABELS.index(r["gold"] if r["gold"] in STEPS else "other") for r in F9.data[u][0]]) for u in DEV}
    if init:
        mu, sd = init[1], init[2]
    else:
        mu = np.concatenate([X[u] for u in tr]).mean(0)
        sd = np.concatenate([X[u] for u in tr]).std(0) + 1e-6
    T = lambda u: torch.tensor(((X[u] - mu) / sd).T[None], dtype=torch.float32)
    cnt = np.bincount(np.concatenate([y[u] for u in tr]), minlength=len(LABELS)).astype(float)
    w = torch.tensor(np.where(cnt > 0, cnt.sum() / (len(LABELS) * np.maximum(cnt, 1)), 0), dtype=torch.float32)
    P = {v: 0 for v in te}
    for seed in E.SEEDS:
        torch.manual_seed(seed)
        rng = np.random.default_rng(seed)
        m = E.TCN(X[te[0]].shape[1], len(LABELS))
        if init:
            m.load_state_dict({k: v for k, v in init[0].items() if not k.startswith("out.")}, strict=False)
        opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-3)
        loss = nn.CrossEntropyLoss(weight=w)
        for _ in range(E.EPOCHS):
            m.train()
            for u in rng.permutation(tr):
                opt.zero_grad()
                loss(m(T(u))[0].T, torch.tensor(y[u])).backward()
                opt.step()
        m.eval()
        with torch.no_grad():
            for v in te:
                P[v] = P[v] + torch.softmax(m(T(v))[0].T, 1).numpy()
    pr = np.concatenate([P[v].argmax(1) for v in te])
    g = np.concatenate([y[v] for v in te])
    k = g < len(STEPS)
    return (pr[k] == g[k]).sum(), k.sum()


def main():
    init = pretrain()
    L = [f"# E47 — TCN pretrained on the other recipes ({ENC})", "",
         f"Pretraining: {init[3]} non-egg recordings (persons outside dev), {len(init[4])} verb-family labels, "
         f"{PRE_EPOCHS} epochs. Fine-tuning and scratch: E46's settings.", "",
         "| Train → test | TCN from scratch | TCN pretrained | difference |", "|---|---|---|---|"]
    for a, b in (("16", "22"), ("22", "16")):
        tr = [u for u in DEV if u.startswith(a)]
        te = [u for u in DEV if u.startswith(b)]
        s_ok, n = fit_predict(tr, te)
        p_ok, _ = fit_predict(tr, te, init)
        L.append(f"| {a} → {b} | {s_ok / n:.1%} ({s_ok} / {n}) | {p_ok / n:.1%} ({p_ok} / {n}) | {(p_ok - s_ok) / n * 100:+.1f} |")
        print(L[-1], flush=True)
    L += ["", "Per-second argmax on K1-step seconds. Rule (EXPERIMENTS.md E47, fixed before): pretraining helps if "
          "pretrained ≥ scratch + 5 points in both directions."]
    Path(f"results/fusion/e47_pretrain_tcn_{ENC}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
