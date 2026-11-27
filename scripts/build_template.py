#!/usr/bin/env python3
"""Genera las plantillas PowerPoint (.pptx) de Google Cloud para humanos y Copilot."""

from __future__ import annotations

import json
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
    # Tintes oficiales de zonas de arquitectura GCP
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


def add_top_accent_bar(slide, height: float = 0.08) -> None:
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
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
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


def add_header(slide, kicker: str, title: str) -> None:
    add_top_accent_bar(slide, height=0.06)
    add_textbox(
        slide,
        left=0.6,
        top=0.25,
        width=8.5,
        height=0.28,
        text=kicker.upper(),
        font_size=10,
        bold=True,
        color=COLORS["blue"],
        font_name=FONT_MONO,
    )
    add_textbox(
        slide,
        left=0.6,
        top=0.52,
        width=12.1,
        height=0.55,
        text=title,
        font_size=26,
        bold=True,
        color=COLORS["dark"],
    )
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.12), Inches(12.133), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS["border"]
    line.line.fill.background()


def add_footer(slide, page_label: str, dark_mode: bool = False) -> None:
    text_col = COLORS["white"] if dark_mode else COLORS["tech_gray"]
    left_txt = "[Tu Organización]  |  Arquitectura sobre Google Cloud (Iconos oficiales 2026)"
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
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = note_text


def add_icon_tile(
    slide,
    png_path: Path,
    left: float,
    top: float,
    size: float,
    label: str,
    sublabel: str | None = None,
) -> None:
    card = add_card(slide, left, top, size, size + (0.48 if sublabel else 0.34), fill_color=COLORS["white"])
    _ = card
    icon_w = size * 0.56
    icon_x = left + (size - icon_w) / 2.0
    slide.shapes.add_picture(str(png_path), Inches(icon_x), Inches(top + 0.12), width=Inches(icon_w))
    add_textbox(
        slide,
        left=left + 0.04,
        top=top + icon_w + 0.14,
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
            top=top + icon_w + 0.38,
            width=size - 0.08,
            height=0.22,
            text=sublabel,
            font_size=8,
            color=COLORS["tech_gray"],
            font_name=FONT_MONO,
            align=PP_ALIGN.CENTER,
        )


