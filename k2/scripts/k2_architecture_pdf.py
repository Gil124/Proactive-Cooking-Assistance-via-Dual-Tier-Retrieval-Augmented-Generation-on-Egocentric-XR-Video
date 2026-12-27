"""K2 architecture explainer, part by part (results/report/K2_architecture.pdf).

Part 1 of the method document: what K2 is, each part with a real example from the development logs, the evidence
behind every decision (a table or chart each), the formal merge rule, the whole architecture, and what sits around it
(reader, judge, Fusion). Written for a reader without the project's context: no experiment ids or dates in the text;
the appendix maps each table and figure to its experiment in EXPERIMENTS.md. Facts: Notes/19-k2-design.md,
config/k2_observe.yaml, config/k2_memory.yaml, src/k2_bench/memory.py, EXPERIMENTS.md.
Usage: uv run --with reportlab python scripts/k2_architecture_pdf.py
"""
import json

from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

FONTS = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("Body", FONTS + "Arial.ttf"))
pdfmetrics.registerFont(TTFont("Body-Bold", FONTS + "Arial Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-Italic", FONTS + "Arial Italic.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-Bold")

INK, MUTED, RULE = colors.HexColor("#1f2328"), colors.HexColor("#57606a"), colors.HexColor("#d0d7de")
K2C, FUC, K1C, TESTC = colors.HexColor("#dbeafe"), colors.HexColor("#fde68a"), colors.HexColor("#dcfce7"), colors.HexColor("#f3e8ff")
H1 = ParagraphStyle("h1", fontName="Body-Bold", fontSize=15, leading=19, spaceBefore=10, spaceAfter=6, textColor=INK)
H2 = ParagraphStyle("h2", fontName="Body-Bold", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=3, textColor=INK)
P = ParagraphStyle("p", fontName="Body", fontSize=9.6, leading=13.4, spaceAfter=5, textColor=INK, alignment=TA_LEFT)
SMALL = ParagraphStyle("s", parent=P, fontSize=8.2, leading=11, textColor=MUTED)
CELL = ParagraphStyle("c", parent=P, fontSize=8.2, leading=10.6, spaceAfter=0)
CODE = ParagraphStyle("code", fontName="Courier", fontSize=7.6, leading=9.6, textColor=INK, backColor=colors.HexColor("#f6f8fa"),
                      borderPadding=5, leftIndent=4, rightIndent=4, spaceBefore=3, spaceAfter=7)
W = A4[0] - 36 * mm


def para(t, s=P):
    return [CondPageBreak(95 * mm), Paragraph(t, s)] if s is H1 else Paragraph(t, s)


def bullets(items):
    return [Paragraph(f"• {t}", ParagraphStyle("b", parent=P, leftIndent=10, firstLineIndent=-7, spaceAfter=2.5)) for t in items]


def table(rows, widths, head=True):
    t = Table([[Paragraph(str(c), CELL) for c in r] for r in rows], colWidths=[w * W for w in widths], repeatRows=1 if head else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if head:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f6f8fa")), ("FONTNAME", (0, 0), (-1, 0), "Body-Bold")]
    t.setStyle(TableStyle(st))
    return t


def code(text):
    return Preformatted(text, CODE)


def box(d, x, y, w, h, label, fill, sub=None, bold=True):
    d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=fill, strokeColor=colors.HexColor("#8c959f"), strokeWidth=0.6))
    ty = y + h / 2 + (3 if sub else -3)
    d.add(String(x + w / 2, ty, label, fontName="Body-Bold" if bold else "Body", fontSize=8.4, fillColor=INK, textAnchor="middle"))
    if sub:
        for k, s in enumerate(sub if isinstance(sub, list) else [sub]):
            d.add(String(x + w / 2, ty - 10 - 9 * k, s, fontName="Body", fontSize=6.8, fillColor=MUTED, textAnchor="middle"))


def arrow(d, x1, y1, x2, y2, label=None, dash=False):
    d.add(Line(x1, y1, x2, y2, strokeColor=MUTED, strokeWidth=0.9, strokeDashArray=[3, 2] if dash else None))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    p = [x2, y2, x2 - 6 * math.cos(a - 0.4), y2 - 6 * math.sin(a - 0.4), x2 - 6 * math.cos(a + 0.4), y2 - 6 * math.sin(a + 0.4)]
    d.add(Polygon(p, fillColor=MUTED, strokeColor=MUTED, strokeWidth=0.5))
    if label:
        d.add(String((x1 + x2) / 2 + 3, (y1 + y2) / 2 + 3, label, fontName="Body", fontSize=6.6, fillColor=MUTED))


BAR, BAR_HI, BAR_OTHER = colors.HexColor("#a9c8ef"), colors.HexColor("#2a78d6"), colors.HexColor("#eb6834")  # dataviz palette slots 1, 2


def fig_modules():
    d = Drawing(W, 120)
    box(d, 10, 70, 120, 40, "K1: recipe knowledge", K1C, ["steps, ingredients, task graph", "from the written recipe, offline"])
    box(d, 10, 10, 120, 40, "K2: real-time memory", K2C, ["what is visibly happening, when", "from the camera, no recipe"])
    box(d, 200, 40, 120, 40, "Fusion", FUC, ["compares the two", "skipped step, wrong order, next step"])
    box(d, 380, 40, 95, 40, "Assistant", colors.white, ["speaks to the cook", "(glasses)"])
    arrow(d, 130, 90, 200, 66)
    arrow(d, 130, 30, 200, 54)
    arrow(d, 320, 60, 380, 60)
    return d


def fig_models():
    """Understanding score by observer model, same setup for all (one reading pass, 14 development videos)."""
    rows = [("Gemini Flash (commercial)", "size not disclosed", 41), ("Qwen3-VL 8B", "8B", 40), ("Qwen3.5 4B (chosen)", "4B", 37),
            ("Gemini 3.1 Pro (commercial)*", "size not disclosed", 36), ("Gemma 4 26B", "26B (4B active)", 36), ("Qwen3.5 9B", "9B", 33),
            ("Qwen3.6 27B", "27B", 30), ("Molmo2 8B", "8B", 29), ("Gemma 4 E2B", "≈ 2B effective", 28), ("Gemma 4 31B", "31B", 28),
            ("Gemma 4 E4B", "≈ 4B effective", 27), ("Qwen3.5 2B", "2B", 25)]
    rh, x0, bw = 21, 200, 230
    d = Drawing(W, rh * len(rows) + 28)
    top = rh * len(rows) + 10
    for g in (0, 10, 20, 30, 40, 50):
        d.add(Line(x0 + bw * g / 50, 6, x0 + bw * g / 50, top, strokeColor=RULE, strokeWidth=0.3))
        d.add(String(x0 + bw * g / 50, -2, f"{g}", fontName="Body", fontSize=6.4, fillColor=MUTED, textAnchor="middle"))
    for k, (name, size, v) in enumerate(rows):
        y = top - (k + 1) * rh
        hi = "chosen" in name
        d.add(String(x0 - 8, y + 5, name, fontName="Body-Bold" if hi else "Body", fontSize=7.6, fillColor=INK, textAnchor="end"))
        d.add(String(x0 - 8, y - 3.5, size, fontName="Body", fontSize=6.2, fillColor=MUTED, textAnchor="end"))
        d.add(Rect(x0, y - 4, bw * v / 50, rh - 7, fillColor=BAR_HI if hi else BAR, strokeColor=None))
        d.add(String(x0 + bw * v / 50 + 4, y + 1, f"{v} %", fontName="Body", fontSize=7.2, fillColor=INK))
    d.add(String(x0 + bw + 8, -2, "understanding score (%)", fontName="Body", fontSize=6.4, fillColor=MUTED))
    return d


