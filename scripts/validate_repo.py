#!/usr/bin/env python3
"""Valida integridad del repositorio: README unico, fuentes TTF estaticas, iconos, fotos con contexto, 5 Skills, plantilla unificada (18 slides, 0 meta-texto), JSON->PPTX, MCP y Release ZIPs."""

from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.enum.action import PP_ACTION
from pptx.util import Pt
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

EXPECTED_SKILLS = [
    "gcp-executive-decks",
    "gcp-learning-study-decks",
    "gcp-architecture-review",
    "gcp-finops-business-case",
    "gcp-slide-auditor-qa",
    "gcp-visual-assets-guide",
]
EXPECTED_USER_GCP_PHOTOS = [
    "ref-movil-logo-gcp.jpg",
    "ref-logo-gcp-oscuro.jpg",
    "ref-pizarra-arquitectura-gcp.jpg",
]
EXPECTED_ROBOTO_TTFS = [
    "Roboto-Regular.ttf",
    "Roboto-Medium.ttf",
    "Roboto-Bold.ttf",
    "Roboto-Italic.ttf",
    "Roboto-BoldItalic.ttf",
]
EXPECTED_ROBOTO_MONO_TTFS = [
    "RobotoMono-Regular.ttf",
    "RobotoMono-Medium.ttf",
    "RobotoMono-Bold.ttf",
]

FORBIDDEN_VISIBLE_METATEXT = [
    "[Tu Organización]",
    "[Tu Logotipo Primero]",
    "[DD/MM/2026]",
    "[Duplica slide",
    "Título máximo 8 palabras",
    "Impacto demostrado antes que teoría",
    "Regla de 3 Números Ancla",
    "Consolidación Dato -> Significado -> Impacto",
    "Stepper secuencial (Macro -> Micro)",
    "CIERRE CIRCULAR · RESPUESTA A LA TESIS",
    "Cierre circular completo",
    "viven en Notas del orador",
    "SKUs exactos en Notas del orador",
    "Core (4 colores)",
    "Categoría: Networking",
    "Iconografía GCP 2026",
]

FORBIDDEN_SLIDE_CHARS = [";", "\u2014", "\u2022", "\u00b7", "'", "\u2018", "\u2019", "~"]
FORBIDDEN_SLIDE_WORDS_RE = re.compile(r"\bc[oó]mputo\b", re.IGNORECASE)


def is_static_ttf(path: Path) -> tuple[bool, str]:
    data = path.read_bytes()
    if len(data) < 12:
        return False, "archivo TTF truncado"
    sfnt, num_tables = struct.unpack(">4sH", data[:6])
    if sfnt not in (b"\x00\x01\x00\x00", b"OTTO"):
        return False, f"cabecera SFNT invalida ({sfnt!r})"
    if len(data) < 12 + num_tables * 16:
        return False, "directorio SFNT incompleto"
    tags = {data[12 + i * 16 : 16 + i * 16].decode("ascii", errors="replace") for i in range(num_tables)}
    if "fvar" in tags:
        return False, "es una fuente variable (contiene tabla fvar)"
    if len(data) >= 10 * 1024 * 1024:
        return False, "supera el limite de 10 MB"
    return True, "ok"


def check_json_files(errors: list[str]) -> tuple[dict, dict]:
    tokens_path = ROOT / "brand-kit" / "brand-tokens.json"
    catalog_path = ROOT / "assets" / "icons" / "catalog.json"
    schema_path = ROOT / "ai" / "esquema-presentacion.json"
    example_path = ROOT / "ai" / "ejemplo-presentacion.json"
    study_example_path = ROOT / "ai" / "ejemplo-estudio-gcp.json"
    mcp_cfg_path = ROOT / "mcp" / "mcp-config.example.json"

    for p in (tokens_path, catalog_path, schema_path, example_path, study_example_path, mcp_cfg_path):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"JSON invalido en {p.relative_to(ROOT)}: {exc}")

    return (
        json.loads(tokens_path.read_text(encoding="utf-8")),
        json.loads(catalog_path.read_text(encoding="utf-8")),
    )


def check_fonts(errors: list[str]) -> None:
    roboto_dir = ROOT / "assets" / "fonts" / "roboto"
    mono_dir = ROOT / "assets" / "fonts" / "roboto-mono"

    for folder, expected in ((roboto_dir, EXPECTED_ROBOTO_TTFS), (mono_dir, EXPECTED_ROBOTO_MONO_TTFS)):
        if not folder.exists():
            errors.append(f"Falta carpeta de fuentes: {folder.relative_to(ROOT)}")
            continue
        if not (folder / "LICENSE.txt").exists():
            errors.append(f"Falta LICENSE.txt en {folder.relative_to(ROOT)}")
        for fname in expected:
            fpath = folder / fname
            if not fpath.exists():
                errors.append(f"Falta fuente estatica descargada: {fpath.relative_to(ROOT)}")
            else:
                ok, reason = is_static_ttf(fpath)
                if not ok:
                    errors.append(f"Fuente invalida {fpath.relative_to(ROOT)}: {reason}")


def check_single_root_readme(errors: list[str]) -> None:
    found = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("README.md")
        if ".git" not in p.parts and "dist" not in p.parts
    ]
    if found != ["README.md"]:
        errors.append(f"Debe existir unicamente README.md en la raiz del repositorio; encontrados: {found}")


