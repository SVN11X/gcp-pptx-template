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
IMAGES_MANIFEST_PATH = ROOT / "assets" / "photos" / "manifest.json"
FETCH_SCRIPT_PATH = ROOT / "scripts" / "fetch_gcp_images.py"

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "gcp-pptx-brand-kit", "version": "1.1.0"}

TOOLS = [
    {
        "name": "lookup_gcp_icon",
        "description": "Busca un servicio de Google Cloud en el catálogo vigente 2026 (19 Core 4-color + 26 Categoría 2-color) y devuelve las rutas PNG/SVG recomendadas.",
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
        "description": "Busca iconos Material Symbols Outlined (48px) en los 97 SVGs incluidos y en el índice oficial de 4,304 codepoints.",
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
        "description": "Devuelve brand-tokens.json completo: 12 colores PowerPoint, 9 zonas de diagramas GCP, tipografías Roboto, reglas de voz y narrativa.",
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
        "description": "Devuelve ai/ejemplo-presentacion.json y el comando python scripts/render_from_json.py para compilar presentaciones .pptx desde JSON.",
        "inputSchema": {"type": "object", "properties": {}},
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
                    "png": icon["png"],
                    "svg": icon["svg"],
                    "note": "Acompañar siempre con el nombre oficial del servicio debajo o al lado. No usar iconos legacy/.",
                }
            )

    if not matches:
        for cat in catalog["category_icons"]:
            if q in cat["id"].lower() or q in cat["name"].lower():
                matches.append(
                    {
                        "service": cat["name"],
                        "icon_type": "category (2 colores)",
                        "icon_id": cat["id"],
                        "png": cat["png"],
                        "svg": cat["svg"],
                    }
                )

    return {
        "query": query,
        "policy": catalog["policy"]["default_system"],
        "legacy_warning": catalog["policy"]["legacy_rule"],
        "matches": matches[:20],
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


def tool_get_example_deck_json() -> dict[str, Any]:
    return {
        "render_command": "python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output dist/mi-presentacion.pptx",
        "example_json": _load_json(EXAMPLE_JSON_PATH),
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
                payload = tool_get_example_deck_json()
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
