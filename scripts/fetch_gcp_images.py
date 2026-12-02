#!/usr/bin/env python3
"""Buscador y colector de imágenes abiertas (Wikimedia, Openverse, NASA, Pexels, Unsplash, Pixabay)."""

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
ENV_PATH = ROOT / ".env"

USER_AGENT = "gcp-pptx-template/1.2 (https://github.com/SVN11X/gcp-pptx-template)"

PRESETS: dict[str, list[str]] = {
    "gcp-datacenter": ["Google Data Center"],
    "architecture": ["minimalist white modern glass architecture"],
    "server-cloud": ["Racks Amravati Data Center", "Technician with laptop working on server rack at NERSC"],
    "team": ["software engineers collaborating bright office"],
}

ALLOWED_WM_LICENSES = ("cc0", "public domain", "cc-by", "cc by", "cc-by-sa", "cc by-sa")
ALLOWED_OV_LICENSES = {"cc0", "pdm", "by", "by-sa"}

UNSPLASH_COLORS = {
    "black_and_white", "black", "white", "yellow", "orange", "red", "purple", "magenta", "green", "teal", "blue"
}
PIXABAY_COLORS = {
    "grayscale", "transparent", "red", "orange", "yellow", "green", "turquoise", "blue", "lilac", "pink", "white", "gray", "black", "brown"
}
HEX_TO_NAMED_COLOR = {
    "FFFFFF": "white",
    "F2F2F2": "white",
    "1F1F1F": "black",
    "000000": "black",
    "4285F4": "blue",
    "1A73E8": "blue",
    "34A853": "green",
    "FBBC04": "yellow",
    "EA4335": "red",
    "757575": "gray",
}

STATIC_BACKGROUNDS: list[dict[str, str]] = [
    {
        "filename": "bg-portada-clara-arquitectura.png",
        "title": "Portada clara: arquitectura minimalista blanca",
        "topic": "Portadas y fondos claros",
        "when_to_use": "Portadas ejecutivas luminosas y láminas de apertura con texto oscuro (#1F1F1F).",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-gradiente-azul-material.png",
        "title": "Fondo limpio Material Design (azul #4285F4 y verde #34A853)",
        "topic": "Separadores y cierre",
        "when_to_use": "Separadores de sección, láminas de tesis central o cierre corporativo limpio.",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-infraestructura-cloud-limpia.png",
        "title": "Centro de datos moderno luminoso (estética cloud)",
        "topic": "Infraestructura cloud",
        "when_to_use": "Portadas de modernización cloud o contexto visual de infraestructura sin logos externos.",
        "author": "Generado para gcp-pptx-template",
        "license": "MIT (activo original del repositorio)",
        "license_url": "LICENSE",
        "source_url": "https://github.com/SVN11X/gcp-pptx-template",
        "trademark_note": "Libre de marcas comerciales de terceros.",
    },
    {
        "filename": "bg-portada-oscura-geometrica.png",
        "title": "Portada oscura geométrica (#1F1F1F)",
        "topic": "Portadas oscuras",
        "when_to_use": "Portadas o cierres de contraste oscuro cuando tu logotipo tiene versión blanca invertida.",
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
        "topic": "Historia y arquitectura GCP",
        "when_to_use": "Explicar diseño colaborativo en talleres o comparar iconografía legacy vs. 2026.",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra nombres e iconos legacy de Google Cloud.",
    },
    {
        "filename": "ref-logo-gcp-oscuro.jpg",
        "title": "Referencia visual: logotipo 3D de Google Cloud sobre fondo oscuro",
        "topic": "Identidad Google Cloud",
        "when_to_use": "Portadas de transición técnica centradas en Google Cloud respetando co-branding.",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra logotipo Google Cloud; respetar reglas de co-branding.",
    },
    {
        "filename": "ref-movil-logo-gcp.jpg",
        "title": "Referencia visual: móvil con logotipo de Google Cloud",
        "topic": "Identidad y apps GCP",
        "when_to_use": "Presentaciones sobre aplicaciones móviles conectadas o adopción cloud de cliente.",
        "author": "Unsplash (autor no especificado)",
        "license": "Unsplash License",
        "license_url": "https://unsplash.com/license",
        "source_url": "https://unsplash.com/",
        "trademark_note": "Muestra logotipos Google Cloud y Google; respetar reglas de co-branding.",
    },
]

