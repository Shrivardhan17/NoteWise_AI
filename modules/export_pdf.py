import io
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

DARK_BG   = colors.HexColor("#0a0a0f")
SURFACE   = colors.HexColor("#16161f")
ACCENT    = colors.HexColor("#7c6dfa")
ACCENT3   = colors.HexColor("#6dfac8")
TEXT      = colors.HexColor("#e8e8f0")
MUTED     = colors.HexColor("#8888b0")
WHITE     = colors.white

def _make_styles():
    base = getSampleStyleSheet()
    styles = {}
    styles["title"] = ParagraphStyle(
        "nw_title", parent=base["Title"],
        fontSize=22, textColor=ACCENT, fontName="Helvetica-Bold",
        spaceAfter=6, leading=28
    )
    styles["subtitle"] = ParagraphStyle(
        "nw_subtitle", parent=base["Normal"],
        fontSize=10, textColor=MUTED, fontName="Helvetica",
        spaceAfter=12
    )
    styles["heading"] = ParagraphStyle(
        "nw_heading", parent=base["Heading2"],
        fontSize=13, textColor=ACCENT3, fontName="Helvetica-Bold",
        spaceBefore=14, spaceAfter=4
    )
    styles["body"] = ParagraphStyle(
        "nw_body", parent=base["BodyText"],
        fontSize=11, textColor=TEXT, fontName="Helvetica",
        leading=18, spaceAfter=6
    )
    styles["bullet"] = ParagraphStyle(
        "nw_bullet", parent=base["BodyText"],
        fontSize=11, textColor=TEXT, fontName="Helvetica",
        leading=16, spaceAfter=4, leftIndent=16,
        bulletText="▸", bulletIndent=0
    )
    styles["flash_q"] = ParagraphStyle(
        "nw_flash_q", parent=base["Normal"],
        fontSize=10, textColor=TEXT, fontName="Helvetica-Bold",
        leading=14
    )
    styles["flash_a"] = ParagraphStyle(
        "nw_flash_a", parent=base["Normal"],
        fontSize=10, textColor=ACCENT3, fontName="Helvetica",
        leading=14
    )
    return styles


def create_summary_pdf(summary, title="NoteWise AI — Summary"):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=0.8*inch, rightMargin=0.8*inch,
                            topMargin=0.8*inch, bottomMargin=0.8*inch)
    styles = _make_styles()
    story = []

    story.append(Paragraph("📚 NoteWise AI", styles["title"]))
    story.append(Paragraph("Powered by Groq Cloud · llama-3.3-70b-versatile", styles["subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=14))

    story.append(Paragraph(title, styles["heading"]))
    story.append(Spacer(1, 6))

    for line in summary.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 4))
        elif line.startswith("## ") or line.startswith("# "):
            story.append(Paragraph(line.lstrip("#").strip(), styles["heading"]))
        elif line.startswith("- ") or line.startswith("• ") or line.startswith("* "):
            story.append(Paragraph(line.lstrip("-•* "), styles["bullet"]))
        else:
            story.append(Paragraph(line, styles["body"]))

    doc.build(story)
    buf.seek(0)
    return buf


def create_flashcards_pdf(flashcards):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=0.6*inch, rightMargin=0.6*inch,
                            topMargin=0.7*inch, bottomMargin=0.7*inch)
    styles = _make_styles()
    story = []

    story.append(Paragraph("📚 NoteWise AI — Flashcards", styles["title"]))
    story.append(Paragraph("Powered by Groq Cloud · llama-3.3-70b-versatile", styles["subtitle"]))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=14))

    usable_width = A4[0] - 1.2*inch
    col_w = usable_width / 2 - 4

    rows = []
    for i in range(0, len(flashcards), 2):
        row = []
        for card in flashcards[i:i+2]:
            front = Paragraph(f"<b>Q:</b> {card.get('front','')}", styles["flash_q"])
            back  = Paragraph(f"<b>A:</b> {card.get('back','')}", styles["flash_a"])
            cell  = [front, Spacer(1,4), back]
            row.append(cell)
        if len(row) == 1:
            row.append("")
        rows.append(row)

    if rows:
        tbl = Table(rows, colWidths=[col_w, col_w], hAlign="LEFT")
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), SURFACE),
            ("BOX",           (0,0), (-1,-1), 0.5, ACCENT),
            ("INNERGRID",     (0,0), (-1,-1), 0.3, colors.HexColor("#2a2a3a")),
            ("TOPPADDING",    (0,0), (-1,-1), 10),
            ("BOTTOMPADDING", (0,0), (-1,-1), 10),
            ("LEFTPADDING",   (0,0), (-1,-1), 10),
            ("RIGHTPADDING",  (0,0), (-1,-1), 10),
            ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ]))
        story.append(tbl)

    doc.build(story)
    buf.seek(0)
    return buf
