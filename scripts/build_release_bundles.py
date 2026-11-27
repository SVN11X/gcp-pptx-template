#!/usr/bin/env python3
"""Empaqueta los 5 bundles ZIP de Release en dist/releases/ para humanos, Copilot, IA, MCP y Legacy."""

from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist" / "releases"


def add_path(zf: zipfile.ZipFile, rel_path: str) -> int:
    src = ROOT / rel_path
    if not src.exists():
        raise FileNotFoundError(f"Ruta faltante para bundle de Release: {rel_path}")
    added = 0
    if src.is_file():
        zf.write(src, arcname=Path(rel_path).as_posix())
        return 1
    for item in sorted(src.rglob("*")):
        if item.is_file():
            zf.write(item, arcname=item.relative_to(ROOT).as_posix())
            added += 1
    return added


def build_bundle(zip_name: str, paths: list[str]) -> tuple[Path, int]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / zip_name
    count = 0
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in paths:
            count += add_path(zf, rel)
    return out_path, count


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera los ZIPs de distribucion para GitHub Releases.")
    parser.add_argument("--version", default="v1.0.0", help="Etiqueta de version (ej. v1.0.0).")
    args = parser.parse_args()
    ver = args.version

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    bundles: dict[str, list[str]] = {
        f"gcp-pptx-humano-{ver}.zip": [
            "templates/plantilla-gcp-2026.pptx",
            "templates/README.md",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "docs/guia-usuario.md",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "docs/guia-diagramas-arquitectura.md",
            "docs/catalogo-iconos-2026.md",
            "docs/catalogo-material-symbols.md",
            "docs/catalogo-imagenes.md",
            "docs/guia-captura-imagenes-apis.md",
            "assets/icons/core",
            "assets/icons/category",
            "assets/icons/material-symbols/svg",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos",
            "assets/fonts/README.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-copilot-brand-kit-{ver}.zip": [
            "templates/plantilla-gcp-copilot.pptx",
            "templates/plantilla-gcp-copilot.potx",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "brand-kit/manual-de-marca-gcp.md",
            "brand-kit/guia-integracion-copilot-brand-kit.md",
            "brand-kit/01-colores.md",
            "brand-kit/02-tipografias.md",
            "brand-kit/03-logotipos.md",
            "brand-kit/04-estilo-visual-iconos.md",
            "brand-kit/05-voz-y-terminologia.md",
            "brand-kit/06-notas-del-orador.md",
            "brand-kit/brand-tokens.json",
            "brand-kit/copilot-skill",
            "brand-kit/copilot-upload",
            "assets/photos/bg-portada-clara-arquitectura.png",
            "assets/photos/bg-gradiente-azul-material.png",
            "assets/photos/bg-infraestructura-cloud-limpia.png",
            "assets/photos/bg-portada-oscura-geometrica.png",
            "assets/fonts/README.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-ia-pack-gemini-claude-{ver}.zip": [
            "ai/README.md",
            "ai/prompt-arquitecto-narrativo.md",
            "ai/instrucciones-sistema.md",
            "ai/esquema-presentacion.json",
            "ai/ejemplo-presentacion.json",
            "ai/prompts",
            "scripts/render_from_json.py",
            "scripts/build_template.py",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-mcp-server-{ver}.zip": [
            "mcp/README.md",
            "mcp/server.py",
            "mcp/mcp-config.example.json",
            "scripts/fetch_gcp_images.py",
            "docs/mcp-integraciones.md",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "assets/icons/material-symbols/material-symbols-outlined.codepoints",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos/manifest.json",
            "ai/prompt-arquitecto-narrativo.md",
            "ai/ejemplo-presentacion.json",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-icons-legacy-opcional-{ver}.zip": [
            "assets/icons/legacy",
            "CREDITS.md",
            "LICENSE",
        ],
    }

    for name, paths in bundles.items():
        out, total = build_bundle(name, paths)
        size_kb = round(out.stat().st_size / 1024, 1)
        print(f"Bundle generado: {out.name} ({total} archivos, {size_kb} KB)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