# Photos for application development and study decks. Matched before the general rules.
DEVELOPER_TOPICS: list[tuple[tuple[str, ...], str, str]] = [
    (("containers-are-stacked", "shipping port"), "Contenedores y empaquetado", "Explicar contenedores, imágenes Docker, Artifact Registry y portabilidad entre entornos."),
    (("padlock", "metal-keys"), "Seguridad, identidad y secretos", "Ilustrar IAM, cuentas de servicio, Secret Manager, cifrado y autenticación."),
    (("books-in-a-library", "warehouse-filled"), "Almacenamiento y datos", "Representar Cloud Storage, bases de datos, objetos ordenados y repositorios de artefactos."),
    (("industrial-robot-arm",), "Automatización y CI/CD", "Ilustrar pipelines de integración y entrega continua, Cloud Build y despliegues automáticos."),
    (("white-robot-arm",), "IA y aprendizaje automático", "Apoyar láminas de modelos preentrenados, APIs de ML, IA generativa y Vertex AI."),
    (("magnifying-glass",), "Diagnóstico y depuración", "Error Reporting, Cloud Trace, búsqueda de causa raíz y revisión de logs."),
    (("tachometer",), "Rendimiento y métricas", "Cloud Monitoring, latencia, SLO, Cloud Profiler y ajuste de rendimiento."),
    (("financial-data-on-a-tablet",), "Paneles y observabilidad", "Dashboards de Cloud Monitoring, gráficos de métricas y lectura de tendencias."),
    (("yellow-crane",), "Construcción y despliegue", "Builds, despliegues por etapas y construcción de aplicaciones."),
    (("lego-blocks", "piece-of-a-puzzle"), "Microservicios y modularidad", "Arquitecturas por piezas, microservicios, acoplamiento débil e integración entre servicios."),
    (("presenting-at-whiteboard",), "Aprendizaje y clases", "Portadas de módulos de estudio, explicaciones guiadas y repasos."),
    (("annapolisgraduation",), "Certificación y logros", "Metas de certificación, cierre de una ruta de estudio y planes de examen."),
    (("blueprint-of-a-building",), "Diseño y arquitectura", "Planificar arquitecturas, buenas prácticas de diseño y documentación técnica."),
    (("bunch-of-code", "man-programming"), "Código y herramientas de desarrollo", "Cloud Code, Cloud SDK, bibliotecas cliente, gcloud CLI y código de aplicaciones."),
    (("street-lights-at-night",), "Tráfico y eventos", "Representar tráfico de usuarios, solicitudes concurrentes y eventos en tiempo real."),
    (("woman-reading-glasses",), "Estudio y lectura", "Planes de estudio, documentación oficial y preparación de examen."),
    (("werner-vogels",), "Origen de las funciones como servicio", "Retrato para la lámina de origen de AWS Lambda, que Werner Vogels presentó en re:Invent 2014."),
    (("concert-field",), "Caso Boletería y picos de tráfico", "Público de un festival: el pico de tráfico al abrir la venta de entradas del caso Boletería."),
    (("light-bulb-on-a-table",), "Analogía de funciones por eventos", "Bombilla inteligente con sensores: código que se enciende solo cuando llega un evento."),
]


