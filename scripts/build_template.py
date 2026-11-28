#!/usr/bin/env python3
"""Genera la plantilla maestra unificada de Google Cloud (plantilla-gcp-2026.pptx y .potx, 20 diapositivas con Morph, animaciones y secciones nativas)."""

from __future__ import annotations

import json
import sys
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

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import pptx_motion as pm  # noqa: E402

ROOT = SCRIPT_DIR.parent
TOKENS_PATH = ROOT / "brand-kit" / "brand-tokens.json"
CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
TEMPLATES_DIR = ROOT / "templates"

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

SLIDE_W = 13.333
SLIDE_H = 7.5
BODY_TOTAL = 12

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
    "zone_group": RGBColor(0xE8, 0xF0, 0xFE),
    "zone_az": RGBColor(0xFE, 0xF7, 0xE0),
    "zone_vpc": RGBColor(0xF3, 0xE8, 0xFD),
    "zone_gke": RGBColor(0xFC, 0xE4, 0xEC),
    "zone_pod": RGBColor(0xE6, 0xF4, 0xEA),
    "zone_region": RGBColor(0xF3, 0xF6, 0xFA),
    "zone_fw": RGBColor(0xFC, 0xE8, 0xE6),
    "zone_onprem": RGBColor(0xEF, 0xEB, 0xE9),
}

FONT_MAIN = "Roboto"
FONT_MONO = "Roboto Mono"

NAV_SECTIONS = [
    "1. Impacto",
    "2. Arquitectura y Valor",
    "3. FinOps y Plan",
    "4. Decisiones",
]

SUBSECTIONS_CH1 = ["Vista lógica", "Comparativa", "Seguridad"]
SUBSECTIONS_CH2 = ["Caso financiero", "Alcance y riesgos", "Hoja de ruta"]


def apply_theme(prs: Presentation, tokens: dict) -> None:
    """Inyecta los 12 colores exactos y la fuente Roboto en ppt/theme/theme1.xml."""
    theme_colors = tokens["powerpoint_theme_colors"]
    master = prs.slide_masters[0]
    theme_part = next((rel.target_part for rel in master.part.rels.values() if "theme" in rel.reltype), None)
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


def add_top_accent_bar(slide, height: float = 0.05) -> None:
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
        pm.set_shape_name(shape, f"!!Top bar {idx}")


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


def add_paragraphs(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[str],
    font_size: int = 13,
    bold: bool = False,
    color: RGBColor = COLORS["dark"],
    font_name: str = FONT_MAIN,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    space_after_pt: float = 8.0,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after_pt if idx < len(items) - 1 else 0)
        run = p.add_run()
        run.text = item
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


def add_pill_button(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    label: str,
    fill_color: RGBColor,
    text_color: RGBColor,
    border_color: RGBColor | None = None,
    font_size: int = 10,
    font_name: str = FONT_MAIN,
    target_slide=None,
):
    btn = add_card(slide, left, top, width, height, fill_color=fill_color, border_color=border_color or fill_color)
    tf = btn.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = label
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = True
    run.font.color.rgb = text_color
    if target_slide is not None:
        btn.click_action.target_slide = target_slide
    return btn


def set_last_viewed_action(shape) -> None:
    hlink = shape.click_action._element.get_or_add_hlinkClick()
    hlink.action = "ppaction://hlinkshowjump?jump=lastslideviewed"


def add_section_nav(slide, active_idx: int | None, extra_label: str | None = None, chapters: list[str] | None = None) -> None:
    pm.add_chapter_nav_bar(
        slide,
        chapters=chapters or NAV_SECTIONS,
        active_idx=active_idx,
        colors=COLORS,
        font_mono=FONT_MONO,
        extra_label=extra_label,
    )


