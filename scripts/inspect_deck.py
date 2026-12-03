#!/usr/bin/env python3
"""One text line per slide: master, chapter pill and color, title, footnotes, icons, photos, motion and words.

Usage:
    python scripts/inspect_deck.py templates/plantilla-gcp-2026.pptx
    python scripts/inspect_deck.py ai/ejemplo-estudio-gcp.json --slides 3-8
    python scripts/inspect_deck.py plantilla.pptx --grep "BigQuery"

With --grep REGEX it prints one line per matching shape, table cell or notes text instead of the summary.

Reading this summary is much cheaper than looking at rendered images, so use it first
and keep scripts/preview_deck.py for the final visual check.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

from pptx import Presentation

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ux_lint  # noqa: E402


def transition(slide) -> str:
    xml = slide._element.xml
    for key in ("p159:morph", "p:push", "p:fade", "p:wipe"):
        if f"<{key}" in xml:
            return key.split(":")[1]
    return "-"


def parse_range(text: str | None, total: int) -> set[int]:
    if not text:
        return set(range(1, total + 1))
    out: set[int] = set()
    for part in text.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def fill_hex(shape) -> str:
    m = re.search(r'<a:srgbClr val="([0-9A-Fa-f]{6})"', shape._element.xml)
    return m.group(1).upper() if m else "-"


def load(path: Path):
    if path.suffix.lower() == ".json":
        import gcp_layouts as gl

        prs = gl.render_deck(json.loads(path.read_text(encoding="utf-8")))
        tmp = Path(tempfile.mkdtemp()) / "inspect.pptx"
        prs.save(str(tmp))
        return Presentation(str(tmp))
    return Presentation(str(path))


def grep_slide(slide, idx: int, pattern: str) -> list[str]:
    lines: list[str] = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            text = shape.text_frame.text
            if re.search(pattern, text):
                lines.append(f"{idx:02d} | {shape.name} | {text.replace(chr(10), ' / ')}")
        if shape.has_table:
            table = shape.table
            for row in range(len(table.rows)):
                for col in range(len(table.columns)):
                    text = table.cell(row, col).text
                    if re.search(pattern, text):
                        lines.append(f"{idx:02d} | {shape.name} r{row} c{col} | {text.replace(chr(10), ' / ')}")
    if slide.has_notes_slide:
        text = slide.notes_slide.notes_text_frame.text
        if re.search(pattern, text):
            lines.append(f"{idx:02d} | notes | {text.replace(chr(10), ' / ')}")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Resumen de texto por lámina (.pptx o .json).")
    parser.add_argument("path", type=Path)
    parser.add_argument("--slides", help="Rango, por ejemplo 1-5,9")
    parser.add_argument("--grep", metavar="REGEX", help="Busca una expresión regular y lista cada coincidencia.")
    args = parser.parse_args()
    prs = load(args.path)
    wanted = parse_range(args.slides, len(prs.slides))
    if args.grep is not None:
        for idx, slide in enumerate(prs.slides, 1):
            if idx not in wanted:
                continue
            for line in grep_slide(slide, idx, args.grep):
                print(line)
        return 0
    for idx, slide in enumerate(prs.slides, 1):
        if idx not in wanted:
            continue
        info = ux_lint.SlideInfo(idx, slide)
        names = [s.name for s in slide.shapes]
        pill = next((s for s in slide.shapes if s.name == "!!Context pill section"), None)
        chapter_icons = sorted({n.split("|")[1] for n in names if n.startswith("!!Chapter icon") and "|" in n})
        icons = sorted({n.split("|")[1] for n in names if n.startswith("Icon|")})
        symbols = sum(1 for n in names if n.startswith("Symbol|"))
        photos = sum(1 for n in names if n.startswith("Photo|"))
        timing = slide._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}timing")
        anims = len(timing.findall(".//{http://schemas.openxmlformats.org/presentationml/2006/main}par")) if timing is not None else 0
        body = sum(ux_lint.words(t) for _, t in info.texts(body_only=True))
        parts = [
            f"{idx:02d} {info.layout.split('_')[0]}",
            f"pill={info.section or '-'}/{info.subtopic or '-'}#{fill_hex(pill) if pill else '-'}",
            f"title={info.title[:70]!r}",
            f"foot={info.footnote_terms() or '-'}",
            f"chapter_icon={chapter_icons or '-'}",
            f"icons={icons or '-'} symbols={symbols} photos={photos}",
            f"trans={transition(slide)} anims={anims} words={body}",
        ]
        print(" | ".join(parts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