def infer_topic_and_usage(title: str, path_str: str) -> tuple[str, str]:
    low = f"{title} {path_str}".lower()
    for keys, topic, usage in DEVELOPER_TOPICS:
        if any(k in low for k in keys):
            return topic, usage
    if any(re.search(p, low) for p in (r"\btpu\b", r"tensor processing", r"\btensorflow\b")):
        return "IA, TensorFlow y hardware TPU", "Casos de IA a escala, Vertex AI, TensorFlow y procesamiento en Tensor Processing Units de Google."
    if any(k in low for k in ("service and deployment", "cloud computing service models")):
        return "Modelos Cloud (IaaS / PaaS / SaaS)", "Explicar diferencias de responsabilidad entre IaaS, PaaS, SaaS y nube privada/pública."
    if any(re.search(p, low) for p in (r"\bwind\b", r"windmills", r"\bsolar\b", r"renewable", r"eemshaven")):
        return "GCP ecológico y sostenibilidad", "Sustentar huella de carbono cero, energía renovable 24/7 y centros de datos verdes."
    if any(re.search(p, low) for p in (r"\bmap\b", r"submarine")):
        return "Mapas globales y regiones", "Mostrar alcance multi-región, cables submarinos, baja latencia y cobertura internacional."
    if any(re.search(p, low) for p in (r"\bfibre\b", r"\bfiber\b", r"\butp\b", r"\bswitch\b")):
        return "Redes y conectividad híbrida", "Ilustrar Cloud Interconnect, fibra dedicada y redes privadas entre on-premises y VPC."
    if any(k in low for k in ("rack", "supercomputer", "server")):
        return "Servidores, hardware y migración", "Representar migración física/Transfer Appliance, infraestructura on-premises o HPC."
    if any(re.search(p, low) for p in (r"\bneural\b", r"\bbrain\b", r"circuit board", r"sphere with dots")):
        return "IA generativa y Gemini", "Apoyar láminas de Gemini, agentes inteligentes, analítica predictiva y Vertex AI."
    if any(k in low for k in ("google", "data center", "the dalles", "council bluffs")):
        return "Historia e infraestructura Google", "Mostrar escala histórica y física real de los centros de datos de Google Cloud."
    if any(k in low for k in ("developer", "coding", "workspace", "laptop", "desk")):
        return "Equipos y cultura DevOps/SRE", "Ilustrar adopción del equipo, trabajo diario de ingeniería, FinOps o portales SaaS."
    if any(k in low for k in ("building", "concrete", "gradient")):
        return "Fondos limpios y portadas", "Fondos sobrios de arquitectura o gradientes azules para portadas y cierres con alto aire visual."
    return "Contexto empresarial y cloud", "Recurso visual limpio para apertura de sección o contexto general de negocio."


def load_dotenv(env_path: Path = ENV_PATH) -> None:
    """Carga variables desde .env local sin sobrescribir variables ya definidas en el entorno."""
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and val and key not in os.environ:
            os.environ[key] = val


def _normalize_color_for_provider(color: str, provider: str) -> str:
    raw = color.strip()
    if not raw:
        return ""
    hex_clean = raw.lstrip("#").upper()
    if provider == "pexels":
        return hex_clean if re.fullmatch(r"[0-9A-F]{6}", hex_clean) else raw.lower()
    named = HEX_TO_NAMED_COLOR.get(hex_clean, raw.lower())
    if provider == "unsplash":
        return named if named in UNSPLASH_COLORS else ""
    if provider == "pixabay":
        return named if named in PIXABAY_COLORS else ""
    return named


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


