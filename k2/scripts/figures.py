"""
PNG figures for the experiments with results (EXPERIMENTS.md). Reads only committed results and
cached gate signals; writes results/figures/*.png.

    uv run --with matplotlib python scripts/figures.py

E03: view stability around step starts, per step, gate trade-off. E04 (provisional): from
results/analysis/e04_preview_dev.json until results/runs/devall01/ exists.
"""

import glob
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from k2_bench import segments  # noqa: E402
from k2_bench.paths import CACHE, RESULTS, load_config  # noqa: E402

OUT = RESULTS / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# Reference palette (dataviz skill), light mode; validated: 3 categorical slots all-pairs,
# blue ordinal ramps.
SURFACE, INK, INK2, MUTED, GRID, AXIS = ("#fcfcfb", "#0b0b0b", "#52514e", "#898781",
                                        "#e1e0d9", "#c3c2b7")
CAT = ["#2a78d6", "#eb6834", "#1baf7a"]
RAMP3 = ["#86b6ef", "#2a78d6", "#104281"]
RAMP4 = ["#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]
UNKNOWN = "#d6d5ce"

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 10, "text.color": INK,
    "axes.facecolor": SURFACE, "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 1,
    "xtick.color": MUTED, "ytick.color": INK2, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "legend.fontsize": 9,
})


def titled(fig, title, sub):
    fig.suptitle(title, x=0.02, y=0.98, ha="left", fontsize=12, fontweight="semibold")
    fig.text(0.02, 0.925, sub, ha="left", va="top", fontsize=9, color=INK2)


def save(fig, name, note=None):
    if note:
        fig.text(0.02, 0.015, note, ha="left", va="bottom", fontsize=8, color=MUTED)
    fig.savefig(OUT / name, dpi=200)
    plt.close(fig)
    print(OUT / name)


# ---------------------------------------------------------------- E03: view stability
FPS = 4.0
vids = load_config("splits")["captaincook4d"]["dev"]
segs = segments.load()
offsets = np.arange(-10, 10.001, 0.25)
profiles, by_step, all_s = [], {}, []
for v in vids:
    d = json.load(open(glob.glob(str(CACHE / "gate" / f"{v}_{FPS:g}fps_all_*.json"))[0]))
    t, s = np.array(d["t"]), np.array(d["ssim"], dtype=float)
    s[0] = np.nan
    all_s += list(s[1:])
    for seg in segs[v]:
        a, b = seg["t_start"], seg["t_end"]
        if a + offsets[0] >= t[0] and a + offsets[-1] <= t[-1]:
            profiles.append(np.interp(a + offsets, t, s))
        inside = s[(t >= a) & (t < b)]
        by_step.setdefault(seg["label"], []).extend(inside[~np.isnan(inside)])
P = np.array(profiles)
med, q1, q3 = (np.nanpercentile(P, q, axis=0) for q in (50, 25, 75))

fig, ax = plt.subplots(figsize=(7.5, 4.2))
fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.17)
ax.fill_between(offsets, q1, q3, color=CAT[0], alpha=0.10, lw=0)
ax.plot(offsets, med, color=CAT[0], lw=2, solid_capstyle="round")
ax.axhline(np.median(all_s), color=MUTED, lw=1)
ax.text(10, np.median(all_s) + 0.01, f"all frames {np.median(all_s):.2f}", ha="right",
        va="bottom", fontsize=8, color=INK2)