def add_header(
    slide,
    assertion_title: str,
    active_nav: int | None = None,
    nav_label: str | None = None,
    chapters: list[str] | None = None,
) -> None:
    add_top_accent_bar(slide, height=0.05)
    add_section_nav(slide, active_nav, extra_label=nav_label, chapters=chapters)
    prune_unused_placeholders(slide, {0})
    title_shape = style_placeholder(
        slide.shapes.title,
        left=0.6,
        top=0.44,
        width=12.13,
        height=0.64,
        text=assertion_title,
        font_size=20,
        bold=True,
        color=COLORS["dark"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    pm.set_shape_name(title_shape, "!!Header title")
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.11), Inches(12.133), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS["border"]
    line.line.fill.background()
    pm.set_shape_name(line, "!!Header rule")


def add_micro_bar(slide, text: str, kind: str = "why", max_w: float = 12.13) -> list:
    fill = COLORS["zone_group"] if kind == "why" else COLORS["surface"]
    border = COLORS["blue"] if kind == "why" else COLORS["border"]
    txt_col = COLORS["dark"] if kind == "why" else COLORS["gray_text"]
    c = add_card(slide, 0.6, 6.56, max_w, 0.36, fill_color=fill, border_color=border)
    t = add_textbox(
        slide,
        left=0.76,
        top=6.58,
        width=max_w - 0.30,
        height=0.32,
        text=text,
        font_size=10,
        bold=(kind == "why"),
        color=txt_col,
        font_name=FONT_MAIN,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    return [c, t]


def add_footer(
    slide,
    page_label: str,
    dark_mode: bool = False,
    author_org: str | None = None,
    section_ctx: str = "Propuesta de Arquitectura | Google Cloud",
) -> None:
    text_col = COLORS["white"] if dark_mode else COLORS["tech_gray"]
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(6.97), Inches(12.133), Inches(0.012))
    rule.fill.solid()
    rule.fill.fore_color.rgb = COLORS["border"]
    rule.line.fill.background()
    pm.set_shape_name(rule, "!!Footer rule")

    left_txt = f"{author_org}  |  {section_ctx}" if author_org else section_ctx
    left_sh = add_textbox(slide, left=0.6, top=7.02, width=9.8, height=0.28, text=left_txt, font_size=9, color=text_col, anchor=MSO_ANCHOR.MIDDLE)
    pm.set_shape_name(left_sh, "Footer left")
    page_sh = add_textbox(
        slide,
        left=10.6,
        top=7.02,
        width=2.13,
        height=0.28,
        text=page_label,
        font_size=9,
        bold=True,
        color=text_col,
        font_name=FONT_MONO,
        align=PP_ALIGN.RIGHT,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    pm.set_shape_name(page_sh, "Footer page")


def add_subsection_nav_footer(slide, chapter_label: str, subsections: list[str], active_idx: int, page_label: str) -> None:
    pm.add_subsection_footer(
        slide,
        chapter_label=chapter_label,
        subsections=subsections,
        active_idx=active_idx,
        page_label=page_label,
        colors=COLORS,
        font_main=FONT_MAIN,
        font_mono=FONT_MONO,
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
) -> list:
    shapes = []
    c = add_card(slide, left, top, size, size + 0.44, fill_color=COLORS["white"])
    shapes.append(c)
    icon_w = size * 0.50
    icon_x = left + (size - icon_w) / 2.0
    pic = slide.shapes.add_picture(str(png_path), Inches(icon_x), Inches(top + 0.09), width=Inches(icon_w))
    shapes.append(pic)
    t1 = add_textbox(
        slide,
        left=left + 0.05,
        top=top + icon_w + 0.11,
        width=size - 0.10,
        height=0.28,
        text=label,
        font_size=10,
        bold=True,
        color=COLORS["dark"],
        align=PP_ALIGN.CENTER,
    )
    shapes.append(t1)
    if sublabel:
        t2 = add_textbox(
            slide,
            left=left + 0.05,
            top=top + icon_w + 0.37,
            width=size - 0.10,
            height=0.34,
            text=sublabel,
            font_size=8.5,
            color=COLORS["gray_text"],
            align=PP_ALIGN.CENTER,
        )
        shapes.append(t2)
    return shapes


def new_content_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[5])


# ---------------------------------------------------------------------------
# CUERPO PRINCIPAL (01 / 12 .. 12 / 12)
# ---------------------------------------------------------------------------

def build_slide_01_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    set_slide_bg(slide, COLORS["white"])
    add_top_accent_bar(slide, height=0.08)
    prune_unused_placeholders(slide, {0, 1})

    panel = add_card(slide, 8.75, 0.72, 3.98, 5.55, fill_color=COLORS["zone_region"], border_color=COLORS["border"])
    panel.line.width = Pt(1.0)
    pillars = [
        ("DESEMPEÑO", "Servicios sin servidor y menor latencia", COLORS["blue"]),
        ("SEGURIDAD", "Identidad, red privada y cifrado por defecto", COLORS["green"]),
        ("FINOPS", "Control de consumo mensual y ahorro CUD", COLORS["yellow"]),
        ("CONTINUIDAD", "Plan por olas con reversa verificada", COLORS["dark"]),
    ]
    for idx, (tag, desc, col) in enumerate(pillars):
        y = 0.98 + idx * 1.28
        add_card(slide, 9.02, y, 3.44, 1.06, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.02), Inches(y), Inches(0.10), Inches(1.06))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()
        add_textbox(slide, 9.24, y + 0.14, 3.08, 0.24, tag, 9, True, col, FONT_MONO)
        add_textbox(slide, 9.24, y + 0.42, 3.08, 0.54, desc, 11.5, False, COLORS["dark"])

    add_textbox(
        slide,
        left=0.65,
        top=1.05,
        width=7.7,
        height=0.34,
        text="ARQUITECTURA Y CASO DE NEGOCIO | GOOGLE CLOUD",
        font_size=11,
        bold=True,
        color=COLORS["blue"],
        font_name=FONT_MONO,
    )
    style_placeholder(
        slide.shapes.title,
        left=0.65,
        top=1.55,
        width=7.75,
        height=1.95,
        text="Modernización en Google Cloud con Menor Costo Operativo",
        font_size=34,
        bold=True,
        color=COLORS["dark"],
    )
    style_placeholder(
        slide.placeholders[1],
        left=0.65,
        top=3.70,
        width=7.65,
        height=1.05,
        text="Plataforma gestionada para acelerar entregas digitales, fortalecer la postura de seguridad y optimizar el gasto mensual.",
        font_size=16,
        bold=False,
        color=COLORS["gray_text"],
    )

    add_card(slide, 0.65, 5.45, 7.65, 0.82, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(
        slide,
        left=0.90,
        top=5.55,
        width=7.15,
        height=0.62,
        text="Evaluación Ejecutiva y Técnica | Edición 2026",
        font_size=13,
        bold=True,
        color=COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, f"01 / {BODY_TOTAL}", section_ctx="Portada | Google Cloud")
    pm.set_transition_fade(slide, speed="med")
    set_notes(
        slide,
        "APERTURA (20-30 s): Presenta el propósito de la reunión enfocándote en tres decisiones concretas: velocidad de entrega, "
        "seguridad operativa y ahorro mensual verificable. Nota de configuración: si el comité requiere co-branding con logotipo propio, "
        "agrégalo en la zona superior izquierda antes del bloque de Google Cloud. Si prefieres versión neutra, conserva este diseño limpio.\n"
        "USO MODULAR (SIN LÍMITE DE 20 LÁMINAS): Esta plantilla de 20 diapositivas funciona como catálogo modular de arquetipos reutilizables "
        "y no como una longitud fija ni un máximo obligatorio. Puedes eliminar láminas para charlas cortas (6 a 8) o duplicar portadillas, "
        "láminas de contenido y respaldos R para cursos, estudio/aprendizaje de Google Cloud o presentaciones extensas (25, 40+ láminas).",
    )


def build_slide_02_impact(prs: Presentation) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Google Cloud reduce 32 % el gasto operativo y acelera las APIs en 2.6x", active_nav=0)

    add_card(slide, 0.6, 1.24, 12.13, 0.96, fill_color=COLORS["zone_group"], border_color=COLORS["blue"], border_pt=1.5)
    add_textbox(slide, 0.84, 1.32, 4.2, 0.24, "PREGUNTA CENTRAL DE ESTA SESIÓN", 9.5, True, COLORS["blue"], FONT_MONO)
    add_textbox(
        slide,
        0.84,
        1.58,
        11.65,
        0.52,
        "¿Es viable migrar nuestras cargas críticas sin interrumpir la operación y recuperando la inversión en el primer año?",
        14.5,
        True,
        COLORS["dark"],
    )

    add_card(slide, 0.6, 2.38, 5.80, 4.18, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.86, 2.58, 5.28, 0.36, "Resultado validado en entorno piloto", 16, True, COLORS["blue"])
    add_paragraphs(
        slide,
        0.86,
        3.12,
        5.28,
        3.15,
        [
            "Absorbe picos de cierre de mes y campañas sin filas de espera.",
            "Automatiza parches y balanceo entre zonas sin guardias de madrugada.",
            "Asigna consumo por proyecto para frenar desvíos antes del cierre contable.",
        ],
        font_size=13.5,
        bold=False,
        color=COLORS["dark"],
        space_after_pt=16,
    )

    kpis = [
        ("-32 %", "Gasto mensual en plataforma", "Baja frente al escenario actual de capacidad fija", COLORS["green"]),
        ("2.6x", "Mayor velocidad en APIs", "Respuesta p95 por debajo del umbral objetivo de negocio", COLORS["blue"]),
        ("99.95 %", "Disponibilidad multi-zona", "Continuidad automática ante fallos sin ventanas manuales", COLORS["dark"]),
    ]
    anim_steps = []
    for idx, (metric, title, comp, accent) in enumerate(kpis):
        y = 2.38 + idx * 1.44
        c = add_card(slide, 6.68, y, 6.05, 1.30, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.68), Inches(y), Inches(0.12), Inches(1.30))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        t_m = add_textbox(slide, 6.96, y + 0.14, 1.95, 0.98, metric, 27, True, accent, anchor=MSO_ANCHOR.MIDDLE)
        t_t = add_textbox(slide, 9.02, y + 0.18, 3.55, 0.36, title, 14, True, COLORS["dark"])
        t_c = add_textbox(slide, 9.02, y + 0.58, 3.55, 0.56, comp, 11.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, strip, t_m, t_t, t_c], "effect": "fade", "trigger": "click"})

    add_footer(slide, f"02 / {BODY_TOTAL}", section_ctx="1. Impacto | Resumen Ejecutivo")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(
        slide,
        "GUION (30 s): Abrimos con el impacto del piloto antes de entrar al detalle técnico y revelamos las 3 tarjetas KPI una a una al clic. "
        "Ancla un caso operativo real (cierre de mes o campaña comercial crítica).\n"
        "DATOS DE REFERENCIA DE PLANTILLA: reemplaza cada cifra por mediciones verificadas del cliente y exportación del Pricing Calculator. "
        "Prohibido inventar montos, fechas o normativas.\n"
        "EJEMPLO BASELINE A PERSONALIZAR: Línea base actual USD 13,600/mes vs. proyección optimizada USD 9,250/mes "
        "(ahorro neto USD 4,350/mes), latencia p95 de 310 ms a < 120 ms en prueba controlada y plazo proyectado de 14 semanas.",
    )


def build_slide_03_roadmap_human(prs: Presentation) -> None:
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Cinco preguntas cotidianas guían la evaluación de principio a fin", active_nav=0)

    blocks = [
        ("1", "Para qué sirve", "Impacto en gasto mensual, velocidad y experiencia del usuario.", COLORS["blue"]),
        ("2", "Cómo funciona", "Flujo simple desde acceso seguro hasta analítica e IA.", COLORS["green"]),
        ("3", "Qué la protege", "Cuatro capas integradas de identidad, red, cifrado y auditoría.", COLORS["yellow"]),
        ("4", "Qué cuesta y riesgos", "Retorno financiero, límites del alcance inicial y mitigaciones.", COLORS["red"]),
        ("5", "Cómo llegamos", "Cuatro etapas con hitos verificables y sin detener la operación.", COLORS["dark"]),
    ]

    w = 2.28
    gap = 0.18
    anim_steps = []
    for idx, (num, title, sub, accent) in enumerate(blocks):
        x = 0.6 + idx * (w + gap)
        card = add_card(slide, x, 1.48, w, 4.65, fill_color=COLORS["white"], border_color=COLORS["border"])
        badge = add_card(slide, x + 0.20, 1.72, 0.58, 0.58, fill_color=accent, border_color=accent)
        badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = badge.text_frame.paragraphs[0]
        bp.text = num
        bp.font.name = FONT_MAIN
        bp.font.size = Pt(18)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["dark"] if accent == COLORS["yellow"] else COLORS["white"]
        bp.alignment = PP_ALIGN.CENTER

        t1 = add_textbox(slide, x + 0.20, 2.52, w - 0.40, 0.48, title, 16, True, COLORS["dark"])
        t2 = add_textbox(slide, x + 0.20, 3.10, w - 0.40, 2.70, sub, 13, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [card, badge, t1, t2], "effect": "fade", "trigger": "click"})

    add_card(slide, 0.6, 6.32, 12.13, 0.46, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(
        slide,
        0.82,
        6.35,
        11.68,
        0.40,
        "Agenda sugerida: 15 minutos para recorrer estas cinco decisiones y 10 minutos para profundizar con el anexo de respaldos.",
        11,
        False,
        COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, f"03 / {BODY_TOTAL}", section_ctx="1. Impacto | Recorrido")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(
        slide,
        "MAPA DE ORIENTACIÓN: Ubica a perfiles ejecutivos y técnicos dentro de una narrativa común sin jerga. "
        "Revela cada bloque al clic para mantener la atención. Si el comité ya conoce la arquitectura base, salta directo al capítulo 2.",
    )


def build_chapter_divider(
    prs: Presentation,
    chapter_idx: int,
    chapter_num: str,
    chapter_title: str,
    chapter_subtitle: str,
    subsections: list[tuple[str, str]],
    page_num: int,
    chapters: list[str] | None = None,
    body_total: int | None = None,
    author_org: str | None = None,
) -> None:
    """Portadilla separadora de capitulo con Morph sobre !!Nav active y barras laterales."""
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_top_accent_bar(slide, height=0.05)
    add_section_nav(slide, active_idx=chapter_idx, chapters=chapters)
    prune_unused_placeholders(slide, {0})

    num_sh = add_textbox(slide, 0.80, 1.72, 4.5, 0.42, f"CAPÍTULO {chapter_num}", 14, True, COLORS["blue"], FONT_MONO)
    pm.set_shape_name(num_sh, "Cover number")

    title_sh = style_placeholder(
        slide.shapes.title,
        left=0.80,
        top=2.22,
        width=6.60,
        height=1.10,
        text=chapter_title,
        font_size=34,
        bold=True,
        color=COLORS["dark"],
        anchor=MSO_ANCHOR.TOP,
    )
    pm.set_shape_name(title_sh, "Cover title")

    sub_sh = add_textbox(slide, 0.80, 3.45, 6.50, 1.30, chapter_subtitle, 15.5, False, COLORS["gray_text"])
    pm.set_shape_name(sub_sh, "Cover subtitle")

    bar_b = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.35), Inches(1.70), Inches(0.28), Inches(3.45))
    bar_b.fill.solid()
    bar_b.fill.fore_color.rgb = COLORS["blue"]
    bar_b.line.fill.background()
    pm.set_shape_name(bar_b, "!!Side bar blue")

    bar_g = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11.82), Inches(1.70), Inches(0.28), Inches(2.25))
    bar_g.fill.solid()
    bar_g.fill.fore_color.rgb = COLORS["green"]
    bar_g.line.fill.background()
    pm.set_shape_name(bar_g, "!!Side bar green")

    bar_y = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(12.29), Inches(1.70), Inches(0.28), Inches(1.35))
    bar_y.fill.solid()
    bar_y.fill.fore_color.rgb = COLORS["yellow"]
    bar_y.line.fill.background()
    pm.set_shape_name(bar_y, "!!Side bar yellow")

    sub_panel = add_card(slide, 7.65, 1.70, 3.40, 4.35, fill_color=COLORS["zone_region"], border_color=COLORS["border"])
    sub_hdr = add_textbox(slide, 7.90, 1.92, 2.90, 0.30, "SUBSECCIONES EN ESTE TRAMO", 9.5, True, COLORS["blue"], FONT_MONO)
    reveal_shapes = [sub_panel, sub_hdr]
    for idx, (s_title, s_desc) in enumerate(subsections):
        y = 2.40 + idx * 1.15
        sc = add_card(slide, 7.90, y, 2.90, 0.96, fill_color=COLORS["white"], border_color=COLORS["border"])
        st = add_textbox(slide, 8.08, y + 0.12, 2.54, 0.28, f"{idx + 1}. {s_title}", 12, True, COLORS["dark"])
        sd = add_textbox(slide, 8.08, y + 0.42, 2.54, 0.46, s_desc, 10, False, COLORS["gray_text"])
        reveal_shapes.extend([sc, st, sd])

    add_footer(
        slide,
        f"{page_num:02d} / {body_total or BODY_TOTAL}",
        author_org=author_org,
        section_ctx=f"Capítulo {chapter_num} | {chapter_title}",
    )
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, [{"shapes": reveal_shapes, "effect": "fade", "trigger": "after"}])
    set_notes(
        slide,
        f"PORTADILLA CAPÍTULO {chapter_num}: Al avanzar desde la lámina anterior, la barra superior activa se desliza con Transformación (Morph) "
        "y aparece automáticamente la lista de subsecciones que componen este capítulo.",
    )