def search_nasa(query: str, limit: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({"q": query, "media_type": "image", "page_size": max(limit * 2, 8)})
    data = _http_get_json("https://images-api.nasa.gov/search?" + params)
    items = data.get("collection", {}).get("items", [])
    results: list[dict[str, Any]] = []
    for item in items:
        meta = (item.get("data") or [{}])[0]
        nasa_id = meta.get("nasa_id", "")
        collection_href = item.get("href", "")
        if not collection_href:
            continue
        try:
            req = urllib.request.Request(collection_href, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=15) as resp:
                assets = json.loads(resp.read().decode("utf-8"))
        except Exception:
            continue
        download_url = next((u for u in assets if u.endswith("~large.jpg")), None) or next(
            (u for u in assets if u.endswith("~medium.jpg")), None
        )
        if not download_url:
            continue
        center = meta.get("center") or "NASA"
        results.append(
            {
                "provider": "nasa",
                "title": _clean_text(meta.get("title") or nasa_id),
                "author": f"NASA ({center})",
                "license": "Public domain (NASA)",
                "license_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
                "source_url": f"https://images.nasa.gov/details/{nasa_id}",
                "download_url": download_url,
                "width": 1920,
                "height": 1080,
            }
        )
        if len(results) >= limit:
            break
    return results


def search_pexels(query: str, limit: int, min_width: int, color: str = "") -> list[dict[str, Any]]:
    api_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not api_key:
        return []
    query_params: dict[str, Any] = {"query": query, "orientation": "landscape", "per_page": limit}
    norm_col = _normalize_color_for_provider(color, "pexels")
    if norm_col:
        query_params["color"] = norm_col
    data = _http_get_json("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(query_params), {"Authorization": api_key})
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


def search_unsplash(query: str, limit: int, min_width: int, color: str = "") -> list[dict[str, Any]]:
    access_key = os.environ.get("UNSPLASH_ACCESS_KEY", "").strip()
    if not access_key:
        return []
    query_params: dict[str, Any] = {"query": query, "orientation": "landscape", "per_page": limit}
    norm_col = _normalize_color_for_provider(color, "unsplash")
    if norm_col:
        query_params["color"] = norm_col
    data = _http_get_json(
        "https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(query_params),
        {"Authorization": f"Client-ID {access_key}"},
    )
    results: list[dict[str, Any]] = []
    for item in data.get("results", []):
        width = int(item.get("width") or 0)
        height = int(item.get("height") or 0)
        if width < min_width:
            continue
        urls = item.get("urls", {})
        raw_url = urls.get("raw")
        if raw_url:
            sep = "&" if "?" in raw_url else "?"
            download_url = f"{raw_url}{sep}w=1920&q=85&fm=jpg"
        else:
            download_url = urls.get("regular") or urls.get("full")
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


def search_pixabay(query: str, limit: int, min_width: int, color: str = "") -> list[dict[str, Any]]:
    api_key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not api_key:
        return []
    query_params: dict[str, Any] = {
        "key": api_key,
        "q": query,
        "image_type": "photo",
        "orientation": "horizontal",
        "safesearch": "true",
        "min_width": min_width,
        "per_page": max(3, min(limit * 2, 200)),
    }
    norm_col = _normalize_color_for_provider(color, "pixabay")
    if norm_col:
        query_params["colors"] = norm_col
    data = _http_get_json("https://pixabay.com/api/?" + urllib.parse.urlencode(query_params))
    results: list[dict[str, Any]] = []
    for item in data.get("hits", []):
        width = int(item.get("imageWidth") or 0)
        height = int(item.get("imageHeight") or 0)
        if width < min_width or width < height:
            continue
        download_url = item.get("largeImageURL") or item.get("webformatURL")
        if not download_url:
            continue
        results.append(
            {
                "provider": "pixabay",
                "title": _clean_text(item.get("tags") or f"Pixabay {item.get('id')}"),
                "author": _clean_text(item.get("user") or "Pixabay contributor"),
                "license": "Pixabay Content License",
                "license_url": "https://pixabay.com/service/license-summary/",
                "source_url": item.get("pageURL") or download_url,
                "download_url": download_url,
                "width": width,
                "height": height,
            }
        )
        if len(results) >= limit:
            break
    return results


def search_candidates(
    provider: str,
    query: str,
    limit: int = 4,
    min_width: int = 1200,
    color: str = "",
) -> list[dict[str, Any]]:
    load_dotenv()
    providers = ["wikimedia", "openverse", "nasa", "pexels", "unsplash", "pixabay"] if provider == "all" else [provider]
    found: list[dict[str, Any]] = []
    for prov in providers:
        if prov == "wikimedia":
            found.extend(search_wikimedia(query, limit, min_width))
        elif prov == "openverse":
            found.extend(search_openverse(query, limit, min_width))
        elif prov == "nasa":
            found.extend(search_nasa(query, limit))
        elif prov == "pexels":
            found.extend(search_pexels(query, limit, min_width, color))
        elif prov == "unsplash":
            found.extend(search_unsplash(query, limit, min_width, color))
        elif prov == "pixabay":
            found.extend(search_pixabay(query, limit, min_width, color))
    return found


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _image_dims(path: Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size


def _crop_to_16_9(img: Image.Image) -> Image.Image:
    w, h = img.size
    target_ratio = 16.0 / 9.0
    cur_ratio = w / h
    if abs(cur_ratio - target_ratio) < 0.01:
        return img
    if cur_ratio > target_ratio:
        new_w = round(h * target_ratio)
        left = (w - new_w) // 2
        return img.crop((left, 0, left + new_w, h))
    new_h = round(w / target_ratio)
    top = (h - new_h) // 2
    return img.crop((0, top, w, top + new_h))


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
                    "topic": meta["topic"],
                    "when_to_use": meta["when_to_use"],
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
                    "topic": meta["topic"],
                    "when_to_use": meta["when_to_use"],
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

    enriched_collected: list[dict[str, Any]] = []
    for entry in collected_entries:
        topic, when_to_use = infer_topic_and_usage(entry.get("title", ""), entry.get("path", ""))
        item = dict(entry)
        item["topic"] = topic
        item["when_to_use"] = when_to_use
        enriched_collected.append(item)

    manifest = {
        "schema_version": "1.2.0",
        "collector_script": "scripts/fetch_gcp_images.py",
        "editorial_backgrounds": editorial,
        "unsplash_reference": unsplash_refs,
        "collected_open_web": sorted(enriched_collected, key=lambda x: x["path"]),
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
        "| Archivo | Tema | Cuándo usar | Dimensiones | Licencia |",
        "| :--- | :--- | :--- | :---: | :--- |",
    ]
    for item in editorial:
        lines.append(
            f"| `{item['path']}` | {item['topic']} | {item['when_to_use']} | {item['width']}×{item['height']} | {item['license']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            f"## 2. Fotografías capturadas de fuentes abiertas ({len(manifest['collected_open_web'])})",
            "",
            "| Archivo | Tema | Cuándo usar | Proveedor / Autor | Licencia | Dimensiones |",
            "| :--- | :--- | :--- | :--- | :--- | :---: |",
        ]
    )
    for item in manifest["collected_open_web"]:
        lines.append(
            f"| `{item['path']}` | {item['topic']} | {item['when_to_use']} | {item.get('provider', 'web')} · {item['author']} | [{item['license']}]({item['license_url']}) | {item['width']}×{item['height']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            f"## 3. Referencias de Unsplash ({len(unsplash_refs)})",
            "",
            "| Archivo | Tema | Cuándo usar | Autor / Fuente | Aviso de marca |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for item in unsplash_refs:
        lines.append(
            f"| `{item['path']}` | {item['topic']} | {item['when_to_use']} | {item['author']} | {item['trademark_note']} |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Cómo capturar más imágenes 16:9 cuando las necesites",
            "",
            "Consulta la guía paso a paso de claves gratuitas y comandos en [`docs/guia-captura-imagenes-apis.md`](guia-captura-imagenes-apis.md):",
            "",
            "```bash",
            "# Fuentes sin API key (Wikimedia, Openverse, NASA)",
            "python scripts/fetch_gcp_images.py --provider wikimedia --query \"Google Cloud data center\" --aspect-16-9 --limit 4",
            "python scripts/fetch_gcp_images.py --provider nasa --query \"supercomputer data center\" --aspect-16-9 --limit 3",
            "",
            "# Fuentes con API key gratuita (.env) y filtro por color dominante",
            "python scripts/fetch_gcp_images.py --provider pexels --query \"minimalist white office architecture\" --color \"#FFFFFF\" --aspect-16-9 --limit 5",
            "python scripts/fetch_gcp_images.py --provider unsplash --query \"software engineers collaborating bright office\" --color blue --aspect-16-9 --limit 5",
            "```",
            "",
        ]
    )
    CATALOG_MD_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return manifest


def download_and_store(
    candidate: dict[str, Any],
    max_width: int,
    aspect_16_9: bool,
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
        if aspect_16_9:
            rgb = _crop_to_16_9(rgb)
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

    topic, when_to_use = infer_topic_and_usage(candidate["title"], target.relative_to(ROOT).as_posix())
    return {
        "path": target.relative_to(ROOT).as_posix(),
        "provider": candidate["provider"],
        "title": candidate["title"],
        "topic": topic,
        "when_to_use": when_to_use,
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
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Colector de imágenes con licencias abiertas (Wikimedia, Openverse, NASA, Pexels, Unsplash, Pixabay) para presentaciones GCP."
    )
    parser.add_argument(
        "--provider",
        choices=["wikimedia", "openverse", "nasa", "pexels", "unsplash", "pixabay", "all"],
        default="wikimedia",
    )
    parser.add_argument("--query", default="", help="Consulta personalizada en inglés para mejores resultados.")
    parser.add_argument("--preset", choices=["gcp-datacenter", "architecture", "server-cloud", "team", "all"], default="gcp-datacenter")
    parser.add_argument("--limit", type=int, default=4, help="Máximo de imágenes por consulta.")
    parser.add_argument("--min-width", type=int, default=1200, help="Ancho mínimo en píxeles.")
    parser.add_argument("--max-width", type=int, default=1920, help="Ancho máximo al guardar JPG.")
    parser.add_argument("--color", default="", help="Filtro por color dominante (ej. white, blue, #4285F4 en Pexels/Unsplash/Pixabay).")
    parser.add_argument("--aspect-16-9", action="store_true", help="Recorta al centro en formato exacto 16:9 (ideal para PowerPoint).")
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
        candidates.extend(
            search_candidates(
                args.provider,
                q,
                limit=args.limit,
                min_width=args.min_width,
                color=args.color,
            )
        )

    if args.search_only:
        print(json.dumps(candidates, indent=2, ensure_ascii=False))
        return 0

    existing_urls = {item["source_url"] for item in collected}
    existing_hashes = {item["sha256"] for item in collected}
    added = 0
    for cand in candidates:
        try:
            entry = download_and_store(cand, args.max_width, args.aspect_16_9, existing_urls, existing_hashes)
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
