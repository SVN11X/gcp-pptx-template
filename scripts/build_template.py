#!/usr/bin/env python3
"""Build the unified master template (templates/plantilla-gcp-2026.pptx and .potx).

The template content lives in ai/ejemplo-plantilla-ejecutiva.json and is rendered
with the Google Cloud Executive design system (scripts/gcp_layouts.py): 12 real
slide masters M01..M12, 4 chapters, Q&A annex R1..R6 and a glossary.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gcp_layouts as gl  # noqa: E402

ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = ROOT / "templates"
SPEC_PATH = ROOT / "ai" / "ejemplo-plantilla-ejecutiva.json"


def export_potx(pptx_path: Path, potx_path: Path) -> None:
    src_ct = b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
    dst_ct = b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"
    with zipfile.ZipFile(pptx_path, "r") as zin, zipfile.ZipFile(potx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "[Content_Types].xml":
                if src_ct not in data:
                    raise RuntimeError("No se encontro Content Type principal en .pptx para convertir a .potx.")
                data = data.replace(src_ct, dst_ct)
            zout.writestr(info, data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera la plantilla maestra GCP 2026 (.pptx y .potx) desde su JSON fuente.")
    parser.add_argument("--spec", type=Path, default=SPEC_PATH, help="JSON fuente de la plantilla.")
    parser.add_argument("--out-dir", type=Path, default=TEMPLATES_DIR, help="Carpeta de salida.")
    args = parser.parse_args()

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    prs = gl.render_deck(spec)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    pptx_path = args.out_dir / "plantilla-gcp-2026.pptx"
    potx_path = args.out_dir / "plantilla-gcp-2026.potx"
    prs.save(str(pptx_path))
    export_potx(pptx_path, potx_path)
    print(f"Generado {pptx_path} ({len(prs.slides)} diapositivas, {len(prs.slide_layouts)} masters)")
    print(f"Generado {potx_path} (plantilla POTX nativa)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
