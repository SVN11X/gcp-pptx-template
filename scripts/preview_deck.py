#!/usr/bin/env python3
"""Render slides to PNG with Microsoft PowerPoint (Windows) and tile them into contact sheets.

Usage:
    python scripts/preview_deck.py templates/plantilla-gcp-2026.pptx --out dist/preview
    python scripts/preview_deck.py ai/ejemplo-estudio-gcp.json --slides 3,4,5 --cols 3 --tile 620

It drives PowerPoint through PowerShell COM (read-only, no macros), retries when PowerPoint
is busy and never closes other PowerPoint windows. Install the fonts of assets/fonts/ first
so the render matches. Sheets are written as <out>/sheet-1.png, sheet-2.png ...
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

PS_EXPORT = r"""
param([string]$Src, [string]$OutDir, [int]$Width, [string]$Slides)
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($Src, $true, $false, $false)
try {
    $height = [int]($Width * $pres.PageSetup.SlideHeight / $pres.PageSetup.SlideWidth)
    $wanted = @()
    if ($Slides -ne "") { $wanted = $Slides.Split(",") | ForEach-Object { [int]$_ } }
    foreach ($s in $pres.Slides) {
        if ($wanted.Count -gt 0 -and -not ($wanted -contains $s.SlideIndex)) { continue }
        $s.Export(("{0}\slide-{1:D2}.png" -f $OutDir, $s.SlideIndex), "PNG", $Width, $height)
    }
}
finally {
    $pres.Close()
    if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
"""


def export(pptx: Path, out_dir: Path, width: int, slides: str) -> None:
    script = Path(tempfile.mkdtemp()) / "export.ps1"
    script.write_text(PS_EXPORT, encoding="utf-8")
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Src", str(pptx.resolve()), "-OutDir", str(out_dir.resolve()), "-Width", str(width), "-Slides", slides]
    for attempt in range(4):
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            return
        if "0x80010001" not in proc.stderr and "rejected" not in proc.stderr.lower():
            raise RuntimeError(proc.stderr.strip())
        time.sleep(5)
    raise RuntimeError("PowerPoint siguió ocupado tras 4 intentos")


def tile(src: Path, out: Path, cols: int, tile_w: int, per: int) -> list[Path]:
    files = sorted(src.glob("slide-*.png"))
    sheets = []
    for start in range(0, len(files), per):
        chunk = files[start : start + per]
        ims = [Image.open(f).convert("RGB") for f in chunk]
        tile_h = int(tile_w * ims[0].height / ims[0].width)
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (tile_w + 8) + 8, rows * (tile_h + 26) + 8), (120, 120, 120))
        draw = ImageDraw.Draw(sheet)
        for i, (f, im) in enumerate(zip(chunk, ims)):
            x = 8 + (i % cols) * (tile_w + 8)
            y = 8 + (i // cols) * (tile_h + 26)
            sheet.paste(im.resize((tile_w, tile_h), Image.LANCZOS), (x, y + 20))
            draw.text((x, y + 3), f.stem, fill=(255, 255, 255))
        path = out / f"sheet-{start // per + 1}.png"
        sheet.save(path)
        sheets.append(path)
    return sheets


def main() -> int:
    parser = argparse.ArgumentParser(description="Vista previa en PNG con PowerPoint y hojas de contacto.")
    parser.add_argument("path", type=Path, help=".pptx o .json")
    parser.add_argument("--out", type=Path, default=Path("dist/preview"))
    parser.add_argument("--slides", default="", help="Lista separada por comas, por ejemplo 1,3,5")
    parser.add_argument("--width", type=int, default=900, help="Ancho de exportación por lámina")
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--tile", type=int, default=460, help="Ancho de cada lámina en la hoja")
    parser.add_argument("--per-sheet", type=int, default=16)
    args = parser.parse_args()
    if sys.platform != "win32":
        print("preview_deck.py necesita Windows con Microsoft PowerPoint.", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    pptx = args.path
    if pptx.suffix.lower() == ".json":
        import gcp_layouts as gl

        pptx = args.out / f"{args.path.stem}.pptx"
        gl.render_deck(json.loads(args.path.read_text(encoding="utf-8"))).save(str(pptx))
    png_dir = args.out / "png"
    for old in png_dir.glob("slide-*.png") if png_dir.exists() else []:
        old.unlink()
    export(pptx, png_dir, args.width, args.slides)
    for sheet in tile(png_dir, args.out, args.cols, args.tile, args.per_sheet):
        print(sheet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
