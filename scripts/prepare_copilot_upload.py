#!/usr/bin/env python3
"""Prepara carpetas limpias bajo brand-kit/copilot-upload/ para carga directa en Microsoft Copilot Brand Kit."""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_ROOT = ROOT / "brand-kit" / "copilot-upload"
ICONS_SRC = UPLOAD_ROOT / "04_Iconos"
SKILL_SRC = ROOT / "brand-kit" / "copilot-skill" / "gcp-executive-decks" / "SKILL.md"

CURATED_IMAGES = [
    ROOT / "assets" / "photos" / "bg-portada-clara-arquitectura.png",
    ROOT / "assets" / "photos" / "bg-gradiente-azul-material.png",
    ROOT / "assets" / "photos" / "bg-infraestructura-cloud-limpia.png",
    ROOT / "assets" / "photos" / "bg-portada-oscura-geometrica.png",
    ROOT / "assets" / "photos" / "collected" / "unsplash-white-buildings-under-white-sky.jpg",
    ROOT / "assets" / "photos" / "collected" / "unsplash-white-concrete-building-during-daytime.jpg",
    ROOT / "assets" / "photos" / "collected" / "unsplash-light-blue-to-dark-blue-gradient.jpg",
    ROOT / "assets" / "photos" / "collected" / "unsplash-a-smooth-gradient-shifting-between-deep-blue-and-dark-g.jpg",
    ROOT / "assets" / "photos" / "collected" / "wikimedia-google-data-center.jpg",
    ROOT / "assets" / "photos" / "collected" / "wikimedia-google-data-center-and-wind-turbines-in-eemshaven.jpg",
]


def reset_dir(path: Path) -> Path:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def inject_svg_fill(svg_text: str, fill_hex: str = "#5F6368") -> str:
    if re.search(r"<svg[^>]*\bfill=", svg_text):
        return svg_text
    return re.sub(r"<svg\b", f'<svg fill="{fill_hex}"', svg_text, count=1)


def build_deterministic_skill_zip(skill_md: Path, zip_path: Path) -> None:
    """Genera un ZIP determinista con estructura gcp-executive-decks/SKILL.md para Copilot Skills."""
    content = skill_md.read_bytes()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo("gcp-executive-decks/SKILL.md", date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = (0o644 & 0xFFFF) << 16
        zf.writestr(info, content)


def main() -> int:
    if not ICONS_SRC.exists():
        raise FileNotFoundError(f"No existe carpeta fuente de iconos: {ICONS_SRC}")
    if not SKILL_SRC.exists():
        raise FileNotFoundError(f"No existe archivo fuente de Skill: {SKILL_SRC}")

    # 1. 01_Templates/: unicamente plantilla-gcp-copilot.pptx (sin duplicar .potx ni README.md)
    tpl_dir = reset_dir(UPLOAD_ROOT / "01_Templates")
    tpl_src = ROOT / "templates" / "plantilla-gcp-copilot.pptx"
    if not tpl_src.exists():
        raise FileNotFoundError(f"No existe plantilla Copilot: {tpl_src}")
    shutil.copy2(tpl_src, tpl_dir / tpl_src.name)

    # 2. 02_Images/: 10 imagenes 16:9 limpias < 1.3 MB (cero .md ni .json)
    img_dir = reset_dir(UPLOAD_ROOT / "02_Images")
    for img_src in CURATED_IMAGES:
        if not img_src.exists():
            raise FileNotFoundError(f"Imagen curada faltante: {img_src}")
        shutil.copy2(img_src, img_dir / img_src.name)

    # 3. 03_Icons_PNG/: unicamente los 18 PNG oficiales GCP 2026 (core-* y category-*)
    icons_png_dir = reset_dir(UPLOAD_ROOT / "03_Icons_PNG")
    png_sources = sorted(
        f for f in ICONS_SRC.iterdir()
        if f.is_file() and f.suffix.lower() == ".png" and f.name.startswith(("core-", "category-"))
    )
    for icon_src in png_sources:
        shutil.copy2(icon_src, icons_png_dir / icon_src.name)

    # 4. 03_Icons_UI_SVG/: 20 Material Symbols SVG con fill="#5F6368" explicito (sin .md)
    icons_svg_dir = reset_dir(UPLOAD_ROOT / "03_Icons_UI_SVG")
    svg_sources = sorted(
        f for f in ICONS_SRC.iterdir()
        if f.is_file() and f.suffix.lower() == ".svg" and f.name.startswith("ms-")
    )
    for svg_src in svg_sources:
        updated = inject_svg_fill(svg_src.read_text(encoding="utf-8"))
        (icons_svg_dir / svg_src.name).write_text(updated, encoding="utf-8")

    # 5. 07_Skills/: Skill ZIP determinista + copia directa de SKILL.md (cero README.md)
    skills_dir = reset_dir(UPLOAD_ROOT / "07_Skills")
    shutil.copy2(SKILL_SRC, skills_dir / "SKILL.md")
    build_deterministic_skill_zip(SKILL_SRC, skills_dir / "gcp-executive-decks.zip")

    print(
        "Carpetas Copilot preparadas: "
        f"01_Templates=1, 02_Images={len(CURATED_IMAGES)}, "
        f"03_Icons_PNG={len(png_sources)}, 03_Icons_UI_SVG={len(svg_sources)}, "
        "07_Skills=2 (gcp-executive-decks.zip + SKILL.md)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