ax.axvline(0, color=AXIS, lw=1)
i0 = np.argmin(np.abs(offsets))
ax.annotate(f"head moves: {med[i0]:.2f}", (0, med[i0]), (2.2, med[i0] - 0.07), fontsize=9,
            color=INK2, arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.set_xlabel("Seconds from gold step start")
ax.set_ylabel("Consecutive-frame SSIM (higher = steadier)")
ax.set_xlim(-10, 10)
titled(fig, "The view is least stable when a new step starts",
       f"E03 · median and interquartile range over {len(P)} step starts · CaptainCook4D dev, "
       f"14 videos, {FPS:g} fps")
save(fig, "e03_ssim_around_step_start.png")

steps = sorted(by_step, key=lambda k: np.median(by_step[k]))
fig, ax = plt.subplots(figsize=(7.5, 4.2))
fig.subplots_adjust(left=0.17, right=0.95, top=0.80, bottom=0.14)
vals = [np.median(by_step[k]) for k in steps]
ax.barh(steps, vals, height=0.55, color=CAT[0])
for y, v in enumerate(vals):
    ax.text(v + 0.008, y, f"{v:.2f}", va="center", fontsize=9, color=INK2, zorder=3,
            bbox=dict(boxstyle="square,pad=0.1", fc=SURFACE, ec="none"))
ax.axvline(np.median(all_s), color=MUTED, lw=1, zorder=1)
ax.text(np.median(all_s), len(steps) - 0.45, "all frames", ha="center", fontsize=8, color=INK2)
ax.set_xlim(0, 0.75)
ax.set_xlabel("Median consecutive-frame SSIM during the step")
ax.grid(axis="y", visible=False)
titled(fig, "The view is steadiest while mixing and cooking at the pan",
       "E03 · CaptainCook4D dev steps mapped to K1 action classes")
save(fig, "e03_ssim_by_step.png")

# ---------------------------------------------------------------- E03: gate variants
gates = json.load(open(RESULTS / "gate_eval" / "dev.json"))
MAIN = {"PIC: SSIM + depth": "PIC gate (SSIM + depth)",
        "depth score only": "Depth score only",
        "settle s>=0.45 n=1 nov<0.6": "Settle only (best of sweep)",
        "depth score + settle": "Depth + settle",
        "depth score + settle, 3 s heartbeat": "Depth + settle + 3 s heartbeat"}
# label positions (x, y, ha) in data units; the right-hand cluster is labelled from a column
# with leader lines so each label stays tied to its own point
LABEL_AT = {"PIC: SSIM + depth": (7, 94, "left"),
            "depth score + settle": (68, 104, "right"),
            "depth score + settle, 3 s heartbeat": (68, 90, "right"),
            "depth score only": (68, 76, "right"),
            "settle s>=0.45 n=1 nov<0.6": (68, 62, "right")}
CHOSEN = "depth score + settle, 3 s heartbeat"

fig, ax = plt.subplots(figsize=(7.5, 5.0))
fig.subplots_adjust(left=0.10, right=0.97, top=0.79, bottom=0.17)
for k, g in gates.items():
    if k.startswith("settle") and k not in MAIN:
        ax.scatter(100 * g["dropped"], 100 * g["event_recall"]["±2s"], s=22, color=AXIS,
                   lw=0, zorder=2)
for k, label in MAIN.items():
    g = gates[k]
    x, y = 100 * g["dropped"], 100 * g["event_recall"]["±2s"]
    chosen = k == CHOSEN
    ax.scatter(x, y, s=90 if chosen else 50, color=CAT[0] if chosen else MUTED,
               edgecolor=SURFACE, lw=2, zorder=3)
    lx, ly, ha = LABEL_AT[k]
    ax.text(lx, ly, f"{label}\nlongest unseen gap {g['cook_longest_gap_s']:.1f} s",
            ha=ha, va="top", fontsize=9, linespacing=1.4,
            color=INK if chosen else INK2, fontweight="semibold" if chosen else "normal")
    if ha == "right":
        ax.plot([lx + 1, x - 1.2], [ly - 2.5, y], color=AXIS, lw=1, zorder=1)
ax.text(97, 22, "other settle settings", fontsize=8, color=MUTED, ha="right")
ax.set_xlim(0, 100)
ax.set_ylim(0, 108)
ax.set_xlabel("Frames dropped (%) → less compute")
ax.set_ylabel("Step starts with a forward within ±2 s (%)")
nohb, hb = gates["depth score + settle"], gates[CHOSEN]
titled(fig, f"The 3 s heartbeat costs {100 * (nohb['dropped'] - hb['dropped']):.0f} points of "
       "dropped frames to bound the unseen gap",
       f"E03 · recall unchanged ({100 * hb['event_recall']['±2s']:.0f} %); without it the pan "
       f"goes unseen for up to {nohb['cook_longest_gap_s']:.0f} s\nRecall counts "
       "event-driven forwards only (heartbeat frames excluded) · dev, 231 step starts, 4 fps")
save(fig, "e03_gate_tradeoff.png",
     "Settle sweep tuned on dev only; operating point to be confirmed on test.\n"
     "Heartbeat gaps overshoot by up to one frame interval (0.23–0.27 s at 4 fps): 3 s → 3.24 s.")

fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.8), sharey=True)
fig.subplots_adjust(left=0.23, right=0.98, top=0.76, bottom=0.19, wspace=0.18)
labels = list(MAIN.values())[::-1]
keys = list(MAIN)[::-1]
cols = [CAT[0] if k == CHOSEN else MUTED for k in keys]
panels = [("Frames dropped (%)", [100 * gates[k]["dropped"] for k in keys], "{:.0f}", 115),
          ("Recall ±2 s (%)", [100 * gates[k]["event_recall"]["±2s"] for k in keys], "{:.0f}",
           115),
          ("Longest gap while cooking (s)", [gates[k]["cook_longest_gap_s"] for k in keys],
           "{:.1f}", 115)]
