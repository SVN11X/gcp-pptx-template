#!/usr/bin/env python3
"""Buscador y colector de imágenes con licencias abiertas (Wikimedia Commons, Openverse, Pexels, Unsplash)."""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTOS_DIR = ROOT / "assets" / "photos"
COLLECTED_DIR = PHOTOS_DIR / "collected"
MANIFEST_PATH = PHOTOS_DIR / "manifest.json"
CATALOG_MD_PATH = ROOT / "docs" / "catalogo-imagenes.md"

USER_AGENT = "gcp-pptx-template/1.1 (https://github.com/SVN11X/gcp-pptx-template)"

PRESETS: dict[str, list[str]] = {
    "gcp-datacenter": ["Google Data Center"],
    "architecture": ["Google Data Center wind turbines"],
    "server-cloud": ["Racks Amravati Data Center", "Technician with laptop working on server rack at NERSC"],
    "team": ["software engineers office collaboration"],
}

ALLOWED_WM_LICENSES = ("cc0", "public domain", "cc-by", "cc by", "cc-by-sa", "cc by-sa")
ALLOWED_OV_LICENSES = {"cc0", "pdm", "by", "by-sa"}

STATIC_BACKGROUNDS: list[dict[str, str]] = [
    {
        "filename": "bg-portada-clara-arquitectura.png",
        "title": "Portada clara: arquitectura minimalista blanca",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-gradiente-azul-material.png",
        "title": "Fondo limpio Material Design (azul #4285F4 y verde #34A853)",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-infraestructura-cloud-limpia.png",
        "title": "Centro de datos moderno luminoso (estética cloud)",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-portada-oscura-geometrica.png",
        "title": "Portada oscura geométrica (#1F1F1F)",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Usar solo con logotipos blancos invertidos.",
    },
]

STATIC_UNSPLASH_REFS: list[dict[str, str]] = [
    {
        "filename": "ref-pizarra-arquitectura-gcp.jpg",
        "title": "Referencia visual: pizarra con imanes de arquitectura legacy GCP",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra nombres e iconos legacy de Google Cloud.",
    },
    {
        "filename": "ref-logo-gcp-oscuro.jpg",
        "title": "Referencia visual: logotipo 3D de Google Cloud sobre fondo oscuro",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra logotipo Google Cloud; respetar reglas de co-branding.",
    },
    {
        "filename": "ref-movil-logo-gcp.jpg",
        "title": "Referencia visual: móvil con logotipo de Google Cloud",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra logotipos Google Cloud y Google; respetar reglas de co-branding.",
    },
]


def _clean_text(raw: str) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _to_slug(text: str, max_len: int = 64) -> str:
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm).strip("-").lower()
    return (slug[:max_len].strip("-")) or "gcp-image"


def _http_get_json(url: str, extra_headers: dict[str, str] | None = None) -> dict[str, Any]:
    headers = {"User-Agent": USER_AGENT}
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_get_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def _is_commercial_wm_license(license_name: str) -> bool:
    low = (license_name or "").lower()
    if "nc" in low or "nd" in low or "non-commercial" in low or "fair use" in low:
        return False
    return any(tok in low for tok in ALLOWED_WM_LICENSES)


def search_wikimedia(query: str, limit: int, min_width: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrnamespace": 6,
            "gsrsearch": query,
            "gsrlimit": max(limit * 3, 12),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": 1920,
            "format": "json",
        }
    )
    data = _http_get_json("https://commons.wikimedia.org/w/api.php?" + params)
    pages = data.get("query", {}).get("pages", {})
    results: list[dict[str, Any]] = []
    for page in sorted(pages.values(), key=lambda x: x.get("index", 999)):
        ii = (page.get("imageinfo") or [{}])[0]
        mime = ii.get("mime", "")
        width = int(ii.get("width") or 0)
        height = int(ii.get("height") or 0)
        if mime not in {"image/jpeg", "image/png"} or width < min_width or width < height:
            continue
        meta = ii.get("extmetadata", {})
        license_name = _clean_text(meta.get("LicenseShortName", {}).get("value", ""))
        if not _is_commercial_wm_license(license_name):
            continue
        raw_title = page.get("title", "").replace("File:", "")
        title = _clean_text(os.path.splitext(raw_title)[0])
        author = _clean_text(meta.get("Artist", {}).get("value", "")) or "Wikimedia Commons contributor"
        license_url = _clean_text(meta.get("LicenseUrl", {}).get("value", "")) or "https://commons.wikimedia.org/"
        download_url = ii.get("thumburl") or ii.get("url")
        source_url = ii.get("descriptionurl") or ii.get("url")
        if not download_url or not source_url:
            continue
        results.append(
            {
                "provider": "wikimedia",
                "title": title,
                "author": author,
                "license": license_name,
                "license_url": license_url,
                "source_url": source_url,
                "download_url": download_url,
                "width": width,
                "height": height,
            }
        )
        if len(results) >= limit:
            break
    return results


