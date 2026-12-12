"""Build the downloadable Launch Review Checklist PDF from content/course.json.

Run from the repository root:  python -m generator.make_checklist
Writes docs/Launch_Review_Checklist.pdf, which the app serves on the Reflect and My results pages."""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Launch_Review_Checklist.pdf"

NAVY = colors.HexColor("#0B2E4F")
BLUE = colors.HexColor("#0072B2")
TINT = colors.HexColor("#EAF2F8")
RULE = colors.HexColor("#C9D6E2")
INK = colors.HexColor("#1F2933")
MUTED = colors.HexColor("#5B6770")


def _fonts() -> tuple[str, str]:
    """DejaVu Sans if present (it has the checkbox glyph); Helvetica otherwise."""
    for reg, bold in [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                       "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]:
        if Path(reg).exists() and Path(bold).exists():
            pdfmetrics.registerFont(TTFont("Body", reg))
            pdfmetrics.registerFont(TTFont("Body-Bold", bold))
            return "Body", "Body-Bold"
    return "Helvetica", "Helvetica-Bold"


def build(cfg: dict, out: Path = OUT) -> Path:
    body, bold = _fonts()
    box = "☐" if body == "Body" else "[ ]"
    st = {
        "title": ParagraphStyle("t", fontName=bold, fontSize=22, leading=26, textColor=NAVY),
        "sub": ParagraphStyle("s", fontName=body, fontSize=10.5, leading=14, textColor=MUTED, spaceAfter=4),
        "intro": ParagraphStyle("i", fontName=body, fontSize=9.5, leading=13, textColor=INK),
        "h": ParagraphStyle("h", fontName=bold, fontSize=11.5, leading=14, textColor=colors.white),
        "item": ParagraphStyle("it", fontName=body, fontSize=9.2, leading=12.2, textColor=INK, alignment=TA_LEFT),
        "box": ParagraphStyle("b", fontName=body, fontSize=11, leading=12.2, textColor=BLUE),
        "cell": ParagraphStyle("c", fontName=body, fontSize=8.6, leading=11, textColor=INK),
        "cellb": ParagraphStyle("cb", fontName=bold, fontSize=8.6, leading=11, textColor=INK),
        "th": ParagraphStyle("th", fontName=bold, fontSize=8.6, leading=11, textColor=colors.white),
    }
    width = letter[0] - 1.3 * inch

    def header(text):
        t = Table([[Paragraph(text, st["h"])]], colWidths=[width])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        return t

    def checklist(items):
        rows = [[Paragraph(box, st["box"]), Paragraph(i, st["item"])] for i in items]
        t = Table(rows, colWidths=[0.28 * inch, width - 0.28 * inch])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                               ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                               ("LINEBELOW", (0, 0), (-1, -2), 0.4, RULE)]))
        return t

    def grid(head, rows, widths, first_bold=True, tall=False):
        data = [[Paragraph(h, st["th"]) for h in head]]
        for r in rows:
            data.append([Paragraph(v, st["cellb"] if (first_bold and j == 0) else st["cell"]) for j, v in enumerate(r)])
        t = Table(data, colWidths=widths, repeatRows=1, rowHeights=[None] + [0.36 * inch] * len(rows) if tall else None)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), BLUE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TINT]),
                               ("GRID", (0, 0), (-1, -1), 0.4, RULE),
                               ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
        return t

    story = [Paragraph(cfg["title"], st["title"]), Spacer(1, 3), Paragraph(cfg["subtitle"], st["sub"]),
             Paragraph(cfg["intro"], st["intro"]), Spacer(1, 10)]
    for sec in cfg["sections"]:
        story += [KeepTogether([header(sec["heading"]), Spacer(1, 3), checklist(sec["items"])]), Spacer(1, 9)]
    story.append(PageBreak())
    story += [header(cfg["patterns_heading"]), Spacer(1, 4),
              grid(["Pattern", "What it looks like", "Check"], cfg["patterns"],
                   [1.35 * inch, width - 3.35 * inch, 2.0 * inch]), Spacer(1, 12)]
    story += [KeepTogether([header(cfg["plan_heading"]), Spacer(1, 4),
                            grid([""] + cfg["plan_cols"], [[r] + [""] * len(cfg["plan_cols"]) for r in cfg["plan_rows"]],
                                 [1.45 * inch] + [(width - 1.45 * inch) / len(cfg["plan_cols"])] * len(cfg["plan_cols"]),
                                 tall=True)]), Spacer(1, 12)]
    story += [KeepTogether([header(cfg["decision_heading"]), Spacer(1, 4),
                            grid(["Call", "When it fits"], cfg["decisions"], [1.0 * inch, width - 1.0 * inch])])]

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont(body, 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.65 * inch, 0.45 * inch, cfg["footer"])
        canvas.drawRightString(letter[0] - 0.65 * inch, 0.45 * inch, f"Page {doc.page}")
        canvas.setStrokeColor(BLUE)
        canvas.setLineWidth(3)
        canvas.line(0, letter[1] - 4, letter[0], letter[1] - 4)
        canvas.restoreState()

    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=0.65 * inch, rightMargin=0.65 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.7 * inch, title=cfg["title"],
                            author="Metric Lab", subject=cfg["subtitle"])
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out


if __name__ == "__main__":
    course = json.loads((ROOT / "content" / "course.json").read_text())
    print(build(course["checklist"]))
