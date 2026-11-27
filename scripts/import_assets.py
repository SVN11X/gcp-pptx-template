#!/usr/bin/env python3
"""Extrae e importa los activos oficiales de GCP desde archivos ZIP y JPG locales."""

from __future__ import annotations

import argparse
import re
import shutil
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_SOURCES = {
    "core": "media_1795783148910_024967f0.zip",
    "category": "media_1795783143195_d99080b6.zip",
    "legacy": "media_1795783160238_66d6ab7d.zip",
    "photos": {
        "media_1795783325468_6ee0e517.jpg": "ref-pizarra-arquitectura-gcp.jpg",
        "media_1795783340835_71e9e8c6.jpg": "ref-logo-gcp-oscuro.jpg",
        "media_1795783350486_1e5ccf59.jpg": "ref-movil-logo-gcp.jpg",
    },
}

COPILOT_STARTER_CORE = [
    "compute-engine",
    "gke",
    "cloud-run",
    "bigquery",
    "cloud-storage",
    "cloud-sql",
    "alloydb",
    "looker",
    "vertex-ai",
]

COPILOT_STARTER_CATEGORY = [
    "serverless-computing",
    "databases",
    "data-analytics",
    "ai-machine-learning",
    "agents",
    "networking",
    "security-identity",
    "observability",
    "devops",
]


def to_kebab_slug(name: str) -> str:
    normalized = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    cleaned = normalized.replace("&", " ").replace("_", " ").replace("/", " ")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", cleaned).strip("-").lower()
    return slug


def reset_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def extract_grouped_icons(zip_path: Path, dest_dir: Path) -> int:
    reset_dir(dest_dir)
    count = 0
    with zipfile.ZipFile(zip_path) as archive:
        for member in sorted(archive.namelist()):
            if member.endswith("/") or "__MACOSX" in member or ".DS_Store" in member:
                continue
            ext = Path(member).suffix.lower()
            if ext not in {".png", ".svg"}:
                continue
            parts = Path(member).parts
            if len(parts) < 2:
                continue
            folder_name = parts[1]
            slug = to_kebab_slug(folder_name)
            target_dir = dest_dir / slug
            target_dir.mkdir(parents=True, exist_ok=True)
            target_file = target_dir / f"{slug}{ext}"
            target_file.write_bytes(archive.read(member))
            count += 1
    return count


def extract_legacy_icons(zip_path: Path, dest_dir: Path) -> int:
    # Preserve legacy README.md if already present
    readme_backup = None
    readme_path = dest_dir / "README.md"
    if readme_path.exists():
        readme_backup = readme_path.read_text(encoding="utf-8")

    reset_dir(dest_dir)
    if readme_backup is not None:
        readme_path.write_text(readme_backup, encoding="utf-8", newline="\n")

    count = 0
    with zipfile.ZipFile(zip_path) as archive:
        for member in sorted(archive.namelist()):
            if member.endswith("/") or "__MACOSX" in member or ".DS_Store" in member:
                continue
            ext = Path(member).suffix.lower()
            if ext not in {".png", ".svg"}:
                continue
            parts = Path(member).parts
            if len(parts) < 2:
                continue
            service_dir = to_kebab_slug(parts[0]).replace("-", "_")
            target_dir = dest_dir / service_dir
            target_dir.mkdir(parents=True, exist_ok=True)
            target_file = target_dir / f"{service_dir}{ext}"
            target_file.write_bytes(archive.read(member))
            count += 1
    return count


def populate_copilot_starter_pack(core_dir: Path, category_dir: Path, out_dir: Path) -> int:
    readme_backup = None
    readme_path = out_dir / "README.md"
    if readme_path.exists():
        readme_backup = readme_path.read_text(encoding="utf-8")

    reset_dir(out_dir)
    if readme_backup is not None:
        readme_path.write_text(readme_backup, encoding="utf-8", newline="\n")

    copied = 0
    for group_name, slugs, src_base in [
        ("core", COPILOT_STARTER_CORE, core_dir),
        ("category", COPILOT_STARTER_CATEGORY, category_dir),
    ]:
        for slug in slugs:
            src_dir = src_base / slug
            for ext in (".png", ".svg"):
                src_file = src_dir / f"{slug}{ext}"
                if not src_file.exists():
                    raise FileNotFoundError(f"Falta icono esperado para Copilot: {src_file}")
                dst_file = out_dir / f"{group_name}-{slug}{ext}"
                shutil.copy2(src_file, dst_file)
                copied += 1
    return copied


def copy_photos(source_dir: Path, dest_dir: Path) -> int:
    dest_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    for src_name, dst_name in DEFAULT_SOURCES["photos"].items():
        src_path = source_dir / src_name
        if src_path.exists():
            shutil.copy2(src_path, dest_dir / dst_name)
            copied += 1
    return copied


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Importa iconos 2026 (Core, Category), Legacy opcional y fotos de referencia."
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        required=True,
        help="Carpeta que contiene los archivos ZIP y JPG descargados.",
    )
    args = parser.parse_args()

    source_dir: Path = args.source_dir
    core_zip = source_dir / DEFAULT_SOURCES["core"]
    category_zip = source_dir / DEFAULT_SOURCES["category"]
    legacy_zip = source_dir / DEFAULT_SOURCES["legacy"]

    core_dir = ROOT / "assets" / "icons" / "core"
    category_dir = ROOT / "assets" / "icons" / "category"
    legacy_dir = ROOT / "assets" / "icons" / "legacy"
    copilot_icons_dir = ROOT / "brand-kit" / "copilot-upload" / "04_Iconos"
    photos_dir = ROOT / "assets" / "photos"

    core_files = extract_grouped_icons(core_zip, core_dir)
    category_files = extract_grouped_icons(category_zip, category_dir)
    legacy_files = extract_legacy_icons(legacy_zip, legacy_dir)
    copilot_files = populate_copilot_starter_pack(core_dir, category_dir, copilot_icons_dir)
    photo_files = copy_photos(source_dir, photos_dir)

    print(
        f"Importacion completada: core={core_files} archivos, "
        f"category={category_files} archivos, legacy={legacy_files} archivos, "
        f"copilot_starter={copilot_files} archivos, photos={photo_files} archivos."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
