#!/usr/bin/env python3
"""Google Cloud Executive design system: tokens, text measurement and drawing primitives.

Every visual decision (colors, gradients, type scale, grid) comes from
brand-kit/brand-tokens.json -> "executive_design_system". Layouts live in
gcp_layouts.py and only call the primitives defined here.
"""

from __future__ import annotations

import colorsys
import io
import json
import math
import re
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable

from PIL import Image
from fontTools.ttLib import TTFont
from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "brand-kit" / "brand-tokens.json"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

TOKENS: dict[str, Any] = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
EDS: dict[str, Any] = TOKENS["executive_design_system"]

SLIDE_W = float(EDS["canvas"]["width_in"])
SLIDE_H = float(EDS["canvas"]["height_in"])
M_LEFT = float(EDS["canvas"]["margins_in"]["left"])
M_RIGHT = float(EDS["canvas"]["margins_in"]["right"])
M_TOP = float(EDS["canvas"]["margins_in"]["top"])
M_BOTTOM = float(EDS["canvas"]["margins_in"]["bottom"])
X0 = M_LEFT
X1 = SLIDE_W - M_RIGHT
CONTENT_W = X1 - X0
Y_TITLE = 0.98
Y_BODY = 2.18
Y_FOOTER = SLIDE_H - M_BOTTOM - 0.26
Y_BODY_END = Y_FOOTER - 0.22


def hex_to_rgb(value: str) -> RGBColor:
    clean = str(value).strip().lstrip("#")
    return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


C: dict[str, RGBColor] = {key: hex_to_rgb(val) for key, val in EDS["palette"].items()}
GRADIENTS: dict[str, dict[str, Any]] = EDS["gradients"]
TYPE_SCALE: dict[str, dict[str, Any]] = EDS["typography"]["scale"]

FONT_FILES = {
    "Plus Jakarta Sans": ROOT / "assets/fonts/plus-jakarta-sans/PlusJakartaSans-Regular.ttf",
    "Plus Jakarta Sans Medium": ROOT / "assets/fonts/plus-jakarta-sans/PlusJakartaSans-Medium.ttf",
    "Plus Jakarta Sans SemiBold": ROOT / "assets/fonts/plus-jakarta-sans/PlusJakartaSans-SemiBold.ttf",
    "Roboto": ROOT / "assets/fonts/roboto/Roboto-Regular.ttf",
    "Roboto Medium": ROOT / "assets/fonts/roboto/Roboto-Medium.ttf",
    "Roboto Mono": ROOT / "assets/fonts/roboto-mono/RobotoMono-Regular.ttf",
    "Roboto Mono Medium": ROOT / "assets/fonts/roboto-mono/RobotoMono-Medium.ttf",
}

_FONT_PROFILES = {
    "plus_jakarta_sans": {
        "regular": "Plus Jakarta Sans",
        "medium": "Plus Jakarta Sans Medium",
        "semibold": "Plus Jakarta Sans SemiBold",
    },
    "roboto": {"regular": "Roboto", "medium": "Roboto Medium", "semibold": "Roboto Medium"},
}
FONT: dict[str, str] = {**_FONT_PROFILES["plus_jakarta_sans"], "mono": "Roboto Mono", "mono_medium": "Roboto Mono Medium"}


def use_font_profile(profile: str) -> None:
    """Switch the sans family ('plus_jakarta_sans' default or the 'roboto' fallback)."""
    if profile not in _FONT_PROFILES:
        raise ValueError(f"Perfil tipografico desconocido: {profile}")
    FONT.update(_FONT_PROFILES[profile])


def theme_font() -> str:
    return FONT["regular"]


# ---------------------------------------------------------------------------
# Color helpers and WCAG contrast
# ---------------------------------------------------------------------------