def build_slide_1_cover(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_top_accent_bar(slide, height=0.10)

    # Espacios de co-branding (tu logotipo primero, sin + ni |)
    slot_a = add_card(slide, 0.7, 0.55, 2.3, 0.65, fill_color=COLORS["surface"], border_color=COLORS["border"])
    slot_a.text_frame.paragraphs[0].text = "[Tu Logotipo Primero]"
    slot_a.text_frame.paragraphs[0].font.name = FONT_MAIN
    slot_a.text_frame.paragraphs[0].font.size = Pt(11)
    slot_a.text_frame.paragraphs[0].font.bold = True
    slot_a.text_frame.paragraphs[0].font.color.rgb = COLORS["dark"]
    slot_a.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    slot_b = add_card(slide, 3.2, 0.55, 2.5, 0.65, fill_color=COLORS["white"], border_color=COLORS["border"])
    slot_b.text_frame.paragraphs[0].text = "Google Cloud"
    slot_b.text_frame.paragraphs[0].font.name = FONT_MAIN
    slot_b.text_frame.paragraphs[0].font.size = Pt(11)
    slot_b.text_frame.paragraphs[0].font.bold = True
    slot_b.text_frame.paragraphs[0].font.color.rgb = COLORS["gray_text"]
    slot_b.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

    add_textbox(
        slide,
        left=0.7,
        top=1.85,
        width=9.5,
        height=0.35,
        text="ARQUITECTURA Y PROPUESTA TÉCNICA",
        font_size=12,
        bold=True,
        color=COLORS["blue"],
        font_name=FONT_MONO,
    )
    add_textbox(
        slide,
        left=0.7,
        top=2.30,
        width=11.6,
        height=1.6,
        text="Modernización de Datos y Aplicaciones en Google Cloud",
        font_size=34,
        bold=True,
        color=COLORS["dark"],
    )
    add_textbox(
        slide,
        left=0.7,
        top=4.05,
        width=10.5,
        height=0.85,
        text="Subtítulo breve con alcance de negocio, proyecto o cliente (máximo 8 palabras en título principal)",
        font_size=16,
        color=COLORS["gray_text"],
    )

    meta = add_card(slide, 0.7, 5.45, 11.9, 0.95, fill_color=COLORS["surface"], border_color=COLORS["border"])
    _ = meta
    add_textbox(
        slide,
        left=0.95,
        top=5.62,
        width=11.4,
        height=0.6,
        text="Autor / Equipo responsable   •   Cliente o Área   •   Noviembre 2026   •   Sistema visual GCP 2026",
        font_size=13,
        color=COLORS["gray_text"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, "1 / 8")
    set_notes(slide, note_text)


def build_slide_2_executive_summary(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Resumen ejecutivo", "Objetivo de negocio, impacto y métricas clave")

    # Bloque izquierdo: Objetivo e Impacto
    add_card(slide, 0.6, 1.38, 6.0, 2.4, fill_color=COLORS["surface"])
    add_textbox(slide, 0.85, 1.56, 5.5, 0.35, "Objetivo de negocio", 16, True, COLORS["blue"])
    add_textbox(
        slide,
        0.85,
        2.0,
        5.5,
        1.55,
        "Consolidar cargas críticas en Google Cloud para reducir costos operativos, mejorar la disponibilidad y habilitar analítica en tiempo real.",
        14,
        False,
        COLORS["dark"],
    )

    add_card(slide, 0.6, 4.02, 6.0, 2.55, fill_color=COLORS["white"])
    add_textbox(slide, 0.85, 4.2, 5.5, 0.35, "Impacto esperado", 16, True, COLORS["dark"])
    add_textbox(
        slide,
        0.85,
        4.62,
        5.5,
        1.7,
        "• Menor carga de mantenimiento con servicios administrados.\n"
        "• Gobierno centralizado por Organización, Carpeta y Proyecto.\n"
        "• Base lista para analítica avanzada e IA con Vertex AI.",
        14,
        False,
        COLORS["gray_text"],
    )

    # Columna derecha: 3 métricas clave
    kpis = [
        ("-32%", "Reducción estimada de costo operativo", "Optimización FinOps mediante escalado automático", COLORS["green"]),
        ("< 120 ms", "Latencia objetivo p95 en APIs", "Servicios gestionados en región cercana al usuario", COLORS["blue"]),
        ("99.95%", "Disponibilidad multi-zona", "Despliegue redundante y recuperación automatizada", COLORS["dark"]),
    ]
    for idx, (metric, title, desc, accent) in enumerate(kpis):
        y = 1.38 + idx * 1.78
        add_card(slide, 6.95, y, 5.78, 1.58, fill_color=COLORS["white"])
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.95), Inches(y), Inches(0.12), Inches(1.58))
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent
        strip.line.fill.background()
        add_textbox(slide, 7.25, y + 0.16, 2.1, 0.75, metric, 28, True, accent, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, 9.40, y + 0.20, 3.15, 0.45, title, 14, True, COLORS["dark"])
        add_textbox(slide, 9.40, y + 0.70, 3.15, 0.68, desc, 12, False, COLORS["gray_text"])

    add_footer(slide, "2 / 8")
    set_notes(slide, note_text)


def build_slide_3_architecture(prs: Presentation, catalog: dict, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Arquitectura de referencia", "Flujo de datos e infraestructura en Google Cloud")

    # Lienzo central-izquierdo (7.9 in de ancho)
    add_card(slide, 0.6, 1.38, 8.15, 5.35, fill_color=COLORS["zone_project"], border_color=COLORS["border"])
    add_textbox(
        slide,
        0.80,
        1.48,
        7.8,
        0.30,
        "Proyecto Google Cloud (Región: us-central1 / southamerica-east1) — Flujo izquierda a derecha",
        11,
        True,
        COLORS["gray_text"],
        FONT_MONO,
    )

    # Zona 1: Ingesta y Red
    add_card(slide, 0.82, 1.92, 2.2, 4.55, fill_color=COLORS["zone_vpc"], border_color=COLORS["border"])
    add_textbox(slide, 0.92, 2.02, 2.0, 0.30, "1. Red y Borde (VPC)", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "category", "networking"), 1.22, 2.48, 1.40, "Cloud Armor + LB", "Categoría: Networking")
    add_icon_tile(slide, icon_png(catalog, "category", "security-identity"), 1.22, 4.48, 1.40, "Cloud IAM", "Seguridad")

    # Conector 1 -> 2
    arr1 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.10), Inches(3.85), Inches(0.32), Inches(0.24))
    arr1.fill.solid()
    arr1.fill.fore_color.rgb = COLORS["blue"]
    arr1.line.fill.background()

    # Zona 2: Cómputo / APIs
    add_card(slide, 3.50, 1.92, 2.3, 4.55, fill_color=COLORS["zone_group"], border_color=COLORS["border"])
    add_textbox(slide, 3.60, 2.02, 2.1, 0.30, "2. Cómputo gestionado", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "core", "cloud-run"), 3.95, 2.48, 1.40, "Cloud Run", "Core (4 colores)")
    add_icon_tile(slide, icon_png(catalog, "core", "gke"), 3.95, 4.48, 1.40, "GKE", "Core (4 colores)")

    # Conector 2 -> 3
    arr2 = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(5.88), Inches(3.85), Inches(0.32), Inches(0.24))
    arr2.fill.solid()
    arr2.fill.fore_color.rgb = COLORS["blue"]
    arr2.line.fill.background()

    # Zona 3: Datos e IA
    add_card(slide, 6.28, 1.92, 2.25, 4.55, fill_color=COLORS["zone_pod"], border_color=COLORS["border"])
    add_textbox(slide, 6.38, 2.02, 2.05, 0.30, "3. Datos e IA", 11, True, COLORS["dark"], align=PP_ALIGN.CENTER)
    add_icon_tile(slide, icon_png(catalog, "core", "bigquery"), 6.70, 2.48, 1.40, "BigQuery", "Core (4 colores)")
    add_icon_tile(slide, icon_png(catalog, "core", "vertex-ai"), 6.70, 4.48, 1.40, "Vertex AI", "Core (4 colores)")

    # Panel derecho: máximo 3 puntos breves explicando el flujo
    add_card(slide, 9.0, 1.38, 3.73, 5.35, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 9.25, 1.56, 3.25, 0.38, "Flujo de datos (3 claves)", 16, True, COLORS["dark"])

    flow_points = [
        ("1. Ingreso seguro", "El tráfico externo pasa por Cloud Armor y Cloud Load Balancing dentro de una VPC aislada."),
        ("2. Procesamiento elástico", "Cloud Run y GKE ejecutan microservicios y APIs escalando automáticamente según demanda."),
        ("3. Analítica e IA", "Los eventos aterrizan en BigQuery para consulta analítica y alimentan modelos en Vertex AI."),
    ]
    for idx, (head, body) in enumerate(flow_points):
        y = 2.15 + idx * 1.45
        add_card(slide, 9.22, y, 3.28, 1.25, fill_color=COLORS["surface"], border_color=COLORS["border"])
        add_textbox(slide, 9.38, y + 0.12, 2.96, 0.32, head, 13, True, COLORS["blue"])
        add_textbox(slide, 9.38, y + 0.45, 2.96, 0.72, body, 11, False, COLORS["gray_text"])

    add_footer(slide, "3 / 8")
    set_notes(slide, note_text)


