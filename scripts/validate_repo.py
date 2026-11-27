#!/usr/bin/env python3
"""Valida integridad del repositorio: JSON, iconos, fotos, PDF, POTX, JSON->PPTX, MCP y PPTX."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def check_json_files(errors: list[str]) -> tuple[dict, dict]:
    tokens_path = ROOT / "brand-kit" / "brand-tokens.json"
    catalog_path = ROOT / "assets" / "icons" / "catalog.json"
    schema_path = ROOT / "ai" / "esquema-presentacion.json"
    example_path = ROOT / "ai" / "ejemplo-presentacion.json"
    mcp_cfg_path = ROOT / "mcp" / "mcp-config.example.json"

    for p in (tokens_path, catalog_path, schema_path, example_path, mcp_cfg_path):
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"JSON invalido en {p.relative_to(ROOT)}: {exc}")

    return (
        json.loads(tokens_path.read_text(encoding="utf-8")),
        json.loads(catalog_path.read_text(encoding="utf-8")),
    )


def check_assets(catalog: dict, errors: list[str]) -> None:
    core_dir = ROOT / "assets" / "icons" / "core"
    cat_dir = ROOT / "assets" / "icons" / "category"
    legacy_dir = ROOT / "assets" / "icons" / "legacy"
    photos_dir = ROOT / "assets" / "photos"
    copilot_dir = ROOT / "brand-kit" / "copilot-upload" / "04_Iconos"

    core_icons = [f for f in core_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    cat_icons = [f for f in cat_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    legacy_icons = [f for f in legacy_dir.rglob("*") if f.is_file() and f.suffix.lower() in {".png", ".svg"}]
    jpgs = [f for f in photos_dir.iterdir() if f.is_file() and f.suffix.lower() == ".jpg"]
    pngs = [f for f in photos_dir.iterdir() if f.is_file() and f.suffix.lower() == ".png"]
    copilot_icons = [f for f in copilot_dir.iterdir() if f.is_file() and f.suffix.lower() in {".png", ".svg"}]

    if len(core_icons) != 38:
        errors.append(f"Se esperaban 38 archivos Core (19 PNG + 19 SVG), encontrados: {len(core_icons)}")
    if len(cat_icons) != 52:
        errors.append(f"Se esperaban 52 archivos Category (26 PNG + 26 SVG), encontrados: {len(cat_icons)}")
    if len(legacy_icons) != 432:
        errors.append(f"Se esperaban 432 archivos Legacy (216 PNG + 216 SVG), encontrados: {len(legacy_icons)}")
    if len(jpgs) != 3:
        errors.append(f"Se esperaban 3 fotos JPG de Unsplash, encontradas: {len(jpgs)}")
    if len(pngs) != 4:
        errors.append(f"Se esperaban 4 fondos PNG limpios en assets/photos/, encontrados: {len(pngs)}")
    if not copilot_icons:
        errors.append("brand-kit/copilot-upload/04_Iconos/ esta vacia")

    ms_dir = ROOT / "assets" / "icons" / "material-symbols"
    ms_catalog_path = ms_dir / "catalog.json"
    ms_codepoints_path = ms_dir / "material-symbols-outlined.codepoints"
    ms_license_path = ms_dir / "LICENSE-APACHE-2.0.txt"

    if not ms_catalog_path.exists():
        errors.append("Falta catalogo Material Symbols: assets/icons/material-symbols/catalog.json")
    else:
        ms_catalog = json.loads(ms_catalog_path.read_text(encoding="utf-8"))
        ms_svgs = [f for f in (ms_dir / "svg").glob("*.svg") if f.is_file()]
        if len(ms_svgs) < 97:
            errors.append(f"Se esperaban al menos 97 SVGs de Material Symbols, encontrados: {len(ms_svgs)}")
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

    copilot_ms = list(copilot_dir.glob("ms-*.svg"))
    if len(copilot_ms) < 20:
        errors.append(f"Se esperaban al menos 20 archivos ms-*.svg en copilot-upload/04_Iconos/, encontrados: {len(copilot_ms)}")

    manifest_path = photos_dir / "manifest.json"
    if not manifest_path.exists():
        errors.append("Falta manifiesto de imagenes: assets/photos/manifest.json")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        collected = manifest.get("collected_open_web", [])
        if len(collected) < 4:
            errors.append(f"Se esperaban al menos 4 fotos capturadas en manifest.json, encontradas: {len(collected)}")
        for group_name in ("editorial_backgrounds", "unsplash_reference", "collected_open_web"):
            for entry in manifest.get(group_name, []):
                p = ROOT / entry.get("path", "")
                if not p.exists():
                    errors.append(f"Imagen faltante en manifest.json[{group_name}]: {entry.get('path')}")
                if not entry.get("author") or not entry.get("license") or not entry.get("source_url"):
                    errors.append(f"Falta atribucion en manifest.json[{group_name}]: {entry.get('path')}")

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

    potx_path = ROOT / "templates" / "plantilla-gcp-copilot.potx"
    if not potx_path.exists():
        errors.append("Falta plantilla nativa POTX: templates/plantilla-gcp-copilot.potx")
    else:
        with zipfile.ZipFile(potx_path) as zf:
            ct = zf.read("[Content_Types].xml").decode("utf-8", errors="replace")
            if "presentationml.template.main+xml" not in ct:
                errors.append("plantilla-gcp-copilot.potx no contiene Content Type de plantilla .potx")


def check_mcp_server(errors: list[str]) -> None:
    server_path = ROOT / "mcp" / "server.py"
    if not server_path.exists():
        errors.append("Falta servidor MCP: mcp/server.py")
        return

    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "lookup_gcp_icon", "arguments": {"query": "BigQuery"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "search_material_symbols", "arguments": {"query": "shield"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {"name": "list_repository_images", "arguments": {"group": "collected_open_web"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 6,
            "method": "tools/call",
            "params": {"name": "get_example_deck_json", "arguments": {}},
        },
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
    if len(lines) != 6:
        errors.append(f"mcp/server.py debia devolver 6 respuestas JSON-RPC, devolvio {len(lines)}")
        return

    try:
        resps = [json.loads(l) for l in lines]
        tools = [t["name"] for t in resps[1]["result"]["tools"]]
        if len(tools) != 8:
            errors.append(f"mcp/server.py debia exponer 8 tools, expuso {tools}")
        bq_text = resps[2]["result"]["content"][0]["text"]
        sh_text = resps[3]["result"]["content"][0]["text"]
        img_text = resps[4]["result"]["content"][0]["text"]
        ex_text = resps[5]["result"]["content"][0]["text"]
        if "bigquery" not in bq_text.lower():
            errors.append("mcp/server.py lookup_gcp_icon('BigQuery') no devolvio BigQuery")
        if "shield" not in sh_text.lower():
            errors.append("mcp/server.py search_material_symbols('shield') no devolvio shield")
        if "collected_open_web" not in img_text:
            errors.append("mcp/server.py list_repository_images no devolvio collected_open_web")
        if "render_from_json.py" not in ex_text:
            errors.append("mcp/server.py get_example_deck_json no devolvio render_from_json.py")
    except Exception as exc:
        errors.append(f"Respuesta MCP invalida: {exc}")


def check_pptx(
    path: Path,
    expected_slides: int,
    tokens: dict,
    errors: list[str],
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
            errors.append(f"render_from_json.py fallo: {proc.stderr.strip()}")
            return
        check_pptx(out_pptx, 13, tokens, errors, verify_qa_links=True, qa_pair=(10, 11))


def check_markdown_links(errors: list[str]) -> None:
    for md_file in ROOT.rglob("*.md"):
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
                errors.append(
                    f"Enlace roto en {md_file.relative_to(ROOT)}: '{target}' -> {resolved}"
                )


def check_copilot_upload_ready(errors: list[str]) -> None:
    upload_root = ROOT / "brand-kit" / "copilot-upload"
    skill_md = ROOT / "brand-kit" / "copilot-skill" / "gcp-executive-decks" / "SKILL.md"

    # 01_Templates/: exactamente 1 archivo (plantilla-gcp-copilot.pptx), sin .potx ni .md
    tpl_dir = upload_root / "01_Templates"
    if not tpl_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/01_Templates/")
    else:
        tpl_files = [f for f in tpl_dir.iterdir() if f.is_file()]
        if [f.name for f in tpl_files] != ["plantilla-gcp-copilot.pptx"]:
            errors.append(
                f"01_Templates/ debe contener solo plantilla-gcp-copilot.pptx; encontrados: {[f.name for f in tpl_files]}"
            )

    # 02_Images/: >= 8 imagenes limpias (.png / .jpg), sin .md/.json y < 10 MB
    img_dir = upload_root / "02_Images"
    if not img_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/02_Images/")
    else:
        img_files = [f for f in img_dir.iterdir() if f.is_file()]
        if len(img_files) < 8:
            errors.append(f"Se esperaban >= 8 imagenes en 02_Images/, encontradas: {len(img_files)}")
        for f in img_files:
            if f.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                errors.append(f"Extension no permitida en 02_Images/: {f.name}")
            if f.stat().st_size >= 10 * 1024 * 1024:
                errors.append(f"Imagen en 02_Images/ supera 10 MB: {f.name}")

    # 03_Icons_PNG/: >= 18 PNG oficiales, sin .md ni .svg
    png_dir = upload_root / "03_Icons_PNG"
    if not png_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/03_Icons_PNG/")
    else:
        png_files = [f for f in png_dir.iterdir() if f.is_file()]
        if len(png_files) < 18:
            errors.append(f"Se esperaban >= 18 iconos en 03_Icons_PNG/, encontrados: {len(png_files)}")
        bad_png = [f.name for f in png_files if f.suffix.lower() != ".png"]
        if bad_png:
            errors.append(f"Archivos no-PNG en 03_Icons_PNG/: {bad_png}")

    # 03_Icons_UI_SVG/: >= 20 SVG UI con fill= explicito y sin .md
    svg_dir = upload_root / "03_Icons_UI_SVG"
    if not svg_dir.exists():
        errors.append("Falta carpeta limpia Copilot: brand-kit/copilot-upload/03_Icons_UI_SVG/")
    else:
        svg_files = [f for f in svg_dir.iterdir() if f.is_file()]
        if len(svg_files) < 20:
            errors.append(f"Se esperaban >= 20 iconos en 03_Icons_UI_SVG/, encontrados: {len(svg_files)}")
        for f in svg_files:
            if f.suffix.lower() != ".svg":
                errors.append(f"Archivo no-SVG en 03_Icons_UI_SVG/: {f.name}")
            elif "fill=" not in f.read_text(encoding="utf-8"):
                errors.append(f"SVG sin atributo fill= explicito en 03_Icons_UI_SVG/: {f.name}")

    # Skill fuente + 07_Skills/
    if not skill_md.exists():
        errors.append("Falta Skill nativa: brand-kit/copilot-skill/gcp-executive-decks/SKILL.md")
    else:
        skill_text = skill_md.read_text(encoding="utf-8")
        if not skill_text.startswith("---") or "name: gcp-executive-decks" not in skill_text or "description:" not in skill_text:
            errors.append("SKILL.md debe comenzar con frontmatter YAML valido (name: gcp-executive-decks y description:)")

    skills_dir = upload_root / "07_Skills"
    zip_path = skills_dir / "gcp-executive-decks.zip"
    direct_md = skills_dir / "SKILL.md"
    if (skills_dir / "README.md").exists():
        errors.append("07_Skills/ no debe contener README.md para evitar errores al subir con Ctrl+A")
    if not direct_md.exists():
        errors.append("Falta 07_Skills/SKILL.md")
    if not zip_path.exists():
        errors.append("Falta 07_Skills/gcp-executive-decks.zip")
    else:
        with zipfile.ZipFile(zip_path, "r") as zf:
            if "gcp-executive-decks/SKILL.md" not in zf.namelist():
                errors.append("gcp-executive-decks.zip no contiene la ruta esperada gcp-executive-decks/SKILL.md")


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
                if "README.md" not in names:
                    errors.append(f"Falta README.md en la raiz de {zip_name}")
                    continue
                readme_text = zf.read("README.md").decode("utf-8", errors="replace")
                if len(readme_text.strip()) < 200:
                    errors.append(f"README.md raiz demasiado corto en {zip_name}")

                if zip_name.startswith("gcp-copilot-brand-kit-"):
                    for needle in ("01_Templates", "02_Images", "03_Icons_PNG", "07_Skills", "gcp-executive-decks.zip"):
                        if needle not in readme_text:
                            errors.append(f"README.md raiz de {zip_name} no menciona '{needle}'")
                    for clean_dir in clean_subdirs:
                        if f"{clean_dir}README.md" in names:
                            errors.append(f"{zip_name} no debe incluir README.md dentro de {clean_dir}")


def check_junk_files(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or "dist" in path.parts:
            continue
        if path.name == ".DS_Store" or "__MACOSX" in path.parts or path.name.startswith("~$"):
            errors.append(f"Archivo temporal o no deseado encontrado: {path.relative_to(ROOT)}")


def main() -> int:
    errors: list[str] = []
    tokens, catalog = check_json_files(errors)
    check_assets(catalog, errors)
    check_copilot_upload_ready(errors)
    check_pdf_and_potx(errors)
    check_mcp_server(errors)
    check_pptx(ROOT / "templates" / "plantilla-gcp-2026.pptx", 14, tokens, errors, verify_qa_links=True, qa_pair=(10, 11))
    check_pptx(ROOT / "templates" / "plantilla-gcp-copilot.pptx", 8, tokens, errors, verify_qa_links=False)
    check_json_renderer(tokens, errors)
    check_release_bundles(errors)
    check_markdown_links(errors)
    check_junk_files(errors)

    if errors:
        print(f"FALLO LA VALIDACION ({len(errors)} errores):")
        for err in errors:
            print(f" - {err}")
        return 1

    print("VALIDACION EXITOSA: JSON, 567 iconos/SVG, 21 imagenes, PDF, POTX, JSON->PPTX, MCP stdio (8 tools) y enlaces verificados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
