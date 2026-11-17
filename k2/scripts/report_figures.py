"""Inline SVG figures for results/report/index.html (between <!--FIG:name--> markers).
Colours are CSS variables of the page (--s1 / --s2 / --s3 categorical, --ok / --mid / --bad
for true / partly / false), so the figures follow light and dark mode. Numbers are copied from
EXPERIMENTS.md; update them here and re-run.
Usage: python3 scripts/report_figures.py
"""
import math
import re
from pathlib import Path

PAGE = Path("results/report/index.html")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def bars_delta(rows, ref_label):
    """Horizontal bars of change vs a reference, with the ±5-point noise band."""
    W, L, R, H, top = 820, 370, 40, 26, 30
    lo, hi = -15, 15
    x = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    h = top + H * len(rows) + 40
    out = [f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="Change in understanding score">',
           f'<rect x="{x(-5):.1f}" y="{top - 6}" width="{x(5) - x(-5):.1f}" height="{H * len(rows) + 6}" fill="var(--band)"/>',
           f'<text x="{(x(-5) + x(5)) / 2:.1f}" y="{top - 12}" text-anchor="middle" class="ax">noise band (±5 points)</text>']
    for v in (-15, -10, -5, 0, 5, 10, 15):
        out.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top - 6}" y2="{top + H * len(rows)}" class="grid"/>'
                   f'<text x="{x(v):.1f}" y="{top + H * len(rows) + 16}" text-anchor="middle" class="ax">{v:+d}</text>')
    out.append(f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{top - 6}" y2="{top + H * len(rows)}" class="zero"/>')
    for i, (label, d, grp, tip) in enumerate(rows):
        y = top + i * H
        x0, x1 = sorted((x(0), x(d)))
        out.append(f'<g class="hov"><title>{esc(label)}: {d:+d} points. {esc(tip)}</title>'
                   f'<rect x="0" y="{y}" width="{W}" height="{H}" fill="transparent"/>'
                   f'<text x="{L - 8}" y="{y + H / 2 + 4}" text-anchor="end" class="lab">{esc(label)}</text>'
                   f'<rect x="{x0:.1f}" y="{y + 6}" width="{max(x1 - x0, 2):.1f}" height="{H - 12}" rx="3" fill="var(--s{grp})"/>'
                   f'<text x="{(x1 + 6) if d >= 0 else (x0 - 6):.1f}" y="{y + H / 2 + 4}" text-anchor="{"start" if d >= 0 else "end"}" class="val">{d:+d}</text></g>')
    out.append(f'<text x="{x(0):.1f}" y="{h - 4}" text-anchor="middle" class="ax">points vs {esc(ref_label)}</text></svg>')
    return "\n".join(out)


def scatter_size(points):
    W, L, R, T, B = 760, 56, 150, 16, 44
    H = 300
    xs = lambda b: L + (math.log10(b) - math.log10(1.5)) / (math.log10(40) - math.log10(1.5)) * (W - L - R)
    ys = lambda v: T + (45 - v) / (45 - 20) * (H - T - B)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Model size against understanding score">']
    for v in (20, 25, 30, 35, 40, 45):
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{ys(v):.1f}" y2="{ys(v):.1f}" class="grid"/>'
                   f'<text x="{L - 8}" y="{ys(v) + 4:.1f}" text-anchor="end" class="ax">{v} %</text>')
    for b in (2, 4, 8, 16, 32):
        out.append(f'<text x="{xs(b):.1f}" y="{H - B + 18}" text-anchor="middle" class="ax">{b}B</text>')
    out.append(f'<text x="{(L + W - R) / 2:.1f}" y="{H - 6}" text-anchor="middle" class="ax">parameters (log scale)</text>')
    fams = {}
    for name, b, v, fam in points:
        fams.setdefault(fam, []).append((b, v, name))
    for k, (fam, pts) in enumerate(fams.items(), 1):
        pts.sort()
        if len(pts) > 1 and fam != "Other":
            d = " ".join(f"{'M' if i == 0 else 'L'}{xs(b):.1f},{ys(v):.1f}" for i, (b, v, _) in enumerate(pts))
            out.append(f'<path d="{d}" fill="none" stroke="var(--s{k})" stroke-width="2"/>')
        for b, v, name in pts:
            out.append(f'<g class="hov"><title>{esc(name)}: {v} %</title>'
                       f'<circle cx="{xs(b):.1f}" cy="{ys(v):.1f}" r="12" fill="transparent"/>'
                       f'<circle cx="{xs(b):.1f}" cy="{ys(v):.1f}" r="5" fill="var(--s{k})" stroke="var(--surface)" stroke-width="2"/>'
                       f'<text x="{xs(b) + 8:.1f}" y="{ys(v) - 7:.1f}" class="lab sm">{esc(name.replace("Qwen3.5 ", "").replace("Qwen3.6 ", "").replace("Gemma 4 ", ""))}</text></g>')
        lb, lv, _ = pts[-1]
        out.append(f'<text x="{W - R + 12}" y="{T + 18 * k:.1f}" class="lab"><tspan fill="var(--s{k})">●</tspan> {esc(fam)}</text>')
    out.append("</svg>")
    return "\n".join(out)


