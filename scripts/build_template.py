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
AMBER_TEXT = RGBColor(0x9A, 0x67, 0x00)


def safe_text_color(color: RGBColor, on_dark: bool = False) -> RGBColor:
    """Evita amarillo (#FBBC04) como color de texto sobre fondo claro manteniendo contraste >= 4.5:1."""
    if not on_dark and color == COLORS["yellow"]:
        return AMBER_TEXT
    return color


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
        font_size=22,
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
    c = add_card(slide, 0.6, 6.51, max_w, 0.38, fill_color=fill, border_color=border)
    t = add_textbox(
        slide,
        left=0.76,
        top=6.53,
        width=max_w - 0.30,
        height=0.34,
        text=text,
        font_size=11,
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
    minimal_cover: bool = False,
) -> None:
    text_col = COLORS["white"] if dark_mode else COLORS["gray_text"]
    if minimal_cover:
        page_sh = add_textbox(
            slide,
            left=10.6,
            top=7.00,
            width=2.13,
            height=0.28,
            text=page_label,
            font_size=10,
            bold=True,
            color=text_col,
            font_name=FONT_MONO,
            align=PP_ALIGN.RIGHT,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        pm.set_shape_name(page_sh, "Footer page")
        return

    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(6.94), Inches(12.133), Inches(0.012))
    rule.fill.solid()
    rule.fill.fore_color.rgb = COLORS["border"]
    rule.line.fill.background()
    pm.set_shape_name(rule, "!!Footer rule")

    left_txt = f"{author_org}  |  {section_ctx}" if author_org else section_ctx
    left_sh = add_textbox(slide, left=0.6, top=6.98, width=9.8, height=0.28, text=left_txt, font_size=10, color=text_col, anchor=MSO_ANCHOR.MIDDLE)
    pm.set_shape_name(left_sh, "Footer left")
    page_sh = add_textbox(
        slide,
        left=10.6,
        top=6.98,
        width=2.13,
        height=0.28,
        text=page_label,
        font_size=10,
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
    c = add_card(slide, left, top, size, size + 0.46, fill_color=COLORS["white"])
    shapes.append(c)
    icon_w = size * 0.48
    icon_x = left + (size - icon_w) / 2.0
    pic = slide.shapes.add_picture(str(png_path), Inches(icon_x), Inches(top + 0.08), width=Inches(icon_w))
    shapes.append(pic)
    t1 = add_textbox(
        slide,
        left=left + 0.04,
        top=top + icon_w + 0.10,
        width=size - 0.08,
        height=0.30,
        text=label,
        font_size=11,
        bold=True,
        color=COLORS["dark"],
        align=PP_ALIGN.CENTER,
    )
    shapes.append(t1)
    if sublabel:
        t2 = add_textbox(
            slide,
            left=left + 0.04,
            top=top + icon_w + 0.40,
            width=size - 0.08,
            height=0.40,
            text=sublabel,
            font_size=9.5,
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

    panel = add_card(slide, 8.65, 0.68, 4.08, 5.56, fill_color=COLORS["zone_region"], border_color=COLORS["border"])
    panel.line.width = Pt(1.0)
    pillars = [
        ("DESEMPEÑO", "Servicios sin servidor y menor latencia", COLORS["blue"]),
        ("SEGURIDAD", "Identidad, red privada y cifrado base", COLORS["green"]),
        ("FINOPS", "Control de consumo mensual y CUD", COLORS["yellow"]),
        ("CONTINUIDAD", "Plan por olas con reversa verificada", COLORS["link"]),
    ]
    for idx, (tag, desc, col) in enumerate(pillars):
        y = 0.88 + idx * 1.32
        add_card(slide, 8.90, y, 3.58, 1.16, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.90), Inches(y), Inches(0.10), Inches(1.16))
        strip.fill.solid()
        strip.fill.fore_color.rgb = col
        strip.line.fill.background()
        add_textbox(slide, 9.14, y + 0.12, 3.20, 0.28, tag, 10.5, True, safe_text_color(col), FONT_MONO)
        add_textbox(slide, 9.14, y + 0.44, 3.20, 0.62, desc, 13.5, False, COLORS["dark"])

    add_textbox(
        slide,
        left=0.65,
        top=1.02,
        width=7.7,
        height=0.36,
        text="ARQUITECTURA Y CASO DE NEGOCIO | GOOGLE CLOUD",
        font_size=12,
        bold=True,
        color=COLORS["blue"],
        font_name=FONT_MONO,
    )
    style_placeholder(
        slide.shapes.title,
        left=0.65,
        top=1.52,
        width=7.70,
        height=2.05,
        text="Modernización en Google Cloud con Menor Costo Operativo",
        font_size=34,
        bold=True,
        color=COLORS["dark"],
    )
    style_placeholder(
        slide.placeholders[1],
        left=0.65,
        top=3.74,
        width=7.60,
        height=1.20,
        text="Plataforma gestionada para acelerar entregas digitales, fortalecer la postura de seguridad y optimizar el gasto mensual.",
        font_size=17,
        bold=False,
        color=COLORS["gray_text"],
    )

    meta_rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(5.36), Inches(2.40), Inches(0.035))
    meta_rule.fill.solid()
    meta_rule.fill.fore_color.rgb = COLORS["blue"]
    meta_rule.line.fill.background()
    add_textbox(
        slide,
        left=0.65,
        top=5.52,
        width=7.60,
        height=0.48,
        text="Evaluación Ejecutiva y Técnica | Edición 2026",
        font_size=14,
        bold=True,
        color=COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, f"01 / {BODY_TOTAL}", minimal_cover=True)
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

    add_card(slide, 0.6, 1.22, 12.13, 0.96, fill_color=COLORS["zone_group"], border_color=COLORS["blue"], border_pt=1.5)
    add_textbox(slide, 0.84, 1.29, 4.5, 0.26, "PREGUNTA CENTRAL DE ESTA SESIÓN", 10.5, True, COLORS["blue"], FONT_MONO)
    add_textbox(
        slide,
        0.84,
        1.56,
        11.65,
        0.54,
        "¿Es viable migrar nuestras cargas críticas sin interrumpir la operación y recuperando la inversión en el primer año?",
        15,
        True,
        COLORS["dark"],
    )

    add_card(slide, 0.6, 2.34, 5.80, 4.30, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.86, 2.52, 5.28, 0.40, "Resultado validado en entorno piloto", 17, True, COLORS["blue"])
    add_paragraphs(
        slide,
        0.86,
        3.08,
        5.28,
        3.35,
        [
            "Absorbe picos de cierre de mes y campañas sin filas de espera.",
            "Automatiza parches y balanceo entre zonas sin guardias de madrugada.",
            "Asigna consumo por proyecto para frenar desvíos antes del cierre contable.",
        ],
        font_size=14.5,
        bold=False,
        color=COLORS["dark"],
        space_after_pt=14,
    )

    kpis = [
        ("-32 %", "Gasto mensual en plataforma", "Baja frente al escenario actual de capacidad fija", COLORS["green"]),
        ("2.6x", "Mayor velocidad en APIs", "Respuesta p95 por debajo del umbral objetivo de negocio", COLORS["blue"]),
        ("99.95 %", "Disponibilidad multi-zona", "Continuidad automática sin ventanas manuales", COLORS["link"]),
    ]
    anim_steps = []
    for idx, (metric, title, comp, accent) in enumerate(kpis):
        y = 2.34 + idx * 1.48
        c = add_card(slide, 6.68, y, 6.05, 1.34, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.68), Inches(y), Inches(0.12), Inches(1.34))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        t_m = add_textbox(slide, 6.94, y + 0.14, 1.95, 1.04, metric, 28, True, safe_text_color(accent), anchor=MSO_ANCHOR.MIDDLE)
        t_t = add_textbox(slide, 8.98, y + 0.16, 3.60, 0.36, title, 15, True, COLORS["dark"])
        t_c = add_textbox(slide, 8.98, y + 0.56, 3.60, 0.66, comp, 13, False, COLORS["gray_text"])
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
        ("3", "Qué la protege", "Cuatro capas de identidad, red, cifrado y auditoría.", COLORS["yellow"]),
        ("4", "Qué cuesta y riesgos", "Retorno financiero, límites del alcance inicial y mitigación.", COLORS["red"]),
        ("5", "Cómo llegamos", "Cuatro etapas con hitos verificables sin detener operación.", COLORS["link"]),
    ]

    anim_steps = []
    # Fila 1 (3 tarjetas) + Fila 2 (2 tarjetas centradas) para dar tipografia 14-17 pt sin columnas angostas
    top_w, top_gap = 3.88, 0.246
    bot_w, bot_gap = 4.60, 0.40
    bot_start_x = (SLIDE_W - (2 * bot_w + bot_gap)) / 2.0
    for idx, (num, title, sub, accent) in enumerate(blocks):
        if idx < 3:
            x = 0.6 + idx * (top_w + top_gap)
            y, w, h = 1.32, top_w, 2.38
        else:
            x = bot_start_x + (idx - 3) * (bot_w + bot_gap)
            y, w, h = 3.88, bot_w, 2.38

        card = add_card(slide, x, y, w, h, fill_color=COLORS["white"], border_color=COLORS["border"])
        badge = add_card(slide, x + 0.22, y + 0.22, 0.56, 0.56, fill_color=accent, border_color=accent)
        badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = badge.text_frame.paragraphs[0]
        bp.text = num
        bp.font.name = FONT_MAIN
        bp.font.size = Pt(18)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["dark"] if accent == COLORS["yellow"] else COLORS["white"]
        bp.alignment = PP_ALIGN.CENTER

        t1 = add_textbox(slide, x + 0.92, y + 0.28, w - 1.14, 0.46, title, 17, True, COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
        t2 = add_textbox(slide, x + 0.22, y + 0.94, w - 0.44, h - 1.10, sub, 14, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [card, badge, t1, t2], "effect": "fade", "trigger": "click"})

    add_card(slide, 0.6, 6.42, 12.13, 0.44, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(
        slide,
        0.82,
        6.44,
        11.68,
        0.40,
        "Agenda sugerida: 15 minutos para recorrer estas cinco decisiones y 10 minutos para profundizar con el anexo de respaldos.",
        11.5,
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
    """Portadilla separadora limpia en 2 columnas con indicador real de progreso de capitulos y ruta de subsecciones."""
    slide = new_content_slide(prs)
    set_slide_bg(slide, COLORS["white"])
    add_top_accent_bar(slide, height=0.05)
    ch_list = chapters or NAV_SECTIONS
    add_section_nav(slide, active_idx=chapter_idx, chapters=ch_list)
    prune_unused_placeholders(slide, {0})

    num_sh = add_textbox(slide, 0.65, 1.56, 4.5, 0.42, f"CAPÍTULO {chapter_num}", 13, True, COLORS["blue"], FONT_MONO)
    pm.set_shape_name(num_sh, "Cover number")

    title_sh = style_placeholder(
        slide.shapes.title,
        left=0.65,
        top=2.04,
        width=6.20,
        height=1.25,
        text=chapter_title,
        font_size=34,
        bold=True,
        color=COLORS["dark"],
        anchor=MSO_ANCHOR.TOP,
    )
    pm.set_shape_name(title_sh, "Cover title")

    sub_sh = add_textbox(slide, 0.65, 3.42, 6.10, 1.45, chapter_subtitle, 16.5, False, COLORS["gray_text"])
    pm.set_shape_name(sub_sh, "Cover subtitle")

    # Indicador real de progreso del capitulo (reemplaza barras decorativas desconectadas)
    total_ch = max(1, len(ch_list))
    add_textbox(
        slide, 0.65, 5.14, 6.00, 0.30,
        f"PROGRESO DE RECORRIDO | CAPÍTULO {chapter_idx + 1} DE {total_ch}",
        11, True, COLORS["gray_text"], FONT_MONO,
    )
    seg_gap = 0.10
    seg_w = (6.00 - seg_gap * (total_ch - 1)) / total_ch
    for c_i in range(total_ch):
        sx = 0.65 + c_i * (seg_w + seg_gap)
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(5.52), Inches(seg_w), Inches(0.14))
        seg.fill.solid()
        if c_i < chapter_idx:
            seg.fill.fore_color.rgb = COLORS["green"]
        elif c_i == chapter_idx:
            seg.fill.fore_color.rgb = COLORS["blue"]
        else:
            seg.fill.fore_color.rgb = COLORS["border"]
        seg.line.fill.background()

    sub_panel = add_card(slide, 7.20, 1.50, 5.53, 4.85, fill_color=COLORS["zone_region"], border_color=COLORS["border"])
    sub_hdr = add_textbox(slide, 7.48, 1.72, 4.95, 0.34, "RUTA DE ESTE CAPÍTULO", 11, True, COLORS["blue"], FONT_MONO)
    reveal_shapes = [sub_panel, sub_hdr]
    for idx, (s_title, s_desc) in enumerate(subsections):
        y = 2.22 + idx * 1.32
        sc = add_card(slide, 7.48, y, 4.97, 1.14, fill_color=COLORS["white"], border_color=COLORS["border"])
        sbar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.48), Inches(y), Inches(0.08), Inches(1.14))
        sbar.fill.solid()
        sbar.fill.fore_color.rgb = COLORS["blue"]
        sbar.line.fill.background()
        st = add_textbox(slide, 7.72, y + 0.12, 4.55, 0.34, f"{idx + 1}. {s_title}", 15, True, COLORS["dark"])
        sd = add_textbox(slide, 7.72, y + 0.50, 4.55, 0.54, s_desc, 13.5, False, COLORS["gray_text"])
        reveal_shapes.extend([sc, sbar, st, sd])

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
        "y aparece automáticamente la ruta de subsecciones que componen este capítulo.",
    )


