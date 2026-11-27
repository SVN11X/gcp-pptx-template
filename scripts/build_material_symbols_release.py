#!/usr/bin/env python3
"""Construye gcp-material-symbols-completo-<ver>.zip con los 4,300+ Material Symbols Outlined (48px SVG)."""

from __future__ import annotations

import argparse
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist" / "releases"
MASTER_ZIP_URL = "https://github.com/google/material-design-icons/archive/refs/heads/master.zip"
LOCAL_DOCS = ROOT / "docs" / "catalogo-material-symbols.md"
LOCAL_CODEPOINTS = ROOT / "assets" / "icons" / "material-symbols" / "material-symbols-outlined.codepoints"
LOCAL_LICENSE = ROOT / "assets" / "icons" / "material-symbols" / "LICENSE-APACHE-2.0.txt"


def build_zip_from_master(master_zip: Path, out_zip: Path, ver: str) -> int:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    svg_count = 0
    readme_text = f"""# Colección Completa Material Symbols Outlined (48px SVG — {ver})

Este paquete contiene **todos los iconos SVG Outlined (48px)** disponibles en [`google/material-design-icons`](https://github.com/google/material-design-icons) bajo licencia **Apache 2.0** (`LICENSE-APACHE-2.0.txt`).

## Cómo elegir el icono adecuado

1. Consulta primero la guía **"Cuándo usar"** en `docs/catalogo-material-symbols.md` (selección curada por dominio: Actores, Dispositivos, Seguridad, Arquitectura/IA/TensorFlow/Gemini, Hardware/Migración/Transfer Appliance, Sostenibilidad/GCP Ecológico, Mapas Globales, FinOps y Modelos IaaS/PaaS/SaaS).
2. Regla de marca 2026: utiliza **Material Symbols** únicamente para conceptos genéricos (usuarios, dispositivos, candados, alertas, mapas, hardware); nunca reemplaces iconos oficiales de productos Google Cloud (`Core` y `Categoría`).
3. Todos los nombres disponibles están indexados en `material-symbols-outlined.codepoints`.
"""
    with zipfile.ZipFile(master_zip, "r") as zin, zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        info = zipfile.ZipInfo("README.md", date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = (0o644 & 0xFFFF) << 16
        zout.writestr(info, readme_text.encode("utf-8"))

        for static_path, arcname in (
            (LOCAL_DOCS, "docs/catalogo-material-symbols.md"),
            (LOCAL_CODEPOINTS, "material-symbols-outlined.codepoints"),
            (LOCAL_LICENSE, "LICENSE-APACHE-2.0.txt"),
        ):
            if static_path.exists():
                zout.write(static_path, arcname=arcname)

        for member in zin.infolist():
            name = member.filename
            if "/symbols/web/" in name and "/materialsymbolsoutlined/" in name and name.endswith("_48px.svg"):
                # .../symbols/web/<icon>/materialsymbolsoutlined/<icon>_48px.svg -> svg/<icon>.svg
                parts = name.split("/")
                try:
                    web_idx = parts.index("web")
                    icon_id = parts[web_idx + 1]
                    fname = parts[-1]
                except (ValueError, IndexError):
                    continue
                if fname != f"{icon_id}_48px.svg":
                    continue
                out_info = zipfile.ZipInfo(f"svg/{icon_id}.svg", date_time=(2026, 1, 1, 0, 0, 0))
                out_info.external_attr = (0o644 & 0xFFFF) << 16
                zout.writestr(out_info, zin.read(member))
                svg_count += 1
    return svg_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Empaqueta todos los Material Symbols Outlined 48px SVG.")
    parser.add_argument("--version", default="v2.0.0", help="Etiqueta de version del Release.")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="Directorio destino.")
    parser.add_argument("--master-zip", type=Path, default=None, help="Ruta local opcional a material-design-icons-master.zip.")
    args = parser.parse_args()

    out_zip = Path(args.out_dir) / f"gcp-material-symbols-completo-{args.version}.zip"
    if args.master_zip is not None:
        if not args.master_zip.exists():
            raise FileNotFoundError(f"No existe --master-zip: {args.master_zip}")
        count = build_zip_from_master(args.master_zip, out_zip, args.version)
    else:
        with tempfile.TemporaryDirectory(prefix="ms_all_") as tmp:
            dl_path = Path(tmp) / "material-design-icons-master.zip"
            req = urllib.request.Request(MASTER_ZIP_URL, headers={"User-Agent": "gcp-pptx-template"})
            with urllib.request.urlopen(req, timeout=180) as resp, dl_path.open("wb") as fh:
                shutil.copyfileobj(resp, fh)
            count = build_zip_from_master(dl_path, out_zip, args.version)

    size_mb = round(out_zip.stat().st_size / (1024 * 1024), 2)
    print(f"Bundle generado: {out_zip.name} ({count} SVGs Outlined 48px, {size_mb} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