def fig_levers():
    """Change in the understanding score (points) from changing one part of K2."""
    rows = [("memory", "Merge rule: drop entries < 3 s instead of < 6 s (4 s clock)", 11),
            ("memory", "Entry keeps up to 2 later notes (\"claims\")†", 7),
            ("memory", "Item list shows names only, not states", 4),
            ("memory", "Same merge rule, with an 8B observer instead", 4),
            ("memory", "Same merge rule, with the gate schedule", 3),
            ("memory", "Cut entries only where the image changes", -11),
            ("model", "Bigger model, same family: 9B instead of 4B", -4),
            ("model", "Biggest model tested: 31B instead of 4B", -9),
            ("schedule", "Look again at the frames when asked (best variant)", 3),
            ("schedule", "Gate instead of a plain 4 s clock (with the 3 s rule)", -3),
            ("schedule", "No cap on the number of looks", -3),
            ("schedule", "Model flags its own changes", -3),
            ("schedule", "Look only at detected events", -6)]
    rh, xm, sc = 14, 355, 6.0
    d = Drawing(W, rh * len(rows) + 40)
    top = rh * len(rows) + 22
    for k, (side, name, v) in enumerate(rows):
        y = top - (k + 1) * rh
        c = BAR_HI if side == "memory" else BAR_OTHER
        d.add(String(xm - 12 * sc - 22, y + 1, name, fontName="Body", fontSize=7.0, fillColor=INK, textAnchor="end"))
        x = xm if v >= 0 else xm + v * sc
        d.add(Rect(x, y - 2, abs(v) * sc, rh - 5, fillColor=c, strokeColor=None))
        d.add(String(xm + v * sc + (3 if v >= 0 else -3), y + 0.5, f"{v:+d}", fontName="Body", fontSize=6.8, fillColor=INK,
                     textAnchor="start" if v >= 0 else "end"))
    d.add(Line(xm, 4, xm, top, strokeColor=MUTED, strokeWidth=0.6))
    for g in (-10, -5, 5, 10):
        d.add(String(xm + g * sc, -4, f"{g:+d}", fontName="Body", fontSize=6.2, fillColor=MUTED, textAnchor="middle"))
    d.add(Rect(10, top + 6, 8, 7, fillColor=BAR_HI, strokeColor=None))
    d.add(String(22, top + 7, "memory (what is stored, how notes become entries)", fontName="Body", fontSize=6.8, fillColor=INK))
    d.add(Rect(230, top + 6, 8, 7, fillColor=BAR_OTHER, strokeColor=None))
    d.add(String(242, top + 7, "model size or when / how often to look", fontName="Body", fontSize=6.8, fillColor=INK))
    return d


def fig_pipeline():
    d = Drawing(W, 250)
    y = 200
    box(d, 0, y, 85, 40, "Head camera", colors.white, ["head-mounted"])
    box(d, 105, y, 85, 40, "1 frame / s", colors.white, ["decoded as it arrives"])
    box(d, 210, y, 100, 40, "When to look", K2C, ["latest frame every 4 s"])
    box(d, 330, y, 150, 40, "Observer (Qwen3.5 4B)", K2C, ["one look ≈ 3.5 s on a laptop", "writes Food / Action / Thing"])
    arrow(d, 85, y + 20, 105, y + 20)
    arrow(d, 190, y + 20, 210, y + 20)
    arrow(d, 310, y + 20, 330, y + 20)
    y2 = 115
    box(d, 330, y2, 150, 44, "Item list (code)", K2C, ["≤ 8 things, names only", "same thing? = number / new"])
    box(d, 150, y2 - 6, 150, 54, "Merge rule (code)", K2C, ["notes → entries", "new entry if the wording changes", "entries < 3 s absorbed"])
    arrow(d, 405, y, 405, y2 + 44)
    d.add(String(400, (y + y2 + 44) / 2, "note + time from the clock", fontName="Body", fontSize=6.6, fillColor=MUTED, textAnchor="end"))
    arrow(d, 330, y2 + 22, 300, y2 + 22)
    y3 = 20
    box(d, 120, y3, 210, 58, "K2 memory (the log)", K2C,
        ["FOOD track · ACTION track · ITEMS track", "transitions: before → after, during", "every line has K2's own time range"])
    arrow(d, 225, y2 - 6, 225, y3 + 58)
    box(d, 380, y3 + 8, 100, 42, "Fusion / questions", FUC, ["reads the log", "(not part of K2)"])
    arrow(d, 330, y3 + 29, 380, y3 + 29)
    return d


def fig_testing():
    d = Drawing(W, 150)
    box(d, 0, 95, 80, 40, "Video", colors.white)
    box(d, 105, 95, 80, 40, "K2", K2C, ["writes the log"])
    box(d, 210, 95, 90, 40, "Reader (9B)", TESTC, ["answers a question", "from the log only"])
    box(d, 325, 95, 75, 40, "Answer", colors.white)
    box(d, 420, 115, 60, 30, "Script", TESTC, ["times, yes/no"])
    box(d, 420, 72, 60, 30, "Judge", TESTC, ["free text"])
    arrow(d, 80, 115, 105, 115)
    arrow(d, 185, 115, 210, 115)
    arrow(d, 300, 115, 325, 115)
    arrow(d, 400, 120, 420, 128)
    arrow(d, 400, 108, 420, 88)
    box(d, 105, 15, 170, 40, "The log scored directly", TESTC, ["script vs hand-marked start times", "(no reader, no judge)"])
    arrow(d, 145, 95, 165, 55)
    box(d, 300, 15, 180, 40, "Human labels", K1C, ["the reference: they check K2, the reader", "and the judge itself"])
    arrow(d, 450, 55, 450, 72, dash=True)
    return d