def _fill_slide_05_arch(slide, catalog: dict, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Una plataforma gestionada reduce 70 % la carga operativa de infraestructura", active_nav=1)
    add_card(slide, 0.6, 1.22, 8.20, 5.14, fill_color=COLORS["zone_project"], border_color=COLORS["border"])
    add_textbox(slide, 0.82, 1.30, 7.76, 0.28, "Proyecto Google Cloud | Flujo de entrada, ejecución y datos en zonas aisladas", 11, True, COLORS["gray_text"], FONT_MONO)

    z1_c = add_card(slide, 0.78, 1.66, 2.26, 4.54, fill_color=COLORS["zone_vpc"], border_color=COLORS["border"])
    z1_t = add_textbox(slide, 0.86, 1.74, 2.10, 0.30, "1. Borde y Acceso", 12, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z1_i1 = add_icon_tile(slide, icon_png(catalog, "category", "networking"), 1.18, 2.12, 1.46, "Cloud Armor", "Escudo web y balanceo")
    z1_i2 = add_icon_tile(slide, icon_png(catalog, "category", "security-identity"), 1.18, 4.14, 1.46, "Cloud IAM", "Control de accesos")

    arr1 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.10), Inches(3.75), Inches(0.32), Inches(0.24))
    arr1.fill.solid()
    arr1.fill.fore_color.rgb = COLORS["blue"]
    arr1.line.fill.background()

    z2_c = add_card(slide, 3.48, 1.66, 2.30, 4.54, fill_color=COLORS["zone_group"], border_color=COLORS["border"])
    z2_t = add_textbox(slide, 3.56, 1.74, 2.14, 0.30, "2. Ejecución Elástica", 12, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z2_i1 = add_icon_tile(slide, icon_png(catalog, "core", "cloud-run"), 3.90, 2.12, 1.46, "Cloud Run", "APIs sin servidor")
    z2_i2 = add_icon_tile(slide, icon_png(catalog, "core", "gke"), 3.90, 4.14, 1.46, "GKE", "Contenedores escalables")

    arr2 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5.84), Inches(3.75), Inches(0.32), Inches(0.24))
    arr2.fill.solid()
    arr2.fill.fore_color.rgb = COLORS["blue"]
    arr2.line.fill.background()

    z3_c = add_card(slide, 6.22, 1.66, 2.36, 4.54, fill_color=COLORS["zone_pod"], border_color=COLORS["border"])
    z3_t = add_textbox(slide, 6.30, 1.74, 2.20, 0.30, "3. Datos e IA", 12, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    z3_i1 = add_icon_tile(slide, icon_png(catalog, "core", "bigquery"), 6.67, 2.12, 1.46, "BigQuery", "Bodega analítica")
    z3_i2 = add_icon_tile(slide, icon_png(catalog, "core", "vertex-ai"), 6.67, 4.14, 1.46, "Vertex AI", "Modelos de IA")

    add_card(slide, 9.00, 1.22, 3.73, 5.14, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 9.24, 1.38, 3.25, 0.38, "Cómo fluye cada solicitud", 16, True, COLORS["dark"])
    flow_points = [
        ("1. Entrada filtrada", "El tráfico externo pasa primero por defensa web y validación IAM."),
        ("2. Escala bajo demanda", "APIs y microservicios ajustan capacidad sin servidores ociosos."),
        ("3. Analítica lista", "Los eventos alimentan reportes y modelos sin procesos manuales."),
    ]
    flow_groups = []
    for idx, (head, body) in enumerate(flow_points):
        y = 1.90 + idx * 1.44
        fc = add_card(slide, 9.22, y, 3.29, 1.28, fill_color=COLORS["surface"], border_color=COLORS["border"])
        fh = add_textbox(slide, 9.38, y + 0.10, 2.97, 0.32, head, 14, True, COLORS["blue"])
        fb = add_textbox(slide, 9.38, y + 0.44, 2.97, 0.74, body, 12.5, False, COLORS["gray_text"])
        flow_groups.append([fc, fh, fb])

    micro = add_micro_bar(slide, "¿Por qué esta combinación?: Cloud Run evita administrar servidores en APIs y GKE aporta portabilidad.", kind="why", max_w=10.55)
    add_pill_button(slide, left=11.30, top=6.51, width=1.43, height=0.38, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10.5, font_name=FONT_MONO, target_slide=glossary_slide)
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
    add_card(slide, 0.6, 1.28, 5.9, 0.54, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.36, 5.4, 0.38, "Situación actual: Capacidad fija", 15, True, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    add_card(slide, 6.83, 1.28, 5.9, 0.54, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    add_textbox(slide, 7.08, 1.36, 5.4, 0.38, "Propuesta Google Cloud: Elástica y gestionada", 15, True, COLORS["blue"], anchor=MSO_ANCHOR.MIDDLE)
    rows = [
        ("Escalabilidad", "Capacidad fija dimensionada para el pico anual.", "Ajuste automático según demanda real por segundo.", "4x más ágil"),
        ("Operación diaria", "Parches, respaldos y balanceadores manuales.", "Plataforma gestionada libera horas de mantenimiento.", "-6 h / semana"),
        ("Seguridad", "Controles aislados y rotación manual de llaves.", "Políticas centralizadas, cifrado y auditoría.", "Auditoría activa"),
        ("Control del gasto", "Gasto constante incluso en horarios sin tráfico.", "Compromisos CUD en base fija y alertas tempranas.", "-32 % mensual"),
    ]
    anim_steps = []
    for idx, (aspect, current_txt, gcp_txt, verdict) in enumerate(rows):
        y = 1.98 + idx * 1.22
        add_card(slide, 0.6, y, 5.9, 1.08, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 0.85, y + 0.10, 5.4, 0.30, aspect, 13.5, True, COLORS["dark"])
        add_textbox(slide, 0.85, y + 0.44, 5.4, 0.54, current_txt, 13.5, False, COLORS["gray_text"])

        rc = add_card(slide, 6.83, y, 5.9, 1.08, fill_color=COLORS["white"], border_color=COLORS["blue"])
        rt = add_textbox(slide, 7.08, y + 0.10, 3.25, 0.30, f"{aspect} en Google Cloud", 13.5, True, COLORS["green"])
        badge = add_card(slide, 10.42, y + 0.10, 2.12, 0.32, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
        badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = badge.text_frame.paragraphs[0]
        bp.text = verdict
        bp.font.name = FONT_MONO
        bp.font.size = Pt(9.5)
        bp.font.bold = True
        bp.font.color.rgb = COLORS["green"]
        bp.alignment = PP_ALIGN.CENTER
        rg = add_textbox(slide, 7.08, y + 0.44, 5.45, 0.54, gcp_txt, 13.5, False, COLORS["dark"])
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
        ("1. Identidad y Acceso", icon_png(catalog, "category", "security-identity"), COLORS["blue"], "Cada persona y servicio opera con permiso mínimo y sin llaves fijas."),
        ("2. Red y Perímetro", icon_png(catalog, "category", "networking"), COLORS["green"], "Las cargas corren en redes privadas aisladas con defensa web activa."),
        ("3. Cifrado y Secretos", icon_png(catalog, "core", "security-command-center"), COLORS["yellow"], "Datos cifrados de extremo a extremo con llaves bajo control cliente."),
        ("4. Observabilidad y Auditoría", icon_png(catalog, "category", "observability"), COLORS["red"], "Trazabilidad inmutable de cada acción y alertas centralizadas."),
    ]
    coords = [(0.6, 1.30), (6.83, 1.30), (0.6, 3.88), (6.83, 3.88)]
    anim_steps = []
    for (title, icon_path, accent, desc), (x, y) in zip(blocks, coords):
        c = add_card(slide, x, y, 5.9, 2.38, fill_color=COLORS["white"], border_color=COLORS["border"])
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
        pic = slide.shapes.add_picture(str(icon_path), Inches(x + 0.28), Inches(y + 0.28), width=Inches(0.62))
        t1 = add_textbox(slide, x + 1.08, y + 0.36, 4.55, 0.44, title, 17, True, COLORS["dark"])
        t2 = add_textbox(slide, x + 0.30, y + 1.08, 5.30, 1.12, desc, 14.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, bar, pic, t1, t2], "effect": "fade", "trigger": "click"})

    add_card(slide, 0.6, 6.51, 8.95, 0.38, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.78, 6.53, 8.60, 0.34, "Controles diseñados por capas desde el inicio. La matriz técnica completa se detalla en R1.", 11, False, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    add_pill_button(slide, left=9.68, top=6.51, width=1.48, height=0.38, label="Ver R1 ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=10.5, font_name=FONT_MONO, target_slide=r1_slide)
    add_pill_button(slide, left=11.30, top=6.51, width=1.43, height=0.38, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10.5, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 1 | Arquitectura y Valor", SUBSECTIONS_CH1, active_idx=2, page_label=f"07 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "CONTROLES TÉCNICOS (PARA PREGUNTAS DE SEGURIDAD): Cloud IAM, WIF, IAP, Cloud Armor, VPC Service Controls, PSC, CMEK en Cloud KMS, Secret Manager, SCC y Audit Logs. Ver respaldo R1. Nota: no cites normativas de cumplimiento salvo que el usuario confirme exactamente cuáles aplican a su industria.")


def _fill_slide_09_finops(slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Un ahorro neto de USD 4,350/mes recupera la inversión en menos de 9 meses", active_nav=2)
    add_card(slide, 0.6, 1.22, 7.20, 5.14, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["Servidores\ny Apps", "Bases\nde datos", "Storage", "Red y\nSeguridad"]
    chart_data.add_series("Actual (USD/mes)", (6200, 4100, 1900, 1400))
    chart_data.add_series("Google Cloud (USD/mes)", (4100, 2850, 1250, 1050))
    chart_frame = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.82), Inches(1.36), Inches(6.75), Inches(4.82), chart_data)
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = FONT_MAIN
    chart.legend.font.size = Pt(11.5)
    chart.has_title = True
    chart.chart_title.text_frame.text = "Gasto mensual por dominio (USD)"
    chart.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(14)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.category_axis.tick_labels.font.name = FONT_MAIN
    chart.category_axis.tick_labels.font.size = Pt(11.5)
    chart.value_axis.tick_labels.font.name = FONT_MAIN
    chart.value_axis.tick_labels.font.size = Pt(11)
    for idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = [COLORS["blue"], COLORS["green"]][idx]

    s_c1 = add_card(slide, 8.08, 1.22, 4.65, 2.48, fill_color=COLORS["surface"], border_color=COLORS["border"])
    s_t1 = add_textbox(slide, 8.32, 1.34, 4.2, 0.36, "Resumen financiero mensual", 16, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 2, Inches(8.30), Inches(1.78), Inches(4.20), Inches(1.72))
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
            p.font.size = Pt(12.5)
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

    s_c2 = add_card(slide, 8.08, 3.86, 4.65, 2.50, fill_color=COLORS["white"], border_color=COLORS["border"])
    s_t2 = add_textbox(slide, 8.32, 4.00, 4.2, 0.36, "Palancas de control presupuestario", 16, True, COLORS["green"])
    s_p2 = add_paragraphs(
        slide,
        8.32,
        4.44,
        4.2,
        1.78,
        [
            "Compromisos CUD de 1 año en cargas estables.",
            "Ciclo automático hacia capas frías en Storage.",
            "Alertas presupuestarias al 50 %, 80 % y 100 %.",
        ],
        font_size=13.5,
        bold=False,
        color=COLORS["gray_text"],
        space_after_pt=8,
    )
    add_micro_bar(slide, "¿Por qué CUDs + auto-escalado?: aseguran tarifa reducida en la base fija y gasto cero fuera de horario.", kind="why", max_w=10.55)
    add_pill_button(slide, left=11.30, top=6.51, width=1.43, height=0.38, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10.5, font_name=FONT_MONO, target_slide=glossary_slide)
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
    add_textbox(slide, 0.6, 1.22, 5.5, 0.36, "Alcance por etapas", 16, True, COLORS["dark"])
    stages = [
        ("HOY | Etapa inicial", "Portales web, APIs sin estado y analítica prioritaria. El ERP legado central permanece intacto.", COLORS["zone_pod"], COLORS["green"]),
        ("ESCALAMIENTO | Olas siguientes", "Bases transaccionales críticas tras validar latencia p95, replicación y ensayos.", COLORS["zone_group"], COLORS["blue"]),
        ("EVOLUCIÓN | Mediano plazo", "Automatización multi-región y asistentes de IA generativa sobre datos gobernados.", COLORS["surface"], COLORS["link"]),
    ]
    for idx, (head, desc, fill, accent) in enumerate(stages):
        y = 1.64 + idx * 1.62
        add_card(slide, 0.6, y, 5.45, 1.46, fill_color=fill, border_color=accent)
        add_textbox(slide, 0.84, y + 0.14, 4.98, 0.30, head, 11.5, True, safe_text_color(accent), FONT_MONO)
        add_textbox(slide, 0.84, y + 0.48, 4.98, 0.88, desc, 13.5, False, COLORS["dark"])

    add_textbox(slide, 6.32, 1.22, 6.4, 0.36, "Riesgos reales y mitigación desde el día uno", 16, True, COLORS["dark"])
    risks = [
        ("1. Conectividad y latencia híbrida", "Pruebas sintéticas p95 y enlace privado antes de mover tráfico productivo.", COLORS["blue"]),
        ("2. Disciplina FinOps y desvíos de uso", "Topes máximos de auto-escalado, etiquetas obligatorias y alertas tempranas.", COLORS["green"]),
        ("3. Curva de adopción del equipo", "Acompañamiento práctico en las primeras olas y guías operativas claras.", COLORS["yellow"]),
        ("4. Convivencia con sistemas legado", "Integración desacoplada vía APIs y colas sin exigir reescritura inmediata.", COLORS["red"]),
    ]
    anim_steps = []
    for idx, (rtitle, rmit, accent) in enumerate(risks):
        y = 1.64 + idx * 1.20
        rc = add_card(slide, 6.32, y, 6.41, 1.06, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.32), Inches(y), Inches(0.11), Inches(1.06))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        rt = add_textbox(slide, 6.56, y + 0.10, 6.00, 0.32, rtitle, 14, True, COLORS["dark"])
        rm = add_textbox(slide, 6.56, y + 0.46, 6.00, 0.52, rmit, 13, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [rc, strip, rt, rm], "effect": "fade", "trigger": "click"})

    add_pill_button(slide, left=11.30, top=6.51, width=1.43, height=0.38, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10.5, font_name=FONT_MONO, target_slide=glossary_slide)
    add_subsection_nav_footer(slide, "Cap. 2 | FinOps y Plan", SUBSECTIONS_CH2, active_idx=1, page_label=f"10 / {BODY_TOTAL}")
    pm.set_transition_morph(slide, speed="slow")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "ALCANCE Y RIESGOS (Morph subsección Caso financiero -> Alcance y riesgos): Enmarca los límites iniciales como rigor profesional y anticipa cuatro objeciones reales de comité revelando cada mitigación al clic.")


