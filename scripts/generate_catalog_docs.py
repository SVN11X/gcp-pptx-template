#!/usr/bin/env python3
"""Genera docs/catalogo-iconos-2026.md y docs/catalogo-material-symbols.md desde sus catalog.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GCP_CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
GCP_OUT_PATH = ROOT / "docs" / "catalogo-iconos-2026.md"
LEGACY_OUT_PATH = ROOT / "docs" / "catalogo-iconos-legacy.md"

MS_CATALOG_PATH = ROOT / "assets" / "icons" / "material-symbols" / "catalog.json"
MS_OUT_PATH = ROOT / "docs" / "catalogo-material-symbols.md"


def generate_gcp_catalog() -> None:
    data = json.loads(GCP_CATALOG_PATH.read_text(encoding="utf-8"))
    core_map = {item["id"]: item for item in data["core_icons"]}
    cat_map = {item["id"]: item for item in data["category_icons"]}

    lines: list[str] = [
        "# Catálogo oficial de iconos de Google Cloud (Sistema 2026)",
        "",
        f"> **Fuente:** {data['source']} ([cloud.google.com/icons]({data['source_url']}))  ",
        f"> **Regla vigente:** {data['policy']['default_system']}  ",
        f"> **Iconos Legacy:** `{data['policy']['legacy_folder']}` está marcado como **deprecado desde 2026** (uso estrictamente opcional).",
        "",
        "Este documento se genera automáticamente desde [`assets/icons/catalog.json`](../assets/icons/catalog.json) mediante `python scripts/generate_catalog_docs.py`.",
        "",
        "---",
        "",
        "## 1. Paquete inicial recomendado (25+ servicios clave)",
        "",
        "| Dominio | Servicio oficial | Tipo 2026 | Icono asignado | Archivo PNG |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]

    for row in data["starter_pack"]:
        if row["icon_type"] == "core":
            icon = core_map[row["icon_id"]]
            tipo = "Core (4 colores)"
        else:
            icon = cat_map[row["icon_id"]]
            tipo = "Categoría (2 colores)"
        lines.append(
            f"| {row['domain']} | **{row['service']}** | {tipo} | {icon['name']} | `{icon['png']}` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Iconos únicos de productos Core (19 iconos a 4 colores)",
            "",
            "| ID | Producto oficial | Alias / Notas | Qué es | Cuándo usar | PNG | SVG |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )

    for icon in data["core_icons"]:
        aliases = ", ".join(icon.get("aliases", [])) or "—"
        if icon.get("note"):
            aliases = f"{aliases} ({icon['note']})"
        lines.append(
            f"| `{icon['id']}` | **{icon['name']}** | {aliases} | {icon.get('description_es', '')} | {icon.get('when_to_use', '')} | `{icon['png']}` | `{icon['svg']}` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 3. Iconos generales de Categoría (26 iconos a 2 colores)",
            "",
            "| ID | Categoría | Qué es | Cuándo usar | PNG | SVG |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )

    for icon in data["category_icons"]:
        lines.append(
            f"| `{icon['id']}` | **{icon['name']}** | {icon.get('description_es', '')} | {icon.get('when_to_use', '')} | `{icon['png']}` | `{icon['svg']}` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Mapeo completo de servicios de Google Cloud",
            "",
            "Recuerda acompañar siempre cada icono de categoría con el **nombre exacto del servicio**.",
            "",
            "| Servicio oficial | Categoría | Tipo 2026 | Icono |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )

    for svc in data["services"]:
        if svc["icon_type"] == "core":
            icon = core_map[svc["icon_id"]]
            tipo = "Core (4 colores)"
        else:
            icon = cat_map[svc["icon_id"]]
            tipo = "Categoría (2 colores)"
        lines.append(
            f"| {svc['service']} | {svc['category']} | {tipo} | `{icon['png']}` |"
        )

    legacy = data.get("legacy_semantic", {})
    if legacy.get("icons"):
        lines.extend(
            [
                "",
                "---",
                "",
                "## 5. Legacy aprobados para uso semántico",
                "",
                f"> {legacy['rule']}",
                f"> {data['policy'].get('style_group_rule', '')}",
                "",
                "| Icono | Servicio | Qué es / Función | Cuándo usar | Archivo PNG |",
                "| :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for item in legacy["icons"]:
            lines.append(
                f"| `{item['id']}` | {item['name']} | {item.get('description_es', item.get('function', ''))} | {item.get('when_to_use', '')} | `{item['png']}` |"
            )

    community = data.get("community_icons", {})
    if community.get("icons"):
        lines.extend(
            [
                "",
                "---",
                "",
                f"## 6. Iconos complementarios de comunidad e históricos (`assets/icons/community/`, {len(community['icons'])} iconos de {community.get('source', 'SVG Repo')})",
                "",
                f"> **Fuente:** [{community.get('source', 'SVG Repo')}]({community.get('source_url', 'https://www.svgrepo.com/')})  ",
                f"> **Regla:** {community['rule']}",
                "",
                "| ID | Nombre | Categoría | Qué es | Cuándo usar y aviso de marca | PNG | SVG |",
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for item in community["icons"]:
            usage = f"{item.get('when_to_use', '')} Aviso: {item.get('brand_warning', '')}".strip()
            lines.append(
                f"| `{item['id']}` | **{item['name']}** | {item.get('category', '')} | {item.get('description_es', '')} | {usage} | `{item['png']}` | `{item['svg']}` |"
            )

    legacy_arch = data.get("legacy_archive", {})
    legacy_total = len(legacy_arch.get("icons", []))
    lines.extend(
        [
            "",
            "---",
            "",
            "## 7. Catálogo completo de iconos Legacy y Créditos",
            "",
            f"El inventario completo de los **{legacy_total} iconos heredados** en `assets/icons/legacy/` (con categoría, descripción y reemplazo 2026 recomendado) se encuentra en [docs/catalogo-iconos-legacy.md](catalogo-iconos-legacy.md).",
            "",
            "Consulta los créditos completos y términos de marca en [CREDITS.md](../CREDITS.md).",
            "",
        ]
    )

    GCP_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    GCP_OUT_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Catalogo GCP generado en {GCP_OUT_PATH}")


def generate_legacy_catalog() -> None:
    data = json.loads(GCP_CATALOG_PATH.read_text(encoding="utf-8"))
    legacy_arch = data.get("legacy_archive", {})
    icons = legacy_arch.get("icons", [])
    if not icons:
        print("Aviso: legacy_archive vacio en catalog.json; se omite catalogo legacy.")
        return

    grouped: dict[str, list[dict]] = {}
    for item in icons:
        grouped.setdefault(item.get("category", "Otros"), []).append(item)

    lines: list[str] = [
        f"# Catálogo completo de iconos Legacy de Google Cloud ({len(icons)} iconos, deprecados desde 2026)",
        "",
        f"> **Fuente:** {legacy_arch.get('source', data['source'])} ([cloud.google.com/icons]({data['source_url']}))  ",
        f"> **Estado:** Deprecados desde 2026. {legacy_arch.get('rule', '')}  ",
        "> **Nota sobre SVG Repo:** 215 de estos 216 iconos coinciden con los archivos distribuidos bajo `google-cloud-solutions-icons` en SVG Repo (`svgrepo.com`); los 3 iconos nuevos de ese conjunto viven en [`assets/icons/community/`](../assets/icons/community/) y se documentan en [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md#6-iconos-complementarios-de-comunidad-e-hist%C3%B3ricos-assetsiconscommunity-3-iconos-de-svg-repo).",
        "",
        "Este documento se genera automáticamente desde [`assets/icons/catalog.json`](../assets/icons/catalog.json) mediante `python scripts/generate_catalog_docs.py`.",
        "",
        "---",
        "",
        "## Resumen por categoría",
        "",
        "| Categoría | Cantidad |",
        "| :--- | :---: |",
    ]
    for cat_name in sorted(grouped):
        lines.append(f"| {cat_name} | {len(grouped[cat_name])} |")

    for cat_name in sorted(grouped):
        items = sorted(grouped[cat_name], key=lambda x: x["id"])
        lines.extend(
            [
                "",
                "---",
                "",
                f"## {cat_name} ({len(items)})",
                "",
                "| ID | Servicio / Elemento | Qué es | Cuándo usar y reemplazo 2026 | PNG | SVG |",
                "| :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for item in items:
            lines.append(
                f"| `{item['id']}` | **{item['name']}** | {item['description_es']} | {item['when_to_use']} | `{item['png']}` | `{item['svg']}` |"
            )

    lines.extend(
        [
            "",
            "---",
            "",
            "## Créditos",
            "",
            "Consulta los créditos completos y términos de marca en [CREDITS.md](../CREDITS.md).",
            "",
        ]
    )

    LEGACY_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEGACY_OUT_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Catalogo Legacy generado en {LEGACY_OUT_PATH} ({len(icons)} iconos)")


def generate_material_symbols_catalog() -> None:
    if not MS_CATALOG_PATH.exists():
        print(f"Aviso: {MS_CATALOG_PATH} no existe aun; se omite catalogo Material Symbols.")
        return

    data = json.loads(MS_CATALOG_PATH.read_text(encoding="utf-8"))
    total_avail = data["total_available_symbols"]
    bundled = data["bundled_icons"]

    lines: list[str] = [
        "# Catálogo de Material Symbols incluidos (Actores, Dispositivos y UI)",
        "",
        f"> **Fuente:** {data['source']} ([github.com/google/material-design-icons]({data['source_url']}))  ",
        f"> **Licencia:** {data['license']} ([ver licencia local](../{data['license_file']}))  ",
        f"> **Conjunto vigente:** {data['policy']['current_set']} (en reemplazo de `{data['policy']['legacy_set']}`).  ",
        f"> **Índice completo incluido:** `{total_avail}` símbolos disponibles en [`material-symbols-outlined.codepoints`](../{data['codepoints_file']}).",
        "",
        "Este documento se genera automáticamente desde [`assets/icons/material-symbols/catalog.json`](../assets/icons/material-symbols/catalog.json) mediante `python scripts/generate_catalog_docs.py`.",
        "",
        "---",
        "",
        f"## 1. Selección curada incluida en el repositorio ({len(bundled)} SVG Outlined 48px)",
        "",
        f"> {data['policy']['usage_rule']}",
        "",
        "| Dominio | ID del símbolo | Uso recomendado en presentaciones GCP | Archivo SVG |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for item in bundled:
        lines.append(
            f"| {item['domain']} | `{item['id']}` | {item['usage_es']} | `{item['svg']}` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 2. Cómo extraer símbolos adicionales bajo demanda",
            "",
            f"El repositorio incluye el índice oficial completo de **{total_avail} símbolos** en [`assets/icons/material-symbols/material-symbols-outlined.codepoints`](../{data['codepoints_file']}). Si necesitas un icono que no esté en la selección curada de arriba:",
            "",
            "1. Busca su nombre exacto dentro de `assets/icons/material-symbols/material-symbols-outlined.codepoints` o en [fonts.google.com/icons](https://fonts.google.com/icons).",
            "2. Extráelo directamente desde el archivo ZIP descargado sin descomprimir los 4.5 GB:",
            "",
            "```bash",
            "python scripts/import_material_symbols.py --zip \"C:\\ruta\\material-design-icons-master.zip\" --icons <nombre_icono_1> <nombre_icono_2>",
            "```",
            "",
            "---",
            "",
            "## 3. Créditos",
            "",
            "Google LLC (`google/material-design-icons`), Apache License 2.0. Consulta [CREDITS.md](../CREDITS.md).",
            "",
        ]
    )

    MS_OUT_PATH.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Catalogo Material Symbols generado en {MS_OUT_PATH}")


CREDITS_PATH = ROOT / "CREDITS.md"
PHOTO_MANIFEST_PATH = ROOT / "assets" / "photos" / "manifest.json"
EXAMPLES = ("ejemplo-plantilla-ejecutiva.json", "ejemplo-presentacion.json", "ejemplo-estudio-gcp.json")
START, END = "<!-- example-assets:start -->", "<!-- example-assets:end -->"


def _walk(node, photos: set[str], symbols: set[str], products: set[tuple[str, str]]) -> None:
    if isinstance(node, dict):
        if isinstance(node.get("imagen"), str):
            photos.add(node["imagen"])
        if isinstance(node.get("icono"), str):
            symbols.add(node["icono"])
        if node.get("icon_type") and node.get("icon_id"):
            products.add((node["icon_type"], node["icon_id"]))
        for value in node.values():
            _walk(value, photos, symbols, products)
    elif isinstance(node, list):
        for value in node:
            _walk(value, photos, symbols, products)


def update_credits_assets() -> None:
    """Write in CREDITS.md where every photo and icon used by the example decks was obtained.

    Slides never show credits (they get in the way); the repository keeps them here and in
    the speaker notes of each slide with a photo.
    """
    photos: set[str] = set()
    symbols: set[str] = set()
    products: set[tuple[str, str]] = set()
    for name in EXAMPLES:
        _walk(json.loads((ROOT / "ai" / name).read_text(encoding="utf-8")), photos, symbols, products)
    manifest = json.loads(PHOTO_MANIFEST_PATH.read_text(encoding="utf-8"))
    meta = {e["path"]: e for group in manifest.values() if isinstance(group, list) for e in group if isinstance(e, dict) and "path" in e}
    lines = [
        START,
        "### Recursos usados en las presentaciones de ejemplo (generado por `scripts/generate_catalog_docs.py`)",
        "",
        "Las láminas no muestran créditos para no estorbar. Cada recurso queda registrado aquí con su origen y, en el caso de las fotos, también en las notas del orador de la lámina donde aparece.",
        "",
        "| Fotografía | Autor | Licencia | Fuente |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for path in sorted(photos):
        e = meta.get(path, {})
        lines.append(f"| `{path}` | {e.get('author', 'sin registrar')} | {e.get('license', 'sin registrar')} | {e.get('source_url', 'sin registrar')} |")
    lines += [
        "",
        f"Iconos de concepto y de capítulo (Material Symbols, Apache 2.0, descargados de [github.com/google/material-design-icons](https://github.com/google/material-design-icons) con `scripts/fetch_material_symbols.py`): {', '.join(f'`{s}`' for s in sorted(symbols))}.",
        "",
        f"Iconos de producto (Google Cloud, [cloud.google.com/icons](https://cloud.google.com/icons)): {', '.join(f'`{t}/{i}`' for t, i in sorted(products))}.",
        END,
    ]
    block = "\n".join(lines)
    text = CREDITS_PATH.read_text(encoding="utf-8")
    if START in text:
        before, rest = text.split(START, 1)
        text = before + block + rest.split(END, 1)[1]
    else:
        anchor = "## 5. Marcos de comunicación ejecutiva"
        text = text.replace(anchor, block + "\n\n---\n\n" + anchor, 1)
    CREDITS_PATH.write_text(text, encoding="utf-8", newline="\n")
    print(f"CREDITS.md actualizado: {len(photos)} fotos, {len(symbols)} Material Symbols, {len(products)} iconos de producto")


def main() -> int:
    generate_gcp_catalog()
    generate_legacy_catalog()
    generate_material_symbols_catalog()
    update_credits_assets()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