def dumbbell(rows, unit="%", lo=0, hi=100, before="before", after="after"):
    """Before → after per measure on one 0–100 scale. rows: (label, before, after, higher_is_better)."""
    rh, x0, bw = 18, 235, 210
    d = Drawing(W, rh * len(rows) + 30)
    top = rh * len(rows) + 12
    X = lambda v: x0 + bw * (v - lo) / (hi - lo)  # noqa: E731
    for g in range(lo, hi + 1, 25):
        d.add(Line(X(g), 8, X(g), top, strokeColor=RULE, strokeWidth=0.3))
        d.add(String(X(g), 0, f"{g}", fontName="Body", fontSize=6.2, fillColor=MUTED, textAnchor="middle"))
    for k, (name, a, b, up) in enumerate(rows):
        y = top - (k + 1) * rh + 6
        good = (b > a) == up
        d.add(String(x0 - 10, y - 2.5, name, fontName="Body", fontSize=7.0, fillColor=INK, textAnchor="end"))
        d.add(Line(X(a), y, X(b), y, strokeColor=BAR_HI if good else BAR_OTHER, strokeWidth=2))
        d.add(Circle(X(a), y, 3.2, fillColor=colors.white, strokeColor=MUTED, strokeWidth=1))
        d.add(Circle(X(b), y, 3.6, fillColor=BAR_HI if good else BAR_OTHER, strokeColor=colors.white, strokeWidth=0.8))
        left, right = (a, b) if a < b else (b, a)
        d.add(String(X(left) - 6, y - 2.5, f"{left:g}", fontName="Body", fontSize=6.6, fillColor=MUTED, textAnchor="end"))
        d.add(String(X(right) + 6, y - 2.5, f"{right:g}", fontName="Body", fontSize=6.6, fillColor=INK))
    lab = f"{before}  →  {after}:"
    lx = x0 - 60
    d.add(Circle(lx + 4, top + 9, 3, fillColor=colors.white, strokeColor=MUTED, strokeWidth=1))
    d.add(String(lx + 11, top + 6.5, lab, fontName="Body", fontSize=6.8, fillColor=INK))
    lx += 11 + pdfmetrics.stringWidth(lab, "Body", 6.8) + 8
    for name, col in (("better", BAR_HI), ("worse", BAR_OTHER)):
        d.add(Circle(lx + 4, top + 9, 3.4, fillColor=col, strokeColor=None))
        d.add(String(lx + 11, top + 6.5, name, fontName="Body", fontSize=6.8, fillColor=INK))
        lx += 50
    return d


def bars(groups, series, unit="", hi=None, fmt="{:g}"):
    """Grouped horizontal bars: groups = [(label, [v per series])], series = [(name, colour)]."""
    n = len(series)
    rh = 9 * n + 8
    x0, bw = 235, 200
    hi = hi or max(v for _, vs in groups for v in vs if v is not None) * 1.15
    d = Drawing(W, rh * len(groups) + 22)
    top = rh * len(groups) + 4
    for k, (name, vs) in enumerate(groups):
        y0 = top - (k + 1) * rh
        d.add(String(x0 - 10, y0 + rh / 2 - 2, name, fontName="Body", fontSize=7.0, fillColor=INK, textAnchor="end"))
        for j, v in enumerate(vs):
            y = y0 + 4 + (n - 1 - j) * 9
            if v is None:
                d.add(String(x0 + 3, y + 1, "–", fontName="Body", fontSize=6.4, fillColor=MUTED))
                continue
            d.add(Rect(x0, y, bw * v / hi, 7, fillColor=series[j][1], strokeColor=None))
            d.add(String(x0 + bw * v / hi + 4, y + 1, fmt.format(v) + unit, fontName="Body", fontSize=6.4, fillColor=INK))
    d.add(Line(x0, 2, x0, top, strokeColor=MUTED, strokeWidth=0.5))
    for j, (name, c) in enumerate(series):
        d.add(Rect(x0 + 110 * j, top + 8, 8, 7, fillColor=c, strokeColor=None))
        d.add(String(x0 + 110 * j + 11, top + 9, name, fontName="Body", fontSize=6.8, fillColor=INK))
    return d


QUOTE = ParagraphStyle("quote", parent=P, fontName="Body-Italic", leftIndent=14, rightIndent=10, textColor=colors.HexColor("#3b4350"),
                       borderColor=colors.HexColor("#2a78d6"), borderWidth=0, spaceBefore=2, spaceAfter=6)
FRAMES = "data/cache/k2_arch_frames"  # extracted from the dataset; not committed (the PDF is not committed either)


def quote(text, source):
    return Paragraph(f"\u201c{text}\u201d <font name='Body' size='7.6' color='#57606a'>(the author, {source})</font>", QUOTE)


def frames(items, width=None):
    """Side-by-side frames with captions: items = [(file, caption)]."""
    from reportlab.platypus import Image
    n = len(items)
    w = (width or W) / n - 6
    cells = [[Image(f"{FRAMES}/{f}.jpg", width=w, height=w * 270 / 480) for f, _ in items],
             [Paragraph(cap, ParagraphStyle("cap", parent=SMALL, alignment=1)) for _, cap in items]]
    t = Table(cells, colWidths=[w + 6] * n)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return KeepTogether([t])


PROBLEM = ParagraphStyle("prob", parent=P, backColor=colors.HexColor("#eef4fc"), borderPadding=6, leftIndent=6, rightIndent=6,
                         spaceBefore=4, spaceAfter=10)


def problem(t):
    return Paragraph(f"<b>Problem this part solves.</b> {t}", PROBLEM)


def evidence(t):
    return para(f"<b>Evidence.</b> {t}")


REFS = [
    "R. Peddi et al., \"CaptainCook4D: A dataset for understanding errors in procedural activities,\" NeurIPS Datasets and Benchmarks, 2024. arXiv:2312.14556.",
    "D. Moltisanti, M. Wray, W. Mayol-Cuevas, D. Damen, \"Trespassing the boundaries: Labeling temporal bounds for object interactions in egocentric video,\" ICCV, 2017. arXiv:1703.09026.",
    "J. M. Zacks, N. K. Speer, K. M. Swallow, T. S. Braver, J. R. Reynolds, \"Event perception: A mind–brain perspective,\" Psychological Bulletin 133(2), 2007.",
    "H. Jung, D. Kim, S. Lim, J. Son, J. Choi, \"Online generic event boundary detection,\" ICCV, 2025. arXiv:2510.06855.",
    "\"VidParse: Online parsing of egocentric procedures like a pro,\" arXiv:2608.27562, 2026.",
    "M. Oquab et al., \"DINOv2: Learning robust visual features without supervision,\" TMLR, 2024. arXiv:2304.07193.",
    "Y. Zhang et al., \"Why are visually-grounded language models bad at image classification?\" NeurIPS, 2024. arXiv:2405.18415.",
    "Rasekh et al., candidate actions in the prompt, NeurIPS, 2025. arXiv:2510.26027.",
    "\"FOLIO: Focused semantic memory for streaming video understanding,\" arXiv:2607.13298, 2026.",
    "G. Goletto et al., \"AMEGO: Active memory from long egocentric videos,\" ECCV, 2024. arXiv:2409.10917.",
    "\"Out of sight, not out of mind\" (OSNOM), 3DV, 2025. arXiv:2404.05072.",
    "N. Reimers, I. Gurevych, \"Sentence-BERT: Sentence embeddings using Siamese BERT-networks,\" EMNLP, 2019.",
    "W. Wang et al., \"MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers,\" NeurIPS, 2020.",
    "M. Li, Y.-X. Wang, D. Ramanan, \"Towards streaming perception,\" ECCV, 2020. arXiv:2005.10420.",
    "\"EgoStream\" (streaming episodic memory), arXiv:2605.31557, 2026.",
    "\"VSAS-Bench\" (real-time streaming assistant benchmark), CVPR Findings, 2026. arXiv:2604.07634.",
    "P. Bagad, A. Zisserman, image features carry motion, arXiv:2509.08502, 2025.",
    "P. Wang et al., \"Qwen2-VL: Enhancing vision-language model's perception of the world at any resolution,\" arXiv:2409.12191, 2024.",
    "L. Zheng et al., \"Judging LLM-as-a-judge with MT-Bench and Chatbot Arena,\" NeurIPS Datasets and Benchmarks, 2023. arXiv:2306.05685.",
    "A. N. Angelopoulos, S. Bates, C. Fannjiang, M. I. Jordan, T. Zrnic, \"Prediction-powered inference,\" Science, 2023. arXiv:2301.09633.",
    "J. Cohen, \"A coefficient of agreement for nominal scales,\" Educational and Psychological Measurement 20(1), 1960.",
    "T. Perrett et al., \"HD-EPIC: A highly-detailed egocentric video dataset,\" CVPR, 2025. arXiv:2502.04144.",
    "\"VisionZip: Longer is better but not necessary in vision language models,\" CVPR, 2025. arXiv:2412.04467.",
    "\"DivPrune: Diversity-based visual token pruning for large multimodal models,\" CVPR, 2025. arXiv:2503.02175.",
    "\"e-means: outperforming k-means (in one-tenth the epochs),\" arXiv:2611.09501, 2026.",
    "\"OpenGlass\" (open smart glasses with a local multimodal model), arXiv:2607.03213, 2026.",
    "Meta, Wearables Device Access Toolkit (camera and display access for Ray-Ban Meta glasses), developer documentation, 2026. https://wearables.developer.meta.com/docs/build-overview/",
]
REF = {k: i + 1 for i, k in enumerate(["cc4d", "rubicon", "zacks", "gebd", "vidparse", "dinov2", "labels", "cands", "folio", "amego",
                                       "osnom", "sbert", "minilm", "streaming", "egostream", "vsas", "bagad", "qwen2vl", "mtbench",
                                       "ppi", "cohen", "hdepic", "visionzip", "divprune", "emeans", "openglass", "dat"])}