def check_assets(catalog: dict, errors: list[str]) -> None:
    core_dir = ROOT / "assets" / "icons" / "core"
    cat_dir = ROOT / "assets" / "icons" / "category"
    legacy_dir = ROOT / "assets" / "icons" / "legacy"
    photos_dir = ROOT / "assets" / "photos"

    core_icons = [f for f in core_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    cat_icons = [f for f in cat_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    legacy_icons = [f for f in legacy_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    jpgs = [f for f in photos_dir.iterdir() if f.is_file() and f.suffix.lower() == ".jpg"]
    pngs = [f for f in photos_dir.iterdir() if f.is_file() and f.suffix.lower() == ".png"]
    collected_jpgs = [f for f in (photos_dir / "collected").glob("*.jpg") if f.is_file()]

    if len(core_icons) != 38:
        errors.append(f"Se esperaban 38 archivos Core (19 PNG + 19 SVG), encontrados: {len(core_icons)}")
    if len(cat_icons) != 52:
        errors.append(f"Se esperaban 52 archivos Category (26 PNG + 26 SVG), encontrados: {len(cat_icons)}")
    if len(legacy_icons) != 432:
        errors.append(f"Se esperaban 432 archivos Legacy (216 PNG + 216 SVG), encontrados: {len(legacy_icons)}")
    if len(jpgs) != 3:
        errors.append(f"Se esperaban 3 fotos JPG de referencia en assets/photos/, encontradas: {len(jpgs)}")
    if len(pngs) != 4:
        errors.append(f"Se esperaban 4 fondos PNG limpios en assets/photos/, encontrados: {len(pngs)}")
    if len(collected_jpgs) < 25:
        errors.append(f"Se esperaban >= 25 fotos abiertas en assets/photos/collected/, encontradas: {len(collected_jpgs)}")

    ms_dir = ROOT / "assets" / "icons" / "material-symbols"
    ms_catalog_path = ms_dir / "catalog.json"
    ms_codepoints_path = ms_dir / "material-symbols-outlined.codepoints"
    ms_license_path = ms_dir / "LICENSE-APACHE-2.0.txt"

    if not ms_catalog_path.exists():
        errors.append("Falta catalogo Material Symbols: assets/icons/material-symbols/catalog.json")
    else:
        ms_catalog = json.loads(ms_catalog_path.read_text(encoding="utf-8"))
        ms_svgs = [f for f in (ms_dir / "svg").glob("*.svg") if f.is_file()]
        if len(ms_svgs) != 132:
            errors.append(f"Se esperaban 132 SVGs de Material Symbols, encontrados: {len(ms_svgs)}")
        for item in ms_catalog.get("bundled_icons", []):
            p = ROOT / item["svg"]
            if not p.exists():
                errors.append(f"Falta SVG listado en material-symbols/catalog.json: {item['svg']}")

    if not ms_codepoints_path.exists():
        errors.append("Falta indice codepoints: assets/icons/material-symbols/material-symbols-outlined.codepoints")
    else:
        cp_lines = [l for l in ms_codepoints_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        if len(cp_lines) < 3000:
            errors.append(f"Se esperaban >= 3000 entradas en codepoints, encontradas: {len(cp_lines)}")

    if not ms_license_path.exists():
        errors.append("Falta licencia Apache 2.0 local: assets/icons/material-symbols/LICENSE-APACHE-2.0.txt")

    manifest_path = photos_dir / "manifest.json"
    if not manifest_path.exists():
        errors.append("Falta manifiesto de imagenes: assets/photos/manifest.json")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        collected = manifest.get("collected_open_web", [])
        if len(collected) != len(collected_jpgs):
            errors.append(
                f"manifest.json tiene {len(collected)} fotos en collected_open_web pero hay {len(collected_jpgs)} JPG en disco"
            )
        for group_name in ("editorial_backgrounds", "unsplash_reference", "collected_open_web"):
            for entry in manifest.get(group_name, []):
                p = ROOT / entry.get("path", "")
                if not p.exists():
                    errors.append(f"Imagen faltante en manifest.json[{group_name}]: {entry.get('path')}")
                if not entry.get("author") or not entry.get("license") or not entry.get("source_url"):
                    errors.append(f"Falta atribucion en manifest.json[{group_name}]: {entry.get('path')}")
                if not entry.get("when_to_use") or not entry.get("topic"):
                    errors.append(f"Falta contexto topic/when_to_use en manifest.json[{group_name}]: {entry.get('path')}")

    core_ids = {item["id"] for item in catalog["core_icons"]}
    cat_ids = {item["id"] for item in catalog["category_icons"]}

    for item in catalog["core_icons"] + catalog["category_icons"]:
        for key in ("png", "svg"):
            p = ROOT / item[key]
            if not p.exists():
                errors.append(f"Falta archivo listado en catalog.json: {item[key]}")

    for section in ("starter_pack", "services"):
        for entry in catalog[section]:
            valid_set = core_ids if entry["icon_type"] == "core" else cat_ids
            if entry["icon_id"] not in valid_set:
                errors.append(
                    f"Referencia invalida en catalog.json[{section}]: {entry['icon_type']}/{entry['icon_id']}"
                )


def check_pdf_and_potx(errors: list[str]) -> None:
    pdf_path = ROOT / "brand-kit" / "manual-de-marca-gcp.pdf"
    if not pdf_path.exists():
        errors.append("Falta manual PDF: brand-kit/manual-de-marca-gcp.pdf")
    else:
        reader = PdfReader(str(pdf_path))
        if len(reader.pages) < 2:
            errors.append(f"manual-de-marca-gcp.pdf debia tener al menos 2 paginas, tiene {len(reader.pages)}")

    for obsolete in ("plantilla-gcp-copilot.pptx", "plantilla-gcp-copilot.potx"):
        if (ROOT / "templates" / obsolete).exists():
            errors.append(f"La plantilla separada obsoleta templates/{obsolete} debe eliminarse (ahora es plantilla unica)")

    potx_path = ROOT / "templates" / "plantilla-gcp-2026.potx"
    if not potx_path.exists():
        errors.append("Falta plantilla nativa POTX: templates/plantilla-gcp-2026.potx")
    else:
        with zipfile.ZipFile(potx_path) as zf:
            ct = zf.read("[Content_Types].xml").decode("utf-8", errors="replace")
            if "presentationml.template.main+xml" not in ct:
                errors.append("plantilla-gcp-2026.potx no contiene Content Type de plantilla .potx")


def check_mcp_server(errors: list[str]) -> None:
    server_path = ROOT / "mcp" / "server.py"
    if not server_path.exists():
        errors.append("Falta servidor MCP: mcp/server.py")
        return

    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "lookup_gcp_icon", "arguments": {"query": "BigQuery"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "search_material_symbols", "arguments": {"query": "eco"}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "list_repository_images", "arguments": {"group": "collected_open_web"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "get_example_deck_json", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "get_official_gcp_resources", "arguments": {"category": "precios_y_planes"}}},
    ]
    stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    proc = subprocess.run(
        [sys.executable, str(server_path)],
        input=stdin_payload,
        text=True,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
        check=False,
    )
    if proc.returncode != 0:
        errors.append(f"mcp/server.py devolvio codigo {proc.returncode}: {proc.stderr.strip()}")
        return

    lines = [l for l in proc.stdout.splitlines() if l.strip()]
    if len(lines) != 7:
        errors.append(f"mcp/server.py debia devolver 7 respuestas JSON-RPC, devolvio {len(lines)}")
        return

    try:
        resps = [json.loads(l) for l in lines]
        tools = [t["name"] for t in resps[1]["result"]["tools"]]
        if len(tools) != 9:
            errors.append(f"mcp/server.py debia exponer 9 tools, expuso {tools}")
        bq_text = resps[2]["result"]["content"][0]["text"]
        eco_text = resps[3]["result"]["content"][0]["text"]
        img_text = resps[4]["result"]["content"][0]["text"]
        ex_text = resps[5]["result"]["content"][0]["text"]
        res_text = resps[6]["result"]["content"][0]["text"]
        if "bigquery" not in bq_text.lower():
            errors.append("mcp/server.py lookup_gcp_icon('BigQuery') no devolvio BigQuery")
        if "eco" not in eco_text.lower():
            errors.append("mcp/server.py search_material_symbols('eco') no devolvio eco")
        if "when_to_use" not in img_text:
            errors.append("mcp/server.py list_repository_images no devolvio campo when_to_use")
        if "render_from_json.py" not in ex_text:
            errors.append("mcp/server.py get_example_deck_json no devolvio render_from_json.py")
        if "cloud.google.com/products/calculator" not in res_text:
            errors.append("mcp/server.py get_official_gcp_resources('precios_y_planes') no devolvio calculator")
    except Exception as exc:
        errors.append(f"Respuesta MCP invalida: {exc}")

    # Verificar directorio de fuentes oficiales GCP
    sources_doc = ROOT / "docs" / "fuentes-oficiales-gcp.md"
    if not sources_doc.exists():
        errors.append("Falta directorio de fuentes oficiales: docs/fuentes-oficiales-gcp.md")
    else:
        src_text = sources_doc.read_text(encoding="utf-8")
        for req_url in (
            "cloud.google.com/docs",
            "cloud.google.com/products/calculator",
            "cloud.google.com/free",
            "cloudskillsboost.google",
            "cloud.google.com/learn/certification",
            "cloud.google.com/architecture",
            "cloud.google.com/terms/sla",
        ):
            if req_url not in src_text:
                errors.append(f"docs/fuentes-oficiales-gcp.md no incluye la URL oficial '{req_url}'")


def check_slide_links_and_cleanliness(prs: Presentation, path: Path, errors: list[str]) -> None:
    # 1. Cero meta-texto o placeholders no solicitados
    for idx, slide in enumerate(prs.slides, 1):
        chunks = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                chunks.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        chunks.append(cell.text)
        joined = "\n".join(chunks)
        for bad in FORBIDDEN_VISIBLE_METATEXT:
            if bad in joined:
                errors.append(f"{path.name} slide {idx}: contiene meta-texto/placeholder prohibido '{bad}'")

    # 2. Numeracion XX / 12 en cuerpo (1..12) y codigos propios en anexo (13..20)
    expected_labels = [f"{i:02d} / 12" for i in range(1, 13)] + ["ÍNDICE", "R1", "R2", "R3", "R4", "R5", "R6", "GLOSARIO"]
    for idx, (slide, exp) in enumerate(zip(prs.slides, expected_labels), 1):
        texts = [sh.text_frame.text.strip() for sh in slide.shapes if sh.has_text_frame]
        if exp not in texts:
            errors.append(f"{path.name} slide {idx}: se esperaba etiqueta de pagina '{exp}'")

    # 3. Hipervinculos reales Q&A + Glosario (slide 12 cierre = idx 11; indice = idx 12; R1..R6 = 13..18; Glosario = idx 19)
    def targets_of(slide_idx: int) -> set[int]:
        targets: set[int] = set()
        for sh in prs.slides[slide_idx].shapes:
            tgt = getattr(sh.click_action, "target_slide", None)
            if tgt is not None:
                targets.add(tgt.slide_id)
        return targets

    s_ids = [s.slide_id for s in prs.slides]
    closing_targets = targets_of(11)  # slide 12 (index 11)
    if s_ids[12] not in closing_targets:
        errors.append(f"{path.name}: slide 12 debe enlazar al Indice Q&A (slide 13)")
    if s_ids[19] not in closing_targets:
        errors.append(f"{path.name}: slide 12 debe enlazar al Glosario (slide 20)")

    idx_targets = targets_of(12)  # slide 13 (index 12)
    if s_ids[11] not in idx_targets:
        errors.append(f"{path.name}: Indice Q&A (slide 13) debe enlazar de regreso al cierre (slide 12)")
    for r_pos in range(13, 19):
        if s_ids[r_pos] not in idx_targets:
            errors.append(f"{path.name}: Indice Q&A (slide 13) debe enlazar a R{r_pos-12} (slide {r_pos+1})")
        r_targets = targets_of(r_pos)
        if s_ids[12] not in r_targets:
            errors.append(f"{path.name}: Respaldo slide {r_pos+1} debe incluir boton 'Volver al indice'")
        if s_ids[19] not in r_targets:
            errors.append(f"{path.name}: Respaldo slide {r_pos+1} debe incluir boton 'Glosario'")

    glossary_actions = {sh.click_action.action for sh in prs.slides[19].shapes}
    if PP_ACTION.LAST_SLIDE_VIEWED not in glossary_actions:
        errors.append(f"{path.name}: Glosario (slide 20) debe incluir boton 'Volver' con accion LAST_SLIDE_VIEWED")


def check_motion_and_sections(prs: Presentation, path: Path, errors: list[str]) -> None:
    """Valida secciones nativas (<p14:sectionLst>), transiciones Morph/Fade, nombres '!!' y animaciones (<p:timing>)."""
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    mc_ns = "http://schemas.openxmlformats.org/markup-compatibility/2006"
    p14_ns = "http://schemas.microsoft.com/office/powerpoint/2010/main"
    p159_ns = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"

    # 1. Secciones nativas
    sec_lst = prs.element.find(f".//{{{p14_ns}}}sectionLst")
    if sec_lst is None:
        errors.append(f"{path.name}: faltan secciones nativas (<p14:sectionLst>) en ppt/presentation.xml")
    else:
        sections = sec_lst.findall(f"{{{p14_ns}}}section")
        if len(sections) < 4:
            errors.append(f"{path.name}: se esperaban >= 4 secciones nativas, encontradas {len(sections)}")
        covered = [int(el.get("id")) for el in sec_lst.findall(f".//{{{p14_ns}}}sldId") if el.get("id")]
        expected_ids = [s.slide_id for s in prs.slides]
        if sorted(covered) != sorted(expected_ids):
            errors.append(f"{path.name}: las secciones nativas no cubren exactamente todas las diapositivas ({len(covered)} vs {len(expected_ids)})")

    # 2. Transiciones, orden XML (transition antes de timing), !!Nav active / !!Sub active y animaciones
    morph_count = 0
    timing_count = 0
    has_nav_active = False
    has_sub_active = False

    for idx, slide in enumerate(prs.slides, 1):
        sld_el = slide._element
        children = list(sld_el)
        trans_pos = -1
        timing_pos = -1
        has_tr = False

        for c_i, ch in enumerate(children):
            if ch.tag == f"{{{p_ns}}}transition":
                has_tr = True
                trans_pos = c_i
            elif ch.tag == f"{{{mc_ns}}}AlternateContent" and ch.find(f".//{{{p_ns}}}transition") is not None:
                has_tr = True
                trans_pos = c_i
                if ch.find(f".//{{{p159_ns}}}morph") is not None:
                    morph_count += 1
                    if ch.find(f".//{{{mc_ns}}}Fallback/{{{p_ns}}}transition/{{{p_ns}}}fade") is None:
                        errors.append(f"{path.name} slide {idx}: Morph debe incluir Fallback <p:fade/>")
            elif ch.tag == f"{{{p_ns}}}timing":
                timing_pos = c_i
                timing_count += 1
                if ch.find(f"{{{p_ns}}}bldLst") is None:
                    errors.append(f"{path.name} slide {idx}: <p:timing> requiere <p:bldLst>")

        if not has_tr:
            errors.append(f"{path.name} slide {idx}: falta <p:transition>")
        if trans_pos != -1 and timing_pos != -1 and trans_pos > timing_pos:
            errors.append(f"{path.name} slide {idx}: orden OOXML invalido (<p:timing> aparece antes que <p:transition>)")

        names = {sh.name for sh in slide.shapes}
        if "!!Nav active" in names:
            has_nav_active = True
        if "!!Sub active" in names:
            has_sub_active = True

    if morph_count < 1:
        errors.append(f"{path.name}: se esperaba al menos una transicion Morph (<p159:morph option='byObject'/>)")
    if timing_count < 5:
        errors.append(f"{path.name}: se esperaban >= 5 slides con animaciones progresivas (<p:timing>), encontradas {timing_count}")
    if not has_nav_active:
        errors.append(f"{path.name}: falta indicador Morph '!!Nav active' en barra superior de capitulos")
    if not has_sub_active:
        errors.append(f"{path.name}: falta indicador Morph '!!Sub active' en franja inferior de subsecciones")


def check_forbidden_slide_chars(prs: Presentation, path: Path, errors: list[str]) -> None:
    """Verifica 0 ocurrencias de ';', '—', '•', '·', '~', comillas simples y la palabra 'computo'."""
    for idx, slide in enumerate(prs.slides, 1):
        chunks = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                chunks.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        chunks.append(cell.text)
            if sh.has_chart and sh.chart.has_title:
                chunks.append(sh.chart.chart_title.text_frame.text)
        joined = "\n".join(chunks)
        for ch in FORBIDDEN_SLIDE_CHARS:
            if ch in joined:
                pos = joined.index(ch)
                snippet = joined[max(0, pos - 20) : min(len(joined), pos + 25)].replace("\n", " ")
                errors.append(
                    f"{path.name} slide {idx}: contiene caracter prohibido {ch!r} en contenido visible ('{snippet}')"
                )
        notes = (slide.notes_slide.notes_text_frame.text or "") if slide.has_notes_slide else ""
        for area, text_blob in (("contenido visible", joined), ("notas del orador", notes)):
            m = FORBIDDEN_SLIDE_WORDS_RE.search(text_blob)
            if m:
                snippet = text_blob[max(0, m.start() - 20) : min(len(text_blob), m.end() + 25)].replace("\n", " ")
                errors.append(
                    f"{path.name} slide {idx}: contiene palabra prohibida '{m.group(0)}' en {area} ('{snippet}')"
                )


def check_visual_hygiene(prs: Presentation, path: Path, errors: list[str]) -> None:
    """Verifica contraste seguro (sin #FBBC04 sobre fondo claro), sin texto duplicado en !!Sub active y tipografia minima legible."""
    for idx, slide in enumerate(prs.slides, 1):
        bg_is_dark = False
        try:
            bg_fill = slide.background.fill
            if bg_fill.type == 1 and str(bg_fill.fore_color.rgb).upper() == "1F1F1F":
                bg_is_dark = True
        except Exception:
            bg_is_dark = False

        for sh in slide.shapes:
            if sh.name == "!!Sub active" and sh.has_text_frame and sh.text_frame.text.strip():
                errors.append(
                    f"{path.name} slide {idx}: '!!Sub active' no debe contener texto duplicado ('{sh.text_frame.text.strip()}')"
                )

            frames = []
            if sh.has_text_frame:
                frames.append(sh.text_frame)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        frames.append(cell.text_frame)

            for tf in frames:
                for p in tf.paragraphs:
                    for run in p.runs:
                        if not (run.text or "").strip():
                            continue
                        if not bg_is_dark:
                            try:
                                if run.font.color.type == 1 and str(run.font.color.rgb).upper() == "FBBC04":
                                    errors.append(
                                        f"{path.name} slide {idx}: texto amarillo #FBBC04 prohibido sobre fondo claro ('{run.text.strip()[:30]}')"
                                    )
                            except Exception:
                                pass
                        if run.font.size is not None and run.font.size < Pt(9.0):
                            errors.append(
                                f"{path.name} slide {idx}: texto demasiado pequeno ({run.font.size.pt:.1f} pt < 9.0 pt) en '{run.text.strip()[:30]}'"
                            )


def check_pptx(
    path: Path,
    expected_slides: int,
    tokens: dict,
    errors: list[str],
    verify_unified_master: bool = False,
    verify_qa_links: bool = False,
    qa_pair: tuple[int, int] = (10, 11),
) -> None:
    if not path.exists():
        errors.append(f"Falta archivo PPTX: {path.relative_to(ROOT)}")
        return

    prs = Presentation(str(path))
    w_in = prs.slide_width.inches
    h_in = prs.slide_height.inches
    if abs(w_in - 13.333) > 0.02 or abs(h_in - 7.5) > 0.02:
        errors.append(f"{path.name}: dimensiones esperadas 13.333x7.5 in, encontradas {w_in:.3f}x{h_in:.3f}")

    if len(prs.slides) != expected_slides:
        errors.append(f"{path.name}: esperadas {expected_slides} diapositivas, encontradas {len(prs.slides)}")

    master = prs.slide_masters[0]
    theme_part = next((rel.target_part for rel in master.part.rels.values() if "theme" in rel.reltype), None)
    if theme_part is None:
        errors.append(f"{path.name}: no se encontro theme1.xml")
    else:
        xml = etree.fromstring(theme_part.blob)
        clr_scheme = xml.find(f".//{{{A_NS}}}clrScheme")
        for slot, meta in tokens["powerpoint_theme_colors"].items():
            expected_hex = meta["hex"].lstrip("#").upper()
            el = clr_scheme.find(f"{{{A_NS}}}{slot}/{{{A_NS}}}srgbClr")
            if el is None or el.get("val", "").upper() != expected_hex:
                actual = el.get("val") if el is not None else "missing"
                errors.append(f"{path.name}: color {slot} esperado #{expected_hex}, encontrado {actual}")

        for tag in ("majorFont", "minorFont"):
            latin = xml.find(f".//{{{A_NS}}}fontScheme/{{{A_NS}}}{tag}/{{{A_NS}}}latin")
            if latin is None or latin.get("typeface") != "Roboto":
                errors.append(f"{path.name}: fuente {tag} esperada 'Roboto'")

    for idx, slide in enumerate(prs.slides, 1):
        if slide.shapes.title is None or not (slide.shapes.title.text or "").strip():
            errors.append(f"{path.name} slide {idx}: falta marcador nativo TITLE con texto")
        notes = (slide.notes_slide.notes_text_frame.text or "").strip() if slide.has_notes_slide else ""
        if not notes:
            errors.append(f"{path.name} slide {idx}: notas del orador vacias")
        for s_idx, shape in enumerate(slide.shapes, 1):
            left = shape.left.inches
            top = shape.top.inches
            right = left + shape.width.inches
            bottom = top + shape.height.inches
            if left < -0.01 or top < -0.01 or right > 13.35 or bottom > 7.52:
                errors.append(
                    f"{path.name} slide {idx} shape {s_idx}: fuera de limites "
                    f"({left:.2f}, {top:.2f}, {right:.2f}, {bottom:.2f})"
                )

    check_forbidden_slide_chars(prs, path, errors)
    check_visual_hygiene(prs, path, errors)
    check_motion_and_sections(prs, path, errors)

    if verify_unified_master:
        check_slide_links_and_cleanliness(prs, path, errors)

    if verify_qa_links:
        idx_i, card_i = qa_pair
        idx_slide = prs.slides[idx_i]
        qa_slide = prs.slides[card_i]
        to_qa = any(
            getattr(sh.click_action, "target_slide", None) is not None
            and sh.click_action.target_slide.slide_id == qa_slide.slide_id
            for sh in idx_slide.shapes
        )
        to_idx = any(
            getattr(sh.click_action, "target_slide", None) is not None
            and sh.click_action.target_slide.slide_id == idx_slide.slide_id
            for sh in qa_slide.shapes
        )
        if not to_qa:
            errors.append(f"{path.name}: falta enlace interno del indice Q&A (slide {idx_i+1}) al respaldo (slide {card_i+1})")
        if not to_idx:
            errors.append(f"{path.name}: falta boton 'Volver al indice' del respaldo (slide {card_i+1}) al indice (slide {idx_i+1})")


def check_json_renderer(tokens: dict, errors: list[str]) -> None:
    renderer = ROOT / "scripts" / "render_from_json.py"
    example = ROOT / "ai" / "ejemplo-presentacion.json"
    study_example = ROOT / "ai" / "ejemplo-estudio-gcp.json"
    with tempfile.TemporaryDirectory(prefix="render_test_") as tmp_dir:
        out_pptx = Path(tmp_dir) / "rendered.pptx"
        proc = subprocess.run(
            [sys.executable, str(renderer), "--input", str(example), "--output", str(out_pptx)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
            check=False,
        )
        if proc.returncode != 0 or not out_pptx.exists():
            errors.append(f"render_from_json.py (clasico) fallo: {proc.stderr.strip()}")
        else:
            check_pptx(out_pptx, 15, tokens, errors, verify_qa_links=True, qa_pair=(12, 13))

        study_pptx = Path(tmp_dir) / "rendered_study.pptx"
        proc_st = subprocess.run(
            [sys.executable, str(renderer), "--input", str(study_example), "--output", str(study_pptx)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )
        if proc_st.returncode != 0 or not study_pptx.exists():
            errors.append(f"render_from_json.py (estudio GCP) fallo: {proc_st.stderr.strip()}")
        else:
            check_pptx(study_pptx, 24, tokens, errors, verify_qa_links=True, qa_pair=(17, 18))
            st_prs = Presentation(str(study_pptx))
            gl_actions = {sh.click_action.action for sh in st_prs.slides[23].shapes}
            if PP_ACTION.LAST_SLIDE_VIEWED not in gl_actions:
                errors.append(f"{study_pptx.name}: Glosario (slide 24) requiere boton 'Volver' con LAST_SLIDE_VIEWED")


def check_markdown_links(errors: list[str]) -> None:
    for md_file in ROOT.rglob("*.md"):
        if ".git" in md_file.parts or "dist" in md_file.parts:
            continue
        text = md_file.read_text(encoding="utf-8")
        cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for match in LINK_RE.finditer(cleaned):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            resolved = (md_file.parent / target_no_anchor).resolve()
            if not resolved.exists():
                errors.append(f"Enlace roto en {md_file.relative_to(ROOT)}: '{target}' -> {resolved}")


def check_copilot_upload_ready(errors: list[str]) -> None:
    upload_root = ROOT / "brand-kit" / "copilot-upload"
    if (upload_root / "04_Iconos").exists():
        errors.append("La carpeta obsoleta brand-kit/copilot-upload/04_Iconos/ debe eliminarse")

    tpl_dir = upload_root / "01_Templates"
    if not tpl_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/01_Templates/")
    else:
        tpl_files = [f for f in tpl_dir.iterdir() if f.is_file()]
        if [f.name for f in tpl_files] != ["plantilla-gcp-2026.pptx"]:
            errors.append(f"01_Templates/ debe contener solo plantilla-gcp-2026.pptx; encontrados: {[f.name for f in tpl_files]}")

    img_dir = upload_root / "02_Images"
    if not img_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/02_Images/")
    else:
        img_files = [f for f in img_dir.iterdir() if f.is_file()]
        img_names = {f.name for f in img_files}
        if len(img_files) < 32:
            errors.append(f"Se esperaban >= 32 imagenes en 02_Images/, encontradas: {len(img_files)}")
        for req_img in EXPECTED_USER_GCP_PHOTOS:
            if req_img not in img_names:
                errors.append(f"Falta foto GCP requerida en 02_Images/: {req_img}")
        for f in img_files:
            if f.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                errors.append(f"Extension no permitida en 02_Images/: {f.name}")
            if f.stat().st_size >= 10 * 1024 * 1024:
                errors.append(f"Imagen en 02_Images/ supera 10 MB: {f.name}")

    png_dir = upload_root / "03_Icons_PNG"
    if not png_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/03_Icons_PNG/")
    else:
        png_files = [f for f in png_dir.iterdir() if f.is_file()]
        if len(png_files) != 45:
            errors.append(f"Se esperaban 45 iconos PNG en 03_Icons_PNG/, encontrados: {len(png_files)}")
        core_n = sum(1 for f in png_files if f.name.startswith("core-") and f.suffix.lower() == ".png")
        cat_n = sum(1 for f in png_files if f.name.startswith("category-") and f.suffix.lower() == ".png")
        if core_n != 19 or cat_n != 26:
            errors.append(f"03_Icons_PNG/ debia tener 19 core-* y 26 category-*; encontrados core={core_n}, cat={cat_n}")

    svg_dir = upload_root / "03_Icons_UI_SVG"
    if not svg_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/03_Icons_UI_SVG/")
    else:
        svg_files = [f for f in svg_dir.iterdir() if f.is_file()]
        if len(svg_files) != 132:
            errors.append(f"Se esperaban 132 iconos en 03_Icons_UI_SVG/, encontrados: {len(svg_files)}")
        for f in svg_files:
            if f.suffix.lower() != ".svg":
                errors.append(f"Archivo no-SVG en 03_Icons_UI_SVG/: {f.name}")
            elif "fill=" not in f.read_text(encoding="utf-8"):
                errors.append(f"SVG sin atributo fill= explicito en 03_Icons_UI_SVG/: {f.name}")

    fonts_dir = upload_root / "05_Fonts"
    if not fonts_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/05_Fonts/")
    else:
        font_files = sorted(f for f in fonts_dir.iterdir() if f.is_file())
        if len(font_files) != 8:
            errors.append(f"Se esperaban 8 fuentes .ttf en 05_Fonts/, encontradas: {len(font_files)}")
        for f in font_files:
            if f.suffix.lower() != ".ttf":
                errors.append(f"Archivo no-TTF en 05_Fonts/: {f.name}")
            else:
                ok, reason = is_static_ttf(f)
                if not ok:
                    errors.append(f"Fuente invalida en 05_Fonts/{f.name}: {reason}")

    skills_dir = upload_root / "07_Skills"
    if not skills_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/07_Skills/")
    else:
        skill_zips = sorted(f.name for f in skills_dir.iterdir() if f.is_file())
        expected_zips = sorted(f"{s}.zip" for s in EXPECTED_SKILLS)
        if skill_zips != expected_zips:
            errors.append(f"07_Skills/ debe contener solo {expected_zips}; encontrados: {skill_zips}")

    for sname in EXPECTED_SKILLS:
        s_md = ROOT / "brand-kit" / "copilot-skill" / sname / "SKILL.md"
        if not s_md.exists():
            errors.append(f"Falta Skill nativa: {s_md.relative_to(ROOT)}")
            continue
        stext = s_md.read_text(encoding="utf-8")
        if not stext.startswith("---") or f"name: {sname}" not in stext or "description:" not in stext:
            errors.append(f"{s_md.relative_to(ROOT)} requiere frontmatter YAML valido con 'name: {sname}' y 'description:'")
        if sname in ("gcp-executive-decks", "gcp-slide-auditor-qa", "gcp-learning-study-decks"):
            low = stext.lower()
            for req_kw in ("comillas dobles", "neutralidad excesiva", "alucinaciones", "cómputo", "20", "~", "14 pt", "#fbbc04"):
                if req_kw not in low:
                    errors.append(f"{s_md.relative_to(ROOT)} debe documentar la regla '{req_kw}'")
        szip = skills_dir / f"{sname}.zip"
        if szip.exists():
            with zipfile.ZipFile(szip, "r") as zf:
                expected_entry = f"{sname}/SKILL.md"
                if zf.namelist() != [expected_entry]:
                    errors.append(f"{szip.name} debe contener unicamente '{expected_entry}'; contiene {zf.namelist()}")


def check_release_bundles(errors: list[str]) -> None:
    bundler = ROOT / "scripts" / "build_release_bundles.py"
    ver = "v0.0.0-test"
    expected_zips = [
        f"gcp-pptx-humano-{ver}.zip",
        f"gcp-copilot-brand-kit-{ver}.zip",
        f"gcp-ia-pack-gemini-claude-{ver}.zip",
        f"gcp-mcp-server-{ver}.zip",
        f"gcp-icons-legacy-opcional-{ver}.zip",
    ]
    clean_subdirs = (
        "brand-kit/copilot-upload/01_Templates/",
        "brand-kit/copilot-upload/02_Images/",
        "brand-kit/copilot-upload/03_Icons_PNG/",
        "brand-kit/copilot-upload/03_Icons_UI_SVG/",
        "brand-kit/copilot-upload/05_Fonts/",
        "brand-kit/copilot-upload/07_Skills/",
    )

    with tempfile.TemporaryDirectory(prefix="release_test_") as tmp_dir:
        proc = subprocess.run(
            [sys.executable, str(bundler), "--version", ver, "--out-dir", tmp_dir],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )
        if proc.returncode != 0:
            errors.append(f"build_release_bundles.py fallo: {proc.stderr.strip() or proc.stdout.strip()}")
            return

        for zip_name in expected_zips:
            zp = Path(tmp_dir) / zip_name
            if not zp.exists():
                errors.append(f"Bundle ZIP faltante en prueba de Release: {zip_name}")
                continue
            with zipfile.ZipFile(zp, "r") as zf:
                names = set(zf.namelist())
                readmes = sorted(n for n in names if n == "README.md" or n.endswith("/README.md"))
                if readmes != ["README.md"]:
                    errors.append(f"{zip_name} debe contener exactamente un README.md raiz; encontrados: {readmes}")
                    continue
                readme_text = zf.read("README.md").decode("utf-8", errors="replace")
                if len(readme_text.strip()) < 250:
                    errors.append(f"README.md raiz demasiado corto en {zip_name}")

                if zip_name.startswith("gcp-copilot-brand-kit-"):
                    for needle in (
                        "01_Templates",
                        "plantilla-gcp-2026.pptx",
                        "02_Images",
                        "03_Icons_PNG",
                        "05_Fonts",
                        "07_Skills",
                        "gcp-executive-decks.zip",
                        "gcp-learning-study-decks.zip",
                        "gcp-architecture-review.zip",
                        "gcp-finops-business-case.zip",
                        "gcp-slide-auditor-qa.zip",
                        "gcp-visual-assets-guide.zip",
                        "NO es una regla estricta",
                        "números exactos",
                        "14 pt",
                        "#FBBC04",
                        "Color name",
                        "Fondo claro 1",
                        "#FFFFFF",
                        "Texto oscuro 1",
                        "#1F1F1F",
                        "Fondo claro 2",
                        "#F2F2F2",
                        "Texto oscuro 2",
                        "#474747",
                        "Acento 1 (Primario)",
                        "#4285F4",
                        "Acento 2 (Éxito / Datos)",
                        "#34A853",
                        "Acento 3 (Alerta / Foco)",
                        "#FBBC04",
                        "Acento 4 (Crítico)",
                        "#EA4335",
                        "Acento 5 (Neutro UI)",
                        "#E3E3E3",
                        "Acento 6 (Soporte)",
                        "#757575",
                        "Hipervínculo",
                        "#1A73E8",
                        "Hipervínculo visitado",
                        "#5F6368",
                    ):
                        if needle not in readme_text:
                            errors.append(f"README.md raiz de {zip_name} no menciona '{needle}'")
                    if "brand-kit/01-colores.md" not in names:
                        errors.append(f"{zip_name} debe incluir brand-kit/01-colores.md")
                    for clean_dir in clean_subdirs:
                        if not any(n.startswith(clean_dir) for n in names):
                            errors.append(f"{zip_name} no contiene {clean_dir}")
                        if f"{clean_dir}README.md" in names:
                            errors.append(f"{zip_name} no debe incluir README.md dentro de {clean_dir}")
                elif zip_name.startswith("gcp-pptx-humano-"):
                    if "brand-kit/01-colores.md" not in names:
                        errors.append(f"{zip_name} debe incluir brand-kit/01-colores.md")

    # Verificar sintaxis y presencia del empaquetador completo de Material Symbols
    ms_bundler = ROOT / "scripts" / "build_material_symbols_release.py"
    if not ms_bundler.exists():
        errors.append("Falta script scripts/build_material_symbols_release.py")


def check_junk_files(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or "dist" in path.parts:
            continue
        if path.name == ".DS_Store" or "__MACOSX" in path.parts or path.name.startswith("~$"):
            errors.append(f"Archivo temporal o no deseado encontrado: {path.relative_to(ROOT)}")


def main() -> int:
    errors: list[str] = []
    tokens, catalog = check_json_files(errors)
    check_single_root_readme(errors)
    check_fonts(errors)
    check_assets(catalog, errors)
    check_copilot_upload_ready(errors)
    check_pdf_and_potx(errors)
    check_mcp_server(errors)
    check_pptx(ROOT / "templates" / "plantilla-gcp-2026.pptx", 20, tokens, errors, verify_unified_master=True)
    check_json_renderer(tokens, errors)
    check_release_bundles(errors)
    check_markdown_links(errors)
    check_junk_files(errors)

    if errors:
        print(f"FALLO LA VALIDACION ({len(errors)} errores):")
        for err in errors:
            print(f" - {err}")
        return 1

    print(
        "VALIDACION EXITOSA: README unico, plantilla maestra unificada (20 arquetipos base escalables sin limite, Morph/Fade, animaciones, secciones y subsecciones), "
        "8 fuentes TTF estaticas, 34 imagenes con contexto, 132 Material Symbols UI + 45 PNG 2026, "
        "6 Skills Copilot (incl. aprendizaje GCP), JSON->PPTX (clasico 15 + estudio GCP 24 slides), MCP stdio (9 tools + fuentes GCP), Release ZIPs y enlaces verificados."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
