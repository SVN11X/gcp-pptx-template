#!/usr/bin/env python3
"""Prepara carpetas limpias bajo brand-kit/copilot-upload/ para carga directa con Ctrl+A en Microsoft Copilot Brand Kit."""

from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_ROOT = ROOT / "brand-kit" / "copilot-upload"
ICONS_CORE_DIR = ROOT / "assets" / "icons" / "core"
ICONS_CAT_DIR = ROOT / "assets" / "icons" / "category"
MS_SVG_DIR = ROOT / "assets" / "icons" / "material-symbols" / "svg"
PHOTOS_DIR = ROOT / "assets" / "photos"
FONTS_DIRS = [
    ROOT / "assets" / "fonts" / "plus-jakarta-sans",
    ROOT / "assets" / "fonts" / "roboto",
    ROOT / "assets" / "fonts" / "roboto-mono",
]
SKILLS_ROOT = ROOT / "brand-kit" / "copilot-skill"
MAX_COPILOT_IMAGE_BYTES = 10 * 1024 * 1024


def reset_dir(path: Path) -> Path:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def inject_svg_fill(svg_text: str, fill_hex: str = "#5F6368") -> str:
    if re.search(r"<svg[^>]*\bfill=", svg_text):
        return svg_text
    return re.sub(r"<svg\b", f'<svg fill="{fill_hex}"', svg_text, count=1)


def build_deterministic_skill_zip(skill_dir: Path, zip_path: Path) -> None:
    """Genera un ZIP determinista <skill-name>/SKILL.md para Microsoft Copilot Brand Kit Skills."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"Falta SKILL.md en {skill_dir}")
    content = skill_md.read_bytes().replace(b"\r\n", b"\n")  # LF in the zip whatever the checkout uses
    arcname = f"{skill_dir.name}/SKILL.md"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = (0o644 & 0xFFFF) << 16
        zf.writestr(info, content)


def collect_all_images() -> list[Path]:
    images: list[Path] = []
    for p in sorted(PHOTOS_DIR.iterdir()):
        if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            images.append(p)
    collected_dir = PHOTOS_DIR / "collected"
    if collected_dir.exists():
        for p in sorted(collected_dir.iterdir()):
            if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                images.append(p)
    return images


def main() -> int:
    legacy_mixed_dir = UPLOAD_ROOT / "04_Iconos"
    if legacy_mixed_dir.exists():
        shutil.rmtree(legacy_mixed_dir)

    # 1. 01_Templates/: unicamente la plantilla maestra unificada plantilla-gcp-2026.pptx (1 archivo)
    tpl_dir = reset_dir(UPLOAD_ROOT / "01_Templates")
    tpl_src = ROOT / "templates" / "plantilla-gcp-2026.pptx"
    if not tpl_src.exists():
        raise FileNotFoundError(f"No existe plantilla unificada: {tpl_src}")
    shutil.copy2(tpl_src, tpl_dir / tpl_src.name)

    # 2. 02_Images/: todas las 21 imagenes (.png / .jpg < 10 MB, cero .md ni .json)
    img_dir = reset_dir(UPLOAD_ROOT / "02_Images")
    images = collect_all_images()
    seen_names: set[str] = set()
    for img_src in images:
        if img_src.name in seen_names:
            raise ValueError(f"Nombre de imagen duplicado en 02_Images/: {img_src.name}")
        if img_src.stat().st_size >= MAX_COPILOT_IMAGE_BYTES:
            raise ValueError(f"Imagen supera el limite de 10 MB de Copilot: {img_src}")
        seen_names.add(img_src.name)
        shutil.copy2(img_src, img_dir / img_src.name)

    # 3. 03_Icons_PNG/: todos los 45 PNG oficiales GCP 2026 (19 Core + 26 Category)
    icons_png_dir = reset_dir(UPLOAD_ROOT / "03_Icons_PNG")
    png_count = 0
    for prefix, base_dir in (("core", ICONS_CORE_DIR), ("category", ICONS_CAT_DIR)):
        for png_src in sorted(base_dir.rglob("*.png")):
            target = icons_png_dir / f"{prefix}-{png_src.name}"
            shutil.copy2(png_src, target)
            png_count += 1

    # 4. 03_Icons_UI_SVG/: todos los 97 Material Symbols SVG con fill="#5F6368" explicito
    icons_svg_dir = reset_dir(UPLOAD_ROOT / "03_Icons_UI_SVG")
    svg_sources = sorted(f for f in MS_SVG_DIR.glob("*.svg") if f.is_file())
    for svg_src in svg_sources:
        updated = inject_svg_fill(svg_src.read_text(encoding="utf-8"))
        (icons_svg_dir / f"ms-{svg_src.name}").write_text(updated, encoding="utf-8")

    # 5. 05_Fonts/: fuentes estaticas Roboto y Roboto Mono (.ttf sin fvar ni .txt)
    fonts_dir = reset_dir(UPLOAD_ROOT / "05_Fonts")
    font_count = 0
    for fdir in FONTS_DIRS:
        if not fdir.exists():
            raise FileNotFoundError(f"No existe carpeta de fuentes descargadas: {fdir}")
        for ttf in sorted(fdir.glob("*.ttf")):
            shutil.copy2(ttf, fonts_dir / ttf.name)
            font_count += 1

    # 6. 07_Skills/: unicamente los 4 paquetes ZIP deterministas (<skill-name>.zip)
    skills_dir = reset_dir(UPLOAD_ROOT / "07_Skills")
    skill_dirs = sorted(d for d in SKILLS_ROOT.iterdir() if d.is_dir())
    if not skill_dirs:
        raise FileNotFoundError(f"No se encontraron carpetas de Skills en {SKILLS_ROOT}")
    for sdir in skill_dirs:
        build_deterministic_skill_zip(sdir, skills_dir / f"{sdir.name}.zip")

    print(
        "Carpetas Copilot preparadas: "
        f"01_Templates=1, 02_Images={len(images)}, "
        f"03_Icons_PNG={png_count}, 03_Icons_UI_SVG={len(svg_sources)}, "
        f"05_Fonts={font_count}, 07_Skills={len(skill_dirs)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