def _rel_lum(color: RGBColor) -> float:
    def chan(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    return 0.2126 * chan(color[0]) + 0.7152 * chan(color[1]) + 0.0722 * chan(color[2])


def contrast(fg: RGBColor, bg: RGBColor) -> float:
    a, b = sorted((_rel_lum(fg), _rel_lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def is_large_text(size_pt: float, bold: bool) -> bool:
    return size_pt >= 18 or (bold and size_pt >= 14)


TEXT_SAFE = {
    "blue": "text_blue",
    "green": "text_green",
    "yellow": "text_amber",
    "red": "text_red",
}


def text_color(name: str, size_pt: float, bold: bool = False, on: str = "bg_content") -> RGBColor:
    """Return the accent color if it passes WCAG AA at this size, otherwise its darker text shade."""
    color = C[name]
    bg = C[on]
    needed = 3.0 if is_large_text(size_pt, bold) else 4.5
    if contrast(color, bg) >= needed:
        return color
    return C[TEXT_SAFE.get(name, "text_primary")]


def desaturate(color: RGBColor, amount: float = 0.6) -> RGBColor:
    h, l, s = colorsys.rgb_to_hls(color[0] / 255, color[1] / 255, color[2] / 255)
    r, g, b = colorsys.hls_to_rgb(h, min(1.0, l + (1 - l) * 0.15), s * (1 - amount))
    return RGBColor(round(r * 255), round(g * 255), round(b * 255))


def tint(color: RGBColor, amount: float) -> RGBColor:
    return RGBColor(*(round(c + (255 - c) * amount) for c in color))


# ---------------------------------------------------------------------------
# Text measurement with the real font files (fontTools)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _font_metrics(family: str) -> tuple[dict[int, int], float, int]:
    path = FONT_FILES.get(family) or FONT_FILES["Roboto"]
    font = TTFont(str(path), lazy=True)
    cmap = font.getBestCmap()
    hmtx = font["hmtx"].metrics
    widths = {cp: hmtx[name][0] for cp, name in cmap.items() if name in hmtx}
    avg = sum(widths.values()) / max(1, len(widths))
    return widths, avg, font["head"].unitsPerEm


MEASURE_SAFETY = 1.05  # PowerPoint wraps slightly earlier than the raw advance widths

UNICODE_REPLACEMENTS = str.maketrans({
    "\u00ad": "-",
    "\u2010": "-",
    "\u2011": "-",
    "\u2012": "-",
    "\u2015": "-",
    "\u2212": "-",
    "\u2000": " ",
    "\u2001": " ",
    "\u2002": " ",
    "\u2003": " ",
    "\u2004": " ",
    "\u2005": " ",
    "\u2006": " ",
    "\u2007": " ",
    "\u2008": " ",
    "\u2009": " ",
    "\u200a": " ",
    "\u202f": " ",
    "\u205f": " ",
    "\u3000": " ",
    "\u200b": "",
    "\u200c": "",
    "\u200d": "",
    "\u25a1": "",
    "\ufeff": "",
    "\ufffd": "",
})

UI_ARROW_RE = re.compile(r"(?<=\s)->(?=\s)|^->(?=\s)|(?<=\s)->$")


def sanitize_text(text: str) -> str:
    """Normalize problematic Unicode hyphens, exotic spaces and zero-width marks before PPTX layout/export."""
    return str(text).translate(UNICODE_REPLACEMENTS)


def normalize_ui_arrows(text: str) -> str:
    """Replace ASCII arrows with typographic arrows in prose and UI diagram strings."""
    return UI_ARROW_RE.sub("→", str(text))


def text_width_in(text: str, size_pt: float, family: str | None = None) -> float:
    text = sanitize_text(text)
    widths, avg, upm = _font_metrics(family or FONT["regular"])
    units = sum(widths.get(ord(ch), avg) for ch in text)
    return units / upm * size_pt / 72.0 * MEASURE_SAFETY


def wrap_lines(text: str, size_pt: float, width_in: float, family: str | None = None) -> list[str]:
    lines: list[str] = []
    cleaned = sanitize_text(strip_markup(text))
    for para in NUMBER_UNIT_RE.sub("\u00a0", cleaned).split("\n"):
        current = ""
        for word in para.split(" "):
            trial = f"{current} {word}".strip()
            if current and text_width_in(trial, size_pt, family) > width_in:
                lines.append(current)
                current = word
            else:
                current = trial
        lines.append(current)
    # A single word (or number joined to its unit by a no-break space) wider than the box
    # still wraps in PowerPoint, so count the extra lines it will take.
    out: list[str] = []
    for line in lines:
        out.append(line)
        extra = math.ceil(text_width_in(line, size_pt, family) / width_in) - 1 if width_in > 0 else 0
        out.extend([""] * max(0, extra))
    return out


def line_height_in(size_pt: float, spacing: float = 1.18) -> float:
    return size_pt * spacing / 72.0


def fit_size(text: str, width_in: float, height_in: float, sizes: Iterable[float], family: str | None = None, spacing: float = 1.18) -> float:
    """Largest size from `sizes` (descending) whose wrapped text fits the box."""
    sizes = list(sizes)
    for size in sizes:
        n = len(wrap_lines(text, size, width_in, family))
        if n * line_height_in(size, spacing) <= height_in + 1e-6:
            return size
    return sizes[-1]


# ---------------------------------------------------------------------------
# Emphasis markup for bicolor action titles: [[blue words]] and {{green words}}
# ---------------------------------------------------------------------------

NUMBER_UNIT_RE = re.compile(r"(?<=\d) (?=(?:%|h\b|ms\b|s\b|min\b|x\b))")
MARKUP_RE = re.compile(r"\[\[(.+?)\]\]|\{\{(.+?)\}\}")


def parse_markup(text: str) -> list[tuple[str, str | None]]:
    segments: list[tuple[str, str | None]] = []
    pos = 0
    for match in MARKUP_RE.finditer(text):
        if match.start() > pos:
            segments.append((text[pos : match.start()], None))
        if match.group(1) is not None:
            segments.append((match.group(1), "blue"))
        else:
            segments.append((match.group(2), "green"))
        pos = match.end()
    if pos < len(text):
        segments.append((text[pos:], None))
    return segments


def strip_markup(text: str) -> str:
    return MARKUP_RE.sub(lambda m: m.group(1) or m.group(2), str(text))


def emphasis_count(text: str) -> int:
    return len(MARKUP_RE.findall(str(text)))


# ---------------------------------------------------------------------------
# Shape primitives
# ---------------------------------------------------------------------------

def name(shape: Any, label: str) -> Any:
    shape.name = label
    return shape


def _no_line(shape: Any) -> None:
    shape.line.fill.background()


def clean_shape_style(shape: Any) -> None:
    """Remove theme <p:style> and set an empty <a:effectLst/> so PDF exporters never invent shadows or black fills."""
    el = shape._element
    style = el.find(qn("p:style"))
    if style is not None:
        el.remove(style)
    sp_pr = el.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        for old in sp_pr.findall(qn(tag)):
            sp_pr.remove(old)
    eff = etree.Element(qn("a:effectLst"))
    placed = False
    for tag in ("a:scene3d", "a:sp3d", "a:extLst"):
        sib = sp_pr.find(qn(tag))
        if sib is not None:
            sib.addprevious(eff)
            placed = True
            break
    if not placed:
        sp_pr.append(eff)


def rect(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor | None = None,
    line: RGBColor | None = None,
    line_pt: float = 1.0,
    radius: float = 0.0,
    shape_type: Any = None,
    dash: bool = False,
    label: str | None = None,
) -> Any:
    if shape_type is None:
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius > 0 and shape_type in (MSO_SHAPE.ROUNDED_RECTANGLE, MSO_SHAPE.ROUND_2_SAME_RECTANGLE):
        shp.adjustments[0] = min(0.5, radius / max(0.01, min(w, h)))
        if shape_type == MSO_SHAPE.ROUND_2_SAME_RECTANGLE and len(shp.adjustments) > 1:
            shp.adjustments[1] = 0.0
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        _no_line(shp)
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_pt)
        if dash:
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    shp.shadow.inherit = False
    clean_shape_style(shp)
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if label:
        name(shp, label)
    return shp


def _grad_fill_el(stops: list[str], angle_deg: float) -> etree._Element:
    grad = etree.Element(qn("a:gradFill"), rotWithShape="1")
    gs_lst = etree.SubElement(grad, qn("a:gsLst"))
    n = len(stops)
    for i, hex_value in enumerate(stops):
        gs = etree.SubElement(gs_lst, qn("a:gs"), pos=str(round(100000 * i / max(1, n - 1))))
        etree.SubElement(gs, qn("a:srgbClr"), val=hex_value.lstrip("#").upper())
    etree.SubElement(grad, qn("a:lin"), ang=str(int((angle_deg % 360) * 60000)), scaled="0")
    return grad


def gradient(token: str) -> tuple[list[str], float]:
    spec = GRADIENTS[token]
    return spec["stops"], float(spec.get("angle_deg", 0))


def set_gradient_fill(shape: Any, token: str, angle_deg: float | None = None) -> None:
    stops, angle = gradient(token)
    sp_pr = shape._element.spPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:pattFill", "a:blipFill"):
        for el in sp_pr.findall(qn(tag)):
            sp_pr.remove(el)
    grad = _grad_fill_el(stops, angle if angle_deg is None else angle_deg)
    geom = sp_pr.find(qn("a:prstGeom"))
    if geom is None:
        geom = sp_pr.find(qn("a:custGeom"))
    geom.addnext(grad)


def set_gradient_line(shape: Any, token: str, width_pt: float, angle_deg: float | None = None) -> None:
    stops, angle = gradient(token)
    sp_pr = shape._element.spPr
    for el in sp_pr.findall(qn("a:ln")):
        sp_pr.remove(el)
    ln = etree.SubElement(sp_pr, qn("a:ln"), w=str(int(Pt(width_pt))))
    ln.append(_grad_fill_el(stops, angle if angle_deg is None else angle_deg))
    # a:ln must come right after the fill and before a:effectLst / a:scene3d.
    for tag in ("a:effectLst", "a:effectDag", "a:scene3d", "a:sp3d", "a:extLst"):
        sib = sp_pr.find(qn(tag))
        if sib is not None:
            sib.addprevious(ln)
            break


def line(
    slide: Any,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: RGBColor,
    width_pt: float = 1.0,
    dash: bool = False,
    arrow: bool = False,
    label: str | None = None,
) -> Any:
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width_pt)
    if dash:
        conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if arrow:
        ln = conn.line._get_or_add_ln()
        etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    sp_pr = conn._element.spPr
    if not any(sp_pr.find(qn(t)) is not None for t in ("a:noFill", "a:solidFill", "a:gradFill", "a:pattFill", "a:blipFill")):
        ln_el = sp_pr.find(qn("a:ln"))
        nf = etree.Element(qn("a:noFill"))
        if ln_el is not None:
            ln_el.addprevious(nf)
        else:
            sp_pr.append(nf)
    clean_shape_style(conn)
    if label:
        name(conn, label)
    return conn


def _style_run(run: Any, size: float, color: RGBColor, family: str, bold: bool = False) -> None:
    run.font.name = family
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def _set_line_spacing(paragraph: Any, size: float, spacing: float) -> None:
    paragraph.line_spacing = Pt(round(size * spacing, 1))


def fill_text(
    tf: Any,
    text: str | list[str],
    size: float,
    color: RGBColor,
    weight: str = "regular",
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    spacing: float = 1.18,
    para_gap_pt: float = 6.0,
    markup: bool = False,
    emphasis_on: str = "bg_content",
    wrap: bool = True,
    accent: str = "blue",
) -> None:
    """Write one or more paragraphs into a text frame, with optional [[accent]]/{{green}} emphasis."""
    tf.clear()
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    family = FONT.get(weight, weight)
    paras = text if isinstance(text, list) else [text]
    for idx, para in enumerate(paras):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        _set_line_spacing(p, size, spacing)
        p.space_after = Pt(para_gap_pt if idx < len(paras) - 1 else 0)
        para = NUMBER_UNIT_RE.sub("\u00a0", sanitize_text(para))
        segments = parse_markup(para) if markup else [(para, None)]
        for seg_text, emph in segments:
            run = p.add_run()
            run.text = seg_text
            emph_name = accent if emph == "blue" else emph
            seg_color = color if emph is None else text_color(emph_name, size, weight != "regular", emphasis_on)
            if emph is not None and emphasis_on == "bg_cover":
                seg_color = C["blue_light"] if emph == "blue" else C["green_light"]
            _style_run(run, size, seg_color, family)


def text(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    content: str | list[str],
    size: float = 14,
    color: RGBColor | None = None,
    weight: str = "regular",
    align: PP_ALIGN = PP_ALIGN.LEFT,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    spacing: float = 1.18,
    para_gap_pt: float = 6.0,
    markup: bool = False,
    emphasis_on: str = "bg_content",
    label: str | None = None,
    wrap: bool = True,
) -> Any:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_text(
        box.text_frame,
        content,
        size,
        color if color is not None else C["text_primary"],
        weight,
        align,
        anchor,
        spacing,
        para_gap_pt,
        markup,
        emphasis_on,
        wrap,
    )
    if label:
        name(box, label)
    return box


def shape_text(shape: Any, content: str, size: float, color: RGBColor, weight: str = "medium", align: PP_ALIGN = PP_ALIGN.CENTER, inset: float = 0.08) -> None:
    tf = shape.text_frame
    fill_text(tf, content, size, color, weight, align, MSO_ANCHOR.MIDDLE, spacing=1.0, wrap=False)
    tf.margin_left = tf.margin_right = Inches(inset)


@lru_cache(maxsize=None)
def _flattened_png_bytes(path_str: str, rgb_tuple: tuple[int, int, int]) -> bytes | None:
    """Flatten RGBA or palette-transparent PNGs onto rgb_tuple so PDF exporters never render solid black."""
    with Image.open(path_str) as im:
        has_alpha = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
        if not has_alpha:
            return None
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", rgba.size, rgb_tuple)
        bg.paste(rgba, mask=rgba.split()[3])
        buf = io.BytesIO()
        bg.save(buf, format="PNG")
        return buf.getvalue()


def picture(
    slide: Any,
    path: Path,
    x: float,
    y: float,
    size: float,
    label: str | None = None,
    bg_rgb: RGBColor | None = None,
) -> Any:
    bg = bg_rgb if bg_rgb is not None else C["bg_content"]
    raw = _flattened_png_bytes(str(path), (int(bg[0]), int(bg[1]), int(bg[2])))
    source: Any = io.BytesIO(raw) if raw is not None else str(path)
    pic = slide.shapes.add_picture(source, Inches(x), Inches(y), width=Inches(size), height=Inches(size))
    if label:
        name(pic, label)
    return pic


# ---------------------------------------------------------------------------
# Composite components
# ---------------------------------------------------------------------------

PILL_H = 0.32


def pill_width(label: str, size: float = 10.5, weight: str = "medium", pad: float = 0.16) -> float:
    return text_width_in(label, size, FONT.get(weight, weight)) + 2 * pad


def pill(
    slide: Any,
    x: float,
    y: float,
    label: str,
    fill: RGBColor | None,
    text_rgb: RGBColor,
    border: RGBColor | None = None,
    border_pt: float = 1.0,
    size: float = 10.5,
    h: float = PILL_H,
    w: float | None = None,
    label_name: str | None = None,
) -> Any:
    width = w if w is not None else pill_width(label, size)
    shp = rect(slide, x, y, width, h, fill=fill, line=border, line_pt=border_pt, radius=h / 2)
    shape_text(shp, label, size, text_rgb, "medium", inset=0.10)
    if label_name:
        name(shp, label_name)
    return shp


def context_pill(slide: Any, section: str, subtopic: str, accent: str = "blue") -> list[Any]:
    """Single clean context pill: solid left half (section) and white right half (subtopic)."""
    color = C[TEXT_SAFE.get(accent, accent)]
    size = float(TYPE_SCALE["label.pill"]["size_pt"])
    left_w = pill_width(section, size, pad=0.18)
    right_w = pill_width(subtopic, size, pad=0.18) if subtopic else 0.0
    total = left_w + right_w
    outer = rect(slide, X0, M_TOP, total, PILL_H, fill=C["bg_content"], line=color, line_pt=1.5, radius=PILL_H / 2, label="!!Context pill")
    inner = rect(slide, X0, M_TOP, left_w + PILL_H / 2 if subtopic else total, PILL_H, fill=color, line=color, line_pt=1.5, radius=PILL_H / 2, label="!!Context pill section")
    on_color = C["text_inverse"] if contrast(C["text_inverse"], color) >= 3.0 else C["text_primary"]
    shapes = [outer, inner]
    t1 = text(slide, X0, M_TOP, left_w, PILL_H, section, size, on_color, "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Context section text", wrap=False)
    shapes.append(t1)
    if subtopic:
        t2 = text(slide, X0 + left_w + 0.06, M_TOP, right_w, PILL_H, subtopic, size, C["text_primary"], "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Context subtopic text", wrap=False)
        shapes.append(t2)
    return shapes


def link_button(
    slide: Any,
    right_x: float,
    label: str,
    target: Any,
    primary: bool = False,
    y: float = M_TOP,
    return_pair: bool = False,
) -> tuple[Any, float]:
    """Right-aligned pill button that jumps to `target`. Separates visual label from hit-target so PDF export never duplicates text."""
    size = float(TYPE_SCALE["label.pill"]["size_pt"])
    w = pill_width(label, size, pad=0.16)
    x = right_x - w
    if primary:
        vis = pill(slide, x, y, label, C["text_blue"], C["text_inverse"], C["text_blue"], 1.0, size, w=w)
    else:
        vis = pill(slide, x, y, label, C["bg_content"], C["text_blue"], C["border"], 1.0, size, w=w)
    name(vis, f"Link visual {label}")
    hit = rect(slide, x, y, w, PILL_H, fill=None, line=None, radius=PILL_H / 2, label=f"Link {label}")
    hit.click_action.target_slide = target
    return ((vis, hit), x) if return_pair else (hit, x)


def footer(slide: Any, brand: str, number: str, dark: bool = False) -> list[Any]:
    size = float(TYPE_SCALE["meta.footer"]["size_pt"])
    col = C["text_on_dark_muted"] if dark else C["text_secondary"]
    left = text(slide, X0, Y_FOOTER, 8.0, 0.26, brand, size, col, "regular", anchor=MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Footer brand", wrap=False)
    right = text(slide, X1 - 1.5, Y_FOOTER, 1.5, 0.26, number, size, col, "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Footer number", wrap=False)
    return [left, right]


def chip_colors(color_name: str, size: float) -> tuple[RGBColor, RGBColor]:
    """(fill, text) for a filled label that keeps WCAG AA: yellow takes dark text, other accents darken."""
    need = 3.0 if is_large_text(size, False) else 4.5
    fill = C[color_name]
    if color_name == "yellow" or contrast(C["text_primary"], fill) >= need and contrast(C["text_inverse"], fill) < 3.0:
        return fill, C["text_primary"]
    if contrast(C["text_inverse"], fill) >= need:
        return fill, C["text_inverse"]
    return C[TEXT_SAFE.get(color_name, "text_primary")], C["text_inverse"]


def number_chip(slide: Any, x: float, y: float, d: float, label: str, color_name: str, size: float = 13) -> Any:
    fill, fg = chip_colors(color_name, size)
    chip = rect(slide, x, y, d, d, fill=fill, shape_type=MSO_SHAPE.OVAL)
    shape_text(chip, label, size, fg, "semibold", inset=0.0)
    return chip


def set_notes(slide: Any, notes: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes


# ---------------------------------------------------------------------------
# Original decorative graphics: gradient arc bands clipped to the slide edge
# ---------------------------------------------------------------------------

def _clip_polygon(points: list[tuple[float, float]], xmin: float, ymin: float, xmax: float, ymax: float) -> list[tuple[float, float]]:
    def clip(pts, inside, intersect):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(intersect(prev, cur))
        return out

    def ix(x):
        return lambda p, q: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))

    def iy(y):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]), y)

    pts = points
    for inside, inter in (
        (lambda p: p[0] >= xmin, ix(xmin)),
        (lambda p: p[0] <= xmax, ix(xmax)),
        (lambda p: p[1] >= ymin, iy(ymin)),
        (lambda p: p[1] <= ymax, iy(ymax)),
    ):
        if not pts:
            break
        pts = clip(pts, inside, inter)
    return pts