def search_openverse(query: str, limit: int, min_width: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {
            "q": query,
            "license_type": "commercial",
            "aspect_ratio": "wide",
            "page_size": max(limit * 3, 15),
        }
    )
    data = _http_get_json("https://api.openverse.org/v1/images/?" + params)
    results: list[dict[str, Any]] = []
    for item in data.get("results", []):
        lic = (item.get("license") or "").lower()
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
        if lic not in ALLOWED_OV_LICENSES or width < min_width or width < height:
            continue
        download_url = item.get("url")
        source_url = item.get("foreign_landing_url") or download_url
        if not download_url:
            continue
        results.append(
            {
                "provider": "openverse",
                "title": _clean_text(item.get("title") or "Openverse image"),
                "author": _clean_text(item.get("creator") or "Openverse contributor"),
                "license": f"CC {lic.upper()}" if lic in {"by", "by-sa"} else lic.upper(),
                "license_url": item.get("license_url") or "https://creativecommons.org/",
                "source_url": source_url,
                "download_url": download_url,
                "width": width,
                "height": height,
            }
        )
        if len(results) >= limit:
            break
    return results


def search_pexels(query: str, limit: int, min_width: int) -> list[dict[str, Any]]:
    api_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not api_key:
        return []
    params = urllib.parse.urlencode({"query": query, "orientation": "landscape", "per_page": limit})
    data = _http_get_json("https://api.pexels.com/v1/search?" + params, {"Authorization": api_key})
    results: list[dict[str, Any]] = []
    for item in data.get("photos", []):
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
        if width < min_width:
            continue
        download_url = item.get("src", {}).get("large2x") or item.get("src", {}).get("original")
        if not download_url:
            continue
        results.append(
            {
                "provider": "pexels",
                "title": _clean_text(item.get("alt") or f"Pexels photo {item.get('id')}"),
                "author": _clean_text(item.get("photographer") or "Pexels contributor"),
                "license": "Pexels License",
                "license_url": "https://www.pexels.com/license/",
                "source_url": item.get("url") or download_url,
                "download_url": download_url,
                "width": width,
                "height": height,
            }
        )
    return results


def search_unsplash(query: str, limit: int, min_width: int) -> list[dict[str, Any]]:
    access_key = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
    if not access_key:
        return []
    params = urllib.parse.urlencode({"query": query, "orientation": "landscape", "per_page": limit})
    data = _http_get_json(
        "https://api.unsplash.com/search/photos?" + params,
        {"Authorization": f"Client-ID {access_key}"},
    )
    results: list[dict[str, Any]] = []
    for item in data.get("results", []):
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
        if width < min_width:
            continue
        download_url = item.get("urls", {}).get("regular") or item.get("urls", {}).get("full")
        user = item.get("user", {})
        if not download_url:
            continue
        results.append(
            {
                "provider": "unsplash",
                "title": _clean_text(item.get("alt_description") or item.get("description") or f"Unsplash {item.get('id')}"),
                "author": _clean_text(user.get("name") or user.get("username") or "Unsplash contributor"),
                "license": "Unsplash License",
                "license_url": "https://unsplash.com/license",
                "source_url": item.get("links", {}).get("html") or download_url,
                "download_url": download_url,
                "width": width,
                "height": height,
            }
        )
    return results