for ax, (title, vals, fmt, _) in zip(axes, panels):
    ax.barh(labels, vals, height=0.55, color=cols)
    top = max(vals)
    for y, v in enumerate(vals):
        ax.text(v + top * 0.02, y, fmt.format(v), va="center", fontsize=8.5, color=INK2)
    ax.set_xlim(0, 115)
    ax.set_xticks(range(0, 101, 25))
    ax.set_title(title, fontsize=9.5, color=INK2, loc="left")
    ax.grid(axis="y", visible=False)
titled(fig, "Only the heartbeat bounds the time the egg goes unseen",
       "E03 · gate variants on dev · chosen operating point in blue")
save(fig, "e03_gate_variants.png",
     "Recall: step starts with an event-driven forward within ±2 s (heartbeat frames excluded).\n"
     "Heartbeat gaps overshoot by up to one frame interval (0.23–0.27 s at 4 fps): 3 s → 3.24 s.")

# recall as the timing tolerance widens
TIMING = {"PIC: SSIM + depth": "PIC gate",
          "depth score only": "Depth score only",
          "settle s>=0.45 n=1 nov<0.6": "Settle only",
          CHOSEN: "Depth + settle + 3 s heartbeat"}
LINE = dict(zip(TIMING, [CAT[1], CAT[2], "#eda100", CAT[0]]))
fig, ax = plt.subplots(figsize=(7.5, 4.6))
fig.subplots_adjust(left=0.10, right=0.97, top=0.80, bottom=0.17)
for k, label in TIMING.items():
    rec = gates[k]["event_recall"]
    tol = sorted(float(x.strip("±s")) for x in rec)
    y = [100 * rec[f"±{x:g}s"] for x in tol]
    ax.plot(tol, y, color=LINE[k], lw=2, solid_capstyle="round", zorder=2, label=label)
    ax.scatter(tol, y, s=36, color=LINE[k], edgecolor=SURFACE, lw=2, zorder=3)
ch = gates[CHOSEN]["event_recall"]
for x in (1, 2):
    ax.annotate(f"{100 * ch[f'±{x}s']:.0f} %", (x, 100 * ch[f"±{x}s"]),
                (x + 0.25, 100 * ch[f"±{x}s"] - 9), fontsize=9, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=1))
ax.legend(loc="lower right", handlelength=1.6)
ax.set_xlim(0.3, 5.2)
ax.set_ylim(0, 105)
ax.set_xticks([0.5, 1, 1.5, 2, 3, 5], ["±0.5", "±1", "±1.5", "±2", "±3", "±5"])
ax.set_xlabel("Tolerance around the gold step start (s)")
ax.set_ylabel("Step starts with an event-driven forward (%)")
titled(fig, "Most key moments are caught within 1–2 s of the step start",
       "E03 · event recall by timing tolerance (heartbeat frames excluded) · dev, 231 step "
       "starts, 4 fps")
save(fig, "e03_recall_by_tolerance.png",
     "PIC gate forwards ~95 % of frames, so its recall is trivially 100 %. Depth + settle "
     "without the heartbeat\nhas the same curve as with it (one shared heartbeat, E03b).")

# ---------------------------------------------------------------- E04
NAMES = {"colour_floor": "Colour floor", "clip_l14": "CLIP ViT-L/14",
         "siglip2_so400m": "SigLIP 2 So400m", "dinov2_l14": "DINOv2 ViT-L/14",
         "qwen3vl_8b_or": "Qwen3-VL 8B", "qwen35_9b_or": "Qwen3.5 9B",
         "gemma4_26b_or": "Gemma 4 26B-A4B", "gemma4_31b_or": "Gemma 4 31B",
         "qwen36_27b_or": "Qwen3.6 27B", "gemini_flash_ceiling": "Gemini 3.8 Flash (ceiling)",
         "gemma4_e4b_mlx4": "Gemma 4 E4B 4-bit (PIC)", "gemma4_e2b_mlx4": "Gemma 4 E2B 4-bit",
         "qwen35_4b_mlx4": "Qwen3.5 4B 4-bit", "qwen35_2b_mlx4": "Qwen3.5 2B 4-bit",
         "molmo2_8b_mlx4": "Molmo2 8B 4-bit"}
WHERE = {"OpenRouter": "OpenRouter", "Mac (MLX)": "Mac (MLX)", "mps": "Mac (PyTorch)"}
EGG = ["liquid", "coagulating", "solid", "scorched", "unknown"]
run = json.load(open(RESULTS / "runs" / "devall01" / "metrics.json"))
meta = json.load(open(RESULTS / "runs" / "devall01" / "meta.json"))
SUB = "dev, 14 videos, VLMs every 4 s"
models = []
for mid, m in run["models"].items():
    ran = meta["models"][mid].get("ran_on", "mps")
    models.append({"id": mid, "name": NAMES.get(mid, mid), "m": m,
                   "ran_on": WHERE[ran.split(" (")[0] if ran.startswith("OpenRouter") else ran]})
