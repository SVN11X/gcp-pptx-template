#!/usr/bin/env python3
"""Convierte un JSON conforme a ai/esquema-presentacion.json (modo clasico 'diapositivas' o modo modular ilimitado 'laminas') en .pptx GCP 2026."""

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

MODULAR_SLIDE_TYPES = {
    "portada",
    "resumen_impacto",
    "mapa_mental",
    "portadilla_capitulo",
    "concepto_tarjetas",
    "arquitectura",
    "comparativa",
    "pilares",
    "ruta_pasos",
    "matriz_capas",
    "repaso_progresivo",
    "cierre",
}


def _hex_to_rgb(hex_str: str | None, default: RGBColor | None = None) -> RGBColor:
    fallback = default or bt.COLORS["blue"]
    if not hex_str:
        return fallback
    clean = str(hex_str).strip().lstrip("#").upper()
    if len(clean) != 6:
        return fallback
    try:
        return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))
    except ValueError:
        return fallback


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


def _validate_services(
    services: list[dict[str, Any]],
    core_ids: set[str],
    cat_ids: set[str],
    ms_ids: set[str],
    ctx: str,
) -> None:
    for svc in services:
        itype = svc.get("icon_type")
        iid = svc.get("icon_id")
        if itype == "core" and iid not in core_ids:
            raise ValueError(f"Icono core desconocido en {ctx}: '{iid}'")
        if itype == "category" and iid not in cat_ids:
            raise ValueError(f"Icono category desconocido en {ctx}: '{iid}'")
        if itype == "material_symbol" and iid not in ms_ids:
            raise ValueError(f"Icono material_symbol desconocido en {ctx}: '{iid}'")
        if itype == "legacy":
            raise ValueError(f"Los iconos legacy estan prohibidos en presentaciones nuevas ({ctx}): '{iid}'")


def validate_spec(spec: dict[str, Any], gcp_catalog: dict[str, Any], ms_catalog: dict[str, Any]) -> None:
    if "titulo_presentacion" not in spec:
        raise ValueError("Falta clave obligatoria en la raíz del JSON: 'titulo_presentacion'")

    core_ids = {item["id"] for item in gcp_catalog["core_icons"]}
    cat_ids = {item["id"] for item in gcp_catalog["category_icons"]}
    ms_ids = {item["id"] for item in ms_catalog.get("bundled_icons", [])}

    if "laminas" in spec:
        laminas = spec["laminas"]
        if not isinstance(laminas, list) or len(laminas) < 3:
            raise ValueError("En modo modular, 'laminas' debe ser una lista con al menos 3 elementos.")
        for idx, item in enumerate(laminas, 1):
            tipo = item.get("tipo")
            if tipo not in MODULAR_SLIDE_TYPES:
                raise ValueError(f"Tipo de lamina no soportado en laminas[{idx - 1}]: '{tipo}'")
            if not str(item.get("notas", "")).strip():
                raise ValueError(f"Falta campo obligatorio 'notas' en laminas[{idx - 1}] ({tipo})")
            if tipo == "arquitectura":
                _validate_services(item.get("servicios_2026", []), core_ids, cat_ids, ms_ids, f"laminas[{idx - 1}]")
            elif tipo == "resumen_impacto":
                metrics = item.get("metricas", [])
                if not (1 <= len(metrics) <= 3):
                    raise ValueError(f"laminas[{idx - 1}].metricas debe tener entre 1 y 3 elementos")
            elif tipo == "comparativa":
                headers = item.get("encabezados", [])
                if not (2 <= len(headers) <= 4):
                    raise ValueError(f"laminas[{idx - 1}].encabezados debe tener entre 2 y 4 columnas")
        return

    required_top = ("organizacion_autora", "tesis_central", "fecha_estimacion", "diapositivas")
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

    _validate_services(slides["arquitectura"].get("servicios_2026", []), core_ids, cat_ids, ms_ids, "arquitectura")

    metrics = slides["resumen_ejecutivo"].get("metricas", [])
    if not (1 <= len(metrics) <= 3):
        raise ValueError(f"resumen_ejecutivo.metricas debe tener entre 1 y 3 elementos (tiene {len(metrics)})")


