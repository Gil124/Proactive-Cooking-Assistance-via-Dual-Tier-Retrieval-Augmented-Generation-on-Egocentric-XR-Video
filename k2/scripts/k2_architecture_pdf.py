"""K2 architecture explainer, part by part (results/report/K2_architecture.pdf).

Part 1 of the method document: what K2 is, each part with a real example from the development logs, the evidence
behind every decision (a table or chart each), the formal merge rule, the whole architecture, and what sits around it
(reader, judge, Fusion). Written for a reader without the project's context: no experiment ids or dates in the text;
the appendix maps each table and figure to its experiment in EXPERIMENTS.md. Facts: Notes/19-k2-design.md,
config/k2_observe.yaml, config/k2_memory.yaml, src/k2_bench/memory.py, EXPERIMENTS.md.
Usage: uv run --with reportlab python scripts/k2_architecture_pdf.py
"""
import json

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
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


BAR, BAR_HI, BAR_OTHER, NEG = colors.HexColor("#93c5fd"), colors.HexColor("#1d4ed8"), colors.HexColor("#d4a373"), colors.HexColor("#b91c1c")


def fig_modules():
    d = Drawing(W, 120)
    box(d, 10, 70, 120, 40, "K1 — recipe knowledge", K1C, ["steps, ingredients, task graph", "from the written recipe, offline"])
    box(d, 10, 10, 120, 40, "K2 — real-time memory", K2C, ["what is visibly happening, when", "from the camera, no recipe"])
    box(d, 200, 40, 120, 40, "Fusion", FUC, ["compares the two", "skipped step, wrong order, next step"])
    box(d, 380, 40, 95, 40, "Assistant", colors.white, ["speaks to the cook", "(glasses)"])
    arrow(d, 130, 90, 200, 66)
    arrow(d, 130, 30, 200, 54)
    arrow(d, 320, 60, 380, 60)
    return d