def arc_band(
    slide: Any,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    a0_deg: float,
    a1_deg: float,
    token: str,
    angle_deg: float | None = None,
    clip: tuple[float, float, float, float] | None = None,
    label: str = "Deco arc",
) -> Any | None:
    """Vector annulus sector with a gradient fill, clipped to the slide so it bleeds cleanly off the edge."""
    steps = 96
    outer = [
        (cx + r_outer * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)), cy - r_outer * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)))
        for i in range(steps + 1)
    ]
    inner = [
        (cx + r_inner * math.cos(math.radians(a1_deg - (a1_deg - a0_deg) * i / steps)), cy - r_inner * math.sin(math.radians(a1_deg - (a1_deg - a0_deg) * i / steps)))
        for i in range(steps + 1)
    ]
    box = clip or (0.0, 0.0, SLIDE_W, SLIDE_H)
    pts = _clip_polygon(outer + inner, *box)
    if len(pts) < 3:
        return None
    emu = [(int(Inches(px)), int(Inches(py))) for px, py in pts]
    builder = slide.shapes.build_freeform(emu[0][0], emu[0][1], scale=1.0)
    builder.add_line_segments(emu[1:], close=True)
    shp = builder.convert_to_shape()
    _no_line(shp)
    set_gradient_fill(shp, token, angle_deg)
    shp.shadow.inherit = False
    return name(shp, label)


