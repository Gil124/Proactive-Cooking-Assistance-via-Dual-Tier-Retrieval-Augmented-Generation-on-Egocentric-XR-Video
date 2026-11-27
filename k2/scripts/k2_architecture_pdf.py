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
    return [CondPageBreak(70 * mm), Paragraph(t, s)] if s is H1 else Paragraph(t, s)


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
    box(d, 330, y2, 150, 44, "Item registry (code)", K2C, ["≤ 8 things, names only", "same thing? = number / new"])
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
]
REF = {k: i + 1 for i, k in enumerate(["cc4d", "rubicon", "zacks", "gebd", "vidparse", "dinov2", "labels", "cands", "folio", "amego",
                                       "osnom", "sbert", "minilm", "streaming", "egostream", "vsas", "bagad", "qwen2vl", "mtbench",
                                       "ppi", "cohen", "hdepic"])}


def c(*keys):
    return "[" + ", ".join(str(REF[k]) for k in keys) + "]"


def build(out="results/report/K2_architecture.pdf"):
    S = []
    S += [para("K2: the real-time kitchen memory, part by part", ParagraphStyle("t", parent=H1, fontSize=20, leading=24)),
          para("Method explainer, part 1: K2. Draft. Numbers come from 14 development cooking videos of a public dataset "
               f"(CaptainCook4D {c('cc4d')}); the test videos have not been used.", SMALL), Spacer(1, 6)]

    S += [para("0. Where K2 sits", H1),
          para("The assistant has three modules. <b>K1</b> turns a written recipe into structured knowledge (steps, ingredients, "
               "a task graph of what must come before what). <b>K2</b> watches the cook through a head camera and keeps a "
               "time-stamped memory of what is visibly happening. <b>Fusion</b> compares the two: it is the part that can say "
               "\"you skipped the salt\" or \"next, flip the egg\"."),
          fig_modules(), Spacer(1, 4),
          problem("an assistant cannot help with what it did not notice. K2 is the part that notices: it turns a live video "
                  "into a short written record of what happened and when, small enough to search and to reason over."),
          para("<b>The rule that defines K2:</b> K2 uses <b>no recipe</b>: no step list, no task graph, and no component trained on "
               "recipe-step labels. It records what anyone could see: actions as a verb and an object, the food in the hands, the "
               "things being used and their states, and when each changed. Anything that uses the recipe belongs to Fusion. This "
               "keeps K2 reusable for any recipe and lets Fusion's gain from recipe knowledge be measured on its own."),
          para("<b>How K2 is scored here.</b> Mostly by an <b>understanding score</b>: 618 fixed questions about the videos (\"what is "
               "happening now?\", \"when did this start?\", \"in which order?\", \"was this done?\") answered by a separate text-only "
               "model that sees only K2's memory, never the video. The share answered right measures how much of the kitchen the "
               "memory captured. Differences under about 5 points are noise (about 8 with the local reading model)."),
          para("<b>The finding that shaped the design: the memory is the bottleneck, not the model.</b> In Figure 1, observers of "
               "9B, 26B, 27B and 31B parameters all score <i>below</i> the 4B, and the best commercial model is only 4 points above "
               f"it; a real-time benchmark found the same, with an 8B model no better than a 4B once answers must be on time "
               f"{c('vsas')}. Figure 2 shows what moved the score instead: changing how notes become memory moved it by up to "
               "11 points either way, more than changing the model or the schedule of looking."),
          para("Figure 1. Understanding score by observer model, same setup for all (one reading pass; the top five are within "
               "each other's uncertainty). *Scored on 7 of the 14 videos.", SMALL),
          fig_models(), Spacer(1, 8),
          para("Figure 2. Change in the understanding score when one part of K2 is changed (points, each against its own "
               "baseline). The two \"same merge rule\" bars repeat the top bar with another observer and another schedule: the gain "
               "comes from the rule, not from one model. †Measured with the local reading model.", SMALL),
          fig_levers()]

    S += [para("1. Input: the head camera", H1),
          problem("the assistant must see what the cook sees, from the cook's point of view, as it happens."),
          para("K2 takes the video of a <b>head-mounted camera</b> and decodes <b>one frame per second</b> as it arrives, the way a "
               "live stream would (it never reads ahead). Audio is not used in this version; it is a possible extension. One frame "
               "per second is enough because the observer can use at most one frame every ~4 s (section 2).")]

    S += [para("2. When to look", H1),
          problem("the model that understands a frame needs about 3.5 s per look on a laptop, so it cannot look at every frame. "
                  "K2 must choose which moments are worth a look. A look that comes late, or misses a short action, loses it."),
          para("Two schedules were built. The <b>clock</b> looks at the latest frame every 4 s. The <b>gate</b> uses a small image "
               f"model (DINOv2-small {c('dinov2')}) to notice when the picture changes (a new object, or the view settling after "
               "the head moves) and looks then, with a 3 s heartbeat so nothing is skipped for long. The gate follows the idea "
               f"that people perceive activity as events separated by moments where what they see stops being predictable "
               f"{c('zacks')}; recent online systems detect such boundaries the same way {c('gebd', 'vidparse')}."),
          evidence("on the development data the two tie:"),
          bars([("Understanding score (%)", [45, 48]), ("A look within 2 s of a hand-marked start (%)", [90, 79])],
               [("gate", BAR_HI), ("clock (random times on the last row)", BAR)], unit=" %", hi=110),
          para("The gate made 21 % fewer looks than the clock for about the same score. Its image model is cheap (17 ms per frame on a "
               "laptop CPU), so it can run live beside the observer. Looking five times more often (every second) improved how "
               "soon changes appear by only 2 points.", SMALL),
          para("<b>Status: open.</b> The live system currently uses the plain clock; the gate has not yet been run live. The "
               "evidence for either is weak, because the development dataset dates each step from its <i>preparation</i> "
               "(fetching the tomato), not from when the action is visible (cutting it). On 26 checked moments its start times "
               f"were a median 9 s early. A schedule that reacts to change is judged unfairly against such labels {c('rubicon')}. "
               "Against 42 start times marked by hand at the visible action, the gate's looks were near a start 90 % of the time "
               "vs 79 % for random times. That is a hint in the gate's favour, but within uncertainty at this size. The choice needs a "
               f"dataset with precisely timed actions {c('hdepic')}, and a live test of \"look when something changes, else every "
               "4 s\" against the plain clock."),
          para("Why the development dataset can mislead (in the author's words)", H2),
          para("The author checked the dataset's step start times against the video and marked, for 42 steps, the instant the "
               "action becomes visible. Their conclusion about the dataset:"),
          quote("the annotations do not seem that right, and the videos are not perfect", "on choosing a new dataset"),
          quote("I'm not totally sold on the idea of looking just based on the heartbeat instead of something crucial happens, this "
                "is some decision where I think the CaptainCook dataset might have told us to go in the wrong direction",
                "on the schedule of looks"),
          para("One of the steps they checked, \"Chop 1 green chilli\": the dataset says it starts at 0:06, when the fridge is opened; "
               "the chopping starts at 0:57."),
          frames([("prep_fridge", "0:06: the dataset's start (opening the fridge)"),
                  ("prep_board", "0:31: enough context (the chopping board)"),
                  ("prep_cut", "0:57: the action is visible (start marked by the author)")]),
          quote("the opening of the fridge to fetch the green chili is at 06, but when we as observer get enough context to understand "
                "he's going to chop it it is at 31 when he gets the chopping board. but the action starts actually only in 00:57",
                "note on this step"),
          quote("It seems to me that these moments of measuring stuff to add are the most difficult to get right when it starts",
                "note while marking start times"),
          quote("the user is almost doing 2 steps at the same time, so he only finishes pouring the eggs at 17:53 but he started "
                "mixing at 17:44", "note while marking start times"),
          para("These notes shaped the definition now used for a step's start (the first instant its defining action is visibly in "
               f"progress, the \"actional phase\" of {c('rubicon')}), the rule to exclude steps the camera does not show (\"it "
               "happens but the camera does not catch it so I wouldn't count this one\"), and the move to a dataset whose actions "
               "are timed by several people.", SMALL)]

    S += [para("3. The observer: the one model that looks", H1),
          problem("a frame is millions of pixels; a memory needs a few words. The observer turns one frame into a short, "
                  "consistent description of the food, the action and the thing in use."),
          para("The observer is a small vision-language model, <b>Qwen3.5 4B, 4-bit, running locally</b>. It is the only part of K2 "
               "that sees pixels. At each look it gets the current frame and a short list of things seen earlier, and answers in "
               "exactly three lines:"),
          table([["Line", "What it asks", "Limit"],
                 ["<b>Food</b>", "the food the hands work with, else the food in the pan or bowl, and how it looks (colour, texture, how cut or cooked)", "≤ 12 words"],
                 ["<b>Action</b>", "what the hands are doing: one verb from a fixed list of 13 (cutting, peeling, cracking, stirring, whisking, "
                  "pouring, adding, taking, putting, opening, washing, holding, other), then the object", "≤ 8 words"],
                 ["<b>Thing</b>", "the main food or container in use, how it looks or where it is, and whether it is one already in the list (its number) or new", "≤ 6 words"]],
                [0.12, 0.73, 0.15]),
          Spacer(1, 4),
          para("A real look, 2 min 7 s into a development video; the note was written 3.7 s after its frame:"),
          code("Food:   yellow butter, soft and in a small bowl.\n"
               "Action: adding, butter, to the pan.\n"
               "Thing:  bowl: small, light blue, with butter = 5"),
          para("The observer never writes times: the clock stamps every note with its frame's time, so a model cannot invent one."),
          para("What a mistake looks like. The author, comparing two memories at one moment: both described a \"small frying "
               "pan\" that was not there:"),
          frames([("cup_pan", "the measuring cup (black, in the hand) next to the pan")], width=W * 0.45),
          quote("they see the person holding something black which was a measuring cup and see at the same time a frying pan so "
                "they join those 2 information into a false small frying pan", "blind comparison of two memories"),
          para("Which model", H2),
          evidence("Figure 1 (bigger is not better). A screen of smaller models for speed, on 3 videos:"),
          bars([("Qwen3.5 4B (chosen) · 1.63 s / look", [44]), ("Qwen3.5 2B · 0.97 s", [44]), ("MiniCPM-V 4.7 (1B) · 0.93 s", [42]),
                ("Qwen3-VL 2B · 0.65 s", [41]), ("Qwen3-VL 4B · 1.38 s", [40]), ("SmolVLM2 (2.2B) · 4.12 s", [29]),
                ("LFM2.5-VL (1.6B) · 0.59 s", [28]), ("Ministral 3 (3B) · 2.80 s", [26])],
               [("understanding score (%)", BAR_HI)], unit=" %", hi=55),
          para("<b>Caveat, checked now.</b> These comparisons were made while K2's memory was still changing: the 12-model "
               "comparison used the first memory rule, the small-model screen covered only 3 videos, and after the final changes only "
               "two models were re-checked (the 4B beat Qwen3-VL 8B 48 % vs 44 % with the final merge rule; MiniCPM-V scored 29 % vs "
               "the 4B's 47 % on all 14 videos). The 2B tied the 4B on 3 videos and is faster. <b>The final K2 setup is now being run "
               "with the 2B and with Qwen3-VL 8B on all 14 videos</b>; the 4B stays only if neither does clearly better.", SMALL),
          para("What it is asked", H2),
          evidence(f"each change to the three lines, measured before and after. Short closed lists help vision-language models and "
                   f"long ones hurt {c('labels', 'cands')}. The 13-verb list helped, a long list of expected items did not:"),
          dumbbell([("Food descriptions correct", 57, 77, True), ("\"What is happening now?\" right", 34, 50, True),
                    ("Notes saying \"no food visible\"", 46, 20, False), ("Actions naming a verb (verb list)", 45, 64, True),
                    ("Wrong actions outside recipe work (verb list)", 35, 22, False),
                    ("Understanding with a list of expected items", 44, 35, True)]),
          para("Rows 1–3: asking for \"the food the hands work with\" instead of all food. Rows 4–5: the fixed verb list. Row 6: "
               "giving the observer a list of expected items (worse). A person checking 56 final notes against the frames found 93 % "
               "true or partly true.", SMALL),
          quote("take a tomato is a weird verb but it's the most correct", "checking the log's \"what is happening now\" answers"),
          para("One frame or several", H2),
          para("A single frame cannot show motion: \"stirring\" and \"holding a spoon\" can look the same. Keeping the last 1–3 looks "
               "in the observer's context was tested and was worse and twice as slow:"),
          dumbbell([("Actions naming a verb", 75, 70, True), ("Food descriptions correct", 77, 68, True)],
                   before="one frame", after="last 1–3 looks"),
          para("<b>Not yet tested: combining several frames into one input.</b> Instead of more images in the conversation, the "
               "frames of the last few seconds can be merged before the model reads them: video models of the same family merge each "
               f"two consecutive frames into one set of visual tokens {c('qwen2vl')}, so 4 frames cost about as much as 2; or an "
               f"image encoder's embeddings of the last frames can be averaged or stacked, which is known to carry motion "
               f"{c('bagad')}. Either would give the observer motion at little extra cost (decision D10).", SMALL)]

    S += [para("4. The item registry: keeping track of things", H1),
          problem("to answer \"where is the whisked egg now?\", K2 must know that the bowl seen now is the same bowl seen a minute "
                  "ago. A model looking at one frame at a time has no notion of \"the same\"; the registry gives it one."),
          *bullets(["The registry holds at most 8 things. The observer sees only their <b>names</b> and when each was last seen "
                    "(\"[5] bowl (seen 4 s ago)\"), never their states.",
                    "The observer answers \"= 5\" (same thing) or \"= new\". Code <b>vetoes</b> a link whose name, colour or material "
                    "disagrees, and links storage things (fridge drawer, cupboard) only with a shared colour or material or within 10 s.",
                    f"Things fade (weight × 0.75 per look) and retire after 3 minutes unseen, but can come back. The design follows "
                    f"streaming-memory work in which the writing model never sees the entity list's details and code does the "
                    f"matching {c('folio')}."]),
          evidence("names only against names with states, and the stricter linking rules:"),
          dumbbell([("States copied from the list, not seen", 20, 3, False), ("List echoed back", 26, 4, False),
                    ("Understanding score", 42, 46, True), ("Duplicate entries for one object (count)", 97, 18, False)],
                   before="previous design", after="new design"),
          para("Rows 1–3: showing states made the model copy them instead of looking. Row 4: letting retired things return and "
               "linking storage things strictly. With the final rules, 7 of 11 wrong links were blocked and 95 % of kept links were "
               "right; a person auditing later sightings found 88 % were the same physical object; same-object questions scored "
               "by code were 92 % right.", SMALL),
          para("A known weakness, from the same moment: the butter bowl is \"bowl-1\" at 2:07 and 2:11, but at 2:15, described "
               "without its colour, it became a second \"bowl-2\":"),
          code("2:07–2:15  bowl-1 (bowl): small, light blue, with butter\n"
               "2:15–2:19  bowl-2 (bowl): small with butter, on the counter      <- same bowl, split\n"
               "2:19–2:23  bowl-1 (bowl): small, light blue, with butter"),
          frames([("bowl_a", "2:07: \"bowl-1, small, light blue, with butter\""), ("bowl_b", "2:15: the same bowl, logged as a new \"bowl-2\"")],
                 width=W * 0.8),
          para("Remembering what each thing looks like", H2),
          para(f"Egocentric object memories keep identity by appearance: an embedding of the object, averaged over its sightings, "
               f"compared with each new sighting {c('amego', 'osnom')}. This was tested on the 89 later sightings the author had "
               "labelled as the same object (78) or a wrong link (11): the similarity between how a thing looks now and its average "
               "look so far."),
          bars([("Hand-object crop (DINOv2)", [0.87]), ("Whole frame (DINOv2)", [0.88]), ("Whole frame (SigLIP 2)", [0.91])],
               [("how well similarity separates right from wrong links (AUROC; 0.5 = chance, 1 = perfect)", BAR_HI)], hi=1.1,
               fmt="{:.2f}"),
          dumbbell([("Wrong links blocked (of 11)", 7, 9, True), ("Right links kept (of 78)", 74, 70, True)],
                   before="code rules alone", after="+ appearance", hi=80),
          para("Added to the code rules, appearance blocks 9 instead of 7 of the 11 wrong links, at the cost of 4 right links. The "
               "whole frame works as well as the object crop, so part of the signal is the place, not the object. With only 11 wrong "
               "links this is a candidate to build into the registry and re-check on a dataset with labelled object movements "
               f"{c('hdepic')}, not yet a result (decision D9).", SMALL)]

    S += [para("5. From notes to memory entries: the merge rule", H1),
          problem("the observer writes a note every ~4 s, so one action becomes many near-identical notes, and one odd look "
                  "becomes a false event. The merge rule turns the stream of notes into events with a start and an end: "
                  "repeated notes collapse into one entry, a real change opens a new one."),
          para("Formal definition", H2),
          para("<b>Input.</b> The notes of one track (food or action), in time order: (<i>t</i><sub>1</sub>, <i>x</i><sub>1</sub>), …, "
               "(<i>t</i><sub>N</sub>, <i>x</i><sub>N</sub>), where <i>t</i><sub>k</sub> is the frame time and <i>x</i><sub>k</sub> "
               f"the text. Each text is embedded with a sentence encoder <i>f</i> (MiniLM-L6 {c('minilm', 'sbert')}) and "
               "normalised: <i>e</i><sub>k</sub> = <i>f</i>(<i>x</i><sub>k</sub>) / ‖<i>f</i>(<i>x</i><sub>k</sub>)‖, so "
               "<i>e</i><sub>i</sub> · <i>e</i><sub>k</sub> is the cosine similarity. Parameters: <i>θ</i> = 0.50 (new-entry "
               "threshold), <i>m</i> = 3 s (minimum duration), <i>δ</i> = 0.80 (claim distinctness), <i>C</i> = 3 (claims per entry)."),
          para("<b>Step 1: grouping.</b> Open entry <i>S</i><sub>1</sub> = {1} with anchor <i>a</i> = <i>e</i><sub>1</sub>. For "
               "<i>k</i> = 2 … N: if <i>e</i><sub>k</sub> · <i>a</i> ≥ <i>θ</i>, add note <i>k</i> to the current entry; otherwise "
               "open a new entry {<i>k</i>} and set <i>a</i> = <i>e</i><sub>k</sub>. The anchor is the entry's <i>first</i> note, so "
               "slow drift cannot carry an entry away from what it started as."),
          para("<b>Step 2: times.</b> start(<i>S</i><sub>j</sub>) = time of its first note; end(<i>S</i><sub>j</sub>) = "
               "start(<i>S</i><sub>j+1</sub>); the last entry ends at the present moment."),
          para("<b>Step 3: absorbing short entries.</b> In order, <i>S</i><sub>j</sub> is absorbed into the previous kept entry "
               "(its end extended, its notes added) if end(<i>S</i><sub>j</sub>) − start(<i>S</i><sub>j</sub>) &lt; <i>m</i>, or "
               "if its first text is identical to the previous entry's."),
          para("<b>Step 4: the entry's text (claims).</b> Keep the first note <i>c</i><sub>1</sub>; then each later note of the "
               "entry, in order, is kept if its similarity to every kept claim is below <i>δ</i>, until <i>C</i> claims. The text "
               "is \"<i>c</i><sub>1</sub> / then: <i>c</i><sub>2</sub> / then: <i>c</i><sub>3</sub>\"."),
          para("<b>Items</b> use a simpler rule: a new entry whenever the registry's name for the thing in focus changes. "
               "<b>Transitions</b>: at each boundary between food entries, K2 records (time, food before, food after, action "
               "entry active at that time): the \"state, event, new state\" chain."),
          para("<b>Live property.</b> A new note can only extend the last entry or open a new one, so every entry except the last "
               "is final. The last entry is confirmed when the next note arrives (≈ 4 s later), which decides step 3."),
          para("Example (two looks at 2:07 and 2:11 form one entry; the next looks start new ones):"),
          code("ACTION 2:07–2:15  adding, butter, to the pan.\n"
               "ACTION 2:15–2:19  adding.\n"
               "ACTION 2:19–2:23  cutting."),
          evidence("the rule's two choices, each measured on the same notes:"),
          dumbbell([("Understanding, 4 s clock", 37, 48, True), ("Understanding, gate schedule", 42, 45, True),
                    ("Understanding, 8B observer", 40, 44, True)], before="absorb entries < 6 s", after="< 3 s"),
          para("The previous setting (6 s) absorbed every entry backed by a single look; at 3 s a single look can stand as an "
               "event, so short actions survive. It helped with every schedule and observer tried. The 8B row is there to show "
               "that the gain belongs to the rule, not to the 4B. A person comparing the two memories on 18 clips, names hidden, "
               "preferred the 3 s rule on 15.", SMALL),
          para("The author's notes from that blind comparison show what the shorter rule kept:"),
          quote("A lot more detail in A which can be useful", "A = the 3 s rule"),
          quote("A was never wrong and it ended up understanding what the person was peeling", "A = the 3 s rule"),
          quote("A describes the herb as chopped which is not true yet", "A = the 3 s rule: a single early look can be wrong"),
          dumbbell([("Understanding (local reader)", 43, 50, True), ("Later notes: food wrong", 35, 6, False),
                    ("Later notes: action wrong", 14, 7, False)], before="first note only", after="with claims"),
          para("Keeping up to two later, different notes in each entry raised the score by 7 points; later notes are more often "
               "right than the first one (rows 2–3: the first note vs later ones, each judged alone). With no merging at all (the "
               "reader given every note), the score fell (44 → 42 %) and false \"yes, it happened\" answers rose from about 20 % to "
               "about 32 %. θ and <i>m</i> were set on the development videos and are to be confirmed on the test videos.", SMALL)]

    S += [para("6. What K2 outputs: the memory record", H1),
          problem("Fusion and any question need one compact, searchable record, with times they can trust."),
          code("[1:59–2:03] FOOD:   sliced red tomatoes on cutting board, fresh and raw.\n"
               "[2:03–2:23] FOOD:   yellow butter in a small bowl, smooth texture.\n"
               "[2:07–2:15] ACTION: adding, butter, to the pan.\n"
               "[2:07–2:15] ITEMS:  bowl-1 (bowl): small, light blue, with butter\n"
               "transition  2:03  sliced red tomatoes ... -> yellow butter in a small bowl ...\n"
               "            during: cutting / then: cutting, tomatoes, on the board."),
          *bullets(["Every line carries K2's own time range; items keep an id across the session.",
                    "The full log is kept for Fusion; only a recent window is the \"working memory\".",
                    "<b>K2 does not judge mistakes or doneness:</b> it writes facts, and Fusion compares them with K1. Asked to flag "
                    "mistakes itself, the observer found 2–17 % of real errors while saying \"error\" up to 51 % of the time when there "
                    "was none; asked whether a finished step went wrong, it was at chance (48.5 %)."])]

    S += [para("7. Real time: how late is the memory?", H1),
          problem(f"a memory that is complete but minutes late cannot help while cooking. What counts is what the memory held at "
                  f"the moment of a question {c('streaming')}; many streaming memories run slower than real time {c('egostream')}."),
          para("Measured live on a laptop, 14 development videos, two identical runs:"),
          table([["Delay", "Value"],
                 ["Waiting for the next look after something happens", "0–4 s"],
                 ["One look (frame → note written)", "median 3.5 s; 95 % within 3.8 s"],
                 ["Visible start of an action → its entry written", "median 4.0 s and 3.5 s (two runs); range −2 to +6 s"],
                 ["Last entry confirmed by the merge rule", "at the next note, ≈ 4 s later"]], [0.55, 0.45]),
          para("An action reaches K2's memory about 4 s after it visibly begins, up to about 8 s in the worst case (a negative value "
               "means the entry started just before the hand-marked instant). Recipe <i>steps</i> are recognised by Fusion, whose "
               "own delay adds to this."),
          bars([("Action logged within 5 s of its start (% of 33)", [39, 45]),
                ("… and written by 10 s after it (% of 33)", [36, 0]), ("Understanding score (%)", [43.7, 44.2])],
               [("K2 alone", BAR_HI), ("K2 + recipe tracker on the same GPU", BAR_OTHER)], unit=" %", hi=60),
          para("K2 alone wrote every note within 3.8 s of its frame (95 %); with the recipe tracker's three large image models on the same laptop GPU, the loop fell minutes "
               "behind, so nothing arrived in time although the content was the same. \"K2 alone\" averages two runs (12 and 14 of 33), "
               "which differ by 2–3 of 33 because the frame each look gets depends on timing.", SMALL)]

    S += [para("8. The whole architecture", H1),
          para("Putting the parts together. Blue boxes are K2; the yellow box is outside it."),
          fig_pipeline(), Spacer(1, 6),
          table([["Part", "Problem it solves", "Setting", "Status"],
                 ["Camera input", "see what the cook sees, live", "head-mounted, 1 frame per second", "decided"],
                 ["When to look", "the observer is too slow for every frame", "latest frame every 4 s (gate: open)", "open (D1)"],
                 ["Observer", "pixels → a few consistent words", "Qwen3.5 4B, 4-bit, local; one frame", "being re-checked"],
                 ["Item registry", "the same object over time", "≤ 8 names, code veto, retire after 3 min", "adopted; appearance untested"],
                 ["Merge rule", "many notes → one event each", "first-note anchor, θ 0.50, m 3 s, 3 claims", "decided on development videos"],
                 ["Memory record", "one searchable, timed record", "food / action / items + transitions", "decided"]],
                [0.15, 0.3, 0.33, 0.22])]

    S += [para("9. Tried and left out", H1),
          table([["Idea", "Result", "Why left out"],
                 ["<b>A light image model marking boundaries</b> (flags moments the picture stops being predictable)",
                  "finds real boundaries better than chance; but when it shaped the memory the score fell: 44 % → 33 % (cuts only "
                  "at its boundaries), 37 % (it dates the cuts), 41 % (its cuts added)", "never improved the memory"],
                 ["Several looks kept in the observer's context", "section 3", "worse and slower"],
                 ["Look again at stored frames when asked", "45 % / 38 % vs 42 %", "not robust"],
                 ["Mistake and doneness judgements in K2", "section 6", "at chance; Fusion's job"],
                 ["Bigger observers", "Figure 1", "no better, slower"]], [0.3, 0.42, 0.28])]

    S += [para("Directions from recent research", H2),
          table([["Idea", "What the literature says", "Fit for K2"],
                 ["<b>Fewer image tokens</b> (lower resolution, or drop / merge similar visual tokens before the language model)",
                  "most of a look's time is reading the image; training-free pruning keeps about 95 % of quality at a fraction of the "
                  "tokens (VisionZip, DivPrune)", "best fit: a budget sweep needs no code; pruning about 50 lines (D11)"],
                 ["Use only part of the model (nested models such as Gemma's E2B / E4B, layer skipping, mixture-of-experts)",
                  "saves memory or decoding time; K2's cost is reading the image, and its answers are only ~40 tokens",
                  "small gain; most methods need retraining or do not fit 16 GB"],
                 ["<b>Clustering</b> (e-means: k-means with running averages)", "e-means is built for billions of vectors offline; the "
                  "running-average update is the same idea as an object memory that averages each thing's look (AMEGO)",
                  "the registry's appearance test above is online clustering; a running average per thing is the natural next step (D12)"]],
                [0.27, 0.43, 0.30])]

    S += [para("10. What is not K2: the reader, the judge and Fusion", H1),
          table([["", "What it does", "Part of the assistant?"],
                 ["<b>Reader</b> (Qwen3.5 9B)", "answers a question (\"when did whisking start?\") from K2's log as text; never sees the video",
                  "a testing instrument; in the assistant the same kind of reading sits inside Fusion"],
                 ["<b>Judge</b>", "<b>grades an answer when a script cannot</b>: free text such as \"what is happening now?\" "
                  "(2 right, 1 partly, 0 wrong). Times, yes / no and order are graded by a script instead",
                  "no: only a measuring tool, used when testing"],
                 ["<b>Fusion</b>", "uses K1's recipe knowledge on K2's log: steps, skipped steps, order, errors, alerts", "yes: the next module"]],
                [0.2, 0.5, 0.3]),
          Spacer(1, 6),
          para(f"<b>How the judge is itself checked.</b> Model judges have known biases, such as favouring answers from their own "
               f"model family {c('mtbench')}, so their grades are compared with a person's on the same answers, using agreement "
               f"beyond chance (Cohen's κ {c('cohen')}). The judge for \"what is happening now?\" agrees with the person 79 % of "
               "the time (κ 0.59) and is used; the judge of whether K2's notes are true reaches only κ 0.22–0.29 and is used for "
               "rough ranking only. Both are more lenient than the person, so judged scores are corrected with the person's labels "
               f"(prediction-powered inference {c('ppi')}), and a conclusion must also hold under a second judge from another "
               "model family. Wherever possible, answers are graded by script instead."),
          fig_testing()]

    S += [para("11. Open problems in K2", H1),
          *bullets(["<b>Choosing the entry that starts a step.</b> The log has the step's action within 5 s of about half the "
                    "hand-marked starts, but among several similar entries (\"cutting\", \"cutting\", …); neither the reader (9 of 26) "
                    "nor a word-matching rule (6 of 26) reliably picks the first right one.",
                    "<b>When to look</b> (section 2) and <b>motion</b> (section 3) are open.",
                    "<b>Look-alike containers</b> are split or merged (section 4); appearance matching is untested.",
                    f"<b>Data.</b> The development dataset dates steps from their preparation (section 2)."]),
          para("The next dataset: HD-EPIC", H2),
          para(f"K2's design is now re-tested on HD-EPIC {c('hdepic')}: unscripted cooking in 9 home kitchens, filmed with smart "
               "glasses, 59,000 actions each timed by at least 3 people, 20,000 tracked object movements, and egg recipes. Two "
               "participants with the most egg recipes are used for development and a third is held out for the test. CaptainCook4D "
               "stays for what HD-EPIC lacks: labelled mistakes."),
          table([["Downside", "How it is handled"],
                 ["No mistake labels", "mistakes stay on CaptainCook4D (Fusion's job anyway)"],
                 ["Fisheye glasses camera, unlike the study headset", "report on raw frames; a centre crop or undistortion as a check"],
                 ["Very fine actions (about 24 per minute)", "score at coarser verb classes and with a tolerance curve"],
                 ["Only 9 people and kitchens", "results per kitchen; hold one participant out"],
                 ["Licence stated as CC BY 4.0 on the data page, non-commercial on the site", "academic use only"],
                 ["Most objects move only a few times", "identity scored on objects moved at least twice"]], [0.45, 0.55])]

    D = json.load(open("data/author/k2_architecture_input.json"))["decisions"]
    S += [para("12. Decisions and the author's view", H1),
          para("The author's opinion on each open decision, recorded as the document is built. \"–\" = not given yet."),
          table([["", "Part", "Decision", "Options", "Recommendation", "Author's view"]] +
                [[d["id"], d["part"], d["question"], d["options"], d["recommendation"], d["author"] or "–"] for d in D],
                [0.05, 0.11, 0.27, 0.18, 0.19, 0.20])]

    S += [para("References", H1)] + [Paragraph(f"[{i + 1}] {r}", ParagraphStyle("ref", parent=SMALL, leftIndent=14, firstLineIndent=-14,
                                                                                  spaceAfter=2)) for i, r in enumerate(REFS)]

    S += [para("Appendix: where each result is recorded", H1),
          para("Experiment ids refer to sections of <font face='Courier'>k2/EXPERIMENTS.md</font>.", SMALL),
          table([["Table / figure", "Experiments"],
                 ["Figure 1 (models)", "E08; screen E23; final-rule 8B E24; MiniCPM-V on all videos; re-check E182 (running)"],
                 ["Figure 2 (what moved the score)", "E24, E36, E21, E15b (memory); E08 (model size); E13, E14, E14c, E18s, E24 (schedule)"],
                 ["Section 2 (when to look)", "E03, E06, E19 (gate cost), E24, E27, E174, E178, E179"],
                 ["Section 3 (observer)", "E23, E24, E38, E37a, E08, E33, E20, E43a"],
                 ["Section 4 (registry)", "E21, E21c, E30b, E34, E34b, E28; appearance matching E35 (designed, not run)"],
                 ["Section 5 (merge rule)", "E24 (variants, blind page), E36, E36b, dev06bcalls; code src/k2_bench/memory.py"],
                 ["Section 6 (no mistakes in K2)", "E08 error layer, E118"],
                 ["Section 7 (real time)", "E178, E179, E180, E181"],
                 ["Section 9 (left out)", "E15, E15b–e, E18s, E18g"],
                 ["Section 10 (judges)", "E176, E177"], ["Section 11 (open problems)", "E174, E175, E181"]],
                [0.35, 0.65])]

    flat = []
    for x in S:
        flat += x if isinstance(x, list) else [x]
    S = flat

    def deco(cv, doc):
        cv.saveState()
        cv.setFont("Body", 7.5)
        cv.setFillColor(MUTED)
        cv.drawString(18 * mm, 10 * mm, "K2 architecture, draft")
        cv.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
        cv.restoreState()
    SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="K2 architecture", author="Thesis").build(S, onFirstPage=deco, onLaterPages=deco)
    print("wrote", out)


if __name__ == "__main__":
    build()