def fig_models():
    """Understanding score by observer model, same setup for all (one reading pass, 14 development videos)."""
    rows = [("Gemini Flash (commercial)", "size not disclosed", 41), ("Qwen3-VL 8B", "8B", 40), ("Qwen3.5 4B — chosen", "4B", 37),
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
            ("memory", "Merge rule 6 → 3 s (8B observer)", 4),
            ("memory", "Merge rule 6 → 3 s (gate schedule)", 3),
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


def evidence(t):
    return para(f"<b>Evidence.</b> {t}")


def build(out="results/report/K2_architecture.pdf"):
    S = []
    S += [para("K2 — the real-time kitchen memory, part by part", ParagraphStyle("t", parent=H1, fontSize=20, leading=24)),
          para("Method explainer, part 1: K2. Draft.", SMALL), Spacer(1, 6)]

    S += [para("How to read the evidence", H2),
          para("Every design decision below comes with a table or chart that backs it. Three measures recur:"),
          table([["Measure", "What it means"],
                 ["<b>Understanding score</b>", "618 fixed questions about the 14 development videos (\"what is happening now?\", \"when did this "
                  "step start?\", \"in which order?\", \"was this done?\", \"did something go wrong?\"), answered by a separate text-only model "
                  "that sees <i>only</i> K2's memory, never the video. The share answered correctly is how much of the kitchen K2's memory "
                  "captured. Differences under about 5 points are within noise; with the local reading model, under about 8."],
                 ["<b>Hand-marked start times</b>", "for 26–42 moments, a person watched the video and marked the instant the action "
                  "visibly begins (e.g. the knife first touches the tomato, not when the tomato is fetched from the fridge). Used to check "
                  "<i>when</i> K2 logs an action."],
                 ["<b>Note truth</b>", "a person checked whether what K2 wrote at a moment is true of the frames (true / partly / wrong)."]],
                [0.24, 0.76]),
          para("<b>Development videos</b> are 14 cooking recordings from a public dataset (CaptainCook4D) used to design K2; the "
               "held-out test videos have not been used. The appendix lists where each result is recorded.", SMALL)]

    S += [para("0. Where K2 sits", H1),
          para("The assistant has three modules. <b>K1</b> turns a written recipe into structured knowledge (steps, ingredients, "
               "a task graph of what must come before what). <b>K2</b> watches the cook through a head camera and keeps a "
               "time-stamped memory of what is visibly happening. <b>Fusion</b> compares the two: it is the part that can say "
               "\"you skipped the salt\" or \"next, flip the egg\"."),
          fig_modules(), Spacer(1, 4),
          para("<b>The rule that defines K2:</b> K2 uses <b>no recipe</b> — no step list, no task graph, and no component trained on "
               "recipe-step labels. It records what anyone could see: actions as a verb and an object, the food in the hands, the "
               "things being used and their states, and when each changed. Anything that uses the recipe belongs to Fusion. This "
               "keeps K2 reusable for any recipe and lets Fusion's gain from recipe knowledge be measured on its own."),
          para("<b>The goal:</b> the best small, local model and design for real-time awareness in a kitchen: what the person is "
               "doing, with what, what just changed, and what happened when."),
          para("<b>The finding that shaped the design: the memory is the bottleneck, not the model.</b> Figure 1 compares twelve "
               "vision-language models as K2's observer under the same setup: models of 9B, 26B, 27B and 31B parameters all score "
               "<i>below</i> the 4B, and the best commercial model is only 4 points above it. Figure 2 shows what moved the score "
               "instead: changing how notes become memory moved it by up to 11 points either way, more than changing the model or "
               "the schedule of looking."),
          para("Figure 1. Understanding score by observer model (same setup for all; one reading pass; the top five are within each "
               "other's uncertainty). *Scored on 7 of the 14 videos.", SMALL),
          fig_models(), Spacer(1, 8),
          para("Figure 2. Change in the understanding score when one part of K2 is changed (points; each bar against its own "
               "baseline). Blue: the memory. Brown: the model or the schedule. †Measured with the local reading model.", SMALL),
          fig_levers()]

    S += [para("1. Input: the head camera", H1),
          para("K2 takes the video of a <b>head-mounted camera</b> and decodes <b>one frame per second</b> as it arrives, the way a "
               "live stream would (it never reads ahead). Audio is not used in this version; it is a possible extension."),
          table([["Setting", "Value", "Why"],
                 ["Frames into K2", "1 per second", "the observer can use at most one frame per ~4 s anyway (section 2)"],
                 ["Audio", "not used", "kept for a possible later extension"]], [0.22, 0.2, 0.58])]

    S += [para("2. When to look", H1),
          para("Looking costs time: one look by the observer takes about 3.5 s on a laptop GPU. So K2 cannot look at every frame. "
               "<b>Decision: look at the latest frame every 4 s</b> (a slot missed while the observer is still busy is skipped)."),
          evidence("A cleverer schedule — a <i>gate</i> that looks only when the picture changes — was tested against the plain clock:"),
          table([["Comparison", "Gate", "Plain 4 s clock", "Reading"],
                 ["Understanding score, with the final merge rule", "45 %", "48 %", "no advantage for the gate"],
                 ["Frames looked at", "13 % (87 % skipped)", "every 4th second", "the gate saves looks"],
                 ["Is a look near a hand-marked start time (±2 s)?", "90 %", "79 % (random times)", "difference within uncertainty"],
                 ["Five times more looks (one per second)", "–", "+2 points on how soon changes appear", "more looks barely help"],
                 ["Running live on one laptop GPU", "needs an image model beside the observer; the loop fell minutes behind",
                  "every note written within 3.8 s", "only the clock is real-time"]], [0.32, 0.2, 0.2, 0.28]),
          para("So the plain clock is as good on content, and it is the only schedule that runs in real time on the laptop.")]

    S += [para("3. The observer: the one model that looks", H1),
          para("The observer is a small vision-language model, <b>Qwen3.5 4B, 4-bit, running locally</b>. It is the only part of K2 "
               "that sees pixels. At each look it gets the current frame and a short list of things seen earlier, and must answer "
               "in exactly three lines:"),
          table([["Line", "What it asks", "Limit"],
                 ["<b>Food</b>", "the food the hands work with, else the food in the pan or bowl, and how it looks (colour, texture, how cut or cooked)", "≤ 12 words"],
                 ["<b>Action</b>", "what the hands are doing: one verb from a fixed list of 13 — cutting, peeling, cracking, stirring, whisking, "
                  "pouring, adding, taking, putting, opening, washing, holding, other — then the object", "≤ 8 words"],
                 ["<b>Thing</b>", "the main food or container in use, how it looks or where it is, and whether it is one already in the list (its number) or new", "≤ 6 words"]],
                [0.12, 0.73, 0.15]),
          Spacer(1, 4),
          para("A real look, 2 min 7 s into a development video; the note was written 3.7 s after its frame:"),
          code("Food:   yellow butter, soft and in a small bowl.\n"
               "Action: adding, butter, to the pan.\n"
               "Thing:  bowl: small, light blue, with butter = 5"),
          para("<b>The observer never writes times.</b> The clock stamps every note with its frame's time, so a model cannot invent one."),
          para("<b>Decision: Qwen3.5 4B.</b>"),
          evidence("Figure 1 (bigger is not better), and a screen of lighter models for speed (3 videos):"),
          table([["Model", "Size", "Understanding", "Seconds per look"],
                 ["<b>Qwen3.5 4B</b>", "4B", "<b>44 %</b>", "1.63"], ["Qwen3.5 2B", "2B", "44 %", "0.97"],
                 ["MiniCPM-V 4.7", "1B", "42 % (on all 14 videos: 29 % vs the 4B's 47 %)", "0.93"],
                 ["Qwen3-VL 2B", "2B", "41 %", "0.65"], ["Qwen3-VL 4B", "4B", "40 %", "1.38"],
                 ["SmolVLM2", "2.2B", "29 %", "4.12"], ["LFM2.5-VL", "1.6B", "28 %", "0.59"], ["Ministral 3", "3B", "26 %", "2.80"]],
                [0.25, 0.1, 0.45, 0.2]),
          para("With the final merge rule on the 4 s clock, the 4B also beats Qwen3-VL 8B: 48 % vs 44 %.", SMALL),
          para("<b>Decision: these three lines, a fixed verb list, no list of expected items.</b>"),
          evidence(""),
          table([["Change to what the observer is asked", "Before", "After", "Measure"],
                 ["Food = \"the food the hands work with\" (instead of all food)", "57 %", "77 %", "food descriptions correct"],
                 ["   same change", "34 %", "50 %", "\"what is happening now?\" answered right"],
                 ["   same change", "46 %", "20 %", "notes saying \"no food visible\""],
                 ["Action = one verb from a fixed list of 13", "45 %", "64 %", "actions naming a verb"],
                 ["   same change", "35 %", "22 %", "wrong actions when the cook is not doing recipe work"],
                 ["Give the observer a list of expected items", "44 %", "35 %", "understanding score (worse)"],
                 ["Give the observer a list of expected items", "66 %", "59–63 %", "food descriptions precise (worse)"]],
                [0.5, 0.12, 0.12, 0.26]),
          para("A person checking 56 of the final notes against the frames found 93 % true or partly true (61 % fully true).", SMALL),
          para("<b>Decision: one frame per look.</b> Giving the observer several frames was tried twice and did not help:"),
          table([["Variant", "One frame", "Several frames", "Measure"],
                 ["4 frames as a 2 × 2 grid (last 3 s)", "46 %", "47 %", "understanding (no real change)"],
                 ["   same", "+26", "+16", "how well entry boundaries match real changes (worse)"],
                 ["The last 1–3 looks kept as a conversation", "75 % / 77 %", "70 % / 68 %", "verbs named / food correct (worse)"],
                 ["   same", "2.5 s", "4.8 s", "time per look (twice as slow)"]], [0.4, 0.15, 0.17, 0.28])]

    S += [para("4. The item registry: keeping track of things", H1),
          para("To answer \"where is the whisked egg now?\" K2 must know that the bowl at 2:07 is the same bowl as at 1:40. This is "
               "<b>anchoring</b>, and it is done by code, not by the model:"),
          *bullets(["The registry holds at most 8 things. The observer sees only their <b>names</b> and when each was last seen "
                    "(\"[5] bowl (seen 4 s ago)\"), never their states.",
                    "The observer answers \"= 5\" (same thing) or \"= new\". Code <b>vetoes</b> a link whose name, colour or material "
                    "disagrees, and links storage things (fridge drawer, cupboard) only with a shared colour or material or within 10 s.",
                    "Things fade (weight × 0.75 per look) and retire after 3 minutes unseen, but can come back."]),
          para("<b>Decision: names only, code vetoes, retired things can return.</b>"),
          evidence(""),
          table([["Comparison", "Result", "Reading"],
                 ["List shows names <i>and</i> states vs names only", "states copied from the list instead of seen: 20 % vs 3 %; "
                  "list echoed: 26 % vs 4 %", "showing states makes the model stop looking"],
                 ["   same", "understanding 42 % vs 46 %", "names only is better"],
                 ["Retired things allowed to return + stricter storage rule", "duplicate entries for one object: 97 → 18; "
                  "7 of 11 wrong links blocked; 95 % of kept links right", "adopted"],
                 ["A person auditing later sightings", "88 % were the same physical thing (78 of 89)", "–"],
                 ["Same-object questions, scored by code", "92 % right (answered questions)", "–"],
                 ["Observer without the list at all", "same-object 71 %; food truth 77 % vs 83 %", "the list is needed for identity, "
                  "and costs some food truth"]], [0.33, 0.42, 0.25]),
          para("A known weakness, from the same moment: the butter bowl is \"bowl-1\" at 2:07 and 2:11, but at 2:15, described "
               "without its colour, it became a second \"bowl-2\":"),
          code("2:07–2:15  bowl-1 (bowl): small, light blue, with butter\n"
               "2:15–2:19  bowl-2 (bowl): small with butter, on the counter      <- same bowl, split\n"
               "2:19–2:23  bowl-1 (bowl): small, light blue, with butter"),
          para("<b>Not yet tested: storing an image embedding with each thing.</b> Matching things by appearance (an embedding of "
               "the object's crop saved with its description) was designed but never run; nor was any registry that stores image "
               "embeddings. Position from the headset separated fixed places (drawers) but not carried things (same thing 0.21 m "
               "apart vs wrong links 1.66 m, but carried things move). It would target exactly the bowl split above.", SMALL)]

    S += [para("5. From notes to memory entries: the merge rule", H1),
          para("The observer writes a note every ~4 s, but \"adding butter\" written twice is one event, not two. The merge rule "
               "(code) turns the stream of notes into <b>entries</b> with a start and an end. It runs separately on the food and "
               "action notes."),
          para("Formal definition", H2),
          para("<b>Input.</b> The notes of one track, in time order: (<i>t</i><sub>1</sub>, <i>x</i><sub>1</sub>), …, "
               "(<i>t</i><sub>N</sub>, <i>x</i><sub>N</sub>), where <i>t</i><sub>k</sub> is the frame time and <i>x</i><sub>k</sub> "
               "the text. Each text is embedded with a sentence encoder <i>f</i> (MiniLM-L6) and normalised: "
               "<i>e</i><sub>k</sub> = <i>f</i>(<i>x</i><sub>k</sub>) / ‖<i>f</i>(<i>x</i><sub>k</sub>)‖, so "
               "<i>e</i><sub>i</sub> · <i>e</i><sub>k</sub> is the cosine similarity. Parameters: <i>θ</i> = 0.50 (new-entry "
               "threshold), <i>m</i> = 3 s (minimum duration), <i>δ</i> = 0.80 (claim distinctness), <i>C</i> = 3 (claims per entry)."),
          para("<b>Step 1 — grouping.</b> Open entry <i>S</i><sub>1</sub> = {1} with anchor <i>a</i> = <i>e</i><sub>1</sub>. For "
               "<i>k</i> = 2 … N: if <i>e</i><sub>k</sub> · <i>a</i> ≥ <i>θ</i>, add note <i>k</i> to the current entry; otherwise "
               "open a new entry {<i>k</i>} and set <i>a</i> = <i>e</i><sub>k</sub>. The anchor is the entry's <i>first</i> note, so "
               "slow drift cannot carry an entry away from what it started as."),
          para("<b>Step 2 — times.</b> start(<i>S</i><sub>j</sub>) = time of its first note; end(<i>S</i><sub>j</sub>) = "
               "start(<i>S</i><sub>j+1</sub>); the last entry ends at the present moment."),
          para("<b>Step 3 — absorbing short entries.</b> In order, <i>S</i><sub>j</sub> is absorbed into the previous kept entry "
               "(its end extended, its notes added) if end(<i>S</i><sub>j</sub>) − start(<i>S</i><sub>j</sub>) &lt; <i>m</i>, or "
               "if its first text is identical to the previous entry's."),
          para("<b>Step 4 — the entry's text (claims).</b> Keep the first note <i>c</i><sub>1</sub>; then each later note of the "
               "entry, in order, is kept if its similarity to every kept claim is below <i>δ</i>, until <i>C</i> claims. The text "
               "is \"<i>c</i><sub>1</sub> / then: <i>c</i><sub>2</sub> / then: <i>c</i><sub>3</sub>\"."),
          para("<b>Items</b> use a simpler rule: a new entry whenever the registry's name for the thing in focus changes. "
               "<b>Transitions</b>: at each boundary between food entries, K2 records (time, food before, food after, action "
               "entry active at that time) — the \"state, event, new state\" chain."),
          para("<b>Live property.</b> A new note can only extend the last entry or open a new one, so every entry except the last "
               "is final. The last entry is confirmed when the next note arrives (≈ 4 s later), which decides step 3."),
          para("Example (two looks at 2:07 and 2:11 form one entry; the following looks start new ones):"),
          code("ACTION 2:07–2:15  adding, butter, to the pan.\n"
               "ACTION 2:15–2:19  adding.\n"
               "ACTION 2:19–2:23  cutting."),
          para("<b>Decision: anchor on the first note, θ = 0.50, m = 3 s, up to 3 claims.</b>"),
          evidence("Variants run on the same notes (14 videos). \"Delay\" is how long a real change takes to appear as a new entry; "
                   "\"lift\" is how much better than random times the entry boundaries line up with real changes (points)."),
          table([["Variant", "Delay", "Lift", "Entries / min"],
                 ["first note, θ 0.50, absorb &lt; 6 s (previous setting)", "3.1 s", "+16", "4.3"],
                 ["<b>first note, θ 0.50, absorb &lt; 3 s (chosen)</b>", "<b>0.4 s</b>", "<b>+17</b>", "8.7"],
                 ["first note, θ 0.50, no absorbing", "0.4 s", "+17", "8.7"],
                 ["previous note as anchor, absorb &lt; 6 s", "3.1 s", "+20", "4.1"],
                 ["previous note as anchor, absorb &lt; 3 s", "0.4 s", "+19", "8.4"],
                 ["first note, θ 0.60, absorb &lt; 3 s", "0.2 s", "+16", "10.2"]], [0.55, 0.15, 0.13, 0.17]),
          table([["Effect of the chosen rule (3 s instead of 6 s)", "Before", "After"],
                 ["Understanding, 4 s clock", "37 %", "48 %"], ["Understanding, gate", "42 %", "45 %"],
                 ["Understanding, 8B observer", "40 %", "44 %"],
                 ["Blind comparison by a person (18 clips, names hidden)", "–", "3 s rule preferred on 15 / 18"],
                 ["Entries keep up to 2 later distinct notes (claims)", "43 %", "50 % (local reader)"],
                 ["   later claims vs first notes, food wrong / action wrong", "35 % / 14 % (first)", "6 % / 7 % (later)"],
                 ["No merging at all: the reader sees every note", "44 %", "42 %; false \"yes, it happened\" 19–21 → 31–34 %"]],
                [0.5, 0.2, 0.3]),
          para("With one look every ~4 s, absorbing entries under 3 s changes little (the chosen and the no-absorbing rows are "
               "equal); what mattered was not absorbing every single-look entry, as the 6 s setting did.", SMALL),
          para("The previous-note anchor has a slightly higher lift but lets an entry drift; the first-note anchor was kept for "
               "stability. θ and <i>m</i> were set on the development videos and are to be confirmed on the test videos.", SMALL)]

    S += [para("6. What K2 outputs: the memory record", H1),
          para("The result is a plain, time-stamped log. This is everything Fusion (or a question-answering reader) receives:"),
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
          para("Measured on the 14 development videos, run live on a laptop (two identical runs):"),
          table([["Delay", "Value"],
                 ["Waiting for the next look after something happens", "0–4 s (looks every 4 s)"],
                 ["One look (frame → note written)", "median 3.5 s, 95 % of notes within 3.8 s"],
                 ["Hand-marked start of an action → matching entry written", "median 4.0 s (run 1) and 3.5 s (run 2); range −2 to +6 s"],
                 ["Last entry confirmed (merge rule, step 3)", "at the next note, ≈ 4 s later"]], [0.55, 0.45]),
          para("So an action reaches K2's memory about 4 s after it visibly begins, up to about 8 s in the worst case. (A negative "
               "value means the matching entry started a little before the marked instant.) K2 does not detect recipe <i>steps</i>; "
               "that is Fusion's job, and its delay adds to this one."),
          table([["Live comparison (14 videos)", "K2 alone", "K2 + a recipe tracker on the same GPU", "Offline (no time limit)"],
                 ["Note written after its frame (95 %)", "3.7–3.8 s", "135–855 s (falls behind)", "–"],
                 ["Action logged within 5 s of a hand-marked start (of 33)", "12 (repeat: 14)", "15", "17"],
                 ["… and written by 10 s after the start", "12", "0", "–"],
                 ["Understanding score", "43.7 %", "44.2 %", "45.0 %"]], [0.38, 0.17, 0.27, 0.18]),
          para("Two identical live runs differ by 2–3 of 33 (8 moments are found in only one run), so the columns are equal on "
               "content; they differ on time.", SMALL)]

    S += [para("8. The whole architecture", H1),
          para("Putting the parts together. Blue boxes are K2; the yellow box is outside it."),
          fig_pipeline(), Spacer(1, 6),
          table([["Part", "What it does", "Setting", "Status"],
                 ["Camera input", "frames as they arrive", "1 per second", "decided"],
                 ["When to look", "picks the frame to look at", "latest frame every 4 s", "decided"],
                 ["Observer", "the only part that sees: Food / Action / Thing", "Qwen3.5 4B, 4-bit, local; one frame per look", "decided"],
                 ["Item registry", "same physical thing over time", "≤ 8 names, code veto, retire after 3 min", "adopted; appearance matching untested"],
                 ["Merge rule", "notes → entries", "first-note anchor, θ 0.50, m 3 s, 3 claims", "decided on development videos"],
                 ["Memory record", "food / action / items tracks + transitions", "times from K2's clock", "decided"]],
                [0.15, 0.3, 0.33, 0.22])]

    S += [para("9. Tried and left out", H1),
          table([["Idea", "Result", "Why left out"],
                 ["<b>A light image model marking boundaries</b> (a small encoder flags moments the picture stops being predictable)",
                  "finds real boundaries better than chance (+0.16 F1); but when it shaped the memory, understanding fell: 44 % → 33 % "
                  "(cuts only at its boundaries), 37 % (it dates the cuts), 41 % (its cuts added)", "never improved the memory, and "
                  "on one laptop GPU it slows the live loop"],
                 ["Gate (look only when the picture changes)", "see section 2", "no gain once the merge rule is in; not real-time"],
                 ["Several frames per look", "see section 3", "no gain, slower"],
                 ["Look again at stored frames when asked", "45 % / 38 % vs 42 %", "not robust"],
                 ["Mistake and doneness judgements in K2", "see section 6", "at chance; Fusion's job"],
                 ["Bigger observers", "Figure 1", "no better, slower"]], [0.3, 0.42, 0.28])]

    S += [para("10. What is not K2: the reader, the judge and Fusion", H1),
          para("Three other models appear in the results. None of them is part of K2:"),
          table([["", "What it does", "Part of the assistant?"],
                 ["<b>Reader</b> (Qwen3.5 9B)", "answers a question (\"when did whisking start?\") from K2's log as text; never sees the video",
                  "a testing instrument; in the assistant the same kind of reading sits inside Fusion"],
                 ["<b>Judge</b>", "<b>grades an answer when a script cannot</b> — free text such as \"what is happening now?\" "
                  "(2 right, 1 partly, 0 wrong). Times, yes / no and order are graded by a script instead",
                  "no: only a measuring tool, used when testing"],
                 ["<b>Fusion</b>", "uses K1's recipe knowledge on K2's log: steps, skipped steps, order, errors, alerts", "yes: the next module"]],
                [0.2, 0.5, 0.3]),
          Spacer(1, 6),
          para("<b>How the judge is itself checked.</b> Because a judge can be wrong, its grades are compared with a person's on the "
               "same answers. The judge for \"what is happening now?\" agrees with the person 79 % of the time (Cohen's κ 0.59, "
               "agreement beyond chance) and is used; the judge of whether K2's notes are true reaches only κ 0.22–0.29 and is used "
               "for rough ranking only. Both are more lenient than the person, so judged scores are corrected with the person's labels "
               "(prediction-powered inference), and a conclusion must also hold under a second judge from another model family. "
               "Wherever possible, answers are graded by script instead."),
          fig_testing(),
          para("The log itself is scored directly against hand-marked start times (no reader, no judge). The reader and the judge "
               "enter only when a question is asked; human labels sit at the bottom of the chain and check everything above them. A "
               "second person labelling the same moments will show how far two people agree — the ceiling for any judge.", SMALL)]

    S += [para("11. Open problems in K2", H1),
          *bullets(["<b>Choosing the entry that starts a step.</b> The log has the step's action within 5 s of about half the "
                    "hand-marked starts, but among several similar entries (\"cutting\", \"cutting\", …); neither the reader (9 of 26) "
                    "nor a word-matching rule (6 of 26) reliably picks the first right one.",
                    "<b>Look-alike containers</b> are split or merged (section 4); appearance matching is untested.",
                    "<b>Run-to-run noise in live runs.</b> Which frame the observer gets depends on timing, so live results are "
                    "averaged over at least two runs.",
                    "<b>Data.</b> The development dataset's step start times include the preparation (a median 9 s before the action "
                    "visibly begins, on 26 checked moments); a dataset with precisely timed actions is needed for a firm evaluation."])]

    D = json.load(open("data/author/k2_architecture_input.json"))["decisions"]
    S += [para("12. Decisions and the author's view", H1),
          para("The author's opinion on each open decision, recorded as the document is built. \"–\" = not given yet."),
          table([["", "Part", "Decision", "Options", "Recommendation", "Author's view"]] +
                [[d["id"], d["part"], d["question"], d["options"], d["recommendation"], d["author"] or "–"] for d in D],
                [0.05, 0.11, 0.27, 0.18, 0.19, 0.20])]

    S += [para("Appendix: where each result is recorded", H1),
          para("Experiment ids refer to sections of <font face='Courier'>k2/EXPERIMENTS.md</font>.", SMALL),
          table([["Table / figure", "Experiments"],
                 ["Figure 1 (models)", "E08 (12 observers, same setup); 3-video screen E23; 8B with final rule E24"],
                 ["Figure 2 (what moved the score)", "E24, E36, E21, E15b (memory); E08 (model size); E13, E14, E14c, E18s, E24 (schedule)"],
                 ["Section 2 (when to look)", "E03, E06, E24, E27, E174, E178, E179"],
                 ["Section 3 (observer prompt, frames)", "E38, E37a, E08, E33, E20, E37d, E43a, E23"],
                 ["Section 4 (registry)", "E21, E21c, E30b, E34, E34b, E28; appearance matching E35 (designed, not run)"],
                 ["Section 5 (merge rule)", "E24 (variants, blind page), E36, E36b, dev06bcalls; code src/k2_bench/memory.py"],
                 ["Section 6 (no mistakes in K2)", "E08 error layer, E118"],
                 ["Section 7 (real time)", "E178, E179, E180, E181"],
                 ["Section 9 (left out)", "E15, E15b–e, E15e, E18s, E18g"],
                 ["Section 10 (judges)", "E176, E177"], ["Section 11 (open problems)", "E174, E175, E181, the author's onset labels"]],
                [0.35, 0.65])]

    flat = []
    for x in S:
        flat += x if isinstance(x, list) else [x]
    S = flat

    def deco(c, doc):
        c.saveState()
        c.setFont("Body", 7.5)
        c.setFillColor(MUTED)
        c.drawString(18 * mm, 10 * mm, "K2 architecture — draft")
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
        c.restoreState()
    SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="K2 architecture", author="Thesis").build(S, onFirstPage=deco, onLaterPages=deco)
    print("wrote", out)


if __name__ == "__main__":
    build()
