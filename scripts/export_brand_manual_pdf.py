#!/usr/bin/env python3
"""Exporta brand-kit/manual-de-marca-gcp.html a brand-kit/manual-de-marca-gcp.pdf usando Edge/Chrome headless."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HTML = ROOT / "brand-kit" / "manual-de-marca-gcp.html"
DEFAULT_PDF = ROOT / "brand-kit" / "manual-de-marca-gcp.pdf"


def find_browser() -> Path | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ]
    for item in candidates:
        if item and Path(item).exists():
            return Path(item)
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Exporta el manual de marca HTML a PDF.")
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    args = parser.parse_args()

    browser = find_browser()
    if browser is None:
        raise FileNotFoundError("No se encontro Microsoft Edge ni Google Chrome instalado para exportar PDF.")

    args.pdf.parent.mkdir(parents=True, exist_ok=True)
    html_uri = args.html.resolve().as_uri()

    with tempfile.TemporaryDirectory(prefix="edge_pdf_") as profile_dir:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--no-pdf-header-footer",
            f"--user-data-dir={profile_dir}",
            f"--print-to-pdf={args.pdf.resolve()}",
            html_uri,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
        if proc.returncode != 0 or not args.pdf.exists():
            raise RuntimeError(
                f"Fallo la exportacion PDF (rc={proc.returncode}): {proc.stderr.strip()}"
            )

    print(f"PDF generado: {args.pdf} ({round(args.pdf.stat().st_size / 1024, 1)} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