def search_candidates(provider: str, query: str, limit: int = 4, min_width: int = 1200) -> list[dict[str, Any]]:
    providers = ["wikimedia", "openverse", "pexels", "unsplash"] if provider == "all" else [provider]
    found: list[dict[str, Any]] = []
    for prov in providers:
        if prov == "wikimedia":
            found.extend(search_wikimedia(query, limit, min_width))
        elif prov == "openverse":
            found.extend(search_openverse(query, limit, min_width))
        elif prov == "pexels":
            found.extend(search_pexels(query, limit, min_width))
        elif prov == "unsplash":
            found.extend(search_unsplash(query, limit, min_width))
    return found


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _image_dims(path: Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size


def _load_existing_collected() -> list[dict[str, Any]]:
    if not MANIFEST_PATH.exists():
        return []
    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        kept = []
        for item in data.get("collected_open_web", []):
            p = ROOT / item.get("path", "")
            if p.exists() and p.is_file():
                w, h = _image_dims(p)
                item["width"] = w
                item["height"] = h
                item["sha256"] = _sha256_file(p)
                kept.append(item)
        return kept
    except Exception:
        return []


def rebuild_manifest_and_docs(collected_entries: list[dict[str, Any]]) -> dict[str, Any]:
    editorial: list[dict[str, Any]] = []
    for meta in STATIC_BACKGROUNDS:
        p = PHOTOS_DIR / meta["filename"]
        if p.exists():
            w, h = _image_dims(p)
            editorial.append(
                {
                    "path": p.relative_to(ROOT).as_posix(),
                    "title": meta["title"],
                    "author": meta["author"],
                    "license": meta["license"],
                    "license_url": meta["license_url"],
                    "source_url": meta["source_url"],
                    "width": w,
                    "height": h,
                    "sha256": _sha256_file(p),
                    "trademark_note": meta["trademark_note"],
                }
            )

    unsplash_refs: list[dict[str, Any]] = []
    for meta in STATIC_UNSPLASH_REFS:
        p = PHOTOS_DIR / meta["filename"]
        if p.exists():
            w, h = _image_dims(p)
            unsplash_refs.append(
                {
                    "path": p.relative_to(ROOT).as_posix(),
                    "title": meta["title"],
                    "author": meta["author"],
                    "license": meta["license"],
                    "license_url": meta["license_url"],
                    "source_url": meta["source_url"],
                    "width": w,
                    "height": h,
                    "sha256": _sha256_file(p),
                    "trademark_note": meta["trademark_note"],
                }
            )

    manifest = {
        "schema_version": "1.0.0",
        "collector_script": "scripts/fetch_gcp_images.py",
        "editorial_backgrounds": editorial,
        "unsplash_reference": unsplash_refs,
        "collected_open_web": sorted(collected_entries, key=lambda x: x["path"]),
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Catálogo de imágenes y fondos (`docs/catalogo-imagenes.md`)",
        "",
        "Este documento se genera automáticamente desde [`assets/photos/manifest.json`](../assets/photos/manifest.json) mediante `scripts/fetch_gcp_images.py`.",
        "",
        "---",
        "",
        f"## 1. Fondos editoriales 16:9 libres de marcas ({len(editorial)})",
        "",
        "| Archivo | Descripción | Dimensiones | Licencia |",
        "| :--- | :--- | :---: | :--- |",
    ]
    for item in editorial:
        lines.append(f"| `{item['path']}` | {item['title']} | {item['width']}×{item['height']} | {item['license']} |")

    lines.extend(
        [
            "",
            "---",
            "",
            f"## 2. Fotografías capturadas de fuentes abiertas ({len(manifest['collected_open_web'])})",
            "",
            "| Archivo | Título | Proveedor | Autor | Licencia | Dimensiones |",
            "| :--- | :--- | :--- | :--- | :--- | :---: |",
        ]
    )
    for item in manifest["collected_open_web"]:
        lines.append(
            f"| `{item['path']}` | {item['title']} | {item.get('provider', 'web')} | {item['author']} | [{item['license']}]({item['license_url']}) | {item['width']}×{item['height']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            f"## 3. Referencias de Unsplash ({len(unsplash_refs)})",
            "",
            "| Archivo | Descripción | Autor / Fuente | Aviso de marca |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    for item in unsplash_refs:
        lines.append(f"| `{item['path']}` | {item['title']} | {item['author']} | {item['trademark_note']} |")

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Cómo capturar más imágenes abiertas cuando las necesites",
            "",
            "```bash",
            "# Solo buscar candidatos (sin descargar)",
            "python scripts/fetch_gcp_images.py --provider wikimedia --query \"Google Cloud data center\" --search-only",
            "",
            "# Descargar y registrar créditos automáticamente en manifest.json y este catálogo",
            "python scripts/fetch_gcp_images.py --provider wikimedia --preset gcp-datacenter --limit 4",
            "```",
            "",
        ]
    )
    CATALOG_MD_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return manifest


