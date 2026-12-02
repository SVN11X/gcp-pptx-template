#!/usr/bin/env python3
"""Export a deck to PDF with Microsoft PowerPoint (Windows) and print the text a PDF reader finds on some slides.

A reviewer who reads a PDF export can report text the deck does not have, such as a lowercase name or a
missing dot. This answers in one call what the PDF really says.

Usage:
    python scripts/pdf_text.py decks/03-functions.pptx --slides 46,55 --grep "source|Registry"

The PDF goes to the temporary folder and is reused while the deck does not change. PowerPoint runs through
PowerShell COM, read-only, like preview_deck.py.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pypdf import PdfReader

PS_PDF = r"""
param([string]$Src, [string]$Out)
$ErrorActionPreference = "Stop"
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($Src, $true, $false, $false)
try { $pres.SaveAs($Out, 32) }
finally {
    $pres.Close()
    if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
"""


def export_pdf(pptx: Path) -> Path:
    pdf = Path(tempfile.gettempdir()) / f"{pptx.stem}-pdf-text.pdf"
    if pdf.exists() and pdf.stat().st_mtime >= pptx.stat().st_mtime:
        return pdf
    script = Path(tempfile.mkdtemp()) / "pdf.ps1"
    script.write_text(PS_PDF, encoding="utf-8")
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Src", str(pptx.resolve()), "-Out", str(pdf)]
    for _ in range(4):
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            return pdf
        if "0x80010001" not in proc.stderr and "rejected" not in proc.stderr.lower():
            raise RuntimeError(proc.stderr.strip())
        time.sleep(5)
    raise RuntimeError("PowerPoint siguió ocupado tras 4 intentos")


def main() -> int:
    parser = argparse.ArgumentParser(description="Imprime el texto que un lector de PDF ve en algunas láminas.")
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--slides", required=True, help="Números de lámina separados por comas, por ejemplo 46,55.")
    parser.add_argument("--grep", default="", help="Solo las líneas que cumplen esta expresión regular.")
    args = parser.parse_args()
    reader = PdfReader(str(export_pdf(args.pptx)))
    pattern = re.compile(args.grep) if args.grep else None
    for n in (int(x) for x in args.slides.split(",") if x.strip()):
        if not 1 <= n <= len(reader.pages):
            print(f"lámina {n}: no existe, el PDF tiene {len(reader.pages)}", file=sys.stderr)
            return 1
        for line in reader.pages[n - 1].extract_text().splitlines():
            if pattern is None or pattern.search(line):
                print(f"{n}: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
