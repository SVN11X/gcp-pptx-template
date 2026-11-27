#!/usr/bin/env python3
"""Convierte un JSON conforme a ai/esquema-presentacion.json en una presentacion .pptx GCP 2026 con Morph, animaciones y capitulos/subsecciones."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_template as bt  # noqa: E402
import pptx_motion as pm  # noqa: E402

ROOT = bt.ROOT
GCP_CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
MS_CATALOG_PATH = ROOT / "assets" / "icons" / "material-symbols" / "catalog.json"
TOKENS_PATH = ROOT / "brand-kit" / "brand-tokens.json"


def _hex_to_rgb(hex_str: str) -> RGBColor:
    clean = hex_str.strip().lstrip("#").upper()
    if len(clean) != 6:
        return bt.COLORS["blue"]
    return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _apply_motion(slide: Any, trans_cfg: dict[str, Any], kind: str, anim_steps: list[dict[str, Any]] | None = None) -> None:
    mode = trans_cfg.get("modo", "morph_y_fade")
    if mode == "morph_y_fade":
        if kind == "morph":
            pm.set_transition_morph(slide, speed="slow")
        else:
            pm.set_transition_fade(slide, speed="med")
    elif mode == "solo_fade":
        pm.set_transition_fade(slide, speed="med")

    if trans_cfg.get("animaciones_progresivas", True) and anim_steps:
        pm.set_slide_animations(slide, anim_steps)


def validate_spec(spec: dict[str, Any], gcp_catalog: dict[str, Any], ms_catalog: dict[str, Any]) -> None:
    required_top = ("titulo_presentacion", "organizacion_autora", "tesis_central", "fecha_estimacion", "diapositivas")
    for key in required_top:
        if key not in spec:
            raise ValueError(f"Falta clave obligatoria en la raíz del JSON: '{key}'")

    slides = spec["diapositivas"]
    required_slides = (
        "portada",
        "resumen_ejecutivo",
        "arquitectura",
        "comparativa",
        "seguridad",
        "finops",
        "hoja_de_ruta",
        "proximos_pasos",
    )
    for skey in required_slides:
        if skey not in slides:
            raise ValueError(f"Falta diapositiva obligatoria en 'diapositivas': '{skey}'")

    core_ids = {item["id"] for item in gcp_catalog["core_icons"]}
    cat_ids = {item["id"] for item in gcp_catalog["category_icons"]}
    ms_ids = {item["id"] for item in ms_catalog.get("bundled_icons", [])}

    for svc in slides["arquitectura"].get("servicios_2026", []):
        itype = svc.get("icon_type")
        iid = svc.get("icon_id")
        if itype == "core" and iid not in core_ids:
            raise ValueError(f"Icono core desconocido en arquitectura: '{iid}'")
        if itype == "category" and iid not in cat_ids:
            raise ValueError(f"Icono category desconocido en arquitectura: '{iid}'")
        if itype == "material_symbol" and iid not in ms_ids:
            raise ValueError(f"Icono material_symbol desconocido en arquitectura: '{iid}'")
        if itype == "legacy":
            raise ValueError(f"Los iconos legacy estan prohibidos en presentaciones nuevas: '{iid}'")

    metrics = slides["resumen_ejecutivo"].get("metricas", [])
    if not (1 <= len(metrics) <= 3):
        raise ValueError(f"resumen_ejecutivo.metricas debe tener entre 1 y 3 elementos (tiene {len(metrics)})")


def render_presentation(spec: dict[str, Any]) -> Presentation:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    gcp_catalog = json.loads(GCP_CATALOG_PATH.read_text(encoding="utf-8"))
    ms_catalog = json.loads(MS_CATALOG_PATH.read_text(encoding="utf-8"))
    validate_spec(spec, gcp_catalog, ms_catalog)

    slides_data = spec["diapositivas"]
    org = (spec.get("organizacion_autora") or "").strip()
    trans_cfg = spec.get("transiciones") or {"modo": "morph_y_fade", "animaciones_progresivas": True}
    chapters_cfg = spec.get("estructura_capitulos") or []
    ch1_cfg = chapters_cfg[0] if len(chapters_cfg) >= 1 else None
    ch2_cfg = chapters_cfg[1] if len(chapters_cfg) >= 2 else None
    has_ch1_div = bool(ch1_cfg and ch1_cfg.get("incluir_portadilla", True))
    has_ch2_div = bool(ch2_cfg and ch2_cfg.get("incluir_portadilla", True))

    qa_items = slides_data.get("anexo_qa", [])
    has_mental = bool(slides_data.get("mapa_mental"))
    has_honesty = bool(slides_data.get("alcance_y_objeciones"))
    body_total = (
        8
        + (1 if has_mental else 0)
        + (1 if has_ch1_div else 0)
        + (1 if has_ch2_div else 0)
        + (1 if has_honesty else 0)
    )
    total_pages = body_total + ((1 + len(qa_items)) if qa_items else 0)

    prs = Presentation()
    prs.slide_width = Inches(bt.SLIDE_W)
    prs.slide_height = Inches(bt.SLIDE_H)
    bt.apply_theme(prs, tokens)

    # Guardamos indices (0-based) para secciones nativas
    sec_intro: list[int] = []
    sec_ch1: list[int] = []
    sec_ch2: list[int] = []
    sec_close: list[int] = []
    sec_qa: list[int] = []

    page_num = 1

    # 1. Portada
    portada = slides_data["portada"]
    dark_cover = portada.get("fondo", "#FFFFFF").upper() == "#1F1F1F"
    s1 = prs.slides.add_slide(prs.slide_layouts[0])
    bt.set_slide_bg(s1, bt.COLORS["dark"] if dark_cover else bt.COLORS["white"])
    bt.add_top_accent_bar(s1, height=0.10)
    bt.prune_unused_placeholders(s1, {0, 1})

    if org:
        slot_a = bt.add_card(
            s1, 0.7, 0.55, 2.8, 0.62,
            fill_color=bt.COLORS["surface"] if not dark_cover else bt.COLORS["white"],
            border_color=bt.COLORS["border"],
        )
        slot_a.text_frame.paragraphs[0].text = org
        slot_a.text_frame.paragraphs[0].font.name = bt.FONT_MAIN
        slot_a.text_frame.paragraphs[0].font.size = Pt(11)
        slot_a.text_frame.paragraphs[0].font.bold = True
        slot_a.text_frame.paragraphs[0].font.color.rgb = bt.COLORS["dark"]
        slot_a.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

        slot_b = bt.add_card(s1, 3.7, 0.55, 2.4, 0.62, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        slot_b.text_frame.paragraphs[0].text = "Google Cloud"
        slot_b.text_frame.paragraphs[0].font.name = bt.FONT_MAIN
        slot_b.text_frame.paragraphs[0].font.size = Pt(11)
        slot_b.text_frame.paragraphs[0].font.bold = True
        slot_b.text_frame.paragraphs[0].font.color.rgb = bt.COLORS["gray_text"]
        slot_b.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    bt.add_textbox(
        s1, 0.7, 1.80, 9.5, 0.35, "PROPUESTA EJECUTIVA Y ARQUITECTURA CLOUD",
        12, True, bt.COLORS["yellow"] if dark_cover else bt.COLORS["blue"], bt.FONT_MONO,
    )
    bt.style_placeholder(
        s1.shapes.title, 0.7, 2.25, 11.6, 1.55, portada["titulo"],
        34, True, bt.COLORS["white"] if dark_cover else bt.COLORS["dark"],
    )
    bt.style_placeholder(
        s1.placeholders[1], 0.7, 3.95, 10.6, 0.85, portada["subtitulo"],
        16, False, bt.COLORS["border"] if dark_cover else bt.COLORS["gray_text"],
    )
    bt.add_card(
        s1, 0.7, 5.40, 11.9, 0.95,
        fill_color=RGBColor(0x2B, 0x2B, 0x2B) if dark_cover else bt.COLORS["surface"],
        border_color=bt.COLORS["border"],
    )
    cover_meta = f"{org} | {spec['fecha_estimacion']}" if org else f"Google Cloud | {spec['fecha_estimacion']}"
    bt.add_textbox(
        s1, 0.95, 5.55, 11.4, 0.65,
        cover_meta,
        13, False, bt.COLORS["border"] if dark_cover else bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE,
    )
    bt.add_footer(s1, f"{page_num:02d} / {body_total}", dark_mode=dark_cover, author_org=org or None)
    bt.set_notes(s1, f"Portada generada desde JSON. Co-branding: {org or 'neutro sin organización'}.")
    _apply_motion(s1, trans_cfg, "fade")
    sec_intro.append(len(prs.slides) - 1)
    page_num += 1

    # 2. Gancho inmediato + Tesis central
    res = slides_data["resumen_ejecutivo"]
    s2 = bt.new_content_slide(prs)
    bt.set_slide_bg(s2, bt.COLORS["white"])
    bt.add_header(s2, res["titular_hallazgo"], active_nav=0)
    bt.add_card(s2, 0.6, 1.24, 12.13, 0.88, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"], border_pt=1.5)
    bt.add_textbox(s2, 0.82, 1.30, 2.8, 0.26, "TESIS / PREGUNTA CENTRAL", 10, True, bt.COLORS["blue"], bt.FONT_MONO)
    bt.add_textbox(s2, 0.82, 1.56, 11.65, 0.48, res["tesis_central"], 14, True, bt.COLORS["dark"])

    bt.add_card(s2, 0.6, 2.26, 5.85, 2.0, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
    bt.add_textbox(s2, 0.85, 2.40, 5.35, 0.32, "Objetivo e impacto inmediato", 15, True, bt.COLORS["blue"])
    bt.add_textbox(s2, 0.85, 2.78, 5.35, 1.35, res["objetivo"], 13, False, bt.COLORS["dark"])

    bt.add_card(s2, 0.6, 4.40, 5.85, 2.08, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
    bt.add_textbox(s2, 0.85, 4.54, 5.35, 0.32, "Qué habilita para negocio e ingeniería", 15, True, bt.COLORS["dark"])
    bt.add_textbox(s2, 0.85, 4.92, 5.35, 1.42, res["impacto"], 13, False, bt.COLORS["gray_text"])

    s2_anims = []
    for idx, met in enumerate(res["metricas"]):
        y = 2.26 + idx * 1.44
        accent = _hex_to_rgb(met.get("color_hex", "#4285F4"))
        mc = bt.add_card(s2, 6.72, y, 6.01, 1.32, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        strip = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.72), Inches(y), Inches(0.12), Inches(1.32))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        mv = bt.add_textbox(s2, 7.00, y + 0.14, 2.05, 0.96, met["valor"], 26, True, accent, anchor=MSO_ANCHOR.MIDDLE)
        ml = bt.add_textbox(s2, 9.15, y + 0.14, 3.40, 0.34, met["etiqueta"], 14, True, bt.COLORS["dark"])
        mr = bt.add_textbox(
            s2, 9.15, y + 0.50, 3.40, 0.72,
            f"{met['referencia_comparativa']} ({met['veredicto']})", 11, False, bt.COLORS["gray_text"],
        )
        s2_anims.append({"shapes": [mc, strip, mv, ml, mr], "effect": "fade", "trigger": "click"})

    bt.add_micro_bar(s2, "Cifras comparadas frente a la línea base actual. Detalle de medición en Notas del orador.")
    bt.add_footer(s2, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(s2, f"DICCIONARIO TÉCNICO: {res.get('notas_diccionario', '')}")
    _apply_motion(s2, trans_cfg, "morph", s2_anims)
    sec_intro.append(len(prs.slides) - 1)
    page_num += 1

    # 3. Mapa mental opcional
    if has_mental:
        blocks = slides_data["mapa_mental"][:6]
        sm = bt.new_content_slide(prs)
        bt.set_slide_bg(sm, bt.COLORS["white"])
        bt.add_header(sm, f"{len(blocks)} preguntas clave guían esta presentación de principio a fin", active_nav=0)
        n = len(blocks)
        gap = 0.16
        w = (12.13 - gap * (n - 1)) / n
        accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"], bt.COLORS["dark"], bt.COLORS["link"]]
        sm_anims = []
        for idx, blk in enumerate(blocks):
            x = 0.6 + idx * (w + gap)
            acc = accents[idx % len(accents)]
            bc = bt.add_card(sm, x, 1.45, w, 4.75, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            badge = bt.add_card(sm, x + 0.16, 1.68, 0.54, 0.54, fill_color=acc, border_color=acc)
            bp = badge.text_frame.paragraphs[0]
            bp.text = str(blk["numero"])
            bp.font.name = bt.FONT_MAIN
            bp.font.size = Pt(18)
            bp.font.bold = True
            bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
            bp.alignment = PP_ALIGN.CENTER
            bt1 = bt.add_textbox(sm, x + 0.16, 2.42, w - 0.32, 0.48, blk["titulo_corto"], 15, True, bt.COLORS["dark"])
            bt2 = bt.add_textbox(sm, x + 0.16, 2.98, w - 0.32, 2.80, blk["subtitulo_cotidiano"], 13, False, bt.COLORS["gray_text"])
            sm_anims.append({"shapes": [bc, badge, bt1, bt2], "effect": "fade", "trigger": "click"})
        bt.add_micro_bar(sm, "Estructura pensada para alinear decisiones de negocio e ingeniería.")
        bt.add_footer(sm, f"{page_num:02d} / {body_total}", author_org=org or None)
        bt.set_notes(sm, "Mapa mental generado desde JSON.")
        _apply_motion(sm, trans_cfg, "morph", sm_anims)
        sec_intro.append(len(prs.slides) - 1)
        page_num += 1

    # Portadilla Capítulo 01 opcional
    ch1_subs = ch1_cfg["subsecciones"] if ch1_cfg else bt.SUBSECTIONS_CH1
    if has_ch1_div:
        subs_pairs = [(s, "Subsección del capítulo") for s in ch1_subs[:3]]
        bt.build_chapter_divider(
            prs,
            chapter_idx=1,
            chapter_num=ch1_cfg["numero"],
            chapter_title=ch1_cfg["titulo"],
            chapter_subtitle=ch1_cfg["subtitulo"],
            subsections=subs_pairs,
            page_num=page_num,
        )
        # Ajustar etiqueta de página al total dinámico del JSON
        for sh in prs.slides[-1].shapes:
            if sh.name == "Footer page" and sh.has_text_frame:
                sh.text_frame.paragraphs[0].runs[0].text = f"{page_num:02d} / {body_total}"
        sec_ch1.append(len(prs.slides) - 1)
        page_num += 1

    # 4. Arquitectura de referencia
    arq = slides_data["arquitectura"]
    sa = bt.new_content_slide(prs)
    bt.set_slide_bg(sa, bt.COLORS["white"])
    bt.add_header(sa, arq["titular_hallazgo"], active_nav=1)
    bt.add_card(sa, 0.6, 1.24, 8.15, 5.26, fill_color=bt.COLORS["zone_project"], border_color=bt.COLORS["border"])
    bt.add_textbox(sa, 0.80, 1.33, 7.8, 0.28, "Proyecto Google Cloud | Flujo de entrada, ejecución y datos", 10, True, bt.COLORS["gray_text"], bt.FONT_MONO)

    zones_order: list[str] = []
    zones_map: dict[str, list[dict[str, Any]]] = {}
    for svc in arq["servicios_2026"]:
        z = svc["zona"]
        if z not in zones_map:
            zones_order.append(z)
            zones_map[z] = []
        zones_map[z].append(svc)

    zones_order = zones_order[:3]
    z_fills = [bt.COLORS["zone_vpc"], bt.COLORS["zone_group"], bt.COLORS["zone_pod"]]
    n_z = max(1, len(zones_order))
    z_w = 2.25 if n_z == 3 else (3.65 if n_z == 2 else 7.6)
    z_gap = 0.45 if n_z > 1 else 0.0
    zone_groups: list[list[Any]] = []
    arrows: list[Any] = []
    for z_idx, z_name in enumerate(zones_order):
        zx = 0.82 + z_idx * (z_w + z_gap)
        z_shapes: list[Any] = [
            bt.add_card(sa, zx, 1.72, z_w, 4.58, fill_color=z_fills[z_idx % len(z_fills)], border_color=bt.COLORS["border"]),
            bt.add_textbox(sa, zx + 0.08, 1.80, z_w - 0.16, 0.30, z_name, 11, True, bt.COLORS["dark"], align=PP_ALIGN.CENTER),
        ]
        for s_idx, svc in enumerate(zones_map[z_name][:2]):
            sy = 2.22 + s_idx * 2.02
            tile_x = zx + (z_w - 1.44) / 2.0
            itype = svc["icon_type"]
            iid = svc["icon_id"]
            if itype in ("core", "category"):
                z_shapes.extend(bt.add_icon_tile(sa, bt.icon_png(gcp_catalog, itype, iid), tile_x, sy, 1.44, svc["servicio"], svc.get("rol_corto") or "Servicio gestionado"))
            else:
                z_shapes.append(bt.add_card(sa, tile_x, sy, 1.44, 1.78, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"]))
                z_shapes.append(bt.add_textbox(sa, tile_x + 0.08, sy + 0.55, 1.28, 0.45, svc["servicio"], 11, True, bt.COLORS["dark"], align=PP_ALIGN.CENTER))
                z_shapes.append(bt.add_textbox(sa, tile_x + 0.08, sy + 1.05, 1.28, 0.30, f"ms:{iid}", 9, False, bt.COLORS["tech_gray"], bt.FONT_MONO, align=PP_ALIGN.CENTER))
        zone_groups.append(z_shapes)
        if z_idx < n_z - 1:
            arr = sa.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(zx + z_w + 0.07), Inches(3.75), Inches(0.30), Inches(0.24))
            arr.fill.solid()
            arr.fill.fore_color.rgb = bt.COLORS["blue"]
            arr.line.fill.background()
            arrows.append(arr)

    bt.add_card(sa, 9.0, 1.24, 3.73, 5.26, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
    bt.add_textbox(sa, 9.24, 1.40, 3.25, 0.36, "Flujo en lenguaje simple", 15, True, bt.COLORS["dark"])
    flow_cards: list[list[Any]] = []
    for idx, pt_txt in enumerate(arq["puntos_flujo"][:3]):
        y = 1.92 + idx * 1.46
        fc = bt.add_card(sa, 9.22, y, 3.28, 1.28, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
        ft = bt.add_textbox(sa, 9.36, y + 0.12, 3.00, 1.04, pt_txt, 11, False, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
        flow_cards.append([fc, ft])

    siglas = " | ".join(arq.get("glosario_siglas", []))
    micro_arq = arq.get("micro_justificacion", "")
    if siglas:
        micro_arq = f"{micro_arq} | Siglas: {siglas}"
    bt.add_micro_bar(sa, micro_arq, kind="why")
    if ch1_cfg:
        bt.add_subsection_nav_footer(sa, f"Cap. {ch1_cfg['numero']} | {ch1_cfg['titulo']}", ch1_subs, active_idx=0, page_label=f"{page_num:02d} / {body_total}")
    else:
        bt.add_footer(sa, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(sa, f"DICCIONARIO ARQUITECTURA: {arq.get('notas_diccionario', '')}")

    sa_anims: list[dict[str, Any]] = []
    for z_idx, z_shapes in enumerate(zone_groups):
        if z_idx > 0 and z_idx - 1 < len(arrows):
            sa_anims.append({"shapes": [arrows[z_idx - 1]], "effect": "wipe_right", "trigger": "click"})
        extra = flow_cards[z_idx] if z_idx < len(flow_cards) else []
        sa_anims.append({"shapes": z_shapes + extra, "effect": "fade", "trigger": "after" if z_idx == 0 else "click"})
    _apply_motion(sa, trans_cfg, "morph", sa_anims)
    sec_ch1.append(len(prs.slides) - 1)
    page_num += 1

    # 5. Comparativa Actual vs GCP
    comp = slides_data["comparativa"]
    sc = bt.new_content_slide(prs)
    bt.set_slide_bg(sc, bt.COLORS["white"])
    bt.add_header(sc, comp["titular_hallazgo"], active_nav=1)
    bt.add_card(sc, 0.6, 1.26, 5.9, 0.52, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
    bt.add_textbox(sc, 0.85, 1.34, 5.4, 0.36, "Situación actual", 14, True, bt.COLORS["gray_text"])
    bt.add_card(sc, 6.83, 1.26, 5.9, 0.52, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"])
    bt.add_textbox(sc, 7.08, 1.34, 5.4, 0.36, "Propuesta Google Cloud", 14, True, bt.COLORS["blue"])

    sc_anims = []
    for idx, row in enumerate(comp["filas"][:4]):
        y = 1.92 + idx * 1.13
        bt.add_card(sc, 0.6, y, 5.9, 0.98, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        bt.add_textbox(sc, 0.82, y + 0.10, 5.45, 0.28, row["criterio"], 12, True, bt.COLORS["dark"])
        bt.add_textbox(sc, 0.82, y + 0.40, 5.45, 0.48, row["actual"], 12, False, bt.COLORS["gray_text"])

        rc = bt.add_card(sc, 6.83, y, 5.9, 0.98, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        rt = bt.add_textbox(sc, 7.05, y + 0.10, 3.25, 0.28, f"{row['criterio']} en GCP", 12, True, bt.COLORS["green"])
        badge = bt.add_card(sc, 10.38, y + 0.08, 2.20, 0.28, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
        bp = badge.text_frame.paragraphs[0]
        bp.text = row["veredicto"]
        bp.font.name = bt.FONT_MONO
        bp.font.size = Pt(8)
        bp.font.bold = True
        bp.font.color.rgb = bt.COLORS["green"]
        bp.alignment = PP_ALIGN.CENTER
        rg = bt.add_textbox(sc, 7.05, y + 0.42, 5.45, 0.46, row["gcp"], 12, False, bt.COLORS["dark"])
        sc_anims.append({"shapes": [rc, rt, badge, rg], "effect": "fade", "trigger": "click"})

    bt.add_micro_bar(sc, "Cada criterio compara la operación actual frente al objetivo en Google Cloud.")
    if ch1_cfg:
        bt.add_subsection_nav_footer(sc, f"Cap. {ch1_cfg['numero']} | {ch1_cfg['titulo']}", ch1_subs, active_idx=1, page_label=f"{page_num:02d} / {body_total}")
    else:
        bt.add_footer(sc, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(sc, f"DICCIONARIO COMPARATIVA: {comp.get('notas_diccionario', '')}")
    _apply_motion(sc, trans_cfg, "morph", sc_anims)
    sec_ch1.append(len(prs.slides) - 1)
    page_num += 1

    # 6. Seguridad y Gobernanza
    seg = slides_data["seguridad"]
    ss = bt.new_content_slide(prs)
    bt.set_slide_bg(ss, bt.COLORS["white"])
    bt.add_header(ss, seg["titular_hallazgo"], active_nav=1)
    sec_icons = [
        bt.icon_png(gcp_catalog, "category", "security-identity"),
        bt.icon_png(gcp_catalog, "category", "networking"),
        bt.icon_png(gcp_catalog, "core", "security-command-center"),
        bt.icon_png(gcp_catalog, "category", "observability"),
    ]
    sec_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"]]
    coords = [(0.6, 1.24), (6.83, 1.24), (0.6, 3.92), (6.83, 3.92)]
    ss_anims = []
    for idx, blk in enumerate(seg["bloques"][:4]):
        x, y = coords[idx]
        accent = sec_accents[idx]
        c = bt.add_card(ss, x, y, 5.9, 2.52, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        bar = ss.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
        pic = ss.shapes.add_picture(str(sec_icons[idx]), Inches(x + 0.24), Inches(y + 0.24), width=Inches(0.60))
        pt = bt.add_textbox(ss, x + 1.00, y + 0.30, 4.65, 0.40, blk["pilar"], 16, True, bt.COLORS["dark"])
        pp = bt.add_paragraphs(ss, x + 0.28, y + 0.98, 5.38, 1.38, blk["vinetas"][:4], font_size=12.5, bold=False, color=bt.COLORS["gray_text"], space_after_pt=6)
        ss_anims.append({"shapes": [c, bar, pic, pt, pp], "effect": "fade", "trigger": "click"})

    bt.add_micro_bar(ss, "Siglas: " + " | ".join(seg.get("glosario_siglas", ["IAM", "VPC", "KMS"])))
    if ch1_cfg:
        bt.add_subsection_nav_footer(ss, f"Cap. {ch1_cfg['numero']} | {ch1_cfg['titulo']}", ch1_subs, active_idx=2, page_label=f"{page_num:02d} / {body_total}")
    else:
        bt.add_footer(ss, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(ss, f"DICCIONARIO SEGURIDAD: {seg.get('notas_diccionario', '')}")
    _apply_motion(ss, trans_cfg, "morph", ss_anims)
    sec_ch1.append(len(prs.slides) - 1)
    page_num += 1

    # Portadilla Capítulo 02 opcional
    ch2_subs = ch2_cfg["subsecciones"] if ch2_cfg else bt.SUBSECTIONS_CH2
    if has_ch2_div:
        subs_pairs = [(s, "Subsección del capítulo") for s in ch2_subs[:3]]
        bt.build_chapter_divider(
            prs,
            chapter_idx=2,
            chapter_num=ch2_cfg["numero"],
            chapter_title=ch2_cfg["titulo"],
            chapter_subtitle=ch2_cfg["subtitulo"],
            subsections=subs_pairs,
            page_num=page_num,
        )
        for sh in prs.slides[-1].shapes:
            if sh.name == "Footer page" and sh.has_text_frame:
                sh.text_frame.paragraphs[0].runs[0].text = f"{page_num:02d} / {body_total}"
        sec_ch2.append(len(prs.slides) - 1)
        page_num += 1

    # 7. Costos y FinOps
    fin = slides_data["finops"]
    sf = bt.new_content_slide(prs)
    bt.set_slide_bg(sf, bt.COLORS["white"])
    bt.add_header(sf, fin["titular_hallazgo"], active_nav=2)
    bt.add_card(sf, 0.6, 1.24, 7.2, 4.92, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])

    chart_data = CategoryChartData()
    chart_data.categories = fin["categorias"]
    chart_data.add_series("Actual (USD/mes)", tuple(fin["costo_actual"]))
    chart_data.add_series("Google Cloud (USD/mes)", tuple(fin["costo_gcp"]))
    chart_frame = sf.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.82), Inches(1.40), Inches(6.75), Inches(4.56), chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = bt.FONT_MAIN
    chart.legend.font.size = Pt(10.5)
    chart.has_title = True
    chart.chart_title.text_frame.text = "Comparativa mensual por dominio (USD)"
    chart.chart_title.text_frame.paragraphs[0].font.name = bt.FONT_MAIN
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    for s_idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = bt.COLORS["blue"] if s_idx == 0 else bt.COLORS["green"]

    tot_act = sum(fin["costo_actual"])
    tot_gcp = sum(fin["costo_gcp"])
    diff = tot_act - tot_gcp
    pct = round((diff / tot_act) * 100) if tot_act else 0

    fc1 = bt.add_card(sf, 8.08, 1.24, 4.65, 2.38, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
    ft1 = bt.add_textbox(sf, 8.32, 1.38, 4.2, 0.34, "Resumen financiero mensual", 15, True, bt.COLORS["dark"])
    tbl_shape = sf.shapes.add_table(4, 2, Inches(8.30), Inches(1.82), Inches(4.20), Inches(1.56))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.55)
    tbl.columns[1].width = Inches(1.65)
    for r_idx, (c0, c1) in enumerate([
        ("Escenario", "USD / mes"),
        ("Actual", f"${tot_act:,.0f}"),
        ("Google Cloud", f"${tot_gcp:,.0f}"),
        (f"Ahorro neto (-{pct}%)", f"${diff:,.0f}"),
    ]):
        for c_idx, val in enumerate((c0, c1)):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = bt.FONT_MAIN
            p.font.size = Pt(11)
            p.font.bold = r_idx in (0, 3)
            p.alignment = PP_ALIGN.RIGHT if c_idx == 1 else PP_ALIGN.LEFT
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["blue"]
                p.font.color.rgb = bt.COLORS["white"]
            elif r_idx == 3:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["zone_pod"]
                p.font.color.rgb = bt.COLORS["green"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["white"]
                p.font.color.rgb = bt.COLORS["dark"]

    fc2 = bt.add_card(sf, 8.08, 3.78, 4.65, 2.38, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
    ft2 = bt.add_textbox(sf, 8.32, 3.92, 4.2, 0.34, "Decisión financiera", 15, True, bt.COLORS["green"])
    fp2 = bt.add_textbox(sf, 8.32, 4.34, 4.2, 1.68, fin.get("micro_justificacion", ""), 12, False, bt.COLORS["gray_text"])
    bt.add_textbox(sf, 0.6, 6.22, 12.13, 0.30, f"Fecha de estimación: {fin['fecha']}", 10, False, bt.COLORS["tech_gray"], bt.FONT_MONO)
    bt.add_micro_bar(sf, "CUDs y auto-escalado fijan tarifa reducida en la base estable y protegen el presupuesto.", kind="why")
    if ch2_cfg:
        bt.add_subsection_nav_footer(sf, f"Cap. {ch2_cfg['numero']} | {ch2_cfg['titulo']}", ch2_subs, active_idx=0, page_label=f"{page_num:02d} / {body_total}")
    else:
        bt.add_footer(sf, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(sf, f"DICCIONARIO FINOPS: {fin.get('notas_diccionario', '')}")
    _apply_motion(sf, trans_cfg, "morph", [{"shapes": [fc1, ft1, tbl_shape], "effect": "fade", "trigger": "click"}, {"shapes": [fc2, ft2, fp2], "effect": "fade", "trigger": "click"}])
    sec_ch2.append(len(prs.slides) - 1)
    page_num += 1

    # 8. Hoja de ruta
    hr = slides_data["hoja_de_ruta"]
    sr = bt.new_content_slide(prs)
    bt.set_slide_bg(sr, bt.COLORS["white"])
    bt.add_header(sr, hr["titular_hallazgo"], active_nav=2)
    fases = hr["fases"][:4]
    f_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["dark"]]
    nf = len(fases)
    fgap = 0.28
    fw = (12.13 - fgap * (nf - 1)) / nf
    sr_anims = []
    for idx, f in enumerate(fases):
        x = 0.6 + idx * (fw + fgap)
        acc = f_accents[idx % len(f_accents)]
        fc = bt.add_card(sr, x, 1.38, fw, 4.94, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        hdr = sr.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.38), Inches(fw), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = acc
        hdr.line.fill.background()
        t_h = bt.add_textbox(sr, x + 0.12, 1.46, fw - 0.24, 0.30, f"FASE {idx + 1} | {f['horizonte']}", 10, True, bt.COLORS["white"] if acc != bt.COLORS["yellow"] else bt.COLORS["dark"], bt.FONT_MONO)
        t_f = bt.add_textbox(sr, x + 0.16, 2.02, fw - 0.32, 0.45, f["fase"], 17, True, bt.COLORS["dark"])
        t_e = bt.add_textbox(sr, x + 0.16, 2.60, fw - 0.32, 3.20, f["entregable"], 13, False, bt.COLORS["gray_text"])
        if idx > 0:
            arr = sr.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x - fgap + 0.04), Inches(3.68), Inches(0.20), Inches(0.20))
            arr.fill.solid()
            arr.fill.fore_color.rgb = bt.COLORS["blue"]
            arr.line.fill.background()
            sr_anims.append({"shapes": [arr], "effect": "wipe_right", "trigger": "click"})
            sr_anims.append({"shapes": [fc, hdr, t_h, t_f, t_e], "effect": "fade", "trigger": "click"})
    bt.add_micro_bar(sr, "Cada etapa valida seguridad y consumo real antes de liberar la siguiente.")
    if ch2_cfg:
        bt.add_subsection_nav_footer(sr, f"Cap. {ch2_cfg['numero']} | {ch2_cfg['titulo']}", ch2_subs, active_idx=1, page_label=f"{page_num:02d} / {body_total}")
    else:
        bt.add_footer(sr, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(sr, f"DICCIONARIO HOJA DE RUTA: {hr.get('notas_diccionario', '')}")
    _apply_motion(sr, trans_cfg, "morph", sr_anims)
    sec_ch2.append(len(prs.slides) - 1)
    page_num += 1

    # 9. Honestidad estratégica opcional
    if has_honesty:
        alc = slides_data["alcance_y_objeciones"]
        sh = bt.new_content_slide(prs)
        bt.set_slide_bg(sh, bt.COLORS["white"])
        bt.add_header(sh, alc["titular_hallazgo"], active_nav=2)
        bt.add_textbox(sh, 0.6, 1.24, 5.8, 0.34, "Alcance por etapas", 15, True, bt.COLORS["dark"])
        st_cols = [(bt.COLORS["zone_pod"], bt.COLORS["green"]), (bt.COLORS["zone_group"], bt.COLORS["blue"]), (bt.COLORS["surface"], bt.COLORS["dark"])]
        for idx, st_txt in enumerate(alc["etapas"][:3]):
            y = 1.66 + idx * 1.60
            fill, acc = st_cols[idx]
            bt.add_card(sh, 0.6, y, 5.85, 1.42, fill_color=fill, border_color=acc)
            bt.add_textbox(sh, 0.84, y + 0.18, 5.35, 1.08, st_txt, 13, False, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)

        bt.add_textbox(sh, 6.80, 1.24, 5.9, 0.34, "Objeciones anticipadas en sala", 15, True, bt.COLORS["dark"])
        sh_anims = []
        for idx, obj in enumerate(alc["objeciones"][:2]):
            y = 1.66 + idx * 2.40
            oc = bt.add_card(sh, 6.80, y, 5.93, 2.22, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            oq = bt.add_textbox(sh, 7.04, y + 0.22, 5.45, 0.64, obj["pregunta_probable"], 14, True, bt.COLORS["blue"])
            oa = bt.add_textbox(sh, 7.04, y + 0.96, 5.45, 1.08, obj["respuesta_directa"], 13, False, bt.COLORS["gray_text"])
            sh_anims.append({"shapes": [oc, oq, oa], "effect": "fade", "trigger": "click"})

        bt.add_micro_bar(sh, "Alcance inicial acotado para controlar riesgo y acelerar madurez operativa.")
        if ch2_cfg:
            bt.add_subsection_nav_footer(sh, f"Cap. {ch2_cfg['numero']} | {ch2_cfg['titulo']}", ch2_subs, active_idx=2, page_label=f"{page_num:02d} / {body_total}")
        else:
            bt.add_footer(sh, f"{page_num:02d} / {body_total}", author_org=org or None)
        bt.set_notes(sh, "Alcance y defensa proactiva generados desde JSON.")
        _apply_motion(sh, trans_cfg, "morph", sh_anims)
        sec_ch2.append(len(prs.slides) - 1)
        page_num += 1

    # 10. Cierre circular y Próximos pasos
    prox = slides_data["proximos_pasos"]
    sp = bt.new_content_slide(prs)
    bt.set_slide_bg(sp, bt.COLORS["white"])
    bt.add_header(sp, prox["titular_hallazgo"], active_nav=3)
    c_card = bt.add_card(sp, 0.6, 1.24, 12.13, 1.06, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"], border_pt=1.5)
    bt.add_textbox(sp, 0.84, 1.32, 4.5, 0.26, "CONCLUSIÓN EJECUTIVA", 10, True, bt.COLORS["green"], bt.FONT_MONO)
    bt.add_textbox(sp, 0.84, 1.60, 11.65, 0.60, prox["cierre_circular"], 13, True, bt.COLORS["dark"])

    tbl_shape = sp.shapes.add_table(len(prox["acciones"]) + 1, 3, Inches(0.6), Inches(2.48), Inches(12.13), Inches(2.90))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(6.73)
    tbl.columns[1].width = Inches(3.00)
    tbl.columns[2].width = Inches(2.40)
    rows = [("Decisión / Paso inmediato", "Responsable", "Fecha objetivo")] + [
        (a["accion"], a["responsable"], a["fecha_objetivo"]) for a in prox["acciones"][:3]
    ]
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = bt.FONT_MAIN
            p.font.size = Pt(13 if r_idx > 0 else 12)
            p.font.bold = r_idx == 0 or c_idx == 0
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["dark"]
                p.font.color.rgb = bt.COLORS["white"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["surface"] if r_idx % 2 == 0 else bt.COLORS["white"]
                p.font.color.rgb = bt.COLORS["dark"]

    bt.add_card(sp, 0.6, 5.54, 12.13, 0.94, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
    credits_prefix = f"Co-branding: {org} primero | " if org else ""
    bt.add_textbox(
        sp, 0.84, 5.62, 11.65, 0.78,
        f"{credits_prefix}Créditos: Iconos Google Cloud 2026 (cloud.google.com/icons), Material Symbols (Apache 2.0), Roboto.",
        11, False, bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE,
    )
    bt.add_micro_bar(sp, "Acuerdos inmediatos para iniciar el piloto con métricas verificadas.")
    bt.add_footer(sp, f"{page_num:02d} / {body_total}", author_org=org or None)
    bt.set_notes(sp, "Cierre circular y acuerdos de próximos pasos.")
    _apply_motion(sp, trans_cfg, "morph", [{"shapes": [c_card], "effect": "pulse", "trigger": "after"}, {"shapes": [tbl_shape], "effect": "fade", "trigger": "click"}])
    sec_close.append(len(prs.slides) - 1)
    page_num += 1

    # 11+. Anexo Q&A interactivo opcional
    if qa_items:
        idx_slide = bt.new_content_slide(prs)
        bt.set_slide_bg(idx_slide, bt.COLORS["white"])
        bt.add_header(idx_slide, "Índice de respaldos Q&A para responder preguntas técnicas en profundidad", nav_label="ANEXO Q&A | ÍNDICE INTERACTIVO")
        idx_page_num = page_num
        sec_qa.append(len(prs.slides) - 1)
        page_num += 1

        n_q = min(len(qa_items), 3)
        q_gap = 0.24
        q_w = (12.13 - q_gap * (n_q - 1)) / n_q
        q_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["red"]]

        for q_idx, item in enumerate(qa_items[:3]):
            qx = 0.6 + q_idx * (q_w + q_gap)
            acc = q_accents[q_idx % len(q_accents)]
            bt.add_card(idx_slide, qx, 1.45, q_w, 4.85, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            strip = idx_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(qx), Inches(1.45), Inches(q_w), Inches(0.10))
            strip.fill.solid()
            strip.fill.fore_color.rgb = acc
            strip.line.fill.background()
            bt.add_textbox(idx_slide, qx + 0.22, 1.72, q_w - 0.44, 0.45, f"R{q_idx + 1}. {item['categoria']}", 16, True, acc)
            bt.add_textbox(idx_slide, qx + 0.22, 2.30, q_w - 0.44, 2.20, item["pregunta"], 13, False, bt.COLORS["gray_text"])

            btn = bt.add_card(idx_slide, qx + 0.22, 5.45, q_w - 0.44, 0.56, fill_color=acc, border_color=acc)
            bp = btn.text_frame.paragraphs[0]
            bp.text = f"Abrir Respaldo R{q_idx + 1} ->"
            bp.font.name = bt.FONT_MAIN
            bp.font.size = Pt(12)
            bp.font.bold = True
            bp.font.color.rgb = bt.COLORS["white"]
            bp.alignment = PP_ALIGN.CENTER

            qs = bt.new_content_slide(prs)
            bt.set_slide_bg(qs, bt.COLORS["white"])
            bt.add_header(qs, f"R{q_idx + 1}: {item['pregunta']}", nav_label=f"RESPALDO Q&A | {item['categoria'].upper()}")
            back_btn = bt.add_card(qs, 9.75, 0.13, 2.98, 0.28, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["blue"])
            bbp = back_btn.text_frame.paragraphs[0]
            bbp.text = "<- Volver al índice Q&A"
            bbp.font.name = bt.FONT_MONO
            bbp.font.size = Pt(9)
            bbp.font.bold = True
            bbp.font.color.rgb = bt.COLORS["blue"]
            bbp.alignment = PP_ALIGN.CENTER
            back_btn.click_action.target_slide = idx_slide

            bt.add_card(qs, 0.6, 1.24, 12.13, 1.15, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
            bt.add_textbox(qs, 0.85, 1.38, 8.2, 0.85, f"Criterio de decisión: {item['criterio_decision']}", 13, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
            vb = bt.add_card(qs, 9.45, 1.48, 3.00, 0.60, fill_color=bt.COLORS["green"], border_color=bt.COLORS["green"])
            vp = vb.text_frame.paragraphs[0]
            vp.text = f"VEREDICTO: {item['veredicto']}"
            vp.font.name = bt.FONT_MONO
            vp.font.size = Pt(11)
            vp.font.bold = True
            vp.font.color.rgb = bt.COLORS["white"]
            vp.alignment = PP_ALIGN.CENTER

            alts = item.get("alternativas") or [
                {"estado": item["estado"], "titulo": item["veredicto"], "detalle": item["criterio_decision"]}
            ]
            na = min(len(alts), 3)
            agap = 0.24
            aw = (12.13 - agap * (na - 1)) / na
            qs_anims = []
            for a_idx, alt in enumerate(alts[:3]):
                ax = 0.6 + a_idx * (aw + agap)
                st_label = alt["estado"]
                if st_label == "Actual":
                    a_col, a_fill = bt.COLORS["green"], bt.COLORS["zone_pod"]
                elif st_label == "Descartado":
                    a_col, a_fill = bt.COLORS["red"], bt.COLORS["zone_fw"]
                else:
                    a_col, a_fill = bt.COLORS["blue"], bt.COLORS["zone_group"]
                ac = bt.add_card(qs, ax, 2.72, aw, 3.60, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                st_b = bt.add_card(qs, ax + 0.20, 2.94, 2.15, 0.32, fill_color=a_fill, border_color=a_col)
                stp = st_b.text_frame.paragraphs[0]
                stp.text = st_label.upper()
                stp.font.name = bt.FONT_MONO
                stp.font.size = Pt(9)
                stp.font.bold = True
                stp.font.color.rgb = a_col
                stp.alignment = PP_ALIGN.CENTER
                at = bt.add_textbox(qs, ax + 0.20, 3.44, aw - 0.40, 0.56, alt["titulo"], 15, True, bt.COLORS["dark"])
                ad = bt.add_textbox(qs, ax + 0.20, 4.10, aw - 0.40, 1.95, alt["detalle"], 13, False, bt.COLORS["gray_text"])
                qs_anims.append({"shapes": [ac, st_b, at, ad], "effect": "fade", "trigger": "click"})

            bt.add_micro_bar(qs, "Usa el botón \"<- Volver al índice Q&A\" en la esquina superior derecha para regresar.")
            bt.add_footer(qs, f"R{q_idx + 1}", author_org=org or None)
            bt.set_notes(qs, f"Respaldo Q&A {item['categoria']}.")
            _apply_motion(qs, trans_cfg, "fade", qs_anims)
            btn.click_action.target_slide = qs
            sec_qa.append(len(prs.slides) - 1)
            page_num += 1

        bt.add_micro_bar(idx_slide, "Navegación directa desde cada categoría hacia su respaldo Q&A.")
        bt.add_footer(idx_slide, f"{idx_page_num:02d} / {total_pages}", author_org=org or None)
        bt.set_notes(idx_slide, "Índice Q&A generado desde JSON.")
        _apply_motion(idx_slide, trans_cfg, "fade")

    native_sections = [
        ("00. Inicio e Impacto", sec_intro),
        (f"{ch1_cfg['numero']}. {ch1_cfg['titulo']}" if ch1_cfg else "01. Arquitectura y Valor", sec_ch1),
        (f"{ch2_cfg['numero']}. {ch2_cfg['titulo']}" if ch2_cfg else "02. FinOps y Plan", sec_ch2),
        ("03. Decisiones y Cierre", sec_close),
    ]
    if sec_qa:
        native_sections.append(("04. Anexo Q&A", sec_qa))
    pm.add_native_sections(prs, [(name, idxs) for name, idxs in native_sections if idxs])

    return prs


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Renderiza una presentación .pptx GCP 2026 desde un JSON conforme a ai/esquema-presentacion.json."
    )
    parser.add_argument("--input", type=Path, required=True, help="Archivo JSON de entrada.")
    parser.add_argument("--output", type=Path, help="Ruta de salida .pptx.")
    parser.add_argument("--validate-only", action="store_true", help="Valida el JSON contra el catálogo 2026 sin escribir .pptx.")
    args = parser.parse_args()

    spec = json.loads(args.input.read_text(encoding="utf-8"))
    gcp_catalog = json.loads(GCP_CATALOG_PATH.read_text(encoding="utf-8"))
    ms_catalog = json.loads(MS_CATALOG_PATH.read_text(encoding="utf-8"))
    validate_spec(spec, gcp_catalog, ms_catalog)

    if args.validate_only:
        print(f"JSON valido: {args.input}")
        return 0

    if not args.output:
        raise ValueError("Debes indicar --output <archivo.pptx> salvo con --validate-only.")

    prs = render_presentation(spec)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.output))
    print(f"Presentacion generada: {args.output} ({len(prs.slides)} diapositivas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
