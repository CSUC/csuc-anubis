#!/usr/bin/env python3
"""Generate dspace-6-7-anubis-routes-handout.pdf from dspace-6-7-anubis-routes-handout.md (ReportLab)."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
MD_PATH = ROOT / "dspace-6-7-anubis-routes-handout.md"
OUT_PATH = ROOT / "dspace-6-7-anubis-routes-handout.pdf"


def md_inline_to_xml(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2" color="blue">\1</a>', text)
    return text


def build_flowables():
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle(
        name="H1",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        spaceBefore=6,
    )
    h2 = ParagraphStyle(
        name="H2",
        parent=styles["Heading2"],
        fontSize=13,
        spaceAfter=8,
        spaceBefore=14,
    )
    body = ParagraphStyle(
        name="Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=8,
    )
    small = ParagraphStyle(
        name="Small",
        parent=body,
        fontSize=9,
        leading=12,
    )

    raw = MD_PATH.read_text(encoding="utf-8")
    lines = raw.splitlines()
    flowables: list = []

    i = 0
    while i < len(lines):
        line = lines[i]

        if line.startswith("# ") and not line.startswith("##"):
            flowables.append(Paragraph(md_inline_to_xml(line[2:].strip()), h1))
            i += 1
            continue

        if line.startswith("## "):
            flowables.append(Paragraph(md_inline_to_xml(line[3:].strip()), h2))
            i += 1
            continue

        if line.startswith("```"):
            lang = line[3:].strip()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            code = "\n".join(buf)
            flowables.append(
                Preformatted(
                    code,
                    ParagraphStyle(
                        name="Code",
                        parent=styles["Code"],
                        fontName="Courier",
                        fontSize=8,
                        leading=10,
                        leftIndent=8,
                        rightIndent=8,
                        backColor=colors.HexColor("#f5f5f5"),
                    ),
                )
            )
            flowables.append(Spacer(1, 6))
            continue

        if line.strip().startswith("![") and "](" in line:
            m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line.strip())
            if m:
                rel = m.group(2)
                img_path = (ROOT / rel.lstrip("./")).resolve()
                if img_path.is_file():
                    try:
                        img = Image(str(img_path), width=16 * cm, height=10 * cm, kind="proportional")
                        flowables.append(img)
                        flowables.append(Spacer(1, 8))
                    except Exception:
                        flowables.append(
                            Paragraph(f"<i>(Image missing: {rel})</i>", small)
                        )
                else:
                    flowables.append(Paragraph(f"<i>(Image missing: {rel})</i>", small))
                i += 1
                continue

        if line.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1]:
            sep = lines[i + 1]
            if re.match(r"^\|\s*:?-{3,}", sep.strip()):
                rows = []
                hdr = [c.strip() for c in line.strip("|").split("|")]
                rows.append(hdr)
                i += 2
                while i < len(lines) and lines[i].startswith("|"):
                    row = [c.strip() for c in lines[i].strip("|").split("|")]
                    if len(row) == len(hdr):
                        rows.append(row)
                    i += 1
                data = [[Paragraph(md_inline_to_xml(c), small) for c in r] for r in rows]
                t = Table(data, colWidths=[5.5 * cm, 7 * cm, 3 * cm])
                t.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("LEFTPADDING", (0, 0), (-1, -1), 4),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                            ("TOPPADDING", (0, 0), (-1, -1), 4),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                        ]
                    )
                )
                flowables.append(t)
                flowables.append(Spacer(1, 10))
                continue

        if not line.strip():
            i += 1
            continue

        if line.strip().startswith("- "):
            bullets = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                bullets.append(lines[i].strip()[2:])
                i += 1
            for b in bullets:
                flowables.append(
                    Paragraph("&#8226; " + md_inline_to_xml(b), body)
                )
            flowables.append(Spacer(1, 4))
            continue

        para_lines = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "```", "- ")):
            if lines[i].strip().startswith("!["):
                break
            para_lines.append(lines[i])
            i += 1
        para = " ".join(p.strip() for p in para_lines)
        if para:
            flowables.append(Paragraph(md_inline_to_xml(para), body))

    return flowables


def main() -> None:
    doc = SimpleDocTemplate(
        str(OUT_PATH),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    doc.build(build_flowables())
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
