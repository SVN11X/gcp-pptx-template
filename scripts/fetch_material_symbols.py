#!/usr/bin/env python3
"""Download Material Symbols (Outlined, 48 px) by name from the official repository and register them.

Usage:
    python scripts/fetch_material_symbols.py school groups --domain "Aprendizaje" --usage "Capítulo de estudio"
    python scripts/fetch_material_symbols.py --list-missing insights school

Source: https://github.com/google/material-design-icons (Apache License 2.0, copy in
assets/icons/material-symbols/LICENSE-APACHE-2.0.txt). Each icon is saved to
assets/icons/material-symbols/svg/<name>.svg and added to catalog.json -> bundled_icons,
so the renderer can draw it as a native vector (scripts/svg_icons.py). Afterwards run
python scripts/generate_catalog_docs.py and python scripts/prepare_copilot_upload.py.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "assets" / "icons" / "material-symbols"
CATALOG = MS_DIR / "catalog.json"
URL = "https://raw.githubusercontent.com/google/material-design-icons/master/symbols/web/{n}/materialsymbolsoutlined/{n}_48px.svg"
NAME_RE = re.compile(r"^[a-z0-9_]+$")


def known_names() -> set[str]:
    codepoints = MS_DIR / "material-symbols-outlined.codepoints"
    return {line.split()[0] for line in codepoints.read_text(encoding="utf-8").splitlines() if line.strip()}


def fetch(name: str) -> str:
    req = urllib.request.Request(URL.format(n=name), headers={"User-Agent": "gcp-pptx-template icon fetcher"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        svg = resp.read().decode("utf-8")
    if not svg.lstrip().startswith("<svg") or "<path" not in svg:
        raise ValueError(f"respuesta inesperada para '{name}'")
    return svg


def main() -> int:
    parser = argparse.ArgumentParser(description="Descarga Material Symbols oficiales y los registra en el catálogo.")
    parser.add_argument("names", nargs="+", help="Nombres oficiales (ver material-symbols-outlined.codepoints).")
    parser.add_argument("--domain", default="Conceptos y capítulos", help="Dominio del catálogo.")
    parser.add_argument("--usage", default="", help="Cuándo usarlo (se aplica a todos los nombres de esta llamada).")
    parser.add_argument("--list-missing", action="store_true", help="Solo informa qué nombres faltan en el repositorio.")
    args = parser.parse_args()

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    have = {item["id"] for item in catalog["bundled_icons"]}
    official = known_names()
    bad = [n for n in args.names if not NAME_RE.match(n) or n not in official]
    if bad:
        print(f"Nombres que no existen en Material Symbols: {bad}", file=sys.stderr)
        return 1
    missing = [n for n in args.names if n not in have]
    if args.list_missing:
        print("Ya incluidos:", sorted(set(args.names) - set(missing)))
        print("Faltan:", missing)
        return 0
    for name in missing:
        svg = fetch(name)
        (MS_DIR / "svg" / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        catalog["bundled_icons"].append({
            "id": name,
            "domain": args.domain,
            "usage_es": args.usage or f"Concepto: {name.replace('_', ' ')}",
            "svg": f"assets/icons/material-symbols/svg/{name}.svg",
        })
        print(f"descargado {name}")
    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(missing)} iconos nuevos. Ejecuta generate_catalog_docs.py y prepare_copilot_upload.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