def _fill_slide_11_roadmap(slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Cuatro fases en 14 semanas migran cargas críticas sin corte operativo", active_nav=2)
    phases = [
        ("FASE 1 | Semanas 1-3", "Descubrimiento", COLORS["blue"], "Inventario de aplicaciones, estructura de cuentas y línea base de costos actuales.", "Inventario y línea base FinOps cerrados."),
        ("FASE 2 | Semanas 4-7", "Piloto", COLORS["green"], "Despliegue no productivo en Cloud Run/GKE con tráfico controlado y pruebas.", "Latencia p95 < 120 ms e IAM validados."),
        ("FASE 3 | Semanas 8-14", "Migración", COLORS["yellow"], "Corte progresivo por oleadas con replicación continua y ensayos de reversa.", "Rollback probado y corte sin interrupción."),
        ("FASE 4 | Continuo", "Operación", COLORS["link"], "Monitoreo 24/7 por objetivos de servicio, ajuste de CUDs y casos de IA.", "Gobierno FinOps mensual y SLO activos."),
    ]
    anim_steps = []
    for idx, (tag, title, accent, desc, deliverable) in enumerate(phases):
        x = 0.6 + idx * 3.12
        c = add_card(slide, x, 1.34, 2.82, 5.20, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.34), Inches(2.82), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        t_tag = add_textbox(slide, x + 0.14, 1.42, 2.54, 0.30, tag, 10.5, True, COLORS["white"] if accent != COLORS["yellow"] else COLORS["dark"], FONT_MONO)
        t_tit = add_textbox(slide, x + 0.18, 1.98, 2.46, 0.44, title, 18, True, COLORS["dark"])
        t_desc = add_textbox(slide, x + 0.18, 2.54, 2.46, 2.15, desc, 14, False, COLORS["gray_text"])
        ec = add_card(slide, x + 0.16, 4.92, 2.50, 1.42, fill_color=COLORS["surface"], border_color=COLORS["border"])
        el = add_textbox(slide, x + 0.26, 5.02, 2.30, 0.28, "Entregable verificable", 10.5, True, COLORS["blue"], FONT_MONO)
        ed = add_textbox(slide, x + 0.26, 5.36, 2.30, 0.88, deliverable, 12.5, True, COLORS["dark"])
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
    c_card = add_card(slide, 0.6, 1.24, 12.13, 1.12, fill_color=COLORS["zone_pod"], border_color=COLORS["green"], border_pt=1.5)
    add_textbox(slide, 0.86, 1.32, 4.2, 0.26, "CONCLUSIÓN EJECUTIVA", 10.5, True, COLORS["green"], FONT_MONO)
    add_textbox(slide, 0.86, 1.60, 11.60, 0.66, "Es viable migrar sin cortes operativos: la plataforma gestionada reduce 32 % el gasto mensual (USD 4,350/mes) y mejora 2.6x la latencia en 14 semanas.", 14.5, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 3, Inches(0.6), Inches(2.54), Inches(12.13), Inches(2.90))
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
            p.font.size = Pt(14 if r_idx > 0 else 13)
            p.font.bold = r_idx == 0 or c_idx == 0
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["blue"]
                p.font.color.rgb = COLORS["white"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["surface"] if r_idx % 2 == 0 else COLORS["white"]
                p.font.color.rgb = COLORS["dark"]
    add_card(slide, 0.6, 5.64, 8.30, 0.88, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.84, 5.72, 7.82, 0.72, "Créditos de referencia: Iconos Google Cloud 2026 (cloud.google.com/icons), Material Symbols (Apache 2.0) y tipografía Roboto.", 11.5, False, COLORS["gray_text"], anchor=MSO_ANCHOR.MIDDLE)
    btn_qa = add_pill_button(slide, left=9.12, top=5.78, width=2.05, height=0.58, label="Respaldo ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=12.5, target_slide=qa_index_slide)
    btn_gl = add_pill_button(slide, left=11.30, top=5.78, width=1.43, height=0.58, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=11.5, font_name=FONT_MONO, target_slide=glossary_slide)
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
    add_pill_button(slide, left=8.45, top=0.10, width=2.68, height=0.30, label=back_label, fill_color=COLORS["surface"], text_color=COLORS["blue"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO, target_slide=back_target)
    add_pill_button(slide, left=11.28, top=0.10, width=1.45, height=0.30, label="Glosario", fill_color=COLORS["surface"], text_color=COLORS["dark"], border_color=COLORS["border"], font_size=10, font_name=FONT_MONO, target_slide=glossary_slide)


def _fill_slide_13_index(slide, closing_slide, glossary_slide, r_slides: list) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Láminas de respaldo para responder preguntas de comité en detalle", nav_label="ANEXO Q&A | LÁMINAS DE RESPALDO")
    add_annex_header_buttons(slide, closing_slide, glossary_slide, back_label="◂ Volver al cierre")
    cols = [
        ("SEGURIDAD", COLORS["red"], [("R1: Defensa por capas", "Identidad federada (WIF/IAP), perímetro privado VPC y Cloud Armor, llaves CMEK y auditoría continua SCC.", r_slides[0])]),
        ("FINOPS", COLORS["green"], [("R2: Desglose y CUDs", "Aporte mensual por palanca de ahorro y comparativa entre uso bajo demanda, CUD 1 año y CUD 3 años.", r_slides[1])]),
        ("MIGRACIÓN", COLORS["yellow"], [("R3: Sin corte y Rollback", "Estrategia Blue/Green por oleadas, holgura 3x ante picos y protocolo de reversa en menos de 15 min.", r_slides[2])]),
        ("ALTERNATIVAS", COLORS["blue"], [("R4: Servidores (1 vs. 2)", "Cloud Run y GKE frente a VMs.", r_slides[3]), ("R5: Datos e Ingesta", "BigQuery vs. bodega en VMs.", r_slides[4]), ("R6: Portabilidad", "Estándares OCI y PostgreSQL.", r_slides[5])]),
    ]
    col_w = 2.90
    gap = 0.175
    for idx, (cat_name, accent, items) in enumerate(cols):
        x = 0.6 + idx * (col_w + gap)
        add_card(slide, x, 1.36, col_w, 5.26, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.36), Inches(col_w), Inches(0.44))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        add_textbox(slide, x + 0.12, 1.42, col_w - 0.24, 0.32, cat_name, 11.5, True, COLORS["dark"] if accent == COLORS["yellow"] else COLORS["white"], FONT_MONO, PP_ALIGN.CENTER)
        card_h = 1.44 if len(items) == 3 else 2.66
        start_y = 1.96 if len(items) == 3 else 2.52
        for j, (btn_title, desc, target) in enumerate(items):
            y = start_y + j * (card_h + 0.14)
            add_card(slide, x + 0.16, y, col_w - 0.32, card_h, fill_color=COLORS["surface"], border_color=COLORS["border"])
            add_textbox(slide, x + 0.26, y + 0.14, col_w - 0.52, 0.58 if len(items) == 3 else 1.56, desc, 11.5 if len(items) == 3 else 13.5, False, COLORS["gray_text"])
            add_pill_button(slide, left=x + 0.26, top=y + card_h - 0.52, width=col_w - 0.52, height=0.40, label=f"{btn_title} ▸", fill_color=COLORS["blue"], text_color=COLORS["white"], font_size=10.5, target_slide=target)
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
        ("Identidad", COLORS["blue"], icon_png(catalog, "category", "security-identity"), ["Cloud IAM por Organización y Proyecto.", "Workload Identity Federation sin llaves fijas.", "Identity-Aware Proxy para accesos internos."]),
        ("Red y Borde", COLORS["green"], icon_png(catalog, "category", "networking"), ["Subredes VPC sin IP pública en backends.", "Cloud Armor (WAF y mitigación DDoS).", "Private Service Connect y VPC Service Controls."]),
        ("Datos y Llaves", COLORS["yellow"], icon_png(catalog, "core", "security-command-center"), ["Cifrado en reposo y tránsito obligatorio.", "Llaves administradas por cliente en Cloud KMS.", "Secret Manager con rotación automática."]),
        ("Detección y Auditoría", COLORS["red"], icon_png(catalog, "category", "observability"), ["Security Command Center para postura continua.", "Cloud Audit Logs inmutables por recurso.", "Alertas en Cloud Monitoring ante desvíos."]),
    ]
    coords = [(0.6, 1.30), (6.83, 1.30), (0.6, 4.00), (6.83, 4.00)]
    anim_steps = []
    for (title, accent, icon_p, body_items), (x, y) in zip(layers, coords):
        c = add_card(slide, x, y, 5.9, 2.52, fill_color=COLORS["white"], border_color=COLORS["border"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(y + 0.24), width=Inches(0.56))
        t = add_textbox(slide, x + 0.94, y + 0.28, 4.70, 0.40, title, 17, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.26, y + 0.94, 5.38, 1.48, body_items, font_size=13.5, bold=False, color=COLORS["gray_text"], space_after_pt=6)
        anim_steps.append({"shapes": [c, strip, pic, t, p], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R1", section_ctx="Anexo Técnico | Seguridad")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R1: Responde preguntas de CISO sobre federación de identidad (OIDC/SAML), aislamiento de red y custodia de llaves CMEK.")


def build_r2_finops_cuds(slide, index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R2: Compromisos CUD y apagado automático explican el 80 % del ahorro", nav_label="RESPALDO R2 | FINOPS Y CUD")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.30, 6.45, 5.26, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["CUD base fija", "Escala a cero", "Storage Autoclass", "Right-sizing BD"]
    chart_data.add_series("Ahorro mensual (USD)", (1950, 1100, 650, 650))
    cf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.82), Inches(1.48), Inches(6.00), Inches(4.88), chart_data)
    ch = cf.chart
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = "Aporte mensual al ahorro total (USD 4,350/mes)"
    ch.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(13.5)
    ch.chart_title.text_frame.paragraphs[0].font.bold = True
    ch.category_axis.tick_labels.font.name = FONT_MAIN
    ch.category_axis.tick_labels.font.size = Pt(11)
    ch.value_axis.tick_labels.font.name = FONT_MAIN
    ch.value_axis.tick_labels.font.size = Pt(11)
    ch.series[0].format.fill.solid()
    ch.series[0].format.fill.fore_color.rgb = COLORS["green"]

    c1 = add_card(slide, 7.30, 1.30, 5.43, 2.76, fill_color=COLORS["surface"], border_color=COLORS["border"])
    t1 = add_textbox(slide, 7.54, 1.44, 4.95, 0.36, "Cómo funcionan los compromisos (CUD)", 16, True, COLORS["dark"])
    tbl_shape = slide.shapes.add_table(4, 3, Inches(7.52), Inches(1.88), Inches(4.98), Inches(1.94))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.66)
    tbl.columns[1].width = Inches(1.66)
    tbl.columns[2].width = Inches(1.66)
    rows = [("Modalidad", "Descuento ref.", "Flexibilidad"), ("Bajo demanda", "0 % base", "Total por segundo"), ("CUD 1 año (elegido)", "Estabilidad base", "Equilibrio riesgo/ahorro"), ("CUD 3 años", "Máximo ahorro", "Solo carga fija")]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(11.5)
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
    t2 = add_textbox(slide, 7.54, 4.38, 4.95, 0.36, "Regla de protección contra sobrecompromiso", 15, True, COLORS["blue"])
    p2 = add_paragraphs(
        slide,
        7.54,
        4.82,
        4.95,
        1.60,
        [
            "Cubrimos solo el 60 % del piso estable medido en Fase 1.",
            "El 40 % restante escala con topes máximos de cuota.",
            "Etiquetado obligatorio en el 100 % de recursos.",
        ],
        font_size=13,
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
    add_card(slide, 0.6, 1.26, 12.13, 1.14, fill_color=COLORS["zone_pod"], border_color=COLORS["green"])
    add_textbox(slide, 0.85, 1.36, 8.2, 0.36, "Pregunta: ¿Qué ocurre si cae una zona, sube 3x la demanda o falla un corte?", 14.5, True, COLORS["dark"])
    add_textbox(slide, 0.85, 1.76, 8.2, 0.52, "Criterio: Continuidad automática por diseño y retorno inmediato al entorno previo antes que corte total.", 13, False, COLORS["gray_text"])
    vbadge = add_card(slide, 9.40, 1.50, 3.05, 0.62, fill_color=COLORS["green"], border_color=COLORS["green"])
    vbadge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    vp = vbadge.text_frame.paragraphs[0]
    vp.text = "MARGEN VERIFICADO: HOLGURA 3x"
    vp.font.name = FONT_MONO
    vp.font.size = Pt(11)
    vp.font.bold = True
    vp.font.color.rgb = COLORS["white"]
    vp.alignment = PP_ALIGN.CENTER
    add_card(slide, 0.6, 2.58, 12.13, 1.40, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 2.68, 7.0, 0.32, "Indicador de margen operativo ante picos y fallos", 15, True, COLORS["dark"])
    cur_x = 0.85
    for lbl, col, w in (("RIESGO (<1x)", COLORS["red"], 2.8), ("MÍNIMO (1x)", COLORS["yellow"], 3.0), ("OBJETIVO CON HOLGURA (3x + MULTI-ZONA)", COLORS["green"], 5.83)):
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cur_x), Inches(3.12), Inches(w), Inches(0.50))
        seg.fill.solid()
        seg.fill.fore_color.rgb = col
        seg.line.fill.background()
        seg.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = seg.text_frame.paragraphs[0]
        p.text = lbl
        p.font.name = FONT_MONO
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLORS["dark"] if col == COLORS["yellow"] else COLORS["white"]
        p.alignment = PP_ALIGN.CENTER
        cur_x += w
    cards = [
        ("ACTUAL (ELEGIDO)", COLORS["green"], COLORS["zone_pod"], "Blue/Green + Multi-zona", "Redirección gradual de tráfico en balanceador. Reversa completa en < 15 min si falla una métrica SLO."),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], "Corte Big-Bang nocturno", "Mayor riesgo de indisponibilidad prolongada si aparecen incompatibilidades en producción."),
        ("MEJORA FUTURA", COLORS["blue"], COLORS["zone_group"], "Activo-Activo Multi-Región", "Activable después si el negocio exige RPO < 5 s ante caída regional completa."),
    ]
    anim_steps = []
    for idx, (st, accent, fill, title, desc) in enumerate(cards):
        x = 0.6 + idx * 4.12
        c = add_card(slide, x, 4.16, 3.88, 2.44, fill_color=COLORS["white"], border_color=COLORS["border"])
        b = add_card(slide, x + 0.20, 4.34, 2.30, 0.32, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = st
        bp.font.name = FONT_MONO
        bp.font.size = Pt(10)
        bp.font.bold = True
        bp.font.color.rgb = safe_text_color(accent)
        bp.alignment = PP_ALIGN.CENTER
        t = add_textbox(slide, x + 0.20, 4.80, 3.48, 0.42, title, 15, True, COLORS["dark"])
        d = add_textbox(slide, x + 0.20, 5.28, 3.48, 1.15, desc, 13.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, b, t, d], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R3", section_ctx="Anexo Técnico | Migración y Rollback")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R3: Explicar estrategia de doble escritura temporal o CDC durante la ventana de transición antes de apagar el origen.")