def cover_decoration(slide: Any, dark: bool) -> list[Any]:
    """Original keynote-style arcs (grad.next.warm + grad.gcp.blue) bleeding off the right edge."""
    shapes = []
    cx, cy = SLIDE_W + 0.9, SLIDE_H + 0.6
    clip = (0.0, 0.0, SLIDE_W, SLIDE_H)
    bands = [
        (5.9, 5.3, 96, 178, "grad.next.warm", 300),
        (4.85, 4.4, 100, 176, "grad.gcp.blue", 270),
        (3.85, 3.55, 104, 174, "grad.next.warm", 20),
    ]
    for i, (ro, ri, a0, a1, tok, ang) in enumerate(bands):
        shp = arc_band(slide, cx, cy, ro, ri, a0, a1, tok, ang, clip, label=f"!!Deco arc {i + 1}")
        if shp is not None:
            shapes.append(shp)
    return shapes


def section_decoration(slide: Any) -> list[Any]:
    """Arcs bleed off the top and right edges and end with a radial cut above the footer."""
    shapes = []
    cx, cy = SLIDE_W + 0.95, 2.95
    bands = [
        (3.75, 3.2, 92, 250, "grad.next.warm", 270),
        (2.95, 2.62, 96, 246, "grad.gcp.blue", 270),
        (2.25, 2.08, 100, 242, "grad.gcp.border", 0),
    ]
    for i, (ro, ri, a0, a1, tok, ang) in enumerate(bands):
        shp = arc_band(slide, cx, cy, ro, ri, a0, a1, tok, ang, None, label=f"!!Deco arc {i + 1}")
        if shp is not None:
            shapes.append(shp)
    return shapes


def clone_shape(src_shape: Any, dst_slide_or_layout: Any) -> None:
    dst_slide_or_layout.shapes._spTree.append(deepcopy(src_shape._element))
