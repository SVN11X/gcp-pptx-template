#!/usr/bin/env python3
"""UX linter for decks built with the Google Cloud Executive design system.

Usage:
    python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx
    python scripts/ux_lint.py ai/mi-presentacion.json      (renders it first)

Rules (errors fail with exit code 1, warnings are printed only):
  R1 chapters      chapters, section breaks and agenda must match one to one, no cross numbering.
  R2 footnotes     each term is defined once, at the foot of the slide where it first appears (no glossary slide).
  R3 acronyms      every acronym is explained (footnote or in-place tile) on the slide where it first appears.
                   Code, commands and their output are literal text and are not scanned.
  R4 density       titles <= 14 words, body <= 65 words (main), <= 85 (annex) or <= 130 (quiz, not counting
                   the exam text kept verbatim), <= 4 cards per row.
  R5 icons         no undeclared mix of core (4 colors) and legacy (mono) icons inside one card group.
  R6 links         internal links must target an existing slide; no generic "Volver" or last-viewed jumps.
  R7 money         payback or ROI claims need a declared initial investment; numeric columns need numbers.
  R8 contrast      WCAG AA contrast for every text run, never under 9 pt, body text >= 12 pt.
  R9 credits       credits never sit on a slide: the closing slide notes list exactly the fonts and icon
                   sets used, and the notes of every slide with a photo carry its author, license and source.
  R10 animation    each effect on a shape has its own build group, steps meant to play on their own never wait
                   for a click, and a quiz shows every option before the first click and its answer mark only after.
  R11 one line     text that does not wrap fits its box, no word is wider than its box, and a footnote fits in
                   2 lines without covering content.
  R12 learning steps  code highlights never show together, and each flow step, tree edge, code highlight, bug step,
                   terminal command, instance bar, question clue, matrix cell, order number, myth label, image layer,
                   pipeline stage, duel phase, container state, IAM level, traffic step, prompt scenario, model verdict,
                   agent piece, reconciliation event, label selector, rollout row, detective clue or
                   challenge hint waits for its own click, later than the step before it.
  R13 step markers  an arrow is longer than its step marker and the marker does not cover it. The number sits in a
                   circle of its own, never inside the arrow tip, and every tip keeps 0.06 in from the card it points to.
  R14 connectors   two flow arrows or tree edges of different hops never touch or overlap. Arrows of the same color never meet,
                   and arrows of different colors may cross at one point.
  R15 tree labels  a decision tree label stays at least 0.08 in from every box.
  R16 static view  no two texts overlap when every shape shows at once, as in a PDF export or a printout.
  R17 card geometry no thin straight bar protruding over a rounded card corner and no identical repeated labels inside a card.
  R18 covered text no painted line of text runs under an opaque shape (solid fill without transparency, or a picture)
                   drawn after it, because a PDF export or a printout hides that line.
  W1 overflow      estimated text height larger than its box (warning).
  W2 whitespace    estimated ink coverage leaves < 30 % (content) or < 50 % (cover, section) free (warning).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.enum.action import PP_ACTION
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gcp_design as d  # noqa: E402

LIMITS = d.EDS["density_limits"]
COMMON_ACRONYMS = {
    "USD", "IA", "API", "APIs", "Q&A", "TI", "ERP", "CSV", "SQL", "VM", "VMs", "IP", "PDF", "URL", "ML", "CLI",
    "SO", "BD", "TLS", "HTTP", "JSON", "SaaS", "PaaS", "IaaS", "ID", "BI", "IoT", "MySQL", "NoSQL",
}
LABEL_SHAPES = ("Badge ", "Horizon ", "Week ", "Index code ", "Cover pill", "Credits line", "Origin portrait")
CATALOG_PATH = d.ROOT / "assets" / "icons" / "catalog.json"


def _product_names() -> re.Pattern[str]:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    names: set[str] = set()
    for item in cat["core_icons"] + cat["category_icons"]:
        names.add(item["name"])
        names.update(item.get("aliases", []))
    for svc in cat["services"] + cat["starter_pack"]:
        names.add(re.sub(r"\s*\(.*?\)", "", svc["service"]).strip())
    names = {n for n in names if len(n) > 3 and " " in n}
    return re.compile("|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)))


PRODUCT_RE = _product_names()
CARD_PREFIXES = ("Card ", "Pillar ", "Index card ", "Zone ", "Decision ")
PAYBACK_RE = re.compile(r"\b(payback|roi|amortiza\w*|se recupera en|recupera la inversi[oó]n en|retorno de la inversi[oó]n)\b", re.IGNORECASE)
NUMERIC_HEADER_RE = re.compile(r"(descuento|costo|precio|ahorro|usd|%|monto|tarifa)", re.IGNORECASE)
CROSS_NUM_RE = re.compile(r"CAP[IÍ]TULO\s+\d+\s+DE\s+\d+|CAP[IÍ]TULO\s+0\d", re.IGNORECASE)
WORD_RE = re.compile(r"[0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñ]")
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
FOOTNOTE_NEIGHBORS = ("!!Footer", "!!Background", "!!Context", "!!Title")
QUIZ_SOURCE = "!!Quiz source"  # exam text kept verbatim in its original language: no density, term or acronym rules
NON_BODY_PREFIXES = ("!!Title", "!!Context", "!!Footer", "!!Chapter", "!!Badge", "Link ", "Credits line", "Cover pill", "Term footnote", "Terminal code", "Photo credit", "Section ", "Tile ")
FONT_ROOTS = ("Plus Jakarta Sans", "Roboto Mono", "Roboto")
ICON_SET_LABELS = {"core-4c": "Core 2026", "category-2c": "Categoría 2026", "legacy-mono": "Legacy aprobados", "community-svgrepo": "SVG Repo"}


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def err(self, rule: str, where: str, msg: str) -> None:
        self.errors.append(f"[{rule}] {where}: {msg}")

    def warn(self, rule: str, where: str, msg: str) -> None:
        self.warnings.append(f"[{rule}] {where}: {msg}")


def words(text: str) -> int:
    return sum(1 for tok in text.split() if WORD_RE.search(tok))


def _is_acronym(tok: str) -> bool:
    upper = sum(1 for ch in tok if ch.isupper())
    return 2 <= len(tok) <= 6 and upper >= 2 and upper / len(tok) >= 0.6 and not re.fullmatch(r"R\d+|M\d+", tok)


def acronyms(text: str) -> set[str]:
    """Acronyms outside official product names and outside SHOUTED labels (two or more capitalized words in a row)."""
    found = set()
    for line in PRODUCT_RE.sub(" ", text).split("\n"):
        toks = re.findall(r"[A-Za-zÁÉÍÓÚÑ0-9&]+", line)
        caps = [(t.isupper() and len(t) > 1) or t.isdigit() for t in toks]
        for i, tok in enumerate(toks):
            shouted = caps[i] and ((i > 0 and caps[i - 1]) or (i + 1 < len(toks) and caps[i + 1]))
            if _is_acronym(tok) and not shouted:
                found.add(tok)
    return found


class SlideInfo:
    def __init__(self, idx: int, slide: Any):
        self.idx = idx
        self.slide = slide
        self.layout = slide.slide_layout.name
        self.section = ""
        self.subtopic = ""
        for shp in slide.shapes:
            if shp.name == "!!Context section text":
                self.section = shp.text_frame.text.strip()
            elif shp.name == "!!Context subtopic text":
                self.subtopic = shp.text_frame.text.strip()
        self.annex = self.section == "Anexo"
        self.quiz = any(shp.name.startswith(QUIZ_SOURCE) for shp in slide.shapes)
        self.is_glossary = False
        self.kind = "cover" if self.layout == "M01_Cover_Dark" else "section" if self.layout == "M02_Section_Break" else "content"
        title = slide.shapes.title
        self.title = title.text_frame.text.strip() if title is not None else ""
        self.where = f"lámina {idx}"

    def texts(self, body_only: bool = False) -> list[tuple[Any, str]]:
        out = []
        for shp in self.slide.shapes:
            if not shp.has_text_frame:
                continue
            if body_only and shp.name.startswith(NON_BODY_PREFIXES):
                continue
            t = shp.text_frame.text.strip()
            if t:
                out.append((shp, t))
        return out

    def visible(self) -> str:
        return "\n".join(t for s, t in self.texts() if not s.name.startswith("Link "))

    def content_text(self) -> str:
        """Visible text without footnotes, footer, credits and buttons: where terms really appear."""
        skip = ("Link ", "Term footnote", "!!Footer", "Credits line", "Photo credit", QUIZ_SOURCE)
        return "\n".join(t for s, t in self.texts() if not s.name.startswith(skip))

    def footnote_terms(self) -> list[str]:
        terms = []
        for shp in self.slide.shapes:
            if shp.name == "Term footnote":
                for p in shp.text_frame.paragraphs:
                    for r in p.runs:
                        if r.text.endswith(": ") and r.font.name and "SemiBold" in r.font.name:
                            terms.append(r.text[:-2].strip())
        return terms

    def inplace_terms(self) -> list[str]:
        return [shp.name.split("|", 1)[1] for shp in self.slide.shapes if shp.name.startswith("Defined|")]

    def links(self) -> list[tuple[Any, Any]]:
        out = []
        for shp in self.slide.shapes:
            try:
                ca = shp.click_action
            except Exception:
                continue
            if ca.action != PP_ACTION.NONE:
                out.append((shp, ca))
        return out


def _bbox(shp: Any) -> tuple[float, float, float, float]:
    return (shp.left / 914400, shp.top / 914400, (shp.left + shp.width) / 914400, (shp.top + shp.height) / 914400)


def _solid_fill_hex(shp: Any) -> list[str]:
    sp_pr = shp._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}spPr")
    if sp_pr is None:
        return []
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    solid = sp_pr.find(f"{ns}solidFill/{ns}srgbClr")
    if solid is not None:
        return [solid.get("val")]
    grad = sp_pr.findall(f"{ns}gradFill/{ns}gsLst/{ns}gs/{ns}srgbClr")
    return [g.get("val") for g in grad]


def _slide_bg(info: SlideInfo) -> str:
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for el in (info.slide._element, info.slide.slide_layout._element):
        clr = el.find(f".//{{http://schemas.openxmlformats.org/presentationml/2006/main}}bg//{ns}srgbClr")
        if clr is not None:
            return clr.get("val")
    return "FFFFFF"


def _backgrounds_under(info: SlideInfo, target: Any) -> list[str]:
    tx = _bbox(target)
    cx, cy = (tx[0] + tx[2]) / 2, (tx[1] + tx[3]) / 2
    found: list[str] = [_slide_bg(info)]
    for shp in info.slide.shapes:
        if shp.shape_id == target.shape_id:
            fills = _solid_fill_hex(shp)
            if fills:
                found = fills
            break
        if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
            continue
        b = _bbox(shp)
        if b[0] <= cx <= b[2] and b[1] <= cy <= b[3]:
            fills = _solid_fill_hex(shp)
            if fills:
                found = fills
    return found


def _rgb(hex_value: str) -> Any:
    return d.hex_to_rgb(hex_value)


def check_contrast_and_size(info: SlideInfo, rep: Report) -> None:
    for shp, text in info.texts():
        bgs = None
        body_words = words(text)
        for p in shp.text_frame.paragraphs:
            for r in p.runs:
                if not r.text.strip() or r.font.size is None:
                    continue
                size = r.font.size.pt
                if size < 9.0:
                    rep.err("R8", info.where, f"texto de {size:.1f} pt (< 9 pt): '{r.text.strip()[:30]}'")
                if size < 12.0 and body_words >= 6 and not shp.name.startswith(NON_BODY_PREFIXES) and info.kind == "content":
                    rep.err("R8", info.where, f"texto de cuerpo de {size:.1f} pt (< 12 pt): '{text[:40]}'")
                try:
                    fg = r.font.color.rgb
                except AttributeError:
                    continue
                if fg is None:
                    continue
                if bgs is None:
                    bgs = _backgrounds_under(info, shp)
                family = r.font.name or ""
                bold = bool(r.font.bold) or "Bold" in family
                large = size >= 18 or (bold and size >= 14)
                need = 3.0 if large else 4.5
                worst = min(d.contrast(fg, _rgb(b)) for b in bgs)
                if worst + 1e-6 < need:
                    rep.err("R8", info.where, f"contraste {worst:.2f}:1 < {need}:1 para '{r.text.strip()[:30]}' (#{fg} sobre #{bgs[0]})")


def check_density(info: SlideInfo, rep: Report) -> None:
    if info.kind != "content":
        return
    tw = words(info.title)
    if tw > LIMITS["title_words"]:
        rep.err("R4", info.where, f"titular de {tw} palabras (máximo {LIMITS['title_words']}): '{info.title[:60]}'")
    if info.is_glossary:
        return
    body = sum(words(t) for s, t in info.texts(body_only=True) if not s.name.startswith(QUIZ_SOURCE))
    limit = LIMITS["body_words_quiz"] if info.quiz else LIMITS["body_words_backup"] if info.annex else LIMITS["body_words_main"]
    if body > limit:
        kind = "quiz" if info.quiz else "respaldo" if info.annex else "lámina principal"
        rep.err("R4", info.where, f"cuerpo de {body} palabras (máximo {limit} en {kind})")
    rows: dict[int, int] = {}
    for shp in info.slide.shapes:
        if shp.name.startswith(CARD_PREFIXES):
            key = round(shp.top / 914400 * 4)
            rows[key] = rows.get(key, 0) + 1
    for count in rows.values():
        if count > LIMITS["cards_per_row"]:
            rep.err("R4", info.where, f"{count} tarjetas en una fila (máximo {LIMITS['cards_per_row']})")


def check_icons(info: SlideInfo, rep: Report) -> None:
    groups: dict[str, set[str]] = {}
    for shp in info.slide.shapes:
        if shp.name.startswith("Icon|"):
            _, style, group, _icon = (shp.name.split("|") + ["", "", "", ""])[:4]
            groups.setdefault(group, set()).add(style)
    for group, styles in groups.items():
        if "core-4c" in styles and "legacy-mono" in styles:
            rep.err("R5", info.where, f"el grupo '{group}' mezcla iconos core (4 colores) y legacy (monocromo)")


def check_money(info: SlideInfo, rep: Report, deck_has_investment: bool) -> None:
    text = info.visible()
    names = {s.name for s in info.slide.shapes}
    if PAYBACK_RE.search(text):
        local = re.search(r"inversi[oó]n[^\n]{0,40}\d", text, re.IGNORECASE) or "Initial investment" in names
        if info.layout == "M08_Financial_Chart" and "Initial investment" not in names:
            rep.err("R7", info.where, "el caso financiero promete payback sin mostrar la inversión inicial")
        elif not local and not deck_has_investment:
            rep.err("R7", info.where, "promete payback o ROI pero ninguna lámina declara la inversión inicial")
    headers = {s.name.split()[-1]: s.text_frame.text for s in info.slide.shapes if s.name.startswith("Header c")}
    for col, head in headers.items():
        if not NUMERIC_HEADER_RE.search(head):
            continue
        cells = [s.text_frame.text for s in info.slide.shapes if s.name.startswith("Cell ") and s.name.endswith(f" {col}")]
        qualitative = [c for c in cells if not re.search(r"\d", c)]
        if qualitative:
            rep.err("R7", info.where, f"la columna numérica '{head}' tiene texto cualitativo: {qualitative}")


def _text_h(shp: Any) -> float:
    """Estimated height of the text inside a shape, wrapping to its width unless it does not wrap."""
    tf = shp.text_frame
    w = shp.width / 914400
    total = 0.0
    for p in tf.paragraphs:
        run = next((r for r in p.runs if r.font.size), None)
        if run is None:
            continue
        size = run.font.size.pt
        ls = p.line_spacing
        spacing = ls if isinstance(ls, float) else (ls.pt / size if ls is not None and hasattr(ls, "pt") else 1.18)
        fam = run.font.name or d.FONT["regular"]
        lines = len(d.wrap_lines(p.text, size, w, fam)) if tf.word_wrap is not False else 1
        total += lines * d.line_height_in(size, spacing)
        total += (p.space_after.pt / 72) if p.space_after is not None else 0
    return total


def _ink_box(shp: Any, exact: bool = False) -> tuple[float, float, float, float]:
    """Box of what a plain text box really paints: its text, not the empty room below it.
    With exact, a filled or outlined shape also gives its text box, inside its margins, instead of its whole box."""
    box = _bbox(shp)
    if not shp.has_text_frame or not shp.text_frame.text.strip():
        return box
    if not exact:
        if _solid_fill_hex(shp):
            return box
        try:
            if shp.line.fill.type is not None:
                return box
        except (AttributeError, TypeError):
            pass
    h = _text_h(shp)
    x0, y0, x1, y1 = box
    if exact:
        y0 += (shp.text_frame.margin_top or 0) / 914400
        y1 -= (shp.text_frame.margin_bottom or 0) / 914400
    anchor = shp.text_frame.vertical_anchor
    top = (y0 + y1 - h) / 2 if anchor == MSO_ANCHOR.MIDDLE else y1 - h if anchor == MSO_ANCHOR.BOTTOM else y0
    return x0, top, x1, top + h


def check_overflow(info: SlideInfo, rep: Report) -> None:
    for shp, text in info.texts():
        if not shp.text_frame.word_wrap:
            continue
        h = shp.height / 914400
        total = _text_h(shp)
        if total > h + 0.12:
            rep.warn("W1", info.where, f"el texto ocupa {total:.2f} in en una caja de {h:.2f} in: '{text[:40]}'")


def timeline(slide: Any) -> tuple[dict[int, int], list[str]]:
    """Read the click at which each animated shape appears (0 means before the first click), the way
    PowerPoint plays the timing, plus what PowerPoint would play differently from what the builder meant."""
    appear: dict[int, int] = {}
    problems: list[str] = []
    timing = slide._element.find(f"{{{P_NS}}}timing")
    seq = timing.find(f".//{{{P_NS}}}cTn[@nodeType='mainSeq']") if timing is not None else None
    if seq is None:
        return appear, problems
    seen: set[tuple[str, str]] = set()
    click = 0
    for pos, group in enumerate(seq.findall(f"{{{P_NS}}}childTnLst/{{{P_NS}}}par/{{{P_NS}}}cTn")):
        opening = group.find(f"{{{P_NS}}}stCondLst/{{{P_NS}}}cond[@evt='onBegin']") is not None
        if opening and pos:
            problems.append("un paso automático quedó en un grupo propio y PowerPoint lo hace esperar un clic")
        if not opening:
            click += 1
        for eff in group.iter(f"{{{P_NS}}}cTn"):
            if not eff.get("presetClass"):
                continue
            spid = eff.find(f".//{{{P_NS}}}spTgt").get("spid")
            key = (spid, eff.get("grpId", "0"))
            if key in seen:
                problems.append(f"la forma {spid} repite el grupo de animación {key[1]}: PowerPoint la muestra desde el inicio")
            seen.add(key)
            if eff.get("presetClass") == "entr":
                appear.setdefault(int(spid), click)
    return appear, problems


def disappear(slide: Any) -> dict[int, int]:
    """Read the click at which each animated shape leaves (0 means before the first click), the way
    PowerPoint plays the timing."""
    gone: dict[int, int] = {}
    timing = slide._element.find(f"{{{P_NS}}}timing")
    seq = timing.find(f".//{{{P_NS}}}cTn[@nodeType='mainSeq']") if timing is not None else None
    if seq is None:
        return gone
    click = 0
    for group in seq.findall(f"{{{P_NS}}}childTnLst/{{{P_NS}}}par/{{{P_NS}}}cTn"):
        opening = group.find(f"{{{P_NS}}}stCondLst/{{{P_NS}}}cond[@evt='onBegin']") is not None
        if not opening:
            click += 1
        for eff in group.iter(f"{{{P_NS}}}cTn"):
            if eff.get("presetClass") != "exit":
                continue
            spid = eff.find(f".//{{{P_NS}}}spTgt").get("spid")
            gone.setdefault(int(spid), click)
    return gone


def check_animation(info: SlideInfo, rep: Report) -> None:
    appear, problems = timeline(info.slide)
    for p in sorted(set(problems)):
        rep.err("R10", info.where, p)
    shapes = list(info.slide.shapes)
    marks = [s for s in shapes if s.name.startswith("Quiz mark")]
    if not any(s.shape_id in appear for s in marks):
        return
    if any(appear.get(s.shape_id, 0) == 0 for s in marks):
        rep.err("R10", info.where, "la marca de la respuesta correcta se ve antes del primer clic")
    late = sorted(s.name.rsplit(" ", 1)[1] for s in shapes if s.name.startswith("!!Quiz option box") and appear.get(s.shape_id, 0) > 0)
    if late:
        rep.err("R10", info.where, f"las alternativas {', '.join(late)} esperan un clic: deben verse todas antes de marcar la respuesta")


STEP_NAME_RE = re.compile(r"^(Flow step|Tree edge|Code highlight|Bug step|Terminal code step|Instance step|Clue highlight|Matrix step|Order step|Myth step|Layer step|Pipeline step|Duel step|Cycle step|Cascade step|Traffic step|Prompt step|Model step|Agent step|Loop step|Selector step|Rollout step|Hint step) (\d+)[a-z]?$")
HIGHLIGHT_RE = re.compile(r"^Code highlight (\d+)$")


def check_learning_steps(info: SlideInfo, rep: Report) -> None:
    appear, _ = timeline(info.slide)
    gone = disappear(info.slide)
    spans = []
    steps: dict[tuple[str, int], int] = {}
    for s in info.slide.shapes:
        m = HIGHLIGHT_RE.match(s.name)
        if m:
            spans.append((int(m.group(1)), appear.get(s.shape_id, 0), gone.get(s.shape_id, float("inf"))))
        m = STEP_NAME_RE.match(s.name)
        if m:
            key = (m.group(1), int(m.group(2)))
            steps[key] = min(steps.get(key, 10**6), appear.get(s.shape_id, 0))
    spans.sort()
    for i, (k1, a1, g1) in enumerate(spans):
        if a1 == 0:
            rep.err("R12", info.where, f"el resaltado de código {k1} se ve antes del primer clic")
        for k2, a2, g2 in spans[i + 1:]:
            if a1 < g2 and a2 < g1:
                rep.err("R12", info.where, f"los resaltados de código {k1} y {k2} se ven a la vez")
    for (prefix, k), click in sorted(steps.items()):
        before = steps.get((prefix, k - 1))
        if click < 1 or (before is not None and click <= before):
            rep.err("R12", info.where, f"el paso {k} de '{prefix}' no espera su propio clic")


CONNECTOR_GAP = 0.05  # two connectors closer than this touch
TREE_LABEL_MIN = 0.08
HOP_RE = re.compile(r"^(Flow arrow \d+)(?:\.\d+)?$")
EDGE_RE = re.compile(r"^(Tree edge \d+)[a-z]$")


def _segment(shp: Any) -> tuple[float, float, float, float]:
    return (shp.begin_x / 914400, shp.begin_y / 914400, shp.end_x / 914400, shp.end_y / 914400)


def _seg_dist(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    """Smallest distance between two segments, 0 when they cross."""
    def cross(ox, oy, px, py, qx, qy):
        return (px - ox) * (qy - oy) - (py - oy) * (qx - ox)

    def point_seg(px, py, s):
        x1, y1, x2, y2 = s
        dx, dy = x2 - x1, y2 - y1
        t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        return ((px - x1 - t * dx) ** 2 + (py - y1 - t * dy) ** 2) ** 0.5

    d1 = cross(*a[:2], *a[2:], *b[:2])
    d2 = cross(*a[:2], *a[2:], *b[2:])
    d3 = cross(*b[:2], *b[2:], *a[:2])
    d4 = cross(*b[:2], *b[2:], *a[2:])
    if d1 * d2 < 0 and d3 * d4 < 0:
        return 0.0
    return min(point_seg(*b[:2], a), point_seg(*b[2:], a), point_seg(*a[:2], b), point_seg(*a[2:], b))


def _crosses(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    """True when two segments cross at a single interior point, not at an end or along each other."""
    def cross(ox, oy, px, py, qx, qy):
        return (px - ox) * (qy - oy) - (py - oy) * (qx - ox)

    eps = CONNECTOR_GAP / 2
    d1, d2 = cross(*a[:2], *a[2:], *b[:2]), cross(*a[:2], *a[2:], *b[2:])
    d3, d4 = cross(*b[:2], *b[2:], *a[:2]), cross(*b[:2], *b[2:], *a[2:])
    if not (d1 * d2 < 0 and d3 * d4 < 0):
        return False
    return all(_pt_seg(p, s) > eps for p, s in ((a[:2], b), (a[2:], b), (b[:2], a), (b[2:], a)))


def _pt_seg(p: tuple[float, float], s: tuple[float, float, float, float]) -> float:
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy)))
    return ((p[0] - x1 - t * dx) ** 2 + (p[1] - y1 - t * dy) ** 2) ** 0.5


def _marker_box(shp: Any) -> tuple[float, float, float, float]:
    """Visual bounds of a marker, which may be rotated a quarter turn."""
    cx, cy = (shp.left + shp.width / 2) / 914400, (shp.top + shp.height / 2) / 914400
    hw, hh = shp.width / 914400 / 2, shp.height / 914400 / 2
    if round(shp.rotation) % 180 == 90:
        hw, hh = hh, hw
    return cx - hw, cy - hh, cx + hw, cy + hh


def _covered(seg: tuple[float, float, float, float], box: tuple[float, float, float, float]) -> float:
    """Length of the part of a segment that lies inside a box (Liang-Barsky clipping)."""
    x1, y1, x2, y2 = seg
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p_, q_ in ((-dx, x1 - box[0]), (dx, box[2] - x1), (-dy, y1 - box[1]), (dy, box[3] - y1)):
        if p_ == 0:
            if q_ < 0:
                return 0.0
            continue
        t = q_ / p_
        if p_ < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return 0.0
    return (t1 - t0) * (dx * dx + dy * dy) ** 0.5


def _rect_gap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    return max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3], 0.0)


TIP_BREATH = 0.06


def _point_box_gap(p: tuple[float, float], box: tuple[float, float, float, float]) -> float:
    dx = max(box[0] - p[0], 0.0, p[0] - box[2])
    dy = max(box[1] - p[1], 0.0, p[1] - box[3])
    return (dx * dx + dy * dy) ** 0.5


def check_connectors(info: SlideInfo, rep: Report) -> None:
    shapes = list(info.slide.shapes)
    cards = [s for s in shapes if s.name.startswith("Flow node ")]
    hops: dict[str, list[Any]] = {}
    for s in shapes:
        m = HOP_RE.match(s.name)
        if m:
            hops.setdefault(m.group(1), []).append(s)
    for key, segs in hops.items():
        k = key.split()[-1]
        marker = next((s for s in shapes if s.name == f"Flow step {k}"), None)
        if marker is None:
            continue
        length = marker.width / 914400
        longest = max(((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5 for x1, y1, x2, y2 in map(_segment, segs))
        if longest < length:
            rep.err("R13", info.where, f"la flecha del paso {k} mide {longest:.2f} in y es más corta que su marcador ({length:.2f} in)")
            continue
        if marker.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and marker.auto_shape_type != MSO_SHAPE.OVAL:
            rep.err("R13", info.where, f"el número del paso {k} va dentro de una forma de flecha: ponlo en un círculo aparte")
        tip = _segment(max(segs, key=lambda s: s.name))[2:]
        for card in cards:
            gap = _point_box_gap(tip, _bbox(card))
            if gap < TIP_BREATH:
                rep.err("R13", info.where, f"la punta de la flecha del paso {k} queda a {gap:.2f} in de '{card.name}' (mínimo {TIP_BREATH} in)")
        box = _marker_box(marker)
        for seg in segs:
            x1, y1, x2, y2 = _segment(seg)
            total = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
            if total and _covered((x1, y1, x2, y2), box) > 0.5 * total:
                rep.err("R13", info.where, f"el marcador del paso {k} tapa más de la mitad de su flecha")
    conns = [s for s in shapes if s.name.startswith(("Flow arrow", "Tree edge")) and hasattr(s, "begin_x")]

    def group(s: Any) -> str:
        for pat in (HOP_RE, EDGE_RE):
            m = pat.match(s.name)
            if m:
                return m.group(1)
        return s.name

    def color(s: Any) -> Any:
        try:
            return s.line.color.rgb
        except (AttributeError, TypeError):
            return None

    crossings: dict[tuple[str, str], int] = {}
    for i, a in enumerate(conns):
        for b in conns[i + 1:]:
            ga, gb = group(a), group(b)
            if ga == gb:
                continue
            sa, sb = _segment(a), _segment(b)
            if _seg_dist(sa, sb) >= CONNECTOR_GAP:
                continue
            if _crosses(sa, sb) and color(a) != color(b):
                pair = (ga, gb)
                crossings[pair] = crossings.get(pair, 0) + 1
                if crossings[pair] > 1:
                    rep.err("R14", info.where, f"las conexiones '{ga}' y '{gb}' se cruzan en más de un punto")
                continue
            rep.err("R14", info.where, f"las conexiones '{a.name}' y '{b.name}' se tocan o se cruzan")
    boxes = [s for s in shapes if s.name.startswith(("Tree question ", "Tree leaf "))]
    for lab in (s for s in shapes if s.name.startswith("Tree label ")):
        for bx in boxes:
            gap = _rect_gap(_bbox(lab), _bbox(bx))
            if gap < TREE_LABEL_MIN:
                rep.err("R15", info.where, f"la etiqueta '{lab.name}' está a {gap:.2f} in de '{bx.name}' (mínimo {TREE_LABEL_MIN} in)")


def check_single_lines(info: SlideInfo, rep: Report) -> None:
    """Text that does not wrap must fit its box, and the footnote must fit in two lines without covering content."""
    for shp, text in info.texts():
        tf = shp.text_frame
        w = shp.width / 914400
        if tf.word_wrap is not False:
            if shp.name.startswith(("Terminal code", QUIZ_SOURCE)):
                continue
            for p in tf.paragraphs:
                for r in p.runs:
                    if r.font.size is None:
                        continue
                    for word in r.text.split():
                        if d.text_width_in(word, r.font.size.pt, r.font.name) / d.MEASURE_SAFETY > w - 0.02:
                            rep.err("R11", info.where, f"la palabra '{word}' no cabe en el ancho de su caja ({w:.2f} in) y se parte en dos líneas")
            continue
        for p in tf.paragraphs:
            runs = [r for r in p.runs if r.text]
            if not runs or runs[0].font.size is None:
                continue
            size = runs[0].font.size.pt
            width = sum(d.text_width_in(r.text, size, r.font.name) for r in runs) / d.MEASURE_SAFETY
            if width > w + 0.05:
                rep.err("R11", info.where, f"'{p.text[:40]}' mide {width:.2f} in en una caja de una línea de {w:.2f} in: se corta o sale de la lámina")
    note = next((s for s in info.slide.shapes if s.name == "Term footnote"), None)
    if note is None:
        return
    lines = 0
    for p in note.text_frame.paragraphs:
        run = next((r for r in p.runs if r.font.size), None)
        if run is not None:
            lines += len(d.wrap_lines(p.text, run.font.size.pt, note.width / 914400)) if note.text_frame.word_wrap else 1
    if lines > 2:
        rep.err("R11", info.where, f"la nota al pie ocupa {lines} líneas (máximo 2)")
    nx0, ny0, nx1, ny1 = _ink_box(note)
    for s in info.slide.shapes:
        if s.shape_id == note.shape_id or s.name.startswith(FOOTNOTE_NEIGHBORS):
            continue
        x0, y0, x1, y1 = _ink_box(s)
        if x0 < nx1 and nx0 < x1 and y0 < ny1 - 0.02 and ny0 + 0.02 < y1 and (x1 - x0) < d.SLIDE_W - 0.1:
            rep.err("R11", info.where, f"la nota al pie tapa '{s.name}'")


STATIC_OVERLAP_MIN = 0.05


def _ink_lines(shp: Any, exact: bool = False) -> list[tuple[float, float, float, float]]:
    """One box per painted line of text, so a chip beside a short code line does not count as covering it.
    A filled or outlined shape paints its whole box, unless exact asks for its text lines only.
    A monospaced line has an exact width, so it skips the safety margin."""
    box = _ink_box(shp, exact)
    if not exact:
        if _solid_fill_hex(shp):
            return [box]
        try:
            if shp.line.fill.type is not None:
                return [box]
        except (AttributeError, TypeError):
            pass
    tf = shp.text_frame
    x0, y, x1, _ = box
    w = shp.width / 914400
    left = x0 + (tf.margin_left or 0) / 914400
    out = []
    for p in tf.paragraphs:
        run = next((r for r in p.runs if r.font.size), None)
        if run is None:
            continue
        size = run.font.size.pt
        ls = p.line_spacing
        spacing = ls if isinstance(ls, float) else (ls.pt / size if ls is not None and hasattr(ls, "pt") else 1.18)
        fam = run.font.name or d.FONT["regular"]
        lh = d.line_height_in(size, spacing)
        for line in (d.wrap_lines(p.text, size, w, fam) if tf.word_wrap is not False else [p.text]):
            lw = min(x1 - left, d.text_width_in(line, size, fam) / (d.MEASURE_SAFETY if fam == d.FONT["mono"] else 1.0))
            lx = x1 - lw if p.alignment == PP_ALIGN.RIGHT else left + (x1 - left - lw) / 2 if p.alignment == PP_ALIGN.CENTER else left
            if line.strip():
                out.append((lx, y, lx + lw, y + lh))
            y += lh
        y += (p.space_after.pt / 72) if p.space_after is not None else 0
    return out


def _boxes_meet(a: list[tuple[float, float, float, float]], b: list[tuple[float, float, float, float]]) -> bool:
    return any(min(p[2], q[2]) - max(p[0], q[0]) > STATIC_OVERLAP_MIN and min(p[3], q[3]) - max(p[1], q[1]) > STATIC_OVERLAP_MIN for p in a for q in b)


def check_static_overlap(info: SlideInfo, rep: Report) -> None:
    """A PDF export shows every animated shape at once, so two texts must never paint over each other."""
    inks = [(text, _ink_lines(shp)) for shp, text in info.texts() if text.strip()]
    pairs = [(ta, tb) for i, (ta, a) in enumerate(inks) for tb, b in inks[i + 1:] if _boxes_meet(a, b)]
    if pairs:
        ta, tb = pairs[0]
        rep.err("R16", info.where, f"en vista estática se tapan {len(pairs)} pares de textos, por ejemplo '{ta[:30]}' y '{tb[:30]}': dales lugares propios")


def _is_opaque_cover(shp: Any) -> bool:
    if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return True
    if shp.shape_type != MSO_SHAPE_TYPE.AUTO_SHAPE or not _solid_fill_hex(shp):
        return False
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    sp_pr = shp._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}spPr")
    for clr in sp_pr.findall(f"{ns}solidFill/{ns}srgbClr") + sp_pr.findall(f"{ns}gradFill/{ns}gsLst/{ns}gs/{ns}srgbClr"):
        alpha = clr.find(f"{ns}alpha")
        if alpha is not None and int(alpha.get("val", "100000")) < 100000:
            return False
    return True


def check_covered_text(info: SlideInfo, rep: Report) -> None:
    """A line of text must not run under an opaque shape drawn later, because the export hides it."""
    shapes = list(info.slide.shapes)
    for k, shp in enumerate(shapes):
        if not shp.has_text_frame or not shp.text_frame.text.strip():
            continue
        lines = _ink_lines(shp, exact=True)
        for cover in shapes[k + 1:]:
            if _is_opaque_cover(cover) and _boxes_meet(lines, [_bbox(cover)]):
                text = shp.text_frame.text.strip().replace("\n", " ")
                rep.err("R18", info.where, f"el texto '{text[:30]}...' queda tapado por '{cover.name}': dale lugar o acórtalo")
                return


CARD_CONTAINERS = ("Prompt step ", "Prompt input card", "Model card ", "Agent step ", "Card ", "Pillar ", "Pipeline step ", "Cycle step ", "Cascade step ", "Layer step ")


def check_card_geometry(info: SlideInfo, rep: Report) -> None:
    """Ban thin flat bars flush on rounded card corners and identical short labels inside the same card."""
    shapes = list(info.slide.shapes)
    rounded_cards = []
    thin_bars = []
    containers = []
    for s in shapes:
        if s.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
            b = _bbox(s)
            bw, bh = b[2] - b[0], b[3] - b[1]
            if s.auto_shape_type == MSO_SHAPE.ROUNDED_RECTANGLE and bw > 1.0 and bh > 0.45:
                rounded_cards.append((s, b))
            if s.auto_shape_type == MSO_SHAPE.RECTANGLE and min(bw, bh) <= 0.11 and max(bw, bh) >= 0.40 and s.name != "Mockup title bar base":
                thin_bars.append((s, b))
        if s.name.startswith(CARD_CONTAINERS):
            containers.append((s, _bbox(s)))
    for bar, (bx0, by0, bx1, by1) in thin_bars:
        for card, (cx0, cy0, cx1, cy1) in rounded_cards:
            overlaps_x = bx0 < cx1 and bx1 > cx0
            overlaps_y = by0 < cy1 and by1 > cy0
            if not (overlaps_x and overlaps_y):
                continue
            flush_lr = abs(bx0 - cx0) < 0.03 or abs(bx1 - cx1) < 0.03
            flush_tb = abs(by0 - cy0) < 0.03 or abs(by1 - cy1) < 0.03
            if flush_lr and flush_tb:
                rep.err("R17", info.where, f"barra recta '{bar.name}' sobresale sobre esquina redondeada de '{card.name}'")
                break
    for cont, (cx0, cy0, cx1, cy1) in containers:
        seen: dict[str, str] = {}
        for shp, txt in info.texts():
            if shp.shape_id == cont.shape_id:
                continue
            sb = _bbox(shp)
            scx, scy = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2
            if not (cx0 <= scx <= cx1 and cy0 <= scy <= cy1):
                continue
            clean = " ".join(txt.strip().lower().split())
            if clean and words(clean) <= 3:
                if clean in seen:
                    rep.err("R17", info.where, f"etiqueta repetida '{txt.strip()}' dentro de '{cont.name}'")
                    break
                seen[clean] = shp.name


def check_whitespace(info: SlideInfo, rep: Report) -> None:
    step = 0.1
    cols, rows = int(d.SLIDE_W / step), int(d.SLIDE_H / step)
    ink = [[False] * cols for _ in range(rows)]

    def mark(x0: float, y0: float, x1: float, y1: float) -> None:
        for r in range(max(0, int(y0 / step)), min(rows, int(y1 / step) + 1)):
            for c in range(max(0, int(x0 / step)), min(cols, int(x1 / step) + 1)):
                ink[r][c] = True

    shapes = list(info.slide.shapes)
    if info.kind != "content":
        shapes += [s for s in info.slide.slide_layout.shapes if s.name.startswith("!!Deco")]
    for shp in shapes:
        x0, y0, x1, y1 = _bbox(shp)
        if (x1 - x0) * (y1 - y0) > 0.8 * d.SLIDE_W * d.SLIDE_H:
            continue
        if shp.has_text_frame and shp.text_frame.text.strip() and not _solid_fill_hex(shp):
            run = next((r for p in shp.text_frame.paragraphs for r in p.runs if r.font.size), None)
            if run is None:
                continue
            lines = d.wrap_lines(shp.text_frame.text, run.font.size.pt, max(0.2, x1 - x0), run.font.name)
            width = max(d.text_width_in(line, run.font.size.pt, run.font.name) for line in lines)
            mark(x0, y0, x0 + min(width, x1 - x0), y0 + len(lines) * d.line_height_in(run.font.size.pt))
        elif shp.name.startswith("!!Deco"):
            mark(x0 + (x1 - x0) * 0.45, y0, x1, y1)
        elif _solid_fill_hex(shp) or shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
            mark(x0, y0, x1, y1)
    used = sum(row.count(True) for row in ink) / (rows * cols)
    if info.kind == "section":
        return  # colored chapter breaks are full-bleed on purpose
    need = 0.50 if info.kind == "cover" else 0.30
    if 1 - used < need:
        rep.warn("W2", info.where, f"espacio en blanco estimado {100 * (1 - used):.0f} % (mínimo {int(need * 100)} %)")


def lint_presentation(prs: Any, name: str = "deck") -> Report:
    rep = Report()
    infos = [SlideInfo(i, s) for i, s in enumerate(prs.slides, 1)]
    ids = {s.slide_id for s in prs.slides}

    # R1 chapters, separators and agenda
    agenda = [s for i in infos for s in i.slide.shapes if s.name.startswith("Agenda item ")]
    agenda_titles = [s.text_frame.text.strip() for s in sorted(agenda, key=lambda s: int(s.name.split()[-1]))]
    sections = [i.title for i in infos if i.kind == "section"]
    if agenda_titles and agenda_titles != sections:
        rep.err("R1", name, f"la agenda {agenda_titles} no coincide con los separadores {sections}")
    if not agenda_titles and sections:
        rep.err("R1", name, "hay separadores de capítulo pero ninguna agenda que los anuncie")
    for i in infos:
        if i.kind == "content" and not i.annex and i.section not in ("Agenda", "") and sections and i.section not in sections:
            rep.err("R1", i.where, f"la píldora de contexto usa el capítulo '{i.section}', que no está en la agenda")
        m = CROSS_NUM_RE.search(i.visible())
        if m:
            rep.err("R1", i.where, f"numeración cruzada de capítulos: '{m.group(0)}'")

    # R2 footnotes: one definition per term, on the slide where the term first appears
    def hit(term: str, text: str) -> bool:
        variants = [v.strip() for v in re.split(r"\s*/\s*", term) if v.strip()]
        return any(re.search(rf"(?<![\w]){re.escape(v)}(?![\w])", text, re.IGNORECASE) for v in variants)

    seen_defs: dict[str, int] = {}
    for i in infos:
        for term in i.footnote_terms():
            if term in seen_defs:
                rep.err("R2", i.where, f"'{term}' ya se explicó en la lámina {seen_defs[term]}: la nota va solo la primera vez")
                continue
            seen_defs[term] = i.idx
            first = next((j.idx for j in infos if j.kind != "cover" and j.layout != "M12_Decision_Closure" and hit(term, j.content_text())), None)
            if first is None:
                rep.err("R2", i.where, f"la nota define '{term}', que no aparece en ninguna lámina")
            elif first != i.idx:
                rep.err("R2", i.where, f"'{term}' aparece por primera vez en la lámina {first}: su nota debe ir allí")
    if any(i.title.lower().startswith("glosario") for i in infos):
        rep.err("R2", name, "no uses lámina de glosario: explica cada término al pie donde aparece por primera vez")

    # R17 card geometry will run in per-slide loop below

    # R3 acronyms: explained where they first appear (footnote or a tile that describes the service)
    keywords = prs.core_properties.keywords or ""
    allow = COMMON_ACRONYMS | {k.strip() for k in keywords.replace("siglas_comunes:", "").split(",") if k.strip()}
    first_seen: dict[str, SlideInfo] = {}
    for i in infos:
        if i.kind == "cover":
            continue
        scan = "\n".join(t for shp, t in i.texts() if not shp.name.startswith(LABEL_SHAPES + ("Link ", "Term footnote", "!!Footer", "Photo credit", "Terminal code", QUIZ_SOURCE)))
        for acr in sorted(acronyms(scan) - allow):
            first_seen.setdefault(acr, i)
    for acr, i in first_seen.items():
        upto = [t for j in infos if j.idx <= i.idx for t in j.footnote_terms() + j.inplace_terms()]
        explained = [t for t in upto if re.search(rf"(?<![\w]){re.escape(acr)}(?![\w])", t)]
        if not explained:
            rep.err("R3", i.where, f"la sigla '{acr}' aparece por primera vez aquí sin explicación al pie")

    # R6 links
    for i in infos:
        for shp, ca in i.links():
            label = (shp.text_frame.text.strip() if shp.has_text_frame else "") or shp.name
            if ca.action == PP_ACTION.LAST_SLIDE_VIEWED:
                rep.err("R6", i.where, f"'{label}' usa 'última diapositiva vista', ambiguo al exportar a PDF")
            elif ca.action == PP_ACTION.NAMED_SLIDE:
                tgt = ca.target_slide
                if tgt is None or tgt.slide_id not in ids:
                    rep.err("R6", i.where, f"enlace roto en '{label}'")
            if "volver" in label.lower():
                rep.err("R6", i.where, f"botón genérico '{label}': usa destinos explícitos como '◂ Índice Q&A' o '◂ Cierre'")
    index = next((i for i in infos if i.annex and i.subtopic == "Índice Q&A"), None)
    closing = next((i for i in infos if i.layout == "M12_Decision_Closure"), None)
    annex_slides = [i for i in infos if i.annex and i is not index]

    def targets(info: SlideInfo) -> set[int]:
        return {ca.target_slide.slide_id for _, ca in info.links() if ca.action == PP_ACTION.NAMED_SLIDE and ca.target_slide is not None}

    if index is not None:
        for a in annex_slides:
            if a.slide.slide_id not in targets(index):
                rep.err("R6", index.where, f"el Índice Q&A no enlaza a {a.where} ({a.subtopic})")
            for need, label in ((index, "Índice Q&A"), (closing, "Cierre")):
                if need is not None and need.slide.slide_id not in targets(a):
                    rep.err("R6", a.where, f"el respaldo no tiene enlace explícito a {label}")
        if closing is not None and index.slide.slide_id not in targets(closing):
            rep.err("R6", closing.where, "el cierre no enlaza al Índice Q&A")
    # R4, R5, R7, R8, R10, R11, W1, W2 per slide
    deck_has_investment = any("Initial investment" in {s.name for s in i.slide.shapes} for i in infos)
    for i in infos:
        check_density(i, rep)
        check_icons(i, rep)
        check_money(i, rep, deck_has_investment)
        check_contrast_and_size(i, rep)
        check_overflow(i, rep)
        check_animation(i, rep)
        check_learning_steps(i, rep)
        check_connectors(i, rep)
        check_single_lines(i, rep)
        check_static_overlap(i, rep)
        check_covered_text(i, rep)
        check_card_geometry(i, rep)
        check_whitespace(i, rep)

    # R9 credits: in the notes, never on the slide
    for i in infos:
        if any(s.name == "Credits line" or s.name == "Photo credit" for s in i.slide.shapes):
            rep.err("R9", i.where, "los créditos van en las notas y en CREDITS.md, no en la lámina")
    if closing is not None:
        notes = closing.slide.notes_slide.notes_text_frame.text if closing.slide.has_notes_slide else ""
        marker = "CRÉDITOS DEL ARCHIVO"
        if marker not in notes:
            rep.err("R9", closing.where, "faltan los créditos del archivo en las notas del cierre")
        else:
            ctext = notes.split(marker, 1)[1]
            fams: set[str] = set()
            icon_styles: set[str] = set()
            for i in infos:
                for shp in i.slide.shapes:
                    if shp.name.startswith(("Icon|", "!!Chapter icon")) and "|" in shp.name:
                        icon_styles.add(shp.name.split("|")[1])
                    if shp.has_text_frame and shp.name != "Credits line":
                        for p in shp.text_frame.paragraphs:
                            for r in p.runs:
                                if r.text.strip() and r.font.name:
                                    root = next((f for f in FONT_ROOTS if r.font.name.startswith(f)), None)
                                    if root:
                                        fams.add(root)
            listed_fams = {f for f in FONT_ROOTS if re.search(rf"{re.escape(f)}(?! Mono)", ctext)}
            if listed_fams != fams:
                rep.err("R9", closing.where, f"créditos tipográficos {sorted(listed_fams)} no coinciden con las fuentes usadas {sorted(fams)}")
            for style, label in ICON_SET_LABELS.items():
                key = label.split()[0].lower()
                listed = key in ctext.lower()
                if listed != (style in icon_styles):
                    rep.err("R9", closing.where, f"créditos de iconos desalineados para el set '{label}'")
            uses_symbols = any(shp.name.startswith("Symbol") or shp.name.endswith("|material") for i in infos for shp in i.slide.shapes)
            if uses_symbols != ("Material Symbols" in ctext):
                rep.err("R9", closing.where, "créditos desalineados para Material Symbols")
            uses_photos = any(shp.name.startswith("Photo|") for i in infos for shp in i.slide.shapes)
            if uses_photos != ("Fotograf" in ctext):
                rep.err("R9", closing.where, "créditos desalineados para fotografías")
    for i in infos:
        names = [shp.name for shp in i.slide.shapes]
        notes = i.slide.notes_slide.notes_text_frame.text if i.slide.has_notes_slide else ""
        if any(n.startswith("Photo|") for n in names) and "CRÉDITO DE FOTO" not in notes:
            rep.err("R9", i.where, "foto sin crédito (autor, licencia y fuente) en las notas de la lámina")
    return rep


def lint_file(path: Path) -> Report:
    if path.suffix.lower() == ".json":
        import gcp_layouts as gl

        spec = json.loads(path.read_text(encoding="utf-8"))
        prs = gl.render_deck(spec)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "lint.pptx"
            prs.save(str(out))
            return lint_presentation(Presentation(str(out)), path.name)
    return lint_presentation(Presentation(str(path)), path.name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Linter UX para presentaciones Google Cloud Executive (.pptx o .json).")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--quiet", action="store_true", help="No imprime advertencias.")
    args = parser.parse_args()
    total = 0
    for path in args.paths:
        rep = lint_file(path)
        total += len(rep.errors)
        print(f"{path}: {len(rep.errors)} errores, {len(rep.warnings)} advertencias")
        for e in rep.errors:
            print(f"  ERROR {e}")
        if not args.quiet:
            for w in rep.warnings:
                print(f"  aviso {w}")
    return 1 if total else 0


if __name__ == "__main__":
    raise SystemExit(main())