def build_slide_4_comparison(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Comparativa técnica", "Situación actual frente a la propuesta en Google Cloud")

    # Encabezados de 2 columnas
    add_card(slide, 0.6, 1.40, 5.9, 0.58, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 0.85, 1.50, 5.4, 0.38, "Situación actual (On-premises / Heredado)", 15, True, COLORS["gray_text"])

    add_card(slide, 6.83, 1.40, 5.9, 0.58, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    add_textbox(slide, 7.08, 1.50, 5.4, 0.38, "Arquitectura propuesta en Google Cloud", 15, True, COLORS["blue"])

    rows = [
        ("Escalabilidad", "Capacidad fija con aprovisionamiento manual por picos.", "Auto-escalado en Cloud Run y GKE pago por uso real."),
        ("Operación", "Parches, respaldos y balanceadores gestionados por el equipo.", "Servicios totalmente gestionados con menor carga operativa."),
        ("Seguridad", "Controles perimetrales aislados y rotación manual de secretos.", "IAM granular, Cloud KMS y Secret Manager centralizados."),
        ("Costos", "Gasto fijo elevado incluso en horas de baja demanda.", "Presupuestos FinOps, instancias comprometidas y visibilidad diaria."),
    ]

    for idx, (aspect, current_txt, gcp_txt) in enumerate(rows):
        y = 2.15 + idx * 1.15
        add_card(slide, 0.6, y, 5.9, 0.98, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 0.82, y + 0.10, 5.45, 0.28, aspect, 12, True, COLORS["dark"])
        add_textbox(slide, 0.82, y + 0.40, 5.45, 0.48, current_txt, 12, False, COLORS["gray_text"])

        add_card(slide, 6.83, y, 5.9, 0.98, fill_color=COLORS["white"], border_color=COLORS["border"])
        add_textbox(slide, 7.05, y + 0.10, 5.45, 0.28, f"{aspect} en Google Cloud", 12, True, COLORS["green"])
        add_textbox(slide, 7.05, y + 0.40, 5.45, 0.48, gcp_txt, 12, False, COLORS["dark"])

    add_footer(slide, "4 / 8")
    set_notes(slide, note_text)


def build_slide_5_security(prs: Presentation, catalog: dict, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Seguridad y Gobernanza", "Controles por capas en Organización, Proyecto y VPC")

    blocks = [
        (
            "1. Identidad y Acceso (IAM)",
            icon_png(catalog, "category", "security-identity"),
            COLORS["blue"],
            [
                "Mínimo privilegio en Cloud IAM por Proyecto y Carpeta.",
                "Workload Identity Federation para evitar llaves estáticas.",
                "Acceso administrativo protegido con Identity-Aware Proxy.",
            ],
        ),
        (
            "2. Red y Perímetro (VPC)",
            icon_png(catalog, "category", "networking"),
            COLORS["green"],
            [
                "Segmentación de subredes en Virtual Private Cloud.",
                "Cloud Armor frente a ataques DDoS y reglas WAF.",
                "Conectividad privada interna mediante Private Service Connect.",
            ],
        ),
        (
            "3. Cifrado y Secretos (KMS)",
            icon_png(catalog, "core", "security-command-center"),
            COLORS["yellow"],
            [
                "Secret Manager con rotación automática de credenciales.",
                "Llaves gestionadas por cliente (CMEK) en Cloud KMS.",
                "Postura de riesgo continua en Security Command Center.",
            ],
        ),
        (
            "4. Observabilidad y Auditoría",
            icon_png(catalog, "category", "observability"),
            COLORS["red"],
            [
                "Trazabilidad inmutable en Cloud Audit Logs.",
                "Métricas y alertas tempranas en Cloud Monitoring.",
                "Retención centralizada de eventos en Cloud Logging.",
            ],
        ),
    ]

    coords = [(0.6, 1.38), (6.83, 1.38), (0.6, 4.18), (6.83, 4.18)]
    for (title, icon_path, accent, bullets), (x, y) in zip(blocks, coords):
        add_card(slide, x, y, 5.9, 2.55, fill_color=COLORS["white"], border_color=COLORS["border"])
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(5.9), Inches(0.08))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()

        slide.shapes.add_picture(str(icon_path), Inches(x + 0.24), Inches(y + 0.28), width=Inches(0.62))
        add_textbox(slide, x + 1.02, y + 0.34, 4.65, 0.42, title, 16, True, COLORS["dark"])
        bullet_txt = "\n".join(f"• {b}" for b in bullets)
        add_textbox(slide, x + 0.28, y + 1.05, 5.38, 1.35, bullet_txt, 13, False, COLORS["gray_text"])

    add_footer(slide, "5 / 8")
    set_notes(slide, note_text)


def build_slide_6_finops(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Costos y FinOps", "Comparativa mensual estimada y proyección de ahorro")

    # Gráfico de barras agrupadas (nunca circular ni 3D)
    add_card(slide, 0.6, 1.38, 7.2, 4.95, fill_color=COLORS["white"], border_color=COLORS["border"])
    chart_data = CategoryChartData()
    chart_data.categories = ["Cómputo", "Bases de datos", "Almacenamiento", "Red y Seguridad"]
    chart_data.add_series("Costo actual (USD/mes)", (6200, 4100, 1900, 1400))
    chart_data.add_series("Propuesta GCP (USD/mes)", (4100, 2850, 1250, 1050))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.82),
        Inches(1.56),
        Inches(6.75),
        Inches(4.55),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.font.name = FONT_MAIN
    chart.legend.font.size = Pt(11)
    chart.has_title = True
    chart.chart_title.text_frame.text = "Costo mensual estimado por dominio (USD)"
    chart.chart_title.text_frame.paragraphs[0].font.name = FONT_MAIN
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True

    series_colors = [COLORS["blue"], COLORS["green"]]
    for idx, ser in enumerate(chart.series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = series_colors[idx]

    # Panel derecho: Tabla resumen y palancas de ahorro
    add_card(slide, 8.08, 1.38, 4.65, 2.35, fill_color=COLORS["surface"], border_color=COLORS["border"])
    add_textbox(slide, 8.32, 1.54, 4.2, 0.35, "Resumen financiero estimado", 15, True, COLORS["dark"])

    table_shape = slide.shapes.add_table(4, 2, Inches(8.30), Inches(1.98), Inches(4.20), Inches(1.52))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.55)
    tbl.columns[1].width = Inches(1.65)
    rows = [
        ("Escenario", "USD / mes"),
        ("Infraestructura actual", "$13,600"),
        ("Google Cloud optimizado", "$9,250"),
        ("Ahorro neto estimado (-32%)", "$4,350"),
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

    add_card(slide, 8.08, 3.92, 4.65, 2.41, fill_color=COLORS["white"], border_color=COLORS["border"])
    add_textbox(slide, 8.32, 4.08, 4.2, 0.35, "Palancas FinOps activas", 15, True, COLORS["green"])
    add_textbox(
        slide,
        8.32,
        4.50,
        4.2,
        1.65,
        "• Committed Use Discounts (CUDs) a 1 o 3 años.\n"
        "• Políticas de ciclo de vida en Cloud Storage.\n"
        "• Alertas de presupuesto y exportación a BigQuery.",
        13,
        False,
        COLORS["gray_text"],
    )

    add_textbox(
        slide,
        0.6,
        6.48,
        12.1,
        0.35,
        "Nota: Valores referenciales de plantilla. Fecha de estimación: Noviembre 2026 — validar con Google Cloud Pricing Calculator.",
        10,
        False,
        COLORS["tech_gray"],
        FONT_MONO,
    )
    add_footer(slide, "6 / 8")
    set_notes(slide, note_text)


def build_slide_7_roadmap(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Hoja de ruta", "Implementación en 4 fases secuenciales de izquierda a derecha")

    phases = [
        ("FASE 1 · Semanas 1-3", "Descubrimiento", COLORS["blue"], "Inventario de cargas, diseño de Landing Zone y presupuesto FinOps."),
        ("FASE 2 · Semanas 4-7", "Piloto", COLORS["green"], "Despliegue de entorno no productivo en Cloud Run/GKE y pruebas de seguridad."),
        ("FASE 3 · Semanas 8-14", "Migración", COLORS["yellow"], "Corte controlado por oleadas, replicación de datos e integración CI/CD."),
        ("FASE 4 · Continuo", "Operación", COLORS["dark"], "Observabilidad 24/7, revisión FinOps mensual y optimización con Vertex AI."),
    ]

    for idx, (tag, title, accent, desc) in enumerate(phases):
        x = 0.6 + idx * 3.12
        add_card(slide, x, 1.55, 2.82, 4.75, fill_color=COLORS["white"], border_color=COLORS["border"])
        hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.55), Inches(2.82), Inches(0.46))
        hdr.fill.solid()
        hdr.fill.fore_color.rgb = accent
        hdr.line.fill.background()

        add_textbox(slide, x + 0.14, 1.63, 2.54, 0.30, tag, 10, True, COLORS["white"] if accent != COLORS["yellow"] else COLORS["dark"], FONT_MONO)
        add_textbox(slide, x + 0.18, 2.18, 2.46, 0.45, title, 18, True, COLORS["dark"])
        add_textbox(slide, x + 0.18, 2.75, 2.46, 1.80, desc, 13, False, COLORS["gray_text"])

        deliv = add_card(slide, x + 0.16, 4.90, 2.50, 1.18, fill_color=COLORS["surface"], border_color=COLORS["border"])
        _ = deliv
        add_textbox(slide, x + 0.26, 5.00, 2.30, 0.26, "Entregable clave", 10, True, COLORS["dark"])
        add_textbox(slide, x + 0.26, 5.28, 2.30, 0.72, f"Documento y validación de {title.lower()} aprobados.", 11, False, COLORS["gray_text"])

        if idx < 3:
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.86), Inches(3.75), Inches(0.22), Inches(0.22))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = COLORS["blue"]
            arrow.line.fill.background()

    add_footer(slide, "7 / 8")
    set_notes(slide, note_text)