def build_r4_compute_alternatives(slide, index_slide, glossary_slide, catalog: dict) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R4: Cloud Run y GKE superan a máquinas virtuales dedicadas en agilidad operativa", nav_label="RESPALDO R4 | SERVIDORES Y APPS")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.26, 12.13, 0.64, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.36, 11.65, 0.44, "Criterio decisivo: menor esfuerzo de administración de sistema operativo manteniendo portabilidad estándar de contenedores.", 14, True, COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
    options = [
        ("ELEGIDO | APIs y Eventos", COLORS["green"], COLORS["zone_pod"], icon_png(catalog, "core", "cloud-run"), "Cloud Run", ["Escala a cero sin tráfico.", "Despliegue directo desde contenedor OCI.", "Sin clústeres ni nodos por parchar."]),
        ("ELEGIDO | Cargas Núcleo", COLORS["blue"], COLORS["zone_group"], icon_png(catalog, "core", "gke"), "GKE Autopilot", ["Kubernetes administrado por Google.", "Afinidad avanzada de red y volúmenes.", "Portabilidad multi-nube real."]),
        ("DESCARTADO | Uso Base", COLORS["red"], COLORS["zone_fw"], icon_png(catalog, "core", "compute-engine"), "Compute Engine (VMs)", ["Exige parcheo de SO y manejo de discos.", "Sobrecarga fija en horarios valle.", "Solo para software legado incompatible."]),
    ]
    anim_steps = []
    for idx, (badge_txt, accent, fill, icon_p, title, bullets) in enumerate(options):
        x = 0.6 + idx * 4.12
        c = add_card(slide, x, 2.08, 3.88, 4.48, fill_color=COLORS["white"], border_color=accent if idx < 2 else COLORS["border"])
        b = add_card(slide, x + 0.22, 2.28, 2.55, 0.32, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = badge_txt
        bp.font.name = FONT_MONO
        bp.font.size = Pt(10)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(2.78), width=Inches(0.68))
        t = add_textbox(slide, x + 1.06, 2.90, 2.60, 0.44, title, 17, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.24, 3.66, 3.40, 2.66, bullets, font_size=14, bold=False, color=COLORS["gray_text"], space_after_pt=8)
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
        ("ELEGIDO", COLORS["green"], COLORS["zone_pod"], icon_png(catalog, "core", "bigquery"), "BigQuery + Cloud Storage", ["Separa procesamiento y almacenamiento sin nodos fijos.", "Particionamiento y clustering controlan costo por consulta.", "Integración directa con analítica e IA en Vertex AI."]),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], icon_png(catalog, "category", "databases"), "Bodega autoadministrada en VMs", ["Costo fijo 24/7 por discos y servidores al pico.", "Exige afinación manual de índices, vacuum y respaldos.", "Mayor latencia en consultas concurrentes imprevistas."]),
    ]
    anim_steps = []
    for idx, (badge_txt, accent, fill, icon_p, title, body_items) in enumerate(cards):
        x = 0.6 + idx * 6.23
        c = add_card(slide, x, 1.36, 5.90, 3.72, fill_color=COLORS["white"], border_color=accent if idx == 0 else COLORS["border"])
        b = add_card(slide, x + 0.24, 1.56, 1.65, 0.32, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = badge_txt
        bp.font.name = FONT_MONO
        bp.font.size = Pt(10)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        pic = slide.shapes.add_picture(str(icon_p), Inches(x + 0.24), Inches(2.06), width=Inches(0.68))
        t = add_textbox(slide, x + 1.08, 2.18, 4.55, 0.44, title, 17, True, COLORS["dark"])
        p = add_paragraphs(slide, x + 0.24, 2.94, 5.42, 1.98, body_items, font_size=14, bold=False, color=COLORS["gray_text"], space_after_pt=8)
        anim_steps.append({"shapes": [c, b, pic, t, p], "effect": "fade", "trigger": "click"})
    mc = add_card(slide, 0.6, 5.30, 12.13, 1.28, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    mpic = slide.shapes.add_picture(str(icon_png(catalog, "category", "migration")), Inches(0.84), Inches(5.58), width=Inches(0.64))
    mt1 = add_textbox(slide, 1.66, 5.40, 10.80, 0.36, "Estrategia para carga inicial masiva de datos históricos", 15, True, COLORS["blue"])
    mt2 = add_textbox(slide, 1.66, 5.80, 10.80, 0.64, "Storage Transfer Service automatiza transferencias por red. Si el volumen supera el enlace corporativo, Transfer Appliance permite envío físico cifrado.", 13.5, False, COLORS["dark"])
    anim_steps.append({"shapes": [mc, mpic, mt1, mt2], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R5", section_ctx="Anexo Técnico | Alternativas de Datos")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R5: Cubre arquitectura analítica e ingesta inicial de grandes volúmenes históricos.")


def build_r6_portability_lockin(slide, index_slide, glossary_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "R6: Estándares OCI y PostgreSQL acotan la dependencia de un único proveedor", nav_label="RESPALDO R6 | PORTABILIDAD Y LOCK-IN")
    add_annex_header_buttons(slide, index_slide, glossary_slide)
    add_card(slide, 0.6, 1.26, 12.13, 0.66, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.36, 11.65, 0.46, "Criterio decisivo: conservar portabilidad de aplicaciones, datos relacionales e infraestructura como código sin perder servicios gestionados.", 14, True, COLORS["dark"], anchor=MSO_ANCHOR.MIDDLE)
    rows = [
        ("ACTUAL (ELEGIDO)", COLORS["green"], COLORS["zone_pod"], "Contenedores OCI + PostgreSQL + Terraform", "Las aplicaciones corren en imágenes estándar en Cloud Run/GKE, los datos usan PostgreSQL abierto y la red se versiona en Terraform."),
        ("DESCARTADO", COLORS["red"], COLORS["zone_fw"], "Lógica acoplada a APIs propietarias", "Reescribir reglas de negocio dentro de bases o disparadores cerrados eleva el costo futuro de salida."),
        ("MEJORA FUTURA", COLORS["blue"], COLORS["zone_group"], "Despliegue híbrido o multi-nube selectivo", "Si una regulación sectorial exige respaldo externo en otra nube, los mismos contenedores e IaC facilitan replicación."),
    ]
    anim_steps = []
    for idx, (st, accent, fill, title, desc) in enumerate(rows):
        y = 2.10 + idx * 1.48
        c = add_card(slide, 0.6, y, 12.13, 1.32, fill_color=COLORS["white"], border_color=COLORS["border"])
        b = add_card(slide, 0.84, y + 0.22, 2.30, 0.34, fill_color=fill, border_color=accent)
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = b.text_frame.paragraphs[0]
        bp.text = st
        bp.font.name = FONT_MONO
        bp.font.size = Pt(10)
        bp.font.bold = True
        bp.font.color.rgb = accent
        bp.alignment = PP_ALIGN.CENTER
        t = add_textbox(slide, 3.34, y + 0.16, 9.15, 0.36, title, 16, True, COLORS["dark"])
        d = add_textbox(slide, 3.34, y + 0.56, 9.15, 0.66, desc, 13.5, False, COLORS["gray_text"])
        anim_steps.append({"shapes": [c, b, t, d], "effect": "fade", "trigger": "click"})
    add_footer(slide, "R6", section_ctx="Anexo Técnico | Portabilidad y Lock-in")
    pm.set_transition_fade(slide, speed="med")
    pm.set_slide_animations(slide, anim_steps)
    set_notes(slide, "RESPALDO R6: Responde objeciones de comité sobre vendor lock-in con decisiones concretas en código, contenedores y datos.")


def _fill_slide_20_glossary(slide, index_slide) -> None:
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Glosario de términos técnicos en lenguaje sencillo", nav_label="GLOSARIO DE REFERENCIA RÁPIDA")
    back_btn = add_pill_button(slide, left=8.45, top=0.10, width=2.10, height=0.30, label="◂ Volver", fill_color=COLORS["blue"], text_color=COLORS["white"], border_color=COLORS["blue"], font_size=10, font_name=FONT_MONO)
    set_last_viewed_action(back_btn)
    add_pill_button(slide, left=10.70, top=0.10, width=2.03, height=0.30, label="Índice Q&A", fill_color=COLORS["surface"], text_color=COLORS["dark"], border_color=COLORS["border"], font_size=10, font_name=FONT_MONO, target_slide=index_slide)
    cats = [
        ("Red y Seguridad", COLORS["red"], [("IAM", "Define quién accede a cada recurso y con qué rol."), ("VPC", "Red privada aislada dentro de Google Cloud."), ("Cloud Armor", "Escudo web frente a ataques externos y DDoS."), ("WIF / IAP", "Acceso sin contraseñas fijas ni VPN tradicional."), ("KMS / CMEK", "Servicio y llaves propias para cifrar datos.")]),
        ("Servidores y Apps", COLORS["blue"], [("Cloud Run", "Ejecuta APIs bajo demanda escalando a cero."), ("GKE Autopilot", "Orquesta contenedores sin administrar nodos."), ("OCI", "Formato estándar universal de contenedores."), ("Blue / Green", "Publicar versión nueva en paralelo sin cortes."), ("SLO / SLA", "Objetivo interno y compromiso formal de nivel.")]),
        ("Datos e IA", COLORS["green"], [("BigQuery", "Bodega analítica para grandes volúmenes."), ("Vertex AI", "Plataforma unificada de modelos ML y Gemini."), ("TPU", "Hardware especializado para cargas de IA."), ("p95", "Tiempo máximo que tarda el 95 % de solicitudes."), ("Transfer Appliance", "Equipo físico cifrado para envío masivo.")]),
        ("FinOps y Gobierno", COLORS["link"], [("FinOps", "Disciplina que alinea gasto cloud con negocio."), ("CUD", "Descuento por compromiso estable a 1 o 3 años."), ("TCO", "Costo total sumando infraestructura y operación."), ("Landing Zone", "Estructura base de cuentas, red y seguridad."), ("Autoclass", "Mueve archivos fríos a tarifa económica.")]),
    ]
    col_w = 2.90
    gap = 0.175
    for idx, (cat, accent, terms) in enumerate(cats):
        x = 0.6 + idx * (col_w + gap)
        add_card(slide, x, 1.30, col_w, 5.44, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.30), Inches(col_w), Inches(0.44))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()
        add_textbox(slide, x + 0.12, 1.36, col_w - 0.24, 0.32, cat, 11.5, True, COLORS["white"], FONT_MONO, PP_ALIGN.CENTER)
        for t_idx, (term, definition) in enumerate(terms):
            y = 1.86 + t_idx * 0.94
            add_textbox(slide, x + 0.14, y, col_w - 0.28, 0.28, term, 11.5, True, safe_text_color(accent), FONT_MONO)
            add_textbox(slide, x + 0.14, y + 0.28, col_w - 0.28, 0.60, definition, 11, False, COLORS["gray_text"])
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
