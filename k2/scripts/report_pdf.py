"""PDF of the results report, for sending (results/report/K2_results_report.pdf).

Builds a print version of results/report/index.html: light theme, A4, no navigation, the long
"Experiment details" section replaced by a pointer to EXPERIMENTS.md, links to local review pages
turned into plain text; renders it with headless Chrome, then stamps page numbers (pypdf +
reportlab). Re-run after every report update.
Usage: uv run python scripts/report_pdf.py
"""
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

REPORT = Path("results/report")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PRINT_CSS = """
@page { size: A4; margin: 14mm 14mm 16mm }
html, body { background: #fff !important }
body { font-size: 10pt; line-height: 1.45 }
main { max-width: none; padding: 0 }
h1 { font-size: 22pt; margin-top: 0 }
h2 { break-before: page; border-top: none; margin-top: 0; padding-top: 0; font-size: 15pt }
h3 { font-size: 11.5pt; break-after: avoid }
table { font-size: 8.4pt }
th, td { padding: 4px 6px }
tr, figure, .fig, .box, .kpi, .note { break-inside: avoid }
.wrap { overflow: visible !important }
img { max-width: 100%; height: auto }
figure { margin: 8px 0 12px }
figcaption { font-size: 8.6pt }
.kpis { grid-template-columns: repeat(4, minmax(0, 1fr)) !important }
.kpi .v { font-size: 15pt }
a { color: inherit; text-decoration: none }
details { display: block }
details > summary { list-style: none }
details > summary::-webkit-details-marker { display: none }
svg { max-width: 100%; height: auto }
#bottom { break-before: avoid }
"""


def build_html() -> Path:
    s = (REPORT / "index.html").read_text()
    s = s.replace("<html lang=\"en\">", "<html lang=\"en\" data-theme=\"light\">", 1)
    s = re.sub(r"<nav>.*?</nav>", "", s, count=1, flags=re.S)
    a, b = s.index('<h2 id="results">'), s.index('<h2 id="examples">')
    s = s[:a] + ('<p class="sub"><b>Experiment details</b> (every run, table and decision) are in '
                 'the online version of this report and in <code>k2/EXPERIMENTS.md</code>; this '
                 'PDF keeps the conclusions.</p>\n') + s[b:]
    s = re.sub(r'<a href="(?!https?://)[^"]*">(.*?)</a>', r"\1", s, flags=re.S)  # local links
    s = s.replace("<details>", "<details open>")
    s = re.sub(r"\s*Hover (a|over a|each) [a-z ]+for (the )?(numbers|details)\.", "", s)
    s = s.replace("</style>", PRINT_CSS + "</style>", 1)
    out = REPORT / "print.html"
    out.write_text(s)
    return out


def number_pages(pdf: Path) -> int:
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas

    writer = PdfWriter(clone_from=str(pdf))
    n = len(writer.pages)
    for i, page in enumerate(writer.pages, 1):
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=(w, h))
        c.setFont("Helvetica", 8)
        c.setFillGray(0.45)
        c.drawString(40, 22, "K2 results report · 2026-11-13")
        c.drawRightString(w - 40, 22, f"{i} / {n}")
        c.save()
        buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])
    with open(pdf, "wb") as f:
        writer.write(f)
    return n


html = build_html()
pdf = REPORT / "K2_results_report.pdf"
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                "--allow-file-access-from-files", f"--print-to-pdf={pdf.resolve()}",
                html.resolve().as_uri()], check=True, capture_output=True)
try:
    pages = number_pages(pdf)
except ImportError as e:  # numbering is optional
    print(f"page numbers skipped ({e})", file=sys.stderr)
    pages = "?"
print(f"Wrote {pdf} ({pages} pages, {pdf.stat().st_size // 1024} KB)")