USED = []  # references in order of first citation


def c(*keys):
    for k in keys:
        if k not in USED:
            USED.append(k)
    return "[" + ", ".join(str(USED.index(k) + 1) for k in keys) + "]"


def build(out="results/report/K2_architecture.pdf"):
    S = []
    S += [para("K2: a real-time memory of what happens in the kitchen", ParagraphStyle("t", parent=H1, fontSize=20, leading=24)),
          para("Progress report: what I did, what I concluded and decided, where things stand, and what comes next.", SMALL),
          Spacer(1, 4)]

    # 1. The project and what I did
    S += [para("1. The project in short", H1),
          para("I am building a cooking assistant that watches through smart glasses and helps at the right moment (\"you skipped "
               "the salt\", \"the egg is ready to flip\"). It has three parts. <b>K1</b> turns a written recipe into structured "
               "knowledge: the steps, the ingredients, and which step must come before which. <b>K2</b>, the subject of this report, "
               "watches the cook and keeps a short, time-stamped written record of what is visibly happening. <b>Fusion</b> compares "
               "the two and decides when to speak."),
          fig_modules(),
          problem("an assistant cannot help with what it did not notice. K2 turns a live video into a small written record of what "
                  "happened and when, which the rest of the system can search and reason over."),
          para("One rule defines K2: it knows <b>nothing about the recipe</b>. It only writes what anyone could see: the action and "
               "its object, the food in the hands, the things being used and their state, and when each changed. Everything that "
               "uses the recipe belongs to Fusion. This keeps K2 usable for any recipe, and lets me measure separately how much the "
               "recipe knowledge adds."),
          para("<b>What I did.</b> Over about 180 small experiments on 14 recorded cooking videos, I built K2 part by part, "
               "compared alternatives for each part, and kept a change only when it beat the current version on a rule I wrote down "
               "before running it. Early on I used commercial models through an online service as a reference and to grade answers; "
               "since then everything runs locally on a laptop. I checked the automatic scores against my "
               "own labels, and in the last weeks reviewed how K2 itself is evaluated, which led me to change dataset.")]

    # 2. What K2 is
    S += [para("2. How K2 works", H1),
          fig_pipeline(),
          table([["Part", "Problem it solves", "What it does"],
                 ["When to look", "the model that reads an image needs about 3.5 s per look, so it cannot look at every frame",
                  "takes the latest camera frame every 4 seconds"],
                 ["Observer", "an image is millions of pixels; a memory needs a few words",
                  "a small vision-language model (Qwen3.5, 4 billion parameters, running locally) writes three short lines: Food, "
                  "Action (one verb from a list of 13), and the Thing in use"],
                 ["Item list", "a model looking at one frame has no notion of \"the same bowl as before\"",
                  "code keeps up to 8 things by name; the model says \"same as number 5\" or \"new\"; code refuses links whose "
                  "colour or material disagree"],
                 ["Merge rule", "one action produces many near-identical notes, and one odd look can invent an event",
                  "code groups consecutive notes into events with a start and an end (defined below)"],
                 ["Memory record", "Fusion needs one compact record with times it can trust",
                  "food, action and item lines, each with its time range, plus \"before, during, after\" changes"]],
                [0.15, 0.4, 0.45]),
          Spacer(1, 4),
          para("A real example, 2 min 7 s into a recording. The model wrote, 3.7 s after seeing the frame:"),
          code("Food:   yellow butter, soft and in a small bowl.\n"
               "Action: adding, butter, to the pan.\n"
               "Thing:  bowl: small, light blue, with butter = 5"),
          para("and the memory turned that and the following looks into:"),
          code("[2:03–2:23] FOOD:   yellow butter in a small bowl, smooth texture.\n"
               "[2:07–2:15] ACTION: adding, butter, to the pan.\n"
               "[2:07–2:15] ITEMS:  bowl-1 (bowl): small, light blue, with butter"),
          para("<b>The merge rule, formally.</b> Each note's text is turned into a vector by a sentence encoder "
               f"(all-MiniLM-L6-v2 {c('minilm', 'sbert')}: small and fast on a laptop, and trained to give similar sentences similar vectors), so that the similarity of two notes is a number between −1 and 1. Going through the notes in "
               "time order, a note joins the current event if its similarity to the event's <i>first</i> note is at least 0.5 "
               "(a value set on the development videos); "
               "otherwise it starts a new event. An event lasts until the next one starts. An event shorter than 3 s is absorbed into "
               "the previous one whatever it says (it is already a different event, or it would not have started), and so is an "
               "event whose text repeats the previous one. The 3 s minimum replaced 6 s: at 6 s every event seen by a single look "
               "(4 s) was absorbed, which hid real short changes; lowering it added 11 points (Figure 2). With a look every 4 s, "
               "every event lasts at least 4 s, so the minimum only acts when looks come closer together. Each event keeps its first note plus up to two later "
               "notes that say something new (\"… / then: …\"). Comparing with the first note, not the previous one, stops an event "
               "from drifting slowly into something else.")]

    # 3. Conclusions
    S += [para("3. What I found", H1),
          para("3.1 The memory matters more than the size of the model", H2),
          para("I compared twelve vision-language models as the observer, under the same conditions. Models of 9, 26, 27 and 31 "
               "billion parameters all did <i>worse</i> than the 4-billion one, and the best commercial model was only 4 points "
               f"better (Figure 1). A recent real-time benchmark found the same pattern {c('vsas')}. The score here is the share of "
               "618 fixed questions about the videos (\"what is happening now?\", \"when did this start?\", \"in which order?\") that a "
               "separate text-only model answers correctly using only K2's record. It measures how much of the kitchen the record "
               "captured. Differences below about 5 points are noise."),
          para("Figure 1. Score by observer model. How it was measured: each model was the observer on the same 14 videos, looking "
               "at a frame every 4 s with the same prompt and the first memory rule; a separate text model then answered the 618 "
               "questions from each memory alone, once. The top five are within each other's uncertainty. *7 of the 14 videos. "
               "The 2B was re-checked on HD-EPIC (section 5).", SMALL),
          fig_models(), Spacer(1, 4),
          para("What did move the score was how the notes become memory (Figure 2): the merge rule alone added 11 points, while "
               "changing the model or how often to look moved it less, and often made it worse. The rule's gain also held with an "
               "8-billion-parameter observer and with another looking schedule, so it belongs to the rule, not to one model."),
          para("Figure 2. Change in the score when one part of K2 is changed (each bar against its own starting point). Blue: the "
               "memory. Orange: the model or the looking schedule. †Scored with the local question-answering model.", SMALL),
          fig_levers(), Spacer(1, 14),
          para("When I compared the two merge rules blind, on 18 short clips, I preferred the 3 s rule on 15. My notes from that "
               "comparison:"),
          quote("A lot more detail in A which can be useful", "A = the 3 s rule"),
          quote("A was never wrong and it ended up understanding what the person was peeling", "A = the 3 s rule"),
          quote("A describes the herb as chopped which is not true yet", "A = the 3 s rule: a single early look can be wrong"),

          para("3.2 What the observer is asked matters, and short lists help", H2),
          para(f"Short closed lists help vision-language models and long ones hurt {c('labels', 'cands')}. In K2, asking for \"the "
               "food the hands work with\" and giving a list of 13 verbs both helped; giving a list of expected items made things "
               "worse. When I checked 56 notes against the video, 93 % were true or partly true."),
          dumbbell([("Food descriptions correct", 57, 77, True), ("\"What is happening now?\" answered right", 34, 50, True),
                    ("Actions naming a verb (verb list)", 45, 64, True), ("Wrong actions outside recipe work (verb list)", 35, 22, False),
                    ("Score with a list of expected items", 44, 35, True)]),
          para("Its typical mistake is combining two things it sees into one. Comparing two memories, I noted:"),
          frames([("cup_pan", "K2 wrote \"frying pan: small and empty, in hand\"; it is a black measuring cup next to the pan")], width=W * 0.42),
          quote("they see the person holding something black which was a measuring cup and see at the same time a frying pan so "
                "they join those 2 information into a false small frying pan", "blind comparison"),

          para("3.3 Keeping track of objects: names plus appearance", H2),
          para("Showing the model the states of known objects made it copy them instead of looking (20 % copied vs 3 % with names "
               "only), so the item list shows names only and code makes the final call. With these rules, 88 % of the later "
               "sightings I checked were the same physical object. The remaining errors are look-alike containers; here the same "
               "butter bowl was split in two:"),
          frames([("bowl_a", "2:07: \"bowl-1, small, light blue, with butter\""), ("bowl_b", "2:15: the same bowl, logged as a new \"bowl-2\"")],
                 width=W * 0.75),
          para(f"Object memories for egocentric video keep identity by remembering what each object looks like {c('amego', 'osnom')}. "
               "I tested this on the 89 sightings I had labelled: the similarity between how a thing looks now and its average look "
               "so far separates right from wrong links well (0.87 to 0.91, where 0.5 is chance and 1 is perfect). Added to the code "
               "rules, it caught 9 instead of 7 of the 11 wrong links, at the cost of 4 of 78 right links. With so few wrong links, "
               "this is a candidate, not yet a result."),

          para("3.4 K2 can run in real time on a laptop", H2),
          para(f"What counts is what the memory holds at the moment it is needed {c('streaming')}. Run live on the laptop, K2 wrote "
               "every note within 3.8 s of its frame, and an action reached the memory about 4 s after it visibly began (8 s at "
               "worst). When I ran the recipe tracker (a Fusion component with three large image models) on the same laptop, the "
               "loop fell minutes behind. So K2 is real-time on its own; where Fusion runs depends on its design, which is not settled yet."),
          bars([("Action logged within 5 s of its start (% of 33)", [39, 45]),
                ("… and written within 10 s of it (% of 33)", [36, 0]), ("Question score (%)", [43.7, 44.2])],
               [("K2 alone", BAR_HI), ("K2 + recipe tracker on the same laptop", BAR_OTHER)], unit=" %", hi=60),
          para("Two identical live runs differ by 2 to 3 of the 33 marked starts, because the exact frame each look gets depends on "
               "timing; live results are therefore averaged over two runs.", SMALL),

          para("3.5 The dataset was leading me in the wrong direction", H2),
          para("Most of my numbers come from CaptainCook4D, a public dataset of recorded cooking with marked steps "
               f"{c('cc4d')}. To check it, I watched 42 steps and marked the instant each action becomes visible. The dataset's "
               "start times include the preparation (fetching the ingredient), on purpose: on the 26 steps I checked without pre-selection they were a median of 9 s early. For "
               "example, \"Chop 1 green chilli\":"),
          frames([("prep_fridge", "0:06: the dataset's start (opening the fridge)"),
                  ("prep_board", "0:31: enough context (the chopping board)"),
                  ("prep_cut", "0:57: the chopping starts (my mark)")]),
          quote("the opening of the fridge to fetch the green chili is at 06, but when we as observer get enough context to understand "
                "he's going to chop it it is at 31 when he gets the chopping board. but the action starts actually only in 00:57",
                "note on this step"),
          quote("It seems to me that these moments of measuring stuff to add are the most difficult to get right when it starts",
                "while marking start times"),
          para("Measured against my marks instead of the dataset's, three earlier decisions about <i>when</i> things happen no longer "
               "showed any gain: they had learned to answer early, like the dataset. It also weakens the case for my choice of "
               f"looking schedule. I now define a start as the first instant the action is visibly happening, as proposed for "
               f"egocentric video {c('rubicon')}, and I moved K2's evaluation to a better-annotated dataset (section 5)."),
          quote("the annotations do not seem that right, and the videos are not perfect", "on the dataset"),

          para("3.6 How I evaluate K2 now", H2),
          para("I score the record directly: for each action whose start I (or the dataset's annotators) marked, is there a "
               "matching event in K2's record within 1, 2, 3, 5 or 10 seconds, and was it written in time? No model is involved in "
               "that score. Question answering by a second model is scored separately, so a gap in the record and a reading error "
               f"are not confused. Where an answer is free text, a third model grades it; because such graders are biased "
               f"{c('mtbench')}, I checked each against my own grades (agreement beyond chance {c('cohen')}: 0.59 for \"what is "
               f"happening now\", too low for judging whether notes are true) and correct its scores with my labels {c('ppi')}.")]

    # 4. Decisions
    D = {d["id"]: d for d in json.load(open("data/author/k2_architecture_input.json"))["decisions"]}
    S += [para("4. Decisions", H1),
          para("Taken, with the evidence above. Most were measured on CaptainCook4D, whose start times I no longer trust "
               "(3.5), so every decision marked <b>*</b> will be re-evaluated on HD-EPIC before I treat it as final:"),
          *bullets(["The observer is a small local model (4 billion parameters); bigger did not help (3.1) <b>*</b>, and on HD-EPIC the "
                    "smaller 2B caught fewer actions (5).",
                    "The observer looks on a fixed 4 s clock; on HD-EPIC this caught more actions than looking when something "
                    "changes (5).",
                    "K2 contains no recipe knowledge; recipe knowledge lives in Fusion.",
                    "The merge rule (first-note anchor, 3 s minimum, up to 3 notes per event) (3.1). <b>*</b>",
                    "The observer's three lines with a 13-verb list, and no list of expected items (3.2). <b>*</b>",
                    "The item list shows names only; code decides links (3.3). <b>*</b> (against HD-EPIC's tracked objects)",
                    "K2 does not judge mistakes or doneness: asked to, it was at chance. It writes facts; Fusion compares them with "
                    "the recipe. (Stays on CaptainCook4D, the only one of the two with labelled mistakes.)",
                    "K2's evaluation moves to HD-EPIC; CaptainCook4D stays for mistakes (3.5)."]),
          para("Open, with my current view:"),
          table([["Question", "My view", "How it will be settled"],
                 ["Give the observer motion by merging the last few frames?", "my idea: average the image information of the last "
                  "4 or more frames", "test on HD-EPIC"],
                 ["Remember each object's appearance?", "promising (3.3)", "build into the item list; check on HD-EPIC's tracked objects"],
                 ["Make each look cheaper with fewer image tokens?", "smaller images saved too little (5); merging similar tokens may do better", "after reusing the fixed instructions"]],
                [0.36, 0.38, 0.26]),
          para("4.1 What changed since my last report", H2),
          para("Some conclusions in the results report I sent before have changed. Each change came from a new measurement:"),
          table([["Then", "Now", "Why"],
                 ["Look at key moments (the gate) rather than on a fixed clock", "a plain 4 s clock, confirmed on HD-EPIC",
                  "with the new merge rule the clock scored as well as the gate (48 vs 45 %); the gate's advantage in catching "
                  "step starts was measured against the dataset's starts, which are early (3.5); on HD-EPIC's timed actions the "
                  "clock caught more (5)"],
                 ["CaptainCook4D for everything; HD-EPIC an option", "HD-EPIC for K2; CaptainCook4D for mistakes",
                  "its start times include the preparation (3.5)"],
                 ["Commercial models as reference and grader", "everything local",
                  "my own recordings must not leave the laptop, and local runs are repeatable; local graders are checked "
                  "against my labels (3.6)"],
                 ["Question score 42 to 48 %", "45 %",
                  "a different grading model (now local); scores are only compared under the same grader"]],
                [0.3, 0.3, 0.4]),
          para("What has not changed: bigger models do not help, the 4B observer stays (the 2B matched it on the old dataset's "
               "questions but caught fewer actions on HD-EPIC, section 5), the memory matters most, names-only item lists, "
               "K2 cannot judge mistakes on its own, and 93 % of the 4B's notes are true or partly true.")]

    # 5. Current state
    S += [para("5. Where things stand", H1),
          para(f"<b>New dataset.</b> HD-EPIC {c('hdepic')}: unscripted cooking in 9 home kitchens, filmed with smart glasses, "
               "59,000 actions each timed by at least three people, 20,000 tracked object movements, and egg recipes. I use the two "
               "participants with the most egg recipes for development (39 videos) and hold a third out for the final test. Its "
               "downsides are manageable: no labelled mistakes (those stay on CaptainCook4D), a fisheye camera unlike my glasses, "
               "and very fine actions (about 24 per minute), which I score at coarser verb classes."),
          para("<b>First results on HD-EPIC.</b> I ran the observer on all 39 development videos, about 9,900 timed actions of the "
               "kinds K2's verb list covers, and matched every K2 event against the actions' start times. No model judges this score. "
               "Before running I fixed two rules: the 2B replaces the 4B unless it is clearly worse (per video, the lower end of "
               "the difference's 95 % range more than 0.02 below), and looking when something changes replaces the clock only if "
               "it is clearly better."),
          table([["Observer", "When it looks", "Looks per video", "Score (within 3 s)", "Action start to note"],
                 ["Qwen3.5 4B", "every 4 s (current)", "272", "0.146", "2.4 s"],
                 ["Qwen3.5 4B", "when something changes", "214", "0.129", "2.5 s"],
                 ["Qwen3.5 4B", "every 2 s", "544", "0.103", "2.1 s"],
                 ["Qwen3.5 2B", "every 4 s", "272", "0.115", "1.4 s"]], [0.2, 0.27, 0.15, 0.19, 0.19]),
          para("Score: the balance between the share of actions K2 caught within 3 s of their start and the share of K2's events "
               "that match an action (F1; 1 is perfect). Events at random times would score 0.035. Action start to note: median "
               "time until the matching note is written, including the look itself, for events within 5 s of an action. "
               "Seconds per look on my laptop: 4B 2.34, 2B 1.24.", SMALL),
          para("<b>The 4B stays.</b> The 2B writes its notes about 1 s sooner but catches fewer actions: per video it scored "
               "0.019 to 0.040 lower, beyond the margin I had allowed. On the old dataset it had matched the 4B (44.8 vs 45.0 % of "
               "the questions, graded by a model); timed actions are a stricter test. <b>The clock stays.</b> I doubted it, but "
               "looking when something changes caught fewer actions (0.018 lower per video, 0.006 to 0.029), although it saves a "
               "fifth of the looks. Looking every 2 s first seemed worse, but that was the memory's 3 s minimum event swallowing "
               "every one-look event; without it, a look every 2 s beats the clock (0.183 vs 0.146), so more looks do help. "
               "Scores are low in absolute terms because HD-EPIC's actions are very short (median 1.25 s), while K2 writes an "
               "event every few seconds; the comparisons are what count."),
          para("<b>Faster looks.</b> The next focus was <b>speed</b>: how quickly what happens in the kitchen reaches the assistant. "
               "Smaller images did not help enough: 320 and 224 pixels a side instead of 448 made a look only 14 % and 19 % faster "
               "(I had required 25 %). Timing the parts of a look showed why: 77 % of it is reading the prompt, and about half of "
               "the prompt is the same instructions every time; writing the short answer is 18 %. Computing the instructions once "
               "and reusing them in every look (which needs them placed before the item list) made a look 28 % faster, 1.66 s "
               "instead of 2.32 s, but the score fell from 0.145 to 0.131, and the drop could be as large as 0.033, beyond the "
               "0.02 I allow. Repeating the answer format after the image fixed the quality (0.139 for both, on all 39 videos) "
               "but left a look 22 % faster (1.82 s instead of 2.34 s), short of the 25 % I had required. On its own, that was "
               "not enough to change the prompt."),
          para("<b>Speed buys more looks.</b> That faster look is just quick enough to look every 2 s. I ran it on all 39 "
               "videos, with the memory free to start an event at every look, and fixed beforehand that it must beat the current "
               "K2 and keep a look under 2 s:"),
          table([["Prompt", "When it looks", "Looks per video", "Seconds per look", "Score (within 3 s)"],
                 ["current", "every 4 s (current K2)", "272", "2.34", "0.139"],
                 ["faster", "every 2 s", "544", "1.83", "0.172"],
                 ["faster", "every other look of the same run", "272", "1.83", "0.140"]], [0.14, 0.34, 0.16, 0.16, 0.2]),
          para("Both conditions held: 0.033 higher (the current K2 scores 0.139 here and 0.146 in the first table: the two runs "
               "differ slightly, so each comparison is made within one run), and per video the gain is 0.026 to 0.052. Keeping only every other look of "
               "the same run gives back the current score, so the gain comes from looking more often, not from the prompt. "
               "About a quarter of the looks still take a little over 2 s, so on a fixed 2 s rhythm the laptop would slowly fall "
               "behind; the form that can run live is to look again as soon as the last look ends. I ran exactly that in real time, with the "
               "cheap frame checks running beside it: it scored 0.174, as well as the fixed 2 s rhythm, never fell behind (the "
               "frame it looks at is 0.13 s old), and the frame checks cost 2 ms per frame. I also tried the gate the other way "
               "round: keep the dense looks, but skip one when the view has hardly changed since the last, and never wait more "
               "than 4 s. That saves 30 % of the looks and still sees as many actions and recipe steps. The current K2 is "
               "closed, so these changes are proposals for me to decide on, not yet adopted."),
          para("<b>Where K2 loses the actions.</b> To find the next bottleneck I followed every one of the 9,879 timed actions "
               "through the pipeline and noted the first stage that loses it:"),
          table([["Stage", "Every 4 s (current)", "Every 2 s"],
                 ["no look near the action's start", "0 %", "0 %"],
                 ["looked, but the observer named another verb", "82.5 %", "75.5 %"],
                 ["named, but the memory started no event", "6.5 %", "8.0 %"],
                 ["caught", "11.0 %", "16.6 %"]], [0.5, 0.25, 0.25]),
          para("The observer is the bottleneck. Taking and putting things are 78 % of the actions and last about a second; in "
               "a single frame a hand that takes or puts looks like a hand holding, so the observer almost never names them "
               "(10 % and 0 % of the looks made during them). Cutting, stirring and washing it names well (95, 90 and 70 %). "
               "Turning each change of the thing in the hands into a take or put seemed to lift the score from 0.17 to 0.51, but "
               "writing take and put at every look scores just as high: these actions happen about 11 times a minute, so they "
               "match by chance. I now compare every result with the same events moved to random times, and count only the part "
               "above chance; the gains from looking more often hold under it, the take and put rule adds nothing."),
          para("<b>Seeing the motion.</b> Next the observer saw two frames a second apart in each look, at the same image cost. "
               "That alone helped little: it still called takes and puts holding. What helped was one sentence telling it how "
               "the three verbs differ: taking is a hand picking something up between the two views, putting is a hand setting "
               "it down, holding is the same thing still in both. With that sentence the score above chance rose by a third "
               "(0.104 to 0.137), and the plain score from 0.17 with one frame to 0.27, at the same 1.8 s per look. Takes are "
               "now named during 26 % of the looks made during them, up from 10 %. A wording can work by luck, so I tested "
               "two other wordings of the same idea; both helped as much, so I propose it. With one frame the sentence helps only a "
               "little, and two frames without it help little too: the two parts work together. Run live, taking the newest "
               "frames whenever the observer is free, it doubles the score above chance of the current K2 (0.067 to 0.135; "
               "the plain score 0.14 to 0.28) at 1.8 s per look. Asking the observer first what the "
               "hands hold in each view made a look too slow (2.2 s), so I stopped that test."),
          para("<b>Less computing.</b> Looking whenever the observer is free keeps the GPU busy all the time. The 2B model "
               "looks twice as fast, but in this form it still scores lower than the 4B, both when both run all the time "
               "(0.105 against 0.134 above chance) and at the same share of GPU time (0.084 against 0.105), so the 4B "
               "stays. The new look at the old pace, every 4 s, uses less GPU than the current K2 and still scores well "
               "above it. Giving the two frames to the model as one short clip made a look 17 % faster but lost most of the "
               "gain, so the two separate images stay. Timing each part of a look shows that half of it is reading the "
               "prompt, a third is writing the answer and an eighth is the image encoder. Letting the model draft a few "
               "words ahead with its own built-in head and check them in one step saved only 5 % and, with the compressed "
               "weights, changed one answer in five, so I left it out. A cascade, where the 2B looks first and the 4B "
               "answers only the 30 % of looks the 2B is least sure about, saved 16 % of the computing but still scored a "
               "little lower than the 4B alone. The 2B's confidence does point at the right looks, so this is the most "
               "promising of the four, but for now the cheapest way to keep the gain is the 4B looking less often. Skipping looks when the view "
               "has not changed, while never going more than 4 s without one, kept the full score with 30 % fewer looks "
               "on recorded looks. Live it used about 60 % of the GPU and lost a little of the score (0.115 against 0.135 above "
               "chance), so it is the lighter setting rather than a free saving: still far better than my old setup, at about "
               "the same computing. When looks are skipped, showing the model the last look's image instead of the one "
               "from a second ago did not help it catch the grabs and set-downs it missed in between, so the two images "
               "stay a second apart. Asking the model directly, at every look, whether a hand had just picked something up "
               "or put something down made it name three times as many set-downs, but its yes answers came almost as often "
               "at the wrong moments, so the record got worse overall. The model cannot see these brief motions well, "
               "however I ask. Adding close-ups of the hands to each look did not help either, and made each look a third "
               "slower. To see how much this matters, I gave my memory perfect action words at the same looks: the score "
               "above chance rose from 0.133 to 0.417, so naming the action is the biggest bottleneck of the system. A model "
               "twice the size, in the same setup, was no better, so size alone is not the answer. The same way of looking "
               "also helped two other small models when I only changed the model's name, so the design does not depend on "
               "one model. What did help was a second, small video model from Meta that was trained on clips of hands moving "
               "things (V-JEPA 2). It watches about four seconds around each look and corrects the action word when it sees "
               "something being picked up or put down. Set-downs named correctly rose from 9 % to 27 %, and the score above chance "
               "from 0.132 to 0.172. It also helped with my two other wordings and with both other models. Most grabs and "
               "set-downs are still missed, and I still have to test it live, where both models share one GPU.")]

    # 6. Next
    S += [para("6. What comes next", H1),
          *bullets(["<b>K2 on HD-EPIC.</b> Settle the open questions above with thousands of timed actions instead of 42 marks; "
                    "then a held-out test on the third participant, with a few hypotheses fixed in advance.",
                    f"<b>Lighter and faster looks.</b> With the fixed instructions reused, half of a look is reading the images and "
                    "the item list and a third is writing the answer. Drafting ahead saved little. Reading fewer image tokens has cost quality every time I tried it here; "
                    f"removing or merging similar image tokens before the language model {c('visionzip', 'divprune')} is the "
                    "remaining option, and a cascade that calls the 4B only when the 2B is unsure is the other.",
                    f"<b>Objects as clusters.</b> Remembering each object's appearance is a form of online clustering: each object is "
                    f"a group of sightings. I tested the update rule of the recent e-means clustering method {c('emeans')} (a running "
                    "average that follows the object's recent look); on my labels it did no better than a plain average (0.86 vs 0.87), "
                    "so the plain average stays. Clustering may still help choose which frames are worth a look.",
                    "<b>Fusion.</b> Measure what recipe knowledge adds on top of the same frozen K2 records: with the right recipe, "
                    "with no recipe, and with a shuffled one (the last checks that it is the knowledge, not just more text, that helps).",
                    "<b>Missing steps.</b> Checking at the end of a recipe whether each ingredient was ever mentioned does not "
                    "work: the observer names ingredients while I handle them as often as when I add them. A missing-step warning "
                    "has to be checked at the moment it is due, by looking back at the video. Averaging three phrasings of that "
                    "check makes it stable. On glasses that only speak I have to pick a budget: about two false warnings an hour "
                    "while catching most missed steps, or under one an hour while missing a third of them. The check's weak point "
                    "is a confident 'yes' on work that only looks like the step. "
                    "I tried correcting the check for the model's habit of saying yes, by asking it the same question over "
                    "blank frames first. It looked better on two of three wordings, but random corrections of the same size did "
                    "nearly as well, so I did not adopt it. The model's wrong yeses come from what it sees, not from the question. "
                    "I also tried asking the model to choose between the missing step and what the step tracker thought was "
                    "happening. It did worse than simply asking whether the step had been done, probably because the tracker's "
                    "own guess is often wrong at those moments. "
                    "Requiring the model to see a step twice before believing it was done did not help either: its mistaken "
                    "'yes' answers repeat across moments, so they are not one-off flukes. "
                    "I also checked whether the model can tell, without being asked, that a step was done wrongly (wrong "
                    "amount, technique or heat). It cannot: its answers are no better than chance. It can tell whether a step "
                    "happened at all, which is why the assistant warns about skipped steps but not about how a step was done. "
                    "Showing the model a longer stretch of video at the doubtful moment did not fix its mistaken yes answers "
                    "either. After four different attempts, I take the current confirming check as the limit of this small "
                    "model: it keeps about five of every six real warnings and lets through about two false ones an hour. "
                    "The assistant must not punish my choices: if I use oil instead of butter, or season at the end, that is a "
                    "branch of the recipe, not a mistake. The recipe graph already says which steps can stand in for each other, "
                    "and reading it that way removes most false warnings without losing any real missed step. The remaining ones "
                    "come from recipe steps that still bundle two actions, which I will split. "
                    "I ran the newest observer setup on the cooking videos with real mistakes. When it names a recipe step it is "
                    "now right more often and rarely names one by mistake, but it still says nothing recognisable about the step "
                    "in two of every three looks, so recipe alerts keep relying on the dedicated step detector rather than on "
                    "the observer's words.",
                    "<b>When the assistant speaks.</b> I want the assistant to be proactive without turning me into a robot that "
                    "follows its orders. It tells me what it saw and asks ('Did you skip whisking the eggs?'), says it once, and "
                    "otherwise stays quiet; it never reads out the next step. A step I leave out on purpose, because I chose "
                    "another way of doing it, should not be called a mistake. On the glasses every hint is spoken, so a false hint costs more than on a "
                    "screen. The assistant says each missing step once and keeps a gap between messages. It cannot yet tell when my "
                    "hands are free: the observer's words do not mark pauses, so hints are spoken as soon as they are ready. "
                    "The assistant speaks a hint only when it is fairly sure: I set the bar by what a false hint costs compared "
                    "with a missed one (twice as much on the glasses), and the observer's yes / no scores are first calibrated on "
                    "other videos. This keeps false spoken hints to under one per hour on the development videos while naming "
                    "nearly as many missed steps as before. "
                    "The assistant can tell that food has started cooking in a pan from the observer's own description of the "
                    "food, though not from the brief moment of pouring it in. It cannot tell when cooking ends, because food stays "
                    "in the pan after the heat is off. So a long-cooking warning is spoken as a gentle check, not as an alarm.",
                    "<b>Then the whole assistant.</b> A user test (cooking with live hints) needs Fusion finished and K1, K2 and Fusion "
                    "working together, so it comes after that. What I can do now is look at which hardware could carry it."]),
          para("Possible hardware for a later user test", H2),
          para(f"The glasses I record with today (Ray-Ban Meta) now give developers the live camera stream through a phone app "
               f"{c('dat')}, at up to 720 × 1280 pixels and up to 30 frames per second, but they have no screen: hints would be "
               "spoken. The Meta Ray-Ban Display adds a small screen and a wristband for gestures, with the same camera access "
               "(€899, sold in Europe). Headsets with passthrough cameras (Meta Quest 3, Apple Vision Pro, Samsung Galaxy XR) offer "
               "full screens but cover the eyes, a risk near a stove and a knife; Snap Spectacles last about 45 minutes per charge."),
          table([["Option", "Camera for my app", "Hints", "Fit"],
                 ["Meta Ray-Ban Display", "yes, through the phone", "small screen + voice", "best fit for the user test"],
                 ["Ray-Ban Meta (owned)", "yes, through the phone", "voice only", "cheapest fallback (no cost)"],
                 ["Meta Quest 3S", "yes, on the headset", "full mixed reality", "screen on a budget; closed headset near a stove"],
                 ["Snap Spectacles", "yes, on the glasses", "AR display", "about 45 min of battery; subscription"]],
                [0.24, 0.26, 0.22, 0.28]),
          para(f"<b>Splitting the work between devices.</b> On the Meta glasses no third-party code runs on the glasses themselves; "
               f"frames arrive in a phone app. The cheap \"has something changed?\" check (17 ms per frame on a laptop processor) "
               "can run on the phone and forward only useful frames over Wi-Fi to a laptop or a GPU server that runs the observer, "
               f"which saves bandwidth and model calls. An open-source smart-glasses system with the model on a nearby laptop "
               f"answered in about 1 s {c('openglass')}. To make the assistant feel faster, a short sound can acknowledge an event "
               "immediately, and Fusion can prepare the likely next hint from the recipe so that it only has to confirm it."),
          para("<b>A question for you:</b> which of these devices could the lab lend for the user test? Any device that passes "
               "the live camera to a phone or computer works with K2, because all the models run on a laptop or the lab's GPU "
               "server; until then, my own Ray-Ban Meta with spoken hints is the fallback.")]

    S += [para("References", H1)] + [Paragraph(f"[{i + 1}] {REFS[REF[k] - 1]}", ParagraphStyle("ref", parent=SMALL, leftIndent=14,
                                                                                                firstLineIndent=-14, spaceAfter=2))
                                      for i, k in enumerate(USED)]

    flat = []
    for x in S:
        flat += x if isinstance(x, list) else [x]
    S = flat

    def deco(cv, doc):
        cv.saveState()
        cv.setFont("Body", 7.5)
        cv.setFillColor(MUTED)
        cv.drawString(18 * mm, 10 * mm, "K2 progress report")
        cv.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
        cv.restoreState()
    SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="K2 progress report", author="Thesis").build(S, onFirstPage=deco, onLaterPages=deco)
    print("wrote", out)


if __name__ == "__main__":
    build()
