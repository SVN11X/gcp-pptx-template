#!/usr/bin/env python3
"""Draw Material Symbols (assets/icons/material-symbols/svg) as native, recolorable PowerPoint shapes.

PowerPoint cannot take SVG through python-pptx, and rasterizing would need extra
dependencies. Material Symbols are single-path SVGs, so this module flattens the
path (M L H V C S Q T A Z, absolute and relative) into polygons and builds one
freeform shape per icon. The result is vector, editable and takes any brand color.
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.util import Inches

ROOT = Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "assets" / "icons" / "material-symbols"
TOKEN_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?")
VIEWBOX_RE = re.compile(r'viewBox="([^"]+)"')
PATH_RE = re.compile(r'\sd="([^"]+)"')


@lru_cache(maxsize=None)
def catalog_ids() -> set[str]:
    cat = json.loads((MS_DIR / "catalog.json").read_text(encoding="utf-8"))
    return {item["id"] for item in cat.get("bundled_icons", [])}


def _cubic(p0, p1, p2, p3, n=10):
    out = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        out.append((
            mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1],
        ))
    return out


def _quad(p0, p1, p2, n=8):
    out = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        out.append((mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0], mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]))
    return out


def _arc(p0, rx, ry, phi_deg, large, sweep, p1):
    """SVG elliptical arc (endpoint parameterization) flattened to points."""
    if rx == 0 or ry == 0 or p0 == p1:
        return [p1]
    phi = math.radians(phi_deg)
    cos_p, sin_p = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1p = cos_p * dx + sin_p * dy
    y1p = -sin_p * dx + cos_p * dy
    rx, ry = abs(rx), abs(ry)
    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1:
        s = math.sqrt(lam)
        rx, ry = rx * s, ry * s
    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    coef = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        coef = -coef
    cxp, cyp = coef * rx * y1p / ry, -coef * ry * x1p / rx
    cx = cos_p * cxp - sin_p * cyp + (p0[0] + p1[0]) / 2
    cy = sin_p * cxp + cos_p * cyp + (p0[1] + p1[1]) / 2

    def ang(u, v):
        a = math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        return a

    t1 = ang((1, 0), ((x1p - cxp) / rx, (y1p - cyp) / ry))
    dt = ang(((x1p - cxp) / rx, (y1p - cyp) / ry), ((-x1p - cxp) / rx, (-y1p - cyp) / ry))
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    n = max(4, int(abs(dt) / (math.pi / 12)))
    pts = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        pts.append((cx + rx * math.cos(t) * cos_p - ry * math.sin(t) * sin_p, cy + rx * math.cos(t) * sin_p + ry * math.sin(t) * cos_p))
    return pts


def parse_path(d: str) -> list[list[tuple[float, float]]]:
    """Return closed polygons (contours) for an SVG path string."""
    toks = TOKEN_RE.findall(d)
    i = 0
    contours: list[list[tuple[float, float]]] = []
    cur: list[tuple[float, float]] = []
    x = y = sx = sy = 0.0
    last_ctrl = None
    cmd = ""

    def num() -> float:
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        if re.fullmatch(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                if cur:
                    contours.append(cur)
                cur = []
                x, y = sx, sy
                last_ctrl = None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            nx, ny = num(), num()
            if rel:
                nx, ny = x + nx, y + ny
            if cur:
                contours.append(cur)
            x, y, sx, sy = nx, ny, nx, ny
            cur = [(x, y)]
            cmd = "l" if rel else "L"
            last_ctrl = None
        elif c == "L":
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            cur.append((x, y))
            last_ctrl = None
        elif c == "H":
            nx = num()
            x = x + nx if rel else nx
            cur.append((x, y))
            last_ctrl = None
        elif c == "V":
            ny = num()
            y = y + ny if rel else ny
            cur.append((x, y))
            last_ctrl = None
        elif c in "CS":
            if c == "C":
                x1, y1 = num(), num()
                if rel:
                    x1, y1 = x + x1, y + y1
            else:
                x1, y1 = (2 * x - last_ctrl[0], 2 * y - last_ctrl[1]) if last_ctrl and last_ctrl[2] == "C" else (x, y)
            x2, y2, nx, ny = num(), num(), num(), num()
            if rel:
                x2, y2, nx, ny = x + x2, y + y2, x + nx, y + ny
            cur.extend(_cubic((x, y), (x1, y1), (x2, y2), (nx, ny)))
            last_ctrl = (x2, y2, "C")
            x, y = nx, ny
        elif c in "QT":
            if c == "Q":
                x1, y1 = num(), num()
                if rel:
                    x1, y1 = x + x1, y + y1
            else:
                x1, y1 = (2 * x - last_ctrl[0], 2 * y - last_ctrl[1]) if last_ctrl and last_ctrl[2] == "Q" else (x, y)
            nx, ny = num(), num()
            if rel:
                nx, ny = x + nx, y + ny
            cur.extend(_quad((x, y), (x1, y1), (nx, ny)))
            last_ctrl = (x1, y1, "Q")
            x, y = nx, ny
        elif c == "A":
            rx, ry, rot, large, sweep, nx, ny = num(), num(), num(), num(), num(), num(), num()
            if rel:
                nx, ny = x + nx, y + ny
            cur.extend(_arc((x, y), rx, ry, rot, int(large), int(sweep), (nx, ny)))
            x, y = nx, ny
            last_ctrl = None
        else:
            raise ValueError(f"Comando SVG no soportado: {cmd}")
    if cur:
        contours.append(cur)
    return [c for c in contours if len(c) >= 3]


@lru_cache(maxsize=None)
def load_icon(icon_id: str) -> tuple[tuple[float, float, float, float], tuple[tuple[tuple[float, float], ...], ...]]:
    path = MS_DIR / "svg" / f"{icon_id}.svg"
    if not path.exists():
        raise ValueError(f"Material Symbol no incluido en el repositorio: '{icon_id}'")
    svg = path.read_text(encoding="utf-8")
    match = VIEWBOX_RE.search(svg)
    if match:
        vb = tuple(float(v) for v in match.group(1).split())
    else:
        w = float(re.search(r'width="([\d.]+)"', svg).group(1))
        h = float(re.search(r'height="([\d.]+)"', svg).group(1))
        vb = (0.0, 0.0, w, h)
    contours = []
    for d in PATH_RE.findall(svg):
        contours.extend(tuple(c) for c in parse_path(d))
    return vb, tuple(contours)


def add_icon(slide: Any, icon_id: str, x: float, y: float, size: float, color: RGBColor, label: str | None = None) -> Any:
    """Insert a Material Symbol as a single freeform shape filled with `color`."""
    (vx, vy, vw, vh), contours = load_icon(icon_id)
    scale = Inches(size) / max(vw, vh)
    ox, oy = Inches(x), Inches(y)

    def emu(pt: tuple[float, float]) -> tuple[int, int]:
        return int(ox + (pt[0] - vx) * scale), int(oy + (pt[1] - vy) * scale)

    first = emu(contours[0][0])
    builder = slide.shapes.build_freeform(first[0], first[1], scale=1.0)
    for ci, contour in enumerate(contours):
        pts = [emu(p) for p in contour]
        if ci > 0:
            builder.move_to(*pts[0])
        builder.add_line_segments(pts[1:], close=True)
    shp = builder.convert_to_shape()
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    el = shp._element
    style = el.find(qn("p:style"))
    if style is not None:
        el.remove(style)
    sp_pr = el.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        for old in sp_pr.findall(qn(tag)):
            sp_pr.remove(old)
    sp_pr.append(etree.Element(qn("a:effectLst")))
    shp.name = label or f"Symbol|{icon_id}"
    return shp