NOTE = "Gemini 3.1 Pro not included: stopped at 7 of 14 videos (API budget)."

ms = [x for x in models if x["m"]["k2_memory"] and x["m"]["k2_memory"]["boundaries_per_min"]]
for x in ms:
    k = x["m"]["k2_memory"]
    x["f1"], x["chance"] = k["boundary_f1"]["±5s"], k["chance_f1"]["±5s"]
ms.sort(key=lambda x: x["f1"] - x["chance"])
fig, ax = plt.subplots(figsize=(7.5, 5.6))
fig.subplots_adjust(left=0.30, right=0.97, top=0.79, bottom=0.13)
for y, x in enumerate(ms):
    ax.plot([x["chance"], x["f1"]], [y, y], color=GRID, lw=2, zorder=1)
    ax.text(max(x["f1"], x["chance"]) + 0.008, y, f"{x['f1'] - x['chance']:+.2f}", va="center",
            fontsize=8.5, color=INK2)
ax.scatter([x["chance"] for x in ms], range(len(ms)), s=50, color=AXIS, edgecolor=SURFACE,
           lw=2, zorder=3, label="Chance (own boundaries, shifted at random)")
ax.scatter([x["f1"] for x in ms], range(len(ms)), s=60, color=CAT[0], edgecolor=SURFACE, lw=2,
           zorder=3, label="Model")
ax.set_yticks(range(len(ms)), [x["name"] for x in ms])
ax.set_xlim(0.1, 0.36)
ax.set_xlabel("Boundary F1 at ±5 s (K2 segment starts vs gold step starts)")
ax.grid(axis="y", visible=False)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2)
titled(fig, "K2's segment boundaries beat chance only modestly",
       "E04 · K2 alone (no K1) · number = margin over chance · " + SUB)
save(fig, "e04_boundary_vs_chance.png", NOTE)

ms = [x for x in models if x["m"].get("action")]
ms.sort(key=lambda x: x["m"]["action"]["macro_f1"])
where = ["OpenRouter", "Mac (MLX)", "Mac (PyTorch)"]
fig, ax = plt.subplots(figsize=(7.5, 5.4))
fig.subplots_adjust(left=0.30, right=0.95, top=0.82, bottom=0.13)
vals = [x["m"]["action"]["macro_f1"] for x in ms]
ax.barh([x["name"] for x in ms], vals, height=0.55,
        color=[CAT[where.index(x["ran_on"])] for x in ms])
for y, v in enumerate(vals):
    ax.text(v + 0.004, y, f"{v:.2f}", va="center", fontsize=9, color=INK2)
ax.set_xlim(0, 0.42)
ax.set_xlabel("Step recognition, macro-F1 (frame level, K1 action classes)")
ax.grid(axis="y", visible=False)
for c, w in zip(CAT, where):
    ax.bar(0, 0, color=c, label=w)
ax.legend(title="Ran on", loc="lower right", title_fontsize=9)
titled(fig, "Step recognition stays low for every model after stand-in alignment",
       "E04 · K2 + Fusion stand-in (text similarity to K1 labels) · " + SUB)
save(fig, "e04_step_recognition.png", NOTE + " Colour floor and DINOv2 have no text side.")

ms = [x for x in models if x["id"] not in ("colour_floor", "dinov2_l14")]
for x in ms:
    c = x["m"]["egg_by_gold_step"].get("cook", {})
    n = sum(c.values()) or 1
    x["egg"] = [100 * c.get(e, 0) / n for e in EGG]
ms.sort(key=lambda x: x["egg"][-1])
fig, ax = plt.subplots(figsize=(7.5, 5.8))
fig.subplots_adjust(left=0.30, right=0.97, top=0.77, bottom=0.12)
left = np.zeros(len(ms))
for j, (state, c) in enumerate(zip(EGG, RAMP4 + [UNKNOWN])):
    w = np.array([x["egg"][j] for x in ms])
    ax.barh([x["name"] for x in ms], w, left=left, height=0.55, color=c, edgecolor=SURFACE,
            lw=2, label=state)
    for y, (l0, wi) in enumerate(zip(left, w)):
        if wi >= 9:
            ax.text(l0 + wi / 2, y, f"{wi:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if j in (1, 2, 3) else INK)
    left += w
ax.set_xlim(0, 100)
ax.set_xlabel("Share of frames during the gold `cook` step (%)")
ax.grid(axis="y", visible=False)
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=5, fontsize=8.5)
titled(fig, "Models rarely describe the egg as setting",
       "E04 · egg state after stand-in alignment, while the egg is cooking · no egg-state gold "
       "yet")
save(fig, "e04_egg_during_cook.png", NOTE)
