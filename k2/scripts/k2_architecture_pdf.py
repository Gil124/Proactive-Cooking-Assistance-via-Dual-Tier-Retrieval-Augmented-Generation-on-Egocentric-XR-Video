"""K2 architecture explainer, part by part (results/report/K2_architecture.pdf).

Part 1 of the method document the author asked for on 2026-11-26: what K2 is, each of its parts with a real example
from the dev logs, the whole architecture, and what sits around it (reader, judge, Fusion). Facts come from
Notes/19-k2-design.md, config/k2_observe.yaml, config/k2_memory.yaml and EXPERIMENTS.md (E-numbers cited).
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


def fig_pipeline():
    d = Drawing(W, 250)
    y = 200
    box(d, 0, y, 85, 40, "Head camera", colors.white, ["Ray-Ban Meta (study)", "GoPro in the dataset"])
    box(d, 105, y, 85, 40, "1 frame / s", colors.white, ["decoded as it arrives"])
    box(d, 210, y, 100, 40, "When to look", K2C, ["live: latest frame / 4 s", "offline: gate + 4 s cap"])
    box(d, 330, y, 150, 40, "Observer (Qwen3.5 4B)", K2C, ["one look ≈ 3.5 s on the Mac", "writes Food / Action / Thing"])
    arrow(d, 85, y + 20, 105, y + 20)
    arrow(d, 190, y + 20, 210, y + 20)
    arrow(d, 310, y + 20, 330, y + 20)
    y2 = 115
    box(d, 330, y2, 150, 44, "Item registry (code)", K2C, ["≤ 8 things, names only", "same thing? = number / new"])
    box(d, 150, y2 - 6, 150, 54, "Merge rule (code)", K2C, ["notes → entries", "new entry if the wording changes", "entries < 3 s merged"])
    arrow(d, 405, y, 405, y2 + 44)
    d.add(String(400, (y + y2 + 44) / 2, "note + time from the clock", fontName="Body", fontSize=6.6, fillColor=MUTED, textAnchor="end"))
    arrow(d, 330, y2 + 22, 300, y2 + 22)
    y3 = 20
    box(d, 120, y3, 210, 58, "K2 memory (the log)", K2C,
        ["FOOD track · ACTION track · ITEMS track", "transitions: before → after, during", "every line has K2's own time range"], )
    arrow(d, 225, y2 - 6, 225, y3 + 58)
    box(d, 380, y3 + 8, 100, 42, "Fusion / questions", FUC, ["reads the log", "(not part of K2)"])
    arrow(d, 330, y3 + 29, 380, y3 + 29)
    box(d, 0, y3 + 8, 95, 42, "Light model", colors.HexColor("#eef2f7"), ["optional, offline only", "dates cuts (EUPE)"], bold=False)
    arrow(d, 95, y3 + 29, 120, y3 + 29, dash=True)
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
    box(d, 105, 15, 170, 40, "L1: the log scored directly", TESTC, ["script vs the author's onsets (no reader)"])
    arrow(d, 145, 95, 165, 55)
    box(d, 300, 15, 180, 40, "Author's labels", K1C, ["the reference: check K2, the reader", "and the judge itself (κ)"])
    arrow(d, 450, 55, 450, 72, dash=True)
    return d


def build(out="results/report/K2_architecture.pdf"):
    S = []
    S += [para("K2 — the real-time kitchen memory, part by part", ParagraphStyle("t", parent=H1, fontSize=20, leading=24)),
          para("Method explainer, part 1 (K2). Draft of 2026-11-26. Every number cites the experiment it comes from "
               "(E-numbers in <font face='Courier'>k2/EXPERIMENTS.md</font>); the design spec is <font face='Courier'>Notes/19-k2-design.md</font>.", SMALL),
          Spacer(1, 6)]

    S += [para("0. Where K2 sits", H1),
          para("The assistant has three modules. <b>K1</b> turns a written recipe into structured knowledge (steps, ingredients, "
               "a task graph of what must come before what). <b>K2</b> watches the cook through a head camera and keeps a "
               "time-stamped memory of what is visibly happening. <b>Fusion</b> compares the two: it is the part that can say "
               "\"you skipped the salt\" or \"next, flip the egg\"."),
          fig_modules(), Spacer(1, 4),
          para("<b>The rule that defines K2</b> (decided 2026-11-25): K2 uses <b>no recipe</b> — no step list, no task graph, and "
               "no component trained on recipe-step labels. It records what anyone could see: actions as a verb and an object, the "
               "food in the hands, the things being used and their states, and when each changed. Anything that uses the recipe "
               "belongs to Fusion. This keeps K2 reusable for any recipe and lets Fusion's gain from recipe knowledge be measured "
               "on its own."),
          para("<b>The goal</b> (2026-11-12): the best small, local model and design for real-time awareness in a kitchen: what the "
               "person is doing, with what, what just changed, and what happened when. Not step recognition and not egg doneness "
               "(both Fusion's, with K1)."),
          para("<b>Main finding behind the design:</b> what limits K2 is what its memory stores and how its notes become memory — "
               "not which model looks or when it looks (E13, E14, E18 ≈ 0; the memory rule E24 up to +10 points; bigger models no "
               "better). So most of K2's parts are about the memory.")]

    S += [para("1. Input: the head camera", H1),
          para("The study headset is a Ray-Ban Meta; development uses CaptainCook4D's head-mounted GoPro videos (downscaled). "
               "K2 decodes <b>one frame per second</b> as the video arrives, the way a camera stream would (it never reads ahead). "
               "Audio is out of scope (author, 2026-10-25)."),
          table([["Setting", "Value", "Why"],
                 ["Frame rate into K2", "1 frame / s", "enough for kitchen actions; the observer can use at most one frame per ~4 s anyway"],
                 ["Resolution", "as stored (360p in development)", "the observer resizes internally"],
                 ["Audio", "not used", "scope decision (no extra burden on the study)"]], [0.22, 0.28, 0.5])]

    S += [para("2. When to look", H1),
          para("Looking costs time: one look by the observer takes about 3.5 s on the Mac (E179). So K2 cannot look at every "
               "frame; it must choose. Two schedules exist:"),
          table([["Schedule", "How it works", "Used in", "Evidence"],
                 ["<b>Clock</b> (live reference)", "the latest frame every 4 s; a slot missed while the observer is busy is skipped",
                  "live K2 (E179)", "keeps up in real time: every note written within 3.8 s (p95) on all 14 dev videos"],
                 ["<b>Gate</b> + cap (offline K2 v3)", "a cheap image model scores how new each frame is (DINOv2-small novelty), or "
                  "notices that the view has settled after a head movement; a 3 s heartbeat; at most one look per 4 s",
                  "offline K2 v3", "drops 87 % of frames (E03); against the author's onsets it is not shown to pick "
                  "better moments than chance (90 vs 79 %, E174), so it is kept only to save calls"]], [0.17, 0.38, 0.15, 0.30]),
          Spacer(1, 4),
          para("<b>Status.</b> Decided for development: 0.25 looks per second (E27: five times more looks add only ≈ 2 points). "
               "For the live system the plain clock is the reference, because the gate needs an image model running beside the "
               "observer, and on one Mac GPU that is what made the live system fall behind (E178).")]

    S += [para("3. The observer: the one model that looks", H1),
          para("The observer is a small vision-language model, <b>Qwen3.5 4B, 4-bit, running locally</b> (MLX on the Mac). It is the "
               "only part of K2 that sees pixels. At each look it gets the current frame and a short list of things seen earlier, "
               "and must answer in exactly three lines:"),
          table([["Line", "What it asks", "Limit"],
                 ["<b>Food</b>", "the food the hands work with, else the food in the pan or bowl, and how it looks (colour, texture, how cut or cooked)", "≤ 12 words"],
                 ["<b>Action</b>", "what the hands are doing: one verb from a fixed list of 13 — cutting, peeling, cracking, stirring, whisking, "
                  "pouring, adding, taking, putting, opening, washing, holding, other — then the object", "≤ 8 words"],
                 ["<b>Thing</b>", "the main food or container in use, how it looks or where it is, and whether it is one already in the list (its number) or new", "≤ 6 words"]],
                [0.12, 0.73, 0.15]),
          Spacer(1, 4),
          para("A real look, from dev video 22_30 at 2:07 in the live run (E179); the note was written 3.7 s after its frame:"),
          code("Food:   yellow butter, soft and in a small bowl.\n"
               "Action: adding, butter, to the pan.\n"
               "Thing:  bowl: small, light blue, with butter = 5"),
          para("<b>The observer never writes times.</b> The clock stamps every note with the frame's time (design rule D7), so a "
               "model cannot invent a timestamp."),
          para("<b>Why this model.</b> Qwen3.5 4B is in the top group with 8B models and a commercial model on K2's questions (E06, E08); "
               "six lighter models were screened and none was as good (E23: 1B–4B alternatives 29–42 % vs 44 %); bigger was not better."),
          para("<b>Why these three lines.</b> Asking for the food in the hands (not a list of all items) raised food correctness "
               "from 57 to 77 % (E38, adopted as <i>food_any</i>); the fixed verb list cut false actions when no recipe work happens "
               "(35 → 22 %, E37a); giving the model a list of expected items made it worse (E08, E33). The author found 93 % of notes "
               "true or partly true (E20).")]

    S += [para("4. The item registry: keeping track of things", H1),
          para("To answer \"where is the whisked egg now?\" K2 must know that the bowl at 2:07 is the same bowl as at 1:40. This is "
               "<b>anchoring</b>, and it is done by code, not by the model:"),
          *bullets(["The registry holds at most 8 things. The observer sees only their <b>names</b> and when each was last seen "
                    "(\"[5] bowl (seen 4 s ago)\") — never their states, because the 4B copied listed states instead of looking (E21: "
                    "20 % frozen states with states shown, 3 % with names only).",
                    "The observer answers \"= 5\" (same thing) or \"= new\". Code then <b>vetoes</b> a link whose name, colour or material "
                    "disagrees, and links storage things (fridge drawer, cupboard) only with a shared colour or material or within 10 s (E21c).",
                    "Things fade (weight × 0.75 per look) and retire after 3 minutes unseen, but can come back (duplicates 97 → 18, E21c)."]),
          para("The same look at 2:07 shows both a success and a known weakness: \"bowl-1 (small, light blue, with butter)\" is "
               "re-found at 2:07 and 2:11, but at 2:15 the same butter bowl, described without its colour, became a second "
               "\"bowl-2\"; at 2:19 it is bowl-1 again:"),
          code("2:03–2:07  cutting-board-1 (cutting board): with tomato slices, on the counter\n"
               "2:07–2:15  bowl-1 (bowl): small, light blue, with butter\n"
               "2:15–2:19  bowl-2 (bowl): small with butter, on the counter      <- same bowl, split\n"
               "2:19–2:23  bowl-1 (bowl): small, light blue, with butter"),
          para("<b>Status.</b> Provisional, adopted (variant <i>anchor_names2</i>): identity right on 90 % of answered questions (E30b); "
               "the author's audit found 88 % of later sightings the same physical thing. Look-alike containers that are carried "
               "around remain the main error.")]

    S += [para("5. From notes to memory entries: the merge rule", H1),
          para("The observer writes a note every ~4 s, but \"adding butter\" written twice is one event, not two. The merge rule, "
               "also code, turns the stream of notes into <b>entries</b> with a start and an end:"),
          *bullets(["<b>A new entry starts when the wording moves away</b> from the current entry's first note: a sentence encoder "
                    "(MiniLM) compares them, and a similarity below 0.50 opens a new entry.",
                    "<b>Entries shorter than 3 s are merged</b> into the previous one, so a single odd look does not create a false event "
                    "(E24: the biggest single gain in K2, gate run 42 → 45 %, clock run 37 → 48 %; the author's blind check preferred it "
                    "on 15 of 18 clips).",
                    "<b>An entry keeps up to two later notes that say something new</b> (\"… / then: …\"), so a later, often more accurate, "
                    "look is not thrown away (E36: understanding 43 → 50 %; later claims are truer than first ones, E36b)."]),
          para("Example, the same moment (one entry built from two looks at 2:07 and 2:11):"),
          code("ACTION 2:07–2:15  adding, butter, to the pan.\n"
               "ACTION 2:15–2:19  adding.\n"
               "ACTION 2:19–2:23  cutting."),
          para("Each of the three tracks (food, action, items) is merged on its own. When the food entry changes, K2 also records a "
               "<b>transition</b>: what the food was before, what it is after, and what the hands were doing in between — the "
               "\"state, event, new state\" chain the project plan (PIC) asks for.")]

    S += [para("6. What K2 outputs: the memory record", H1),
          para("The result is a plain, time-stamped log. This is everything Fusion (or a question-answering reader) receives:"),
          code("[1:59–2:03] FOOD:   sliced red tomatoes on cutting board, fresh and raw.\n"
               "[2:03–2:23] FOOD:   yellow butter in a small bowl, smooth texture.\n"
               "[2:07–2:15] ACTION: adding, butter, to the pan.\n"
               "[2:07–2:15] ITEMS:  bowl-1 (bowl): small, light blue, with butter\n"
               "transition  2:03  sliced red tomatoes ... -> yellow butter in a small bowl ...\n"
               "            during: cutting / then: cutting, tomatoes, on the board."),
          *bullets(["Every line carries K2's own time range; items keep an id across the session.",
                    "The full log is kept for Fusion; only a recent window is the \"working memory\" (provisional).",
                    "K2 does not judge mistakes or doneness: it writes facts, and Fusion compares them with K1 (decided: E08's error "
                    "layer was at chance)."])]

    S += [para("7. The light model (optional, offline)", H1),
          para("A small image encoder (EUPE ViT-B, 86 M parameters, 28 ms per frame on a GPU) watches a steady 1 fps stream and "
               "flags moments where the picture stops being predictable from the last 2 s. It is used only to <b>date or add cuts</b> "
               "between entries, never to replace the observer's notes (E15: +0.15 over chance; vision-only cuts lost 11 points, E15b)."),
          para("<b>It is not in the live reference.</b> E179 ran with no image encoders at all, because on one Mac GPU any encoder "
               "running beside the observer slowed the loop (E178). It returns if the live system gets its own GPU (the 5090).")]

    S += [CondPageBreak(150 * mm), para("8. The whole architecture", H1),
          para("Putting the parts together. Blue boxes are K2; the yellow box is outside it."),
          fig_pipeline(), Spacer(1, 6),
          table([["Part", "What it does", "Setting", "Status", "Evidence"],
                 ["Camera input", "frames as they arrive", "1 fps", "decided", "–"],
                 ["When to look", "picks the frame to look at", "latest frame every 4 s (live); gate + cap (offline)", "decided (dev)", "E179, E03, E27, E174"],
                 ["Observer", "the only part that sees: Food / Action / Thing", "Qwen3.5 4B 4-bit, local; food_any prompt", "decided (dev)", "E06, E08, E23, E38"],
                 ["Item registry", "same physical thing over time", "≤ 8 names, veto, retire 3 min (anchor_names2)", "provisional (adopted)", "E21, E21c, E30b"],
                 ["Merge rule", "notes → entries", "similarity < 0.50 opens; < 3 s merges; ≤ 2 later claims", "decided", "E24, E36"],
                 ["Memory record", "food / action / items tracks + transitions", "times from K2's clock", "decided", "Notes/19"],
                 ["Light model", "dates cuts", "EUPE ViT-B, offline only", "decided, not in live", "E15, E178"]],
                [0.15, 0.24, 0.29, 0.14, 0.18]),
          Spacer(1, 6),
          para("<b>Live performance (the recipe-free live reference, E179–E181, 14 dev videos):</b>"),
          table([["Measure", "K2 alone, live", "K2 + recipe tracker on the same GPU (E178)", "Offline"],
                 ["Note written after its frame (p95)", "3.7–3.8 s", "135–855 s (falls behind)", "–"],
                 ["Step's action logged within 5 s of the author's onset (of 33)", "12 (repeat: 14)", "15", "17"],
                 ["… and written by 10 s after the onset", "12", "0", "–"],
                 ["Understanding score (reader on the log)", "43.7 %", "44.2 %", "45.0 %"]], [0.40, 0.17, 0.27, 0.16]),
          para("A repeated live run moves by 2–3 of 33 onsets (8 onsets flip between two identical runs, E181), so the three "
               "columns are not distinguishable on content; they differ clearly on time.", SMALL)]

    S += [para("9. What is not K2: the reader, the judge and Fusion", H1),
          para("Three other models appear in the results. None of them is part of K2:"),
          table([["", "What it does", "Part of the assistant?"],
                 ["<b>Reader</b> (Qwen3.5 9B)", "answers a question (\"when did whisking start?\") from K2's log as text; never sees the video",
                  "a testing instrument; in the assistant the same kind of reading sits inside Fusion"],
                 ["<b>Judge</b> (9B; Gemma 4 E4B as a check)", "<b>grades an answer when a script cannot</b> — free text such as \"what is happening now?\" "
                  "(2 right, 1 partly, 0 wrong). Times, yes / no and order are graded by a script instead",
                  "no: only a measuring tool, used when testing"],
                 ["<b>Fusion</b>", "uses K1's recipe knowledge on K2's log: steps, skipped steps, order, errors, alerts", "yes: the next module"]],
                [0.2, 0.5, 0.3]),
          Spacer(1, 6),
          para("<b>The judge in more detail.</b> Its function is to turn a free-text answer into a score so two variants of K2 can be "
               "compared. Because it can be wrong, it is itself checked against the author's labels: the <i>now</i> judge agrees with "
               "the author 79 % of the time (κ 0.59, E176) and is kept; the judge of whether K2's notes are true reaches only κ 0.22–0.29 "
               "(E177), so it is used for rough ranking only. Both are more lenient than the author, so judged scores are corrected "
               "with the author's labels (prediction-powered inference) and a conclusion must hold under a second judge from another "
               "model family. Wherever possible the protocol avoids the judge altogether and scores by script."),
          fig_testing(),
          para("How the pieces are scored. L1 scores K2's log directly against the onsets the author marked (no reader, no judge). "
               "The reader and the judge only enter when a question is asked; the author's labels sit at the bottom of the chain and "
               "check everything above them. A second annotator (planned) will show how far two people agree, which is the ceiling "
               "for any judge.", SMALL)]

    S += [para("10. Open problems in K2", H1),
          *bullets(["<b>Choosing the entry that starts a step.</b> The log has the step's action within 5 s of about half of the "
                    "author's onsets, but among several similar entries (\"cutting\", \"cutting\", …); neither the reader (9 / 26) nor a "
                    "word-matching rule (6 / 26) reliably picks the first right one (E174, E175).",
                    "<b>Look-alike containers.</b> The registry splits or merges carried bowls and jars (section 4).",
                    "<b>Run-to-run noise in live runs.</b> Which frame the observer gets depends on timing, so live results must be "
                    "averaged over at least two runs (E181).",
                    "<b>Data.</b> CaptainCook4D's step starts include the preparation (median 9 s early on the author's 26 checked "
                    "onsets); a dataset with precisely timed actions (HD-EPIC proposed) is needed for a firm K2 evaluation."]),
          Spacer(1, 6)]

    D = json.load(open("data/author/k2_architecture_input.json"))["decisions"]
    S += [para("11. Decisions and the author's view", H1),
          para("This section records the author's opinion on each open decision as the document is built "
               "(source: <font face='Courier'>data/author/k2_architecture_input.json</font>; also logged in "
               "<font face='Courier'>k2/AUTHOR_REVIEW.md</font>). \"–\" = not given yet."),
          table([["", "Part", "Decision", "Options", "Recommendation", "Author's view"]] +
                [[d["id"], d["part"], d["question"], d["options"], d["recommendation"],
                  (f"{d['author']} ({d['date']})" if d["author"] else "–")] for d in D],
                [0.05, 0.11, 0.27, 0.18, 0.19, 0.20]),
          Spacer(1, 6),
          para("Next parts of this document: K1, Fusion, and the evaluation protocol.", SMALL)]

    flat = []
    for x in S:
        flat += x if isinstance(x, list) else [x]
    S = flat

    def deco(c, doc):
        c.saveState()
        c.setFont("Body", 7.5)
        c.setFillColor(MUTED)
        c.drawString(18 * mm, 10 * mm, "K2 architecture — draft 2026-11-26")
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(doc.page))
        c.restoreState()
    SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                      title="K2 architecture", author="Thesis").build(S, onFirstPage=deco, onLaterPages=deco)
    print("wrote", out)


if __name__ == "__main__":
    build()
