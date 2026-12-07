#!/usr/bin/env python3
"""Construye un único PowerPoint autosuficiente (gcp-kit-completo) con toda la plantilla,
masters, tema, tokens de diseño, componentes, gráficas, iconos GCP, Material Symbols
vectoriales y banco de imágenes para herramientas sin soporte de archivos .zip
(por ejemplo, el plugin de Claude para PowerPoint).
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gcp_design as d  # noqa: E402
import gcp_layouts as gl  # noqa: E402
import pptx_motion as pm  # noqa: E402
import svg_icons as si  # noqa: E402

ROOT = d.ROOT
DEFAULT_OUT = ROOT / "dist" / "gcp-kit-completo.pptx"
TEMPLATE_SPEC_PATH = ROOT / "ai" / "ejemplo-plantilla-ejecutiva.json"
CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
MS_CATALOG_PATH = ROOT / "assets" / "icons" / "material-symbols" / "catalog.json"
PHOTOS_MANIFEST_PATH = ROOT / "assets" / "photos" / "manifest.json"

BRAND_FOOTER = "Google Cloud Executive 2026 | Kit Completo"
COMPUTO_RE = re.compile(r"\bc[oó]mputo\b", re.IGNORECASE)
FORBIDDEN_CHAR_MAP = str.maketrans({
    ";": ",",
    "\u2014": "-",
    "\u2022": "-",
    "\u00b7": "-",
    "'": '"',
    "\u2018": '"',
    "\u2019": '"',
    "~": "aprox. ",
})


def clean_visible_text(text: str) -> str:
    """Normaliza puntuación prohibida y vocabulario para láminas visibles."""
    cleaned = d.sanitize_text(str(text)).translate(FORBIDDEN_CHAR_MAP)
    return COMPUTO_RE.sub(lambda m: "Procesamiento" if m.group(0)[0].isupper() else "procesamiento", cleaned)


def clean_notes_text(text: str) -> str:
    """Evita términos prohibidos también en las Notas del orador."""
    return COMPUTO_RE.sub(lambda m: "Procesamiento" if m.group(0)[0].isupper() else "procesamiento", str(text))


def truncate_text(text: str, max_chars: int) -> str:
    text = " ".join(clean_visible_text(text).split())
    if len(text) <= max_chars:
        return text
    cut = text[: max(1, max_chars - 3)].rsplit(" ", 1)[0].rstrip(",.:")
    return f"{cut}..."


def _chunk(items: list[Any], size: int) -> list[list[Any]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def _set_slide_notes(slide: Any, text: str) -> None:
    d.set_notes(slide, clean_notes_text(text))


def add_kit_slide(
    prs: Any,
    layout_map: dict[str, Any],
    layout_name: str,
    section: str,
    subtopic: str,
    title: str,
    accent: str = "blue",
    dark: bool = False,
) -> Any:
    """Crea una lámina del Kit usando uno de los 12 masters reales y limpia placeholders vacíos."""
    slide = prs.slides.add_slide(layout_map[layout_name])
    gl.prune_placeholders(slide)
    if layout_name != "M01_Cover_Dark":
        d.context_pill(slide, clean_visible_text(section), clean_visible_text(subtopic), accent)
        gl.style_title(slide, clean_visible_text(title), accent=accent)
        d.footer(slide, BRAND_FOOTER, "00", dark=dark)
    pm.set_transition_fade(slide)
    return slide


def _card(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor | None = None,
    border: RGBColor | None = None,
    border_pt: float = 1.0,
    radius: float = 0.10,
    label: str | None = None,
) -> Any:
    return d.rect(
        slide,
        x,
        y,
        w,
        h,
        fill=fill if fill is not None else d.C["bg_content"],
        line=border if border is not None else d.C["border"],
        line_pt=border_pt,
        radius=radius,
        label=label,
    )


# ---------------------------------------------------------------------------
# Sección 1: Guía y Reglas
# ---------------------------------------------------------------------------

def build_guide_slides(
    prs: Any,
    layout_map: dict[str, Any],
    version: str,
    counts: dict[str, int],
) -> list[Any]:
    slides: list[Any] = []

    # 1. Portada del Kit Completo
    s1 = add_kit_slide(prs, layout_map, "M01_Cover_Dark", "Kit", "Inicio", "Kit Completo Google Cloud", dark=True)
    bg = s1.background.fill
    bg.solid()
    bg.fore_color.rgb = d.C["bg_cover"]
    cover_title = "Kit Completo [[Google Cloud]] Executive 2026"
    t_shape = gl.style_title(
        s1,
        cover_title,
        (d.X0, 1.95, 8.5, 2.15),
        (56, 52, 48),
        d.C["text_inverse"],
        "bg_cover",
        2,
        1.04,
        MSO_ANCHOR.BOTTOM,
    )
    t_size = t_shape.text_frame.paragraphs[0].runs[0].font.size.pt
    n_lines = len(d.wrap_lines(cover_title, t_size, 8.48, d.FONT["medium"]))
    pill_y = 4.10 - n_lines * d.line_height_in(t_size, 1.04) - 0.52
    d.pill(s1, d.X0, pill_y, f"Edición 2026 | {version}", None, d.C["text_inverse"], d.C["text_inverse"], 1.0, label_name="Cover pill")
    sub = (
        f"12 masters, paleta, tipografía, {counts['gcp_total']} iconos GCP, "
        f"{counts['material_symbols']} símbolos, {counts['photos']} fotos y {counts['template_slides']} láminas de plantilla"
    )
    d.text(s1, d.X0, 4.35, 8.3, 0.55, sub, 16, d.C["text_on_dark_muted"], "regular", label="Cover subtitle")
    d.pill(
        s1,
        d.X0,
        5.12,
        "TODO EN UNO PARA CLAUDE POWERPOINT E IA SIN ZIP",
        None,
        d.C["blue_light"],
        d.C["blue_light"],
        1.25,
        size=10.5,
        label_name="Kit mode pill",
    )
    d.text(
        s1,
        d.X0,
        d.Y_FOOTER,
        8.5,
        0.26,
        BRAND_FOOTER,
        d.TYPE_SCALE["meta.footer"]["size_pt"],
        d.C["text_on_dark_muted"],
        "regular",
        anchor=MSO_ANCHOR.MIDDLE,
        wrap=False,
        label="!!Footer brand",
    )
    d.text(
        s1,
        d.X1 - 1.5,
        d.Y_FOOTER,
        1.5,
        0.26,
        "00",
        d.TYPE_SCALE["meta.footer"]["size_pt"],
        d.C["text_on_dark_muted"],
        "mono",
        PP_ALIGN.RIGHT,
        MSO_ANCHOR.MIDDLE,
        wrap=False,
        label="!!Footer number",
    )
    _set_slide_notes(
        s1,
        "CÓMO USAR ESTE ARCHIVO EN CLAUDE FOR POWERPOINT O CHATS SIN SOPORTE .ZIP:\n"
        "1. Abre o adjunta este único archivo gcp-kit-completo.pptx.\n"
        "2. Pídele a Claude usar los 12 Slide Masters reales (M01_Cover_Dark a M12_Decision_Closure), "
        "la paleta del tema (theme1.xml), los componentes nativos editables y las imágenes/iconos de las secciones Kit.\n"
        "3. Indica si la presentación es propuesta ejecutiva, arquitectura, FinOps o aprendizaje GCP (sin tope de 20 láminas).\n"
        "4. Antes de exportar o entregar la presentación final, elimina las secciones 'Kit: ...' y conserva solo tu mazo y los créditos en Notas.",
    )
    slides.append(s1)

    # 2. Índice del archivo y flujo en 3 pasos
    s2 = add_kit_slide(
        prs,
        layout_map,
        "M04_Agenda_Pills",
        "Kit",
        "Mapa del archivo",
        "Ocho secciones en un solo archivo listo para [[Claude]] y PowerPoint",
        accent="blue",
    )
    sections_summary = [
        ("1", "Kit: Guía y Reglas", "Cómo usar este archivo sin .zip, voz de marca y reglas de calidad", "blue"),
        ("2", "Kit: Colores y Tipografía", "12 colores del tema, zonas, conectores, degradados y escala tipográfica", "green"),
        ("3", "Kit: Componentes y Masters", "Píldoras, tarjetas, terminal, gráfica nativa, tabla y 12 masters", "yellow"),
        ("4", "Kit: Iconos GCP 2026", f"{counts['core']} Core, {counts['category']} Categoría, {counts['legacy']} Legacy aprobados y {counts['community']} SVG Repo", "red"),
        ("5", "Kit: Material Symbols", f"{counts['material_symbols']} iconos vectoriales nativos editables y recoloreables", "blue"),
        ("6", "Kit: Banco de Imágenes", f"{counts['photos']} imágenes abiertas con relación de aspecto y cuándo usar", "green"),
        ("7", "Plantilla Maestra Ejecutiva", f"{counts['template_slides']} láminas vivas con Morph, animaciones e Índice Q&A", "yellow"),
        ("8", "Créditos y Licencias", "MIT, Apache 2.0, SIL OFL 1.1, CC BY 4.0 y aviso de marca GCP", "red"),
    ]
    y_start, row_h, row_gap = 2.08, 0.48, 0.08
    for idx, (num, stitle, sdesc, col) in enumerate(sections_summary):
        ry = y_start + idx * (row_h + row_gap)
        d.number_chip(s2, d.X0, ry + 0.05, 0.38, num, col, size=11)
        _card(s2, d.X0 + 0.48, ry, 7.15, row_h, fill=d.C["bg_content"], border=d.C["border"], radius=0.24)
        d.text(s2, d.X0 + 0.66, ry, 2.75, row_h, stitle, 12, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        d.text(s2, d.X0 + 3.45, ry, 4.05, row_h, sdesc, 10.5, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE)

    _card(s2, 8.55, 2.08, 4.13, 4.40, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.14)
    d.text(s2, 8.78, 2.24, 3.67, 0.36, "Flujo en 3 pasos (sin .zip)", 15, d.C["text_primary"], "semibold")
    steps = [
        ("1. Abre o adjunta", "Carga este archivo único en PowerPoint o en el plugin de Claude para PowerPoint."),
        ("2. Reutiliza los activos", "Copia iconos GCP, símbolos vectoriales, gráficas, tablas, tarjetas y fotos desde las secciones Kit."),
        ("3. Limpia antes de entregar", "Borra las secciones Kit al finalizar para dejar únicamente tu deck y los créditos en Notas."),
    ]
    for k, (st, sd) in enumerate(steps):
        sy = 2.72 + k * 1.22
        _card(s2, 8.78, sy, 3.67, 1.08, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
        d.text(s2, 8.95, sy + 0.10, 3.33, 0.28, st, 12.5, d.C["text_blue"], "semibold")
        d.text(s2, 8.95, sy + 0.38, 3.33, 0.62, sd, 10.5, d.C["text_secondary"], "regular")
    _set_slide_notes(
        s2,
        "MAPA DEL KIT COMPLETO: Las secciones 1 a 6 funcionan como banco visual dentro del mismo archivo .pptx. "
        "La sección 7 contiene las 24 láminas reales de templates/plantilla-gcp-2026.pptx con transiciones Morph, animaciones "
        "progresivas e hipervínculos internos R1..R6. La sección 8 resume las licencias.",
    )
    slides.append(s2)

    # 3. Reglas editoriales, voz de marca y QA
    s3 = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Kit",
        "Voz y reglas QA",
        "Cuatro reglas editoriales garantizan claridad en [[cinco segundos]]",
        accent="blue",
    )
    rules_cards = [
        (
            "Assertion-Evidence y 5 segundos",
            "blue",
            "Cada titular declara una conclusión concreta en voz activa (máx. 14 palabras), nunca títulos genéricos. "
            "Usa 2 o 3 palabras clave en [[azul]] o {{verde}}, máx. 65 palabras en cuerpo (85 en anexo) y al menos 30 % de aire visual.",
        ),
        (
            "FinOps, cifras ancla y sin 3D",
            "green",
            "Máximo 1 a 3 números ancla por lámina con comparativa explícita (Antes vs. Después o Meta vs. Real). "
            "Todo payback o ROI exige inversión inicial visible en la lámina. Prohibido gráficos circulares, de dona o 3D.",
        ),
        (
            "Idioma, puntuación y contraste AA",
            "yellow",
            "Contenido en español y nombres oficiales de Google Cloud en inglés (BigQuery, Cloud Run, GKE, Vertex AI). "
            "Usa comillas dobles, cifras exactas y cuerpo de 13 a 14 pt (mínimo 12 pt). Cero texto amarillo sobre fondo blanco.",
        ),
        (
            "Marca, notas al pie y créditos",
            "red",
            "Plantilla comunitaria independiente: coloca tu marca siempre primero. No crees lámina de glosario: "
            "define siglas al pie en su primera aparición (máx. 3 por lámina). Créditos de fotos y fuentes van en Notas del orador.",
        ),
    ]
    cw, ch, gx, gy = 5.86, 2.08, 0.31, 0.24
    for i, (ctitle, ccol, cbody) in enumerate(rules_cards):
        col_i, row_i = i % 2, i // 2
        cx = d.X0 + col_i * (cw + gx)
        cy = 2.08 + row_i * (ch + gy)
        _card(s3, cx, cy, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.12)
        d.rect(s3, cx + 0.16, cy + 0.18, 0.08, ch - 0.36, fill=d.C[ccol], radius=0.04)
        d.text(s3, cx + 0.38, cy + 0.20, cw - 0.56, 0.36, ctitle, 15, d.C["text_primary"], "semibold")
        d.text(s3, cx + 0.38, cy + 0.62, cw - 0.56, ch - 0.78, cbody, 12.5, d.C["text_secondary"], "regular", spacing=1.22)
    _set_slide_notes(
        s3,
        "VOZ DE MARCA Y REGLAS UX (scripts/ux_lint.py R1..R17):\n"
        "- R1 Capítulos y agenda sincronizados 1 a 1.\n"
        "- R2/R3 Sin lámina de glosario: cada sigla se explica al pie de la lámina donde aparece por primera vez (máx. 3 por lámina).\n"
        "- R4 Títulos <= 14 palabras, cuerpo <= 65 palabras (85 en anexo), <= 4 tarjetas por fila.\n"
        "- R5 No mezclar iconos Core (4 colores) con Legacy (monocromo azul) en un mismo grupo de tarjetas.\n"
        "- R6 Enlaces internos explícitos ('◂ Índice Q&A', '◂ Cierre'), nunca 'Volver'.\n"
        "- R7 Payback/ROI con inversión inicial declarada.\n"
        "- R8 Contraste WCAG 2.1 AA en todo el texto y cuerpo >= 12 pt.\n"
        "- R9 Créditos fuera de las láminas visibles (van en Notas del orador).\n"
        "- Puntuación estricta: cero ';', '—', '•', '·', '~', comillas simples o la palabra prohibida (usar servidores/procesamiento).",
    )
    slides.append(s3)
    return slides


# ---------------------------------------------------------------------------
# Sección 2: Colores y Tipografía
# ---------------------------------------------------------------------------

def build_color_and_type_slides(prs: Any, layout_map: dict[str, Any]) -> list[Any]:
    slides: list[Any] = []
    tokens = d.TOKENS

    # 4. Paleta oficial de 12 colores + capítulos + contraste AA
    s4 = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Kit",
        "Paleta oficial",
        "Paleta oficial de [[12 colores]] del tema, capítulos y contraste AA",
        accent="green",
    )
    theme_colors = list(tokens["powerpoint_theme_colors"].items())
    sw_w, sw_h, gx, gy = 2.86, 0.98, 0.197, 0.12
    for idx, (xml_key, meta) in enumerate(theme_colors):
        col_i, row_i = idx % 4, idx // 4
        x = d.X0 + col_i * (sw_w + gx)
        y = 2.06 + row_i * (sw_h + gy)
        fill_rgb = d.hex_to_rgb(meta["hex"])
        _card(s4, x, y, sw_w, sw_h, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
        d.rect(
            s4,
            x + 0.10,
            y + 0.12,
            0.52,
            sw_h - 0.24,
            fill=fill_rgb,
            line=d.C["border"],
            line_pt=0.75,
            radius=0.08,
            label=f"Swatch|{xml_key}",
        )
        d.text(s4, x + 0.72, y + 0.10, sw_w - 0.80, 0.24, meta["slot"], 10.5, d.C["text_primary"], "semibold", wrap=False)
        d.text(s4, x + 0.72, y + 0.34, sw_w - 0.80, 0.22, f"{meta['hex']}  ({xml_key})", 9.5, d.C["text_blue"], "mono", wrap=False)
        d.text(
            s4,
            x + 0.72,
            y + 0.56,
            sw_w - 0.80,
            0.36,
            truncate_text(meta["usage"], 46),
            9.0,
            d.C["text_secondary"],
            "regular",
        )

    # Franja inferior: capítulos y contraste AA
    strip_y, strip_h, half_w = 5.42, 1.10, 5.86
    _card(s4, d.X0, strip_y, half_w, strip_h, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.10)
    d.text(s4, d.X0 + 0.16, strip_y + 0.10, half_w - 0.32, 0.26, "Colores de capítulo (portadillas y píldoras)", 11.5, d.C["text_primary"], "semibold")
    ch_pills = [
        ("1 Azul #1A73E8", "#1A73E8", "#FFFFFF"),
        ("2 Verde #188038", "#188038", "#FFFFFF"),
        ("3 Amarillo #FBBC04", "#FBBC04", "#202124"),
        ("4 Rojo #C5221F", "#C5221F", "#FFFFFF"),
    ]
    px = d.X0 + 0.16
    for lbl, bg_h, fg_h in ch_pills:
        pw = 1.32
        d.pill(s4, px, strip_y + 0.50, lbl, d.hex_to_rgb(bg_h), d.hex_to_rgb(fg_h), size=9.2, h=0.38, w=pw)
        px += pw + 0.08

    rx = d.X0 + half_w + 0.31
    _card(s4, rx, strip_y, half_w, strip_h, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.10)
    d.text(s4, rx + 0.16, strip_y + 0.10, half_w - 0.32, 0.26, "Texto pequeño WCAG AA sobre blanco (prohibido #FBBC04)", 11.5, d.C["text_primary"], "semibold")
    aa_pills = [
        ("Azul #1A73E8", "#1A73E8"),
        ("Verde #188038", "#188038"),
        ("Ámbar #9A6700", "#9A6700"),
        ("Rojo #C5221F", "#C5221F"),
    ]
    px = rx + 0.16
    for lbl, fg_h in aa_pills:
        pw = 1.32
        d.pill(s4, px, strip_y + 0.50, lbl, d.C["bg_content"], d.hex_to_rgb(fg_h), d.C["border"], 1.0, size=9.2, h=0.38, w=pw)
        px += pw + 0.08

    _set_slide_notes(
        s4,
        "PALETA OFICIAL DEL TEMA (ppt/theme/theme1.xml):\n"
        + "\n".join(f"- {m['slot']} ({k}): {m['hex']} - {m['name']} ({m['usage']})" for k, m in theme_colors)
        + "\nRegla WCAG 2.1 AA: #4285F4 y #34A853 solo en texto grande (>= 18 pt o >= 14 pt negrita). "
        "Para texto pequeño usa #1A73E8, #188038, #9A6700 y #C5221F.",
    )
    slides.append(s4)

    # 5. Zonas de diagrama, conectores y degradados originales
    s5 = add_kit_slide(
        prs,
        layout_map,
        "M05_Architecture_Flow",
        "Kit",
        "Zonas y conectores",
        "Nueve zonas de arquitectura, [[cinco conectores]] y tres degradados",
        accent="green",
    )
    zones = list(tokens["diagram_zones"].items())
    zw, zh, zgx, zgy = 2.34, 1.38, 0.16, 0.15
    for idx, (zkey, zmeta) in enumerate(zones):
        ci, ri = idx % 3, idx // 3
        zx = d.X0 + ci * (zw + zgx)
        zy = 2.08 + ri * (zh + zgy)
        _card(
            s5,
            zx,
            zy,
            zw,
            zh,
            fill=d.hex_to_rgb(zmeta["hex"]),
            border=d.hex_to_rgb(zmeta["border_hex"]),
            border_pt=1.5,
            radius=0.10,
            label=f"Zone|{zkey}",
        )
        d.text(s5, zx + 0.14, zy + 0.16, zw - 0.28, 0.48, zmeta["name"], 11.5, d.C["text_primary"], "semibold")
        d.text(s5, zx + 0.14, zy + 0.78, zw - 0.28, 0.42, f"Fondo {zmeta['hex']}\nBorde {zmeta['border_hex']}", 9.5, d.C["text_secondary"], "mono")

    # Columna derecha: conectores y degradados
    rx, rw = 8.20, 4.48
    _card(s5, rx, 2.08, rw, 2.36, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.text(s5, rx + 0.16, 2.18, rw - 0.32, 0.28, "5 conectores oficiales de diagrama", 12.5, d.C["text_primary"], "semibold")
    for idx, (ckey, cmeta) in enumerate(tokens["diagram_connectors"].items()):
        ly = 2.54 + idx * 0.36
        d.line(
            s5,
            rx + 0.18,
            ly + 0.12,
            rx + 1.08,
            ly + 0.12,
            color=d.hex_to_rgb(cmeta["hex"]),
            width_pt=float(cmeta["width_pt"]),
            dash=(cmeta.get("style") == "dashed"),
            arrow=True,
            label=f"Connector|{ckey}",
        )
        d.text(s5, rx + 1.18, ly, rw - 1.32, 0.26, f"{ckey} ({cmeta['hex']}): {truncate_text(cmeta['usage'], 30)}", 9.5, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE)

    _card(s5, rx, 4.58, rw, 1.94, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.text(s5, rx + 0.16, 4.68, rw - 0.32, 0.28, "3 degradados originales y tokens extra", 12.5, d.C["text_primary"], "semibold")
    grad_items = [
        ("grad.gcp.blue", "Barras activas", False),
        ("grad.gcp.border", "Bordes de tarjeta", True),
        ("grad.next.warm", "Arcos de portada", False),
    ]
    for idx, (gtok, glbl, is_border) in enumerate(grad_items):
        gy_row = 5.04 + idx * 0.34
        if is_border:
            shp = d.rect(s5, rx + 0.18, gy_row, 1.25, 0.24, fill=d.C["bg_content"], line=d.C["blue"], line_pt=2.0, radius=0.06, label=f"Gradient|{gtok}")
            d.set_gradient_line(shp, gtok, 2.0)
        else:
            shp = d.rect(s5, rx + 0.18, gy_row, 1.25, 0.24, fill=d.C["blue"], radius=0.06, label=f"Gradient|{gtok}")
            d.set_gradient_fill(shp, gtok)
        d.text(s5, rx + 1.54, gy_row, rw - 1.70, 0.24, f"{gtok} | {glbl}", 10, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE)

    d.pill(s5, rx + 0.18, 6.10, "Actual #F1F3F4", d.C["bg_current_state"], d.C["text_primary"], d.C["border"], size=9.2, h=0.30, w=1.95)
    d.pill(s5, rx + 2.25, 6.10, "Cálido #FF7AF5", d.C["pink"], d.C["text_primary"], d.C["border"], size=9.2, h=0.30, w=1.95)
    _set_slide_notes(
        s5,
        "ZONAS DE ARQUITECTURA, CONECTORES Y DEGRADADOS:\n"
        "Todas las formas en esta lámina son editables y conservan los colores exactos de brand-kit/brand-tokens.json. "
        "Los degradados grad.gcp.blue, grad.gcp.border y grad.next.warm se generan bajo licencia MIT.",
    )
    slides.append(s5)

    # 6. Tipografía, escala y geometría del lienzo
    s6 = add_kit_slide(
        prs,
        layout_map,
        "M07_Layered_Stack_Detail",
        "Kit",
        "Tipografía y retícula",
        "Tipografía estática [[Plus Jakarta Sans]], escala y retícula 16:9",
        accent="green",
    )
    _card(s6, d.X0, 2.08, 7.25, 4.44, fill=d.C["bg_content"], border=d.C["border"], radius=0.12)
    d.text(s6, d.X0 + 0.22, 2.20, 6.80, 0.30, "Familias incluidas (SIL OFL 1.1) y 8 niveles de escala", 13.5, d.C["text_primary"], "semibold")
    d.text(
        s6,
        d.X0 + 0.22,
        2.50,
        6.80,
        0.24,
        "Principal: Plus Jakarta Sans  |  Respaldo: Roboto / Aptos  |  Código y cifras: Roboto Mono",
        10.5,
        d.C["text_blue"],
        "medium",
    )
    scale_rows = [
        ("display.cover", "Portada ejecutiva", "56 pt (52-60) Medium", 20, "medium"),
        ("display.section", "Portadilla capítulo", "52 pt (48-56) Medium", 19, "medium"),
        ("title.action", "Titular Assertion-Evidence", "28 pt (26-30) Medium", 17, "medium"),
        ("kpi.hero", "72 % Cifra héroe", "72 pt (64-84) Medium", 18, "medium"),
        ("title.card", "Título de tarjeta", "16 pt (15-18) SemiBold", 15, "semibold"),
        ("body.default", "Cuerpo legible proyectado", "14 pt (13-14, mín. 12)", 14, "regular"),
        ("label.pill", "Píldoras e insignias", "10.5 pt (10-11) Medium", 10.5, "medium"),
        ("meta.footer", "Pie y referencia discreta", "9.5 pt (9-10) Regular", 9.5, "regular"),
    ]
    for idx, (tok, sample, spec_txt, vis_pt, wt) in enumerate(scale_rows):
        ry = 2.86 + idx * 0.44
        if idx % 2 == 0:
            d.rect(s6, d.X0 + 0.16, ry, 6.93, 0.40, fill=d.C["bg_architecture"], radius=0.06)
        d.text(s6, d.X0 + 0.24, ry, 1.50, 0.40, tok, 9.5, d.C["text_blue"], "mono", anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        d.text(s6, d.X0 + 1.80, ry, 2.95, 0.40, sample, vis_pt, d.C["text_primary"], wt, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        d.text(s6, d.X0 + 4.80, ry, 2.22, 0.40, spec_txt, 9.5, d.C["text_secondary"], "regular", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, wrap=False)

    rx, rw = 8.15, 4.53
    _card(s6, rx, 2.08, rw, 2.12, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.12)
    d.text(s6, rx + 0.20, 2.22, rw - 0.40, 0.30, "Lienzo 16:9 y márgenes seguros", 13.5, d.C["text_primary"], "semibold")
    canvas_lines = [
        "Formato: 16:9 widescreen (13,333 x 7,5 in)",
        "Márgenes: 0,65 in laterales | 0,50 in arriba | 0,45 in abajo",
        "Ancho útil de contenido: 12,033 in (X0=0,65 a X1=12,683)",
        "Espacio en blanco mínimo: 30 % contenido | 50 % portada",
    ]
    d.text(s6, rx + 0.20, 2.60, rw - 0.40, 1.48, canvas_lines, 11.5, d.C["text_secondary"], "regular", para_gap_pt=5.0)

    _card(s6, rx, 4.38, rw, 2.14, fill=d.C["bg_content"], border=d.C["border"], radius=0.12)
    d.text(s6, rx + 0.20, 4.52, rw - 0.40, 0.30, "Límites de densidad (ux_lint.py)", 13.5, d.C["text_primary"], "semibold")
    density_lines = [
        "Titular de acción: máx. 14 palabras y 2 a 3 énfasis",
        "Cuerpo principal: máx. 65 palabras (85 en respaldo)",
        "Tarjetas por fila: máx. 4 tarjetas en un mismo nivel",
        "Notas al pie de términos: máx. 3 nuevas por lámina",
    ]
    d.text(s6, rx + 0.20, 4.90, rw - 0.40, 1.48, density_lines, 11.5, d.C["text_secondary"], "regular", para_gap_pt=5.0)
    _set_slide_notes(
        s6,
        "TIPOGRAFÍA Y RETÍCULA: Las 12 fuentes estáticas .ttf (sin tabla fvar) viven en assets/fonts/. "
        "En equipos sin Plus Jakarta Sans instalada, usa Roboto o Aptos.",
    )
    slides.append(s6)
    return slides


# ---------------------------------------------------------------------------
# Sección 3: Componentes, Gráficas y Masters
# ---------------------------------------------------------------------------

def build_component_and_master_slides(prs: Any, layout_map: dict[str, Any]) -> list[Any]:
    slides: list[Any] = []

    # 7. Componentes nativos editables
    s7 = add_kit_slide(
        prs,
        layout_map,
        "M09_Phased_Pillars",
        "Kit",
        "Componentes UI",
        "Componentes nativos editables listos para [[copiar y reutilizar]]",
        accent="yellow",
    )
    cw, ch, gap = 3.80, 4.42, 0.316

    # Columna 1: Píldoras, insignias y chips
    c1x = d.X0
    _card(s7, c1x, 2.08, cw, ch, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.12)
    d.text(s7, c1x + 0.18, 2.20, cw - 0.36, 0.28, "1. Píldoras, insignias y chips", 13, d.C["text_primary"], "semibold")
    sample_pills = [("Impacto", "Resumen", "blue"), ("Arquitectura", "Red", "green"), ("FinOps", "Caso", "yellow"), ("Plan", "Hitos", "red")]
    for idx, (sec, sub, col) in enumerate(sample_pills):
        py = 2.58 + idx * 0.40
        fill, fg = d.chip_colors(col, 10.0)
        d.rect(s7, c1x + 0.20, py, 2.40, 0.30, fill=d.C["bg_content"], line=fill, line_pt=1.5, radius=0.15)
        d.rect(s7, c1x + 0.20, py, 1.32, 0.30, fill=fill, line=fill, line_pt=1.5, radius=0.15)
        d.text(s7, c1x + 0.20, py, 1.24, 0.30, sec, 9.5, fg, "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False)
        d.text(s7, c1x + 1.54, py, 0.98, 0.30, sub, 9.5, d.C["text_primary"], "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False)

    badges = [("HOY", "blue", True), ("ESCALAMIENTO", "green", False), ("EVOLUCIÓN", "yellow", False), ("ELEGIDO", "green", True), ("DESCARTADO", "red", False), ("MEJORA FUTURA", "blue", False)]
    for idx, (blbl, bcol, solid) in enumerate(badges):
        bx = c1x + 0.20 + (idx % 2) * 1.72
        by = 4.30 + (idx // 2) * 0.42
        bfill, bfg = d.chip_colors(bcol, 9.5) if solid else (d.C["bg_content"], d.text_color(bcol, 9.5, True))
        d.pill(s7, bx, by, blbl, bfill, bfg, d.C[bcol] if not solid else bfill, 1.2, size=9.2, h=0.30, w=1.62)

    for idx, col in enumerate(("blue", "green", "yellow", "red"), 1):
        d.number_chip(s7, c1x + 0.24 + (idx - 1) * 0.62, 5.78, 0.44, f"0{idx}", col, size=12)

    # Columna 2: Tarjetas y terminal gcloud
    c2x = d.X0 + cw + gap
    _card(s7, c2x, 2.08, cw, ch, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.12)
    d.text(s7, c2x + 0.18, 2.20, cw - 0.36, 0.28, "2. Tarjetas y terminal gcloud", 13, d.C["text_primary"], "semibold")

    _card(s7, c2x + 0.18, 2.58, cw - 0.36, 1.02, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.text(s7, c2x + 0.32, 2.68, cw - 0.64, 0.26, "Tarjeta neutra estándar", 12, d.C["text_primary"], "semibold")
    d.text(s7, c2x + 0.32, 2.98, cw - 0.64, 0.52, "Fondo #FFFFFF, borde #DADCE0 de 1 pt y texto 13 a 14 pt.", 10.5, d.C["text_secondary"], "regular")

    grad_card = _card(s7, c2x + 0.18, 3.74, cw - 0.36, 1.02, fill=d.C["bg_content"], border=d.C["blue"], border_pt=2.0, radius=0.10)
    d.set_gradient_line(grad_card, "grad.gcp.border", 2.0)
    d.text(s7, c2x + 0.32, 3.84, cw - 0.64, 0.26, "Tarjeta destacada (grad.gcp.border)", 12, d.C["text_blue"], "semibold")
    d.text(s7, c2x + 0.32, 4.14, cw - 0.64, 0.52, "Borde degradado verde a azul de 2 pt para la opción elegida.", 10.5, d.C["text_secondary"], "regular")

    _card(s7, c2x + 0.18, 4.92, cw - 0.36, 1.38, fill=d.C["bg_cover"], border=d.C["bg_cover"], radius=0.10, label="Terminal code kit")
    d.text(s7, c2x + 0.32, 5.02, cw - 0.64, 0.24, "Terminal gcloud (Roboto Mono)", 10, d.C["blue_light"], "semibold")
    d.text(
        s7,
        c2x + 0.32,
        5.30,
        cw - 0.64,
        0.90,
        "gcloud run deploy api-pagos \\\n  --region=us-central1 \\\n  --allow-unauthenticated",
        10,
        d.C["text_inverse"],
        "mono",
        label="Terminal code sample",
    )

    # Columna 3: Callouts, botones y notas al pie
    c3x = d.X0 + 2 * (cw + gap)
    _card(s7, c3x, 2.08, cw, ch, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.12)
    d.text(s7, c3x + 0.18, 2.20, cw - 0.36, 0.28, "3. Callouts, enlaces y notas al pie", 13, d.C["text_primary"], "semibold")

    _card(s7, c3x + 0.18, 2.58, cw - 0.36, 1.15, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.rect(s7, c3x + 0.28, 2.68, 0.06, 0.95, fill=d.C["blue"], radius=0.03)
    d.text(s7, c3x + 0.44, 2.68, cw - 0.72, 0.26, "Concepto clave", 12, d.C["text_blue"], "semibold")
    d.text(s7, c3x + 0.44, 2.98, cw - 0.72, 0.66, "Franja azul izquierda para sintetizar la idea que no se debe olvidar.", 10.5, d.C["text_secondary"], "regular")

    _card(s7, c3x + 0.18, 3.88, cw - 0.36, 1.05, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.text(s7, c3x + 0.32, 3.98, cw - 0.64, 0.26, "Botones de navegación explícita", 11.5, d.C["text_primary"], "semibold")
    d.pill(s7, c3x + 0.32, 4.38, "Ver R1", d.C["text_blue"], d.C["text_inverse"], d.C["text_blue"], size=9.5, h=0.32, w=0.92)
    d.pill(s7, c3x + 1.34, 4.38, "Índice Q&A", d.C["bg_content"], d.C["text_blue"], d.C["border"], size=9.5, h=0.32, w=1.18)
    d.pill(s7, c3x + 2.62, 4.38, "Cierre", d.C["bg_content"], d.C["text_blue"], d.C["border"], size=9.5, h=0.32, w=0.84)

    _card(s7, c3x + 0.18, 5.08, cw - 0.36, 1.22, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
    d.text(s7, c3x + 0.32, 5.18, cw - 0.64, 0.26, "Nota al pie de términos (primera vez)", 11.5, d.C["text_primary"], "semibold")
    d.text(
        s7,
        c3x + 0.32,
        5.50,
        cw - 0.64,
        0.70,
        "CUD: descuento por compromiso de uso a 1 o 3 años. VPC: red privada virtual aislada en Google Cloud.",
        9.5,
        d.C["text_secondary"],
        "regular",
    )
    _set_slide_notes(s7, "COMPONENTES NATIVOS: Cada píldora, tarjeta, terminal, callout y botón está construido con formas nativas de PowerPoint.")
    slides.append(s7)

    # 8. Gráfica nativa editable + Tabla FinOps editable
    s8 = add_kit_slide(
        prs,
        layout_map,
        "M08_Financial_Chart",
        "Kit",
        "Gráficas y tablas",
        "Gráfica de columnas y tabla FinOps nativas [[editables en PowerPoint]]",
        accent="yellow",
    )
    chart_data = CategoryChartData()
    chart_data.categories = ["Servidores", "Base de datos", "Analítica", "Operación"]
    chart_data.add_series("Actual (USD/mes)", (6200, 3400, 2200, 1800))
    chart_data.add_series("Google Cloud (USD/mes)", (3900, 2400, 1650, 1300))
    chart_frame = s8.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(d.X0),
        Inches(2.08),
        Inches(5.85),
        Inches(4.36),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_title = True
    chart.chart_title.text_frame.text = "Costo mensual por dominio (USD/mes)"
    chart.chart_title.text_frame.paragraphs[0].font.name = d.FONT["semibold"]
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    chart.chart_title.text_frame.paragraphs[0].font.color.rgb = d.C["text_primary"]
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = d.FONT["regular"]
    chart.legend.font.size = Pt(10)

    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.font.name = d.FONT["mono"]
    plot.data_labels.font.size = Pt(9.5)
    plot.data_labels.font.color.rgb = d.C["text_primary"]
    series_colors = (d.C["border"], d.C["blue"])
    for s_idx, s_col in enumerate(series_colors):
        ser = plot.series[s_idx]
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = s_col
        ser.format.line.fill.background()

    val_axis = chart.value_axis
    val_axis.has_major_gridlines = True
    val_axis.major_gridlines.format.line.color.rgb = d.C["border"]
    val_axis.tick_labels.font.name = d.FONT["mono"]
    val_axis.tick_labels.font.size = Pt(9.5)
    val_axis.tick_labels.font.color.rgb = d.C["text_secondary"]
    cat_axis = chart.category_axis
    cat_axis.tick_labels.font.name = d.FONT["regular"]
    cat_axis.tick_labels.font.size = Pt(10)
    cat_axis.tick_labels.font.color.rgb = d.C["text_primary"]

    # Tabla nativa editable a la derecha
    tbl_shape = s8.shapes.add_table(5, 4, Inches(6.75), Inches(2.08), Inches(5.93), Inches(2.55))
    table = tbl_shape.table
    col_widths = (2.18, 1.25, 1.25, 1.25)
    for c_i, cw_in in enumerate(col_widths):
        table.columns[c_i].width = Inches(cw_in)
    rows_data = [
        ["Dominio", "Actual", "GCP", "Ahorro"],
        ["Servidores", "USD 6,200", "USD 3,900", "-37 %"],
        ["Base de datos", "USD 3,400", "USD 2,400", "-29 %"],
        ["Analítica", "USD 2,200", "USD 1,650", "-25 %"],
        ["Operación", "USD 1,800", "USD 1,300", "-28 %"],
    ]
    for r_i, row_vals in enumerate(rows_data):
        for c_i, val in enumerate(row_vals):
            cell = table.cell(r_i, c_i)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r_i == 0:
                cell.fill.fore_color.rgb = d.C["bg_architecture"]
            else:
                cell.fill.fore_color.rgb = d.C["bg_content"]
            tf = cell.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT
            run = p.add_run()
            run.text = val
            run.font.name = d.FONT["semibold"] if r_i == 0 else (d.FONT["mono"] if c_i > 0 else d.FONT["regular"])
            run.font.size = Pt(11)
            run.font.color.rgb = d.C["text_green"] if (r_i > 0 and c_i == 3) else d.C["text_primary"]

    _card(s8, 6.75, 4.82, 5.93, 1.62, fill=d.C["bg_architecture"], border=d.C["border"], radius=0.10)
    d.text(s8, 6.95, 4.94, 5.53, 0.28, "Reglas de gráficas y casos FinOps", 12.5, d.C["text_primary"], "semibold")
    d.text(
        s8,
        6.95,
        5.26,
        5.53,
        1.10,
        [
            "1. Usa barras planas o tablas limpias (prohibido gráficos circulares, de dona o 3D).",
            "2. Actual en gris #DADCE0 y Google Cloud en azul #4285F4 (o degradado grad.gcp.blue).",
            "3. Todo payback o ROI declara inversión inicial visible (payback = inversión / ahorro mensual).",
        ],
        10.5,
        d.C["text_secondary"],
        "regular",
        para_gap_pt=4.0,
    )
    _set_slide_notes(
        s8,
        "GRÁFICA Y TABLA EDITABLES: Tanto la gráfica de columnas agrupadas como la tabla son objetos nativos de PowerPoint. "
        "Haz clic derecho -> Editar datos para actualizar valores directamente en Claude o PowerPoint.",
    )
    slides.append(s8)

    # 9. Catálogo de los 12 Slide Masters reales
    s9 = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Kit",
        "12 Slide Masters",
        "Los [[12 Slide Masters]] reales del sistema Google Cloud Executive",
        accent="yellow",
    )
    masters_info = [
        ("M01_Cover_Dark", "Portada oscura", "Título grande, subtítulo en una línea y arcos de degradado."),
        ("M02_Section_Break", "Portadilla", "Fondo con el color del capítulo, número, resumen e icono grande."),
        ("M03_Executive_KPI_Hero", "KPIs héroe", "Pregunta central y 1 a 3 cifras héroe con evidencia comparada."),
        ("M04_Agenda_Pills", "Agenda", "Píldoras numeradas sincronizadas 1 a 1 con los capítulos."),
        ("M05_Architecture_Flow", "Arquitectura", "Flujo izquierda a derecha en 3 zonas con iconos 2026 y flechas."),
        ("M06_Before_After_Split", "Antes / Después", "Situación actual en gris frente a la propuesta GCP con deltas."),
        ("M07_Layered_Stack_Detail", "Capas / Visual", "Pila de 4 capas, matriz IaaS/PaaS/SaaS, foto o terminal gcloud."),
        ("M08_Financial_Chart", "Caso FinOps", "Barras comparativas, ahorro neto, inversión inicial y payback."),
        ("M09_Phased_Pillars", "Pilares / Alcance", "3 columnas con insignias HOY, ESCALAMIENTO o ELEGIDO/DESCARTADO."),
        ("M10_Risk_Cards_Grid", "Tarjetas / Q&A", "Cuadrícula 2x2 de riesgos, objeciones, repasos o índice Q&A."),
        ("M11_Timeline_Roadmap", "Hoja de ruta", "Línea de tiempo con hitos y entregables alternados arriba y abajo."),
        ("M12_Decision_Closure", "Cierre circular", "Responde la tesis central y fija 3 decisiones con responsable."),
    ]
    mw, mh, gx, gy = 2.86, 1.38, 0.197, 0.16
    for idx, (mcode, mtag, mdesc) in enumerate(masters_info):
        ci, ri = idx % 4, idx // 4
        mx = d.X0 + ci * (mw + gx)
        my = 2.08 + ri * (mh + gy)
        _card(s9, mx, my, mw, mh, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
        d.text(s9, mx + 0.14, my + 0.10, mw - 0.28, 0.24, mcode, 9.5, d.C["text_blue"], "mono", wrap=False)
        d.text(s9, mx + 0.14, my + 0.36, mw - 0.28, 0.28, mtag, 12, d.C["text_primary"], "semibold", wrap=False)
        d.text(s9, mx + 0.14, my + 0.66, mw - 0.28, 0.64, mdesc, 10, d.C["text_secondary"], "regular")

    mapping_summary = ", ".join(f"{k} -> {v}" for k, v in sorted(gl.TYPE_TO_LAYOUT.items()))
    _set_slide_notes(
        s9,
        "12 MASTERS REALES EN INICIO -> NUEVA DIAPOSITIVA:\n"
        "Mapeo completo de tipos del esquema JSON v3 hacia los 12 masters:\n" + mapping_summary,
    )
    slides.append(s9)
    return slides


# ---------------------------------------------------------------------------
# Sección 4: Iconos oficiales GCP 2026 (+ Legacy semántico)
# ---------------------------------------------------------------------------

def build_gcp_icon_slides(prs: Any, layout_map: dict[str, Any], catalog: dict[str, Any]) -> list[Any]:
    slides: list[Any] = []

    # 10. Core Icons (19) -> cuadrícula 5x4
    core_items = catalog["core_icons"]
    s_core = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Kit",
        "Iconos Core 2026",
        f"{len(core_items)} iconos Core oficiales 2026 a [[4 colores]] (uso predeterminado)",
        accent="red",
    )
    cw, ch, gx, gy = 2.28, 1.04, 0.158, 0.10
    for idx, item in enumerate(core_items):
        ci, ri = idx % 5, idx // 5
        x = d.X0 + ci * (cw + gx)
        y = 2.06 + ri * (ch + gy)
        _card(s_core, x, y, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.08)
        d.picture(s_core, ROOT / item["png"], x + 0.12, y + 0.26, 0.48, label=f"GCP Core|{item['id']}", bg_rgb=d.C["bg_content"])
        d.text(s_core, x + 0.68, y + 0.14, cw - 0.78, 0.48, clean_visible_text(item["name"]), 10, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE)
        d.text(s_core, x + 0.68, y + 0.66, cw - 0.78, 0.24, item["id"], 9.0, d.C["text_secondary"], "mono", wrap=False)
    _set_slide_notes(
        s_core,
        "ICONOS CORE 2026 (4 COLORES) - QUÉ SON Y CUÁNDO USARLOS:\n"
        + "\n".join(
            f"- {it['name']} ({it['id']}): {it.get('description_es', '')} Uso: {it.get('when_to_use', '')}"
            for it in core_items
        )
        + "\nCopia directamente las imágenes PNG desde esta lámina.",
    )
    slides.append(s_core)

    # 11-12. Category Icons (26) -> 2 láminas de 15 + 11 (5x3)
    cat_items = catalog["category_icons"]
    cat_pages = _chunk(cat_items, 15)
    for p_idx, page in enumerate(cat_pages, 1):
        s_cat = add_kit_slide(
            prs,
            layout_map,
            "M10_Risk_Cards_Grid",
            "Kit",
            f"Categoría 2026 ({p_idx}/{len(cat_pages)})",
            f"{len(cat_items)} iconos de Categoría 2026 a [[2 colores]] ({p_idx} de {len(cat_pages)})",
            accent="red",
        )
        cw, ch, gx, gy = 2.28, 1.38, 0.158, 0.14
        for idx, item in enumerate(page):
            ci, ri = idx % 5, idx // 5
            x = d.X0 + ci * (cw + gx)
            y = 2.08 + ri * (ch + gy)
            _card(s_cat, x, y, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.08)
            d.picture(s_cat, ROOT / item["png"], x + 0.14, y + 0.22, 0.50, label=f"GCP Category|{item['id']}", bg_rgb=d.C["bg_content"])
            d.text(s_cat, x + 0.72, y + 0.16, cw - 0.82, 0.58, clean_visible_text(item["name"]), 10.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE)
            d.text(s_cat, x + 0.14, y + 0.86, cw - 0.28, 0.40, f"{item['id']} | poner servicio debajo", 9.0, d.C["text_secondary"], "regular")
        _set_slide_notes(
            s_cat,
            f"ICONOS DE CATEGORÍA 2026 ({p_idx}/{len(cat_pages)}) - QUÉ SON Y CUÁNDO USARLOS:\n"
            + "\n".join(
                f"- {it['name']} ({it['id']}): {it.get('description_es', '')} Uso: {it.get('when_to_use', '')}"
                for it in page
            )
            + "\nRegla 2026: acompaña siempre cada icono de categoría con el nombre oficial del servicio debajo.",
        )
        slides.append(s_cat)

    # 13. Legacy semántico aprobado (8)
    leg_items = catalog["legacy_semantic"]["icons"]
    s_leg = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Kit",
        "Legacy aprobado",
        f"{len(leg_items)} iconos Legacy semánticos aprobados ([[deprecados desde 2026]])",
        accent="red",
    )
    _card(s_leg, d.X0, 2.06, d.CONTENT_W, 0.50, fill=d.hex_to_rgb("#FFF8E1"), border=d.C["yellow"], border_pt=1.5, radius=0.08)
    d.text(
        s_leg,
        d.X0 + 0.18,
        2.06,
        d.CONTENT_W - 0.36,
        0.50,
        "Política 2026: usar Legacy solo desde este subconjunto cuando ningún icono 2026 exprese la función, para todo el grupo y sin mezclar con Core.",
        11,
        d.C["text_amber"],
        "semibold",
        anchor=MSO_ANCHOR.MIDDLE,
    )
    lw, lh, lgx, lgy = 2.86, 1.76, 0.197, 0.18
    for idx, item in enumerate(leg_items):
        ci, ri = idx % 4, idx // 4
        x = d.X0 + ci * (lw + lgx)
        y = 2.74 + ri * (lh + lgy)
        _card(s_leg, x, y, lw, lh, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
        d.picture(s_leg, ROOT / item["png"], x + 0.14, y + 0.18, 0.52, label=f"GCP Legacy|{item['id']}", bg_rgb=d.C["bg_content"])
        d.text(s_leg, x + 0.76, y + 0.16, lw - 0.90, 0.42, clean_visible_text(item["name"]), 11.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE)
        d.text(s_leg, x + 0.14, y + 0.78, lw - 0.28, 0.56, clean_visible_text(item.get("function", "")), 9.5, d.C["text_secondary"], "regular")
        d.text(s_leg, x + 0.14, y + 1.40, lw - 0.28, 0.24, item["id"], 9.0, d.C["text_blue"], "mono", wrap=False)
    _set_slide_notes(
        s_leg,
        "SUBCONJUNTO LEGACY_SEMANTIC (DEPRECADOS DESDE 2026):\n"
        + "\n".join(
            f"- {it['name']} ({it['id']}): {it.get('description_es', it.get('function', ''))} Uso: {it.get('when_to_use', '')}"
            for it in leg_items
        )
        + "\nLos 216 iconos heredados completos con su descripción y reemplazo 2026 viven en docs/catalogo-iconos-legacy.md.",
    )
    slides.append(s_leg)

    # 14. Iconos complementarios de comunidad e identidad histórica (SVG Repo)
    comm_items = catalog.get("community_icons", {}).get("icons", [])
    if comm_items:
        s_comm = add_kit_slide(
            prs,
            layout_map,
            "M09_Phased_Pillars",
            "Kit",
            "Comunidad SVG Repo",
            f"{len(comm_items)} iconos complementarios de comunidad e [[identidad histórica]] (SVG Repo)",
            accent="red",
        )
        _card(s_comm, d.X0, 2.06, d.CONTENT_W, 0.52, fill=d.hex_to_rgb("#FFF8E1"), border=d.C["yellow"], border_pt=1.5, radius=0.08)
        d.text(
            s_comm,
            d.X0 + 0.18,
            2.06,
            d.CONTENT_W - 0.36,
            0.52,
            clean_visible_text(
                "Origen svgrepo.com: no sustituyen los 45 iconos oficiales 2026 en diagramas de producto. "
                "El logotipo hexagonal pre-2020 es solo para referencia histórica."
            ),
            11,
            d.C["text_amber"],
            "semibold",
            anchor=MSO_ANCHOR.MIDDLE,
        )
        cw, ch, gap = 3.80, 3.74, 0.316
        for idx, item in enumerate(comm_items[:3]):
            x = d.X0 + idx * (cw + gap)
            y = 2.74
            _card(s_comm, x, y, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)
            d.picture(s_comm, ROOT / item["png"], x + 0.18, y + 0.20, 0.64, label=f"GCP Community|{item['id']}", bg_rgb=d.C["bg_content"])
            d.text(s_comm, x + 0.94, y + 0.18, cw - 1.10, 0.44, clean_visible_text(item["name"]), 11.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE)
            d.text(s_comm, x + 0.94, y + 0.64, cw - 1.10, 0.24, clean_visible_text(item.get("category", "")), 9.5, d.C["text_blue"], "medium", wrap=False)
            d.text(s_comm, x + 0.18, y + 1.06, cw - 0.36, 0.88, clean_visible_text(f"Qué es: {item.get('description_es', '')}"), 10, d.C["text_primary"], "regular")
            d.text(s_comm, x + 0.18, y + 1.98, cw - 0.36, 1.32, clean_visible_text(f"Uso: {item.get('when_to_use', '')}"), 9.5, d.C["text_secondary"], "regular")
            d.text(s_comm, x + 0.18, y + 3.38, cw - 0.36, 0.24, item["id"], 9.0, d.C["text_blue"], "mono", wrap=False)
        _set_slide_notes(
            s_comm,
            "ICONOS COMPLEMENTARIOS DE COMUNIDAD (https://www.svgrepo.com/):\n"
            + "\n".join(
                f"- {it['name']} ({it['id']}, archivo origen {it.get('original_filename', '')}): "
                f"{it.get('description_es', '')} Uso: {it.get('when_to_use', '')} Aviso: {it.get('brand_warning', '')}"
                for it in comm_items
            ),
        )
        slides.append(s_comm)
    return slides


# ---------------------------------------------------------------------------
# Sección 5: Material Symbols vectoriales (todos los del catálogo)
# ---------------------------------------------------------------------------

def build_material_symbols_slides(prs: Any, layout_map: dict[str, Any], ms_catalog: dict[str, Any]) -> list[Any]:
    slides: list[Any] = []
    icons = ms_catalog["bundled_icons"]
    pages = _chunk(icons, 28)  # 7 cols x 4 rows
    cols, cw, ch, gx, gy = 7, 1.60, 1.04, 0.138, 0.12

    for p_idx, page in enumerate(pages, 1):
        domains = sorted({it["domain"] for it in page})
        subtopic = f"Símbolos {p_idx}/{len(pages)}"
        title = f"Banco vectorial Material Symbols ({p_idx}/{len(pages)}): formas [[recoloreables]]"
        slide = add_kit_slide(prs, layout_map, "M10_Risk_Cards_Grid", "Kit", subtopic, title, accent="blue")
        for idx, item in enumerate(page):
            ci, ri = idx % cols, idx // cols
            x = d.X0 + ci * (cw + gx)
            y = 2.06 + ri * (ch + gy)
            _card(slide, x, y, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.08)
            si.add_icon(slide, item["id"], x + (cw - 0.38) / 2, y + 0.14, 0.38, d.C["text_secondary"], f"Symbol|{item['id']}")
            d.text(
                slide,
                x + 0.06,
                y + 0.56,
                cw - 0.12,
                0.42,
                item["id"],
                9.0,
                d.C["text_primary"],
                "mono",
                PP_ALIGN.CENTER,
                MSO_ANCHOR.MIDDLE,
            )
        _set_slide_notes(
            slide,
            f"MATERIAL SYMBOLS OUTLINED ({p_idx}/{len(pages)}) - Dominios: {', '.join(domains)}\n"
            "Todos los iconos son formas vectoriales nativas de PowerPoint (Apache 2.0) que puedes copiar y recolorear:\n"
            + "\n".join(f"- {it['id']} [{it['domain']}]: {it['usage_es']}" for it in page),
        )
        slides.append(slide)
    return slides


# ---------------------------------------------------------------------------
# Sección 6: Banco de Imágenes (todas las del manifest.json, optimizadas < 20 MB)
# ---------------------------------------------------------------------------

def _prepare_catalog_image(path: Path, max_w: int = 960) -> tuple[io.BytesIO, int, int]:
    """Redimensiona manteniendo aspecto y comprime para que las 98 imágenes pesen < 10 MB en el .pptx."""
    with Image.open(path) as im:
        if im.width > max_w:
            new_h = max(1, round(im.height * max_w / im.width))
            im = im.resize((max_w, new_h), Image.Resampling.LANCZOS)
        out_w, out_h = im.size
        buf = io.BytesIO()
        if path.suffix.lower() == ".png":
            if im.mode in ("RGBA", "LA", "PA"):
                bg = Image.new("RGB", im.size, (255, 255, 255))
                rgba = im.convert("RGBA")
                bg.paste(rgba, mask=rgba.split()[3])
                rgb = bg
            else:
                rgb = im.convert("RGB")
            rgb.save(buf, format="PNG", optimize=True)
            if len(buf.getvalue()) > 180 * 1024:
                buf = io.BytesIO()
                rgb.save(buf, format="JPEG", quality=82, optimize=True)
        else:
            im.convert("RGB").save(buf, format="JPEG", quality=78, optimize=True)
        buf.seek(0)
        return buf, out_w, out_h


def build_photo_catalog_slides(prs: Any, layout_map: dict[str, Any], manifest: dict[str, Any]) -> tuple[list[Any], int]:
    entries: list[dict[str, Any]] = []
    for group in ("editorial_backgrounds", "unsplash_reference", "collected_open_web"):
        for entry in manifest.get(group, []):
            entries.append({**entry, "_group": group})

    slides: list[Any] = []
    pages = _chunk(entries, 6)  # 3 cols x 2 rows
    cols, cw, ch, gx, gy = 3, 3.86, 2.14, 0.226, 0.18

    for p_idx, page in enumerate(pages, 1):
        subtopic = f"Fotos {p_idx}/{len(pages)}"
        title = f"Banco de imágenes abiertas ({p_idx}/{len(pages)}): [[{len(entries)} recursos]] con contexto"
        slide = add_kit_slide(prs, layout_map, "M10_Risk_Cards_Grid", "Kit", subtopic, title, accent="green")
        notes_lines = [
            f"BANCO DE IMÁGENES ({p_idx}/{len(pages)}) - ATRIBUCIÓN OBLIGATORIA:",
            "Recuerda copiar los créditos de abajo en las Notas del orador de la lámina donde uses cada foto.",
        ]
        for idx, entry in enumerate(page):
            ci, ri = idx % cols, idx // cols
            x = d.X0 + ci * (cw + gx)
            y = 2.06 + ri * (ch + gy)
            _card(slide, x, y, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.10)

            fx, fy, fw, fh = x + 0.09, y + 0.09, cw - 0.18, 1.32
            d.rect(slide, fx, fy, fw, fh, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.06)

            img_path = ROOT / entry["path"]
            buf, im_w, im_h = _prepare_catalog_image(img_path)
            pad_w, pad_h = fw - 0.08, fh - 0.08
            scale = min(pad_w / max(1, im_w), pad_h / max(1, im_h))
            draw_w, draw_h = im_w * scale, im_h * scale
            pic_x = fx + (fw - draw_w) / 2
            pic_y = fy + (fh - draw_h) / 2
            pic = slide.shapes.add_picture(buf, Inches(pic_x), Inches(pic_y), width=Inches(draw_w), height=Inches(draw_h))
            d.name(pic, f"Kit Photo|{entry['path']}")

            fname = truncate_text(Path(entry["path"]).name, 42)
            caption = truncate_text(entry.get("when_to_use", entry.get("topic", "")), 76)
            d.text(slide, x + 0.10, y + 1.44, cw - 0.20, 0.24, fname, 9.5, d.C["text_primary"], "semibold", wrap=False)
            d.text(slide, x + 0.10, y + 1.68, cw - 0.20, 0.42, caption, 9.0, d.C["text_secondary"], "regular")

            notes_lines.append(
                f"- Archivo: {entry['path']} | Tema: {entry.get('topic', '')} | "
                f"Cuándo usar: {entry.get('when_to_use', '')} | Autor: {entry.get('author', '')} | "
                f"Licencia: {entry.get('license', '')} | Fuente: {entry.get('source_url', '')}"
            )
        _set_slide_notes(slide, "\n".join(notes_lines))
        slides.append(slide)
    return slides, len(entries)


# ---------------------------------------------------------------------------
# Sección 8: Créditos y Licencias
# ---------------------------------------------------------------------------

def build_credits_slide(prs: Any, layout_map: dict[str, Any], counts: dict[str, int]) -> Any:
    slide = add_kit_slide(
        prs,
        layout_map,
        "M10_Risk_Cards_Grid",
        "Créditos",
        "Licencias",
        "Créditos, licencias abiertas y [[aviso de marca]] Google Cloud",
        accent="blue",
    )
    cards = [
        (
            "Licencia MIT (plantilla y código)",
            "blue",
            "Los scripts Python, esquemas JSON, prompts, documentación, fondos editoriales propios y arcos "
            "degradados originales se distribuyen bajo licencia MIT (archivo LICENSE del repositorio).",
        ),
        (
            "Aviso de marca Google Cloud",
            "red",
            "Plantilla comunitaria independiente, no oficial y sin respaldo de Google LLC. Coloca siempre tu marca "
            "primero. Los iconos GCP 2026 son marcas de Google LLC usados para referirse fielmente a sus servicios.",
        ),
        (
            "Tipografías y Material Symbols",
            "green",
            f"Plus Jakarta Sans, Roboto y Roboto Mono (12 fuentes estáticas bajo SIL OFL 1.1). "
            f"Los {counts['material_symbols']} Material Symbols Outlined vectoriales se distribuyen bajo licencia Apache 2.0.",
        ),
        (
            "Banco de imágenes abiertas",
            "yellow",
            f"Las {counts['photos']} imágenes incluyen 4 fondos MIT, 3 referencias Unsplash y {counts['photos'] - 7} recursos capturados y referencias "
            "(CC BY 4.0, CC0, Unsplash, Pixabay, NASA y referencias editoriales). Cada lámina con foto conserva su crédito en Notas.",
        ),
    ]
    cw, ch, gx, gy = 5.86, 2.08, 0.31, 0.24
    for idx, (ctitle, ccol, cbody) in enumerate(cards):
        ci, ri = idx % 2, idx // 2
        cx = d.X0 + ci * (cw + gx)
        cy = 2.08 + ri * (ch + gy)
        _card(slide, cx, cy, cw, ch, fill=d.C["bg_content"], border=d.C["border"], radius=0.12)
        d.rect(slide, cx + 0.16, cy + 0.18, 0.08, ch - 0.36, fill=d.C[ccol], radius=0.04)
        d.text(slide, cx + 0.38, cy + 0.20, cw - 0.56, 0.36, ctitle, 15, d.C["text_primary"], "semibold")
        d.text(slide, cx + 0.38, cy + 0.62, cw - 0.56, ch - 0.78, cbody, 12.5, d.C["text_secondary"], "regular", spacing=1.22)
    _set_slide_notes(
        slide,
        "CRÉDITOS COMPLETOS EN CREDITS.md:\n"
        "- Plantilla, scripts y degradados originales: Licencia MIT.\n"
        "- Google Cloud Product Icons (19 Core, 26 Categoría, 8 Legacy semánticos y 216 catalogados en docs/catalogo-iconos-legacy.md): Google LLC (cloud.google.com/icons).\n"
        "- Iconos complementarios de comunidad e identidad histórica (3 en assets/icons/community/): SVG Repo (https://www.svgrepo.com/).\n"
        "- Material Symbols Outlined: Google LLC, Apache License 2.0.\n"
        "- Tipografías Plus Jakarta Sans, Roboto y Roboto Mono: SIL Open Font License 1.1.\n"
        "- Imágenes abiertas: detalle completo de autor, licencia y URL en las notas de cada lámina del Banco de Imágenes y en CREDITS.md.",
    )
    return slide


# ---------------------------------------------------------------------------
# Ensamblado completo, reordenamiento de slides, numeración y secciones
# ---------------------------------------------------------------------------

def _update_footer_numbers(prs: Any) -> None:
    total = len(prs.slides)
    for idx, slide in enumerate(prs.slides, 1):
        label = f"{idx:02d} / {total:02d}"
        for shp in slide.shapes:
            if shp.name == "!!Footer number" and shp.has_text_frame:
                tf = shp.text_frame
                if tf.paragraphs and tf.paragraphs[0].runs:
                    tf.paragraphs[0].runs[0].text = label
                    for extra in tf.paragraphs[0].runs[1:]:
                        extra.text = ""
                else:
                    tf.text = label


def build_all_in_one_pptx(out_path: Path, version: str = "dev") -> dict[str, Any]:
    """Genera el PowerPoint único todo-en-uno y devuelve métricas verificadas."""
    spec = json.loads(TEMPLATE_SPEC_PATH.read_text(encoding="utf-8"))
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    ms_catalog = json.loads(MS_CATALOG_PATH.read_text(encoding="utf-8"))
    manifest = json.loads(PHOTOS_MANIFEST_PATH.read_text(encoding="utf-8"))

    prs = gl.render_deck(spec)
    layout_map = {lay.name: lay for lay in prs.slide_layouts}
    sld_id_lst = prs.slides._sldIdLst
    template_sld_ids = list(sld_id_lst)

    photo_total = sum(len(manifest.get(k, [])) for k in ("editorial_backgrounds", "unsplash_reference", "collected_open_web"))
    counts = {
        "core": len(catalog["core_icons"]),
        "category": len(catalog["category_icons"]),
        "legacy": len(catalog["legacy_semantic"]["icons"]),
        "community": len(catalog.get("community_icons", {}).get("icons", [])),
        "gcp_total": (
            len(catalog["core_icons"])
            + len(catalog["category_icons"])
            + len(catalog["legacy_semantic"]["icons"])
            + len(catalog.get("community_icons", {}).get("icons", []))
        ),
        "material_symbols": len(ms_catalog["bundled_icons"]),
        "photos": photo_total,
        "template_slides": len(template_sld_ids),
    }

    guide_slides = build_guide_slides(prs, layout_map, version, counts)
    color_type_slides = build_color_and_type_slides(prs, layout_map)
    comp_master_slides = build_component_and_master_slides(prs, layout_map)
    gcp_icon_slides = build_gcp_icon_slides(prs, layout_map, catalog)
    ms_slides = build_material_symbols_slides(prs, layout_map, ms_catalog)
    photo_slides, _ = build_photo_catalog_slides(prs, layout_map, manifest)
    credits_slide = build_credits_slide(prs, layout_map, counts)

    # Reordenar in-place: Kit (secciones 1..6) -> Plantilla Maestra (7) -> Créditos (8)
    all_current = list(sld_id_lst)
    kit_count = len(guide_slides) + len(color_type_slides) + len(comp_master_slides) + len(gcp_icon_slides) + len(ms_slides) + len(photo_slides)
    tpl_n = len(template_sld_ids)
    pre_ids = all_current[tpl_n : tpl_n + kit_count]
    post_ids = all_current[tpl_n + kit_count :]
    ordered_ids = pre_ids + template_sld_ids + post_ids
    for el in list(sld_id_lst):
        sld_id_lst.remove(el)
    for el in ordered_ids:
        sld_id_lst.append(el)

    _update_footer_numbers(prs)

    # Secciones nativas de PowerPoint para navegar fácilmente entre Kit y Plantilla
    sections: list[tuple[str, list[int]]] = []
    pos = 0
    for sec_name, count in (
        ("Kit: Guía y Reglas", len(guide_slides)),
        ("Kit: Colores y Tipografía", len(color_type_slides)),
        ("Kit: Componentes y Masters", len(comp_master_slides)),
        ("Kit: Iconos GCP 2026", len(gcp_icon_slides)),
        ("Kit: Material Symbols", len(ms_slides)),
        ("Kit: Banco de Imágenes", len(photo_slides)),
        ("Plantilla Maestra Ejecutiva", tpl_n),
        ("Créditos y Licencias", 1),
    ):
        sections.append((sec_name, list(range(pos, pos + count))))
        pos += count
    pm.add_native_sections(prs, sections)
    _ = credits_slide

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    size_mb = round(out_path.stat().st_size / (1024 * 1024), 2)
    return {
        "path": str(out_path),
        "slides": len(prs.slides),
        "size_mb": size_mb,
        "core_icons": counts["core"],
        "category_icons": counts["category"],
        "legacy_icons": counts["legacy"],
        "material_symbols": counts["material_symbols"],
        "photos": counts["photos"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera el archivo único gcp-kit-completo.pptx (sin .zip).")
    parser.add_argument("--version", default="v3.1.0", help="Etiqueta de versión (ej. v3.1.0).")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT, help="Ruta de salida del .pptx.")
    args = parser.parse_args()

    meta = build_all_in_one_pptx(args.output, version=args.version)
    print(
        f"Generado {meta['path']} ({meta['slides']} diapositivas, {meta['size_mb']} MB, "
        f"{meta['core_icons']}+{meta['category_icons']}+{meta['legacy_icons']} iconos GCP, "
        f"{meta['material_symbols']} Material Symbols, {meta['photos']} imágenes)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