def _render_qa_and_glossary(
    prs: Presentation,
    qa_items: list[dict[str, Any]],
    glossary_cols: list[dict[str, Any]] | None,
    closing_slide: Any,
    trans_cfg: dict[str, Any],
    org: str,
    start_page: int,
    total_pages: int,
) -> tuple[list[int], Any | None, Any | None]:
    """Genera hojas de Indice Q&A (paginadas cada 6 tarjetas), respaldos R1..Rn y Glosario opcional al final."""
    sec_qa: list[int] = []
    glossary_slide = None
    first_idx_slide = None
    has_glossary = bool(glossary_cols)
    pending_gl_btns: list[Any] = []

    if qa_items:
        # Paginamos hasta 6 tarjetas por lamina indice para soportar R1..Rn sin limites
        chunks = [qa_items[i : i + 6] for i in range(0, len(qa_items), 6)]
        page_num = start_page
        global_r_offset = 0

        for ch_i, chunk in enumerate(chunks):
            idx_slide = bt.new_content_slide(prs)
            if first_idx_slide is None:
                first_idx_slide = idx_slide
            sec_qa.append(len(prs.slides) - 1)
            bt.set_slide_bg(idx_slide, bt.COLORS["white"])
            suffix = f" (Parte {ch_i + 1})" if len(chunks) > 1 else ""
            bt.add_header(idx_slide, f"Índice de preguntas clave y respaldos técnicos{suffix}", nav_label="ANEXO Q&A | ÍNDICE INTERACTIVO")

            if closing_slide is not None:
                bt.add_pill_button(
                    idx_slide, left=8.45, top=0.10, width=2.68, height=0.30,
                    label="<- Volver al cierre", fill_color=bt.COLORS["surface"],
                    text_color=bt.COLORS["blue"], border_color=bt.COLORS["blue"],
                    font_size=10, font_name=bt.FONT_MONO, target_slide=closing_slide,
                )
            if has_glossary:
                pending_gl_btns.append(
                    bt.add_pill_button(
                        idx_slide, left=11.28, top=0.10, width=1.45, height=0.30,
                        label="Glosario", fill_color=bt.COLORS["surface"],
                        text_color=bt.COLORS["dark"], border_color=bt.COLORS["border"],
                        font_size=10, font_name=bt.FONT_MONO,
                    )
                )

            n_cards = len(chunk)
            use_two_rows = n_cards > 3
            cols_per_row = 3 if use_two_rows else max(1, n_cards)
            q_gap = 0.24
            q_w = (12.133 - q_gap * (cols_per_row - 1)) / cols_per_row
            card_h = 2.40 if use_two_rows else 4.90
            row_gap = 0.22
            q_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["red"], bt.COLORS["link"], bt.COLORS["yellow"], bt.COLORS["blue"]]

            for local_i, item in enumerate(chunk):
                r_num = global_r_offset + local_i + 1
                row_i = local_i // cols_per_row
                col_i = local_i % cols_per_row
                qx = 0.6 + col_i * (q_w + q_gap)
                qy = 1.36 + row_i * (card_h + row_gap)
                acc = q_accents[(r_num - 1) % len(q_accents)]
                bt.add_card(idx_slide, qx, qy, q_w, card_h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                strip = idx_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(qx), Inches(qy), Inches(q_w), Inches(0.10))
                strip.fill.solid()
                strip.fill.fore_color.rgb = acc
                strip.line.fill.background()
                bt.add_textbox(
                    idx_slide, qx + 0.18, qy + 0.18, q_w - 0.36, 0.36,
                    f"R{r_num}. {item['categoria']}", 13.5 if use_two_rows else 16, True,
                    bt.safe_text_color(acc),
                )
                bt.add_textbox(
                    idx_slide, qx + 0.18, qy + 0.58, q_w - 0.36,
                    card_h - 1.24, item["pregunta"], 12.5 if use_two_rows else 14, False, bt.COLORS["gray_text"],
                )
                btn = bt.add_card(
                    idx_slide, qx + 0.18, qy + card_h - 0.56, q_w - 0.36, 0.42,
                    fill_color=acc, border_color=acc,
                )
                bp = btn.text_frame.paragraphs[0]
                bp.text = f"Abrir R{r_num} ->"
                bp.font.name = bt.FONT_MAIN
                bp.font.size = Pt(11.5)
                bp.font.bold = True
                bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                bp.alignment = PP_ALIGN.CENTER

                qs = bt.new_content_slide(prs)
                sec_qa.append(len(prs.slides) - 1)
                bt.set_slide_bg(qs, bt.COLORS["white"])
                bt.add_header(qs, f"R{r_num}: {item['pregunta']}", nav_label=f"RESPALDO Q&A | {item['categoria'].upper()}")
                back_q = bt.add_card(qs, 8.45 if has_glossary else 9.75, 0.10, 2.68 if has_glossary else 2.98, 0.30, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["blue"])
                bbp = back_q.text_frame.paragraphs[0]
                bbp.text = "<- Volver al índice Q&A"
                bbp.font.name = bt.FONT_MONO
                bbp.font.size = Pt(10)
                bbp.font.bold = True
                bbp.font.color.rgb = bt.COLORS["blue"]
                bbp.alignment = PP_ALIGN.CENTER
                back_q.click_action.target_slide = idx_slide

                if has_glossary:
                    pending_gl_btns.append(
                        bt.add_pill_button(
                            qs, left=11.28, top=0.10, width=1.45, height=0.30,
                            label="Glosario", fill_color=bt.COLORS["surface"],
                            text_color=bt.COLORS["dark"], border_color=bt.COLORS["border"],
                            font_size=10, font_name=bt.FONT_MONO,
                        )
                    )

                bt.add_card(qs, 0.6, 1.24, 12.13, 1.15, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
                bt.add_textbox(qs, 0.85, 1.36, 8.2, 0.90, f"Criterio clave: {item['criterio_decision']}", 14, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                vb = bt.add_card(qs, 9.45, 1.48, 3.00, 0.62, fill_color=bt.COLORS["green"], border_color=bt.COLORS["green"])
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
                    if st_label in ("Actual", "Elegido"):
                        a_col, a_fill = bt.COLORS["green"], bt.COLORS["zone_pod"]
                    elif st_label == "Descartado":
                        a_col, a_fill = bt.COLORS["red"], bt.COLORS["zone_fw"]
                    else:
                        a_col, a_fill = bt.COLORS["blue"], bt.COLORS["zone_group"]
                    ac = bt.add_card(qs, ax, 2.70, aw, 3.62, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    st_b = bt.add_card(qs, ax + 0.20, 2.92, 2.20, 0.34, fill_color=a_fill, border_color=a_col)
                    stp = st_b.text_frame.paragraphs[0]
                    stp.text = st_label.upper()
                    stp.font.name = bt.FONT_MONO
                    stp.font.size = Pt(10)
                    stp.font.bold = True
                    stp.font.color.rgb = bt.safe_text_color(a_col)
                    stp.alignment = PP_ALIGN.CENTER
                    at = bt.add_textbox(qs, ax + 0.20, 3.42, aw - 0.40, 0.60, alt["titulo"], 16, True, bt.COLORS["dark"])
                    ad = bt.add_textbox(qs, ax + 0.20, 4.10, aw - 0.40, 2.00, alt["detalle"], 14, False, bt.COLORS["gray_text"])
                    qs_anims.append({"shapes": [ac, st_b, at, ad], "effect": "fade", "trigger": "click"})

                bt.add_micro_bar(qs, "Usa el botón \"<- Volver al índice Q&A\" en la esquina superior derecha para regresar.")
                bt.add_footer(qs, f"R{r_num}", author_org=org or None, section_ctx=f"Anexo | {item['categoria']}")
                bt.set_notes(qs, item.get("notas") or f"Respaldo Q&A {item['categoria']}: {item['veredicto']}.")
                _apply_motion(qs, trans_cfg, "fade", qs_anims)
                btn.click_action.target_slide = qs

            idx_footer = f"ÍNDICE {ch_i + 1}" if len(chunks) > 1 else "ÍNDICE"
            bt.add_micro_bar(idx_slide, "Navegación directa desde cada tarjeta hacia su respaldo o ficha de repaso.")
            bt.add_footer(idx_slide, idx_footer, author_org=org or None, section_ctx="Anexo | Índice de Respaldos")
            bt.set_notes(idx_slide, "Índice interactivo generado desde JSON.")
            _apply_motion(idx_slide, trans_cfg, "fade")
            global_r_offset += len(chunk)
            page_num += len(chunk) + 1

    if glossary_cols:
        glossary_slide = bt.new_content_slide(prs)
        sec_qa.append(len(prs.slides) - 1)
        bt.set_slide_bg(glossary_slide, bt.COLORS["white"])
        bt.add_header(glossary_slide, "Glosario de términos clave en lenguaje sencillo", nav_label="GLOSARIO DE REFERENCIA")
        back_btn = bt.add_pill_button(
            glossary_slide, left=8.45, top=0.10, width=2.10, height=0.30,
            label="<- Volver", fill_color=bt.COLORS["blue"], text_color=bt.COLORS["white"],
            border_color=bt.COLORS["blue"], font_size=10, font_name=bt.FONT_MONO,
        )
        bt.set_last_viewed_action(back_btn)
        if first_idx_slide is not None:
            bt.add_pill_button(
                glossary_slide, left=10.70, top=0.10, width=2.03, height=0.30,
                label="Índice Q&A", fill_color=bt.COLORS["surface"],
                text_color=bt.COLORS["dark"], border_color=bt.COLORS["border"],
                font_size=10, font_name=bt.FONT_MONO, target_slide=first_idx_slide,
            )

        cols_n = max(2, min(4, len(glossary_cols)))
        gap = 0.175
        col_w = (12.133 - gap * (cols_n - 1)) / cols_n
        default_cols = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["red"], bt.COLORS["link"]]
        for c_idx, col_data in enumerate(glossary_cols[:4]):
            x = 0.6 + c_idx * (col_w + gap)
            acc = _hex_to_rgb(col_data.get("color_hex"), default_cols[c_idx % len(default_cols)])
            bt.add_card(glossary_slide, x, 1.30, col_w, 5.44, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            hdr = glossary_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.30), Inches(col_w), Inches(0.44))
            hdr.fill.solid()
            hdr.fill.fore_color.rgb = acc
            hdr.line.fill.background()
            bt.add_textbox(
                glossary_slide, x + 0.10, 1.36, col_w - 0.20, 0.32,
                col_data["categoria"], 11.5, True,
                bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"],
                bt.FONT_MONO, PP_ALIGN.CENTER,
            )
            terms = col_data.get("terminos", [])[:5]
            step_y = 4.78 / max(1, len(terms))
            for t_idx, td in enumerate(terms):
                ty = 1.86 + t_idx * step_y
                bt.add_textbox(glossary_slide, x + 0.14, ty, col_w - 0.28, 0.28, td["termino"], 11.5, True, bt.safe_text_color(acc), bt.FONT_MONO)
                bt.add_textbox(glossary_slide, x + 0.14, ty + 0.28, col_w - 0.28, max(0.44, step_y - 0.30), td["definicion"], 11, False, bt.COLORS["gray_text"])

        bt.add_footer(glossary_slide, "GLOSARIO", author_org=org or None, section_ctx="Referencia | Glosario de Términos")
        bt.set_notes(glossary_slide, "GLOSARIO: Pulsa '<- Volver' para regresar automáticamente a la lámina previa.")
        _apply_motion(glossary_slide, trans_cfg, "fade")

        for gbtn in pending_gl_btns:
            gbtn.click_action.target_slide = glossary_slide

    return sec_qa, first_idx_slide, glossary_slide


def _add_slide_footer_and_glossary(
    slide: Any,
    spec_item: dict[str, Any],
    page_label: str,
    org: str,
    chapters: list[str],
    glossary_enabled: bool,
    glossary_buttons_pending: list[Any],
    has_micro: bool = True,
) -> None:
    micro_txt = spec_item.get("micro_barra", "")
    if micro_txt and has_micro:
        bt.add_micro_bar(slide, micro_txt, kind="why", max_w=10.55 if glossary_enabled else 12.13)
    if glossary_enabled and has_micro:
        gb = bt.add_pill_button(
            slide, left=11.30, top=6.51, width=1.43, height=0.38,
            label="Glosario", fill_color=bt.COLORS["surface"], text_color=bt.COLORS["blue"],
            border_color=bt.COLORS["blue"], font_size=10.5, font_name=bt.FONT_MONO,
        )
        glossary_buttons_pending.append(gb)

    sub_list = spec_item.get("subsecciones")
    sub_idx = spec_item.get("subseccion_idx")
    ch_idx = spec_item.get("capitulo_idx", 0)
    ch_lbl = spec_item.get("capitulo_etiqueta") or (chapters[ch_idx] if 0 <= ch_idx < len(chapters) else "Google Cloud")
    if sub_list and sub_idx is not None:
        bt.add_subsection_nav_footer(slide, ch_lbl, sub_list[:4], active_idx=sub_idx, page_label=page_label)
    else:
        bt.add_footer(slide, page_label, author_org=org or None, section_ctx=f"{ch_lbl} | {spec_item.get('tipo', '').replace('_', ' ').title()}")


def render_modular_presentation(
    spec: dict[str, Any],
    tokens: dict[str, Any],
    gcp_catalog: dict[str, Any],
    ms_catalog: dict[str, Any],
) -> Presentation:
    """Compila cualquier numero de laminas modulares (6, 15, 24, 40+) sin tope de 20."""
    prs = Presentation()
    prs.slide_width = Inches(bt.SLIDE_W)
    prs.slide_height = Inches(bt.SLIDE_H)
    bt.apply_theme(prs, tokens)

    laminas = spec["laminas"]
    org = (spec.get("organizacion_autora") or "").strip()
    trans_cfg = spec.get("transiciones") or {"modo": "morph_y_fade", "animaciones_progresivas": True}
    chapters = spec.get("capitulos_nav") or bt.NAV_SECTIONS
    qa_items = spec.get("anexo_qa") or []
    glossary_cols = spec.get("glosario") or []
    body_total = len(laminas)
    qa_pages = len(qa_items) + ((len(qa_items) + 5) // 6) if qa_items else 0
    total_pages = body_total + qa_pages

    # Reservamos referencias para enlaces finales al Glosario e Indice Q&A
    body_sections: dict[str, list[int]] = {}
    slides_by_idx: list[Any] = []
    closing_buttons_pending: list[Any] = []
    glossary_buttons_pending: list[Any] = []

    def _track_section(slide_idx: int, spec_item: dict[str, Any]) -> None:
        c_idx = spec_item.get("capitulo_idx", 0)
        c_name = chapters[c_idx] if 0 <= c_idx < len(chapters) else "General"
        sec_key = f"{c_idx:02d}. {c_name}"
        body_sections.setdefault(sec_key, []).append(slide_idx)

    for idx, item in enumerate(laminas):
        page_num = idx + 1
        page_label = f"{page_num:02d} / {body_total}"
        tipo = item["tipo"]
        ch_idx = item.get("capitulo_idx", 0)
        safe_ch = ch_idx if 0 <= ch_idx < len(chapters) else None

        if tipo == "portada":
            dark_cover = item.get("fondo", "#FFFFFF").upper() == "#1F1F1F"
            s = prs.slides.add_slide(prs.slide_layouts[0])
            bt.set_slide_bg(s, bt.COLORS["dark"] if dark_cover else bt.COLORS["white"])
            bt.add_top_accent_bar(s, height=0.08)
            bt.prune_unused_placeholders(s, {0, 1})

            pilares_portada = item.get("pilares_portada") or []
            title_w = 7.70 if pilares_portada else 11.60
            top_offset = 0.0

            if org:
                slot_a = bt.add_card(
                    s, 0.65, 0.50, 2.75, 0.56,
                    fill_color=bt.COLORS["surface"] if not dark_cover else bt.COLORS["white"],
                    border_color=bt.COLORS["border"],
                )
                slot_a.text_frame.paragraphs[0].text = org
                slot_a.text_frame.paragraphs[0].font.name = bt.FONT_MAIN
                slot_a.text_frame.paragraphs[0].font.size = Pt(11.5)
                slot_a.text_frame.paragraphs[0].font.bold = True
                slot_a.text_frame.paragraphs[0].font.color.rgb = bt.COLORS["dark"]
                slot_a.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

                slot_b = bt.add_card(s, 3.55, 0.50, 2.30, 0.56, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                slot_b.text_frame.paragraphs[0].text = "Google Cloud"
                slot_b.text_frame.paragraphs[0].font.name = bt.FONT_MAIN
                slot_b.text_frame.paragraphs[0].font.size = Pt(11.5)
                slot_b.text_frame.paragraphs[0].font.bold = True
                slot_b.text_frame.paragraphs[0].font.color.rgb = bt.COLORS["gray_text"]
                slot_b.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
                top_offset = 0.45

            if pilares_portada:
                panel = bt.add_card(
                    s, 8.65, 0.68, 4.08, 5.56,
                    fill_color=RGBColor(0x2B, 0x2B, 0x2B) if dark_cover else bt.COLORS["zone_region"],
                    border_color=bt.COLORS["border"],
                )
                panel.line.width = Pt(1.0)
                n_pp = min(4, len(pilares_portada))
                step_p = 5.20 / max(1, n_pp)
                for p_i, p_item in enumerate(pilares_portada[:4]):
                    py = 0.88 + p_i * step_p
                    p_col = _hex_to_rgb(p_item.get("color_hex"), bt.COLORS["blue"])
                    if p_col == bt.COLORS["dark"]:
                        p_col = bt.COLORS["link"]
                    bt.add_card(s, 8.90, py, 3.58, step_p - 0.16, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.90), Inches(py), Inches(0.10), Inches(step_p - 0.16))
                    strip.fill.solid()
                    strip.fill.fore_color.rgb = p_col
                    strip.line.fill.background()
                    bt.add_textbox(s, 9.14, py + 0.10, 3.20, 0.28, p_item["tag"], 10.5, True, bt.safe_text_color(p_col), bt.FONT_MONO)
                    bt.add_textbox(s, 9.14, py + 0.42, 3.20, step_p - 0.62, p_item["desc"], 13, False, bt.COLORS["dark"])

            etiqueta = item.get("etiqueta") or "GOOGLE CLOUD | PRESENTACIÓN MODULAR"
            bt.add_textbox(
                s, 0.65, 1.02 + top_offset, title_w, 0.36, etiqueta, 12, True,
                bt.COLORS["yellow"] if dark_cover else bt.COLORS["blue"], bt.FONT_MONO,
            )
            bt.style_placeholder(
                s.shapes.title, 0.65, 1.50 + top_offset, title_w, 2.05, item.get("titulo") or spec["titulo_presentacion"],
                34, True, bt.COLORS["white"] if dark_cover else bt.COLORS["dark"],
            )
            bt.style_placeholder(
                s.placeholders[1], 0.65, 3.72 + top_offset, title_w, 1.20, item.get("subtitulo", ""),
                17, False, bt.COLORS["border"] if dark_cover else bt.COLORS["gray_text"],
            )
            meta_rule = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(5.36), Inches(2.40), Inches(0.035))
            meta_rule.fill.solid()
            meta_rule.fill.fore_color.rgb = bt.COLORS["yellow"] if dark_cover else bt.COLORS["blue"]
            meta_rule.line.fill.background()
            pie_txt = item.get("pie_portada") or (f"{org} | {spec.get('fecha_estimacion', 'Edición 2026')}" if org else f"Google Cloud | {spec.get('fecha_estimacion', 'Edición 2026')}")
            bt.add_textbox(
                s, 0.65, 5.52, title_w, 0.50, pie_txt,
                14, True, bt.COLORS["border"] if dark_cover else bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE,
            )
            bt.add_footer(s, page_label, dark_mode=dark_cover, minimal_cover=True)
            _apply_motion(s, trans_cfg, "fade")

        elif tipo == "portadilla_capitulo":
            subs_raw = item.get("subsecciones", [])[:4]
            subs_pairs: list[tuple[str, str]] = []
            for sub in subs_raw:
                if isinstance(sub, dict):
                    subs_pairs.append((sub.get("titulo", ""), sub.get("detalle", "")))
                else:
                    subs_pairs.append((str(sub), "Tramo modular del capítulo"))
            bt.build_chapter_divider(
                prs,
                chapter_idx=ch_idx,
                chapter_num=item.get("numero", f"{ch_idx:02d}"),
                chapter_title=item.get("titulo", ""),
                chapter_subtitle=item.get("subtitulo", ""),
                subsections=subs_pairs[:3],
                page_num=page_num,
                chapters=chapters,
                body_total=body_total,
                author_org=org or None,
            )
            s = prs.slides[-1]

        elif tipo == "resumen_impacto":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)

            tesis = item.get("tesis_central") or spec.get("tesis_central", "")
            has_tesis = bool(tesis)
            if has_tesis:
                bt.add_card(s, 0.6, 1.22, 12.13, 0.90, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"], border_pt=1.5)
                bt.add_textbox(s, 0.82, 1.28, 4.5, 0.26, item.get("etiqueta_tesis", "PREGUNTA CENTRAL"), 10.5, True, bt.COLORS["blue"], bt.FONT_MONO)
                bt.add_textbox(s, 0.82, 1.56, 11.65, 0.50, tesis, 14.5, True, bt.COLORS["dark"])

            top_y = 2.26 if has_tesis else 1.28
            left_blk = item.get("bloques_izquierda") or {}
            h_panel = 1.98 if has_tesis else 2.45
            bt.add_card(s, 0.6, top_y, 5.85, h_panel, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
            bt.add_textbox(s, 0.85, top_y + 0.14, 5.35, 0.34, left_blk.get("titulo_1", "Propósito clave"), 16, True, bt.COLORS["blue"])
            bt.add_textbox(s, 0.85, top_y + 0.54, 5.35, h_panel - 0.64, left_blk.get("texto_1", ""), 13.5, False, bt.COLORS["dark"])

            y2 = top_y + h_panel + 0.14
            h2 = 6.42 - y2
            bt.add_card(s, 0.6, y2, 5.85, h2, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            bt.add_textbox(s, 0.85, y2 + 0.14, 5.35, 0.34, left_blk.get("titulo_2", "Qué resuelve en la práctica"), 16, True, bt.COLORS["dark"])
            bt.add_textbox(s, 0.85, y2 + 0.54, 5.35, h2 - 0.64, left_blk.get("texto_2", ""), 13.5, False, bt.COLORS["gray_text"])

            s_anims = []
            metrics = item.get("metricas", [])[:3]
            m_gap = 0.14
            m_h = (6.42 - top_y - m_gap * max(0, len(metrics) - 1)) / max(1, len(metrics))
            for m_i, met in enumerate(metrics):
                my = top_y + m_i * (m_h + m_gap)
                acc = _hex_to_rgb(met.get("color_hex"), bt.COLORS["blue"])
                if acc == bt.COLORS["dark"]:
                    acc = bt.COLORS["link"]
                mc = bt.add_card(s, 6.72, my, 6.01, m_h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.72), Inches(my), Inches(0.12), Inches(m_h))
                strip.fill.solid()
                strip.fill.fore_color.rgb = acc
                strip.line.fill.background()
                mv = bt.add_textbox(s, 6.96, my + 0.10, 2.10, m_h - 0.20, met["valor"], 26, True, bt.safe_text_color(acc), anchor=MSO_ANCHOR.MIDDLE)
                ml = bt.add_textbox(s, 9.15, my + 0.12, 3.42, 0.36, met["etiqueta"], 15, True, bt.COLORS["dark"])
                mr = bt.add_textbox(s, 9.15, my + 0.50, 3.42, m_h - 0.58, met["comparativa"], 13, False, bt.COLORS["gray_text"])
                s_anims.append({"shapes": [mc, strip, mv, ml, mr], "effect": "fade", "trigger": "click"})

            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", s_anims)

        elif tipo == "mapa_mental":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            blocks = item.get("bloques", [])[:6]
            n = max(1, len(blocks))
            accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"], bt.COLORS["link"], bt.COLORS["blue"]]
            sm_anims = []
            if n >= 5:
                top_n = 3
                bot_n = n - 3
                top_w, top_gap = 3.88, 0.246
                bot_w = 4.60 if bot_n == 2 else top_w
                bot_gap = 0.40 if bot_n == 2 else top_gap
                bot_start = (bt.SLIDE_W - (bot_n * bot_w + (bot_n - 1) * bot_gap)) / 2.0
                for b_i, blk in enumerate(blocks):
                    if b_i < top_n:
                        bx = 0.6 + b_i * (top_w + top_gap)
                        by, bw, bh = 1.32, top_w, 2.40
                    else:
                        bx = bot_start + (b_i - top_n) * (bot_w + bot_gap)
                        by, bw, bh = 3.92, bot_w, 2.40
                    acc = _hex_to_rgb(blk.get("color_hex"), accents[b_i % len(accents)])
                    if acc == bt.COLORS["dark"]:
                        acc = bt.COLORS["link"]
                    bc = bt.add_card(s, bx, by, bw, bh, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    badge = bt.add_card(s, bx + 0.22, by + 0.22, 0.56, 0.56, fill_color=acc, border_color=acc)
                    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                    bp = badge.text_frame.paragraphs[0]
                    bp.text = str(blk.get("numero", b_i + 1))
                    bp.font.name = bt.FONT_MAIN
                    bp.font.size = Pt(18)
                    bp.font.bold = True
                    bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                    bp.alignment = PP_ALIGN.CENTER
                    bt1 = bt.add_textbox(s, bx + 0.90, by + 0.26, bw - 1.12, 0.48, blk.get("titulo", ""), 16.5, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                    bt2 = bt.add_textbox(s, bx + 0.22, by + 0.92, bw - 0.44, bh - 1.08, blk.get("detalle", ""), 14, False, bt.COLORS["gray_text"])
                    sm_anims.append({"shapes": [bc, badge, bt1, bt2], "effect": "fade", "trigger": "click"})
            else:
                gap = 0.24
                w = (12.133 - gap * (n - 1)) / n
                for b_i, blk in enumerate(blocks):
                    bx = 0.6 + b_i * (w + gap)
                    acc = _hex_to_rgb(blk.get("color_hex"), accents[b_i % len(accents)])
                    if acc == bt.COLORS["dark"]:
                        acc = bt.COLORS["link"]
                    bc = bt.add_card(s, bx, 1.38, w, 4.94, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    badge = bt.add_card(s, bx + 0.20, 1.62, 0.58, 0.58, fill_color=acc, border_color=acc)
                    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                    bp = badge.text_frame.paragraphs[0]
                    bp.text = str(blk.get("numero", b_i + 1))
                    bp.font.name = bt.FONT_MAIN
                    bp.font.size = Pt(18)
                    bp.font.bold = True
                    bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                    bp.alignment = PP_ALIGN.CENTER
                    bt1 = bt.add_textbox(s, bx + 0.20, 2.38, w - 0.40, 0.56, blk.get("titulo", ""), 16.5, True, bt.COLORS["dark"])
                    bt2 = bt.add_textbox(s, bx + 0.20, 3.04, w - 0.40, 3.00, blk.get("detalle", ""), 14, False, bt.COLORS["gray_text"])
                    sm_anims.append({"shapes": [bc, badge, bt1, bt2], "effect": "fade", "trigger": "click"})
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, False, glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", sm_anims)

        elif tipo == "concepto_tarjetas":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            idea = item.get("idea_clave") or {}
            has_idea = bool(idea.get("texto"))
            if has_idea:
                bt.add_card(s, 0.6, 1.22, 12.13, 0.92, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"])
                bt.add_textbox(s, 0.84, 1.30, 4.5, 0.26, idea.get("etiqueta", "IDEA CENTRAL"), 10.5, True, bt.COLORS["blue"], bt.FONT_MONO)
                bt.add_textbox(s, 0.84, 1.58, 11.65, 0.50, idea["texto"], 14.5, True, bt.COLORS["dark"])

            cards = item.get("tarjetas", [])[:4]
            nc = max(1, len(cards))
            top_y = 2.28 if has_idea else 1.30
            card_h = 6.38 - top_y
            gap = 0.22
            cw = (12.133 - gap * (nc - 1)) / nc
            def_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"]]
            c_anims = []
            for c_i, cd in enumerate(cards):
                cx = 0.6 + c_i * (cw + gap)
                acc = _hex_to_rgb(cd.get("color_hex"), def_accents[c_i % len(def_accents)])
                if acc == bt.COLORS["dark"]:
                    acc = bt.COLORS["link"]
                mc = bt.add_card(s, cx, top_y, cw, card_h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(top_y), Inches(cw), Inches(0.09))
                bar.fill.solid()
                bar.fill.fore_color.rgb = acc
                bar.line.fill.background()
                etq_txt = cd.get("etiqueta", f"BLOQUE {c_i + 1}")
                ce = bt.add_textbox(s, cx + 0.18, top_y + 0.22, cw - 0.36, 0.28, etq_txt, 10.5, True, bt.safe_text_color(acc), bt.FONT_MONO)
                ct = bt.add_textbox(s, cx + 0.18, top_y + 0.56, cw - 0.36, 0.64, cd["titulo"], 16.5, True, bt.COLORS["dark"])
                cb = bt.add_textbox(s, cx + 0.18, top_y + 1.28, cw - 0.36, card_h - 1.44, cd["detalle"], 14 if nc <= 3 else 13, False, bt.COLORS["gray_text"])
                c_anims.append({"shapes": [mc, bar, ce, ct, cb], "effect": "fade", "trigger": "click"})

            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", c_anims)

        elif tipo == "arquitectura":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            bt.add_card(s, 0.6, 1.22, 8.15, 5.16, fill_color=bt.COLORS["zone_project"], border_color=bt.COLORS["border"])
            bt.add_textbox(
                s, 0.80, 1.30, 7.8, 0.28,
                item.get("titulo_canvas", "Proyecto Google Cloud | Flujo de servicios y datos"),
                11, True, bt.COLORS["gray_text"], bt.FONT_MONO,
            )
            zones_order: list[str] = []
            zones_map: dict[str, list[dict[str, Any]]] = {}
            for svc in item.get("servicios_2026", []):
                z = svc["zona"]
                if z not in zones_map:
                    zones_order.append(z)
                    zones_map[z] = []
                zones_map[z].append(svc)
            zones_order = zones_order[:3]
            z_fills = [bt.COLORS["zone_vpc"], bt.COLORS["zone_group"], bt.COLORS["zone_pod"]]
            n_z = max(1, len(zones_order))
            z_w = 2.26 if n_z == 3 else (3.65 if n_z == 2 else 7.6)
            z_gap = 0.44 if n_z > 1 else 0.0
            zone_groups: list[list[Any]] = []
            arrows: list[Any] = []
            for z_idx, z_name in enumerate(zones_order):
                zx = 0.80 + z_idx * (z_w + z_gap)
                z_shapes: list[Any] = [
                    bt.add_card(s, zx, 1.68, z_w, 4.54, fill_color=z_fills[z_idx % len(z_fills)], border_color=bt.COLORS["border"]),
                    bt.add_textbox(s, zx + 0.06, 1.76, z_w - 0.12, 0.30, z_name, 12, True, bt.COLORS["dark"], align=PP_ALIGN.CENTER),
                ]
                for s_idx, svc in enumerate(zones_map[z_name][:2]):
                    sy = 2.14 + s_idx * 2.02
                    tile_x = zx + (z_w - 1.46) / 2.0
                    itype = svc["icon_type"]
                    iid = svc["icon_id"]
                    sub_fn = svc.get("funcion_cotidiana") or svc.get("rol_corto") or "Servicio gestionado"
                    if itype in ("core", "category"):
                        z_shapes.extend(bt.add_icon_tile(s, bt.icon_png(gcp_catalog, itype, iid), tile_x, sy, 1.46, svc["servicio"], sub_fn))
                    else:
                        z_shapes.append(bt.add_card(s, tile_x, sy, 1.46, 1.88, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"]))
                        z_shapes.append(bt.add_textbox(s, tile_x + 0.08, sy + 0.48, 1.30, 0.45, svc["servicio"], 11.5, True, bt.COLORS["dark"], align=PP_ALIGN.CENTER))
                        z_shapes.append(bt.add_textbox(s, tile_x + 0.08, sy + 1.00, 1.30, 0.40, sub_fn, 9.5, False, bt.COLORS["gray_text"], align=PP_ALIGN.CENTER))
                zone_groups.append(z_shapes)
                if z_idx < n_z - 1:
                    arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(zx + z_w + 0.07), Inches(3.75), Inches(0.30), Inches(0.24))
                    arr.fill.solid()
                    arr.fill.fore_color.rgb = bt.COLORS["blue"]
                    arr.line.fill.background()
                    arrows.append(arr)

            bt.add_card(s, 8.98, 1.22, 3.75, 5.16, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            bt.add_textbox(s, 9.22, 1.38, 3.27, 0.38, "Cómo funciona paso a paso", 16, True, bt.COLORS["dark"])
            flow_cards: list[list[Any]] = []
            for f_i, pt_txt in enumerate(item.get("puntos_flujo", [])[:3]):
                fy = 1.90 + f_i * 1.44
                fc = bt.add_card(s, 9.20, fy, 3.31, 1.28, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
                ft = bt.add_textbox(s, 9.34, fy + 0.08, 3.03, 1.12, pt_txt, 12.5, False, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                flow_cards.append([fc, ft])

            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            sa_anims: list[dict[str, Any]] = []
            for z_idx, z_shapes in enumerate(zone_groups):
                if z_idx > 0 and z_idx - 1 < len(arrows):
                    sa_anims.append({"shapes": [arrows[z_idx - 1]], "effect": "wipe_right", "trigger": "click"})
                extra = flow_cards[z_idx] if z_idx < len(flow_cards) else []
                sa_anims.append({"shapes": z_shapes + extra, "effect": "fade", "trigger": "after" if z_idx == 0 else "click"})
            _apply_motion(s, trans_cfg, "morph", sa_anims)

        elif tipo == "comparativa":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            headers = item["encabezados"][:4]
            rows = item.get("filas", [])[:5]
            n_cols = len(headers)
            n_rows = 1 + len(rows)
            tbl_shape = s.shapes.add_table(n_rows, n_cols, Inches(0.6), Inches(1.26), Inches(12.133), Inches(5.10))
            tbl = tbl_shape.table
            first_w = 2.40 if n_cols >= 3 else 4.00
            rem_w = (12.133 - first_w) / max(1, n_cols - 1)
            tbl.columns[0].width = Inches(first_w)
            for c_i in range(1, n_cols):
                tbl.columns[c_i].width = Inches(rem_w)
            hi_col = item.get("col_destacada")
            for c_i, htxt in enumerate(headers):
                cell = tbl.cell(0, c_i)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = htxt
                p.font.name = bt.FONT_MAIN
                p.font.size = Pt(13.5)
                p.font.bold = True
                cell.fill.solid()
                if hi_col is not None and c_i == hi_col:
                    cell.fill.fore_color.rgb = bt.COLORS["green"]
                elif c_i == 0:
                    cell.fill.fore_color.rgb = bt.COLORS["link"]
                else:
                    cell.fill.fore_color.rgb = bt.COLORS["blue"]
                p.font.color.rgb = bt.COLORS["white"]

            for r_i, r_vals in enumerate(rows, 1):
                for c_i in range(n_cols):
                    val = r_vals[c_i] if c_i < len(r_vals) else ""
                    cell = tbl.cell(r_i, c_i)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = cell.text_frame.paragraphs[0]
                    p.text = val
                    p.font.name = bt.FONT_MAIN
                    p.font.size = Pt(13)
                    p.font.bold = (c_i == 0)
                    cell.fill.solid()
                    if hi_col is not None and c_i == hi_col:
                        cell.fill.fore_color.rgb = bt.COLORS["zone_pod"]
                    else:
                        cell.fill.fore_color.rgb = bt.COLORS["surface"] if r_i % 2 == 0 else bt.COLORS["white"]
                    p.font.color.rgb = bt.COLORS["dark"]

            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", [{"shapes": [tbl_shape], "effect": "fade", "trigger": "after"}])

        elif tipo == "pilares":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            bloques = item.get("bloques", [])[:4]
            nb = len(bloques)
            p_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"]]
            anims = []
            if nb == 4:
                coords = [(0.6, 1.24), (6.83, 1.24), (0.6, 3.88), (6.83, 3.88)]
                for b_i, blk in enumerate(bloques):
                    x, y = coords[b_i]
                    acc = _hex_to_rgb(blk.get("color_hex"), p_accents[b_i])
                    if acc == bt.COLORS["dark"]:
                        acc = bt.COLORS["link"]
                    c = bt.add_card(s, x, y, 5.90, 2.48, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.90), Inches(0.08))
                    bar.fill.solid()
                    bar.fill.fore_color.rgb = acc
                    bar.line.fill.background()
                    pt = bt.add_textbox(s, x + 0.24, y + 0.22, 5.42, 0.40, blk.get("pilar") or blk.get("titulo", ""), 17, True, bt.COLORS["dark"])
                    vinetas = blk.get("vinetas") or ([blk["detalle"]] if blk.get("detalle") else [])
                    pp = bt.add_paragraphs(s, x + 0.24, y + 0.74, 5.42, 1.60, vinetas[:3], font_size=14, bold=False, color=bt.COLORS["gray_text"], space_after_pt=6)
                    anims.append({"shapes": [c, bar, pt, pp], "effect": "fade", "trigger": "click"})
            else:
                gap = 0.24
                cw = (12.133 - gap * max(0, nb - 1)) / max(1, nb)
                for b_i, blk in enumerate(bloques):
                    cx = 0.6 + b_i * (cw + gap)
                    acc = _hex_to_rgb(blk.get("color_hex"), p_accents[b_i % len(p_accents)])
                    if acc == bt.COLORS["dark"]:
                        acc = bt.COLORS["link"]
                    c = bt.add_card(s, cx, 1.28, cw, 5.08, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(1.28), Inches(cw), Inches(0.09))
                    bar.fill.solid()
                    bar.fill.fore_color.rgb = acc
                    bar.line.fill.background()
                    pt = bt.add_textbox(s, cx + 0.20, 1.56, cw - 0.40, 0.56, blk.get("pilar") or blk.get("titulo", ""), 17, True, bt.COLORS["dark"])
                    vinetas = blk.get("vinetas") or ([blk["detalle"]] if blk.get("detalle") else [])
                    pp = bt.add_paragraphs(s, cx + 0.20, 2.30, cw - 0.40, 3.80, vinetas[:4], font_size=14, bold=False, color=bt.COLORS["gray_text"], space_after_pt=10)
                    anims.append({"shapes": [c, bar, pt, pp], "effect": "fade", "trigger": "click"})
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", anims)

        elif tipo == "ruta_pasos":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            fases = item.get("fases", [])[:4]
            nf = max(1, len(fases))
            fgap = 0.28
            fw = (12.133 - fgap * (nf - 1)) / nf
            f_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["link"]]
            r_anims = []
            for f_i, f in enumerate(fases):
                fx = 0.6 + f_i * (fw + fgap)
                acc = _hex_to_rgb(f.get("color_hex"), f_accents[f_i % len(f_accents)])
                if acc == bt.COLORS["dark"]:
                    acc = bt.COLORS["link"]
                fc = bt.add_card(s, fx, 1.32, fw, 5.04, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                hdr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(fx), Inches(1.32), Inches(fw), Inches(0.46))
                hdr.fill.solid()
                hdr.fill.fore_color.rgb = acc
                hdr.line.fill.background()
                t_h = bt.add_textbox(
                    s, fx + 0.12, 1.40, fw - 0.24, 0.30, f"ETAPA {f_i + 1} | {f['horizonte']}", 10.5, True,
                    bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"], bt.FONT_MONO,
                )
                t_f = bt.add_textbox(s, fx + 0.16, 1.96, fw - 0.32, 0.56, f["fase"], 17.5, True, bt.COLORS["dark"])
                t_e = bt.add_textbox(s, fx + 0.16, 2.66, fw - 0.32, 3.45, f["entregable"], 14, False, bt.COLORS["gray_text"])
                if f_i > 0:
                    arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(fx - fgap + 0.04), Inches(3.68), Inches(0.20), Inches(0.20))
                    arr.fill.solid()
                    arr.fill.fore_color.rgb = bt.COLORS["blue"]
                    arr.line.fill.background()
                    r_anims.append({"shapes": [arr], "effect": "wipe_right", "trigger": "click"})
                    r_anims.append({"shapes": [fc, hdr, t_h, t_f, t_e], "effect": "fade", "trigger": "click"})
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", r_anims)

        elif tipo == "matriz_capas":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            variante = item.get("variante", "responsabilidad")
            m_anims: list[dict[str, Any]] = []
            if variante == "torre_capas":
                capas = item.get("capas", [])[:6]
                nc = max(1, len(capas))
                c_gap = 0.14
                c_h = min(1.18, (5.14 - c_gap * (nc - 1)) / nc)
                start_y = 1.24 + max(0.0, (5.14 - (nc * c_h + (nc - 1) * c_gap)) / 2.0)
                def_c = [bt.COLORS["red"], bt.COLORS["yellow"], bt.COLORS["green"], bt.COLORS["blue"], bt.COLORS["link"], bt.COLORS["blue"]]
                for l_i, capa in enumerate(capas):
                    cy = start_y + l_i * (c_h + c_gap)
                    acc = _hex_to_rgb(capa.get("color_hex"), def_c[l_i % len(def_c)])
                    if acc == bt.COLORS["dark"]:
                        acc = bt.COLORS["link"]
                    band = bt.add_card(s, 0.6, cy, 12.13, c_h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                    badge = bt.add_card(s, 0.78, cy + 0.14, 0.66, c_h - 0.28, fill_color=acc, border_color=acc)
                    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                    bp = badge.text_frame.paragraphs[0]
                    bp.text = str(capa.get("numero", nc - l_i))
                    bp.font.name = bt.FONT_MAIN
                    bp.font.size = Pt(18)
                    bp.font.bold = True
                    bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                    bp.alignment = PP_ALIGN.CENTER
                    lt = bt.add_textbox(s, 1.64, cy + 0.10, 4.10, c_h - 0.20, capa["titulo"], 15.5, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                    ld = bt.add_textbox(s, 5.88, cy + 0.10, 6.65, c_h - 0.20, capa["detalle"], 13.5, False, bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
                    m_anims.append({"shapes": [band, badge, lt, ld], "effect": "fade", "trigger": "after" if l_i == 0 else "click"})
            else:
                u_lbl = item.get("leyenda_usuario", "Usuario administra")
                p_lbl = item.get("leyenda_proveedor", "Google Cloud administra")
                u_box = bt.add_card(s, 0.6, 1.20, 3.40, 0.34, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"])
                u_box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                up = u_box.text_frame.paragraphs[0]
                up.text = u_lbl
                up.font.name = bt.FONT_MONO
                up.font.size = Pt(10.5)
                up.font.bold = True
                up.font.color.rgb = bt.COLORS["blue"]
                up.alignment = PP_ALIGN.CENTER

                p_box = bt.add_card(s, 4.18, 1.20, 3.60, 0.34, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
                p_box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                pp_l = p_box.text_frame.paragraphs[0]
                pp_l.text = p_lbl
                pp_l.font.name = bt.FONT_MONO
                pp_l.font.size = Pt(10.5)
                pp_l.font.bold = True
                pp_l.font.color.rgb = bt.COLORS["green"]
                pp_l.alignment = PP_ALIGN.CENTER

                cols = item.get("columnas", [])[:4]
                ncols = max(1, len(cols))
                cgap = 0.22
                cw = (12.133 - cgap * (ncols - 1)) / ncols
                for c_i, col in enumerate(cols):
                    cx = 0.6 + c_i * (cw + cgap)
                    col_shapes: list[Any] = []
                    hdr = bt.add_card(s, cx, 1.66, cw, 0.66, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
                    ht = bt.add_textbox(s, cx + 0.10, 1.68, cw - 0.20, 0.32, col["titulo"], 15, True, bt.COLORS["dark"], align=PP_ALIGN.CENTER)
                    hs = bt.add_textbox(s, cx + 0.10, 1.98, cw - 0.20, 0.28, col.get("subtitulo", ""), 11.5, False, bt.COLORS["gray_text"], align=PP_ALIGN.CENTER)
                    col_shapes.extend([hdr, ht, hs])
                    u_layers = col.get("capas_usuario", [])
                    g_layers = col.get("capas_proveedor", [])
                    total_l = max(1, len(u_layers) + len(g_layers))
                    l_gap = 0.08
                    l_h = (3.92 - l_gap * (total_l - 1)) / total_l
                    ly = 2.42
                    for txt_l in u_layers:
                        lb = bt.add_card(s, cx, ly, cw, l_h, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"])
                        lb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                        lp = lb.text_frame.paragraphs[0]
                        lp.text = txt_l
                        lp.font.name = bt.FONT_MAIN
                        lp.font.size = Pt(12.5 if total_l <= 5 else 11.5)
                        lp.font.bold = True
                        lp.font.color.rgb = bt.COLORS["dark"]
                        lp.alignment = PP_ALIGN.CENTER
                        col_shapes.append(lb)
                        ly += l_h + l_gap
                    for txt_g in g_layers:
                        lb = bt.add_card(s, cx, ly, cw, l_h, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
                        lb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                        lp = lb.text_frame.paragraphs[0]
                        lp.text = txt_g
                        lp.font.name = bt.FONT_MAIN
                        lp.font.size = Pt(12.5 if total_l <= 5 else 11.5)
                        lp.font.bold = True
                        lp.font.color.rgb = bt.COLORS["dark"]
                        lp.alignment = PP_ALIGN.CENTER
                        col_shapes.append(lb)
                        ly += l_h + l_gap
                    m_anims.append({"shapes": col_shapes, "effect": "fade", "trigger": "after" if c_i == 0 else "click"})
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", m_anims)

        elif tipo == "repaso_progresivo":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            pregs = item.get("preguntas", [])[:4]
            np = max(1, len(pregs))
            r_anims: list[dict[str, Any]] = []
            pgap = 0.18
            row_h = min(1.52, (5.10 - pgap * (np - 1)) / np)
            for p_i, qitem in enumerate(pregs):
                py = 1.26 + p_i * (row_h + pgap)
                bt.add_card(s, 0.6, py, 6.20, row_h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                etq = qitem.get("etiqueta") or f"PREGUNTA {p_i + 1}"
                bt.add_textbox(s, 0.82, py + 0.12, 5.76, 0.26, etq, 10.5, True, bt.COLORS["blue"], bt.FONT_MONO)
                bt.add_textbox(s, 0.82, py + 0.40, 5.76, row_h - 0.50, qitem["pregunta"], 14, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                ans_c = bt.add_card(s, 7.04, py, 5.69, row_h, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"])
                ans_lbl = bt.add_textbox(s, 7.26, py + 0.12, 5.25, 0.26, "RESPUESTA CLAVE", 10.5, True, bt.COLORS["green"], bt.FONT_MONO)
                ans_txt = bt.add_textbox(s, 7.26, py + 0.40, 5.25, row_h - 0.50, qitem["respuesta"], 13.5, False, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                r_anims.append({"shapes": [ans_c, ans_lbl, ans_txt], "effect": "fade", "trigger": "click"})
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, bool(glossary_cols), glossary_buttons_pending)
            _apply_motion(s, trans_cfg, "morph", r_anims)

        elif tipo == "cierre":
            s = bt.new_content_slide(prs)
            bt.set_slide_bg(s, bt.COLORS["white"])
            bt.add_header(s, item["titular"], active_nav=safe_ch, chapters=chapters)
            c_card = bt.add_card(s, 0.6, 1.22, 12.13, 1.12, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"], border_pt=1.5)
            bt.add_textbox(s, 0.86, 1.30, 4.8, 0.26, item.get("etiqueta_conclusion", "SÍNTESIS Y RESPUESTA FINAL"), 10.5, True, bt.COLORS["green"], bt.FONT_MONO)
            bt.add_textbox(s, 0.86, 1.58, 11.60, 0.66, item.get("conclusion", ""), 14.5, True, bt.COLORS["dark"])

            acciones = item.get("acciones", [])[:4]
            a_headers = item.get("acciones_encabezados") or ["Acción recomendada", "Enfoque / Área", "Horizonte"]
            tbl_shape = s.shapes.add_table(1 + len(acciones), 3, Inches(0.6), Inches(2.52), Inches(12.13), Inches(2.90))
            tbl = tbl_shape.table
            tbl.columns[0].width = Inches(6.93)
            tbl.columns[1].width = Inches(3.00)
            tbl.columns[2].width = Inches(2.20)
            for c_i, htxt in enumerate(a_headers[:3]):
                cell = tbl.cell(0, c_i)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = htxt
                p.font.name = bt.FONT_MAIN
                p.font.size = Pt(13)
                p.font.bold = True
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["blue"]
                p.font.color.rgb = bt.COLORS["white"]

            for r_i, row_vals in enumerate(acciones, 1):
                for c_i in range(3):
                    val = row_vals[c_i] if c_i < len(row_vals) else ""
                    cell = tbl.cell(r_i, c_i)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = cell.text_frame.paragraphs[0]
                    p.text = val
                    p.font.name = bt.FONT_MAIN
                    p.font.size = Pt(13.5)
                    p.font.bold = (c_i == 0)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = bt.COLORS["surface"] if r_i % 2 == 0 else bt.COLORS["white"]
                    p.font.color.rgb = bt.COLORS["dark"]

            has_annex_btns = bool(qa_items or glossary_cols)
            cred_w = 8.30 if has_annex_btns else 12.13
            bt.add_card(s, 0.6, 5.62, cred_w, 0.88, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
            credits_prefix = f"Co-branding: {org} primero | " if org else ""
            bt.add_textbox(
                s, 0.84, 5.70, cred_w - 0.48, 0.72,
                f"{credits_prefix}Créditos: Iconos Google Cloud 2026 (cloud.google.com/icons), Material Symbols (Apache 2.0) y Roboto.",
                11.5, False, bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE,
            )
            if qa_items:
                b_qa = bt.add_pill_button(
                    s, left=9.12 if glossary_cols else 10.68, top=5.76, width=2.05, height=0.58,
                    label="Respaldo ->", fill_color=bt.COLORS["blue"], text_color=bt.COLORS["white"], font_size=12.5,
                )
                closing_buttons_pending.append((b_qa, s))
            if glossary_cols:
                b_gl = bt.add_pill_button(
                    s, left=11.30, top=5.76, width=1.43, height=0.58,
                    label="Glosario", fill_color=bt.COLORS["surface"], text_color=bt.COLORS["blue"],
                    border_color=bt.COLORS["blue"], font_size=11.5, font_name=bt.FONT_MONO,
                )
                glossary_buttons_pending.append(b_gl)
            _add_slide_footer_and_glossary(s, item, page_label, org, chapters, False, glossary_buttons_pending, has_micro=False)
            _apply_motion(s, trans_cfg, "morph", [{"shapes": [c_card], "effect": "pulse", "trigger": "after"}, {"shapes": [tbl_shape], "effect": "fade", "trigger": "click"}])

        bt.set_notes(s, item["notas"])
        slides_by_idx.append(s)
        _track_section(len(prs.slides) - 1, item)

    closing_slide = slides_by_idx[-1] if slides_by_idx else None
    sec_qa, first_idx_slide, glossary_slide = _render_qa_and_glossary(
        prs, qa_items, glossary_cols, closing_slide, trans_cfg, org, body_total + 1, total_pages
    )

    if first_idx_slide is not None:
        for b_qa, _ in closing_buttons_pending:
            b_qa.click_action.target_slide = first_idx_slide
    if glossary_slide is not None:
        for b_gl in glossary_buttons_pending:
            if b_gl is not None:
                b_gl.click_action.target_slide = glossary_slide

    native_sections = [(sec_name, idxs) for sec_name, idxs in body_sections.items() if idxs]
    if sec_qa:
        native_sections.append(("Anexo Q&A y Glosario", sec_qa))
    pm.add_native_sections(prs, native_sections)
    return prs


def render_presentation(spec: dict[str, Any]) -> Presentation:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    gcp_catalog = json.loads(GCP_CATALOG_PATH.read_text(encoding="utf-8"))
    ms_catalog = json.loads(MS_CATALOG_PATH.read_text(encoding="utf-8"))
    validate_spec(spec, gcp_catalog, ms_catalog)

    if "laminas" in spec:
        return render_modular_presentation(spec, tokens, gcp_catalog, ms_catalog)

    slides_data = spec["diapositivas"]
    org = (spec.get("organizacion_autora") or "").strip()
    trans_cfg = spec.get("transiciones") or {"modo": "morph_y_fade", "animaciones_progresivas": True}
    chapters_cfg = spec.get("estructura_capitulos") or []
    ch1_cfg = chapters_cfg[0] if len(chapters_cfg) >= 1 else None
    ch2_cfg = chapters_cfg[1] if len(chapters_cfg) >= 2 else None
    has_ch1_div = bool(ch1_cfg and ch1_cfg.get("incluir_portadilla", True))
    has_ch2_div = bool(ch2_cfg and ch2_cfg.get("incluir_portadilla", True))

    qa_items = slides_data.get("anexo_qa") or spec.get("anexo_qa") or []
    has_mental = bool(slides_data.get("mapa_mental"))
    has_honesty = bool(slides_data.get("alcance_y_objeciones"))
    body_total = (
        8
        + (1 if has_mental else 0)
        + (1 if has_ch1_div else 0)
        + (1 if has_ch2_div else 0)
        + (1 if has_honesty else 0)
    )
    qa_pages = (len(qa_items) + ((len(qa_items) + 5) // 6)) if qa_items else 0
    total_pages = body_total + qa_pages

    prs = Presentation()
    prs.slide_width = Inches(bt.SLIDE_W)
    prs.slide_height = Inches(bt.SLIDE_H)
    bt.apply_theme(prs, tokens)

    sec_intro: list[int] = []
    sec_ch1: list[int] = []
    sec_ch2: list[int] = []
    sec_close: list[int] = []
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
    meta_rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(5.28), Inches(2.50), Inches(0.035))
    meta_rule.fill.solid()
    meta_rule.fill.fore_color.rgb = bt.COLORS["yellow"] if dark_cover else bt.COLORS["blue"]
    meta_rule.line.fill.background()
    cover_meta = f"{org} | {spec['fecha_estimacion']}" if org else f"Google Cloud | {spec['fecha_estimacion']}"
    bt.add_textbox(
        s1, 0.7, 5.44, 11.4, 0.56, cover_meta,
        14, True, bt.COLORS["border"] if dark_cover else bt.COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE,
    )
    bt.add_footer(s1, f"{page_num:02d} / {body_total}", dark_mode=dark_cover, minimal_cover=True)
    bt.set_notes(s1, f"Portada generada desde JSON. Co-branding: {org or 'neutro sin organización'}.")
    _apply_motion(s1, trans_cfg, "fade")
    sec_intro.append(len(prs.slides) - 1)
    page_num += 1

    # 2. Gancho inmediato + Tesis central
    res = slides_data["resumen_ejecutivo"]
    s2 = bt.new_content_slide(prs)
    bt.set_slide_bg(s2, bt.COLORS["white"])
    bt.add_header(s2, res["titular_hallazgo"], active_nav=0)
    bt.add_card(s2, 0.6, 1.22, 12.13, 0.90, fill_color=bt.COLORS["zone_group"], border_color=bt.COLORS["blue"], border_pt=1.5)
    bt.add_textbox(s2, 0.82, 1.28, 3.2, 0.26, "TESIS / PREGUNTA CENTRAL", 10.5, True, bt.COLORS["blue"], bt.FONT_MONO)
    bt.add_textbox(s2, 0.82, 1.56, 11.65, 0.50, res["tesis_central"], 14.5, True, bt.COLORS["dark"])

    bt.add_card(s2, 0.6, 2.26, 5.85, 2.0, fill_color=bt.COLORS["surface"], border_color=bt.COLORS["border"])
    bt.add_textbox(s2, 0.85, 2.40, 5.35, 0.34, "Objetivo e impacto inmediato", 16, True, bt.COLORS["blue"])
    bt.add_textbox(s2, 0.85, 2.80, 5.35, 1.35, res["objetivo"], 13.5, False, bt.COLORS["dark"])

    bt.add_card(s2, 0.6, 4.40, 5.85, 2.04, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
    bt.add_textbox(s2, 0.85, 4.54, 5.35, 0.34, "Qué habilita para negocio e ingeniería", 16, True, bt.COLORS["dark"])
    bt.add_textbox(s2, 0.85, 4.94, 5.35, 1.40, res["impacto"], 13.5, False, bt.COLORS["gray_text"])

    s2_anims = []
    for idx, met in enumerate(res["metricas"]):
        y = 2.26 + idx * 1.42
        accent = _hex_to_rgb(met.get("color_hex", "#4285F4"))
        if accent == bt.COLORS["dark"]:
            accent = bt.COLORS["link"]
        mc = bt.add_card(s2, 6.72, y, 6.01, 1.30, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        strip = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.72), Inches(y), Inches(0.12), Inches(1.30))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        mv = bt.add_textbox(s2, 6.96, y + 0.12, 2.10, 1.00, met["valor"], 26, True, bt.safe_text_color(accent), anchor=MSO_ANCHOR.MIDDLE)
        ml = bt.add_textbox(s2, 9.15, y + 0.14, 3.40, 0.36, met["etiqueta"], 15, True, bt.COLORS["dark"])
        mr = bt.add_textbox(
            s2, 9.15, y + 0.52, 3.40, 0.70,
            f"{met['referencia_comparativa']} ({met['veredicto']})", 12.5, False, bt.COLORS["gray_text"],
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
        accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["red"], bt.COLORS["link"], bt.COLORS["blue"]]
        sm_anims = []
        if n >= 5:
            top_n, bot_n = 3, n - 3
            top_w, top_gap = 3.88, 0.246
            bot_w = 4.60 if bot_n == 2 else top_w
            bot_gap = 0.40 if bot_n == 2 else top_gap
            bot_start = (bt.SLIDE_W - (bot_n * bot_w + (bot_n - 1) * bot_gap)) / 2.0
            for idx, blk in enumerate(blocks):
                if idx < top_n:
                    x, y, w, h = 0.6 + idx * (top_w + top_gap), 1.32, top_w, 2.38
                else:
                    x, y, w, h = bot_start + (idx - top_n) * (bot_w + bot_gap), 3.88, bot_w, 2.38
                acc = accents[idx % len(accents)]
                bc = bt.add_card(sm, x, y, w, h, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                badge = bt.add_card(sm, x + 0.22, y + 0.22, 0.56, 0.56, fill_color=acc, border_color=acc)
                badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                bp = badge.text_frame.paragraphs[0]
                bp.text = str(blk["numero"])
                bp.font.name = bt.FONT_MAIN
                bp.font.size = Pt(18)
                bp.font.bold = True
                bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                bp.alignment = PP_ALIGN.CENTER
                bt1 = bt.add_textbox(sm, x + 0.90, y + 0.26, w - 1.12, 0.46, blk["titulo_corto"], 16.5, True, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
                bt2 = bt.add_textbox(sm, x + 0.22, y + 0.92, w - 0.44, h - 1.08, blk["subtitulo_cotidiano"], 14, False, bt.COLORS["gray_text"])
                sm_anims.append({"shapes": [bc, badge, bt1, bt2], "effect": "fade", "trigger": "click"})
        else:
            gap = 0.24
            w = (12.13 - gap * (n - 1)) / n
            for idx, blk in enumerate(blocks):
                x = 0.6 + idx * (w + gap)
                acc = accents[idx % len(accents)]
                bc = bt.add_card(sm, x, 1.38, w, 4.90, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
                badge = bt.add_card(sm, x + 0.20, 1.62, 0.56, 0.56, fill_color=acc, border_color=acc)
                badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
                bp = badge.text_frame.paragraphs[0]
                bp.text = str(blk["numero"])
                bp.font.name = bt.FONT_MAIN
                bp.font.size = Pt(18)
                bp.font.bold = True
                bp.font.color.rgb = bt.COLORS["dark"] if acc == bt.COLORS["yellow"] else bt.COLORS["white"]
                bp.alignment = PP_ALIGN.CENTER
                bt1 = bt.add_textbox(sm, x + 0.20, 2.38, w - 0.40, 0.52, blk["titulo_corto"], 16.5, True, bt.COLORS["dark"])
                bt2 = bt.add_textbox(sm, x + 0.20, 3.00, w - 0.40, 2.90, blk["subtitulo_cotidiano"], 14, False, bt.COLORS["gray_text"])
                sm_anims.append({"shapes": [bc, badge, bt1, bt2], "effect": "fade", "trigger": "click"})
        bt.add_micro_bar(sm, "Estructura pensada para alinear decisiones de negocio e ingeniería.")
        bt.add_footer(sm, f"{page_num:02d} / {body_total}", author_org=org or None)
        bt.set_notes(sm, "Mapa mental generado desde JSON.")
        _apply_motion(sm, trans_cfg, "morph", sm_anims)
        sec_intro.append(len(prs.slides) - 1)
        page_num += 1

    # Portadilla Capitulo 01 opcional
    ch1_subs = ch1_cfg["subsecciones"] if ch1_cfg else bt.SUBSECTIONS_CH1
    if has_ch1_div:
        subs_pairs = [(s_t, "Subsección del capítulo") for s_t in ch1_subs[:3]]
        bt.build_chapter_divider(
            prs, chapter_idx=1, chapter_num=ch1_cfg["numero"], chapter_title=ch1_cfg["titulo"],
            chapter_subtitle=ch1_cfg["subtitulo"], subsections=subs_pairs, page_num=page_num,
            body_total=body_total, author_org=org or None,
        )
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

    # Portadilla Capitulo 02 opcional
    ch2_subs = ch2_cfg["subsecciones"] if ch2_cfg else bt.SUBSECTIONS_CH2
    if has_ch2_div:
        subs_pairs = [(s_t, "Subsección del capítulo") for s_t in ch2_subs[:3]]
        bt.build_chapter_divider(
            prs, chapter_idx=2, chapter_num=ch2_cfg["numero"], chapter_title=ch2_cfg["titulo"],
            chapter_subtitle=ch2_cfg["subtitulo"], subsections=subs_pairs, page_num=page_num,
            body_total=body_total, author_org=org or None,
        )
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
    f_accents = [bt.COLORS["blue"], bt.COLORS["green"], bt.COLORS["yellow"], bt.COLORS["link"]]
    nf = len(fases)
    fgap = 0.28
    fw = (12.13 - fgap * (nf - 1)) / nf
    sr_anims = []
    for idx, f in enumerate(fases):
        x = 0.6 + idx * (fw + fgap)
        acc = f_accents[idx % len(f_accents)]
        fc = bt.add_card(sr, x, 1.34, fw, 4.98, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
        hdr = sr.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.34), Inches(fw), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = acc
        hdr.line.fill.background()
        t_h = bt.add_textbox(sr, x + 0.12, 1.42, fw - 0.24, 0.30, f"FASE {idx + 1} | {f['horizonte']}", 10.5, True, bt.COLORS["white"] if acc != bt.COLORS["yellow"] else bt.COLORS["dark"], bt.FONT_MONO)
        t_f = bt.add_textbox(sr, x + 0.16, 1.98, fw - 0.32, 0.45, f["fase"], 17.5, True, bt.COLORS["dark"])
        t_e = bt.add_textbox(sr, x + 0.16, 2.58, fw - 0.32, 3.25, f["entregable"], 14, False, bt.COLORS["gray_text"])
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

    # 9. Honestidad estrategica opcional
    if has_honesty:
        alc = slides_data["alcance_y_objeciones"]
        sh = bt.new_content_slide(prs)
        bt.set_slide_bg(sh, bt.COLORS["white"])
        bt.add_header(sh, alc["titular_hallazgo"], active_nav=2)
        bt.add_textbox(sh, 0.6, 1.24, 5.8, 0.34, "Alcance por etapas", 16, True, bt.COLORS["dark"])
        st_cols = [(bt.COLORS["zone_pod"], bt.COLORS["green"]), (bt.COLORS["zone_group"], bt.COLORS["blue"]), (bt.COLORS["surface"], bt.COLORS["link"])]
        for idx, st_txt in enumerate(alc["etapas"][:3]):
            y = 1.66 + idx * 1.60
            fill, acc = st_cols[idx]
            bt.add_card(sh, 0.6, y, 5.85, 1.42, fill_color=fill, border_color=acc)
            bt.add_textbox(sh, 0.84, y + 0.16, 5.35, 1.10, st_txt, 14, False, bt.COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)

        bt.add_textbox(sh, 6.80, 1.24, 5.9, 0.34, "Objeciones anticipadas en sala", 16, True, bt.COLORS["dark"])
        sh_anims = []
        for idx, obj in enumerate(alc["objeciones"][:2]):
            y = 1.66 + idx * 2.40
            oc = bt.add_card(sh, 6.80, y, 5.93, 2.22, fill_color=bt.COLORS["white"], border_color=bt.COLORS["border"])
            oq = bt.add_textbox(sh, 7.04, y + 0.22, 5.45, 0.64, obj["pregunta_probable"], 15, True, bt.COLORS["blue"])
            oa = bt.add_textbox(sh, 7.04, y + 0.96, 5.45, 1.08, obj["respuesta_directa"], 14, False, bt.COLORS["gray_text"])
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

    # 10. Cierre circular y Proximos pasos
    prox = slides_data["proximos_pasos"]
    sp = bt.new_content_slide(prs)
    bt.set_slide_bg(sp, bt.COLORS["white"])
    bt.add_header(sp, prox["titular_hallazgo"], active_nav=3)
    c_card = bt.add_card(sp, 0.6, 1.22, 12.13, 1.08, fill_color=bt.COLORS["zone_pod"], border_color=bt.COLORS["green"], border_pt=1.5)
    bt.add_textbox(sp, 0.84, 1.30, 4.5, 0.26, "CONCLUSIÓN EJECUTIVA", 10.5, True, bt.COLORS["green"], bt.FONT_MONO)
    bt.add_textbox(sp, 0.84, 1.58, 11.65, 0.64, prox["cierre_circular"], 14, True, bt.COLORS["dark"])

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
            p.font.size = Pt(13.5 if r_idx > 0 else 13)
            p.font.bold = r_idx == 0 or c_idx == 0
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = bt.COLORS["blue"]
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

    sec_qa, _, _ = _render_qa_and_glossary(
        prs, qa_items, spec.get("glosario"), None, trans_cfg, org, page_num, total_pages
    )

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
        description="Renderiza una presentación .pptx GCP 2026 desde JSON (modo clásico o modular sin límite de láminas)."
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
