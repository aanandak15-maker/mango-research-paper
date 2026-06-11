#!/usr/bin/env python3
"""Render the Tree Passport manuscript Markdown into a simple DOCX."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "paper" / "tree_passport_manuscript.md"
OUTPUT = ROOT / "paper" / "tree_passport_manuscript.docx"


def add_paragraph_with_inline_code(document: Document, text: str, style: str | None = None) -> None:
    paragraph = document.add_paragraph(style=style)
    parts = text.split("`")
    for index, part in enumerate(parts):
        run = paragraph.add_run(part)
        if index % 2 == 1:
            run.font.name = "Courier New"


def render() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = document.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(11)
    for name in ["Heading 1", "Heading 2", "Heading 3"]:
        styles[name].font.name = "Times New Roman"

    in_code = False
    code_lines: list[str] = []

    for raw_line in INPUT.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()

        if line.startswith("```"):
            if in_code:
                paragraph = document.add_paragraph()
                run = paragraph.add_run("\n".join(code_lines))
                run.font.name = "Courier New"
                run.font.size = Pt(9)
                code_lines = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if not line:
            continue

        if line.startswith("# "):
            document.add_heading(line[2:], level=0)
        elif line.startswith("## "):
            document.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=2)
        elif line.startswith("- "):
            add_paragraph_with_inline_code(document, line[2:], style="List Bullet")
        elif line.startswith("> "):
            add_paragraph_with_inline_code(document, line[2:], style="Intense Quote")
        else:
            add_paragraph_with_inline_code(document, line)

    document.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    render()
