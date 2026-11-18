"""E46: a causal temporal conv net replaces FU9's per-second linear head (k2/EXPERIMENTS.md E46). No API; CPU.

Per video, leave one video out over the 14 dev videos (as FU9). Model (fixed before, no tuning): dropout 0.5 on
the input, linear to 64, 6 residual causal dilated conv layers (kernel 3, dilation 1…32: ≈ 127 s of past, no
future), linear to FU9's LABELS. Class-balanced cross-entropy, Adam lr 1e-3, weight decay 1e-3, 60 epochs,
whole videos as sequences; mean of 3 seeds' softmax. Features standardised on the training videos. Writes
data/e44_post/tcn_{enc}/{v}.npz for `fu9_soft.py {enc} post:data/e44_post/tcn_{enc}`.
Usage: uv run python scripts/fusion/e46_tcn.py siglip2_so400m
"""
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ENC = sys.argv[1]
sys.argv = [sys.argv[0], ENC, "post"]
sys.path.insert(0, "scripts/fusion")
import fu9_soft as F9  # noqa: E402  (per-second gold, FU9's LABELS)

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
H, LAYERS, EPOCHS, SEEDS = 64, 6, 60, (0, 1, 2)
torch.set_num_threads(8)


class TCN(nn.Module):
    def __init__(self, d, k):
        super().__init__()
        self.drop = nn.Dropout(0.5)
        self.inp = nn.Conv1d(d, H, 1)
        self.convs = nn.ModuleList(nn.Conv1d(H, H, 3, dilation=2 ** i) for i in range(LAYERS))
        self.out = nn.Conv1d(H, k, 1)

    def forward(self, x):  # x: (1, d, T)
        h = self.inp(self.drop(x))
        for i, c in enumerate(self.convs):
            pad = 2 * 2 ** i  # left pad only: causal
            h = h + torch.relu(c(nn.functional.pad(h, (pad, 0))))
        return self.out(h)


def run(v, tr=None):
    tr = tr or [u for u in DEV if u != v]
    X = {u: F9.data[u][1] for u in DEV}
    y = {u: np.array([LABELS.index(r["gold"] if r["gold"] in STEPS else "other") for r in F9.data[u][0]]) for u in DEV}
    mu = np.concatenate([X[u] for u in tr]).mean(0)
    sd = np.concatenate([X[u] for u in tr]).std(0) + 1e-6
    T = lambda u: torch.tensor(((X[u] - mu) / sd).T[None], dtype=torch.float32)
    cnt = np.bincount(np.concatenate([y[u] for u in tr]), minlength=len(LABELS)).astype(float)
    w = torch.tensor(np.where(cnt > 0, cnt.sum() / (len(LABELS) * np.maximum(cnt, 1)), 0), dtype=torch.float32)
    P = 0
    for seed in SEEDS:
        torch.manual_seed(seed)
        rng = np.random.default_rng(seed)
        m = TCN(X[v].shape[1], len(LABELS))
        opt = torch.optim.Adam(m.parameters(), lr=1e-3, weight_decay=1e-3)
        loss = nn.CrossEntropyLoss(weight=w)
        for _ in range(EPOCHS):
            m.train()
            for u in rng.permutation(tr):
                opt.zero_grad()
                loss(m(T(u))[0].T, torch.tensor(y[u])).backward()
                opt.step()
        m.eval()
        with torch.no_grad():
            P = P + torch.softmax(m(T(v))[0].T, 1).numpy()
    return P / len(SEEDS), y[v]


def main():
    d = Path(f"data/e44_post/tcn_{ENC}")
    d.mkdir(parents=True, exist_ok=True)
    ok = n = 0
    for v in DEV:
        P, g = run(v)
        np.savez(d / f"{v}.npz", t=np.array([r["t"] for r in F9.data[v][0]]), P=P, classes=np.array(LABELS))
        m = g < len(STEPS)
        ok += (P.argmax(1)[m] == g[m]).sum()
        n += m.sum()
        print(v, f"argmax on K1-step seconds so far {ok / n:.0%}", flush=True)


if __name__ == "__main__":
    main()
