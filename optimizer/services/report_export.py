"""
Export report text to PDF and Word (.docx).
"""
import io
import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


def _markdown_to_plain(text: str) -> str:
    """Strip markdown for reportlab (no markdown lib required)."""
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return text


def export_pdf(report_text: str) -> Optional[bytes]:
    """Generate PDF bytes from report text. Returns None if reportlab not installed."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    except ImportError:
        logger.warning("reportlab not installed; PDF export disabled")
        return None

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=inch, leftMargin=inch, topMargin=inch, bottomMargin=inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(name="ReportTitle", parent=styles["Heading1"], fontSize=16, spaceAfter=12)
    heading_style = ParagraphStyle(name="ReportHeading", parent=styles["Heading2"], fontSize=12, spaceAfter=6)
    body_style = styles["Normal"]

    parts = []
    lines = _markdown_to_plain(report_text).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            parts.append(Spacer(1, 12))
            i += 1
            continue
        if re.match(r"^[A-Z][a-z].*:$", stripped) and len(stripped) < 80:
            parts.append(Paragraph(stripped.replace("&", "&amp;"), heading_style))
        else:
            parts.append(Paragraph(stripped.replace("&", "&amp;"), body_style))
        i += 1

    doc.build(parts)
    return buf.getvalue()


def export_docx(report_text: str) -> Optional[bytes]:
    """Generate Word document bytes. Returns None if python-docx not installed."""
    try:
        from docx import Document
        from docx.shared import Pt, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        logger.warning("python-docx not installed; Word export disabled")
        return None

    doc = Document()
    doc.add_heading("SQL Server License Optimization Report", 0)

    lines = report_text.splitlines()
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=1)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=2)
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=0)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            p = doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(stripped)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.getvalue()