def download_and_store(
    candidate: dict[str, Any],
    max_width: int,
    existing_urls: set[str],
    existing_hashes: set[str],
) -> dict[str, Any] | None:
    if candidate["source_url"] in existing_urls:
        return None
    raw_bytes = _http_get_bytes(candidate["download_url"])
    with Image.open(io.BytesIO(raw_bytes)) as verify_im:
        verify_im.verify()

    with Image.open(io.BytesIO(raw_bytes)) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        if w > max_width:
            new_h = max(1, round(h * (max_width / w)))
            rgb = rgb.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=88, optimize=True)
        final_bytes = buf.getvalue()
        final_w, final_h = rgb.size

    digest = hashlib.sha256(final_bytes).hexdigest()
    if digest in existing_hashes:
        return None

    COLLECTED_DIR.mkdir(parents=True, exist_ok=True)
    slug = _to_slug(f"{candidate['provider']}-{candidate['title']}")
    target = COLLECTED_DIR / f"{slug}.jpg"
    counter = 2
    while target.exists():
        target = COLLECTED_DIR / f"{slug}-{counter}.jpg"
        counter += 1
    target.write_bytes(final_bytes)

    existing_urls.add(candidate["source_url"])
    existing_hashes.add(digest)

    return {
        "path": target.relative_to(ROOT).as_posix(),
        "provider": candidate["provider"],
        "title": candidate["title"],
        "author": candidate["author"],
        "license": candidate["license"],
        "license_url": candidate["license_url"],
        "source_url": candidate["source_url"],
        "width": final_w,
        "height": final_h,
        "sha256": digest,
        "trademark_note": "Verificar contexto de uso; atribuir autor y licencia al publicar.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Colector de imágenes con licencias abiertas (Wikimedia, Openverse, Pexels/Unsplash opcionales) para presentaciones GCP."
    )
    parser.add_argument("--provider", choices=["wikimedia", "openverse", "pexels", "unsplash", "all"], default="wikimedia")
    parser.add_argument("--query", default="", help="Consulta personalizada en inglés para mejores resultados.")
    parser.add_argument("--preset", choices=["gcp-datacenter", "architecture", "server-cloud", "team", "all"], default="gcp-datacenter")
    parser.add_argument("--limit", type=int, default=4, help="Máximo de imágenes por consulta.")
    parser.add_argument("--min-width", type=int, default=1200, help="Ancho mínimo en píxeles.")
    parser.add_argument("--max-width", type=int, default=1920, help="Ancho máximo al guardar JPG.")
    parser.add_argument("--search-only", action="store_true", help="Muestra candidatos sin descargar archivos.")
    parser.add_argument("--rebuild-docs-only", action="store_true", help="Regenera manifest.json y docs/catalogo-imagenes.md desde disco.")
    args = parser.parse_args()

    collected = _load_existing_collected()
    if args.rebuild_docs_only:
        manifest = rebuild_manifest_and_docs(collected)
        print(f"Manifiesto regenerado: {len(manifest['collected_open_web'])} fotos capturadas, {len(manifest['editorial_backgrounds'])} fondos.")
        return 0

    queries = [args.query] if args.query else (
        [q for qs in PRESETS.values() for q in qs] if args.preset == "all" else PRESETS[args.preset]
    )

    candidates: list[dict[str, Any]] = []
    for q in queries:
        candidates.extend(search_candidates(args.provider, q, limit=args.limit, min_width=args.min_width))

    if args.search_only:
        print(json.dumps(candidates, indent=2, ensure_ascii=False))
        return 0

    existing_urls = {item["source_url"] for item in collected}
    existing_hashes = {item["sha256"] for item in collected}
    added = 0
    for cand in candidates:
        try:
            entry = download_and_store(cand, args.max_width, existing_urls, existing_hashes)
            if entry:
                collected.append(entry)
                added += 1
                print(f"Descargada: {entry['path']} ({entry['license']} - {entry['author']})")
            time.sleep(0.5)
        except Exception as exc:
            print(f"Omitida ({cand['title']}): {exc}")

    rebuild_manifest_and_docs(collected)
    print(f"Colecta finalizada: {added} nuevas imagenes agregadas (total capturadas: {len(collected)}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