def stacked(rows):
    W, L, R, H, top = 760, 230, 20, 28, 26
    h = top + H * len(rows) + 10
    x = lambda p: L + p / 100 * (W - L - R)
    keys = [("true", "ok"), ("partly", "mid2"), ("false", "bad2")]
    out = [f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="Share of notes true, partly true, false">']
    for k, (name, var) in enumerate(keys):
        out.append(f'<text x="{L + 110 * k}" y="14" class="lab"><tspan fill="var(--{var})">■</tspan> {name}</text>')
    for i, row in enumerate(rows):
        if row is None:
            continue
        label, vals = row
        y = top + i * H
        acc = 0
        out.append(f'<text x="{L - 8}" y="{y + H / 2 + 4}" text-anchor="end" class="lab">{esc(label)}</text>')
        for (name, var), v in zip(keys, vals):
            out.append(f'<g class="hov"><title>{esc(label)}: {v} % {name}</title>'
                       f'<rect x="{x(acc):.1f}" y="{y + 4}" width="{max(x(acc + v) - x(acc) - 2, 0):.1f}" height="{H - 8}" rx="2" fill="var(--{var})"/>'
                       + (f'<text x="{(x(acc) + x(acc + v)) / 2:.1f}" y="{y + H / 2 + 4}" text-anchor="middle" class="in">{v}</text>' if v >= 6 else "")
                       + "</g>")
            acc += v
    out.append("</svg>")
    return "\n".join(out)


def grouped(models, series):
    W, L, T, B, H = 760, 50, 30, 40, 250
    n, m = len(models), len(series)
    gw = (W - L - 20) / n
    bw = min(42, gw / (m + 1))
    lo, hi = 0, 30
    y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Lift over chance by memory rule">']
    for k, (name, _) in enumerate(series, 1):
        out.append(f'<text x="{L + 220 * (k - 1)}" y="14" class="lab"><tspan fill="var(--s{k})">■</tspan> {esc(name)}</text>')
    for v in range(0, hi + 1, 10):
        out.append(f'<line x1="{L}" x2="{W - 20}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="grid"/>'
                   f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" class="ax">+{v}</text>')
    for i, mod in enumerate(models):
        cx = L + gw * i + gw / 2
        out.append(f'<text x="{cx:.1f}" y="{H - B + 18}" text-anchor="middle" class="lab">{esc(mod)}</text>')
        for k, (name, vals) in enumerate(series):
            bx = cx - (m * bw + (m - 1) * 2) / 2 + k * (bw + 2)
            v = vals[i]
            out.append(f'<g class="hov"><title>{esc(mod)}, {esc(name)}: +{v} points over chance</title>'
                       f'<rect x="{bx:.1f}" y="{y(v):.1f}" width="{bw:.1f}" height="{y(0) - y(v):.1f}" rx="3" fill="var(--s{k + 1})"/>'
                       f'<text x="{bx + bw / 2:.1f}" y="{y(v) - 5:.1f}" text-anchor="middle" class="val">+{v}</text></g>')
    out.append("</svg>")
    return "\n".join(out)


FIGS = {
    "delta": bars_delta([
        ("Call the VLM at key moments, not a clock (E06)", 5, 1, "Qwen3.5 4B: 37 % on the 4 s clock vs 42 % (3 passes) at gate moments"),
        ("Call at every key moment, 2.2× calls (E06 C)", -2, 1, "42 % vs 44 % (same reader pass)"),
        ("Call event frames first (E13)", -6, 1, "36 % vs 42 %, 3 passes"),
        ("Model flags 'changed?' (E14)", -3, 1, "39 % vs 42 %, 3 passes"),
        ("Changed flag, no call cap (E14c)", -3, 1, "39 % vs 42 %, 3 passes"),
        ("Store a list of items in use (E08 run 3)", -9, 2, "35 % vs 44 %"),
        ("Light model decides memory cuts (E15b)", -11, 2, "33 % vs 44 %"),
        ("Text and light-model cuts together (E15d)", -3, 2, "41 % vs 44 %"),
        ("Look again, EmbeddingGemma retrieval (E18g)", -4, 2, "38 % vs 42 %, 3 passes"),
        ("Look again, SigLIP 2 retrieval (E18s)", 3, 2, "45 % vs 42 %, 3 passes"),
        ("Merge only changes < 3 s, not < 6 s (E24)", 3, 2, "45 % vs 42 %, 3 passes; timing better: within 10 s 18 vs 13 %, onset 16 vs 12 %"),
        ("Anchored things, names-only list (E21)", 4, 2, "46 % vs 42 %, 2 passes; every part better: timing error 26 → 19 s, false yes 15 → 10 %"),
        ("Ask for non-recipe actions too (E26)", 2, 2, "44 % vs 42 %, 1 pass; false yes 15 → 6 %; note truth pending"),
    ], "the reference run"),
    "size": scatter_size([
        ("Qwen3.5 2B", 2, 25, "Qwen3.5 / 3.6"), ("Qwen3.5 4B", 4, 37, "Qwen3.5 / 3.6"),
        ("Qwen3.5 9B", 9, 33, "Qwen3.5 / 3.6"), ("Qwen3.6 27B", 27, 30, "Qwen3.5 / 3.6"),
        ("Gemma 4 E2B", 2, 28, "Gemma 4"), ("Gemma 4 E4B", 4, 27, "Gemma 4"),
        ("Gemma 4 26B", 26, 36, "Gemma 4"), ("Gemma 4 31B", 31, 28, "Gemma 4"),
        ("Qwen3-VL 8B", 8, 40, "Other"), ("Molmo 2 8B", 8, 29, "Other"),
    ]),
    "truth": stacked([
        ("My labels, 56 notes of the 4B", (61, 32, 7)),
        ("Judge, original prompt", (11, 73, 16)),
        ("Judge, at my standard", (43, 36, 21)),
        None,
        ("Gemini Flash", (57, 34, 9)),
        ("Qwen3.5 4B", (42, 31, 27)),
        ("Qwen3.5 2B", (38, 32, 30)),
        ("Qwen3-VL 8B", (29, 45, 26)),
    ]),
    "lift": grouped(["Gemini Flash", "Qwen3.5 4B", "Qwen3-VL 8B", "Qwen3.5 2B"],
                    [("now: merge changes < 6 s", [16, 16, 12, 19]),
                     ("merge changes < 3 s", [22, 17, 24, 18])]),
}

if __name__ == "__main__":
    s = PAGE.read_text()
    for name, svg in FIGS.items():
        s = re.sub(rf"<!--FIG:{name}-->.*?<!--/FIG:{name}-->",
                   lambda _m, n=name, v=svg: f"<!--FIG:{n}-->{v}<!--/FIG:{n}-->", s, flags=re.S)
    PAGE.write_text(s)
    print("figures written")
