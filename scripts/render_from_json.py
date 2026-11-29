#!/usr/bin/env python3
"""Render a .pptx from a JSON that follows ai/esquema-presentacion.json.

Both formats are accepted: the modular 'laminas' list (recommended, no slide limit)
and the classic 'diapositivas' object, which gcp_layouts.normalize_spec() converts.
Every deck uses the Google Cloud Executive masters M01..M12.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gcp_layouts as gl  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Renderiza una presentación .pptx GCP desde JSON (modo modular o clásico).")
    parser.add_argument("--input", type=Path, required=True, help="Archivo JSON de entrada.")
    parser.add_argument("--output", type=Path, help="Ruta de salida .pptx.")
    parser.add_argument("--validate-only", action="store_true", help="Valida el JSON contra el catálogo de iconos sin escribir .pptx.")
    parser.add_argument("--tipografia", choices=("plus_jakarta_sans", "roboto"), help="Fuerza la familia principal o el respaldo Roboto.")
    args = parser.parse_args()

    spec = json.loads(args.input.read_text(encoding="utf-8"))
    if args.tipografia:
        spec["tipografia"] = args.tipografia
    catalog = gl.load_catalog()
    gl.validate_spec(gl.normalize_spec(spec), catalog)
    if args.validate_only:
        print(f"JSON valido: {args.input}")
        return 0
    if not args.output:
        raise ValueError("Debes indicar --output <archivo.pptx> salvo con --validate-only.")

    prs = gl.render_deck(spec, catalog)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.output))
    print(f"Presentacion generada: {args.output} ({len(prs.slides)} diapositivas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