def build_slide_8_next_steps(prs: Presentation, note_text: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Cierre y próximos pasos", "Decisiones inmediatas, responsables y fechas objetivo")

    table_shape = slide.shapes.add_table(4, 3, Inches(0.6), Inches(1.50), Inches(12.13), Inches(3.70))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(6.73)
    tbl.columns[1].width = Inches(3.00)
    tbl.columns[2].width = Inches(2.40)

    data = [
        ("Decisión / Paso inmediato", "Responsable", "Fecha objetivo"),
        ("1. Aprobar diseño de Landing Zone, Organización y VPC inicial", "[Arquitectura Cloud / Cliente]", "[DD/MM/2026]"),
        ("2. Validar presupuesto mensual FinOps y descuentos CUD", "[Finanzas / FinOps Lead]", "[DD/MM/2026]"),
        ("3. Iniciar Fase Piloto en Proyecto no productivo", "[Equipo Plataforma / DevOps]", "[DD/MM/2026]"),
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
                cell.fill.fore_color.rgb = COLORS["dark"]
                p.font.color.rgb = COLORS["white"]
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLORS["surface"] if r_idx % 2 == 0 else COLORS["white"]
                p.font.color.rgb = COLORS["dark"]

    add_card(slide, 0.6, 5.55, 12.13, 1.15, fill_color=COLORS["zone_group"], border_color=COLORS["blue"])
    add_textbox(
        slide,
        0.88,
        5.70,
        11.55,
        0.85,
        "Co-branding y contacto: [Tu Organización] · [correo@tu-organizacion.com]\n"
        "Créditos: Iconos oficiales de Google Cloud (sistema 2026, cloud.google.com/icons), Material Symbols y fuentes Roboto.",
        12,
        False,
        COLORS["dark"],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_footer(slide, "8 / 8")
    set_notes(slide, note_text)


def build_slide_9_diagram_kit(prs: Presentation, catalog: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["white"])
    add_header(slide, "Recursos editables (solo autor humano)", "Kit de diagramación GCP 2026: zonas oficiales e iconos base")

    # Zonas oficiales copiables a la izquierda
    add_textbox(slide, 0.6, 1.28, 4.3, 0.30, "Zonas oficiales (copiar y pegar)", 13, True, COLORS["dark"])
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
        y = 1.66 + idx * 0.56
        card = add_card(slide, 0.6, y, 4.1, 0.46, fill_color=col, border_color=COLORS["border"])
        _ = card
        add_textbox(slide, 0.74, y + 0.08, 3.82, 0.30, label, 11, True, COLORS["dark"], FONT_MONO)

    # Iconos Core + Categoría a la derecha
    add_textbox(slide, 5.0, 1.28, 7.7, 0.30, "Iconos 2026 listos para copiar (Core 4 colores + Categoría 2 colores)", 13, True, COLORS["dark"])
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
        y = 1.66 + row_i * 1.70
        add_icon_tile(slide, icon_png(catalog, itype, iid), x, y, 1.42, label, "Core" if itype == "core" else "Cat.")

    add_footer(slide, "9 / 10")
    set_notes(
        slide,
        "HOJA DE RECURSOS PARA EDICION HUMANA (no incluir esta diapositiva en la entrega final al cliente). "
        "Contiene las zonas oficiales de diagramas de Google Cloud y una selección de iconos 2026 (Core y Categoría).",
    )


def build_slide_10_dark_cover_credits(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, COLORS["dark"])
    add_top_accent_bar(slide, height=0.10)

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
    add_textbox(
        slide,
        0.7,
        1.55,
        11.5,
        1.4,
        "Portada Oscura Alternativa y Créditos",
        34,
        True,
        COLORS["white"],
    )
    add_textbox(
        slide,
        0.7,
        3.0,
        10.5,
        0.7,
        "Utiliza esta portada solo si cuentas con logotipos en versión blanca invertida sin pérdida de contraste.",
        15,
        False,
        COLORS["border"],
    )

    panel = add_card(slide, 0.7, 4.15, 11.9, 2.45, fill_color=RGBColor(0x2B, 0x2B, 0x2B), border_color=COLORS["tech_gray"])
    _ = panel
    add_textbox(slide, 0.95, 4.32, 11.4, 0.35, "Créditos y atribuciones obligatorias", 15, True, COLORS["white"])
    add_textbox(
        slide,
        0.95,
        4.74,
        11.4,
        1.70,
        "• Google Cloud Product Icons (Sistema 2025/2026) y Cloud Architecture Center — Google LLC (cloud.google.com/icons).\n"
        "• Material Symbols / Material Design Icons — Google LLC (github.com/google/material-design-icons, Apache License 2.0).\n"
        "• Tipografías Roboto y Roboto Mono — Google Fonts (Apache 2.0 / SIL OFL 1.1).\n"
        "• Aviso: Plantilla comunitaria independiente; no implica respaldo oficial ni afiliación con Google LLC.",
        12,
        False,
        COLORS["border"],
    )
    add_footer(slide, "10 / 10", dark_mode=True)
    set_notes(
        slide,
        "Portada oscura alternativa (#1F1F1F) y diapositiva de créditos. "
        "Recordar utilizar exclusivamente logotipos blancos invertidos sobre fondo oscuro.",
    )


def build_presentation(tokens: dict, catalog: dict, include_extras: bool) -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    apply_theme(prs, tokens)

    notes_by_slide = {item["slide"]: item["instruction"] for item in tokens["note_steering"]}

    build_slide_1_cover(prs, notes_by_slide[1])
    build_slide_2_executive_summary(prs, notes_by_slide[2])
    build_slide_3_architecture(prs, catalog, notes_by_slide[3])
    build_slide_4_comparison(prs, notes_by_slide[4])
    build_slide_5_security(prs, catalog, notes_by_slide[5])
    build_slide_6_finops(prs, notes_by_slide[6])
    build_slide_7_roadmap(prs, notes_by_slide[7])
    build_slide_8_next_steps(prs, notes_by_slide[8])

    if include_extras:
        build_slide_9_diagram_kit(prs, catalog)
        build_slide_10_dark_cover_credits(prs)

    return prs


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

    print(f"Generado {full_path} ({len(full_prs.slides)} diapositivas)")
    print(f"Generado {copilot_path} ({len(copilot_prs.slides)} diapositivas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
