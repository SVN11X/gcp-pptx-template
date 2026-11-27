#!/usr/bin/env python3
"""Genera las plantillas PowerPoint (.pptx y .potx) de Google Cloud para humanos y Copilot."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "brand-kit" / "brand-tokens.json"
CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
TEMPLATES_DIR = ROOT / "templates"

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

SLIDE_W = 13.333
SLIDE_H = 7.5

COLORS = {
    "white": RGBColor(0xFF, 0xFF, 0xFF),
    "dark": RGBColor(0x1F, 0x1F, 0x1F),
    "surface": RGBColor(0xF2, 0xF2, 0xF2),
    "gray_text": RGBColor(0x47, 0x47, 0x47),
    "blue": RGBColor(0x42, 0x85, 0xF4),
    "green": RGBColor(0x34, 0xA8, 0x53),
    "yellow": RGBColor(0xFB, 0xBC, 0x04),
    "red": RGBColor(0xEA, 0x43, 0x35),
    "border": RGBColor(0xE3, 0xE3, 0xE3),
    "tech_gray": RGBColor(0x75, 0x75, 0x75),
    "link": RGBColor(0x1A, 0x73, 0xE8),
    "visited": RGBColor(0x5F, 0x63, 0x68),
    "zone_project": RGBColor(0xF6, 0xF6, 0xF6),
    "zone_group": RGBColor(0xE3, 0xF2, 0xFD),
    "zone_az": RGBColor(0xFF, 0xF3, 0xE0),
    "zone_vpc": RGBColor(0xED, 0xE7, 0xF6),
    "zone_gke": RGBColor(0xFC, 0xE4, 0xEC),
    "zone_pod": RGBColor(0xE8, 0xF5, 0xE9),
    "zone_region": RGBColor(0xEC, 0xEF, 0xF1),
    "zone_fw": RGBColor(0xFB, 0xE9, 0xE7),
    "zone_onprem": RGBColor(0xEF, 0xEB, 0xE9),
}

FONT_MAIN = "Roboto"
FONT_MONO = "Roboto Mono"

NAV_SECTIONS = [
    "1. Impacto",
    "2. Arquitectura",
    "3. Valor y Seguridad",
    "4. FinOps y Plan",
]


def apply_theme(prs: Presentation, tokens: dict) -> None:
    """Inyecta los 12 colores exactos y la fuente Roboto en ppt/theme/theme1.xml."""
    theme_colors = tokens["powerpoint_theme_colors"]
    master = prs.slide_masters[0]
    theme_part = None
    for rel in master.part.rels.values():
        if "theme" in rel.reltype:
            theme_part = rel.target_part
            break
    if theme_part is None:
        raise RuntimeError("No se encontro theme1.xml en el patron de diapositivas.")

    root = etree.fromstring(theme_part.blob)
    root.set("name", "Google Cloud Ecosystem 2026")

    clr_scheme = root.find(f".//{{{A_NS}}}clrScheme")
    if clr_scheme is None:
        raise RuntimeError("No se encontro a:clrScheme en theme1.xml.")
    clr_scheme.set("name", "Google Cloud Ecosystem 2026")

    for slot, meta in theme_colors.items():
        slot_el = clr_scheme.find(f"{{{A_NS}}}{slot}")
        if slot_el is None:
            continue
        for child in list(slot_el):
            slot_el.remove(child)
        srgb = etree.SubElement(slot_el, f"{{{A_NS}}}srgbClr")
        srgb.set("val", meta["hex"].lstrip("#").upper())

    font_scheme = root.find(f".//{{{A_NS}}}fontScheme")
    if font_scheme is not None:
        font_scheme.set("name", FONT_MAIN)
        for tag in ("majorFont", "minorFont"):
            section = font_scheme.find(f"{{{A_NS}}}{tag}")
            if section is not None:
                latin = section.find(f"{{{A_NS}}}latin")
                if latin is not None:
                    latin.set("typeface", FONT_MAIN)

    theme_part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def icon_png(catalog: dict, icon_type: str, icon_id: str) -> Path:
    group = "core_icons" if icon_type == "core" else "category_icons"
    for item in catalog[group]:
        if item["id"] == icon_id:
            path = ROOT / item["png"]
            if not path.exists():
                raise FileNotFoundError(f"No existe el icono PNG: {path}")
            return path
    raise KeyError(f"Icono no catalogado: {icon_type}/{icon_id}")


def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def prune_unused_placeholders(slide, keep_idxs: set[int]) -> None:
    """Elimina marcadores auxiliares (fecha, pie, número) heredados del layout si no se usan."""
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx not in keep_idxs:
            sp = ph._element
            parent = sp.getparent()
            if parent is not None:
                parent.remove(sp)


def style_placeholder(
    shape,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: int,
    bold: bool,
    color: RGBColor,
    font_name: str = FONT_MAIN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    shape.left = Inches(left)
    shape.top = Inches(top)
    shape.width = Inches(width)
    shape.height = Inches(height)
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return shape


def add_top_accent_bar(slide, height: float = 0.06) -> None:
    colors = [COLORS["blue"], COLORS["red"], COLORS["yellow"], COLORS["green"]]
    seg_w = SLIDE_W / 4.0
    for idx, col in enumerate(colors):
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(idx * seg_w),
            Inches(0.0),
            Inches(seg_w + 0.002),
            Inches(height),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = col
        shape.line.fill.background()


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: int = 14,
    bold: bool = False,
    color: RGBColor = COLORS["dark"],
    font_name: str = FONT_MAIN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor = COLORS["white"],
    border_color: RGBColor | None = COLORS["border"],
    rounded: bool = True,
    border_pt: float = 1.0,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    card = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color is not None:
        card.line.color.rgb = border_color
        card.line.width = Pt(border_pt)
    else:
        card.line.fill.background()
    return card


def add_section_nav(slide, active_idx: int | None, extra_label: str | None = None) -> None:
    """Barra superior discreta de orientación multinivel."""
    if extra_label is not None:
        pill = add_card(slide, 0.6, 0.13, 3.8, 0.28, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
        p = pill.text_frame.paragraphs[0]
        p.text = extra_label
        p.font.name = FONT_MONO
        p.font.size = Pt(9)
        p.font.bold = True
        p.font.color.rgb = COLORS["blue"]
        p.alignment = PP_ALIGN.CENTER
        return

    pill_w = 2.95
    gap = 0.11
    for idx, label in enumerate(NAV_SECTIONS):
        x = 0.6 + idx * (pill_w + gap)
        is_active = idx == active_idx
        fill = COLORS["blue"] if is_active else COLORS["surface"]
        border = COLORS["blue"] if is_active else COLORS["border"]
        txt_col = COLORS["white"] if is_active else COLORS["tech_gray"]
        pill = add_card(slide, x, 0.13, pill_w, 0.27, fill_color=fill, border_color=border)
        p = pill.text_frame.paragraphs[0]
        p.text = label.upper()
        p.font.name = FONT_MONO
        p.font.size = Pt(9)
        p.font.bold = is_active
        p.font.color.rgb = txt_col
        p.alignment = PP_ALIGN.CENTER


def add_header(
    slide,
    assertion_title: str,
    active_nav: int | None = None,
    nav_label: str | None = None,
) -> None:
    """Encabezado estándar usando marcador TITLE nativo del patrón de diapositivas."""
    add_top_accent_bar(slide, height=0.06)
    add_section_nav(slide, active_nav, extra_label=nav_label)
    prune_unused_placeholders(slide, {0})
    title_shape = slide.shapes.title
    style_placeholder(
        title_shape,
        left=0.6,
        top=0.45,
        width=12.13,
        height=0.62,
        text=assertion_title,
        font_size=20,
        bold=True,
        color=COLORS["dark"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.11), Inches(12.133), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS["border"]
    line.line.fill.background()


def add_micro_bar(slide, text: str, kind: str = "glossary") -> None:
    """Franja discreta para glosario de siglas o micro-justificación (regla mixta)."""
    fill = COLORS["zone_group"] if kind == "why" else COLORS["surface"]
    border = COLORS["blue"] if kind == "why" else COLORS["border"]
    txt_col = COLORS["dark"] if kind == "why" else COLORS["gray_text"]
    add_card(slide, 0.6, 6.62, 12.13, 0.34, fill_color=fill, border_color=border)
    add_textbox(
        slide,
        left=0.75,
        top=6.64,
        width=11.83,
        height=0.30,
        text=text,
        font_size=10,
        bold=(kind == "why"),
        color=txt_col,
        font_name=FONT_MONO,
        anchor=MSO_ANCHOR.MIDDLE,
    )


def add_footer(slide, page_label: str, dark_mode: bool = False, author_org: str = "[Tu Organización]") -> None:
    text_col = COLORS["white"] if dark_mode else COLORS["tech_gray"]
    left_txt = f"{author_org}  |  Arquitectura sobre Google Cloud (Sistema 2026)"
    add_textbox(
        slide,
        left=0.6,
        top=7.06,
        width=9.5,
        height=0.3,
        text=left_txt,
        font_size=9,
        color=text_col,
    )
    add_textbox(
        slide,
        left=10.5,
        top=7.06,
        width=2.23,
        height=0.3,
        text=page_label,
        font_size=9,
        color=text_col,
        align=PP_ALIGN.RIGHT,
    )


def set_notes(slide, note_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = note_text


def add_icon_tile(
    slide,
    png_path: Path,
    left: float,
    top: float,
    size: float,
    label: str,
    sublabel: str | None = None,
) -> None:
    add_card(slide, left, top, size, size + (0.48 if sublabel else 0.34), fill_color=COLORS["white"])
    icon_w = size * 0.56
    icon_x = left + (size - icon_w) / 2.0
    slide.shapes.add_picture(str(png_path), Inches(icon_x), Inches(top + 0.10), width=Inches(icon_w))
    add_textbox(
        slide,
        left=left + 0.04,
        top=top + icon_w + 0.12,
        width=size - 0.08,
        height=0.28,
        text=label,
        font_size=10,
        bold=True,
        color=COLORS["dark"],
        align=PP_ALIGN.CENTER,
    )
    if sublabel:
        add_textbox(
            slide,
            left=left + 0.04,
            top=top + icon_w + 0.36,
            width=size - 0.08,
            height=0.22,
            text=sublabel,
            font_size=8,
            color=COLORS["tech_gray"],
            font_name=FONT_MONO,
            align=PP_ALIGN.CENTER,
        )


def new_content_slide(prs: Presentation):
    """Crea una diapositiva con el layout Title Only (marcador TITLE nativo para Copilot)."""
    return prs.slides.add_slide(prs.slide_layouts[5])


def build_slide_1_cover(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    set_slide_bg(slide, COLORS["white"])
    add_top_accent_bar(slide, height=0.10)
    prune_unused_placeholders(slide, {0, 1})

    slot_a = add_card(slide, 0.7, 0.55, 2.4, 0.62, fill_color=COLORS["surface"], border_color=COLORS["border"])
    slot_a.text_frame.paragraphs[0].text = "[Tu Logotipo Primero]"
    slot_a.text_frame.paragraphs[0].font.name = FONT_MAIN
    slot_a.text_frame.paragraphs[0].font.size = Pt(11)
    slot_a.text_frame.paragraphs[0].font.bold = True
    slot_a.text_frame.paragraphs[0].font.color.rgb = COLORS["dark"]
    slot_a.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    slot_b = add_card(slide, 3.3, 0.55, 2.4, 0.62, fill_color=COLORS["white"], border_color=COLORS["border"])
    slot_b.text_frame.paragraphs[0].text = "Google Cloud"
    slot_b.text_frame.paragraphs[0].font.name = FONT_MAIN
    slot_b.text_frame.paragraphs[0].font.size = Pt(11)
    slot_b.text_frame.paragraphs[0].font.bold = True
    slot_b.text_frame.paragraphs[0].font.color.rgb = COLORS["gray_text"]
    slot_b.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    add_textbox(
        slide,
        left=0.7,
        top=1.80,
        width=9.5,
        height=0.35,
        text="PROPUESTA EJECUTIVA Y ARQUITECTURA CLOUD",
        font_size=12,
        bold=True,
        color=COLORS["blue"],
        font_name=FONT_MONO,
    )
    style_placeholder(
        slide.shapes.title,
        left=0.7,
        top=2.25,
        width=11.6,
        height=1.55,
        text="Modernización en Google Cloud con Menor Costo Operativo",
        font_size=34,
        bold=True,
        color=COLORS["dark"],
    )
    style_placeholder(
        slide.placeholders[1],
        left=0.7,
        top=3.95,
        width=10.6,
        height=0.85,
        text="Propuesta para audiencias directivas y técnicas · Título máximo 8 palabras orientado al resultado",
        font_size=16,
        bold=False,
        color=COLORS["gray_text"],
    )

    add_card(slide, 0.7, 5.40, 11.9, 0.95, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(
        slide,
        left=0.95,
        top=5.55,
        width=11.4,
        height=0.65,
        text="Autor / Equipo responsable   •   Cliente / Comité   •   Noviembre 2026   •   Iconografía GCP 2026",
        font_size=13,
        color=COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, f"1 / {total_pages}")
    set_notes(slide, note_text)


def build_slide_2_hook_and_thesis(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Google Cloud reduce 32% el costo operativo y baja la latencia p95 a menos de 120 ms",
        active_nav=0,
    )

    add_card(slide, 0.6, 1.24, 12.13, 0.88, fill_color=COLORS["zone_group"], border_color=COLORS["blue"], border_pt=1.5)
    add_textbox(slide, 0.82, 1.30, 2.5, 0.26, "TESIS / PREGUNTA CENTRAL", 10, True, COLORS["blue"], FONT_MONO)
    add_textbox(
        slide,
        0.82,
        1.56,
        11.65,
        0.48,
        "¿Es viable migrar nuestras cargas críticas en 14 semanas sin interrumpir la operación y recuperando la inversión en el primer año?",
        14,
        True,
        COLORS["dark"],
    )

    add_card(slide, 0.6, 2.26, 5.85, 2.0, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 2.40, 5.35, 0.32, "Impacto demostrado antes que teoría", 15, True, COLORS["blue"])
    add_textbox(
        slide,
        0.85,
        2.78,
        5.35,
        1.35,
        "El piloto sobre servicios gestionados eliminó picos de saturación en horas pico y liberó 6 horas semanales del equipo de plataforma para producto.",
        13,
        False,
        COLORS["dark"],
    )

    add_card(slide, 0.6, 4.40, 5.85, 2.08, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 4.54, 5.35, 0.32, "Qué resuelve para negocio e ingeniería", 15, True, COLORS["dark"])
    add_textbox(
        slide,
        0.85,
        4.92,
        5.35,
        1.42,
        "• Negocio: menor gasto mensual y tiempo de salida 2x más rápido.\n"
        "• Ingeniería: sin gestión manual de servidores ni parches base.\n"
        "• Gobierno: visibilidad unificada bajo Organización y Proyecto.",
        13,
        False,
        COLORS["gray_text"],
    )

    kpis = [
        ("-32%", "Costo operativo mensual", "Antes: $13,600/mes  ->  Meta GCP: $9,250/mes (Ahorro $4,350)", COLORS["green"]),
        ("< 120 ms", "Latencia p95 en APIs", "Antes: 310 ms p95  ->  Piloto: 2.6x más rápido en picos", COLORS["blue"]),
        ("99.95%", "Disponibilidad objetivo", "Estándar multi-zona sin mantenimiento planificado manual", COLORS["dark"]),
    ]
    for idx, (metric, title, comp, accent) in enumerate(kpis):
        y = 2.26 + idx * 1.44
        add_card(slide, 6.72, y, 6.01, 1.32, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.72), Inches(y), Inches(0.12), Inches(1.32))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        add_textbox(slide, 7.00, y + 0.14, 2.05, 0.96, metric, 26, True, accent, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, 9.15, y + 0.16, 3.40, 0.36, title, 14, True, COLORS["dark"])
        add_textbox(slide, 9.15, y + 0.56, 3.40, 0.64, comp, 11, False, COLORS["gray_text"])

    add_micro_bar(slide, "Regla de 3 Números Ancla: supuestos completos, tamaños de máquina y p95 por endpoint viven en Notas del orador.")
    add_footer(slide, f"2 / {total_pages}")
    set_notes(
        slide,
        note_text
        + "\n\nDICCIONARIO TÉCNICO (FUERA DE PANTALLA): Base de cálculo sobre cargas web API + analítica en us-central1 / southamerica-east1; "
        "latencia medida con pruebas de carga sintéticas p95 durante 14 días; ahorro considera CUD a 1 año y auto-escalado a cero en entornos no productivos.",
    )


def build_slide_3_architecture(prs: Presentation, catalog: dict, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Una arquitectura gestionada izquierda a derecha reduce 70% la carga operativa",
        active_nav=1,
    )

    add_card(slide, 0.6, 1.24, 8.15, 5.26, fill_color=COLORS["zone_project"], border_color=COLORS["border"])
    add_textbox(
        slide,
        0.80,
        1.33,
        7.8,
        0.28,
        "Proyecto Google Cloud (Región: southamerica-east1) — Flujo izquierda a derecha",
        10,
        True,
        COLORS["gray_text"],
        FONT_MONO,
    )

    add_card(slide, 0.82, 1.72, 2.2, 4.58, fill_color=COLORS["zone_vpc"], border_color=COLORS["border"])
    add_textbox(slide, 0.92, 1.80, 2.0, 0.28, "1. Red y Borde (VPC)", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "category", "networking"), 1.22, 2.22, 1.40, "Cloud Armor + LB", "Categoría: Networking")
    add_icon_tile(slide, icon_png(catalog, "category", "security-identity"), 1.22, 4.24, 1.40, "Cloud IAM", "Seguridad")

    arr1 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.10), Inches(3.75), Inches(0.32), Inches(0.24))
    arr1.fill.solid()
    arr1.fill.fore_color.rgb = COLORS["blue"]
    arr1.line.fill.background()

    add_card(slide, 3.50, 1.72, 2.3, 4.58, fill_color=COLORS["zone_group"], border_color=COLORS["border"])
    add_textbox(slide, 3.60, 1.80, 2.1, 0.28, "2. Cómputo gestionado", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "core", "cloud-run"), 3.95, 2.22, 1.40, "Cloud Run", "Core (4 colores)")
    add_icon_tile(slide, icon_png(catalog, "core", "gke"), 3.95, 4.24, 1.40, "GKE", "Core (4 colores)")

    arr2 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5.88), Inches(3.75), Inches(0.32), Inches(0.24))
    arr2.fill.solid()
    arr2.fill.fore_color.rgb = COLORS["blue"]
    arr2.line.fill.background()

    add_card(slide, 6.28, 1.72, 2.25, 4.58, fill_color=COLORS["zone_pod"], border_color=COLORS["border"])
    add_textbox(slide, 6.38, 1.80, 2.05, 0.28, "3. Datos e IA", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "core", "bigquery"), 6.70, 2.22, 1.40, "BigQuery", "Core (4 colores)")
    add_icon_tile(slide, icon_png(catalog, "core", "vertex-ai"), 6.70, 4.24, 1.40, "Vertex AI", "Core (4 colores)")

    add_card(slide, 9.0, 1.24, 3.73, 5.26, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 9.24, 1.40, 3.25, 0.36, "Flujo en lenguaje simple (3 pasos)", 15, True, COLORS["dark"])

    flow_points = [
        ("1. Ingreso filtrado", "Cada solicitud pasa primero por Cloud Armor (escudo WAF) antes de entrar a la red privada."),
        ("2. Ejecución elástica", "Cloud Run y GKE escalan según demanda sin mantener servidores vacíos de noche."),
        ("3. Analítica e IA listas", "Los eventos llegan a BigQuery para reportes diarios y habilitan modelos en Vertex AI."),
    ]
    for idx, (head, body) in enumerate(flow_points):
        y = 1.92 + idx * 1.46
        add_card(slide, 9.22, y, 3.28, 1.28, fill_color=COLORS["surface"], border_color=COLORS["border"])
        add_textbox(slide, 9.38, y + 0.12, 2.96, 0.32, head, 13, True, COLORS["blue"])
        add_textbox(slide, 9.38, y + 0.46, 2.96, 0.72, body, 11, False, COLORS["gray_text"])

    add_micro_bar(
        slide,
        "¿Por qué Cloud Run + GKE?: pago por uso en APIs y portabilidad en contenedores  |  VPC: red privada · LB: balanceador · WAF: firewall web",
        kind="why",
    )
    add_footer(slide, f"3 / {total_pages}")
    set_notes(
        slide,
        note_text
        + "\n\nDICCIONARIO TÉCNICO: Subredes dedicadas /24 en southamerica-east1; Private Service Connect hacia Cloud SQL/BigQuery; Artifact Registry para imágenes firmadas.",
    )


def build_slide_4_comparison(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Servicios administrados reemplazan capacidad fija por escalado automático y gasto variable",
        active_nav=2,
    )

    add_card(slide, 0.6, 1.26, 5.9, 0.52, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.34, 5.4, 0.36, "Situación actual (Capacidad fija)", 14, True, COLORS["gray_text"])

    add_card(slide, 6.83, 1.26, 5.9, 0.52, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    add_textbox(slide, 7.08, 1.34, 5.4, 0.36, "Propuesta Google Cloud (Elástica y gestionada)", 14, True, COLORS["blue"])

    rows = [
        ("Escalabilidad", "Capacidad fija dimensionada para el pico anual.", "Auto-escalado en Cloud Run y GKE pago por uso real.", "VEREDICTO: 4x más ágil"),
        ("Operación diaria", "Parches, respaldos y balanceadores manuales.", "Plataforma gestionada libera 70% del tiempo operativo.", "VEREDICTO: -6h / semana"),
        ("Seguridad", "Controles aislados y rotación manual de llaves.", "IAM granular, Cloud KMS y Secret Manager unificados.", "VEREDICTO: Auditoría continua"),
        ("Predictibilidad de costo", "Gasto constante incluso en horas valle.", "Presupuestos FinOps, alertas y compromisos CUD.", "VEREDICTO: -32% mensual"),
    ]

    for idx, (aspect, current_txt, gcp_txt, verdict) in enumerate(rows):
        y = 1.92 + idx * 1.13
        add_card(slide, 0.6, y, 5.9, 0.98, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 0.82, y + 0.10, 5.45, 0.28, aspect, 12, True, COLORS["dark"])
        add_textbox(slide, 0.82, y + 0.40, 5.45, 0.48, current_txt, 12, False, COLORS["gray_text"])

        add_card(slide, 6.83, y, 5.9, 0.98, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 7.05, y + 0.10, 3.25, 0.28, f"{aspect} en GCP", 12, True, COLORS["green"])
        badge = add_card(slide, 10.38, y + 0.08, 2.20, 0.28, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
        bp = badge.text_frame.paragraphs[0]
        bp.text = verdict
        bp.font.name = FONT_MONO
        bp.font.size = Pt(8)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["green"]
        bp.alignment = PP_ALIGN.CENTER
        add_textbox(slide, 7.05, y + 0.42, 5.45, 0.46, gcp_txt, 12, False, COLORS["dark"])

    add_micro_bar(slide, "Consolidación Dato -> Significado -> Impacto: cada fila incluye un veredicto verificable sin obligar cálculos mentales.")
    add_footer(slide, f"4 / {total_pages}")
    set_notes(slide, note_text)


def build_slide_5_security(prs: Presentation, catalog: dict, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Cuatro capas de defensa protegen identidad, red, cifrado y auditoría por defecto",
        active_nav=2,
    )

    blocks = [
        (
            "1. Identidad y Acceso (IAM)",
            icon_png(catalog, "category", "security-identity"),
            COLORS["blue"],
            [
                "Mínimo privilegio en Cloud IAM por Proyecto y Carpeta.",
                "Workload Identity Federation elimina llaves estáticas.",
                "Acceso interno validado con Identity-Aware Proxy.",
            ],
        ),
        (
            "2. Red y Perímetro (VPC)",
            icon_png(catalog, "category", "networking"),
            COLORS["green"],
            [
                "Segmentación estricta de subredes en Virtual Private Cloud.",
                "Cloud Armor bloquea tráfico malicioso DDoS y WAF.",
                "Tráfico interno privado vía Private Service Connect.",
            ],
        ),
        (
            "3. Cifrado y Secretos (KMS)",
            icon_png(catalog, "core", "security-command-center"),
            COLORS["yellow"],
            [
                "Secret Manager rota contraseñas y tokens automáticamente.",
                "Llaves gestionadas por cliente (CMEK) en Cloud KMS.",
                "Detección continua de desvíos en Security Command Center.",
            ],
        ),
        (
            "4. Observabilidad y Auditoría",
            icon_png(catalog, "category", "observability"),
            COLORS["red"],
            [
                "Registro inmutable de acciones en Cloud Audit Logs.",
                "Alertas tempranas de anomalías en Cloud Monitoring.",
                "Retención centralizada de eventos en Cloud Logging.",
            ],
        ),
    ]

    coords = [(0.6, 1.24), (6.83, 1.24), (0.6, 3.92), (6.83, 3.92)]
    for (title, icon_path, accent, bullets), (x, y) in zip(blocks, coords):
        add_card(slide, x, y, 5.9, 2.52, fill_color=COLORS["white"], border_color=COLORS["border"])
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        slide.shapes.add_picture(str(icon_path), Inches(x + 0.24), Inches(y + 0.24), width=Inches(0.60))
        add_textbox(slide, x + 1.00, y + 0.30, 4.65, 0.40, title, 16, True, COLORS["dark"])
        bullet_txt = "\n".join(f"• {b}" for b in bullets)
        add_textbox(slide, x + 0.28, y + 0.98, 5.38, 1.38, bullet_txt, 13, False, COLORS["gray_text"])

    add_micro_bar(slide, "Glosario rápido: IAM = quién puede hacer qué · VPC = red privada · KMS/CMEK = llaves propias de cifrado · WAF = defensa web")
    add_footer(slide, f"5 / {total_pages}")
    set_notes(slide, note_text)


def build_slide_6_finops(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "El ahorro neto estimado de $4,350/mes (-32%) recupera la inversión en menos de 9 meses",
        active_nav=3,
    )

    add_card(slide, 0.6, 1.24, 7.2, 4.92, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["Cómputo", "Bases de datos", "Almacenamiento", "Red y Seguridad"]
    chart_data.add_series("Actual (USD/mes)", (6200, 4100, 1900, 1400))
    chart_data.add_series("Google Cloud (USD/mes)", (4100, 2850, 1250, 1050))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.82),
        Inches(1.40),
        Inches(6.75),
        Inches(4.56),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.font.name = FONT_MAIN
    chart.legend.font.size = Pt(11)
    chart.has_title = True
    chart.chart_title.text_frame.text = "Comparativa mensual por dominio (USD) — Meta vs. Actual"
    chart.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True

    series_colors = [COLORS["blue"], COLORS["green"]]
    for idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = series_colors[idx]

    add_card(slide, 8.08, 1.24, 4.65, 2.38, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 8.32, 1.38, 4.2, 0.34, "Veredicto FinOps (3 cifras ancla)", 15, True, COLORS["dark"])

    table_shape = slide.shapes.add_table(4, 2, Inches(8.30), Inches(1.82), Inches(4.20), Inches(1.56))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.55)
    tbl.columns[1].width = Inches(1.65)
    rows = [
        ("Escenario", "USD / mes"),
        ("Infraestructura actual", "$13,600"),
        ("Google Cloud optimizado", "$9,250"),
        ("Ahorro neto (-32%)", "$4,350"),
    ]
    for r_idx, (c0, c1) in enumerate(rows):
        for c_idx, val in enumerate((c0, c1)):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(11)
            p.font.bold = r_idx in (0, 3)
            p.alignment = PP_ALIGN.RIGHT if c_idx == 1 else PP_ALIGN.LEFT
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["blue"]
                p.font.color.rgb = COLORS["white"]
            elif r_idx == 3:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["zone_pod"]
                p.font.color.rgb = COLORS["green"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["white"]
                p.font.color.rgb = COLORS["dark"]

    add_card(slide, 8.08, 3.78, 4.65, 2.38, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 8.32, 3.92, 4.2, 0.34, "Cómo protegemos el presupuesto", 15, True, COLORS["green"])
    add_textbox(
        slide,
        8.32,
        4.34,
        4.2,
        1.68,
        "• Committed Use Discounts (CUD) en cargas estables.\n"
        "• Políticas automáticas de archivo en Cloud Storage.\n"
        "• Alertas de presupuesto al 50%, 80% y 100%.",
        13,
        False,
        COLORS["gray_text"],
    )

    add_textbox(
        slide,
        0.6,
        6.22,
        12.13,
        0.30,
        "Fecha de estimación: Noviembre 2026 · Valores referenciales de plantilla",
        10,
        False,
        COLORS["tech_gray"],
        FONT_MONO,
    )
    add_micro_bar(
        slide,
        "¿Por qué CUDs + auto-escalado?: combinan tarifa reducida en base fija y gasto cero fuera de horario  |  SKUs exactos en Notas del orador",
        kind="why",
    )
    add_footer(slide, f"6 / {total_pages}")
    set_notes(
        slide,
        note_text
        + "\n\nDICCIONARIO FINOPS (FUERA DE PANTALLA): Estimación calculada con Google Cloud Pricing Calculator (Nov 2026), región southamerica-east1; "
        "CUD 1 año aplicado sobre 60% de nodos GKE Autopilot y Cloud SQL HA; Cloud Storage clase Standard + Nearline a 30 días.",
    )


def build_slide_7_roadmap(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Cuatro fases secuenciales en 14 semanas migran cargas críticas sin corte operativo",
        active_nav=3,
    )

    phases = [
        ("FASE 1 · Semanas 1-3", "Descubrimiento", COLORS["blue"], "Inventario de dependencias, Landing Zone y línea base FinOps."),
        ("FASE 2 · Semanas 4-7", "Piloto", COLORS["green"], "Despliegue no productivo en Cloud Run/GKE y validación p95 + IAM."),
        ("FASE 3 · Semanas 8-14", "Migración", COLORS["yellow"], "Corte gradual por oleadas, replicación de datos y rollback probado."),
        ("FASE 4 · Continuo", "Operación", COLORS["dark"], "Monitoreo 24/7, gobierno FinOps mensual y casos de IA con Vertex AI."),
    ]

    for idx, (tag, title, accent, desc) in enumerate(phases):
        x = 0.6 + idx * 3.12
        add_card(slide, x, 1.38, 2.82, 4.94, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.38), Inches(2.82), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()

        add_textbox(
            slide,
            x + 0.14,
            1.46,
            2.54,
            0.30,
            tag,
            10,
            True,
            COLORS["white"] if accent != COLORS["yellow"] else COLORS["dark"],
            FONT_MONO,
        )
        add_textbox(slide, x + 0.18, 2.02, 2.46, 0.45, title, 18, True, COLORS["dark"])
        add_textbox(slide, x + 0.18, 2.60, 2.46, 1.85, desc, 13, False, COLORS["gray_text"])

        add_card(slide, x + 0.16, 4.92, 2.50, 1.22, fill_color=COLORS["surface"], border_color=COLORS["border"])
        add_textbox(slide, x + 0.26, 5.02, 2.30, 0.26, "Criterio de salida", 10, True, COLORS["dark"])
        add_textbox(
            slide,
            x + 0.26,
            5.32,
            2.30,
            0.72,
            f"Aprobación técnica y de negocio de {title.lower()}.",
            11,
            False,
            COLORS["gray_text"],
        )

        if idx < 3:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.86), Inches(3.68), Inches(0.22), Inches(0.22))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = COLORS["blue"]
            arrow.line.fill.background()

    add_micro_bar(slide, "Stepper secuencial (Macro -> Micro): cada etapa exige validación de seguridad y presupuesto antes de liberar la siguiente.")
    add_footer(slide, f"7 / {total_pages}")
    set_notes(slide, note_text)


def build_slide_8_next_steps(prs: Presentation, note_text: str, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Sí, la migración es viable: tres decisiones habilitan el piloto este mes",
        active_nav=3,
    )

    add_card(slide, 0.6, 1.24, 12.13, 1.06, fill_color=COLORS["zone_pod"], border_color=COLORS["green"], border_pt=1.5)
    add_textbox(slide, 0.84, 1.32, 4.2, 0.26, "CIERRE CIRCULAR · RESPUESTA A LA TESIS", 10, True, COLORS["green"], FONT_MONO)
    add_textbox(
        slide,
        0.84,
        1.60,
        11.65,
        0.60,
        "Sí, es viable migrar sin cortes operativos: la arquitectura gestionada reduce 32% el gasto mensual ($4,350/mes) y mejora 2.6x la latencia en 14 semanas.",
        13,
        True,
        COLORS["dark"],
    )

    table_shape = slide.shapes.add_table(4, 3, Inches(0.6), Inches(2.48), Inches(12.13), Inches(2.90))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(6.73)
    tbl.columns[1].width = Inches(3.00)
    tbl.columns[2].width = Inches(2.40)

    data = [
        ("Decisión / Paso inmediato", "Responsable", "Fecha objetivo"),
        ("1. Aprobar diseño de Landing Zone, Organización y VPC inicial", "[Arquitectura Cloud / Cliente]", "[DD/MM/2026]"),
        ("2. Validar presupuesto FinOps mensual y compromiso CUD", "[Finanzas / FinOps Lead]", "[DD/MM/2026]"),
        ("3. Iniciar Fase 2 Piloto en Proyecto no productivo", "[Equipo Plataforma / DevOps]", "[DD/MM/2026]"),
    ]
    for r_idx, row in enumerate(data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(13 if r_idx > 0 else 12)
            p.font.bold = r_idx == 0 or c_idx == 0
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["dark"]
                p.font.color.rgb = COLORS["white"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["surface"] if r_idx % 2 == 0 else COLORS["white"]
                p.font.color.rgb = COLORS["dark"]

    add_card(slide, 0.6, 5.54, 12.13, 0.94, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(
        slide,
        0.84,
        5.62,
        11.65,
        0.78,
        "Co-branding y contacto: [Tu Organización] primero · [correo@tu-organizacion.com]\n"
        "Créditos obligatorios: Iconos Google Cloud 2026 (cloud.google.com/icons), Material Symbols (Apache 2.0) y fuentes Roboto.",
        11,
        False,
        COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_micro_bar(slide, "Cierre circular completo: si surgen preguntas técnicas profundas en sala, navega al Anexo Q&A (diapositivas siguientes).")
    add_footer(slide, f"8 / {total_pages}")
    set_notes(slide, note_text)


def build_slide_9_mental_map(prs: Presentation, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Cinco preguntas cotidianas guían toda esta presentación de principio a fin",
        nav_label="MÓDULO · MAPA MENTAL (MOVER A LÁMINA 3)",
    )

    blocks = [
        ("1", "Para qué sirve", "Impacto en costos, velocidad y experiencia del cliente.", COLORS["blue"]),
        ("2", "Cómo funciona", "Flujo simple de entrada, cómputo y datos en la nube.", COLORS["green"]),
        ("3", "Qué la protege", "Cuatro capas automáticas de identidad, red y cifrado.", COLORS["yellow"]),
        ("4", "Cuánto cuesta", "Comparativa financiera transparente y ahorro proyectado.", COLORS["red"]),
        ("5", "Cómo llegamos", "Cuatro fases seguras sin detener la operación actual.", COLORS["dark"]),
    ]

    w = 2.28
    gap = 0.18
    for idx, (num, title, sub, accent) in enumerate(blocks):
        x = 0.6 + idx * (w + gap)
        add_card(slide, x, 1.45, w, 4.75, fill_color=COLORS["white"], border_color=COLORS["border"])
        badge = add_card(slide, x + 0.18, 1.68, 0.56, 0.56, fill_color=accent, border_color=accent)
        bp = badge.text_frame.paragraphs[0]
        bp.text = num
        bp.font.name = FONT_MAIN
        bp.font.size = Pt(18)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["dark"] if accent == COLORS["yellow"] else COLORS["white"]
        bp.alignment = PP_ALIGN.CENTER

        add_textbox(slide, x + 0.18, 2.45, w - 0.36, 0.45, title, 16, True, COLORS["dark"])
        add_textbox(slide, x + 0.18, 3.00, w - 0.36, 2.80, sub, 13, False, COLORS["gray_text"])

    add_micro_bar(slide, "Tip narrativo: en presentaciones ejecutivas de 15+ minutos, mueve esta diapositiva inmediatamente después del gancho (posición 3).")
    add_footer(slide, f"9 / {total_pages}")
    set_notes(
        slide,
        "MAPA MENTAL EN LENGUAJE HUMANO: Ayuda a la audiencia mixta a ubicar siempre dónde está la historia. "
        "Muévela a la diapositiva 3 cuando presentes la charla completa.",
    )


def build_slide_10_honesty_objections(prs: Presentation, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Definimos límites claros para la etapa inicial y mitigamos dos riesgos probables",
        nav_label="MÓDULO · ALCANCE Y OBJECIONES",
    )

    add_textbox(slide, 0.6, 1.24, 5.8, 0.34, "Alcance honesto por etapas", 15, True, COLORS["dark"])
    stages = [
        ("HOY (Fase 1-2)", "Cargas web, APIs stateless y reportes clave. Sin migrar aún ERP legado acoplado.", COLORS["zone_pod"], COLORS["green"]),
        ("ESCALAMIENTO (Fase 3)", "Bases transaccionales críticas con replicación y pruebas formales de failover.", COLORS["zone_group"], COLORS["blue"]),
        ("VISIÓN FUTURA (Mes 6+)", "Casos generativos con Vertex AI y optimización multi-región según demanda.", COLORS["surface"], COLORS["dark"]),
    ]
    for idx, (head, desc, fill, accent) in enumerate(stages):
        y = 1.66 + idx * 1.60
        add_card(slide, 0.6, y, 5.85, 1.42, fill_color=fill, border_color=accent)
        add_textbox(slide, 0.84, y + 0.14, 5.35, 0.32, head, 12, True, accent, FONT_MONO)
        add_textbox(slide, 0.84, y + 0.50, 5.35, 0.80, desc, 13, False, COLORS["dark"])

    add_textbox(slide, 6.80, 1.24, 5.9, 0.34, "Defensa proactiva (2 preguntas frecuentes)", 15, True, COLORS["dark"])
    objections = [
        (
            "Objeción 1: \"¿El costo puede dispararse con picos de tráfico?\"",
            "Veredicto: Controlado",
            "Fijamos cuotas máximas de instancias en Cloud Run/GKE y presupuestos con alerta temprana antes del 80%.",
            COLORS["green"],
        ),
        (
            "Objeción 2: \"¿Dependemos de un único proveedor (lock-in)?\"",
            "Veredicto: Portabilidad",
            "Empaquetamos en contenedores estándar OCI sobre GKE/Cloud Run y usamos PostgreSQL compatible en Cloud SQL/AlloyDB.",
            COLORS["blue"],
        ),
    ]
    for idx, (q, badge_txt, ans, accent) in enumerate(objections):
        y = 1.66 + idx * 2.40
        add_card(slide, 6.80, y, 5.93, 2.22, fill_color=COLORS["white"], border_color=COLORS["border"])
        badge = add_card(slide, 7.04, y + 0.16, 2.30, 0.30, fill_color=accent, border_color=accent)
        bp = badge.text_frame.paragraphs[0]
        bp.text = badge_txt.upper()
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["white"]
        bp.alignment = PP_ALIGN.CENTER

        add_textbox(slide, 7.04, y + 0.54, 5.45, 0.58, q, 14, True, COLORS["dark"])
        add_textbox(slide, 7.04, y + 1.18, 5.45, 0.90, ans, 12, False, COLORS["gray_text"])

    add_micro_bar(slide, "Honestidad estratégica: reconocer limitaciones iniciales genera confianza técnica y evita sorpresas en comité.")
    add_footer(slide, f"10 / {total_pages}")
    set_notes(
        slide,
        "ALCANCE Y OBJECIONES: Colocar antes del cierre en presentaciones de comité o presupuesto. Mantener máximo 2 objeciones principales en pantalla.",
    )


def build_slide_11_qa_index(prs: Presentation, total_pages: int):
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Índice de respaldos Q&A para responder preguntas técnicas sin saturar la charla",
        nav_label="ANEXO Q&A · ÍNDICE INTERACTIVO",
    )

    cats = [
        (
            "A. Arquitectura y Resiliencia",
            COLORS["blue"],
            "• R1: Failover multi-zona y picos 3x (Tarjeta interactiva)\n• R2: Estrategia de contenedores y portabilidad",
            True,
        ),
        (
            "B. Costos, FinOps y Licenciamiento",
            COLORS["green"],
            "• R3: Supuestos exactos del Pricing Calculator\n• R4: Comparativa CUD a 1 vs. 3 años",
            False,
        ),
        (
            "C. Seguridad y Cumplimiento",
            COLORS["red"],
            "• R5: Matriz IAM y rotación CMEK en Cloud KMS\n• R6: Flujo de respuesta ante incidentes (SecOps)",
            False,
        ),
    ]

    nav_btn = None
    for idx, (title, accent, body, has_btn) in enumerate(cats):
        x = 0.6 + idx * 4.12
        add_card(slide, x, 1.45, 3.88, 4.85, fill_color=COLORS["white"], border_color=COLORS["border"])
        top_strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.45), Inches(3.88), Inches(0.10))
        top_strip.fill.solid()
        top_strip.fill.fore_color.rgb = accent
        top_strip.line.fill.background()

        add_textbox(slide, x + 0.22, 1.72, 3.44, 0.45, title, 16, True, accent)
        add_textbox(slide, x + 0.22, 2.30, 3.44, 2.30, body, 13, False, COLORS["gray_text"])

        if has_btn:
            nav_btn = add_card(slide, x + 0.22, 5.45, 3.44, 0.56, fill_color=COLORS["blue"], border_color=COLORS["blue"])
            p = nav_btn.text_frame.paragraphs[0]
            p.text = "Abrir Respaldo R1: Failover y 3x ->"
            p.font.name = FONT_MAIN
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = COLORS["white"]
            p.alignment = PP_ALIGN.CENTER
        else:
            slot = add_card(slide, x + 0.22, 5.45, 3.44, 0.56, fill_color=COLORS["surface"], border_color=COLORS["border"])
            p = slot.text_frame.paragraphs[0]
            p.text = "[Duplica slide 12 para enlazar aquí]"
            p.font.name = FONT_MONO
            p.font.size = Pt(10)
            p.font.color.rgb = COLORS["tech_gray"]
            p.alignment = PP_ALIGN.CENTER

    add_micro_bar(slide, "Navegación Q&A: haz clic en 'Abrir Respaldo R1' en modo Presentación para saltar directamente a la Tarjeta Ejecutiva.")
    add_footer(slide, f"11 / {total_pages}")
    set_notes(
        slide,
        "ÍNDICE DEL ANEXO Q&A: Agrupa las preguntas difíciles por tema. Para agregar más respaldos, duplica la diapositiva 12 y asigna Hipervínculo -> Lugar de este documento.",
    )
    return slide, nav_btn


def build_slide_12_qa_card(prs: Presentation, index_slide, total_pages: int):
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "R1: La arquitectura soporta falla de zona y picos 3x sin pérdida de servicio",
        nav_label="RESPALDO Q&A · TARJETA EJECUTIVA",
    )

    back_btn = add_card(slide, 9.75, 0.13, 2.98, 0.28, fill_color=COLORS["surface"], border_color=COLORS["blue"])
    bp = back_btn.text_frame.paragraphs[0]
    bp.text = "<- Volver al índice Q&A"
    bp.font.name = FONT_MONO
    bp.font.size = Pt(9)
    bp.font.bold = True
    bp.font.color.rgb = COLORS["blue"]
    bp.alignment = PP_ALIGN.CENTER
    back_btn.click_action.target_slide = index_slide

    add_card(slide, 0.6, 1.24, 12.13, 1.15, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
    add_textbox(slide, 0.85, 1.34, 8.2, 0.34, "Pregunta difícil: ¿Qué pasa si cae una zona o el tráfico sube 3x?", 14, True, COLORS["dark"])
    add_textbox(slide, 0.85, 1.72, 8.2, 0.52, "Criterio de decisión: Priorizar continuidad automática sin intervención humana sobre ahorro extremo.", 12, False, COLORS["gray_text"])

    verdict_badge = add_card(slide, 9.45, 1.48, 3.00, 0.60, fill_color=COLORS["green"], border_color=COLORS["green"])
    vp = verdict_badge.text_frame.paragraphs[0]
    vp.text = "VEREDICTO: CUBIERTO (HOLGURA)"
    vp.font.name = FONT_MONO
    vp.font.size = Pt(11)
    vp.font.bold = True
    vp.font.color.rgb = COLORS["white"]
    vp.alignment = PP_ALIGN.CENTER

    add_card(slide, 0.6, 2.58, 12.13, 1.45, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 2.70, 6.5, 0.32, "Indicador de margen operativo (Riesgo -> Holgura)", 14, True, COLORS["dark"])
    bar_segs = [
        ("RIESGO (<1x)", COLORS["red"], 2.8),
        ("MÍNIMO (1x)", COLORS["yellow"], 3.0),
        ("OBJETIVO CON HOLGURA (3x)", COLORS["green"], 5.83),
    ]
    cur_x = 0.85
    for lbl, col, width in bar_segs:
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cur_x), Inches(3.16), Inches(width), Inches(0.46))
        seg.fill.solid()
        seg.fill.fore_color.rgb = col
        seg.line.fill.background()
        p = seg.text_frame.paragraphs[0]
        p.text = lbl
        p.font.name = FONT_MONO
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLORS["dark"] if col == COLORS["yellow"] else COLORS["white"]
        p.alignment = PP_ALIGN.CENTER
        cur_x += width

    cards = [
        ("ACTUAL (ELEGIDO)", COLORS["green"], COLORS["zone_pod"], "Multi-zona en GKE / Cloud Run", "Balanceo regional redistribuye carga automáticamente en menos de 30 s."),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], "Escalamiento manual en VM única", "No cumple SLA 99.95% y requiere intervención de guardia."),
        ("MEJORA FUTURA", COLORS["blue"], COLORS["zone_group"], "Activo-Activo Multi-Región", "Activable en Fase 4 si el negocio exige RPO < 5 s ante caída regional."),
    ]
    for idx, (status, accent, fill, title, desc) in enumerate(cards):
        x = 0.6 + idx * 4.12
        add_card(slide, x, 4.22, 3.88, 2.26, fill_color=COLORS["white"], border_color=COLORS["border"])
        st = add_card(slide, x + 0.20, 4.40, 2.10, 0.30, fill_color=fill, border_color=accent)
        sp = st.text_frame.paragraphs[0]
        sp.text = status
        sp.font.name = FONT_MONO
        sp.font.size = Pt(9)
        sp.font.bold = True
        sp.font.color.rgb = accent
        sp.alignment = PP_ALIGN.CENTER

        add_textbox(slide, x + 0.20, 4.84, 3.48, 0.42, title, 14, True, COLORS["dark"])
        add_textbox(slide, x + 0.20, 5.32, 3.48, 0.96, desc, 12, False, COLORS["gray_text"])

    add_micro_bar(slide, "Tarjeta autocontenida (cero memoria cruzada): usa '<- Volver al índice Q&A' arriba a la derecha para regresar al menú.")
    add_footer(slide, f"12 / {total_pages}")
    set_notes(
        slide,
        "RESPALDO Q&A AUTOCONTENIDO: Responde una sola pregunta difícil de forma visual. "
        "Botón superior derecho regresa automáticamente a la diapositiva 11 (Índice Q&A).",
    )
    return slide


def build_slide_13_diagram_kit(prs: Presentation, catalog: dict, total_pages: int) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(
        slide,
        "Kit de diagramación GCP 2026: zonas oficiales e iconos para copiar y pegar",
        nav_label="RECURSOS EDITABLES (NO ENTREGAR AL CLIENTE)",
    )

    add_textbox(slide, 0.6, 1.24, 4.3, 0.30, "Zonas oficiales (copiar y pegar)", 13, True, COLORS["dark"])
    zones = [
        ("Proyecto (#F6F6F6)", COLORS["zone_project"]),
        ("Agrupación lógica (#E3F2FD)", COLORS["zone_group"]),
        ("Zona disponibilidad (#FFF3E0)", COLORS["zone_az"]),
        ("Subred / VPC (#EDE7F6)", COLORS["zone_vpc"]),
        ("Clúster GKE (#FCE4EC)", COLORS["zone_gke"]),
        ("Pod / Instancia (#E8F5E9)", COLORS["zone_pod"]),
        ("Región (#ECEFF1)", COLORS["zone_region"]),
        ("Firewall (#FBE9E7)", COLORS["zone_fw"]),
        ("On-premises (#EFEBE9)", COLORS["zone_onprem"]),
    ]
    for idx, (label, col) in enumerate(zones):
        y = 1.62 + idx * 0.55
        add_card(slide, 0.6, y, 4.1, 0.45, fill_color=col, border_color=COLORS["border"])
        add_textbox(slide, 0.74, y + 0.08, 3.82, 0.28, label, 11, True, COLORS["dark"], FONT_MONO)

    add_textbox(slide, 5.0, 1.24, 7.7, 0.30, "Iconos 2026 listos para copiar (Core 4 colores + Categoría 2 colores)", 13, True, COLORS["dark"])
    tiles = [
        ("core", "compute-engine", "Compute Engine"),
        ("core", "gke", "GKE"),
        ("core", "cloud-run", "Cloud Run"),
        ("core", "bigquery", "BigQuery"),
        ("core", "cloud-storage", "Cloud Storage"),
        ("core", "cloud-sql", "Cloud SQL"),
        ("core", "alloydb", "AlloyDB"),
        ("core", "looker", "Looker"),
        ("core", "vertex-ai", "Vertex AI"),
        ("category", "serverless-computing", "Serverless"),
        ("category", "data-analytics", "Data Analytics"),
        ("category", "databases", "Databases"),
        ("category", "networking", "Networking"),
        ("category", "security-identity", "Security IAM"),
        ("category", "observability", "Observability"),
    ]
    for idx, (itype, iid, label) in enumerate(tiles):
        col_i = idx % 5
        row_i = idx // 5
        x = 5.0 + col_i * 1.56
        y = 1.62 + row_i * 1.66
        add_icon_tile(slide, icon_png(catalog, itype, iid), x, y, 1.42, label, "Core" if itype == "core" else "Cat.")

    add_micro_bar(slide, "Hoja auxiliar del autor: recuerda eliminar esta diapositiva antes de exportar la presentación final.")
    add_footer(slide, f"13 / {total_pages}")
    set_notes(
        slide,
        "HOJA DE RECURSOS PARA EDICIÓN HUMANA (eliminar antes de entregar). Contiene zonas oficiales de diagramas de Google Cloud e iconos 2026.",
    )


def build_slide_14_dark_cover_credits(prs: Presentation, total_pages: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    set_slide_bg(slide, COLORS["dark"])
    add_top_accent_bar(slide, height=0.10)
    prune_unused_placeholders(slide, {0, 1})

    add_textbox(
        slide,
        0.7,
        0.7,
        11.9,
        0.35,
        "VARIANTE OSCURA (#1F1F1F) · USAR LOGOTIPOS INVERTIDOS EN BLANCO",
        11,
        True,
        COLORS["yellow"],
        FONT_MONO,
    )
    style_placeholder(
        slide.shapes.title,
        left=0.7,
        top=1.50,
        width=11.5,
        height=1.35,
        text="Portada Oscura Alternativa y Créditos",
        font_size=34,
        bold=True,
        color=COLORS["white"],
    )
    style_placeholder(
        slide.placeholders[1],
        left=0.7,
        top=2.95,
        width=10.5,
        height=0.7,
        text="Utiliza esta portada solo si cuentas con logotipos en versión blanca invertida sin pérdida de contraste.",
        font_size=15,
        bold=False,
        color=COLORS["border"],
    )

    add_card(slide, 0.7, 4.10, 11.9, 2.50, fill_color=RGBColor(0x2B, 0x2B, 0x2B), border_color=COLORS["tech_gray"])
    add_textbox(slide, 0.95, 4.26, 11.4, 0.35, "Créditos y atribuciones obligatorias", 15, True, COLORS["white"])
    add_textbox(
        slide,
        0.95,
        4.68,
        11.4,
        1.78,
        "• Google Cloud Product Icons (Sistema 2025/2026) y Cloud Architecture Center — Google LLC (cloud.google.com/icons).\n"
        "• Material Symbols / Material Design Icons — Google LLC (github.com/google/material-design-icons, Apache License 2.0).\n"
        "• Tipografías Roboto y Roboto Mono — Google Fonts (Apache 2.0 / SIL OFL 1.1).\n"
        "• Marcos narrativos referenciados: Pyramid Principle, Assertion-Evidence y Making Numbers Count. Plantilla independiente.",
        12,
        False,
        COLORS["border"],
    )
    add_footer(slide, f"14 / {total_pages}", dark_mode=True)
    set_notes(
        slide,
        "Portada oscura alternativa (#1F1F1F) y créditos completos. Usar únicamente logotipos blancos invertidos sobre fondo oscuro.",
    )


def build_presentation(tokens: dict, catalog: dict, include_extras: bool) -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    apply_theme(prs, tokens)

    total_pages = 14 if include_extras else 8
    notes_by_slide = {item["slide"]: item["instruction"] for item in tokens["note_steering"]}

    build_slide_1_cover(prs, notes_by_slide[1], total_pages)
    build_slide_2_hook_and_thesis(prs, notes_by_slide[2], total_pages)
    build_slide_3_architecture(prs, catalog, notes_by_slide[3], total_pages)
    build_slide_4_comparison(prs, notes_by_slide[4], total_pages)
    build_slide_5_security(prs, catalog, notes_by_slide[5], total_pages)
    build_slide_6_finops(prs, notes_by_slide[6], total_pages)
    build_slide_7_roadmap(prs, notes_by_slide[7], total_pages)
    build_slide_8_next_steps(prs, notes_by_slide[8], total_pages)

    if include_extras:
        build_slide_9_mental_map(prs, total_pages)
        build_slide_10_honesty_objections(prs, total_pages)
        index_slide, nav_btn = build_slide_11_qa_index(prs, total_pages)
        qa_card_slide = build_slide_12_qa_card(prs, index_slide, total_pages)
        if nav_btn is not None:
            nav_btn.click_action.target_slide = qa_card_slide
        build_slide_13_diagram_kit(prs, catalog, total_pages)
        build_slide_14_dark_cover_credits(prs, total_pages)

    return prs


def export_potx(pptx_path: Path, potx_path: Path) -> None:
    """Convierte un .pptx a plantilla nativa .potx cambiando el Content Type principal."""
    src_ct = b"application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
    dst_ct = b"application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"
    with zipfile.ZipFile(pptx_path, "r") as zin, zipfile.ZipFile(potx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == "[Content_Types].xml":
                if src_ct not in data:
                    raise RuntimeError("No se encontro Content Type principal en .pptx para convertir a .potx.")
                data = data.replace(src_ct, dst_ct)
            zout.writestr(info, data)


def main() -> int:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    full_prs = build_presentation(tokens, catalog, include_extras=True)
    full_path = TEMPLATES_DIR / "plantilla-gcp-2026.pptx"
    full_prs.save(str(full_path))

    copilot_prs = build_presentation(tokens, catalog, include_extras=False)
    copilot_path = TEMPLATES_DIR / "plantilla-gcp-copilot.pptx"
    copilot_prs.save(str(copilot_path))

    potx_path = TEMPLATES_DIR / "plantilla-gcp-copilot.potx"
    export_potx(copilot_path, potx_path)

    print(f"Generado {full_path} ({len(full_prs.slides)} diapositivas)")
    print(f"Generado {copilot_path} ({len(copilot_prs.slides)} diapositivas)")
    print(f"Generado {potx_path} (plantilla POTX nativa)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