def _fill_slide_05_arch(slide, catalog: dict, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Una plataforma gestionada reduce 70 % la carga operativa de infraestructura", active_nav=1)
    add_card(slide, 0.6, 1.24, 8.20, 5.14, fill_color=COLORS["zone_project"], border_color=COLORS["border"])
    add_textbox(slide, 0.82, 1.33, 7.76, 0.26, "Proyecto Google Cloud | Flujo de entrada, ejecución y datos en zonas aisladas", 10, True, COLORS["gray_text"], FONT_MONO)

    z1_c = add_card(slide, 0.80, 1.70, 2.24, 4.48, fill_color=COLORS["zone_vpc"], border_color=COLORS["border"])
    z1_t = add_textbox(slide, 0.90, 1.79, 2.04, 0.28, "1. Borde y Acceso", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z1_i1 = add_icon_tile(slide, icon_png(catalog, "category", "networking"), 1.20, 2.18, 1.44, "Cloud Armor", "Escudo web y balanceo")
    z1_i2 = add_icon_tile(slide, icon_png(catalog, "category", "security-identity"), 1.20, 4.18, 1.44, "Cloud IAM", "Control de accesos")

    arr1 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.10), Inches(3.75), Inches(0.32), Inches(0.24))
    arr1.fill.solid()
    arr1.fill.fore_color.rgb = COLORS["blue"]
    arr1.line.fill.background()

    z2_c = add_card(slide, 3.48, 1.70, 2.30, 4.48, fill_color=COLORS["zone_group"], border_color=COLORS["border"])
    z2_t = add_textbox(slide, 3.58, 1.79, 2.10, 0.28, "2. Ejecución Elástica", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z2_i1 = add_icon_tile(slide, icon_png(catalog, "core", "cloud-run"), 3.91, 2.18, 1.44, "Cloud Run", "APIs sin servidor")
    z2_i2 = add_icon_tile(slide, icon_png(catalog, "core", "gke"), 3.91, 4.18, 1.44, "GKE", "Contenedores escalables")

    arr2 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5.84), Inches(3.75), Inches(0.32), Inches(0.24))
    arr2.fill.solid()
    arr2.fill.fore_color.rgb = COLORS["blue"]
    arr2.line.fill.background()

    z3_c = add_card(slide, 6.22, 1.70, 2.34, 4.48, fill_color=COLORS["zone_pod"], border_color=COLORS["border"])
    z3_t = add_textbox(slide, 6.32, 1.79, 2.14, 0.28, "3. Datos e IA", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z3_i1 = add_icon_tile(slide, icon_png(catalog, "core", "bigquery"), 6.67, 2.18, 1.44, "BigQuery", "Bodega analítica")
    z3_i2 = add_icon_tile(slide, icon_png(catalog, "core", "vertex-ai"), 6.67, 4.18, 1.44, "Vertex AI", "Modelos de IA")

    add_card(slide, 9.02, 1.24, 3.71, 5.14, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 9.26, 1.42, 3.24, 0.36, "Cómo fluye cada solicitud", 15, True, COLORS["dark"])
    flow_points = [
        ("1. Entrada filtrada", "El tráfico externo pasa primero por defensa web y validación de identidad."),
        ("2. Escala según demanda", "APIs y microservicios ajustan capacidad al instante sin servidores ociosos."),
        ("3. Analítica lista para negocio", "Los eventos alimentan reportes diarios y modelos predictivos sin procesos manuales."),
    ]
    flow_groups = []
    for idx, (head, body) in enumerate(flow_points):
        y = 1.94 + idx * 1.42
        fc = add_card(slide, 9.24, y, 3.27, 1.24, fill_color=COLORS["surface"], border_color=COLORS["border"])
        fh = add_textbox(slide, 9.40, y + 0.12, 2.95, 0.30, head, 13, True, COLORS["blue"])
        fb = add_textbox(slide, 9.40, y + 0.46, 2.95, 0.70, body, 11.5, False, COLORS["gray_text"])
        flow_groups.append([fc, fh, fb])

    micro = add_micro_bar(slide, "¿Por qué esta combinación?: Cloud Run evita administrar servidores en APIs y GKE aporta portabilidad para procesos núcleo.", kind="why", max_w=10.55)
    add_pill_button(slide, left=11.30, top=6.56, width=1.43, height=0.36, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 1 | Arquitectura y Valor", SUBSECTIONS_CH1, active_idx=0, page_label=f"05 / {BODY_TOTAL}")

    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(
        slide,
        [
            {"shapes": [z1_c, z1_t, *z1_i1, *z1_i2, *flow_groups[0]], "effect": "fade", "trigger": "after"},
            {"shapes": [arr1], "effect": "wipe_right", "trigger": "click"},
            {"shapes": [z2_c, z2_t, *z2_i1, *z2_i2, *flow_groups[1]], "effect": "fade", "trigger": "click"},
            {"shapes": [arr2], "effect": "wipe_right", "trigger": "click"},
            {"shapes": [z3_c, z3_t, *z3_i1, *z3_i2, *flow_groups[2], *micro], "effect": "fade", "trigger": "click"},
        ],
    )
    set_notes(
        slide,
        "POSTURA TÉCNICA Y ANIMACIÓN (3 pasos de flujo): La entrada se revela automáticamente tras la transición Morph; cada clic avanza con barrido horizontal hacia Ejecución Elástica y luego Datos e IA. "
        "Elegimos Cloud Run sobre máquinas virtuales para APIs sin estado porque elimina el parcheo de sistema operativo y escala a cero de noche. "
        "Configuración de referencia: subredes privadas /24 en región primaria, Cloud Load Balancing + Cloud Armor y Private Service Connect hacia BigQuery. "
        "DATOS DE REFERENCIA DE PLANTILLA: ajusta servicios y porcentajes según el inventario real de cargas del cliente.",
    )


def _fill_slide_06_comp(slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Servicios administrados reemplazan capacidad fija por escalado automático y gasto variable", active_nav=1)
    add_card(slide, 0.6, 1.30, 5.9, 0.54, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.38, 5.4, 0.36, "Situación actual: Capacidad fija", 14, True, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    add_card(slide, 6.83, 1.30, 5.9, 0.54, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    add_textbox(slide, 7.08, 1.38, 5.4, 0.36, "Propuesta Google Cloud: Elástica y gestionada", 14, True, COLORS["blue"], anchor=MSO_ANCHOR.MIDDLE)
    rows = [
        ("Escalabilidad", "Capacidad fija dimensionada para el pico anual.", "Ajuste automático según demanda real por segundo.", "4x más ágil"),
        ("Operación diaria", "Parches, respaldos y balanceadores manuales.", "Plataforma gestionada libera horas de mantenimiento.", "-6 h / semana"),
        ("Seguridad", "Controles aislados y rotación manual de llaves.", "Políticas centralizadas, cifrado y auditoría continua.", "Auditoría continua"),
        ("Control del gasto", "Gasto constante incluso en horarios sin tráfico.", "Compromisos CUD en base fija y alertas tempranas.", "-32 % mensual"),
    ]
    anim_steps = []
    for idx, (aspect, current_txt, gcp_txt, verdict) in enumerate(rows):
        y = 2.02 + idx * 1.18
        add_card(slide, 0.6, y, 5.9, 1.04, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 0.85, y + 0.12, 5.4, 0.28, aspect, 12.5, True, COLORS["dark"])
        add_textbox(slide, 0.85, y + 0.44, 5.4, 0.48, current_txt, 12, False, COLORS["gray_text"])

        rc = add_card(slide, 6.83, y, 5.9, 1.04, fill_color=COLORS["white"], border_color=COLORS["blue"])
        rt = add_textbox(slide, 7.08, y + 0.12, 3.25, 0.28, f"{aspect} en Google Cloud", 12.5, True, COLORS["green"])
        badge = add_card(slide, 10.42, y + 0.11, 2.12, 0.30, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
        badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = badge.text_frame.paragraphs[0]
        bp.text = verdict
        bp.font.name = FONT_MONO
        bp.font.size = Pt(8.5)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["green"]
        bp.alignment = PP_ALIGN.CENTER
        rg = add_textbox(slide, 7.08, y + 0.45, 5.45, 0.46, gcp_txt, 12, False, COLORS["dark"])
        anim_steps.append({"shapes": [rc, rt, badge, rg], "effect": "fade", "trigger": "click"})

    add_subsection_nav_footer(slide, "Cap. 1 | Arquitectura y Valor", SUBSECTIONS_CH1, active_idx=1, page_label=f"06 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(
        slide,
        "COMPARATIVA EJECUTIVA (Morph subsección Vista lógica -> Comparativa): Defiende con claridad por qué abandonar capacidad fija sobredimensionada para campañas estacionales. "
        "Conecta cada fila al hacer clic con un incidente o costo real vivido por el equipo actual. Sustituye cifras de referencia por mediciones verificadas.",
    )


def _fill_slide_07_sec(slide, catalog: dict, r1_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Cuatro capas de defensa protegen identidad, red, cifrado y auditoría por defecto", active_nav=1)
    blocks = [
        ("1. Identidad y Acceso", icon_png(catalog, "category", "security-identity"), COLORS["blue"], "Cada persona y servicio opera con el permiso mínimo indispensable y autenticación verificada sin llaves fijas."),
        ("2. Red y Perímetro", icon_png(catalog, "category", "networking"), COLORS["green"], "Las cargas productivas se ejecutan en redes privadas aisladas con defensa web activa ante ataques externos."),
        ("3. Cifrado y Secretos", icon_png(catalog, "core", "security-command-center"), COLORS["yellow"], "Información cifrada de extremo a extremo con rotación automatizada de credenciales y llaves bajo control cliente."),
        ("4. Observabilidad y Auditoría", icon_png(catalog, "category", "observability"), COLORS["red"], "Trazabilidad inmutable de cada acción administrativa y alertas tempranas centralizadas ante cualquier desvío."),
    ]
    coords = [(0.6, 1.32), (6.83, 1.32), (0.6, 3.92), (6.83, 3.92)]
    anim_steps = []
    for (title, icon_path, accent, desc), (x, y) in zip(blocks, coords):
        c = add_card(slide, x, y, 5.9, 2.38, fill_color=COLORS["white"], border_color=COLORS["border"])
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
        pic = slide.shapes.add_picture(str(icon_path), Inches(x + 0.28), Inches(y + 0.30), width=Inches(0.62))
        t1 = add_textbox(slide, x + 1.08, y + 0.38, 4.55, 0.42, title, 16, True, COLORS["dark"])
        t2 = add_textbox(slide, x + 0.30, y + 1.12, 5.30, 1.05, desc, 13.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, bar, pic, t1, t2], "effect": "fade", "trigger": "click"})

    add_card(slide, 0.6, 6.56, 8.95, 0.36, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.78, 6.58, 8.60, 0.32, "Controles diseñados por capas desde el inicio. La matriz de servicios técnicos se detalla en R1.", 10, False, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    add_pill_button(slide, left=9.68, top=6.56, width=1.48, height=0.36, label="Ver R1 ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=10, font_name=FONT_MONO, target_slide=r1_slide)
    add_pill_button(slide, left=11.30, top=6.56, width=1.43, height=0.36, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 1 | Arquitectura y Valor", SUBSECTIONS_CH1, active_idx=2, page_label=f"07 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "CONTROLES TÉCNICOS (PARA PREGUNTAS DE SEGURIDAD): Cloud IAM, WIF, IAP, Cloud Armor, VPC Service Controls, PSC, CMEK en Cloud KMS, Secret Manager, SCC y Audit Logs. Ver respaldo R1. Nota: no cites normativas de cumplimiento salvo que el usuario confirme exactamente cuáles aplican a su industria.")


def _fill_slide_09_finops(slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Un ahorro neto de USD 4,350/mes recupera la inversión en menos de 9 meses", active_nav=2)
    add_card(slide, 0.6, 1.24, 7.20, 5.14, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["Servidores\ny Apps", "Bases\nde datos", "Storage", "Red y\nSeguridad"]
    chart_data.add_series("Actual (USD/mes)", (6200, 4100, 1900, 1400))
    chart_data.add_series("Google Cloud (USD/mes)", (4100, 2850, 1250, 1050))
    chart_frame = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.82), Inches(1.38), Inches(6.75), Inches(4.82), chart_data)
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT_MAIN
    chart.legend.font.size = Pt(10.5)
    chart.has_title = True
    chart.chart_title.text_frame.text = "Gasto mensual por dominio (USD)"
    chart.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.category_axis.tick_labels.font.name = FONT_MAIN
    chart.category_axis.tick_labels.font.size = Pt(10.5)
    chart.value_axis.tick_labels.font.name = FONT_MAIN
    chart.value_axis.tick_labels.font.size = Pt(10)
    for idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = [COLORS["blue"], COLORS["green"]][idx]

    s_c1 = add_card(slide, 8.08, 1.24, 4.65, 2.48, fill_color=COLORS["surface"], border_color=COLORS["border"])
    s_t1 = add_textbox(slide, 8.32, 1.38, 4.2, 0.34, "Resumen financiero mensual", 15, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 2, Inches(8.30), Inches(1.82), Inches(4.20), Inches(1.68))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.55)
    tbl.columns[1].width = Inches(1.65)
    rows = [("Escenario", "USD / mes"), ("Infraestructura actual", "$13,600"), ("Google Cloud optimizado", "$9,250"), ("Ahorro neto (-32 %)", "$4,350")]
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

    s_c2 = add_card(slide, 8.08, 3.88, 4.65, 2.50, fill_color=COLORS["white"], border_color=COLORS["border"])
    s_t2 = add_textbox(slide, 8.32, 4.04, 4.2, 0.34, "Palancas de control presupuestario", 15, True, COLORS["green"])
    s_p2 = add_paragraphs(
        slide,
        8.32,
        4.48,
        4.2,
        1.75,
        [
            "Compromisos de uso (CUD) de 1 año en cargas estables.",
            "Ciclo de vida automático hacia capas frías en Storage.",
            "Alertas presupuestarias al 50 %, 80 % y 100 %.",
        ],
        font_size=12.5,
        bold=False,
        color=COLORS["gray_text"],
        space_after_pt=8,
    )
    add_micro_bar(slide, "¿Por qué CUDs + auto-escalado?: aseguran tarifa reducida en la base fija y gasto cero fuera de horario.", kind="why", max_w=10.55)
    add_pill_button(slide, left=11.30, top=6.56, width=1.43, height=0.36, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 2 | FinOps y Plan", SUBSECTIONS_CH2, active_idx=0, page_label=f"09 / {BODY_TOTAL}")

    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(
        slide,
        [
            {"shapes": [s_c1, s_t1, tbl_shape], "effect": "fade", "trigger": "click"},
            {"shapes": [s_c2, s_t2, s_p2], "effect": "fade", "trigger": "click"},
        ],
    )
    set_notes(
        slide,
        "DESGLOSE FINOPS Y SKUS: Modelado referencial con Pricing Calculator sobre capacidad base CUD 1 año (60 %), auto-escalado a cero en APIs y Cloud Storage Autoclass.\n"
        "DATOS DE REFERENCIA DE PLANTILLA: reemplaza cada monto por la factura actual real del cliente y la exportación verificada de Google Cloud Pricing Calculator.",
    )


def _fill_slide_10_risks(slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "El alcance por etapas acota la exposición inicial y mitiga cuatro riesgos clave", active_nav=2)
    add_textbox(slide, 0.6, 1.24, 5.5, 0.34, "Alcance por etapas", 15, True, COLORS["dark"])
    stages = [
        ("HOY | Etapa inicial", "Portales web, APIs sin estado y analítica prioritaria. El ERP legado central permanece intacto.", COLORS["zone_pod"], COLORS["green"]),
        ("ESCALAMIENTO | Olas siguientes", "Bases transaccionales críticas tras validar latencia p95, replicación y ensayos de contingencia.", COLORS["zone_group"], COLORS["blue"]),
        ("EVOLUCIÓN | Mediano plazo", "Automatización multi-región y asistentes de IA generativa sobre datos ya gobernados.", COLORS["surface"], COLORS["dark"]),
    ]
    for idx, (head, desc, fill, accent) in enumerate(stages):
        y = 1.66 + idx * 1.62
        add_card(slide, 0.6, y, 5.45, 1.46, fill_color=fill, border_color=accent)
        add_textbox(slide, 0.84, y + 0.14, 4.98, 0.30, head, 11.5, True, accent, FONT_MONO)
        add_textbox(slide, 0.84, y + 0.48, 4.98, 0.86, desc, 12.5, False, COLORS["dark"])

    add_textbox(slide, 6.32, 1.24, 6.4, 0.34, "Riesgos reales y mitigación desde el día uno", 15, True, COLORS["dark"])
    risks = [
        ("1. Conectividad y latencia híbrida", "Pruebas sintéticas p95 y enlace privado antes de mover tráfico productivo.", COLORS["blue"]),
        ("2. Disciplina FinOps y desvíos de uso", "Topes máximos de auto-escalado, etiquetas obligatorias y alertas automáticas.", COLORS["green"]),
        ("3. Curva de adopción del equipo", "Acompañamiento práctico en las primeras dos olas y guías operativas estandarizadas.", COLORS["yellow"]),
        ("4. Convivencia con sistemas legado", "Integración desacoplada vía APIs y colas sin exigir reescritura inmediata.", COLORS["red"]),
    ]
    anim_steps = []
    for idx, (rtitle, rmit, accent) in enumerate(risks):
        y = 1.66 + idx * 1.20
        rc = add_card(slide, 6.32, y, 6.41, 1.06, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.32), Inches(y), Inches(0.11), Inches(1.06))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        rt = add_textbox(slide, 6.56, y + 0.12, 6.00, 0.30, rtitle, 13, True, COLORS["dark"])
        rm = add_textbox(slide, 6.56, y + 0.46, 6.00, 0.50, rmit, 12, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [rc, strip, rt, rm], "effect": "fade", "trigger": "click"})

    add_pill_button(slide, left=11.30, top=6.56, width=1.43, height=0.36, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 2 | FinOps y Plan", SUBSECTIONS_CH2, active_idx=1, page_label=f"10 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "ALCANCE Y RIESGOS (Morph subsección Caso financiero -> Alcance y riesgos): Enmarca los límites iniciales como rigor profesional y anticipa cuatro objeciones reales de comité revelando cada mitigación al clic.")


def _fill_slide_11_roadmap(slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Cuatro fases en 14 semanas migran cargas críticas sin corte operativo", active_nav=2)
    phases = [
        ("FASE 1 | Semanas 1-3", "Descubrimiento", COLORS["blue"], "Inventario de aplicaciones, estructura base de cuentas y línea base de costos actuales.", "Inventario y línea base FinOps cerrados."),
        ("FASE 2 | Semanas 4-7", "Piloto", COLORS["green"], "Despliegue no productivo en Cloud Run/GKE con tráfico controlado y pruebas de carga.", "Latencia p95 < 120 ms e IAM validados."),
        ("FASE 3 | Semanas 8-14", "Migración", COLORS["yellow"], "Corte progresivo por oleadas con replicación continua de datos y ensayos de reversa.", "Rollback probado y corte sin interrupción."),
        ("FASE 4 | Continuo", "Operación", COLORS["dark"], "Monitoreo 24/7 por objetivos de servicio, optimización de CUDs y casos de IA.", "Gobierno FinOps mensual y SLO activos."),
    ]
    anim_steps = []
    for idx, (tag, title, accent, desc, deliverable) in enumerate(phases):
        x = 0.6 + idx * 3.12
        c = add_card(slide, x, 1.40, 2.82, 5.10, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.40), Inches(2.82), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        t_tag = add_textbox(slide, x + 0.14, 1.48, 2.54, 0.30, tag, 10, True, COLORS["white"] if accent != COLORS["yellow"] else COLORS["dark"], FONT_MONO)
        t_tit = add_textbox(slide, x + 0.18, 2.04, 2.46, 0.44, title, 18, True, COLORS["dark"])
        t_desc = add_textbox(slide, x + 0.18, 2.60, 2.46, 1.95, desc, 13, False, COLORS["gray_text"])
        ec = add_card(slide, x + 0.16, 4.94, 2.50, 1.36, fill_color=COLORS["surface"], border_color=COLORS["border"])
        el = add_textbox(slide, x + 0.26, 5.04, 2.30, 0.26, "Entregable verificable", 10, True, COLORS["blue"], FONT_MONO)
        ed = add_textbox(slide, x + 0.26, 5.36, 2.30, 0.82, deliverable, 12, True, COLORS["dark"])
        phase_group = [c, hdr, t_tag, t_tit, t_desc, ec, el, ed]
        if idx > 0:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x - 0.26), Inches(3.80), Inches(0.22), Inches(0.22))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = COLORS["blue"]
            arrow.line.fill.background()
            anim_steps.append({"shapes": [arrow], "effect": "wipe_right", "trigger": "click"})
            anim_steps.append({"shapes": phase_group, "effect": "fade", "trigger": "click"})
    add_subsection_nav_footer(slide, "Cap. 2 | FinOps y Plan", SUBSECTIONS_CH2, active_idx=2, page_label=f"11 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "HOJA DE RUTA (Morph subsección Alcance y riesgos -> Hoja de ruta): Fase 1 queda visible al entrar y cada clic avanza flecha y etapa siguiente. DATOS DE REFERENCIA DE PLANTILLA: ajusta semanas e hitos al calendario real aprobado con el cliente.")


def _fill_slide_12_closing(slide, qa_index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Sí, la migración es viable: tres decisiones habilitan el piloto este mes", active_nav=3)
    c_card = add_card(slide, 0.6, 1.24, 12.13, 1.10, fill_color=COLORS["zone_pod"], border_color=COLORS["green"], border_pt=1.5)
    add_textbox(slide, 0.86, 1.33, 4.2, 0.24, "CONCLUSIÓN EJECUTIVA", 9.5, True, COLORS["green"], FONT_MONO)
    add_textbox(slide, 0.86, 1.60, 11.60, 0.62, "Es viable migrar sin cortes operativos: la plataforma gestionada reduce 32 % el gasto mensual (USD 4,350/mes) y mejora 2.6x la latencia en 14 semanas.", 13.5, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 3, Inches(0.6), Inches(2.52), Inches(12.13), Inches(2.90))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(6.93)
    tbl.columns[1].width = Inches(3.00)
    tbl.columns[2].width = Inches(2.20)
    data = [
        ("Decisión inmediata", "Frente responsable", "Horizonte"),
        ("1. Aprobar estructura base de cuentas, red privada y permisos", "Arquitectura y Seguridad", "Semana 1"),
        ("2. Validar presupuesto mensual y esquema inicial de compromisos", "Finanzas y FinOps", "Semana 2"),
        ("3. Iniciar piloto no productivo de APIs y bodega analítica", "Plataforma y Producto", "Semana 3"),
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
    add_card(slide, 0.6, 5.62, 8.30, 0.88, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.84, 5.70, 7.82, 0.72, "Créditos de referencia: Iconos Google Cloud 2026 (cloud.google.com/icons), Material Symbols (Apache 2.0) y tipografía Roboto.", 11, False, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    btn_qa = add_pill_button(slide, left=9.12, top=5.76, width=2.05, height=0.58, label="Respaldo ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=12, target_slide=qa_index_slide)
    btn_gl = add_pill_button(slide, left=11.30, top=5.76, width=1.43, height=0.58, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=11, font_name=FONT_MONO, target_slide=glossary_slide)
    add_footer(slide, f"12 / {BODY_TOTAL}", section_ctx="4. Decisiones | Conclusión y Cierre")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(
        slide,
        [
            {"shapes": [c_card], "effect": "pulse", "trigger": "after"},
            {"shapes": [tbl_shape, btn_qa, btn_gl], "effect": "fade", "trigger": "click"},
        ],
    )
    set_notes(slide, "CIERRE Y TRANSICIÓN A Q&A: Al deslizar la barra superior hacia Decisiones, resalta suavemente la Conclusión Ejecutiva y revela al clic las 3 acciones con fechas reales. DATOS DE REFERENCIA DE PLANTILLA: actualiza cifras y plazos antes de enviar al comité.")


# ---------------------------------------------------------------------------
# ANEXO INTERACTIVO Q&A (ÍNDICE, R1..R6) Y GLOSARIO
# ---------------------------------------------------------------------------

def add_annex_header_buttons(slide, back_target, glossary_slide, back_label: str = "◂ Volver al índice") -> None:
    add_pill_button(slide, left=8.45, top=0.11, width=2.68, height=0.29, label=back_label, fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=9.5, font_name=FONT_MONO, target_slide=back_target)
    add_pill_button(slide, left=11.28, top=0.11, width=1.45, height=0.29, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["dark"], border_color=COLORS["border"], font_size=9.5, font_name=FONT_MONO, target_slide=glossary_slide)


def _fill_slide_13_index(slide, closing_slide, glossary_slide, r_slides: list) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Láminas de respaldo para responder preguntas de comité en detalle", nav_label="ANEXO Q&A | LÁMINAS DE RESPALDO")
    add_annex_header_buttons(slide, closing_slide, glossary_slide, back_label="◂ Volver al cierre")
    cols = [
        ("SEGURIDAD", COLORS["red"], [("R1: Defensa por capas", "Identidad federada (WIF/IAP), perímetro privado VPC y Cloud Armor, llaves propias CMEK y auditoría continua SCC.", r_slides[0])]),
        ("FINOPS", COLORS["green"], [("R2: Desglose y CUDs", "Aporte mensual por palanca de ahorro y comparativa entre uso bajo demanda, CUD 1 año y CUD 3 años.", r_slides[1])]),
        ("MIGRACIÓN", COLORS["yellow"], [("R3: Sin corte y Rollback", "Estrategia Blue/Green por oleadas, holgura operativa 3x ante picos y protocolo de reversa en menos de 15 min.", r_slides[2])]),
        ("ALTERNATIVAS", COLORS["blue"], [("R4: Servidores (1 vs. 2)", "Cloud Run y GKE frente a VMs dedicadas.", r_slides[3]), ("R5: Datos e Ingesta", "BigQuery vs. bodega en VMs + Transfer Appliance.", r_slides[4]), ("R6: Portabilidad", "Estándares OCI y PostgreSQL para evitar lock-in.", r_slides[5])]),
    ]
    col_w = 2.90
    gap = 0.175
    for idx, (cat_name, accent, items) in enumerate(cols):
        x = 0.6 + idx * (col_w + gap)
        add_card(slide, x, 1.38, col_w, 5.26, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.38), Inches(col_w), Inches(0.42))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        add_textbox(slide, x + 0.12, 1.44, col_w - 0.24, 0.30, cat_name, 11, True, COLORS["dark"] if accent == COLORS["yellow"] else COLORS["white"], FONT_MONO, PP_ALIGN.CENTER)
        card_h = 1.42 if len(items) == 3 else 2.60
        start_y = 1.98 if len(items) == 3 else 2.55
        for j, (btn_title, desc, target) in enumerate(items):
            y = start_y + j * (card_h + 0.14)
            add_card(slide, x + 0.16, y, col_w - 0.32, card_h, fill_color=COLORS["surface"], border_color=COLORS["border"])
            add_textbox(slide, x + 0.28, y + 0.14, col_w - 0.56, 0.50 if len(items) == 3 else 1.45, desc, 11.5, False, COLORS["gray_text"])
            add_pill_button(slide, left=x + 0.28, top=y + card_h - 0.52, width=col_w - 0.56, height=0.40, label=f"{btn_title} ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=10, target_slide=target)
    add_footer(slide, "ÍNDICE", section_ctx="Anexo Técnico | Índice de Respaldos")
    pm.set_transition_fade(slide, speed="med")
    set_notes(
        slide,
        "ÍNDICE Q&A: Selecciona cualquier respaldo para saltar directamente y regresa arriba con \"◂ Volver al cierre\" o \"◂ Volver al índice\".\n"
        "ESCALABILIDAD MODULAR: 6 respaldos es solo un ejemplo base; puedes mantener 1 a 3 para presentaciones rápidas o duplicar tarjetas y láminas R7, R8... para estudio de certificaciones GCP y temas extensos.",
    )


def build_r1_security_layers(slide, index_slide, glossary_slide, catalog: dict) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R1: Identidad federada, perímetro privado y llaves propias blindan cada capa", nav_label="RESPALDO R1 | SEGURIDAD POR CAPAS")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    layers = [
        ("Identidad", COLORS["blue"], icon_png(catalog, "category", "security-identity"), ["Cloud IAM por Organización y Proyecto.", "Workload Identity Federation (WIF) sin llaves estáticas.", "Identity-Aware Proxy (IAP) para accesos internos."]),
        ("Red y Borde", COLORS["green"], icon_png(catalog, "category", "networking"), ["Subredes VPC segmentadas sin IP pública en backends.", "Cloud Armor (WAF y mitigación DDoS).", "Private Service Connect (PSC) y VPC Service Controls."]),
        ("Datos y Llaves", COLORS["yellow"], icon_png(catalog, "core", "security-command-center"), ["Cifrado en reposo y tránsito obligatorio.", "Llaves administradas por el cliente (CMEK) en Cloud KMS.", "Secret Manager con rotación automática de credenciales."]),
        ("Detección y Auditoría", COLORS["red"], icon_png(catalog, "category", "observability"), ["Security Command Center (SCC) para postura continua.", "Cloud Audit Logs inmutables por cuenta y recurso.", "Alertas en Cloud Monitoring ante cambios sensibles."]),
    ]
    coords = [(0.6, 1.32), (6.83, 1.32), (0.6, 4.02), (6.83, 4.02)]
    anim_steps = []
    for (title, accent, icon_p, body_items), (x, y) in zip(layers, coords):
        c = add_card(slide, x, y, 5.9, 2.52, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(y + 0.24), width=Inches(0.56))
        t = add_textbox(slide, x + 0.94, y + 0.30, 4.70, 0.38, title, 16, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.26, y + 0.96, 5.38, 1.44, body_items, font_size=12.5, bold=False, color=COLORS["gray_text"], space_after_pt=6)
        anim_steps.append({"shapes": [c, strip, pic, t, p], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R1", section_ctx="Anexo Técnico | Seguridad")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R1: Responde preguntas de CISO sobre federación de identidad (OIDC/SAML), aislamiento de red y custodia de llaves CMEK.")


def build_r2_finops_cuds(slide, index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R2: Compromisos CUD y apagado automático explican el 80 % del ahorro", nav_label="RESPALDO R2 | FINOPS Y CUD")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.32, 6.45, 5.24, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["CUD base fija", "Escala a cero", "Storage Autoclass", "Right-sizing BD"]
    chart_data.add_series("Ahorro mensual (USD)", (1950, 1100, 650, 650))
    cf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.82), Inches(1.50), Inches(6.00), Inches(4.85), chart_data)
    ch = cf.chart
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = "Aporte mensual al ahorro total (USD 4,350/mes)"
    ch.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    ch.chart_title.text_frame.paragraphs[0].font.bold = True
    ch.series[0].format.fill.solid()
    ch.series[0].format.fill.fore_color.rgb = COLORS["green"]

    c1 = add_card(slide, 7.30, 1.32, 5.43, 2.75, fill_color=COLORS["surface"], border_color=COLORS["border"])
    t1 = add_textbox(slide, 7.54, 1.46, 4.95, 0.34, "Cómo funcionan los compromisos (CUD)", 15, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 3, Inches(7.52), Inches(1.90), Inches(4.98), Inches(1.92))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.66)
    tbl.columns[1].width = Inches(1.66)
    tbl.columns[2].width = Inches(1.66)
    rows = [("Modalidad", "Descuento ref.", "Flexibilidad"), ("Bajo demanda", "0 % base", "Total por segundo"), ("CUD 1 año (elegido)", "Estabilidad base", "Equilibrio riesgo/ahorro"), ("CUD 3 años", "Máximo ahorro", "Solo carga consolidada")]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(10.5)
            p.font.bold = r_i in (0, 2)
            if r_i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["blue"]
                p.font.color.rgb = COLORS["white"]
            elif r_i == 2:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["zone_pod"]
                p.font.color.rgb = COLORS["green"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["white"]
                p.font.color.rgb = COLORS["dark"]

    c2 = add_card(slide, 7.30, 4.24, 5.43, 2.32, fill_color=COLORS["white"], border_color=COLORS["border"])
    t2 = add_textbox(slide, 7.54, 4.40, 4.95, 0.34, "Regla de protección contra sobrecompromiso", 14, True, COLORS["blue"])
    p2 = add_paragraphs(
        slide,
        7.54,
        4.84,
        4.95,
        1.56,
        [
            "Cubrimos solo el 60 % del piso estable medido en Fase 1.",
            "El 40 % restante escala elásticamente con topes máximos de cuota.",
            "Etiquetado obligatorio (app, entorno, centro de costo) en el 100 % de recursos.",
        ],
        font_size=12,
        bold=False,
        color=COLORS["gray_text"],
        space_after_pt=6,
    )
    add_footer(slide, "R2", section_ctx="Anexo Técnico | FinOps y CUDs")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(
        slide,
        [
            {"shapes": [c1, t1, tbl_shape], "effect": "fade", "trigger": "click"},
            {"shapes": [c2, t2, p2], "effect": "fade", "trigger": "click"},
        ],
    )
    set_notes(slide, "RESPALDO R2: Detalla por qué conviene iniciar con CUD a 1 año tras medir el piso real en Fase 1 y evitar compromisos rígidos a 3 años desde el día uno. DATOS DE REFERENCIA DE PLANTILLA: reemplaza montos con la exportación real del Google Cloud Pricing Calculator.")


def build_r3_migration_rollback(slide, index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R3: Balanceo Blue/Green y replicación continua permiten reversa en menos de 15 minutos", nav_label="RESPALDO R3 | MIGRACIÓN Y ROLLBACK")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.28, 12.13, 1.12, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
    add_textbox(slide, 0.85, 1.38, 8.2, 0.34, "Pregunta: ¿Qué ocurre si cae una zona, sube 3x la demanda o falla un corte?", 14, True, COLORS["dark"])
    add_textbox(slide, 0.85, 1.76, 8.2, 0.48, "Criterio: Continuidad automática por diseño y retorno inmediato al entorno previo antes que corte total.", 12, False, COLORS["gray_text"])
    vbadge = add_card(slide, 9.40, 1.50, 3.05, 0.62, fill_color=COLORS["green"], border_color=COLORS["green"])
    vbadge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    vp = vbadge.text_frame.paragraphs[0]
    vp.text = "MARGEN VERIFICADO: HOLGURA 3x"
    vp.font.name = FONT_MONO
    vp.font.size = Pt(10.5)
    vp.font.bold = True
    vp.font.color.rgb = COLORS["white"]
    vp.alignment = PP_ALIGN.CENTER
    add_card(slide, 0.6, 2.58, 12.13, 1.42, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 2.68, 7.0, 0.30, "Indicador de margen operativo ante picos y fallos", 14, True, COLORS["dark"])
    cur_x = 0.85
    for lbl, col, w in (("RIESGO (<1x)", COLORS["red"], 2.8), ("MÍNIMO (1x)", COLORS["yellow"], 3.0), ("OBJETIVO CON HOLGURA (3x + MULTI-ZONA)", COLORS["green"], 5.83)):
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cur_x), Inches(3.12), Inches(w), Inches(0.48))
        seg.fill.solid()
        seg.fill.fore_color.rgb = col
        seg.line.fill.background()
        seg.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = seg.text_frame.paragraphs[0]
        p.text = lbl
        p.font.name = FONT_MONO
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = COLORS["dark"] if col == COLORS["yellow"] else COLORS["white"]
        p.alignment = PP_ALIGN.CENTER
        cur_x += w
    cards = [
        ("ACTUAL (ELEGIDO)", COLORS["green"], COLORS["zone_pod"], "Blue/Green + Multi-zona", "Redirección gradual de tráfico en balanceador. Reversa completa en < 15 min si falla una métrica SLO."),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], "Corte Big-Bang en ventana nocturna", "Mayor riesgo de indisponibilidad prolongada si aparecen incompatibilidades en producción."),
        ("MEJORA FUTURA", COLORS["blue"], COLORS["zone_group"], "Activo-Activo Multi-Región", "Activable en evolución posterior si el negocio exige RPO < 5 s ante caída regional completa."),
    ]
    anim_steps = []
    for idx, (st, accent, fill, title, desc) in enumerate(cards):
        x = 0.6 + idx * 4.12
        c = add_card(slide, x, 4.18, 3.88, 2.40, fill_color=COLORS["white"], border_color=COLORS["border"])
        b = add_card(slide, x + 0.20, 4.36, 2.25, 0.30, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = st
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        t = add_textbox(slide, x + 0.20, 4.82, 3.48, 0.42, title, 14, True, COLORS["dark"])
        d = add_textbox(slide, x + 0.20, 5.30, 3.48, 1.05, desc, 12, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, b, t, d], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R3", section_ctx="Anexo Técnico | Migración y Rollback")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R3: Explicar estrategia de doble escritura temporal o CDC durante la ventana de transición antes de apagar el origen.")


def build_r4_compute_alternatives(slide, index_slide, glossary_slide, catalog: dict) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R4: Cloud Run y GKE superan a máquinas virtuales dedicadas en agilidad operativa", nav_label="RESPALDO R4 | SERVIDORES Y APPS")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.28, 12.13, 0.62, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.38, 11.65, 0.42, "Criterio decisivo: menor esfuerzo de administración de sistema operativo manteniendo portabilidad estándar de contenedores.", 13, True, COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
    options = [
        ("ELEGIDO | APIs y Eventos", COLORS["green"], COLORS["zone_pod"], icon_png(catalog, "core", "cloud-run"), "Cloud Run", ["Escala a cero sin tráfico.", "Despliegue directo desde contenedor OCI.", "Sin clústeres ni nodos por parchar."]),
        ("ELEGIDO | Cargas Núcleo", COLORS["blue"], COLORS["zone_group"], icon_png(catalog, "core", "gke"), "GKE Autopilot", ["Orquestación Kubernetes administrada por Google.", "Afinidad avanzada de red y volúmenes.", "Portabilidad multi-nube real."]),
        ("DESCARTADO | Uso Base", COLORS["red"], COLORS["zone_fw"], icon_png(catalog, "core", "compute-engine"), "Compute Engine (VMs)", ["Exige parcheo de SO y manejo de discos.", "Sobrecarga fija en horarios valle.", "Solo reservado para software legado incompatible."]),
    ]
    anim_steps = []
    for idx, (badge_txt, accent, fill, icon_p, title, bullets) in enumerate(options):
        x = 0.6 + idx * 4.12
        c = add_card(slide, x, 2.08, 3.88, 4.48, fill_color=COLORS["white"], border_color=accent if idx < 2 else COLORS["border"])
        b = add_card(slide, x + 0.22, 2.28, 2.55, 0.30, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = badge_txt
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(2.78), width=Inches(0.68))
        t = add_textbox(slide, x + 1.06, 2.90, 2.60, 0.44, title, 17, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.24, 3.68, 3.40, 2.60, bullets, font_size=13, bold=False, color=COLORS["gray_text"], space_after_pt=8)
        anim_steps.append({"shapes": [c, b, pic, t, p], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R4", section_ctx="Anexo Técnico | Servidores y Apps")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R4: Comparativa enfocada Cloud Run + GKE vs. Compute Engine IaaS puro. Postura recomendada: usar VMs únicamente para software heredado sin contenedor.")


def build_r5_data_alternatives(slide, index_slide, glossary_slide, catalog: dict) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R5: BigQuery gestionado elimina mantenimiento de clústeres frente a bodegas en VMs", nav_label="RESPALDO R5 | ALTERNATIVAS DE DATOS")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    cards = [
        ("ELEGIDO", COLORS["green"], COLORS["zone_pod"], icon_png(catalog, "core", "bigquery"), "BigQuery + Cloud Storage (Serverless)", ["Separa procesamiento y almacenamiento sin aprovisionar nodos.", "Particionamiento y clustering controlan el costo por consulta.", "Integración directa con analítica e IA en Vertex AI."]),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], icon_png(catalog, "category", "databases"), "Bodega analítica autoadministrada en VMs", ["Costo fijo 24/7 por discos y servidores dimensionados al pico.", "Requiere afinación manual de índices, vacuum y respaldos.", "Mayor latencia en consultas concurrentes no planificadas."]),
    ]
    anim_steps = []
    for idx, (badge_txt, accent, fill, icon_p, title, body_items) in enumerate(cards):
        x = 0.6 + idx * 6.23
        c = add_card(slide, x, 1.38, 5.90, 3.70, fill_color=COLORS["white"], border_color=accent if idx == 0 else COLORS["border"])
        b = add_card(slide, x + 0.24, 1.58, 1.55, 0.30, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = badge_txt
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9.5)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(2.08), width=Inches(0.68))
        t = add_textbox(slide, x + 1.08, 2.20, 4.55, 0.44, title, 16, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.24, 2.98, 5.42, 1.90, body_items, font_size=13, bold=False, color=COLORS["gray_text"], space_after_pt=8)
        anim_steps.append({"shapes": [c, b, pic, t, p], "effect": "fade", "trigger": "click"})
    mc = add_card(slide, 0.6, 5.32, 12.13, 1.24, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    mpic = slide.shapes.add_picture(str(icon_png(catalog, "category", "migration")), Inches(0.84), Inches(5.58), width=Inches(0.64))
    mt1 = add_textbox(slide, 1.66, 5.44, 10.80, 0.34, "Estrategia para carga inicial masiva de datos históricos", 14, True, COLORS["blue"])
    mt2 = add_textbox(slide, 1.66, 5.82, 10.80, 0.58, "Storage Transfer Service automatiza transferencias por red. Cuando el volumen supera el enlace corporativo, Transfer Appliance permite envío físico cifrado.", 12.5, False, COLORS["dark"])
    anim_steps.append({"shapes": [mc, mpic, mt1, mt2], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R5", section_ctx="Anexo Técnico | Alternativas de Datos")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R5: Cubre arquitectura analítica e ingesta inicial de grandes volúmenes históricos.")


def build_r6_portability_lockin(slide, index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R6: Estándares OCI y PostgreSQL acotan la dependencia de un único proveedor", nav_label="RESPALDO R6 | PORTABILIDAD Y LOCK-IN")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.28, 12.13, 0.64, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.38, 11.65, 0.44, "Criterio decisivo: conservar portabilidad de aplicaciones, datos relacionales e infraestructura como código sin renunciar a servicios gestionados.", 13, True, COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
    rows = [
        ("ACTUAL (ELEGIDO)", COLORS["green"], COLORS["zone_pod"], "Contenedores OCI + PostgreSQL + Terraform", "Las aplicaciones corren en imágenes estándar sobre Cloud Run/GKE, los datos usan motor PostgreSQL abierto y toda la red se versiona en Terraform."),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], "Lógica acoplada a APIs propietarias", "Reescribir reglas de negocio dentro de disparadores o bases no portables eleva el costo futuro de salida."),
        ("MEJORA FUTURA", COLORS["blue"], COLORS["zone_group"], "Despliegue híbrido o multi-nube selectivo", "Si una regulación sectorial exige respaldo externo en otra nube, los mismos contenedores e IaC permiten replicación controlada."),
    ]
    anim_steps = []
    for idx, (st, accent, fill, title, desc) in enumerate(rows):
        y = 2.12 + idx * 1.48
        c = add_card(slide, 0.6, y, 12.13, 1.32, fill_color=COLORS["white"], border_color=COLORS["border"])
        b = add_card(slide, 0.84, y + 0.22, 2.25, 0.32, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = st
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9.5)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        t = add_textbox(slide, 3.30, y + 0.18, 9.20, 0.34, title, 15, True, COLORS["dark"])
        d = add_textbox(slide, 3.30, y + 0.56, 9.20, 0.64, desc, 12.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, b, t, d], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R6", section_ctx="Anexo Técnico | Portabilidad y Lock-in")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R6: Responde objeciones de comité sobre vendor lock-in con decisiones concretas en código, contenedores y datos.")


def _fill_slide_20_glossary(slide, index_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Glosario de términos técnicos en lenguaje sencillo", nav_label="GLOSARIO DE REFERENCIA RÁPIDA")
    back_btn = add_pill_button(slide, left=8.45, top=0.11, width=2.10, height=0.29, label="◂ Volver", fill_color=COLORS["blue"], text_color=COLORS["white"], border_color=COLORS["blue"], font_size=9.5, font_name=FONT_MONO)
    set_last_viewed_action(back_btn)
    add_pill_button(slide, left=10.70, top=0.11, width=2.03, height=0.29, label="Índice Q&A", fill_color=COLORS["surface"], text_color=COLORS["dark"], border_color=COLORS["border"], font_size=9.5, font_name=FONT_MONO, target_slide=index_slide)
    cats = [
        ("Red y Seguridad", COLORS["red"], [("IAM", "Controla quién accede a qué recurso y con qué permiso."), ("VPC", "Red privada aislada dentro de Google Cloud."), ("WAF / Cloud Armor", "Escudo que filtra ataques web y tráfico malicioso."), ("WIF / IAP", "Acceso sin contraseñas fijas ni VPN tradicional."), ("KMS / CMEK", "Servicio y llaves propias para cifrar información."), ("PSC", "Conexión privada interna sin pasar por Internet.")]),
        ("Servidores y Apps", COLORS["blue"], [("Cloud Run", "Ejecuta APIs bajo demanda escalando a cero."), ("GKE Autopilot", "Orquesta contenedores sin administrar servidores base."), ("OCI", "Formato estándar universal para empaquetar aplicaciones."), ("Blue / Green", "Publicar versión nueva en paralelo para corte seguro."), ("Rollback", "Retorno rápido a la versión estable anterior."), ("SLO / SLA", "Objetivo interno y compromiso formal de disponibilidad.")]),
        ("Datos e IA", COLORS["green"], [("BigQuery", "Bodega analítica para consultar grandes volúmenes."), ("Vertex AI", "Plataforma para entrenar y operar modelos de IA."), ("TPU", "Hardware especializado de Google para cargas de IA."), ("p95", "Tiempo máximo que tarda el 95 % de las solicitudes."), ("Storage Transfer", "Servicio para mover archivos hacia la nube por red."), ("Transfer Appliance", "Equipo físico seguro para enviar terabytes sin saturar red.")]),
        ("FinOps y Gobierno", COLORS["dark"], [("FinOps", "Práctica para alinear gasto cloud con valor de negocio."), ("CUD", "Descuento por compromiso de uso estable a 1 o 3 años."), ("TCO", "Costo total sumando infraestructura, licencias y operación."), ("Landing Zone", "Estructura base inicial de cuentas, red y seguridad."), ("Right-sizing", "Ajustar capacidad contratada al consumo real medido."), ("Autoclass", "Mueve archivos poco usados a almacenamiento económico.")]),
    ]
    col_w = 2.90
    gap = 0.175
    for idx, (cat, accent, terms) in enumerate(cats):
        x = 0.6 + idx * (col_w + gap)
        add_card(slide, x, 1.32, col_w, 5.42, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.32), Inches(col_w), Inches(0.42))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        add_textbox(slide, x + 0.12, 1.38, col_w - 0.24, 0.30, cat, 11, True, COLORS["white"], FONT_MONO, PP_ALIGN.CENTER)
        for t_idx, (term, definition) in enumerate(terms):
            y = 1.84 + t_idx * 0.80
            add_textbox(slide, x + 0.14, y, col_w - 0.28, 0.24, term, 10.5, True, accent, FONT_MONO)
            add_textbox(slide, x + 0.14, y + 0.23, col_w - 0.28, 0.52, definition, 9.5, False, COLORS["gray_text"])
    add_footer(slide, "GLOSARIO", section_ctx="Referencia | Glosario de Términos")
    pm.set_transition_fade(slide, speed="med")
    set_notes(slide, "GLOSARIO: Usa \"◂ Volver\" para regresar automáticamente a la diapositiva previa en modo Presentación.")


def build_presentation(tokens: dict, catalog: dict) -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    apply_theme(prs, tokens)

    build_slide_01_cover(prs)
    build_slide_02_impact(prs)
    build_slide_03_roadmap_human(prs)

    build_chapter_divider(
        prs,
        chapter_idx=1,
        chapter_num="01",
        chapter_title="Arquitectura y Valor",
        chapter_subtitle="Cómo funciona la plataforma gestionada, qué mejora frente al escenario actual y cómo se protege cada capa.",
        subsections=[
            ("Vista lógica", "Flujo desde borde seguro hacia ejecución elástica e IA."),
            ("Comparativa", "Impacto frente a servidores fijos y parches manuales."),
            ("Seguridad", "Cuatro capas de defensa activas desde el día uno."),
        ],
        page_num=4,
    )

    s05_arch = new_content_slide(prs)
    s06_comp = new_content_slide(prs)
    s07_sec = new_content_slide(prs)

    build_chapter_divider(
        prs,
        chapter_idx=2,
        chapter_num="02",
        chapter_title="FinOps y Plan de Ejecución",
        chapter_subtitle="Retorno financiero verificable, acotamiento de riesgos reales y despliegue por fases sin detener la operación.",
        subsections=[
            ("Caso financiero", "Ahorro neto mensual y palancas de control presupuestario."),
            ("Alcance y riesgos", "Qué entra en la ola inicial y cómo se mitiga cada riesgo."),
            ("Hoja de ruta", "Cuatro fases con entregables medibles y rollback."),
        ],
        page_num=8,
    )

    s09_finops = new_content_slide(prs)
    s10_risks = new_content_slide(prs)
    s11_roadmap = new_content_slide(prs)
    s12_closing = new_content_slide(prs)
    s13_index = new_content_slide(prs)
    r_slides = [new_content_slide(prs) for _ in range(6)]
    s20_glossary = new_content_slide(prs)

    _fill_slide_05_arch(s05_arch, catalog, s20_glossary)
    _fill_slide_06_comp(s06_comp)
    _fill_slide_07_sec(s07_sec, catalog, r_slides[0], s20_glossary)
    _fill_slide_09_finops(s09_finops, s20_glossary)
    _fill_slide_10_risks(s10_risks, s20_glossary)
    _fill_slide_11_roadmap(s11_roadmap)
    _fill_slide_12_closing(s12_closing, s13_index, s20_glossary)

    _fill_slide_13_index(s13_index, s12_closing, s20_glossary, r_slides)
    build_r1_security_layers(r_slides[0], s13_index, s20_glossary, catalog)
    build_r2_finops_cuds(r_slides[1], s13_index, s20_glossary)
    build_r3_migration_rollback(r_slides[2], s13_index, s20_glossary)
    build_r4_compute_alternatives(r_slides[3], s13_index, s20_glossary, catalog)
    build_r5_data_alternatives(r_slides[4], s13_index, s20_glossary, catalog)
    build_r6_portability_lockin(r_slides[5], s13_index, s20_glossary)
    _fill_slide_20_glossary(s20_glossary, s13_index)

    pm.add_native_sections(
        prs,
        [
            ("00. Inicio e Impacto", [0, 1, 2]),
            ("01. Arquitectura y Valor", [3, 4, 5, 6]),
            ("02. FinOps y Plan", [7, 8, 9, 10]),
            ("03. Decisiones y Cierre", [11]),
            ("04. Anexo Q&A y Glosario", list(range(12, 20))),
        ],
    )

    return prs


def export_potx(pptx_path: Path, potx_path: Path) -> None:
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
    for obsolete in ("plantilla-gcp-copilot.pptx", "plantilla-gcp-copilot.potx"):
        (TEMPLATES_DIR / obsolete).unlink(missing_ok=True)

    prs = build_presentation(tokens, catalog)
    pptx_path = TEMPLATES_DIR / "plantilla-gcp-2026.pptx"
    potx_path = TEMPLATES_DIR / "plantilla-gcp-2026.potx"
    prs.save(str(pptx_path))
    export_potx(pptx_path, potx_path)

    print(f"Generado {pptx_path} ({len(prs.slides)} diapositivas)")
    print(f"Generado {potx_path} (plantilla POTX nativa unificada)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
