#!/usr/bin/env python3
"""Servidor MCP stdio sin dependencias externas para gcp-pptx-template."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GCP_CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
MS_CATALOG_PATH = ROOT / "assets" / "icons" / "material-symbols" / "catalog.json"
MS_CODEPOINTS_PATH = ROOT / "assets" / "icons" / "material-symbols" / "material-symbols-outlined.codepoints"
BRAND_TOKENS_PATH = ROOT / "brand-kit" / "brand-tokens.json"
PROMPT_PATH = ROOT / "ai" / "prompt-arquitecto-narrativo.md"
EXAMPLE_JSON_PATH = ROOT / "ai" / "ejemplo-presentacion.json"
EXAMPLE_STUDY_JSON_PATH = ROOT / "ai" / "ejemplo-estudio-gcp.json"
EXAMPLE_TEMPLATE_JSON_PATH = ROOT / "ai" / "ejemplo-plantilla-ejecutiva.json"
IMAGES_MANIFEST_PATH = ROOT / "assets" / "photos" / "manifest.json"
FETCH_SCRIPT_PATH = ROOT / "scripts" / "fetch_gcp_images.py"

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "gcp-pptx-brand-kit", "version": "1.3.0"}

OFFICIAL_GCP_RESOURCES: dict[str, list[dict[str, str]]] = {
    "documentacion": [
        {"title": "Documentación general de Google Cloud", "url": "https://cloud.google.com/docs", "use": "Guías técnicas, límites, cuotas y APIs oficiales por producto."},
        {"title": "Catálogo de productos y servicios", "url": "https://cloud.google.com/products", "use": "Capacidades oficiales de cada producto para audiencias de negocio y técnicas."},
        {"title": "SDK y referencia gcloud CLI", "url": "https://cloud.google.com/sdk/docs", "use": "Comandos oficiales de automatización para Notas del orador."},
        {"title": "Notas de lanzamiento (Release Notes)", "url": "https://cloud.google.com/release-notes", "use": "Verificar funciones GA, Preview o deprecadas antes de presentar."},
        {"title": "Google Developer Documentation Style Guide", "url": "https://developers.google.com/style", "use": "Estándar de voz activa y terminología técnica oficial."},
    ],
    "precios_y_planes": [
        {"title": "Precios y modelos de descuento GCP", "url": "https://cloud.google.com/pricing", "use": "Reglas de pago por uso, CUD 1/3 años y SUDs."},
        {"title": "Google Cloud Pricing Calculator", "url": "https://cloud.google.com/products/calculator", "use": "Estimaciones reales por región y SKU para FinOps y R2."},
        {"title": "Nivel gratuito y crédito de prueba (Free Tier)", "url": "https://cloud.google.com/free", "use": "Condiciones del crédito inicial y cuotas Always Free para pilotos."},
        {"title": "Planes de soporte (Customer Care)", "url": "https://cloud.google.com/support", "use": "Comparativa de planes Basic, Standard, Enhanced y Premium."},
        {"title": "Google Cloud Marketplace", "url": "https://cloud.google.com/marketplace", "use": "Licencias de terceros integradas en la facturación GCP."},
    ],
    "aprendizaje": [
        {"title": "Google Cloud Training", "url": "https://cloud.google.com/learn/training", "use": "Rutas oficiales de capacitación por rol."},
        {"title": "Google Cloud Skills Boost", "url": "https://www.cloudskillsboost.google/", "use": "Laboratorios guiados en consola real y Skill Badges."},
        {"title": "Certificaciones oficiales Google Cloud", "url": "https://cloud.google.com/learn/certification", "use": "Rutas Cloud Digital Leader, Architect, Data, Security, ML y DevOps."},
        {"title": "Blog oficial de Google Cloud", "url": "https://cloud.google.com/blog", "use": "Casos reales publicados, anuncios y buenas prácticas."},
    ],
    "arquitectura_y_red": [
        {"title": "Cloud Architecture Center", "url": "https://cloud.google.com/architecture", "use": "Patrones de arquitectura de referencia y topologías empresariales."},
        {"title": "Regiones, zonas y ubicaciones globales", "url": "https://cloud.google.com/about/locations", "use": "Disponibilidad de regiones, zonas y red de fibra."},
        {"title": "Sostenibilidad y Carbon Footprint", "url": "https://cloud.google.com/sustainability", "use": "Energía renovable 24/7 y huella de carbono por región."},
        {"title": "Estado del servicio (Service Health)", "url": "https://status.cloud.google.com/", "use": "Disponibilidad en tiempo real e historial de incidentes."},
    ],
    "seguridad_y_sla": [
        {"title": "Google Cloud Trust Center", "url": "https://cloud.google.com/trust-center", "use": "Privacidad, soberanía de datos y gobierno de IA."},
        {"title": "Cumplimiento normativo por servicio", "url": "https://cloud.google.com/security/compliance", "use": "Cobertura ISO 27001, SOC 2, PCI DSS, GDPR y HIPAA verificada."},
        {"title": "Acuerdos de Nivel de Servicio (SLAs)", "url": "https://cloud.google.com/terms/sla", "use": "Disponibilidad contractual exacta por servicio antes de prometer métricas."},
    ],
    "marca_e_iconos": [
        {"title": "Google Cloud Product Icons", "url": "https://cloud.google.com/icons", "use": "Iconos Core y Category vigentes 2025/2026."},
        {"title": "Material Symbols Outlined", "url": "https://fonts.google.com/icons", "use": "Símbolos UI complementarios bajo licencia Apache 2.0."},
        {"title": "Tipografía Plus Jakarta Sans", "url": "https://fonts.google.com/specimen/Plus+Jakarta+Sans", "use": "Fuente principal de la plantilla (SIL OFL 1.1, TTF estáticas en assets/fonts/plus-jakarta-sans/)."},
        {"title": "Tipografía Roboto", "url": "https://fonts.google.com/specimen/Roboto", "use": "Fuente de respaldo (SIL OFL 1.1) en versión estática TTF."},
    ],
}

TOOLS = [
    {
        "name": "lookup_gcp_icon",
        "description": "Busca un servicio o icono de Google Cloud en el catálogo vigente 2026 (19 Core + 26 Categoría), los 3 complementarios de SVG Repo (community_icons) y los 216 heredados (legacy_archive) con qué es y cuándo usar.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Nombre o alias del servicio GCP (ej. BigQuery, Pub/Sub, Cloud Run, VPC, IAM).",
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "search_material_symbols",
        "description": "Busca iconos Material Symbols Outlined (48px) en los 155 SVGs incluidos y en el índice oficial de 4,304 codepoints (amplía con scripts/fetch_material_symbols.py).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Palabra clave o concepto UI (ej. shield, person, payments, lock, timeline).",
                },
                "limit": {
                    "type": "integer",
                    "description": "Máximo de resultados a devolver (por defecto 15).",
                    "default": 15,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_brand_tokens",
        "description": "Devuelve brand-tokens.json completo: 12 colores PowerPoint, sistema Google Cloud Executive (degradados, escala tipográfica Plus Jakarta Sans, 12 masters y límites de densidad), zonas de diagramas, reglas de voz y narrativa.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_slide_steering",
        "description": "Devuelve las instrucciones de Note steering y Diccionario técnico para una diapositiva específica (1 a 8) o todas si es 0.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "slide_number": {
                    "type": "integer",
                    "description": "Número de diapositiva (1..8), o 0 para listar todas.",
                    "default": 0,
                }
            },
        },
    },
    {
        "name": "get_narrative_prompt",
        "description": "Devuelve el prompt completo de 4 fases (Diagnóstico -> Plano -> Construcción -> Auditoría QA) preconfigurado para presentaciones GCP.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "list_repository_images",
        "description": "Lista todas las imágenes y fondos disponibles en assets/photos/manifest.json con autor, licencia y dimensiones.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "group": {
                    "type": "string",
                    "description": "Filtro opcional: editorial_backgrounds, collected_open_web o unsplash_reference (vacío para todo).",
                    "default": "",
                }
            },
        },
    },
    {
        "name": "search_open_images",
        "description": "Busca en vivo imágenes abiertas (Wikimedia, Openverse, NASA sin clave; Pexels, Unsplash, Pixabay si existen claves en .env) y devuelve comando 16:9.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Consulta en inglés (ej. 'Google Data Center' o 'minimalist white office architecture')."},
                "provider": {"type": "string", "enum": ["wikimedia", "openverse", "nasa", "pexels", "unsplash", "pixabay"], "default": "wikimedia"},
                "color": {"type": "string", "description": "Color dominante opcional para Pexels/Unsplash/Pixabay (ej. white, blue, #4285F4).", "default": ""},
                "limit": {"type": "integer", "default": 5},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_example_deck_json",
        "description": "Devuelve un ejemplo JSON compilable ('plantilla_ejecutiva' modular de 24 láminas con los 12 masters, 'ejecutivo' clásico de 18 o 'estudio_gcp' de aprendizaje con 28) y el comando render_from_json.py.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ejemplo": {
                    "type": "string",
                    "enum": ["plantilla_ejecutiva", "ejecutivo", "estudio_gcp"],
                    "default": "plantilla_ejecutiva",
                    "description": "'plantilla_ejecutiva' (recomendado, fuente de la plantilla), 'ejecutivo' (formato clásico) o 'estudio_gcp' (modo aprendizaje con fotos, terminal y repasos).",
                }
            },
        },
    },
    {
        "name": "get_official_gcp_resources",
        "description": "Devuelve enlaces oficiales verificados de Google Cloud: documentación, precios/calculadora/planes gratuitos/soporte, aprendizaje/certificaciones, arquitectura/regiones, seguridad/cumplimiento, SLAs e iconos.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "description": "Categoría opcional: documentacion, precios_y_planes, aprendizaje, arquitectura_y_red, seguridad_y_sla, marca_e_iconos (vacío para devolver todo).",
                    "default": "",
                }
            },
        },
    },
]


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def tool_lookup_gcp_icon(query: str) -> dict[str, Any]:
    catalog = _load_json(GCP_CATALOG_PATH)
    q = query.strip().lower()
    core_map = {item["id"]: item for item in catalog["core_icons"]}
    cat_map = {item["id"]: item for item in catalog["category_icons"]}

    matches: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    for icon in catalog["core_icons"]:
        hay = " ".join([icon["id"], icon["name"], *icon.get("aliases", [])]).lower()
        if q in hay:
            key = ("core", icon["id"], icon["name"])
            seen.add(key)
            matches.append(
                {
                    "service": icon["name"],
                    "icon_type": "core (4 colores)",
                    "icon_id": icon["id"],
                    "description_es": icon.get("description_es", ""),
                    "when_to_use": icon.get("when_to_use", ""),
                    "png": icon["png"],
                    "svg": icon["svg"],
                    "note": icon.get("note", "Producto Core con icono único vigente 2026."),
                }
            )

    for svc in catalog["services"]:
        if q in svc["service"].lower() or q in svc["category"].lower() or q in svc["icon_id"].lower():
            icon = core_map[svc["icon_id"]] if svc["icon_type"] == "core" else cat_map[svc["icon_id"]]
            key = (svc["icon_type"], svc["icon_id"], svc["service"])
            if key in seen:
                continue
            seen.add(key)
            matches.append(
                {
                    "service": svc["service"],
                    "category": svc["category"],
                    "icon_type": "core (4 colores)" if svc["icon_type"] == "core" else "category (2 colores)",
                    "icon_id": svc["icon_id"],
                    "description_es": icon.get("description_es", ""),
                    "when_to_use": icon.get("when_to_use", ""),
                    "png": icon["png"],
                    "svg": icon["svg"],
                    "note": "Acompañar siempre con el nombre oficial del servicio debajo o al lado. No usar iconos legacy/.",
                }
            )

    if not matches:
        for cat in catalog["category_icons"]:
            hay = " ".join([cat["id"], cat["name"], cat.get("description_es", ""), cat.get("when_to_use", "")]).lower()
            if q in hay:
                matches.append(
                    {
                        "service": cat["name"],
                        "icon_type": "category (2 colores)",
                        "icon_id": cat["id"],
                        "description_es": cat.get("description_es", ""),
                        "when_to_use": cat.get("when_to_use", ""),
                        "png": cat["png"],
                        "svg": cat["svg"],
                    }
                )

    for citem in catalog.get("community_icons", {}).get("icons", []):
        hay = " ".join(
            [
                citem["id"],
                citem["name"],
                citem.get("category", ""),
                citem.get("description_es", ""),
                citem.get("when_to_use", ""),
            ]
        ).lower()
        if q in hay:
            matches.append(
                {
                    "service": citem["name"],
                    "category": citem.get("category", ""),
                    "icon_type": "community (SVG Repo)",
                    "icon_id": citem["id"],
                    "description_es": citem.get("description_es", ""),
                    "when_to_use": citem.get("when_to_use", ""),
                    "brand_warning": citem.get("brand_warning", ""),
                    "png": citem["png"],
                    "svg": citem["svg"],
                }
            )

    legacy_archive_matches: list[dict[str, Any]] = []
    for litem in catalog.get("legacy_archive", {}).get("icons", []):
        hay = " ".join(
            [
                litem["id"],
                litem["name"],
                litem.get("category", ""),
                litem.get("description_es", ""),
            ]
        ).lower()
        if q in hay:
            legacy_archive_matches.append(
                {
                    "id": litem["id"],
                    "name": litem["name"],
                    "category": litem.get("category", ""),
                    "deprecated_since_2026": True,
                    "description_es": litem.get("description_es", ""),
                    "when_to_use": litem.get("when_to_use", ""),
                    "recommended_2026": litem.get("recommended_2026", {}),
                    "png": litem["png"],
                    "svg": litem["svg"],
                }
            )

    return {
        "query": query,
        "policy": catalog["policy"]["default_system"],
        "legacy_warning": catalog["policy"]["legacy_rule"],
        "matches": matches[:20],
        "legacy_archive_matches": legacy_archive_matches[:10],
    }


def tool_search_material_symbols(query: str, limit: int = 15) -> dict[str, Any]:
    q = query.strip().lower()
    cap = max(1, min(limit, 50))
    ms_catalog = _load_json(MS_CATALOG_PATH)

    bundled_matches = [
        item
        for item in ms_catalog["bundled_icons"]
        if q in item["id"].lower() or q in item["domain"].lower() or q in item["usage_es"].lower()
    ][:cap]

    bundled_ids = {item["id"] for item in ms_catalog["bundled_icons"]}
    extra_codepoints: list[str] = []
    if MS_CODEPOINTS_PATH.exists():
        for line in MS_CODEPOINTS_PATH.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split()
            if not parts:
                continue
            name = parts[0]
            if q in name.lower() and name not in bundled_ids:
                extra_codepoints.append(name)
                if len(extra_codepoints) >= cap:
                    break

    return {
        "query": query,
        "bundled_matches": bundled_matches,
        "additional_codepoints_available": extra_codepoints,
        "extract_hint": "python scripts/import_material_symbols.py --zip <ruta_zip> --icons <nombre>",
    }


def tool_get_brand_tokens() -> dict[str, Any]:
    return _load_json(BRAND_TOKENS_PATH)


def tool_get_slide_steering(slide_number: int = 0) -> dict[str, Any]:
    tokens = _load_json(BRAND_TOKENS_PATH)
    items = tokens["note_steering"]
    if slide_number and 1 <= slide_number <= len(items):
        selected = [item for item in items if item["slide"] == slide_number]
    else:
        selected = items
    return {"slide_steering": selected, "narrative_rules": tokens.get("narrative_rules", {})}


def tool_get_narrative_prompt() -> dict[str, Any]:
    return {"prompt_markdown": PROMPT_PATH.read_text(encoding="utf-8")}


def tool_list_repository_images(group: str = "") -> dict[str, Any]:
    manifest = _load_json(IMAGES_MANIFEST_PATH)
    valid_groups = ("editorial_backgrounds", "collected_open_web", "unsplash_reference")
    if group in valid_groups:
        return {group: manifest.get(group, [])}
    return {
        "editorial_backgrounds": manifest.get("editorial_backgrounds", []),
        "collected_open_web": manifest.get("collected_open_web", []),
        "unsplash_reference": manifest.get("unsplash_reference", []),
    }


def tool_search_open_images(
    query: str,
    provider: str = "wikimedia",
    limit: int = 5,
    color: str = "",
) -> dict[str, Any]:
    if not FETCH_SCRIPT_PATH.exists():
        raise FileNotFoundError(f"No se encontro {FETCH_SCRIPT_PATH}")
    spec = importlib.util.spec_from_file_location("fetch_gcp_images", FETCH_SCRIPT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("No se pudo cargar scripts/fetch_gcp_images.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cap = max(1, min(limit, 10))
    candidates = mod.search_candidates(provider, query, limit=cap, min_width=1200, color=color)
    color_flag = f' --color "{color}"' if color else ""
    return {
        "query": query,
        "provider": provider,
        "color": color,
        "candidates": candidates,
        "capture_command": f'python scripts/fetch_gcp_images.py --provider {provider} --query "{query}"{color_flag} --aspect-16-9 --limit {cap}',
    }


def tool_get_example_deck_json(ejemplo: str = "plantilla_ejecutiva") -> dict[str, Any]:
    if ejemplo == "plantilla_ejecutiva":
        return {
            "render_command": "python scripts/render_from_json.py --input ai/ejemplo-plantilla-ejecutiva.json --output dist/mi-presentacion.pptx",
            "lint_command": "python scripts/ux_lint.py dist/mi-presentacion.pptx",
            "example_json": _load_json(EXAMPLE_TEMPLATE_JSON_PATH),
        }
    if ejemplo == "estudio_gcp":
        return {
            "render_command": "python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/mi-estudio-gcp.pptx",
            "example_json": _load_json(EXAMPLE_STUDY_JSON_PATH),
        }
    return {
        "render_command": "python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output dist/mi-presentacion.pptx",
        "example_json": _load_json(EXAMPLE_JSON_PATH),
    }


def tool_get_official_gcp_resources(category: str = "") -> dict[str, Any]:
    cat = category.strip().lower()
    if cat and cat in OFFICIAL_GCP_RESOURCES:
        return {
            "category": cat,
            "resources": OFFICIAL_GCP_RESOURCES[cat],
            "doc_path": "docs/fuentes-oficiales-gcp.md",
        }
    return {
        "categories": OFFICIAL_GCP_RESOURCES,
        "available_categories": list(OFFICIAL_GCP_RESOURCES.keys()),
        "doc_path": "docs/fuentes-oficiales-gcp.md",
    }


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "notifications/initialized" or req_id is None:
        return None

    if method == "initialize":
        result = {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": SERVER_INFO,
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        name = params.get("name", "")
        args = params.get("arguments") or {}
        try:
            if name == "lookup_gcp_icon":
                payload = tool_lookup_gcp_icon(str(args.get("query", "")))
            elif name == "search_material_symbols":
                payload = tool_search_material_symbols(str(args.get("query", "")), int(args.get("limit", 15)))
            elif name == "get_brand_tokens":
                payload = tool_get_brand_tokens()
            elif name == "get_slide_steering":
                payload = tool_get_slide_steering(int(args.get("slide_number", 0)))
            elif name == "get_narrative_prompt":
                payload = tool_get_narrative_prompt()
            elif name == "list_repository_images":
                payload = tool_list_repository_images(str(args.get("group", "")))
            elif name == "search_open_images":
                payload = tool_search_open_images(
                    str(args.get("query", "")),
                    str(args.get("provider", "wikimedia")),
                    int(args.get("limit", 5)),
                    str(args.get("color", "")),
                )
            elif name == "get_example_deck_json":
                payload = tool_get_example_deck_json(str(args.get("ejemplo", "plantilla_ejecutiva")))
            elif name == "get_official_gcp_resources":
                payload = tool_get_official_gcp_resources(str(args.get("category", "")))
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Herramienta desconocida: {name}"},
                }
            text_out = payload["prompt_markdown"] if name == "get_narrative_prompt" else json.dumps(payload, indent=2, ensure_ascii=False)
            result = {"content": [{"type": "text", "text": text_out}], "isError": False}
        except Exception as exc:
            result = {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True}
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Metodo no soportado: {method}"},
        }

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def main() -> int:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", write_through=True)
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
