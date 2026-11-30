#!/usr/bin/env python3
"""Capture what the audience sees in slideshow mode: each slide before the first click and after every click.

Usage:
    python scripts/snap_slideshow.py deck.pptx --slides 8,36 --out dist/snap

preview_deck.py exports every shape at once, so it cannot show an answer that leaks before its click.
This script runs the real slideshow in a window through PowerShell COM, waits for the effects that start
on their own, captures the window, clicks, captures again, and joins the states of each slide in one strip
(<out>/slide-NNN.png). It reads the number of clicks of each slide from its timing XML.
Windows with Microsoft PowerPoint only. A window opens for a few seconds per slide.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"

PS_SNAP = r"""
param([string]$Src, [string]$OutDir, [string]$Plan, [int]$StartMs, [int]$ClickMs)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public static class Snap {
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  public static IntPtr Show() {
    IntPtr found = IntPtr.Zero;
    EnumWindows((h, p) => {
      var t = new StringBuilder(512);
      GetWindowText(h, t, 512);
      if (IsWindowVisible(h) && t.ToString().StartsWith("PowerPoint Slide Show")) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
}
"@
[Snap]::SetProcessDPIAware() | Out-Null
New-Item -ItemType Directory -Force $OutDir | Out-Null
$app = New-Object -ComObject PowerPoint.Application
$pres = $app.Presentations.Open($Src, $true, $false, $true)
$pres.Windows(1).WindowState = 2
function Save-State([string]$Path) {
  $h = [Snap]::Show()
  if ($h -eq [IntPtr]::Zero) { throw "slideshow window not found" }
  $r = New-Object Snap+RECT
  [Snap]::GetClientRect($h, [ref]$r) | Out-Null
  $bmp = New-Object System.Drawing.Bitmap $r.Right, $r.Bottom
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $hdc = $g.GetHdc()
  [Snap]::PrintWindow($h, $hdc, 3) | Out-Null
  $g.ReleaseHdc($hdc)
  $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose()
  $bmp.Dispose()
}
try {
  foreach ($item in $Plan.Split(",")) {
    $n, $clicks = $item.Split(":") | ForEach-Object { [int]$_ }
    $ss = $pres.SlideShowSettings
    $ss.ShowType = 2
    $ss.RangeType = 2
    $ss.StartingSlide = $n
    $ss.EndingSlide = $n
    $ss.AdvanceMode = 1
    $win = $ss.Run()
    Start-Sleep -Milliseconds $StartMs
    for ($k = 0; $k -le $clicks; $k++) {
      if ($k -gt 0) { $win.View.Next(); Start-Sleep -Milliseconds $ClickMs }
      Save-State ("{0}\state-{1:D3}-{2}.png" -f $OutDir, $n, $k)
    }
    $win.View.Exit()
  }
}
finally {
  try { $pres.Close() } catch { }
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
"""


def click_count(slide) -> int:
    timing = slide._element.find(f"{{{P_NS}}}timing")
    if timing is None:
        return 0
    return len(timing.findall(f".//{{{P_NS}}}cTn[@nodeType='clickEffect']"))


def capture(pptx: Path, out: Path, plan: list[tuple[int, int]], start_ms: int, click_ms: int) -> None:
    script = Path(tempfile.mkdtemp()) / "snap.ps1"
    script.write_text(PS_SNAP, encoding="utf-8")
    spec = ",".join(f"{n}:{k}" for n, k in plan)
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Src", str(pptx.resolve()), "-OutDir", str(out.resolve()), "-Plan", spec, "-StartMs", str(start_ms), "-ClickMs", str(click_ms)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip())


def strip(out: Path, n: int, clicks: int, tile_w: int) -> Path:
    ims = [Image.open(out / f"state-{n:03d}-{k}.png").convert("RGB") for k in range(clicks + 1)]
    tile_h = int(tile_w * ims[0].height / ims[0].width)
    sheet = Image.new("RGB", (len(ims) * (tile_w + 8) + 8, tile_h + 34), (90, 90, 90))
    draw = ImageDraw.Draw(sheet)
    for k, im in enumerate(ims):
        x = 8 + k * (tile_w + 8)
        sheet.paste(im.resize((tile_w, tile_h), Image.LANCZOS), (x, 26))
        draw.text((x, 7), f"slide {n}  {'before any click' if k == 0 else f'after click {k}'}", fill=(255, 255, 255))
    path = out / f"slide-{n:03d}.png"
    sheet.save(path)
    for k in range(clicks + 1):
        (out / f"state-{n:03d}-{k}.png").unlink()
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Captura cada lámina en modo presentación, antes y después de cada clic.")
    parser.add_argument("path", type=Path, help=".pptx")
    parser.add_argument("--slides", required=True, help="Lista separada por comas, por ejemplo 8,36")
    parser.add_argument("--out", type=Path, default=Path("dist/snap"))
    parser.add_argument("--start-ms", type=int, default=4000, help="Espera para la transición y los efectos automáticos")
    parser.add_argument("--click-ms", type=int, default=1800, help="Espera después de cada clic")
    parser.add_argument("--tile", type=int, default=560, help="Ancho de cada estado en la tira")
    args = parser.parse_args()
    if sys.platform != "win32":
        print("snap_slideshow.py necesita Windows con Microsoft PowerPoint.", file=sys.stderr)
        return 1
    slides = Presentation(str(args.path)).slides
    plan = [(n, click_count(slides[n - 1])) for n in (int(s) for s in args.slides.split(","))]
    args.out.mkdir(parents=True, exist_ok=True)
    capture(args.path, args.out, plan, args.start_ms, args.click_ms)
    for n, clicks in plan:
        print(strip(args.out, n, clicks, args.tile))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
