#!/usr/bin/env python3
"""Google Cloud Executive layouts: 12 real slide masters (M01..M12) and a data-driven deck renderer.

Input is a modular spec (see ai/esquema-presentacion.json, "laminas"). The classic
"diapositivas" format is converted by normalize_spec() so older JSON keeps working.
Both scripts/build_template.py and scripts/render_from_json.py call render_deck().
"""

from __future__ import annotations

import json
import math
import re
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from lxml import etree
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import CONTENT_TYPE as CT
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.parts.slide import SlideLayoutPart
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gcp_design as d  # noqa: E402
import svg_icons as si  # noqa: E402
import pptx_motion as pm  # noqa: E402

ROOT = d.ROOT
CATALOG_PATH = ROOT / "assets" / "icons" / "catalog.json"
PHOTO_MANIFEST = ROOT / "assets" / "photos" / "manifest.json"
A_NS = d.A_NS

LAYOUT_NAMES = list(d.EDS["layouts"])

# Slide type -> master layout. Aliases keep older JSON files valid.
TYPE_TO_LAYOUT = {
    "portada": "M01_Cover_Dark",
    "portadilla_capitulo": "M02_Section_Break",
    "kpi_heroe": "M03_Executive_KPI_Hero",
    "resumen_impacto": "M03_Executive_KPI_Hero",
    "agenda": "M04_Agenda_Pills",
    "mapa_mental": "M04_Agenda_Pills",
    "arquitectura": "M05_Architecture_Flow",
    "flujo_eventos": "M05_Architecture_Flow",
    "antes_despues": "M06_Before_After_Split",
    "tabla": "M06_Before_After_Split",
    "comparativa": "M06_Before_After_Split",
    "capas": "M07_Layered_Stack_Detail",
    "codigo_paso": "M07_Layered_Stack_Detail",
    "caza_error": "M07_Layered_Stack_Detail",
    "terminal_paso": "M07_Layered_Stack_Detail",
    "linea_instancias": "M07_Layered_Stack_Detail",
    "anatomia_pregunta": "M07_Layered_Stack_Detail",
    "completa_comando": "M07_Layered_Stack_Detail",
    "matriz_permisos": "M07_Layered_Stack_Detail",
    "ordena_pasos": "M07_Layered_Stack_Detail",
    "mito_realidad": "M07_Layered_Stack_Detail",
    "capas_imagen": "M07_Layered_Stack_Detail",
    "pipeline_cicd": "M07_Layered_Stack_Detail",
    "duelo_plataformas": "M07_Layered_Stack_Detail",
    "ciclo_contenedor": "M07_Layered_Stack_Detail",
    "cascada_iam": "M07_Layered_Stack_Detail",
    "divisor_trafico": "M07_Layered_Stack_Detail",
    "laboratorio_prompt": "M07_Layered_Stack_Detail",
    "selector_modelo": "M07_Layered_Stack_Detail",
    "anatomia_agente": "M07_Layered_Stack_Detail",
    "bucle_reconciliacion": "M07_Layered_Stack_Detail",
    "selector_etiquetas": "M07_Layered_Stack_Detail",
    "rollout_en_vivo": "M07_Layered_Stack_Detail",
    "detective_sintomas": "M07_Layered_Stack_Detail",
    "reto_pistas": "M07_Layered_Stack_Detail",
    "concepto_visual": "M07_Layered_Stack_Detail",
    "origen": "M07_Layered_Stack_Detail",
    "maqueta": "M07_Layered_Stack_Detail",
    "matriz_capas": "M07_Layered_Stack_Detail",
    "matriz_responsabilidad": "M07_Layered_Stack_Detail",
    "caso_financiero": "M08_Financial_Chart",
    "desglose_financiero": "M08_Financial_Chart",
    "pilares": "M09_Phased_Pillars",
    "arbol_decision": "M09_Phased_Pillars",
    "riesgos": "M10_Risk_Cards_Grid",
    "tarjetas": "M10_Risk_Cards_Grid",
    "concepto_tarjetas": "M10_Risk_Cards_Grid",
    "repaso": "M10_Risk_Cards_Grid",
    "repaso_progresivo": "M10_Risk_Cards_Grid",
    "quiz": "M10_Risk_Cards_Grid",
    "prediccion": "M10_Risk_Cards_Grid",
    "pausa": "M03_Executive_KPI_Hero",
    "indice_qa": "M10_Risk_Cards_Grid",
    "glosario": "M10_Risk_Cards_Grid",
    "hoja_de_ruta": "M11_Timeline_Roadmap",
    "ruta_pasos": "M11_Timeline_Roadmap",
    "mapa_progreso": "M11_Timeline_Roadmap",
    "cierre": "M12_Decision_Closure",
}
SUPPORTED_TYPES = set(TYPE_TO_LAYOUT)

BOTTOM = 6.33  # content must end here or above so a two-line footnote fits

CHAPTER_COLORS = ["blue", "green", "yellow", "red"]
COLOR_WORDS = {
    "verde": "green",
    "green": "green",
    "azul": "blue",
    "blue": "blue",
    "amarillo": "yellow",
    "yellow": "yellow",
    "rojo": "red",
    "red": "red",
    "oscuro": "text_primary",
}
HEX_TO_NAME = {"#4285F4": "blue", "#34A853": "green", "#FBBC04": "yellow", "#EA4335": "red", "#1A73E8": "blue", "#1F1F1F": "text_primary", "#202124": "text_primary"}

STATE_STYLES = {
    "elegido": ("ELEGIDO", "green", True),
    "actual": ("ELEGIDO", "green", True),
    "hoy": ("HOY", "blue", True),
    "escalamiento": ("ESCALAMIENTO", "green", False),
    "evolucion": ("EVOLUCIÓN", "yellow", False),
    "evolución": ("EVOLUCIÓN", "yellow", False),
    "descartado": ("DESCARTADO", "red", False),
    "mejora futura": ("MEJORA FUTURA", "blue", False),
    "futuro": ("MEJORA FUTURA", "blue", False),
}

ICON_STYLE = {"core": "core-4c", "category": "category-2c", "legacy": "legacy-mono", "community": "community-svgrepo"}
LEARNING_MODES = ("aprendizaje_gcp", "aprendizaje")


def color_name(value: Any, default: str = "blue") -> str:
    if not value:
        return default
    raw = str(value).strip()
    if raw.lower() in COLOR_WORDS:
        return COLOR_WORDS[raw.lower()]
    return HEX_TO_NAME.get(raw.upper(), default)


def words(text: str) -> int:
    return len([w for w in d.strip_markup(str(text)).split() if w.strip()])


# ---------------------------------------------------------------------------
# Theme and real slide masters
# ---------------------------------------------------------------------------

def apply_theme(prs: Presentation) -> None:
    """Write the 12 theme colors and the primary font into ppt/theme/theme1.xml."""
    master = prs.slide_masters[0]
    theme_part = next(rel.target_part for rel in master.part.rels.values() if "theme" in rel.reltype)
    root = etree.fromstring(theme_part.blob)
    root.set("name", "Google Cloud Executive 2026")
    clr = root.find(f".//{{{A_NS}}}clrScheme")
    clr.set("name", "Google Cloud Executive 2026")
    for slot, meta in d.TOKENS["powerpoint_theme_colors"].items():
        el = clr.find(f"{{{A_NS}}}{slot}")
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, f"{{{A_NS}}}srgbClr", val=meta["hex"].lstrip("#").upper())
    fonts = root.find(f".//{{{A_NS}}}fontScheme")
    fonts.set("name", d.theme_font())
    for tag in ("majorFont", "minorFont"):
        latin = fonts.find(f"{{{A_NS}}}{tag}/{{{A_NS}}}latin")
        latin.set("typeface", d.theme_font())
    theme_part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _set_xfrm(sp: Any, x: float, y: float, w: float, h: float) -> None:
    sp_pr = sp.find(qn("p:spPr"))
    for old in sp_pr.findall(qn("a:xfrm")):
        sp_pr.remove(old)
    xfrm = etree.Element(qn("a:xfrm"))
    etree.SubElement(xfrm, qn("a:off"), x=str(int(Inches(x))), y=str(int(Inches(y))))
    etree.SubElement(xfrm, qn("a:ext"), cx=str(int(Inches(w))), cy=str(int(Inches(h))))
    sp_pr.insert(0, xfrm)


def _ph_lst_style(size_pt: float, color_hex: str, font: str, align: str = "l", anchor: str | None = None) -> etree._Element:
    lst = etree.Element(qn("a:lstStyle"))
    lvl = etree.SubElement(lst, qn("a:lvl1pPr"), marL="0", indent="0", algn=align)
    etree.SubElement(lvl, qn("a:buNone"))
    rpr = etree.SubElement(lvl, qn("a:defRPr"), sz=str(int(size_pt * 100)))
    fill = etree.SubElement(rpr, qn("a:solidFill"))
    etree.SubElement(fill, qn("a:srgbClr"), val=color_hex.lstrip("#"))
    etree.SubElement(rpr, qn("a:latin"), typeface=font)
    return lst


def _style_ph_body(sp: Any, size_pt: float, color_hex: str, font: str, anchor: str = "t") -> None:
    tx = sp.find(qn("p:txBody"))
    if tx is None:
        tx = etree.SubElement(sp, qn("p:txBody"))
        etree.SubElement(tx, qn("a:bodyPr"))
        etree.SubElement(tx, qn("a:p"))
    body_pr = tx.find(qn("a:bodyPr"))
    for attr in ("lIns", "tIns", "rIns", "bIns"):
        body_pr.set(attr, "0")
    body_pr.set("anchor", anchor)
    old = tx.find(qn("a:lstStyle"))
    if old is not None:
        tx.remove(old)
    body_pr.addnext(_ph_lst_style(size_pt, color_hex, font))


def _body_ph(ph_id: int, idx: int, name: str, x: float, y: float, w: float, h: float, prompt: str, size: float, color: str) -> etree._Element:
    sp = etree.Element(qn("p:sp"))
    nv = etree.SubElement(sp, qn("p:nvSpPr"))
    etree.SubElement(nv, qn("p:cNvPr"), id=str(ph_id), name=name)
    c_nv = etree.SubElement(nv, qn("p:cNvSpPr"))
    etree.SubElement(c_nv, qn("a:spLocks"), noGrp="1")
    nv_pr = etree.SubElement(nv, qn("p:nvPr"))
    etree.SubElement(nv_pr, qn("p:ph"), type="body", sz="quarter", idx=str(idx))
    etree.SubElement(sp, qn("p:spPr"))
    _set_xfrm(sp, x, y, w, h)
    tx = etree.SubElement(sp, qn("p:txBody"))
    etree.SubElement(tx, qn("a:bodyPr"))
    etree.SubElement(tx, qn("a:p"))
    _style_ph_body(sp, size, color, d.FONT["regular"])
    p = tx.find(qn("a:p"))
    r = etree.SubElement(p, qn("a:r"))
    etree.SubElement(r, qn("a:rPr"), lang="es-ES")
    t = etree.SubElement(r, qn("a:t"))
    t.text = prompt
    return sp


TITLE_BOX = (d.X0, d.Y_TITLE, d.CONTENT_W, 0.98)

# name -> (dark background, title box, title size, title color, body placeholders [(x, y, w, h, prompt)], decoration)
LAYOUT_SPECS: dict[str, dict[str, Any]] = {
    "M01_Cover_Dark": {
        "dark": True,
        "title": (d.X0, 2.0, 8.4, 2.15),
        "title_size": 56,
        "bodies": [(d.X0, 4.4, 7.9, 0.5, "Subtítulo en una línea")],
        "deco": "cover",
    },
    "M02_Section_Break": {"dark": True, "bg": "text_blue", "title": (d.X0, 2.35, 7.4, 2.4), "title_size": 52, "bodies": [(d.X0, 4.9, 7.4, 0.5, "Resumen del capítulo en una línea")], "anchor": "ctr"},
    "M03_Executive_KPI_Hero": {"bodies": [(d.X0, 2.18, d.CONTENT_W, 0.62, "Pregunta central en una línea")] + [(d.X0 + i * 4.011 + 0.1, 3.1, 3.7, 2.6, "Cifra héroe y evidencia") for i in range(3)]},
    "M04_Agenda_Pills": {"bodies": [(d.X0 + 0.85, 2.2, 7.6, 3.9, "Capítulos de la agenda")]},
    "M05_Architecture_Flow": {"bodies": [(d.X0 + i * 4.218, 2.18, 3.598, 3.55, f"Zona {i + 1}") for i in range(3)] + [(d.X0, 5.98, d.CONTENT_W, 0.4, "Resumen en una línea")]},
    "M06_Before_After_Split": {"bodies": [(d.X0, 2.18, d.CONTENT_W, 1.75, "Situación actual"), (d.X0, 4.33, d.CONTENT_W, 1.95, "Propuesta Google Cloud")]},
    "M07_Layered_Stack_Detail": {"bodies": [(d.X0, 2.18, 4.57, 3.7, "Stack de 4 capas"), (5.57, 2.18, 7.11, 3.7, "Detalle de cada capa")]},
    "M08_Financial_Chart": {"bodies": [(d.X0, 2.18, 6.0, 4.2, "Gráfico de barras"), (7.05, 2.18, 5.63, 4.2, "Ahorro neto, inversión inicial, payback y palancas")]},
    "M09_Phased_Pillars": {"bodies": [(d.X0 + i * 4.128, 2.75, 3.778, 3.2, f"Pilar {i + 1}") for i in range(3)]},
    "M10_Risk_Cards_Grid": {"bodies": [(d.X0 + (i % 2) * 6.19, 2.18 + (i // 2) * 2.25, 5.84, 2.05, f"Tarjeta {i + 1}") for i in range(4)]},
    "M11_Timeline_Roadmap": {"bodies": [(d.X0 + i * 3.0, 2.25 if i % 2 == 0 else 4.45, 2.85, 1.5, f"Tramo {i + 1}") for i in range(4)]},
    "M12_Decision_Closure": {"bodies": [(d.X0, 2.18, d.CONTENT_W, 0.9, "Conclusión ejecutiva en 2 líneas")] + [(d.X0 + i * 4.128, 3.35, 3.778, 2.35, f"Decisión {i + 1}") for i in range(3)]},
}


def _delete_slide(prs: Presentation, slide: Any) -> None:
    sld_lst = prs.slides._sldIdLst
    for sld_id in list(sld_lst):
        if sld_id.id == slide.slide_id:
            rid = sld_id.rId
            sld_lst.remove(sld_id)
            prs.part.drop_rel(rid)
            return


def _decoration_elements(prs: Presentation, kind: str) -> list[etree._Element]:
    tmp = prs.slides.add_slide(prs.slide_layouts[0])
    shapes = d.cover_decoration(tmp, dark=True) if kind == "cover" else d.section_decoration(tmp)
    elements = [deepcopy(s._element) for s in shapes]
    _delete_slide(prs, tmp)
    return elements


def _style_master(prs: Presentation) -> None:
    master = prs.slide_masters[0]
    styles = master._element.find(qn("p:txStyles"))
    title_lvl = styles.find(f"{qn('p:titleStyle')}/{qn('a:lvl1pPr')}")
    title_lvl.set("algn", "l")
    rpr = title_lvl.find(qn("a:defRPr"))
    rpr.set("sz", str(int(d.TYPE_SCALE["title.action"]["size_pt"] * 100)))
    body = styles.find(qn("p:bodyStyle"))
    for lvl in body:
        r = lvl.find(qn("a:defRPr"))
        if r is not None:
            r.set("sz", "1400")
    sizes = {"title": (d.X0, d.Y_TITLE, d.CONTENT_W, 0.98), "body": (d.X0, d.Y_BODY, d.CONTENT_W, 4.3)}
    for ph in master.placeholders:
        ptype = ph.placeholder_format.type
        key = "title" if ptype == 1 else "body" if ptype == 2 else None
        if key:
            _set_xfrm(ph._element, *sizes[key])
        elif ptype == 13:  # slide number
            _set_xfrm(ph._element, d.X1 - 1.5, d.Y_FOOTER, 1.5, 0.26)
        elif ptype == 15:  # footer
            _set_xfrm(ph._element, d.X0, d.Y_FOOTER, 8.0, 0.26)
        elif ptype == 16:  # date
            _set_xfrm(ph._element, 9.0, d.Y_FOOTER, 1.5, 0.26)


def build_masters(prs: Presentation) -> dict[str, Any]:
    """Replace the default layouts by the 12 named Google Cloud Executive masters."""
    _style_master(prs)
    master = prs.slide_masters[0]
    base = prs.slide_layouts[5]  # Title Only
    deco_cache = {kind: _decoration_elements(prs, kind) for kind in ("cover", "section")}
    lst = master._element.find(qn("p:sldLayoutIdLst"))
    old_entries = list(lst)
    next_id = max(int(e.get("id")) for e in old_entries) + 1
    layouts: dict[str, Any] = {}

    for lname in LAYOUT_NAMES:
        spec = LAYOUT_SPECS[lname]
        el = deepcopy(base._element)
        el.attrib.pop("type", None)
        el.set("preserve", "1")
        c_sld = el.find(qn("p:cSld"))
        c_sld.set("name", lname)
        partname = prs.part.package.next_partname("/ppt/slideLayouts/slideLayout%d.xml")
        part = SlideLayoutPart(partname, CT.PML_SLIDE_LAYOUT, prs.part.package, el)
        part.relate_to(master.part, RT.SLIDE_MASTER)
        rid = master.part.relate_to(part, RT.SLIDE_LAYOUT)
        entry = etree.SubElement(lst, qn("p:sldLayoutId"))
        entry.set("id", str(next_id))
        entry.set(qn("r:id"), rid)
        next_id += 1

        sp_tree = c_sld.find(qn("p:spTree"))
        dark = spec.get("dark", False)
        if dark:
            bg = etree.Element(qn("p:bg"))
            bg_pr = etree.SubElement(bg, qn("p:bgPr"))
            fill = etree.SubElement(bg_pr, qn("a:solidFill"))
            etree.SubElement(fill, qn("a:srgbClr"), val=d.EDS["palette"][spec.get("bg", "bg_cover")].lstrip("#"))
            etree.SubElement(bg_pr, qn("a:effectLst"))
            c_sld.insert(0, bg)
        for sp in sp_tree.findall(qn("p:sp")):
            ph = sp.find(f".//{qn('p:ph')}")
            if ph is None:
                continue
            ptype = ph.get("type")
            if ptype == "title":
                _set_xfrm(sp, *spec.get("title", TITLE_BOX))
                color = d.EDS["palette"]["text_inverse"] if dark else d.EDS["palette"]["text_primary"]
                _style_ph_body(sp, spec.get("title_size", d.TYPE_SCALE["title.action"]["size_pt"]), color, d.FONT["medium"], spec.get("anchor", "t"))
            elif ptype in ("dt", "ftr"):
                sp_tree.remove(sp)
            elif ptype == "sldNum":
                _set_xfrm(sp, d.X1 - 1.5, d.Y_FOOTER, 1.5, 0.26)
        next_shape_id = 50
        for x, y, w, h, prompt in spec.get("bodies", []):
            idx = next_shape_id - 49
            color = d.EDS["palette"]["text_on_dark_muted"] if dark else d.EDS["palette"]["text_secondary"]
            sp_tree.append(_body_ph(next_shape_id, idx, f"Body {idx}", x, y, w, h, prompt, 14 if not dark else 18, color))
            next_shape_id += 1
        for deco in deco_cache.get(spec.get("deco", ""), []):
            node = deepcopy(deco)
            node.find(f".//{qn('p:cNvPr')}").set("id", str(next_shape_id))
            next_shape_id += 1
            sp_tree.insert(2, node)
        layouts[lname] = part.slide_layout

    for entry in old_entries:
        rid = entry.get(qn("r:id"))
        lst.remove(entry)
        master.part.drop_rel(rid)
    return layouts


# ---------------------------------------------------------------------------
# Spec normalization (classic -> modular) and validation
# ---------------------------------------------------------------------------

def _classic_to_modular(spec: dict[str, Any]) -> dict[str, Any]:
    ds = spec["diapositivas"]
    chapters = spec.get("capitulos") or [
        {"titulo": c["titulo"], "resumen": c.get("subtitulo", ""), "diapositivas": c.get("diapositivas", []), **{k: c[k] for k in ("icon_type", "icon_id", "icono", "color") if k in c}}
        for c in spec.get("estructura_capitulos", [])
    ]
    out: dict[str, Any] = {k: v for k, v in spec.items() if k not in ("diapositivas", "estructura_capitulos")}
    out["capitulos"] = [{k: v for k, v in c.items() if k != "diapositivas"} for c in chapters]
    lam: list[dict[str, Any]] = []
    por = ds["portada"]
    lam.append({"tipo": "portada", "titulo": por["titulo"], "subtitulo": por.get("subtitulo", ""), "etiqueta": por.get("etiqueta", ""), "notas": por.get("notas", "Portada: presenta la tesis central en una frase.")})
    lam.append({"tipo": "agenda", "titular": ds.get("agenda", {}).get("titular", "Cuatro capítulos responden si conviene migrar y cómo hacerlo"), "notas": ds.get("agenda", {}).get("notas", "Agenda sincronizada con los capítulos del mazo.")})
    chapter_of = {}
    for ch_idx, ch in enumerate(chapters, 1):
        for key in ch.get("diapositivas", []):
            chapter_of[key] = ch_idx

    def add_section(ch_idx: int) -> None:
        if not any(x.get("tipo") == "portadilla_capitulo" and x.get("capitulo") == ch_idx for x in lam):
            lam.append({"tipo": "portadilla_capitulo", "capitulo": ch_idx, "notas": f"Separador del capítulo {ch_idx}: {chapters[ch_idx - 1]['titulo']}."})

    order = ["resumen_ejecutivo", "arquitectura", "comparativa", "seguridad", "finops", "alcance_y_objeciones", "riesgos", "hoja_de_ruta", "proximos_pasos"]
    for key in order:
        if key not in ds:
            continue
        src = ds[key]
        ch = chapter_of.get(key, 1)
        add_section(ch)
        notes = src.get("notas") or src.get("notas_diccionario") or "Notas del orador pendientes."
        base = {"capitulo": ch, "subtema": src.get("subtema", ""), "notas": notes, "respaldos": src.get("respaldos", [])}
        if key == "resumen_ejecutivo":
            lam.append({**base, "tipo": "kpi_heroe", "titular": src["titular_hallazgo"], "pregunta": src.get("tesis_central", spec.get("tesis_central", "")),
                        "kpis": [{"valor": m["valor"], "etiqueta": m["etiqueta"], "evidencia": m.get("referencia_comparativa", ""), "color": m.get("color_hex")} for m in src.get("metricas", [])],
                        "nota_piloto": src.get("nota_piloto", "")})
        elif key == "arquitectura":
            lam.append({**base, "tipo": "arquitectura", "titular": src["titular_hallazgo"], "servicios_2026": src.get("servicios_2026", []), "resumen": src.get("micro_justificacion", "")})
        elif key == "comparativa":
            lam.append({**base, "tipo": "antes_despues", "titular": src["titular_hallazgo"],
                        "criterios": [{"criterio": f["criterio"], "actual": f["actual"], "propuesta": f["gcp"], "delta": str(f.get("veredicto", "")).replace("VEREDICTO:", "").strip()} for f in src.get("filas", [])]})
        elif key == "seguridad":
            lam.append({**base, "tipo": "capas", "titular": src["titular_hallazgo"], "capas": [{"titulo": b["pilar"], "icon_type": b.get("icon_type"), "icon_id": b.get("icon_id"), "detalle": " ".join(b.get("vinetas", [])[:2])} for b in src.get("bloques", [])]})
        elif key == "finops":
            lam.append({**base, "tipo": "caso_financiero", "titular": src["titular_hallazgo"], "moneda": src.get("moneda", "USD"),
                        "actual": {"etiqueta": src.get("etiqueta_actual", "Infraestructura actual"), "valor": sum(src.get("costo_actual", []))},
                        "propuesta": {"etiqueta": src.get("etiqueta_propuesta", "Google Cloud optimizado"), "valor": sum(src.get("costo_gcp", []))},
                        "inversion_inicial": src.get("inversion_inicial"), "palancas": src.get("palancas", []), "fuente": src.get("fuente", "")})
        elif key == "alcance_y_objeciones":
            etapas = src.get("etapas", [])
            cols = []
            for et in etapas:
                if isinstance(et, dict):
                    cols.append(et)
                    continue
                head, _, body = str(et).partition(":")
                state = head.split("(")[0].strip().lower()
                cols.append({"estado": state, "badge": head.split("(")[0].strip(), "horizonte": head[head.find("(") + 1 : head.find(")")] if "(" in head else "", "titulo": body.split(".")[0].strip(), "detalle": ".".join(body.split(".")[1:]).strip() or body.strip()})
            lam.append({**base, "tipo": "pilares", "titular": src["titular_hallazgo"], "columnas": cols})
            if src.get("objeciones"):
                lam.append({**base, "tipo": "tarjetas", "subtema": "Objeciones", "titular": src.get("titular_objeciones", "Dos respuestas directas despejan las objeciones del comité"),
                            "tarjetas": [{"titulo": o["pregunta_probable"], "detalle": o["respuesta_directa"]} for o in src["objeciones"]], "notas": src.get("notas_objeciones", notes)})
        elif key == "riesgos":
            lam.append({**base, "tipo": "riesgos", "titular": src["titular_hallazgo"], "tarjetas": src.get("tarjetas", [])})
        elif key == "hoja_de_ruta":
            lam.append({**base, "tipo": "hoja_de_ruta", "titular": src["titular_hallazgo"], "fases": src.get("fases", [])})
        elif key == "proximos_pasos":
            lam.append({**base, "tipo": "cierre", "titular": src["titular_hallazgo"], "conclusion": src.get("cierre_circular", ""),
                        "decisiones": [{"decision": a["accion"], "responsable": a["responsable"], "semana": a["fecha_objetivo"]} for a in src.get("acciones", [])]})
    for i, qa in enumerate(ds.get("anexo_qa", []), 1):
        lam.append({"tipo": "pilares", "anexo": True, "codigo": f"R{i}", "titular": qa.get("titular", qa["pregunta"]), "pregunta": qa["pregunta"], "criterio": qa.get("criterio_decision", ""),
                    "titulo_indice": qa.get("categoria", f"Respaldo {i}"), "resumen_indice": qa.get("resumen_indice", qa.get("veredicto", "")),
                    "columnas": [{"estado": a["estado"].lower(), "titulo": a["titulo"], "detalle": a["detalle"]} for a in qa.get("alternativas", [])],
                    "notas": qa.get("notas", f"Respaldo R{i}: {qa['pregunta']}")})
    if ds.get("glosario"):
        lam.append({"tipo": "glosario", "terminos": ds["glosario"], "notas": "Glosario limitado a los términos usados en el mazo."})
    out["laminas"] = lam
    return out


ARROW_SKIP_KEYS = {
    "imagen", "svg", "archivo", "path", "codigo", "terminal", "lineas", "comando",
    "salida", "config", "pregunta", "alternativas", "enunciado", "opciones",
    "frase", "claves", "notas", "notas_respuesta", "evidencia", "por_que",
}


def _sanitize_spec_strings(value: Any, skip_keys: set[str] | None = None, parent_key: str | None = None) -> Any:
    skip = skip_keys or {"imagen", "svg", "archivo", "path"}
    if isinstance(value, str):
        cleaned = d.sanitize_text(value)
        if parent_key not in ARROW_SKIP_KEYS:
            cleaned = d.normalize_ui_arrows(cleaned)
        return cleaned
    if isinstance(value, list):
        return [_sanitize_spec_strings(v, skip, parent_key) for v in value]
    if isinstance(value, dict):
        return {k: (v if k in skip else _sanitize_spec_strings(v, skip, k)) for k, v in value.items()}
    return value


def normalize_spec(spec: dict[str, Any]) -> dict[str, Any]:
    spec = _sanitize_spec_strings(deepcopy(spec))
    if "laminas" not in spec and "diapositivas" in spec:
        spec = _classic_to_modular(spec)
    chapters = spec.get("capitulos")
    if not chapters and spec.get("capitulos_nav"):
        chapters = [{"titulo": re.sub(r"^\d+\.\s*", "", c)} for c in spec["capitulos_nav"] if not c.strip().startswith("0.")]
    spec["capitulos"] = [c if isinstance(c, dict) else {"titulo": str(c)} for c in (chapters or [])]
    for lam in spec["laminas"]:
        if "capitulo" not in lam and "capitulo_idx" in lam:
            lam["capitulo"] = lam["capitulo_idx"]
        if "titular" not in lam and "titulo" in lam and lam.get("tipo") not in ("portada", "portadilla_capitulo"):
            lam["titular"] = lam["titulo"]
    # Older modular files kept the annex and a categorized glossary at the root level.
    if spec.get("anexo_qa") and not any(l.get("anexo") for l in spec["laminas"]):
        for i, qa in enumerate(spec.pop("anexo_qa"), 1):
            spec["laminas"].append({
                "tipo": "pilares", "anexo": True, "codigo": f"R{i}", "titular": qa.get("titular", qa["pregunta"]),
                "pregunta": qa["pregunta"], "criterio": qa.get("criterio_decision", ""),
                "titulo_indice": qa.get("categoria", f"Respaldo {i}").capitalize(), "resumen_indice": qa.get("resumen_indice", ""),
                "columnas": [{"estado": a["estado"].lower(), "titulo": a["titulo"], "detalle": a["detalle"]} for a in qa.get("alternativas", [])],
                "notas": qa.get("notas", f"Respaldo R{i}."),
            })
    # Definitions live at the foot of the slide where a term first appears (no glossary slide).
    terms = list(spec.get("terminos", []))
    if spec.get("glosario"):
        for cat in spec.pop("glosario"):
            terms.extend(cat.get("terminos", []) if isinstance(cat, dict) and "terminos" in cat else [cat])
    kept = []
    for lam in spec["laminas"]:
        if lam.get("tipo") == "glosario":
            terms.extend(lam.get("terminos", []))
        else:
            kept.append(lam)
    spec["laminas"] = kept
    seen: set[str] = set()
    spec["terminos"] = [t for t in terms if not (t["termino"] in seen or seen.add(t["termino"]))]
    has_annex = any(l.get("anexo") for l in spec["laminas"])
    has_index = any(l.get("tipo") == "indice_qa" for l in spec["laminas"])
    if has_annex and not has_index:
        pos = next(i for i, l in enumerate(spec["laminas"]) if l.get("anexo"))
        spec["laminas"].insert(pos, {"tipo": "indice_qa", "titular": "Láminas de respaldo para responder preguntas del comité", "notas": "Índice Q&A: cada tarjeta salta a su respaldo y cada respaldo vuelve aquí o al cierre."})
    return spec


def load_catalog() -> dict[str, Any]:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def icon_path(catalog: dict[str, Any], icon_type: str, icon_id: str) -> Path:
    if icon_type in ("core", "category"):
        group = "core_icons" if icon_type == "core" else "category_icons"
        for item in catalog[group]:
            if item["id"] == icon_id:
                return ROOT / item["png"]
        raise ValueError(f"Icono {icon_type} no catalogado: '{icon_id}'")
    if icon_type == "legacy":
        approved = {item["id"]: item for item in catalog.get("legacy_semantic", {}).get("icons", [])}
        if icon_id not in approved:
            raise ValueError(f"Icono legacy no aprobado: '{icon_id}'. Solo se permiten los de catalog.json -> legacy_semantic.")
        return ROOT / approved[icon_id]["png"]
    if icon_type == "community":
        approved = {item["id"]: item for item in catalog.get("community_icons", {}).get("icons", [])}
        if icon_id not in approved:
            raise ValueError(f"Icono community no catalogado: '{icon_id}'. Consulta catalog.json -> community_icons.")
        return ROOT / approved[icon_id]["png"]
    raise ValueError(f"Tipo de icono no soportado para insertar en láminas: '{icon_type}' (usa core, category, legacy aprobado o community)")


PAYBACK_RE = re.compile(r"(\d+)\s*meses", re.IGNORECASE)


def validate_spec(spec: dict[str, Any], catalog: dict[str, Any]) -> None:
    if "titulo_presentacion" not in spec:
        raise ValueError("Falta clave obligatoria en la raíz del JSON: 'titulo_presentacion'")
    laminas = spec.get("laminas")
    if not isinstance(laminas, list) or len(laminas) < 3:
        raise ValueError("'laminas' debe ser una lista con al menos 3 elementos.")
    n_ch = len(spec.get("capitulos", []))
    codes = set()
    for i, lam in enumerate(laminas):
        tipo = lam.get("tipo")
        where = f"laminas[{i}] ({tipo})"
        if tipo not in SUPPORTED_TYPES:
            raise ValueError(f"Tipo de lámina no soportado en {where}")
        if not str(lam.get("notas", "")).strip():
            raise ValueError(f"Falta campo obligatorio 'notas' en {where}")
        if lam.get("anexo"):
            code = lam.get("codigo")
            if not code:
                raise ValueError(f"{where}: las láminas de anexo requieren 'codigo' (R1, R2...)")
            codes.add(code)
        elif tipo not in ("portada", "agenda", "mapa_mental", "indice_qa", "glosario"):
            ch = lam.get("capitulo")
            if not isinstance(ch, int) or not (1 <= ch <= n_ch):
                raise ValueError(f"{where}: 'capitulo' debe ser un entero entre 1 y {n_ch}")
        for svc in _all_services(lam):
            if svc.get("icon_type") and svc.get("icon_id"):
                icon_path(catalog, svc["icon_type"], svc["icon_id"])
        if tipo == "arquitectura" and not lam.get("servicios_2026"):
            zonas = lam.get("zonas")
            if not isinstance(zonas, list) or not zonas:
                raise ValueError(f"{where}: necesita 'servicios_2026' o 'zonas' con 'servicios'")
            for zi, z in enumerate(zonas, 1):
                if not isinstance(z, dict) or not z.get("servicios"):
                    raise ValueError(f"{where}: zonas[{zi}] debe incluir lista no vacía 'servicios' (no 'nodos')")
        if tipo in ("kpi_heroe", "resumen_impacto") and not (1 <= len(lam.get("kpis") or lam.get("metricas") or []) <= 3):
            raise ValueError(f"{where}: se esperan entre 1 y 3 cifras héroe")
        if tipo == "caso_financiero":
            if not lam.get("inversion_inicial"):
                raise ValueError(f"{where}: declara 'inversion_inicial' para que el payback sea verificable")
            saving = float(lam["actual"]["valor"]) - float(lam["propuesta"]["valor"])
            payback = float(lam["inversion_inicial"]) / saving
            claim = PAYBACK_RE.search(d.strip_markup(lam.get("titular", "")))
            if claim and payback > float(claim.group(1)) + 1e-9:
                raise ValueError(f"{where}: el titular promete {claim.group(1)} meses pero el payback calculado es {payback:.1f} meses")
    ms_ids = si.catalog_ids()
    for c in spec.get("capitulos", []):
        if c.get("icon_id"):
            icon_path(catalog, c.get("icon_type", "category"), c["icon_id"])
        if c.get("icono") and c["icono"] not in ms_ids:
            raise ValueError(f"Icono de capítulo desconocido: '{c['icono']}' (usa un id de assets/icons/material-symbols/catalog.json)")
    photos = {e["path"] for g in ("collected_open_web", "editorial_backgrounds", "unsplash_reference") for e in json.loads(PHOTO_MANIFEST.read_text(encoding="utf-8")).get(g, [])}
    for i, lam in enumerate(laminas):
        for key in ("tarjetas", "columnas", "fases", "pasos", "capas", "preguntas", "bloques", "nodos", "paneles"):
            for item in lam.get(key, []) or []:
                if isinstance(item, dict) and item.get("icono") and item["icono"] not in ms_ids:
                    raise ValueError(f"laminas[{i}].{key}: Material Symbol desconocido '{item['icono']}'")
        vis = lam.get("visual") or {}
        if vis.get("icono") and vis["icono"] not in ms_ids:
            raise ValueError(f"laminas[{i}].visual: Material Symbol desconocido '{vis['icono']}'")
        flujo_items = vis["flujo"].get("nodos", []) if isinstance(vis.get("flujo"), dict) else (vis.get("flujo") or [])
        cuad_raw = vis.get("cuadrante")
        cuad_items = cuad_raw.get("items", []) if isinstance(cuad_raw, dict) else (cuad_raw or [])
        if isinstance(cuad_raw, dict) and cuad_raw.get("icono_barra") and cuad_raw["icono_barra"] not in ms_ids:
            raise ValueError(f"laminas[{i}].visual.cuadrante: Material Symbol desconocido '{cuad_raw['icono_barra']}'")
        vid_items = (vis.get("video_linea") or {}).get("salidas") or []
        prob_raw = vis.get("probabilidad") or {}
        prob_icons = [prob_raw.get(k) for k in ("entrada", "motor", "salida") if isinstance(prob_raw.get(k), dict)]
        turn_raw = vis.get("turnos") or {}
        turn_icons = [turn_raw.get(k) for k in ("turno1", "turno2") if isinstance(turn_raw.get(k), dict)]
        for item in [
            *flujo_items, *cuad_items, *vid_items, *prob_icons, *turn_icons,
            *((vis.get("columnas") or {}).get("grupos") or []),
            *((vis.get("rutas") or {}).get("rutas") or []),
        ]:
            if isinstance(item, dict) and item.get("icono") and item["icono"] not in ms_ids:
                raise ValueError(f"laminas[{i}].visual: Material Symbol desconocido '{item['icono']}'")
        for k_aa in ("antes", "ahora"):
            aa_item = (vis.get("antes_ahora") or {}).get(k_aa)
            if isinstance(aa_item, dict) and aa_item.get("icono") and aa_item["icono"] not in ms_ids:
                raise ValueError(f"laminas[{i}].visual.antes_ahora.{k_aa}: Material Symbol desconocido '{aa_item['icono']}'")
        extra_lad = (vis.get("escalera") or {}).get("extra")
        if isinstance(extra_lad, dict) and extra_lad.get("icono") and extra_lad["icono"] not in ms_ids:
            raise ValueError(f"laminas[{i}].visual.escalera.extra: Material Symbol desconocido '{extra_lad['icono']}'")
        if vis.get("imagen") and vis["imagen"] not in photos:
            raise ValueError(f"laminas[{i}].visual.imagen debe ser una foto registrada en assets/photos/manifest.json: '{vis['imagen']}'")
        if vis.get("ajuste", "cubrir") not in ("cubrir", "contener"):
            raise ValueError(f"laminas[{i}].visual.ajuste debe ser 'cubrir' o 'contener': '{vis['ajuste']}'")
        wide_keys = ("cuadrante", "columnas", "escalera", "antes_ahora", "rutas", "flujo", "probabilidad", "turnos", "video_linea")
        has_wide_visual = any(vis.get(k) is not None for k in wide_keys)
        steps_cnt = len(lam.get("pasos") or [])
        if lam.get("tipo") == "concepto_visual":
            if steps_cnt == 0 and not has_wide_visual:
                raise ValueError(f"laminas[{i}] (concepto_visual): sin 'pasos' requiere un visual de ancho completo")
            if steps_cnt != 0 and not (2 <= steps_cnt <= 4):
                raise ValueError(f"laminas[{i}] (concepto_visual): usa 0 pasos (ancho completo) o entre 2 y 4 pasos")
        insignias = lam.get("insignias") or []
        if insignias:
            where = f"laminas[{i}] ({lam.get('tipo')})"
            if len(insignias) > 2:
                raise ValueError(f"{where}: usa como máximo 2 insignias")
            for ins in insignias:
                if not isinstance(ins, dict) or not str(ins.get("texto", "")).strip():
                    raise ValueError(f"{where}: cada insignia necesita 'texto'")
                if ins.get("icono") and ins["icono"] not in ms_ids:
                    raise ValueError(f"{where}.insignias: Material Symbol desconocido '{ins['icono']}'")
            needed = sum(d.pill_width(str(ins["texto"]), 10.5, pad=0.20) + (0.34 if ins.get("icono") else 0) for ins in insignias) + 0.12 * (len(insignias) - 1)
            if needed > d.CONTENT_W:
                raise ValueError(f"{where}: las insignias no caben en la fila de la píldora")
    for lam in laminas:
        for ref in lam.get("respaldos", []) or []:
            if ref not in codes:
                raise ValueError(f"Enlace a respaldo inexistente '{ref}' en lámina '{lam.get('titular', lam.get('tipo'))}'")
    slide_ids = [lam["id"] for lam in laminas if lam.get("id")]
    repeated = sorted({x for x in slide_ids if slide_ids.count(x) > 1})
    if repeated:
        raise ValueError(f"Ids de lámina repetidos: {repeated}")
    for i, lam in enumerate(laminas):
        if lam.get("tipo") == "quiz":
            _validate_quiz(lam, f"laminas[{i}] (quiz)")
        if lam.get("tipo") == "prediccion":
            _validate_prediction(lam, f"laminas[{i}] (prediccion)")
        if lam.get("tipo") == "pausa":
            _validate_pause(lam, f"laminas[{i}] (pausa)")
        if lam.get("tipo") == "mapa_progreso":
            _validate_progress_map(lam, f"laminas[{i}] (mapa_progreso)")
        if lam.get("tipo") == "origen":
            _validate_origin(lam, f"laminas[{i}] (origen)", photos)
        if lam.get("tipo") == "maqueta":
            _validate_mockup(lam, f"laminas[{i}] (maqueta)")
        if lam.get("tipo") in ("tabla", "comparativa"):
            _validate_table_cells(lam, f"laminas[{i}] ({lam.get('tipo')})")
        if lam.get("tipo") == "arbol_decision":
            _validate_decision_tree(lam, f"laminas[{i}] (arbol_decision)")
        if lam.get("tipo") == "flujo_eventos":
            _validate_event_flow(lam, f"laminas[{i}] (flujo_eventos)")
        if lam.get("tipo") == "codigo_paso":
            _validate_code_steps(lam, f"laminas[{i}] (codigo_paso)")
        if lam.get("tipo") == "caza_error":
            _validate_bug_hunt(lam, f"laminas[{i}] (caza_error)")
        if lam.get("tipo") == "terminal_paso":
            _validate_terminal_steps(lam, f"laminas[{i}] (terminal_paso)")
        if lam.get("tipo") == "linea_instancias":
            _validate_instance_timeline(lam, f"laminas[{i}] (linea_instancias)")
        if lam.get("tipo") == "anatomia_pregunta":
            _validate_question_anatomy(lam, f"laminas[{i}] (anatomia_pregunta)")
        if lam.get("tipo") == "completa_comando":
            _validate_fill_command(lam, f"laminas[{i}] (completa_comando)")
        if lam.get("tipo") == "matriz_permisos":
            _validate_permission_matrix(lam, f"laminas[{i}] (matriz_permisos)")
        if lam.get("tipo") == "ordena_pasos":
            _validate_order_steps(lam, f"laminas[{i}] (ordena_pasos)")
        if lam.get("tipo") == "mito_realidad":
            _validate_myth_reality(lam, f"laminas[{i}] (mito_realidad)")
        if lam.get("tipo") == "capas_imagen":
            _validate_image_layers(lam, f"laminas[{i}] (capas_imagen)")
        if lam.get("tipo") == "pipeline_cicd":
            _validate_pipeline_cicd(lam, f"laminas[{i}] (pipeline_cicd)")
        if lam.get("tipo") == "duelo_plataformas":
            _validate_platform_duel(lam, f"laminas[{i}] (duelo_plataformas)")
        if lam.get("tipo") == "ciclo_contenedor":
            _validate_container_cycle(lam, f"laminas[{i}] (ciclo_contenedor)")
        if lam.get("tipo") == "cascada_iam":
            _validate_iam_cascade(lam, f"laminas[{i}] (cascada_iam)")
        if lam.get("tipo") == "divisor_trafico":
            _validate_traffic_splitter(lam, f"laminas[{i}] (divisor_trafico)")
        if lam.get("tipo") == "laboratorio_prompt":
            _validate_prompt_lab(lam, f"laminas[{i}] (laboratorio_prompt)")
        if lam.get("tipo") == "selector_modelo":
            _validate_model_selector(lam, f"laminas[{i}] (selector_modelo)")
        if lam.get("tipo") == "anatomia_agente":
            _validate_agent_anatomy(lam, f"laminas[{i}] (anatomia_agente)")
        if lam.get("tipo") == "bucle_reconciliacion":
            _validate_reconcile_loop(lam, f"laminas[{i}] (bucle_reconciliacion)")
        if lam.get("tipo") == "selector_etiquetas":
            _validate_label_selector(lam, f"laminas[{i}] (selector_etiquetas)")
        if lam.get("tipo") == "rollout_en_vivo":
            _validate_rollout(lam, f"laminas[{i}] (rollout_en_vivo)")
        if lam.get("tipo") == "detective_sintomas":
            _validate_symptom_detective(lam, f"laminas[{i}] (detective_sintomas)")
        if lam.get("tipo") == "reto_pistas":
            _validate_hint_challenge(lam, f"laminas[{i}] (reto_pistas)")
        if lam.get("progreso") is not None:
            _validate_footer_progress(lam, f"laminas[{i}] ({lam.get('tipo')})")
        for ref in lam.get("referencias", []) or []:
            if ref not in slide_ids:
                raise ValueError(f"laminas[{i}]: la referencia '{ref}' no apunta a ningún 'id' de lámina")


def _validate_table_cells(lam: dict[str, Any], where: str) -> None:
    for ri, row in enumerate(lam.get("filas") or []):
        for ci, cell in enumerate(row):
            if isinstance(cell, dict):
                value = _semaforo_value(cell)
                if value not in SEMAFORO_COLORS:
                    raise ValueError(f"{where}: la celda de la fila {ri + 1}, columna {ci + 1} usa el semáforo '{cell.get('semaforo')}': elige verde, amarillo o rojo")
                if not str(cell.get("texto", "")).strip():
                    raise ValueError(f"{where}: la celda con semáforo de la fila {ri + 1}, columna {ci + 1} necesita 'texto'")


def _validate_prediction(lam: dict[str, Any], where: str) -> None:
    opts = lam.get("opciones") or []
    if not 2 <= len(opts) <= 4:
        raise ValueError(f"{where}: usa entre 2 y 4 'opciones'")
    if any(not str(o.get("texto", "")).strip() for o in opts):
        raise ValueError(f"{where}: cada opción necesita 'texto'")
    if not any(o.get("correcta") for o in opts):
        raise ValueError(f"{where}: marca al menos una opción con 'correcta': true")
    if not str(lam.get("explicacion", "")).strip():
        raise ValueError(f"{where}: falta 'explicacion'")
    _validate_motivos(opts, "correcta", where)


def _validate_motivos(opts: list[dict[str, Any]], correct_key: str, where: str) -> None:
    """With any motivo, every wrong option carries one and a correct option carries none."""
    if not any("motivo" in o for o in opts):
        return
    for o in opts:
        has = bool(str(o.get("motivo") or "").strip())
        name = o.get("letra") or (opts.index(o) + 1)
        if o.get(correct_key) and "motivo" in o:
            raise ValueError(f"{where}: la opción correcta {name} no lleva 'motivo' (su razón va en 'explicacion')")
        if not o.get(correct_key) and not has:
            raise ValueError(f"{where}: si una opción lleva 'motivo', toda opción incorrecta lo lleva, falta en {name}")


PAUSE_ACTION_W = (d.X1 - (d.X0 + 3.9)) - 0.8


def _validate_pause(lam: dict[str, Any], where: str) -> None:
    minutos = lam.get("minutos")
    if not isinstance(minutos, int) or isinstance(minutos, bool) or not 1 <= minutos <= 15:
        raise ValueError(f"{where}: 'minutos' debe ser un entero entre 1 y 15")
    acciones = lam.get("acciones") or []
    if not 2 <= len(acciones) <= 3:
        raise ValueError(f"{where}: usa entre 2 y 3 'acciones'")
    if any(not str(a.get("texto", "")).strip() or not str(a.get("icono", "")).strip() for a in acciones):
        raise ValueError(f"{where}: cada acción necesita 'texto' e 'icono'")
    for a in acciones:
        lines = len(d.wrap_lines(a["texto"], 16, PAUSE_ACTION_W - 0.02, d.FONT["semibold"]))
        if lines * d.line_height_in(16) > 0.75:
            raise ValueError(f"{where}: la acción '{a['texto']}' no cabe en su fila")
    if not str(lam.get("al_volver", "")).strip():
        raise ValueError(f"{where}: falta 'al_volver'")


def _tree_leaves(node: dict[str, Any]) -> int:
    return 1 if "respuesta" in node else _tree_leaves(node["si"]) + _tree_leaves(node["no"])


def _validate_tree_node(node: Any, where: str, questions: int, ms_ids: set[str]) -> None:
    if not isinstance(node, dict):
        raise ValueError(f"{where}: cada rama del 'arbol' debe ser una pregunta o una respuesta")
    if "respuesta" in node:
        if not str(node["respuesta"]).strip():
            raise ValueError(f"{where}: cada respuesta del 'arbol' necesita texto")
        if node.get("icono") and node["icono"] not in ms_ids:
            raise ValueError(f"{where}: Material Symbol desconocido '{node['icono']}' en el 'arbol'")
        return
    if not str(node.get("pregunta", "")).strip():
        raise ValueError(f"{where}: cada pregunta del 'arbol' necesita texto")
    if questions > 3:
        raise ValueError(f"{where}: el 'arbol' admite como máximo 3 preguntas en un mismo camino")
    if "si" not in node or "no" not in node:
        raise ValueError(f"{where}: cada pregunta del 'arbol' necesita las ramas 'si' y 'no'")
    for branch in ("si", "no"):
        _validate_tree_node(node[branch], where, questions + 1, ms_ids)


def _validate_decision_tree(lam: dict[str, Any], where: str) -> None:
    tree = lam.get("arbol")
    if not isinstance(tree, dict) or "pregunta" not in tree:
        raise ValueError(f"{where}: el 'arbol' debe empezar con una pregunta")
    _validate_tree_node(tree, where, 1, si.catalog_ids())
    if not 2 <= _tree_leaves(tree) <= 5:
        raise ValueError(f"{where}: el 'arbol' necesita entre 2 y 5 respuestas")


def _validate_event_flow(lam: dict[str, Any], where: str) -> None:
    layout = lam.get("disposicion", "fila")
    if layout not in ("fila", "estrella"):
        raise ValueError(f"{where}: 'disposicion' debe ser 'fila' o 'estrella'")
    nodes = lam.get("nodos") or []
    if not 3 <= len(nodes) <= 6:
        raise ValueError(f"{where}: usa entre 3 y 6 'nodos'")
    if any(not str(n.get("id", "")).strip() or not str(n.get("titulo", "")).strip() for n in nodes):
        raise ValueError(f"{where}: cada nodo necesita 'id' y 'titulo'")
    ids = [n["id"] for n in nodes]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{where}: los 'id' de los nodos deben ser únicos")
    events = lam.get("eventos") or []
    if not 2 <= len(events) <= 5:
        raise ValueError(f"{where}: usa entre 2 y 5 'eventos'")
    for k, e in enumerate(events, 1):
        if e.get("desde") not in ids or e.get("hasta") not in ids or e["desde"] == e["hasta"]:
            raise ValueError(f"{where}: el evento {k} necesita 'desde' y 'hasta' que sean nodos distintos")
        if not str(e.get("evento", "")).strip() or not str(e.get("detalle", "")).strip():
            raise ValueError(f"{where}: el evento {k} necesita 'evento' y 'detalle'")
        if layout == "estrella" and ids[0] not in (e["desde"], e["hasta"]):
            raise ValueError(f"{where}: en la disposición estrella el evento {k} debe tocar al primer nodo")


def _validate_code_steps(lam: dict[str, Any], where: str) -> None:
    lines = lam.get("lineas") or []
    if not 3 <= len(lines) <= 18:
        raise ValueError(f"{where}: usa entre 3 y 18 'lineas'")
    focos = lam.get("focos") or []
    if not 2 <= len(focos) <= 5:
        raise ValueError(f"{where}: usa entre 2 y 5 'focos'")
    for k, f in enumerate(focos, 1):
        desde, hasta = f.get("desde"), f.get("hasta")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (desde, hasta)) or not 1 <= desde <= hasta <= len(lines):
            raise ValueError(f"{where}: en 'focos', el foco {k} debe cumplir 1 <= desde <= hasta <= {len(lines)} (número de 'lineas')")
        if not str(f.get("titulo", "")).strip() or not str(f.get("detalle", "")).strip():
            raise ValueError(f"{where}: el foco {k} necesita 'titulo' y 'detalle'")


def _validate_footer_progress(lam: dict[str, Any], where: str) -> None:
    prog = lam.get("progreso")
    if not isinstance(prog, dict):
        raise ValueError(f"{where}: 'progreso' debe ser un objeto con 'actual' y 'total'")
    actual, total = prog.get("actual"), prog.get("total")
    is_int = lambda v: isinstance(v, int) and not isinstance(v, bool)  # noqa: E731
    if not is_int(actual) or not is_int(total) or not 1 <= actual <= total <= 8:
        raise ValueError(f"{where}: 'progreso' debe cumplir 1 <= actual <= total <= 8")


def _progress_inset(m: int) -> float:
    """Generous outer inset on 2-4 node steppers so edge labels keep symmetric width and safe margin."""
    if m <= 3:
        return 1.45
    if m == 4:
        return 1.25
    if m <= 6:
        return 0.95
    return 0.75


def _progress_title_width(m: int, cx: float, alternate: bool = False) -> float:
    """Title width that still centers under the node without leaving the content margins."""
    inset = _progress_inset(m)
    spacing = (d.CONTENT_W - 2 * inset) / (m - 1)
    reach = (2 * spacing - 0.15) if alternate else min(2.2, spacing - 0.15)
    return min(reach, 2 * (cx - d.X0), 2 * (d.X1 - cx))


def _progress_alternates(titles: list[str], m: int) -> bool:
    """True when the titles need two lines at a width too narrow for neighbors, so they alternate above and below."""
    inset = _progress_inset(m)
    spacing = (d.CONTENT_W - 2 * inset) / (m - 1)
    return any(
        len(d.wrap_lines(t, 14, _progress_title_width(m, d.X0 + inset + i * spacing), d.FONT["semibold"])) > 2
        for i, t in enumerate(titles)
    )


def _validate_progress_map(lam: dict[str, Any], where: str) -> None:
    bloques = lam.get("bloques") or []
    if not 2 <= len(bloques) <= 8:
        raise ValueError(f"{where}: usa entre 2 y 8 'bloques'")
    if any(not str(b.get("titulo", "")).strip() for b in bloques):
        raise ValueError(f"{where}: cada bloque necesita 'titulo'")
    actual = lam.get("actual")
    if not isinstance(actual, int) or isinstance(actual, bool) or not 1 <= actual <= len(bloques):
        raise ValueError(f"{where}: 'actual' debe ser un entero entre 1 y {len(bloques)}")
    if not str(lam.get("meta", "")).strip():
        raise ValueError(f"{where}: falta 'meta'")
    m = len(bloques)
    inset = _progress_inset(m)
    spacing = (d.CONTENT_W - 2 * inset) / (m - 1)
    alternate = _progress_alternates([b["titulo"] for b in bloques], m)
    for i, b in enumerate(bloques):
        cx = d.X0 + inset + i * spacing
        tw = _progress_title_width(m, cx, alternate)
        if len(d.wrap_lines(b["titulo"], 14, tw, d.FONT["semibold"])) > 2:
            raise ValueError(f"{where}: el título del bloque {i + 1} no cabe en dos líneas: '{b['titulo']}'")


def _validate_quiz(lam: dict[str, Any], where: str) -> None:
    alts = lam.get("alternativas") or []
    if not any(kind == "text" for kind, _ in quiz_stem_blocks(lam)):
        raise ValueError(f"{where}: falta el texto de 'pregunta'")
    if not 2 <= len(alts) <= 6:
        raise ValueError(f"{where}: usa entre 2 y 6 'alternativas'")
    letters = [a.get("letra") for a in alts]
    if len(set(letters)) != len(letters) or not all(letters):
        raise ValueError(f"{where}: cada alternativa necesita una 'letra' única")
    if not any(a.get("correcta") for a in alts):
        raise ValueError(f"{where}: marca al menos una alternativa con 'correcta': true")
    if not str(lam.get("explicacion", "")).strip():
        raise ValueError(f"{where}: falta 'explicacion'")
    claves = lam.get("claves") or []
    paras = [t for kind, v in quiz_stem_blocks(lam) if kind == "text" for t in v]
    stem = " ".join(paras)
    if len(claves) > 3 or any(not str(k).strip() or not any(k in t for t in paras) for k in claves):
        raise ValueError(f"{where}: 'claves' lleva hasta 3 frases copiadas tal cual de 'pregunta'")
    if claves and ("[[" in stem or "{{" in stem):
        raise ValueError(f"{where}: con 'claves', 'pregunta' no puede llevar [[ ni {{{{")
    if lam.get("resumen") is not None and not 1 <= words(str(lam["resumen"])) <= QUIZ_SUMMARY_WORDS:
        raise ValueError(f"{where}: 'resumen' necesita entre 1 y {QUIZ_SUMMARY_WORDS} palabras")
    images = [v for kind, v in quiz_stem_blocks(lam) if kind == "image"] + [i for a in alts for i in _as_list(a.get("imagen"))]
    missing = [i for i in images if not quiz_image_path(i).exists()]
    if missing:
        raise ValueError(f"{where}: no existen las imágenes {missing}")
    _validate_motivos(alts, "correcta", where)
    empty = [a.get("letra") for a in alts if not _quiz_paras(a.get("texto", "")) and not a.get("imagen")]
    if empty:
        raise ValueError(f"{where}: las alternativas {empty} no tienen texto ni imagen")
    if len(d.wrap_lines(lam.get("titular", ""), QUIZ_TITLE_SIZES[-1], d.CONTENT_W, d.FONT["medium"])) > 1:
        raise ValueError(f"{where}: el titular debe caber en una línea: '{lam.get('titular', '')}'")


def _all_services(lam: dict[str, Any]) -> list[dict[str, Any]]:
    out = list(lam.get("servicios_2026", []) or [])
    for z in lam.get("zonas", []) or []:
        out.extend(z.get("servicios", []))
    for c in lam.get("capas", []) or []:
        out.append(c)
    for c in lam.get("columnas", []) or []:
        if isinstance(c, dict):
            out.append(c)
    return out


# ---------------------------------------------------------------------------
# Deck context and shared chrome
# ---------------------------------------------------------------------------

class Deck:
    def __init__(self, spec: dict[str, Any], catalog: dict[str, Any]):
        self.spec = spec
        self.catalog = catalog
        self.chapters = [c["titulo"] for c in spec.get("capitulos", [])]
        self.brand = spec.get("pie_marca") or " | ".join(x for x in (spec.get("organizacion_autora", ""), spec.get("titulo_corto") or spec["titulo_presentacion"]) if x)
        self.slides: list[tuple[dict[str, Any], Any]] = []
        self.by_code: dict[str, Any] = {}
        self.by_id: dict[str, tuple[Any, int, dict[str, Any]]] = {}
        self.special: dict[str, Any] = {}
        self.anims: dict[int, list[dict[str, Any]]] = {}
        self.icon_sets: set[str] = set()
        self.credit_box: Any = None
        self.photo_notes: dict[int, list[str]] = {}
        self.badge_left: dict[int, float] = {}
        self.learning = spec.get("modo_uso") in LEARNING_MODES or spec.get("modo_visual") == "aprendizaje"
        self.reveal = spec.get("transiciones", {}).get("revelado") or ("clic" if self.learning else "cascada")
        self.chapter_icons = [c.get("icono") for c in spec.get("capitulos", [])]
        self.chapter_specs = spec.get("capitulos", [])
        self.terms = {t["termino"]: t["definicion"] for t in spec.get("terminos", [])}
        self.inplace: dict[int, set[str]] = {}
        self.photos_used: list[str] = []
        manifest = json.loads(PHOTO_MANIFEST.read_text(encoding="utf-8"))
        self.photo_meta = {e["path"]: e for g in ("collected_open_web", "editorial_backgrounds", "unsplash_reference") for e in manifest.get(g, [])}

    def chapter_color(self, ch: int | None) -> str:
        if not isinstance(ch, int) or ch < 1:
            return "green"
        spec = self.chapter_specs[ch - 1] if ch <= len(self.chapter_specs) else {}
        return color_name(spec.get("color"), CHAPTER_COLORS[(ch - 1) % 4])

    def chapter_mark(self, slide: Any, ch: int, x: float, y: float, size: float, ring: Any = None, context: str = "section") -> list[Any]:
        """Chapter icon with the same names on every slide, so Morph grows, shrinks and recolors it.

        Material Symbols (default, "icono") are recolored to blend with the background:
        pill = white or dark on the chapter color, agenda = chapter color on a tinted circle,
        section = chapter color on a white circle. GCP icons (icon_id) keep their official
        colors and always sit on a white circle.
        """
        spec = self.chapter_specs[ch - 1] if 0 < ch <= len(self.chapter_specs) else {}
        color = self.chapter_color(ch)
        fill, fg = d.chip_colors(color, 10.5)
        on_white = d.text_color(color, 10.0, False)
        shapes: list[Any] = []
        if spec.get("icono") and context == "pill":
            pad = size * 0.12
            shapes += self.symbol(slide, spec["icono"], x + pad, y + pad, size - 2 * pad, chip=False, label=f"!!Chapter icon {ch}|material")
            shapes[-1].fill.fore_color.rgb = fg
            return shapes
        circle_fill = d.tint(fill, 0.85) if (context == "agenda" and spec.get("icono")) else d.C["bg_content"]
        shapes.append(d.rect(slide, x, y, size, size, fill=circle_fill, line=ring, line_pt=1.5 if ring is not None else 1.0, shape_type=MSO_SHAPE.OVAL, label=f"!!Chapter icon {ch} circle"))
        pad = size * 0.2
        if spec.get("icono"):
            shapes += self.symbol(slide, spec["icono"], x + pad, y + pad, size - 2 * pad, chip=False, label=f"!!Chapter icon {ch}|material")
            shapes[-1].fill.fore_color.rgb = on_white
        elif spec.get("icon_id"):
            itype = spec.get("icon_type", "category")
            self.icon_sets.add(itype)
            pic = d.picture(slide, icon_path(self.catalog, itype, spec["icon_id"]), x + pad, y + pad, size - 2 * pad)
            d.name(pic, f"!!Chapter icon {ch}|{ICON_STYLE[itype]}")
            shapes.append(pic)
        return shapes

    def anim(self, slide: Any, shapes: list[Any], effect: str = "fade", follow: bool = False) -> None:
        shapes = [s for s in shapes if s is not None]
        if shapes:
            trigger = "click" if self.reveal == "clic" and not follow else "after"
            self.anims.setdefault(id(slide), []).append({"shapes": shapes, "effect": effect, "trigger": trigger})

    def symbol(self, slide: Any, icon_id: str, x: float, y: float, size: float, color: str = "blue", chip: bool = True, label: str | None = None) -> list[Any]:
        """Material Symbol as a native vector shape, optionally inside a tinted circle."""
        self.icon_sets.add("material")
        tone = d.C[d.TEXT_SAFE.get(color, color)] if color in d.TEXT_SAFE else d.C[color]
        if not chip:
            return [si.add_icon(slide, icon_id, x, y, size, tone, label or f"Symbol|{icon_id}")]
        circle = d.rect(slide, x, y, size, size, fill=d.tint(d.C[color], 0.86), shape_type=MSO_SHAPE.OVAL, label=label or f"Symbol chip|{icon_id}")
        pad = size * 0.22
        return [circle, si.add_icon(slide, icon_id, x + pad, y + pad, size - 2 * pad, tone, f"Symbol|{icon_id}")]

    def photo(self, slide: Any, rel_path: str, x: float, y: float, w: float, h: float, fit: str = "cubrir") -> list[Any]:
        """Photo with rounded corners and an author and license caption. "cubrir" crops it to fill the box,
        "contener" keeps the whole image, centered on a light card, for screenshots."""
        from PIL import Image

        path = ROOT / rel_path
        with Image.open(path) as im:
            iw, ih = im.size
        extra: list[Any] = []
        if fit == "contener":
            extra = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Photo card")]
            inner_w, inner_h = w - 0.24, h - 0.24
            scale = min(inner_w / iw, inner_h / ih)
            pw, ph = iw * scale, ih * scale
            pic = slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
        else:
            pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
            box_ratio, img_ratio = w / h, iw / ih
            if img_ratio > box_ratio:
                cut = (1 - box_ratio / img_ratio) / 2
                pic.crop_left = pic.crop_right = cut
            else:
                cut = (1 - img_ratio / box_ratio) / 2
                pic.crop_top = pic.crop_bottom = cut
        pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
        geom = pic._element.spPr.find(qn("a:prstGeom"))
        av = geom.find(qn("a:avLst"))
        if av is None:
            av = etree.SubElement(geom, qn("a:avLst"))
        etree.SubElement(av, qn("a:gd"), name="adj", fmla="val 5000")
        d.name(pic, f"Photo|{rel_path}")
        meta = self.photo_meta.get(rel_path, {})
        author = str(meta.get("author", "Autor sin registrar"))
        if "," in author and len(author) > 40:
            author = author.split(",")[0].strip() + " y otros"
        credit = f"Foto: {author}, {meta.get('license', 'licencia en manifest.json')}, {meta.get('source_url', 'ver assets/photos/manifest.json')}"
        self.photo_notes.setdefault(id(slide), []).append(credit)
        self.photos_used.append(rel_path)
        return extra + [pic]

    def portrait(self, slide: Any, rel_path: str, x: float, y: float, size: float, focus: tuple[float, float] = (0.5, 0.4)) -> Any:
        """Photo cropped to a circle of `size` inches. `focus` is the crop center as fractions of the photo."""
        from PIL import Image

        path = ROOT / rel_path
        with Image.open(path) as im:
            iw, ih = im.size
        pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(size), Inches(size))
        fx, fy = focus
        if iw >= ih:
            span = ih / iw
            left = min(max(fx - span / 2, 0.0), 1 - span)
            pic.crop_left, pic.crop_right = left, 1 - span - left
        else:
            span = iw / ih
            top = min(max(fy - span / 2, 0.0), 1 - span)
            pic.crop_top, pic.crop_bottom = top, 1 - span - top
        pic.auto_shape_type = MSO_SHAPE.OVAL
        d.name(pic, f"Photo|{rel_path}")
        meta = self.photo_meta.get(rel_path, {})
        author = str(meta.get("author", "Autor sin registrar"))
        credit = f"Foto: {author}, {meta.get('license', 'licencia en manifest.json')}, {meta.get('source_url', 'ver assets/photos/manifest.json')}"
        self.photo_notes.setdefault(id(slide), []).append(credit)
        self.photos_used.append(rel_path)
        return pic

    def icon(self, slide: Any, icon_type: str, icon_id: str, x: float, y: float, size: float, group: str) -> Any:
        path = icon_path(self.catalog, icon_type, icon_id)
        self.icon_sets.add(icon_type)
        pic = d.picture(slide, path, x, y, size)
        d.name(pic, f"Icon|{ICON_STYLE[icon_type]}|{group}|{icon_id}")
        return pic


def style_title(slide: Any, content: str, box: tuple[float, float, float, float] = TITLE_BOX, sizes: tuple[float, ...] = (28, 27, 26), color: Any = None, emphasis_on: str = "bg_content", max_lines: int = 2, spacing: float = 1.08, anchor: MSO_ANCHOR = MSO_ANCHOR.TOP, accent: str = "blue") -> Any:
    title = slide.shapes.title
    x, y, w, h = box
    title.left, title.top, title.width, title.height = Inches(x), Inches(y), Inches(w), Inches(h)
    size = sizes[-1]
    for s in sizes:
        if len(d.wrap_lines(content, s, w - 0.02, d.FONT["medium"])) <= max_lines:
            size = s
            break
    d.fill_text(title.text_frame, content, size, color or d.C["text_primary"], "medium", PP_ALIGN.LEFT, anchor, spacing=spacing, markup=True, emphasis_on=emphasis_on, accent=accent)
    d.name(title, "!!Title")
    return title


def prune_placeholders(slide: Any) -> None:
    for ph in list(slide.placeholders):
        if ph.placeholder_format.type not in (1, 3):  # keep TITLE / CENTER_TITLE
            ph._element.getparent().remove(ph._element)


def chapter_pill(deck: Deck, slide: Any, section: str, subtopic: str, color: str, ch: int | None = None) -> list[Any]:
    """Context pill 'Sección | Subtema' in the chapter color, with the chapter icon inside the solid half."""
    fill, fg = d.chip_colors(color, 10.5)
    size = float(d.TYPE_SCALE["label.pill"]["size_pt"])
    h = d.PILL_H
    has_icon = ch is not None and 0 < ch <= len(deck.chapter_specs) and (deck.chapter_specs[ch - 1].get("icon_id") or deck.chapter_specs[ch - 1].get("icono"))
    icon_w = 0.3 if has_icon else 0.0
    left_w = d.pill_width(section, size, pad=0.18) + icon_w
    right_w = d.pill_width(subtopic, size, pad=0.18) if subtopic else 0.0
    outer = d.rect(slide, d.X0, d.M_TOP, left_w + right_w, h, fill=d.C["bg_content"], line=fill, line_pt=1.5, radius=h / 2, label="!!Context pill")
    inner = d.rect(slide, d.X0, d.M_TOP, left_w + (h / 2 if subtopic else 0), h, fill=fill, line=fill, line_pt=1.5, radius=h / 2, label="!!Context pill section")
    shapes = [outer, inner]
    if has_icon:
        shapes += deck.chapter_mark(slide, ch, d.X0 + 0.05, d.M_TOP + 0.03, h - 0.06, context="pill")
    shapes.append(d.text(slide, d.X0 + icon_w, d.M_TOP, left_w - icon_w, h, section, size, fg, "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Context section text", wrap=False))
    if subtopic:
        shapes.append(d.text(slide, d.X0 + left_w + 0.06, d.M_TOP, right_w, h, subtopic, size, d.C["text_primary"], "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="!!Context subtopic text", wrap=False))
    return shapes


def content_chrome(deck: Deck, slide: Any, lam: dict[str, Any], number: int, section: str, subtopic: str, accent: str = "blue") -> None:
    ch = lam.get("capitulo") if not lam.get("anexo") and lam["tipo"] != "indice_qa" else None
    color = deck.chapter_color(ch) if ch else accent
    chapter_pill(deck, slide, section, subtopic, color, ch)
    style_title(slide, lam.get("titular") or lam.get("titulo", ""), accent=color)
    draw_badges(deck, slide, lam)
    d.footer(slide, deck.brand, f"{number:02d}")


def draw_badges(deck: Deck, slide: Any, lam: dict[str, Any]) -> None:
    """Right-aligned badges on the pill row, drawn right to left; badge_left feeds add_buttons."""
    items = lam.get("insignias") or []
    right = d.X1
    for k, ins in enumerate(items, 1):
        texto = str(ins.get("texto", ""))
        icono = ins.get("icono")
        cname = color_name(ins.get("color"), "yellow")
        size = 10.5
        w = d.pill_width(texto, size, pad=0.20) + (0.34 if icono else 0)
        x = right - w
        d.rect(slide, x, d.M_TOP, w, d.PILL_H, fill=d.C["bg_content"], line=d.C[cname], line_pt=1.25, radius=d.PILL_H / 2, label=f"!!Badge {k}")
        fg = d.text_color(cname, size, True)
        if icono:
            si.add_icon(slide, icono, x + 0.12, d.M_TOP + 0.05, 0.22, fg, f"!!Badge {k} icon")
        d.text(slide, x + (0.38 if icono else 0.14), d.M_TOP, w - (0.46 if icono else 0.24), d.PILL_H, texto, size, fg, "medium", anchor=MSO_ANCHOR.MIDDLE, spacing=1.0, wrap=False, label=f"!!Badge {k} text")
        deck.badge_left[id(slide)] = x
        right = x - 0.12


def footer_progress(deck: Deck, slide: Any, lam: dict[str, Any]) -> None:
    prog = lam["progreso"]
    actual, total = prog["actual"], prog["total"]
    w, h, gap = 0.26, 0.08, 0.05
    y = d.Y_FOOTER + 0.09
    last_right = d.X1 - 0.75
    for i in range(1, total + 1):
        x = last_right - (total - i + 1) * w - (total - i) * gap
        if i < actual:
            fill = d.C["green"]
        elif i == actual:
            fill = d.C[deck.chapter_color(lam.get("capitulo"))]
        else:
            fill = d.C["border"]
        d.rect(slide, x, y, w, h, fill=fill, label=f"!!Footer progress {i}")
    first_x = last_right - total * w - (total - 1) * gap
    d.text(slide, first_x - 0.12 - 1.4, d.Y_FOOTER, 1.4, 0.26, f"Bloque {actual} de {total}",
           d.TYPE_SCALE["meta.footer"]["size_pt"], d.C["text_secondary"], "regular", PP_ALIGN.RIGHT,
           MSO_ANCHOR.MIDDLE, wrap=False, label="!!Footer progress label")


def band(slide: Any, y: float, h: float, content: str, size: float = 15, accent: str = "blue", icon_id: str | None = None) -> list[Any]:
    bg = d.rect(slide, d.X0, y, d.CONTENT_W, h, fill=d.C["bg_architecture"], radius=0.12)
    bar = d.rect(slide, d.X0 + 0.10, y + 0.10, 0.05, max(0.18, h - 0.20), fill=d.C[accent], radius=0.025)
    shapes = [bg, bar]
    tx = d.X0 + 0.3
    if icon_id:
        tone = d.C[d.TEXT_SAFE.get(accent, accent)]
        shapes.append(si.add_icon(slide, icon_id, d.X0 + 0.25, y + (h - 0.34) / 2, 0.34, tone, f"Symbol|{icon_id}"))
        tx = d.X0 + 0.75
    s = d.fit_size(content, d.X1 - tx - 0.2, h - 0.1, (size, size - 1, size - 2, 13), d.FONT["medium"])
    shapes.append(d.text(slide, tx, y, d.X1 - tx - 0.2, h, content, s, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, markup=True))
    return shapes


# ---------------------------------------------------------------------------
# Renderers M01..M12 and auxiliary types
# ---------------------------------------------------------------------------

def r_cover(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = d.C["bg_cover"]
    label = lam.get("etiqueta") or "Edición 2026"
    title = style_title(slide, lam["titulo"], (d.X0, 2.0, 8.4, 2.15), (58, 56, 54, 52), d.C["text_inverse"], "bg_cover", 2, 1.04, MSO_ANCHOR.BOTTOM)
    size = title.text_frame.paragraphs[0].runs[0].font.size.pt
    n_lines = len(d.wrap_lines(lam["titulo"], size, 8.38, d.FONT["medium"]))
    pill_y = 4.15 - n_lines * d.line_height_in(size, 1.04) - 0.55
    d.pill(slide, d.X0, pill_y, label, None, d.C["text_inverse"], d.C["text_inverse"], 1.0, label_name="Cover pill")
    sub = lam.get("subtitulo", "")
    s = d.fit_size(sub, 7.9, 0.4, (18, 17, 16), d.FONT["regular"])
    d.text(slide, d.X0, 4.4, 7.9, 0.45, sub, s, d.C["text_on_dark_muted"], "regular", label="Cover subtitle")
    meta = " | ".join(x for x in (deck.spec.get("organizacion_autora", ""), deck.spec.get("fecha_estimacion", "")) if x)
    if meta:
        d.text(slide, d.X0, d.Y_FOOTER, 8.0, 0.26, meta, d.TYPE_SCALE["meta.footer"]["size_pt"], d.C["text_on_dark_muted"], "regular", anchor=MSO_ANCHOR.MIDDLE, label="!!Footer brand", wrap=False)


def r_section(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    ch = lam["capitulo"]
    color = deck.chapter_color(ch)
    fill, fg = d.chip_colors(color, 10.5)
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = fill
    halo = d.rect(slide, 8.55, 1.55, 3.6, 3.6, fill=d.tint(fill, 0.18), shape_type=MSO_SHAPE.OVAL, label="Section halo")
    mark = deck.chapter_mark(slide, ch, 8.95, 1.95, 2.8, context="section")
    num = d.text(slide, d.X0, 1.75, 3.0, 0.6, f"{ch:02d}", 30, fg, "medium", spacing=1.0, label="Section number")
    title = style_title(slide, deck.chapters[ch - 1], (d.X0, 2.35, 7.4, 2.4), (52, 50, 48), fg, max_lines=2, spacing=1.04, anchor=MSO_ANCHOR.MIDDLE)
    summary = deck.chapter_specs[ch - 1].get("resumen", "")
    sub_t = d.text(slide, d.X0, 4.9, 7.4, 0.5, summary, 18, fg, "regular", label="Section summary") if summary else None
    d.text(slide, d.X0, d.Y_FOOTER, 8.0, 0.26, deck.brand, d.TYPE_SCALE["meta.footer"]["size_pt"], fg, "regular", anchor=MSO_ANCHOR.MIDDLE, label="!!Footer brand", wrap=False)
    d.text(slide, d.X1 - 1.5, d.Y_FOOTER, 1.5, 0.26, f"{n:02d}", d.TYPE_SCALE["meta.footer"]["size_pt"], fg, "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, label="!!Footer number", wrap=False)
    deck.anim(slide, [halo], "circle", follow=True)
    deck.anim(slide, [num, title], "split", follow=True)
    deck.anim(slide, [sub_t], "fade", follow=True)
    _ = mark


def r_agenda(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    d.context_pill(slide, "Agenda", "Recorrido", "blue")
    style_title(slide, lam.get("titular", "Agenda"))
    d.footer(slide, deck.brand, f"{n:02d}")
    chapters = deck.spec.get("capitulos", [])
    if len(chapters) > 5:
        return _agenda_two_columns(deck, slide, chapters)
    row_h, gap = 0.74, 0.22
    total = len(chapters) * row_h + (len(chapters) - 1) * gap
    y0 = d.Y_BODY + max(0.0, (d.Y_BODY_END - d.Y_BODY - total) / 2) - 0.1
    for i, ch in enumerate(chapters):
        y = y0 + i * (row_h + gap)
        col = deck.chapter_color(i + 1)
        chip = d.number_chip(slide, d.X0, y + 0.06, 0.62, str(i + 1), col, 18)
        body = d.rect(slide, d.X0 + 0.85, y, 8.9, row_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=row_h / 2)
        tx = d.X0 + 1.2
        extra = []
        if ch.get("icon_id") or ch.get("icono"):
            extra = deck.chapter_mark(slide, i + 1, d.X0 + 1.05, y + (row_h - 0.5) / 2, 0.5, context="agenda")
            tx = d.X0 + 1.7
        t1 = d.text(slide, tx, y, 4.95 + d.X0 - tx - 0.1, row_h, ch["titulo"], 18, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Agenda item {i + 1}")
        t2 = d.text(slide, d.X0 + 4.95, y, 4.6, row_h, ch.get("resumen", ""), 13, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE)
        deck.anim(slide, [chip, body, t1, t2] + extra, "wipe_right", follow=True)


AGENDA_FOOTNOTE_ROOM = 0.48


def _agenda_two_columns(deck: Deck, slide: Any, chapters: list[dict[str, Any]]) -> None:
    """Agenda for 6 to 10 chapters: two columns read top to bottom, title over its summary."""
    rows = (len(chapters) + 1) // 2
    col_gap, gap = 0.4, 0.12
    col_w = (d.CONTENT_W - col_gap) / 2
    bottom = d.Y_FOOTER - AGENDA_FOOTNOTE_ROOM  # chapter summaries often hold a first mention, so leave room for a two-line footnote
    row_h = min(0.74, (bottom - d.Y_BODY - gap * (rows - 1)) / rows)
    y0 = d.Y_BODY + max(0.0, (bottom - d.Y_BODY - rows * row_h - gap * (rows - 1)) / 2) - 0.05
    for i, ch in enumerate(chapters):
        x = d.X0 + (i // rows) * (col_w + col_gap)
        y = y0 + (i % rows) * (row_h + gap)
        col = deck.chapter_color(i + 1)
        chip = d.number_chip(slide, x, y + (row_h - 0.52) / 2, 0.52, str(i + 1), col, 16)
        body = d.rect(slide, x + 0.68, y, col_w - 0.68, row_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=row_h / 2)
        tx = x + 0.98
        extra = []
        if ch.get("icon_id") or ch.get("icono"):
            extra = deck.chapter_mark(slide, i + 1, x + 0.86, y + (row_h - 0.44) / 2, 0.44, context="agenda")
            tx = x + 1.42
        tw = x + col_w - tx - 0.3
        t1 = d.text(slide, tx, y + 0.07, tw, 0.32, ch["titulo"], 15, d.C["text_primary"], "semibold", label=f"Agenda item {i + 1}", wrap=False)
        t2 = d.text(slide, tx, y + 0.38, tw, 0.28, ch.get("resumen", ""), 12, d.C["text_secondary"], "regular", wrap=False)
        deck.anim(slide, [chip, body, t1, t2] + extra, "wipe_right", follow=True)


def r_pause(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """A short break: the minutes in a ring, what to do meanwhile and what comes next."""
    x, w = d.X0 + 3.9, d.X1 - (d.X0 + 3.9)
    ring = d.rect(slide, d.X0 + 0.3, d.Y_BODY + 0.15, 2.9, 2.9, line=d.C["green"], line_pt=6, shape_type=MSO_SHAPE.OVAL, label="Pause ring")
    num = d.text(slide, d.X0 + 0.3, d.Y_BODY + 0.75, 2.9, 1.1, str(lam["minutos"]), 66, d.C["text_green"], "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="Pause minutes")
    unit = d.text(slide, d.X0 + 0.3, d.Y_BODY + 1.85, 2.9, 0.4, "minutos", 16, d.C["text_secondary"], "medium", PP_ALIGN.CENTER, label="Pause unit")
    _after(deck, slide, [ring, num, unit], "zoom")
    for i, acc in enumerate(lam["acciones"]):
        y = d.Y_BODY + 0.3 + i * (0.75 + 0.25)
        icon = deck.symbol(slide, acc["icono"], x, y + 0.1, 0.55, ["green", "blue", "yellow"][i])
        txt = d.text(slide, x + 0.8, y, w - 0.8, 0.75, acc["texto"], 16, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Pause action {i + 1}")
        _after(deck, slide, icon + [txt], "fade")
    back = band(slide, 5.5, 0.62, f"Al volver: {lam['al_volver']}", 15, "blue", "replay")
    _after(deck, slide, back, "wipe_right")


def r_kpi(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam["tipo"] == "pausa":
        return r_pause(deck, slide, lam, n)
    question = lam.get("pregunta") or lam.get("tesis_central", "")
    if question:
        band(slide, d.Y_BODY, 0.62, question, 16)
    kpis = lam.get("kpis") or lam.get("metricas") or []
    cols = len(kpis)
    col_w = d.CONTENT_W / cols
    for i, k in enumerate(kpis):
        x = d.X0 + i * col_w + (0.05 if i == 0 else 0.35)
        w = col_w - 0.45
        cname = color_name(k.get("color") or k.get("color_hex"), ["green", "blue", "text_primary"][i % 3])
        sizes = (66, 64, 58, 52, 46, 40) if any(x.get("icono") for x in kpis) else (80, 76, 72, 68, 64, 58, 52, 46, 40)
        size = next((sz for sz in sizes if len(d.wrap_lines(k["valor"], sz, w, d.FONT["medium"])) == 1), 40)
        v = d.text(slide, x, 3.05, w, 1.25, k["valor"], size, d.C[cname], "medium", anchor=MSO_ANCHOR.BOTTOM, spacing=1.0, label=f"KPI {i + 1}")
        lab_h = len(d.wrap_lines(k["etiqueta"], 16, w, d.FONT["semibold"])) * d.line_height_in(16)
        lab = d.text(slide, x, 4.45, w, max(0.4, lab_h), k["etiqueta"], 16, d.C["text_primary"], "semibold")
        ev_y = max(4.9, 4.45 + lab_h + 0.08)
        ev = d.text(slide, x, ev_y, w, 5.85 - ev_y, k.get("evidencia") or k.get("comparativa", ""), 13, d.C["text_secondary"], "regular")
        if i > 0:
            d.line(slide, d.X0 + i * col_w + 0.05, 3.2, d.X0 + i * col_w + 0.05, 5.75, d.C["border"], 1.0)
        icon = deck.symbol(slide, k["icono"], x, 2.88, 0.5, cname, chip=False) if k.get("icono") else []
        deck.anim(slide, [v, *icon], "zoom")
        deck.anims[id(slide)].append({"shapes": [v], "effect": "pulse", "trigger": "after"})
        deck.anim(slide, [lab, ev], "fade", follow=True)
    note = lam.get("nota_piloto")
    if note:
        d.text(slide, d.X0, 6.05, d.CONTENT_W, 0.45, note, 12, d.C["text_secondary"], "regular", label="Pilot evidence")


def _zones(lam: dict[str, Any]) -> list[dict[str, Any]]:
    if lam.get("zonas"):
        return lam["zonas"]
    zones: dict[str, list[dict[str, Any]]] = {}
    for svc in lam.get("servicios_2026", []):
        zones.setdefault(svc.get("zona", "Servicios"), []).append({**svc, "funcion": svc.get("funcion_cotidiana") or svc.get("funcion", "")})
    return [{"titulo": k, "servicios": v} for k, v in zones.items()]


def r_architecture(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam.get("tipo") == "flujo_eventos":
        return r_event_flow(deck, slide, lam, n)
    zones = _zones(lam)
    nz = len(zones)
    gap = 0.62
    col_w = (d.CONTENT_W - gap * (nz - 1)) / nz
    icon, icon_x, text_x = (0.44, 0.32, 0.9) if nz >= 4 else (0.56, 0.36, 1.1)  # four narrow zones leave room for names like Binary Authorization
    top, h = d.Y_BODY, 3.6
    for zi, z in enumerate(zones):
        x = d.X0 + zi * (col_w + gap)
        panel = d.rect(slide, x, top, col_w, h, fill=d.C["bg_architecture"], radius=0.16, label=f"Zone {zi + 1}")
        head = d.text(slide, x + 0.25, top + 0.18, col_w - 0.5, 0.36, z["titulo"], 14, d.C["text_primary"], "semibold")
        svcs = z.get("servicios", [])
        step = min(1.22, (h - 0.75) / max(1, len(svcs)))
        group = [panel, head]
        for vi, svc in enumerate(svcs):
            sy = top + 0.68 + vi * step
            card = d.rect(slide, x + 0.2, sy, col_w - 0.4, step - 0.14, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.1)
            ic = deck.icon(slide, svc["icon_type"], svc["icon_id"], x + icon_x, sy + (step - 0.14 - icon) / 2, icon, f"zone-{zi + 1}")
            tw = col_w - text_x - 0.3
            name_size = next((s for s in (14, 13, 12) if d.text_width_in(svc["servicio"], s, d.FONT["semibold"]) <= tw), None)
            name_lines = 1 if name_size else len(d.wrap_lines(svc["servicio"], 13, tw, d.FONT["semibold"]))
            name_h = 0.32 if name_size else name_lines * d.line_height_in(13, 1.05) + 0.04
            t1 = d.text(slide, x + text_x, sy + 0.12, tw, name_h, svc["servicio"], name_size or 13, d.C["text_primary"], "semibold", wrap=not name_size, spacing=1.05, label=f"Defined|{svc['servicio']}" if svc.get("funcion") else None)
            if svc.get("funcion"):
                deck.inplace.setdefault(id(slide), set()).add(svc["servicio"])
            t2 = d.text(slide, x + text_x, sy + 0.14 + name_h, tw, step - 0.30 - name_h, svc.get("funcion", ""), 12, d.C["text_secondary"], "regular")
            group += [card, ic, t1, t2]
        deck.anim(slide, group, "wipe_right")
        if zi < nz - 1:
            ay = top + h / 2
            d.line(slide, x + col_w + 0.1, ay, x + col_w + gap - 0.1, ay, d.C["blue"], 1.75, arrow=True, label=f"Flow arrow {zi + 1}")
    summary = lam.get("resumen", "")
    if summary:
        s = d.fit_size(summary, d.CONTENT_W, 0.32, (14, 13, 12), d.FONT["regular"])
        d.text(slide, d.X0, 5.98, d.CONTENT_W, 0.4, summary, s, d.C["text_primary"], "regular", markup=True, label="Architecture summary")


FLOW_ROW_W = 1.9
FLOW_TITLE_SIZES = (13, 12.5, 12, 11.5, 11)  # a long function name in a row of 5 nodes shrinks before it is refused


def _flow_node(deck: Deck, slide: Any, node: dict[str, Any], cx: float, cy: float, w: float, h: float, where: str, content_h: float | None = None) -> list[Any]:
    size = next((s for s in FLOW_TITLE_SIZES if d.text_width_in(node["titulo"], s, d.FONT["semibold"]) <= w - 0.1), None)
    if size is None:
        raise ValueError(f"{where}: el título del nodo '{node['titulo']}' no cabe en su caja: acórtalo")
    x, y = cx - w / 2, cy - h / 2
    detail = node.get("detalle")
    shapes = [d.rect(slide, x, y, w, h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.25, radius=0.14, label=f"Flow node {node['id']}")]
    y += (h - content_h) / 2 if content_h else 0.0  # a tall card centers its content
    if node.get("icono"):
        shapes += deck.symbol(slide, node["icono"], cx - 0.25, y + 0.12, 0.5, "blue", chip=False)
    elif node.get("icon_id"):
        shapes.append(deck.icon(slide, node["icon_type"], node["icon_id"], cx - 0.25, y + 0.12, 0.5, "flow"))
    if detail:
        deck.inplace.setdefault(id(slide), set()).add(node["titulo"])
    shapes.append(d.text(slide, x + 0.05, y + 0.66, w - 0.1, 0.3, node["titulo"], size, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, wrap=False, label=f"Defined|{node['titulo']}" if detail else None))
    if detail:
        shapes.append(d.text(slide, x + 0.05, y + 0.96, w - 0.1, 0.28, detail, 12, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, wrap=False))
    return shapes


EVENT_COLORS = ["blue", "green", "yellow", "red"]
LOG_NUMBER_COLORS = {"blue": d.C["blue_light"], "green": d.C["green_light"], "yellow": d.C["yellow"], "red": RGBColor(0xF2, 0x8B, 0x82)}
FLOW_GAP = 1.1  # clear space between the nodes of a hop so its arrow stays longer than its marker
MARKER_H = 0.3


def _event_color(k: int) -> str:
    return EVENT_COLORS[(k - 1) % len(EVENT_COLORS)]


LANE_PITCH = 0.34  # distance between parallel arrows of one pair, a bit more than a marker
ELBOW_PITCH = 0.36  # distance between the horizontal runs of two elbows above the row
ELBOW_PITCH_MIN = 0.22
ELBOW_LIFT = 0.2  # the lowest run sits this far above the node tops
ELBOW_MARKER_LEN = 0.5
FLOW_BREATH = 0.1  # clear space between a card and the start or the tip of an arrow
FLOW_BADGE = 0.26  # step number circle that sits on a long arrow
FLOW_BADGE_SMALL = 0.22  # step number circle that sits above a short arrow
FLOW_WIDE_MIN = 0.9  # an arrow at least this long carries its number on the line, a shorter one above it
FLOW_LINE_PT = 1.75


def _lane_offsets(count: int, h: float) -> list[float]:
    """Vertical offsets of `count` parallel lanes centered on a node of height h, each at least 0.2 in from the next."""
    if count < 2:
        return [0.0] * count
    pitch = max(0.2, min(LANE_PITCH, (h - 0.1) / (count - 1)))
    return [(i - (count - 1) / 2) * pitch for i in range(count)]


def _lane_map(keys: list[Any], h: float) -> dict[int, float]:
    """Offset of each event: events that share a key take their own lane in event order."""
    members: dict[Any, list[int]] = {}
    for k, key in enumerate(keys):
        members.setdefault(key, []).append(k)
    out: dict[int, float] = {}
    for ks in members.values():
        for k, off in zip(ks, _lane_offsets(len(ks), h)):
            out[k] = off
    return out


def _elbow_plan(events: list[dict[str, Any]], index: dict[str, int], cxs: list[float], w: float, top: float, pitch: float) -> list[dict[str, Any]]:
    """Geometry of the elbows above the row. A longer span sits higher than a shorter one, and the ends of the
    elbows are spread along the top edge of each node so that no two vertical runs share an x."""
    elbows = []
    for k, e in enumerate(events):
        i, j = index[e["desde"]], index[e["hasta"]]
        if abs(i - j) > 1:
            elbows.append({"k": k, "i": i, "j": j, "lo": min(i, j), "hi": max(i, j)})
    for level, el in enumerate(sorted(elbows, key=lambda el: (el["hi"] - el["lo"], el["lo"], el["k"]))):
        el["level"] = level
        el["y"] = top - ELBOW_LIFT - level * pitch
    ends: dict[int, list[tuple[Any, ...]]] = {}
    for el in elbows:
        for node, other, key in ((el["i"], el["j"], "xs"), (el["j"], el["i"], "xe")):
            ends.setdefault(node, []).append((other > node, el["level"], el, key))
    for node, items in ends.items():
        # left-going ends first, shortest to longest, then right-going ends, longest to shortest
        items.sort(key=lambda t: (t[0], t[1] if t[0] is False else -t[1]))
        step = min(0.3, (w - 0.5) / max(1, len(items) - 1)) if len(items) > 1 else 0.0
        for n_, (_, _, el, key) in enumerate(items):
            el[key] = cxs[node] + (n_ - (len(items) - 1) / 2) * step
    for el in elbows:
        el["sign"] = 1 if el["j"] > el["i"] else -1
    by_level = sorted(elbows, key=lambda el: el["level"])
    boxes: list[tuple[float, float, float, float]] = []
    for el in by_level:
        a, b = sorted((el["xs"], el["xe"]))
        mid = (a + b) / 2
        verticals = [x for o in elbows if o["level"] > el["level"] for x in (o["xs"], o["xe"])]
        half = ELBOW_MARKER_LEN / 2 + 0.08
        span = max(0.0, (b - a) / 2 - half)
        pick = mid
        for off in sorted((t * 0.05 for t in range(-int(span / 0.05), int(span / 0.05) + 1)), key=abs):
            c = mid + off
            box = (c - half, el["y"] - MARKER_H / 2 - 0.02, c + half, el["y"] + MARKER_H / 2 + 0.02)
            if any(box[0] < x < box[2] for x in verticals):
                continue
            if any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in boxes):
                continue
            pick = c
            break
        el["mx"] = pick
        boxes.append((pick - half, el["y"] - MARKER_H / 2 - 0.02, pick + half, el["y"] + MARKER_H / 2 + 0.02))
    return elbows


def _elbow_room(events: list[dict[str, Any]], index: dict[str, int], rows_h: float, where: str, reserve_bottom: float = 0.0) -> tuple[float, float]:
    """Space above the row for the elbows: returns (distance from Y_BODY to the node tops, pitch between runs)."""
    count = sum(1 for e in events if abs(index[e["desde"]] - index[e["hasta"]]) > 1)
    total = len(events)
    if count == 0:
        return (0.24 if reserve_bottom > 0 else 0.65), ELBOW_PITCH
    def avail(n_events: int) -> float:
        return BOTTOM - reserve_bottom - 0.45 - 0.3 * n_events - 0.3 - rows_h - d.Y_BODY
    need = lambda c, p: ELBOW_LIFT + MARKER_H / 2 + (c - 1) * p if c else 0.0
    if need(count, ELBOW_PITCH_MIN) > avail(total):
        remove = 1
        while count - remove > 0 and need(count - remove, ELBOW_PITCH_MIN) > avail(total - remove):
            remove += 1
        raise ValueError(f"{where} tiene demasiados saltos entre nodos lejanos para el espacio sobre la fila: quita {remove} {'evento' if remove == 1 else 'eventos'}")
    pitch = ELBOW_PITCH
    if count > 1:
        pitch = min(ELBOW_PITCH, (avail(total) - ELBOW_LIFT - MARKER_H / 2) / (count - 1))
    return max(0.8, need(count, pitch)), pitch


def _flow_badge(slide: Any, k: int, cx: float, cy: float, size: float, color: str | None = None) -> Any:
    """The step number in a small circle with a white ring, so it cuts the line cleanly. It is never the arrow tip."""
    chip = d.number_chip(slide, cx - size / 2, cy - size / 2, size, str(k), color or _event_color(k), 11 if size >= FLOW_BADGE else 10)
    chip.line.color.rgb = d.C["bg_content"]
    chip.line.width = Pt(2.25)
    return d.name(chip, f"Flow step {k}")


def _flow_arrow(slide: Any, k: int, x1: float, y1: float, x2: float, y2: float, label: str, head: bool = False) -> Any:
    return d.line(slide, x1, y1, x2, y2, d.C[_event_color(k)], FLOW_LINE_PT, arrow=head, label=label)


def _straight_hop(slide: Any, k: int, x1: float, x2: float, y: float, shared: bool) -> list[Any]:
    """A thin arrow with a small tip and its step badge. A long arrow carries the badge at its middle. A short one
    gets the badge above it, so line, number and tip never squeeze on one axis. Parallel lanes keep it on the line."""
    arrow = _flow_arrow(slide, k, x1, y, x2, y, f"Flow arrow {k}", head=True)
    mid = (x1 + x2) / 2
    if abs(x2 - x1) >= FLOW_WIDE_MIN or shared:
        return [arrow, _flow_badge(slide, k, mid, y, FLOW_BADGE)]
    return [arrow, _flow_badge(slide, k, mid, y - FLOW_BADGE_SMALL / 2 - 0.07, FLOW_BADGE_SMALL)]


def _log_card(slide: Any, x: float, y: float, w: float, h: float) -> list[Any]:
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_cover"], radius=0.14, label="Flow log card")
    head = d.text(slide, x + 0.3, y + 0.1, w - 0.6, 0.28, "Registro de eventos", 11, d.C["text_on_dark_muted"], "medium", wrap=False, label="Flow log header")
    return [card, head]


def _log_route(event: dict[str, Any], names: dict[str, str]) -> str:
    return f"{names[event['desde']]} → {names[event['hasta']]}: {event['detalle']}"


def _log_line(slide: Any, x: float, y: float, w: float, h: float, k: int, event: dict[str, Any], names: dict[str, str], wrapped: bool) -> Any:
    """One event of the log: number and name in mono, then the route and detail in the regular font.
    The wrapped form puts the route on its own paragraph so a long detail can use several lines."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrapped
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    d._set_line_spacing(p, 12, 1.18)
    p.space_after = Pt(0)
    runs = [(f"{k}  ", LOG_NUMBER_COLORS[_event_color(k)], "mono"), (event["evento"] if wrapped else f"{event['evento']}  ", d.C["text_inverse"], "mono")]
    if not wrapped:
        runs.append((_log_route(event, names), d.C["text_on_dark_muted"], "regular"))
    for text, color, family in runs:
        r = p.add_run()
        r.text = text
        d._style_run(r, 12, color, d.FONT[family])
    if wrapped:
        q = tf.add_paragraph()
        d._set_line_spacing(q, 12, 1.18)
        q.space_after = Pt(0)
        r = q.add_run()
        r.text = event["detalle"]
        d._style_run(r, 12, d.C["text_on_dark_muted"], d.FONT["regular"])
    return d.name(box, f"Flow log {k}")


def r_event_flow(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """An event travels from node to node, one click each, and every hop is written in the event log."""
    if lam.get("disposicion") == "estrella":
        return r_event_star(deck, slide, lam)
    where = f"La lámina '{lam.get('titular', '')}'"
    nodes, events = lam["nodos"], lam["eventos"]
    names = {nd["id"]: nd["titulo"] for nd in nodes}
    index = {nd["id"]: i for i, nd in enumerate(nodes)}
    count = len(nodes)
    nota = str(lam.get("nota", "")).strip()
    band_h = 0.0
    if nota:
        nlines = d.wrap_lines(nota, 12.5, d.CONTENT_W - 0.8)
        band_h = max(0.48, len(nlines) * d.line_height_in(12.5) + 0.18)
    reserve_bottom = band_h + 0.14 if nota else 0.0
    h = 1.3 if any(nd.get("detalle") for nd in nodes) else 1.05
    w = min(FLOW_ROW_W, (d.CONTENT_W - 0.8 * (count - 1)) / count)
    lift, elbow_pitch = _elbow_room(events, index, h, where, reserve_bottom=reserve_bottom)
    cy = d.Y_BODY + lift + h / 2
    cxs = [d.X0 + w / 2 + i * (d.CONTENT_W - w) / (count - 1) for i in range(count)]
    gap = cxs[1] - cxs[0] - w
    fixed: list[Any] = []
    cards: dict[str, Any] = {}
    for nd, cx in zip(nodes, cxs):
        group = _flow_node(deck, slide, nd, cx, cy, w, h, where)
        cards[nd["id"]] = group[0]
        fixed += group
    pair_key = [frozenset((e["desde"], e["hasta"])) for e in events]
    offsets = _lane_map(pair_key, h)
    elbows = {el["k"]: el for el in _elbow_plan(events, index, cxs, w, cy - h / 2, elbow_pitch)}
    bottom = cy - h / 2 - FLOW_BREATH
    hops: list[list[Any]] = []
    for k, e in enumerate(events, 1):
        i, j = index[e["desde"]], index[e["hasta"]]
        sign = 1 if j > i else -1
        if abs(i - j) == 1:
            x1, x2 = cxs[i] + sign * (w / 2 + FLOW_BREATH), cxs[j] - sign * (w / 2 + FLOW_BREATH)
            hops.append(_straight_hop(slide, k, x1, x2, cy + offsets[k - 1], pair_key.count(pair_key[k - 1]) > 1))
        else:
            el = elbows[k - 1]
            xs, xe, top = el["xs"], el["xe"], el["y"]
            segs = [_flow_arrow(slide, k, xs, bottom, xs, top, f"Flow arrow {k}.1"),
                    _flow_arrow(slide, k, xs, top, xe, top, f"Flow arrow {k}.2"),
                    _flow_arrow(slide, k, xe, top, xe, bottom, f"Flow arrow {k}.3", head=True)]
            hops.append([*segs, _flow_badge(slide, k, el["mx"], top, FLOW_BADGE)])
    log_y = cy + h / 2 + (0.24 if nota else 0.3)
    pitch = 0.3
    log_bottom = BOTTOM - reserve_bottom
    if log_y + 0.45 + pitch * len(events) > log_bottom:
        raise ValueError(f"{where} no deja espacio para el registro de eventos: quita eventos o los detalles de los nodos")
    log = _log_card(slide, d.X0, log_y, d.CONTENT_W, log_bottom - log_y)
    lines = []
    for k, e in enumerate(events, 1):
        used = d.text_width_in(f"{k}  {e['evento']}  ", 12, d.FONT["mono"]) + d.text_width_in(_log_route(e, names), 12, d.FONT["regular"])
        if used > d.CONTENT_W - 0.6:
            raise ValueError(f"{where}: la línea del registro del evento {k} no cabe: acorta 'evento' o 'detalle'")
        lines.append(_log_line(slide, d.X0 + 0.3, log_y + 0.45 + (k - 1) * pitch, d.CONTENT_W - 0.6, pitch, k, e, names, False))
    _after(deck, slide, fixed + log, "fade")
    for k, e in enumerate(events, 1):
        _click(deck, slide, hops[k - 1], "wipe_right")
        _after(deck, slide, [lines[k - 1]], "fade")
        _after(deck, slide, [cards[e["hasta"]]], "pulse")
    if nota:
        _after(deck, slide, band(slide, BOTTOM - band_h, band_h, nota, 12.5, "blue", "extension"), "wipe_right")


def r_event_star(deck: Deck, slide: Any, lam: dict[str, Any]) -> None:
    """A tall hub card with its spokes in a column on each side and a straight arrow to each, the event log on the right. The first node is the hub."""
    where = f"La lámina '{lam.get('titular', '')}'"
    nodes, events = lam["nodos"], lam["eventos"]
    names = {nd["id"]: nd["titulo"] for nd in nodes}
    h = 1.3 if any(nd.get("detalle") for nd in nodes) else 1.05
    spoke_nodes = nodes[1:]
    right = spoke_nodes[0::2]
    left = spoke_nodes[1::2]
    rows = len(right)
    if rows > 3:
        raise ValueError(f"{where}: la disposición estrella admite como máximo 6 servicios alrededor del primero")
    pitch = min(h + 0.15, (BOTTOM - d.Y_BODY + 0.1) / rows)
    node_h = min(h, pitch - 0.1)
    if node_h < h - 1e-6:
        raise ValueError(f"{where}: los nodos no caben en la disposición estrella: quita servicios o los 'detalle'")
    hub_w, spoke_w = 1.8, 1.6
    hub_x = d.X0 + spoke_w + FLOW_GAP + hub_w / 2
    hub_y = d.Y_BODY + (BOTTOM - d.Y_BODY) / 2
    hub_h = max(node_h, rows * pitch - 0.1)
    centers = {nodes[0]["id"]: (hub_x, hub_y, hub_w, hub_h)}
    for column, sign in ((right, 1), (left, -1)):
        for r, nd in enumerate(column):
            cy = hub_y + (r - (len(column) - 1) / 2) * pitch
            centers[nd["id"]] = (hub_x + sign * (hub_w / 2 + FLOW_GAP + spoke_w / 2), cy, spoke_w, node_h)
    fixed: list[Any] = []
    cards: dict[str, Any] = {}
    for nd in nodes:
        cx, cy, w, hh = centers[nd["id"]]
        group = _flow_node(deck, slide, nd, cx, cy, w, hh, where, content_h=h if nd is nodes[0] else None)
        cards[nd["id"]] = group[0]
        fixed += group
    spoke_key = [e["hasta"] if e["desde"] == nodes[0]["id"] else e["desde"] for e in events]
    offsets = _lane_map(spoke_key, node_h)
    hops: list[list[Any]] = []
    for k, e in enumerate(events, 1):
        (ax, ay, aw, _), (bx, by, bw, _) = centers[e["desde"]], centers[e["hasta"]]
        sign = 1 if bx > ax else -1
        y = (ay if e["desde"] != nodes[0]["id"] else by) + offsets[k - 1]
        x1, x2 = ax + sign * (aw / 2 + FLOW_BREATH), bx - sign * (bw / 2 + FLOW_BREATH)
        hops.append(_straight_hop(slide, k, x1, x2, y, spoke_key.count(spoke_key[k - 1]) > 1))
    log_x, log_w = d.X0 + 7.5, d.X1 - d.X0 - 7.5
    log = _log_card(slide, log_x, d.Y_BODY, log_w, BOTTOM - d.Y_BODY)
    y = d.Y_BODY + 0.45
    lines = []
    for k, e in enumerate(events, 1):
        rows = len(d.wrap_lines(e["detalle"], 12, log_w - 0.6, d.FONT["regular"]))
        block = 0.3 + rows * d.line_height_in(12) + 0.12
        if y + block - 0.12 > BOTTOM - 0.1:
            raise ValueError(f"{where} no deja espacio para el registro de eventos: quita eventos o acorta sus 'detalle'")
        lines.append(_log_line(slide, log_x + 0.3, y, log_w - 0.6, block - 0.12, k, e, names, True))
        y += block
    _after(deck, slide, fixed + log, "fade")
    for k, e in enumerate(events, 1):
        _click(deck, slide, hops[k - 1], "wipe_right")
        _after(deck, slide, [lines[k - 1]], "fade")
        _after(deck, slide, [cards[e["hasta"]]], "pulse")


COMPARE_PAD = 0.12  # space above the first line and under the last line of a comparison card
COMPARE_LABEL_H = 0.37  # row label and the space under it
COMPARE_SPLIT = 0.37  # dashed line between the two rows, with the room around it
COMPARE_BOTTOM = BOTTOM - 0.13  # the cards end here, so a two-line footnote keeps a clear gap below them


def r_before_after(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    rows = lam.get("criterios", [])
    if lam.get("tipo") in ("tabla", "comparativa") and lam.get("encabezados"):
        return r_table(deck, slide, lam, n)
    gap = 0.25
    col_w = (d.CONTENT_W - gap * (len(rows) - 1)) / len(rows)
    sizes = [d.fit_size(r.get("delta", ""), col_w - 0.44 - (0.38 if r.get("icono") else 0.0), 0.42, (24, 22, 20, 18, 16), d.FONT["semibold"], 1.0) for r in rows]
    crit_h = [len(d.wrap_lines(r["criterio"], 14, col_w - 0.44 - (0.38 if r.get("icono") else 0.0), d.FONT["semibold"])) * d.line_height_in(14) for r in rows]
    cur_h = [len(d.wrap_lines(r["actual"], 13, col_w - 0.44)) * d.line_height_in(13) for r in rows]
    new_h = [len(d.wrap_lines(r["propuesta"], 13, col_w - 0.44)) * d.line_height_in(13) for r in rows]
    top_h = 2 * COMPARE_PAD + max(max(0.34, c) + 0.06 + a for c, a in zip(crit_h, cur_h))
    bottom_h = 2 * COMPARE_PAD + 0.45 + 0.1 + max(new_h)
    block = COMPARE_LABEL_H + top_h + COMPARE_SPLIT + COMPARE_LABEL_H + bottom_h
    y = d.Y_BODY + max(0.0, (COMPARE_BOTTOM - d.Y_BODY - block) / 2)
    d.text(slide, d.X0, y, 6.0, 0.3, lam.get("etiqueta_actual", "Situación actual"), 13, d.C["text_secondary"], "semibold", label="Row label current")
    top_y = y + COMPARE_LABEL_H
    split_y = top_y + top_h + COMPARE_SPLIT / 2
    d.line(slide, d.X0, split_y, d.X1, split_y, d.C["border"], 1.25, dash=True, label="Split line")
    low_y = top_y + top_h + COMPARE_SPLIT
    d.text(slide, d.X0, low_y, 6.0, 0.3, lam.get("etiqueta_propuesta", "Propuesta Google Cloud"), 13, d.C["text_blue"], "semibold", label="Row label proposal")
    card_y = low_y + COMPARE_LABEL_H
    for i, r in enumerate(rows):
        x = d.X0 + i * (col_w + gap)
        ind = 0.38 if r.get("icono") else 0.0
        top = d.rect(slide, x, top_y, col_w, top_h, fill=d.C["bg_current_state"], radius=0.12, label="Compare top card")
        c1 = d.text(slide, x + 0.22 + ind, top_y + COMPARE_PAD, col_w - 0.44 - ind, max(0.34, crit_h[i]), r["criterio"], 14, d.C["text_primary"], "semibold")
        c2_y = top_y + COMPARE_PAD + max(0.34, crit_h[i]) + 0.06
        c2 = d.text(slide, x + 0.22, c2_y, col_w - 0.44, cur_h[i], r["actual"], 13, d.C["text_secondary"], "regular")
        card = d.rect(slide, x, card_y, col_w, bottom_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label="Compare bottom card")
        dcol = color_name(r.get("delta_color"), "green" if str(r.get("delta", "")).strip().startswith(("-", "+")) else "blue")
        dv = d.text(slide, x + 0.22 + ind, card_y + COMPARE_PAD, col_w - 0.44 - ind, 0.45, r.get("delta", ""), sizes[i], d.text_color(dcol, sizes[i], True), "semibold", spacing=1.0, label=f"Delta {i + 1}")
        c3 = d.text(slide, x + 0.22, card_y + COMPARE_PAD + 0.55, col_w - 0.44, new_h[i], r["propuesta"], 13, d.C["text_primary"], "regular")
        icons_top = deck.symbol(slide, r["icono"], x + 0.22, top_y + COMPARE_PAD + 0.02, 0.28, dcol, chip=False) if ind else []
        icons_bottom = deck.symbol(slide, r["icono"], x + 0.22, card_y + COMPARE_PAD + 0.07, 0.30, dcol, chip=False) if ind else []
        deck.anim(slide, [top, c1, c2, *icons_top], "fade")
        deck.anim(slide, [card, dv, c3, *icons_bottom], "split", follow=True)


def r_table(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    heads = lam["encabezados"]
    rows = lam["filas"]
    hl = lam.get("col_destacada")
    ncol = len(heads)
    first_w = 2.4
    other_w = (d.CONTENT_W - first_w) / (ncol - 1)
    widths = [first_w] + [other_w] * (ncol - 1)
    xs = [d.X0 + sum(widths[:i]) for i in range(ncol)]
    y = d.Y_BODY
    if hl is not None:
        d.rect(slide, xs[hl], y - 0.05, widths[hl], 0.5 + sum(_row_h(r, widths) for r in rows) + 0.1, fill=d.C["bg_architecture"], radius=0.12, label="Highlight column")
    for ci, h in enumerate(heads):
        d.text(slide, xs[ci] + 0.15, y + 0.05, widths[ci] - 0.3, 0.4, h, 12.5, d.C["text_primary"] if ci == hl else d.C["text_secondary"], "semibold", label=f"Header c{ci}")
    y += 0.5
    d.line(slide, d.X0, y, d.X1, y, d.C["border"], 1.0)
    for ri, r in enumerate(rows):
        rh = _row_h(r, widths)
        group = []
        for ci, cell in enumerate(r):
            weight = "semibold" if ci == 0 else "regular"
            col = d.C["text_primary"] if ci in (0, hl) else d.C["text_secondary"]
            tx, tw = xs[ci] + 0.15, widths[ci] - 0.3
            if isinstance(cell, dict):
                group += _traffic_light(slide, tx, y + 0.08, SEMAFORO_COLORS[_semaforo_value(cell)], f"r{ri} c{ci}")
                tx, tw = tx + TRAFFIC_W + 0.15, tw - TRAFFIC_W - 0.15
                cell = cell["texto"]
            group.append(d.text(slide, tx, y + 0.1, tw, rh - 0.15, str(cell), 13, col, weight, label=f"Cell r{ri} c{ci}"))
        y += rh
        group.append(d.line(slide, d.X0, y, d.X1, y, d.C["border"], 0.75))
        deck.anim(slide, group, "wipe_right")
    nota = str(lam.get("nota", "")).strip()
    if nota:
        nlines = d.wrap_lines(nota, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.54, len(nlines) * d.line_height_in(13.5) + 0.22)
        by = min(BOTTOM - band_h, y + 0.20)
        _after(deck, slide, band(slide, by, band_h, nota, 13.5, "blue", "lightbulb"), "fade")


SEMAFORO_COLORS = {"rojo": "red", "amarillo": "yellow", "verde": "green"}
TRAFFIC_W, TRAFFIC_H = 0.74, 0.26


def _semaforo_value(cell: dict[str, Any]) -> str:
    value = str(cell.get("semaforo", "")).strip().lower()
    return {"red": "rojo", "yellow": "amarillo", "green": "verde"}.get(value, value)


def _traffic_light(slide: Any, x: float, y: float, lit: str, tag: str) -> list[Any]:
    """A horizontal three-light traffic light (red, amber, green) with only the `lit` lamp on."""
    shapes = [d.rect(slide, x, y, TRAFFIC_W, TRAFFIC_H, fill=d.C["bg_cover"], radius=TRAFFIC_H / 2, label=f"Traffic light {tag}")]
    lamp = 0.18
    for i, name in enumerate(("red", "yellow", "green")):
        on = name == lit
        shapes.append(d.rect(slide, x + 0.06 + i * (lamp + 0.05), y + (TRAFFIC_H - lamp) / 2, lamp, lamp, fill=d.C[name] if on else d.C["text_secondary"],
                             shape_type=MSO_SHAPE.OVAL, label=f"Traffic lamp {'on' if on else 'off'} {tag} {name}"))
    return shapes


def _cell_text(cell: Any) -> str:
    return str(cell["texto"]) if isinstance(cell, dict) else str(cell)


def _row_h(row: list[Any], widths: list[float]) -> float:
    lines = max(len(d.wrap_lines(_cell_text(c), 13, w - 0.3 - (TRAFFIC_W + 0.15 if isinstance(c, dict) else 0))) for c, w in zip(row, widths))
    return 0.25 + max(lines * d.line_height_in(13), TRAFFIC_H + 0.17 if any(isinstance(c, dict) for c in row) else 0)


LAYER_DEFAULT_ICONS = [("legacy", "identity_and_access_management"), ("legacy", "cloud_armor"), ("legacy", "key_management_service"), ("legacy", "cloud_monitoring")]


def r_layers(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam.get("tipo") == "codigo_paso":
        return r_code_steps(deck, slide, lam, n)
    if lam.get("tipo") == "caza_error":
        return r_bug_hunt(deck, slide, lam, n)
    if lam.get("tipo") == "terminal_paso":
        return r_terminal_steps(deck, slide, lam, n)
    if lam.get("tipo") == "linea_instancias":
        return r_instance_timeline(deck, slide, lam, n)
    if lam.get("tipo") == "anatomia_pregunta":
        return r_question_anatomy(deck, slide, lam, n)
    if lam.get("tipo") == "completa_comando":
        return r_fill_command(deck, slide, lam, n)
    if lam.get("tipo") == "matriz_permisos":
        return r_permission_matrix(deck, slide, lam, n)
    if lam.get("tipo") == "ordena_pasos":
        return r_order_steps(deck, slide, lam, n)
    if lam.get("tipo") == "mito_realidad":
        return r_myth_reality(deck, slide, lam, n)
    if lam.get("tipo") == "capas_imagen":
        return r_image_layers(deck, slide, lam, n)
    if lam.get("tipo") == "pipeline_cicd":
        return r_pipeline_cicd(deck, slide, lam, n)
    if lam.get("tipo") == "duelo_plataformas":
        return r_platform_duel(deck, slide, lam, n)
    if lam.get("tipo") == "ciclo_contenedor":
        return r_container_cycle(deck, slide, lam, n)
    if lam.get("tipo") == "cascada_iam":
        return r_iam_cascade(deck, slide, lam, n)
    if lam.get("tipo") == "divisor_trafico":
        return r_traffic_splitter(deck, slide, lam, n)
    if lam.get("tipo") == "laboratorio_prompt":
        return r_prompt_lab(deck, slide, lam, n)
    if lam.get("tipo") == "selector_modelo":
        return r_model_selector(deck, slide, lam, n)
    if lam.get("tipo") == "anatomia_agente":
        return r_agent_anatomy(deck, slide, lam, n)
    if lam.get("tipo") == "bucle_reconciliacion":
        return r_reconcile_loop(deck, slide, lam, n)
    if lam.get("tipo") == "selector_etiquetas":
        return r_label_selector(deck, slide, lam, n)
    if lam.get("tipo") == "rollout_en_vivo":
        return r_rollout_live(deck, slide, lam, n)
    if lam.get("tipo") == "detective_sintomas":
        return r_symptom_detective(deck, slide, lam, n)
    if lam.get("tipo") == "reto_pistas":
        return r_hint_challenge(deck, slide, lam, n)
    if lam.get("variante") == "responsabilidad" or lam.get("tipo") == "matriz_responsabilidad":
        return r_responsibility(deck, slide, lam, n)
    if lam.get("tipo") == "concepto_visual":
        return r_concept(deck, slide, lam, n)
    if lam.get("tipo") == "origen":
        return r_origin(deck, slide, lam, n)
    if lam.get("tipo") == "maqueta":
        return r_mockup(deck, slide, lam, n)
    layers = lam.get("capas", [])
    if lam.get("variante") == "torre_capas":
        layers = sorted(layers, key=lambda c: -int(c.get("numero", 0)))[::-1]
    count = len(layers)
    left_w = d.CONTENT_W * 0.38
    gap = 0.14
    detail_x = d.X0 + left_w + 0.35
    detail_w = d.X1 - detail_x
    max_lines = max(len(d.wrap_lines(c.get("detalle") or " ".join(c.get("vinetas", [])), 13, detail_w - 0.7)) for c in layers)
    stack_h = min(d.Y_BODY_END - d.Y_BODY - 0.1, max(3.7, count * (0.62 + max_lines * d.line_height_in(13))))
    lh = (stack_h - gap * (count - 1)) / count
    card = d.rect(slide, detail_x, d.Y_BODY, detail_w, stack_h, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.0, radius=0.16, label="Layer detail card")
    use_icons = any(c.get("icon_id") for c in layers) or lam.get("iconos_por_defecto", False)
    for i, c in enumerate(layers):
        y = d.Y_BODY + i * (lh + gap)
        layer = d.rect(slide, d.X0, y, left_w, lh, fill=d.C["bg_content"], radius=0.14, label=f"Layer {i + 1}")
        d.set_gradient_line(layer, "grad.gcp.border", 1.75)
        group = [layer]
        tx = d.X0 + 0.3
        if c.get("icono") and not c.get("icon_id"):
            group += deck.symbol(slide, c["icono"], d.X0 + 0.25, y + (lh - 0.45) / 2, 0.45, "blue", chip=False)
            tx = d.X0 + 0.95
        elif use_icons:
            itype, iid = (c.get("icon_type"), c.get("icon_id")) if c.get("icon_id") else LAYER_DEFAULT_ICONS[i % 4]
            group.append(deck.icon(slide, itype, iid, d.X0 + 0.25, y + (lh - 0.5) / 2, 0.5, "stack"))
            tx = d.X0 + 0.95
        group.append(d.text(slide, tx, y, left_w - (tx - d.X0) - 0.6, lh, c["titulo"], 15, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE))
        group.append(d.text(slide, d.X0 + left_w - 0.6, y, 0.4, lh, f"{i + 1:02d}", 11, d.C["text_secondary"], "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, wrap=False))
        row_h = stack_h / count
        ry = d.Y_BODY + i * row_h
        detail = c.get("detalle") or " ".join(c.get("vinetas", []))
        group.append(d.text(slide, detail_x + 0.35, ry + 0.14, detail_w - 0.7, 0.32, c["titulo"], 14, d.C["text_primary"], "semibold"))
        group.append(d.text(slide, detail_x + 0.35, ry + 0.46, detail_w - 0.7, row_h - 0.5, detail, 13, d.C["text_secondary"], "regular"))
        if i < count - 1:
            group.append(d.line(slide, detail_x + 0.35, ry + row_h, detail_x + detail_w - 0.35, ry + row_h, d.C["border"], 0.75))
        deck.anim(slide, group, "wipe_up")
    _ = card
    if lam.get("resumen"):
        d.text(slide, d.X0, 6.05, d.CONTENT_W, 0.4, lam["resumen"], 13, d.C["text_primary"], "regular", markup=True)


TERMINAL_SIZES = (12.5, 12, 11.5, 11, 10.5, 10, 9.5, 9)
TERMINAL_LEADING = 17 / 12.5  # line pitch relative to the font size
TERMINAL_GAP = 6 / 12.5  # space after each command line
TERMINAL_BOTTOM = 0.25  # margin under the last line of a terminal


def _prompted(lines: list[str]) -> list[bool]:
    """Which lines get the $ prompt: commands, not comments, and not a line that continues the one above it."""
    out, cont = [], False
    for ln in lines:
        out.append(not cont and not ln.strip().startswith("#"))
        cont = ln.rstrip().endswith("\\")
    return out


def _shown(lines: list[str]) -> list[str]:
    return [f"$ {ln}" if p else ln for ln, p in zip(lines, _prompted(lines))]


def _terminal_size(lines: list[str], w: float, h: float) -> float:
    """Largest code size whose wrapped lines fit the terminal, so long commands never spill out of the card."""
    for size in TERMINAL_SIZES:
        rows = sum(len(d.wrap_lines(ln, size, w, d.FONT["mono"])) for ln in _shown(lines))
        if (rows * TERMINAL_LEADING + len(lines) * TERMINAL_GAP) * size / 72 <= h:
            return size
    return TERMINAL_SIZES[-1]


def _terminal_code_h(lines: list[str], w: float, size: float) -> float:
    rows = sum(len(d.wrap_lines(ln, size, w, d.FONT["mono"])) for ln in _shown(lines))
    return (rows * TERMINAL_LEADING + len(lines) * TERMINAL_GAP) * size / 72


def terminal_height(lines: list[str], w: float, h_max: float) -> float:
    """Height a terminal card needs for its code, at most h_max: the window bar, the code and a small bottom margin."""
    size = _terminal_size(lines, w - 0.6, h_max - 0.8)
    return min(h_max, 0.6 + _terminal_code_h(lines, w - 0.6, size) + TERMINAL_BOTTOM)


def terminal(slide: Any, x: float, y: float, w: float, h: float, lines: list[str], title: str = "Cloud Shell", prompt: bool = True) -> list[Any]:
    """Generic dark terminal card for gcloud commands (no product UI is imitated). Without `prompt` it shows a code file.

    `h` is the most the card may take. The card is as tall as its code needs, so short code leaves no empty terminal.
    """
    size = _terminal_size(lines, w - 0.6, h - 0.8)
    h = terminal_height(lines, w, h)
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_cover"], radius=0.14, label="Terminal")
    dots = [d.rect(slide, x + 0.25 + i * 0.2, y + 0.2, 0.12, 0.12, fill=d.C[c], shape_type=MSO_SHAPE.OVAL) for i, c in enumerate(("red", "yellow", "green"))]
    head = d.text(slide, x + 0.95, y + 0.1, w - 1.2, 0.32, title, 11, d.C["text_on_dark_muted"], "medium", anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    box = slide.shapes.add_textbox(Inches(x + 0.3), Inches(y + 0.6), Inches(w - 0.6), Inches(h - 0.6 - TERMINAL_BOTTOM))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (ln, prompted) in enumerate(zip(lines, _prompted(lines))):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = Pt(size * TERMINAL_LEADING)
        p.space_after = Pt(size * TERMINAL_GAP)
        comment = ln.strip().startswith("#")
        if prompt and prompted:
            r0 = p.add_run()
            r0.text = "$ "
            d._style_run(r0, size, d.C["green_light"], d.FONT["mono"])
        r = p.add_run()
        r.text = ln
        d._style_run(r, size, d.C["text_on_dark_muted"] if comment else d.C["text_inverse"], d.FONT["mono"])
    d.name(box, "Terminal code")
    return [card, *dots, head, box]


CODE_SIZES = (15, 14, 13, 12.5, 12, 11.5, 11, 10.5, 10)
CODE_CHIP_X = 0.15  # the step chip straddles the right edge of the code card, so it never covers a line of code


def _mix(a: Any, b: Any, t: float) -> Any:
    return RGBColor(*(round(x * (1 - t) + y * t) for x, y in zip(a, b)))


def _code_box(slide: Any, x: float, y: float, w: float, h: float, lines: list[str], size: float, colors: list[Any], align: PP_ALIGN, label: str) -> Any:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (ln, color) in enumerate(zip(lines, colors)):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = Pt(size * 1.4)
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = ln
        d._style_run(r, size, color, d.FONT["mono"])
    d.name(box, label)
    return box


def r_code_steps(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Code card with one highlighted block per click and the explanation of that block on the right."""
    lines, focos = lam["lineas"], lam["focos"]
    card_w, max_h = 0.57 * d.CONTENT_W, BOTTOM - d.Y_BODY
    cw = card_w - 1.0
    nota = str(lam.get("nota") or "").strip()
    nota_lines = len(d.wrap_lines(nota, 12, card_w - 0.5)) if nota else 0
    nota_h = nota_lines * d.line_height_in(12) + 0.24 if nota else 0.0
    max_code_h = max_h - (nota_h + 0.16 if nota else 0.0)
    size = next((s for s in CODE_SIZES if len(lines) * s * 1.4 / 72 <= max_code_h - 0.8 and all(d.text_width_in(ln, s, d.FONT["mono"]) <= cw for ln in lines)), None)
    if size is None:
        raise ValueError(f"El código de la lámina '{lam.get('titular', '')}' no cabe en la tarjeta: acorta las líneas o reduce su número")
    pw = d.X1 - (d.X0 + card_w + 0.4)
    panel_h = sum(0.4 + len(d.wrap_lines(f["detalle"], 13, pw - 0.6)) * d.line_height_in(13) + 0.05 + 0.18 for f in focos) - 0.18
    card_h = min(max_code_h, max(0.6 + len(lines) * size * 1.4 / 72 + 0.3, min(panel_h, max_code_h)))
    card = d.rect(slide, d.X0, d.Y_BODY, card_w, card_h, fill=d.C["bg_cover"], radius=0.14, label="Code card")
    dots = [d.rect(slide, d.X0 + 0.25 + i * 0.2, d.Y_BODY + 0.2, 0.12, 0.12, fill=d.C[c], shape_type=MSO_SHAPE.OVAL, label="Code dot") for i, c in enumerate(("red", "yellow", "green"))]
    head = d.text(slide, d.X0 + 0.95, d.Y_BODY + 0.1, card_w - 1.2, 0.32, lam["archivo"], 11, d.C["text_on_dark_muted"], "medium", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Code file")
    top = d.Y_BODY + 0.6
    pitch = size * 1.4 / 72
    hl_groups = []
    chip_tops: list[float] = []
    for k, f in enumerate(focos, 1):
        hy = top + (f["desde"] - 1) * pitch - 0.02
        hh = (f["hasta"] - f["desde"] + 1) * pitch + 0.04
        hl = d.rect(slide, d.X0 + 0.12, hy, card_w - 0.24, hh, fill=_mix(d.C["bg_cover"], d.C["blue"], 0.35), radius=0.04, label=f"Code highlight {k}")
        bar = d.rect(slide, d.X0 + 0.14, hy + 0.03, 0.05, max(0.08, hh - 0.06), fill=d.C["yellow"], radius=0.02, label=f"Code highlight bar {k}")
        cy = hy + hh / 2 - 0.15
        for other in chip_tops:
            if abs(cy - other) < 0.32:
                cy = other + 0.32 if cy >= other else other - 0.32
        chip_tops.append(cy)
        chip = d.number_chip(slide, d.X0 + card_w - CODE_CHIP_X, cy, 0.3, str(k), "yellow", 11)
        d.name(chip, f"Code step chip {k}")
        hl_groups.append([hl, bar, chip])
    muted = d.C["text_on_dark_muted"]
    gutter = _code_box(slide, d.X0 + 0.2, top, 0.45, len(lines) * pitch, [str(i + 1) for i in range(len(lines))], size, [muted] * len(lines), PP_ALIGN.RIGHT, "Terminal code gutter")
    code = _code_box(slide, d.X0 + 0.8, top, cw, len(lines) * pitch, lines, size, [muted if ln.strip().startswith("#") else d.C["text_inverse"] for ln in lines], PP_ALIGN.LEFT, "Terminal code")
    note_shapes: list[Any] = []
    if nota:
        ny = d.Y_BODY + card_h + 0.16
        note_shapes = [
            d.rect(slide, d.X0, ny, card_w, nota_h, fill=d.tint(d.C["blue"], 0.88), radius=0.1, label="Code note card"),
            d.text(slide, d.X0 + 0.25, ny + 0.12, card_w - 0.5, nota_h - 0.24, nota, 12, d.C["text_primary"], "regular", markup=True, label="Code note"),
        ]
    px = d.X0 + card_w + 0.4
    y = d.Y_BODY
    panel = []
    for k, f in enumerate(focos, 1):
        bh = len(d.wrap_lines(f["detalle"], 13, pw - 0.6)) * d.line_height_in(13) + 0.05
        chip = d.number_chip(slide, px, y + 0.02, 0.42, str(k), "yellow", 13)
        t = d.text(slide, px + 0.6, y, pw - 0.6, 0.36, f["titulo"], 15, d.C["text_primary"], "semibold", label=f"Code step {k}")
        b = d.text(slide, px + 0.6, y + 0.4, pw - 0.6, bh, f["detalle"], 13, d.C["text_secondary"], "regular", markup=True)
        panel.append([chip, t, b])
        y += 0.4 + bh + 0.18
    if y - 0.18 > BOTTOM:
        raise ValueError(f"Las explicaciones de la lámina '{lam.get('titular', '')}' no caben junto al código: acorta los 'detalle' de los focos")
    _after(deck, slide, [card, *dots, head, gutter, code, *note_shapes], "fade")
    for k, group in enumerate(hl_groups):
        _click(deck, slide, group, "fade")
        if k:
            _after(deck, slide, hl_groups[k - 1], "fade_out")
        _after(deck, slide, panel[k], "wipe_right")


def _code_size(lines: list[str], width: float, height: float, sizes: tuple[float, ...] = CODE_SIZES) -> float | None:
    """Largest mono size whose lines fit the width without wrapping and whose rows fit the height."""
    return next((s for s in sizes if len(lines) * s * 1.4 / 72 <= height and all(d.text_width_in(ln, s, d.FONT["mono"]) <= width for ln in lines)), None)


def _dark_card(slide: Any, x: float, y: float, w: float, h: float, title: str, prefix: str) -> list[Any]:
    """Dark card with three window dots and a file or tool name."""
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_cover"], radius=0.14, label=f"{prefix} card")
    dots = [d.rect(slide, x + 0.25 + i * 0.2, y + 0.2, 0.12, 0.12, fill=d.C[c], shape_type=MSO_SHAPE.OVAL, label=f"{prefix} dot") for i, c in enumerate(("red", "yellow", "green"))]
    head = d.text(slide, x + 0.95, y + 0.1, w - 1.2, 0.32, title, 11, d.C["text_on_dark_muted"], "medium", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"{prefix} file")
    return [card, *dots, head]


def _step_h(title: str, detail: str, w: float) -> tuple[float, float]:
    """Heights of the title and the detail of a numbered side panel step that is w wide."""
    th = len(d.wrap_lines(title, 15, w - 0.6, d.FONT["semibold"])) * d.line_height_in(15)
    return th, len(d.wrap_lines(detail, 13, w - 0.6)) * d.line_height_in(13) + 0.05


def _panel_step(slide: Any, x: float, y: float, w: float, chip: str, color: str, title: str, detail: str, label: str, gap: float = 0.0) -> list[Any]:
    """Numbered chip, title and detail of a side panel, with `gap` inches left free between title and detail."""
    th, bh = _step_h(title, detail, w)
    c = d.number_chip(slide, x, y + 0.02, 0.42, chip, color, 13)
    t = d.text(slide, x + 0.6, y, w - 0.6, th, title, 15, d.C["text_primary"], "semibold", label=label)
    b = d.text(slide, x + 0.6, y + th + 0.04 + gap, w - 0.6, bh, detail, 13, d.C["text_secondary"], "regular", markup=True)
    return [c, t, b]


def _validate_bug_hunt(lam: dict[str, Any], where: str) -> None:
    lines = lam.get("lineas") or []
    if not 3 <= len(lines) <= 16:
        raise ValueError(f"{where}: usa entre 3 y 16 'lineas'")
    err, fix = lam.get("error") or {}, lam.get("arreglo") or {}
    desde, hasta = err.get("desde"), err.get("hasta")
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (desde, hasta)) or not 1 <= desde <= hasta <= len(lines):
        raise ValueError(f"{where}: 'error' debe cumplir 1 <= desde <= hasta <= {len(lines)} (número de 'lineas')")
    if not 1 <= len(fix.get("lineas") or []) <= 5:
        raise ValueError(f"{where}: 'arreglo' necesita entre 1 y 5 'lineas'")
    for key, part in (("error", err), ("arreglo", fix)):
        if not str(part.get("titulo", "")).strip() or not str(part.get("detalle", "")).strip():
            raise ValueError(f"{where}: '{key}' necesita 'titulo' y 'detalle'")


def r_bug_hunt(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Code with a hidden bug: a hint first, one click marks the faulty lines and the next shows the fix."""
    lines, err, fix = lam["lineas"], lam["error"], lam["arreglo"]
    who = lam.get("titular", "")
    card_w, max_h = 0.57 * d.CONTENT_W, BOTTOM - d.Y_BODY
    size = _code_size(lines, card_w - 1.0, max_h - 0.9)
    if size is None:
        raise ValueError(f"El código de la lámina '{who}' no cabe en la tarjeta: acorta las líneas o reduce su número")
    pitch = size * 1.4 / 72
    px = d.X0 + card_w + 0.4
    pw = d.X1 - px
    fix_size = _code_size(fix["lineas"], pw - 1.0, 5 * 13 * 1.4 / 72, tuple(s for s in CODE_SIZES if s <= 13))
    if fix_size is None:
        raise ValueError(f"La corrección de la lámina '{who}' no cabe en el panel: acorta sus líneas")
    fix_h = 0.3 + len(fix["lineas"]) * fix_size * 1.4 / 72
    hint = str(lam.get("pista", "")).strip()
    hint_h = len(d.wrap_lines(f"Pista: {hint}", 13, pw - 0.5)) * d.line_height_in(13) + 0.3 if hint else 0.0
    t1, b1 = _step_h(err["titulo"], err["detalle"], pw)
    t2, b2 = _step_h(fix["titulo"], fix["detalle"], pw)
    panel_h = (hint_h + 0.18 if hint else 0.0) + t1 + 0.04 + b1 + 0.18 + t2 + 0.04 + fix_h + 0.12 + b2
    if panel_h > max_h:
        raise ValueError(f"La pista, el error y la corrección de la lámina '{who}' no caben junto al código: acorta sus textos")
    card_h = min(max_h, 0.9 + len(lines) * pitch)
    card = _dark_card(slide, d.X0, d.Y_BODY, card_w, card_h, lam["archivo"], "Bug")
    top = d.Y_BODY + 0.6
    hy = top + (err["desde"] - 1) * pitch - 0.02
    hh = (err["hasta"] - err["desde"] + 1) * pitch + 0.04
    mark = [d.rect(slide, d.X0 + 0.12, hy, card_w - 0.24, hh, fill=_mix(d.C["bg_cover"], d.C["red"], 0.45), radius=0.04, label="Bug highlight"),
            d.rect(slide, d.X0 + 0.14, hy + 0.03, 0.05, max(0.08, hh - 0.06), fill=d.C["red"], radius=0.02, label="Bug highlight bar"),
            d.name(d.number_chip(slide, d.X0 + card_w - CODE_CHIP_X, hy + hh / 2 - 0.15, 0.3, "!", "red", 11), "Bug highlight chip")]
    muted = d.C["text_on_dark_muted"]
    gutter = _code_box(slide, d.X0 + 0.2, top, 0.45, len(lines) * pitch, [str(i + 1) for i in range(len(lines))], size, [muted] * len(lines), PP_ALIGN.RIGHT, "Terminal code gutter")
    code = _code_box(slide, d.X0 + 0.8, top, card_w - 1.0, len(lines) * pitch, lines, size, [muted if ln.strip().startswith("#") else d.C["text_inverse"] for ln in lines], PP_ALIGN.LEFT, "Terminal code")
    _after(deck, slide, [*card, gutter, code], "fade")
    y = d.Y_BODY
    if hint:
        _after(deck, slide, [d.rect(slide, px, y, pw, hint_h, fill=d.tint(d.C["yellow"], 0.82), radius=0.12, label="Bug hint card"),
                             d.text(slide, px + 0.25, y + 0.15, pw - 0.5, hint_h - 0.3, f"Pista: {hint}", 13, d.C["text_primary"], "regular", markup=True, label="Bug hint")], "fade")
        y += hint_h + 0.18
    found = _panel_step(slide, px, y, pw, "1", "red", err["titulo"], err["detalle"], "Bug step 1")
    y += t1 + 0.04 + b1 + 0.18
    fixed = _panel_step(slide, px, y, pw, "2", "green", fix["titulo"], fix["detalle"], "Bug step 2", gap=fix_h + 0.12)
    fy = y + t2 + 0.04
    fix_card = [d.rect(slide, px + 0.6, fy, pw - 0.6, fix_h, fill=d.C["bg_cover"], radius=0.1, label="Bug fix card"),
                d.rect(slide, px + 0.66, fy + 0.08, 0.05, max(0.16, fix_h - 0.16), fill=d.C["green"], radius=0.025, label="Bug fix bar")]
    fix_code = _code_box(slide, px + 0.85, fy + 0.15, pw - 1.0, fix_h - 0.3, fix["lineas"], fix_size, [d.C["text_inverse"]] * len(fix["lineas"]), PP_ALIGN.LEFT, "Terminal code fix")
    _click(deck, slide, mark, "fade")
    _after(deck, slide, found, "wipe_right")
    _click(deck, slide, fixed[:2], "fade")
    _after(deck, slide, [*fix_card, fix_code, fixed[2]], "wipe_right")


TERMINAL_STEP_SIZES = (13, 12.5, 12, 11.5, 11, 10.5, 10)
TERMINAL_STEP_PITCH = 1.32  # line pitch relative to the font size


def _command_lines(step: dict[str, Any]) -> list[str]:
    cmd = step["comando"]
    return [cmd] if isinstance(cmd, str) else list(cmd)


def _mono_rows(lines: list[str], size: float, w: float) -> int:
    return sum(len(d.wrap_lines(ln or " ", size, w, d.FONT["mono"])) for ln in lines)


def _mono_box(slide: Any, x: float, y: float, w: float, h: float, paras: list[list[tuple[str, Any]]], size: float, label: str) -> Any:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = Pt(size * TERMINAL_STEP_PITCH)
        p.space_after = Pt(0)
        for text_, color in runs:
            r = p.add_run()
            r.text = text_
            d._style_run(r, size, color, d.FONT["mono"])
    d.name(box, label)
    return box


def _validate_terminal_steps(lam: dict[str, Any], where: str) -> None:
    pasos = lam.get("pasos") or []
    if not 2 <= len(pasos) <= 4:
        raise ValueError(f"{where}: usa entre 2 y 4 'pasos'")
    for k, p in enumerate(pasos, 1):
        cmd = p.get("comando")
        cmds = [cmd] if isinstance(cmd, str) else cmd
        if not isinstance(cmds, list) or not 1 <= len(cmds) <= 6 or not all(isinstance(c, str) and c.strip() for c in cmds):
            raise ValueError(f"{where}: el paso {k} necesita 'comando', un texto o una lista de 1 a 6 líneas")
        salida = p.get("salida", [])
        if not isinstance(salida, list) or len(salida) > 6 or not all(isinstance(s, str) for s in salida):
            raise ValueError(f"{where}: la 'salida' del paso {k} debe ser una lista de hasta 6 líneas")
        if not str(p.get("titulo", "")).strip() or not str(p.get("detalle", "")).strip():
            raise ValueError(f"{where}: el paso {k} necesita 'titulo' y 'detalle'")


def r_terminal_steps(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Terminal session: each click types one command, its output follows, and the side panel explains it."""
    pasos = lam["pasos"]
    who = lam.get("titular", "")
    term_w, max_h = 0.6 * d.CONTENT_W, BOTTOM - d.Y_BODY
    note = str(lam.get("nota_salida", "")).strip()
    card_max = max_h - (0.4 if note else 0.0)
    tw = term_w - 0.6
    gap = 0.14
    shown = [([f"$ {c}" if prompted else f"  {c}" for c, prompted in zip(_command_lines(p), _prompted(_command_lines(p)))], p.get("salida", [])) for p in pasos]
    size = next((s for s in TERMINAL_STEP_SIZES if sum((_mono_rows(c, s, tw) + _mono_rows(o, s, tw)) * s * TERMINAL_STEP_PITCH / 72 for c, o in shown) + gap * (len(shown) - 1) <= card_max - 0.8), None)
    if size is None:
        raise ValueError(f"Los comandos de la lámina '{who}' no caben en la terminal: acorta los comandos o las salidas")
    pitch = size * TERMINAL_STEP_PITCH / 72
    px = d.X0 + term_w + 0.4
    pw = d.X1 - px
    heights = [_step_h(p["titulo"], p["detalle"], pw) for p in pasos]
    panel_h = sum(t + 0.04 + b for t, b in heights) + 0.18 * (len(pasos) - 1)
    if panel_h > max_h:
        raise ValueError(f"Las explicaciones de la lámina '{who}' no caben junto a la terminal: acorta los 'detalle' de los pasos")
    used = sum((_mono_rows(c, size, tw) + _mono_rows(o, size, tw)) * pitch for c, o in shown) + gap * (len(shown) - 1)
    card_h = min(card_max, 0.8 + used)
    card = _dark_card(slide, d.X0, d.Y_BODY, term_w, card_h, lam.get("titulo", "Cloud Shell"), "Terminal")
    extra = []
    if note:
        extra.append(d.text(slide, d.X0, d.Y_BODY + card_h + 0.08, term_w, 0.3, note, 12, d.C["text_secondary"], "regular", label="Terminal output note"))
    _after(deck, slide, [*card, *extra], "fade")
    y, py = d.Y_BODY + 0.6, d.Y_BODY
    for k, ((cmd, out), p, (th, bh)) in enumerate(zip(shown, pasos, heights), 1):
        ch = _mono_rows(cmd, size, tw) * pitch
        paras = [[("$ ", d.C["green_light"]), (c[2:], d.C["text_inverse"])] if c.startswith("$ ") else [(c, d.C["text_inverse"])] for c in cmd]
        cmd_box = _mono_box(slide, d.X0 + 0.3, y, tw, ch, paras, size, f"Terminal code step {k}")
        y += ch
        out_box = None
        if out:
            oh = _mono_rows(out, size, tw) * pitch
            out_box = _mono_box(slide, d.X0 + 0.3, y, tw, oh, [[(o, d.C["text_on_dark_muted"])] for o in out], size, f"Terminal code output {k}")
            y += oh
        y += gap
        panel = _panel_step(slide, px, py, pw, str(k), "blue", p["titulo"], p["detalle"], f"Terminal note {k}")
        py += th + 0.04 + bh + 0.18
        _click(deck, slide, [cmd_box], "wipe_right")
        _after(deck, slide, panel, "wipe_right")
        if out_box is not None:
            _after(deck, slide, [out_box], "fade")


INSTANCE_STATES = {"frio": ("yellow", "Arranque en frío"), "atiende": ("blue", "Atiende peticiones"), "ociosa": ("green", "Ociosa y lista"), "apagada": ("red", "Apagada")}
INSTANCE_LABEL_W = 1.75


INSTANCE_NOTE_COLS = 3
INSTANCE_NOTE_GAP = 0.3
INSTANCE_ROW_GAP = 0.12


def _instance_note_w(count: int) -> float:
    cols = min(INSTANCE_NOTE_COLS, count)
    return (d.CONTENT_W - INSTANCE_NOTE_GAP * (cols - 1)) / cols


def _instance_note_rows(pasos: list[dict[str, Any]]) -> list[float]:
    """Height of each row of the narration grid, filled left to right in step order."""
    w = _instance_note_w(len(pasos))
    rows = [pasos[i:i + INSTANCE_NOTE_COLS] for i in range(0, len(pasos), INSTANCE_NOTE_COLS)]
    return [max(sum(_step_h(p["etiqueta"], p["detalle"], w)) + 0.04 for p in row) for row in rows]


def _validate_instance_timeline(lam: dict[str, Any], where: str) -> None:
    lanes = lam.get("carriles") or []
    if not 1 <= len(lanes) <= 4:
        raise ValueError(f"{where}: usa entre 1 y 4 'carriles'")
    ids = [c.get("id") for c in lanes]
    if len(set(ids)) != len(ids) or not all(ids) or not all(str(c.get("titulo", "")).strip() for c in lanes):
        raise ValueError(f"{where}: cada carril necesita un 'id' único y un 'titulo'")
    pasos = lam.get("tramos") or []
    if not 2 <= len(pasos) <= 6:
        raise ValueError(f"{where}: usa entre 2 y 6 'tramos'")
    is_num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    for k, p in enumerate(pasos, 1):
        if p.get("carril") not in ids:
            raise ValueError(f"{where}: el tramo {k} apunta a un 'carril' que no existe")
        if not is_num(p.get("desde")) or not is_num(p.get("hasta")) or not 0 <= p["desde"] < p["hasta"]:
            raise ValueError(f"{where}: el tramo {k} debe cumplir 0 <= desde < hasta")
        if p.get("estado") not in INSTANCE_STATES:
            raise ValueError(f"{where}: el 'estado' del tramo {k} debe ser uno de {sorted(INSTANCE_STATES)}")
        if not str(p.get("etiqueta", "")).strip() or not str(p.get("detalle", "")).strip():
            raise ValueError(f"{where}: el tramo {k} necesita 'etiqueta' y 'detalle'")
        if len(d.wrap_lines(p["detalle"], 13, _instance_note_w(len(pasos)) - 0.6)) > 2:
            raise ValueError(f"{where}: el 'detalle' del tramo {k} ocupa más de 2 líneas, acórtalo")
    for lane in ids:
        spans = sorted((p["desde"], p["hasta"]) for p in pasos if p["carril"] == lane)
        if any(b[0] < a[1] for a, b in zip(spans, spans[1:])):
            raise ValueError(f"{where}: dos tramos del carril '{lane}' se superponen en el tiempo")


def r_instance_timeline(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Instances on lanes over time: each click adds one numbered state bar and its narration.
    The narrations stay in a numbered grid below the lanes, so a PDF export reads them in order."""
    lanes, pasos = lam["carriles"], lam["tramos"]
    who = lam.get("titular", "")
    used = list(dict.fromkeys(p["estado"] for p in pasos))
    legend, x = [], d.X0
    for est in used:
        acc, label = INSTANCE_STATES[est]
        legend.append(d.rect(slide, x, d.Y_BODY + 0.05, 0.22, 0.22, fill=d.tint(d.C[acc], 0.72), line=d.C[acc], radius=0.04, label="Instance legend swatch"))
        lw = d.text_width_in(label, 12) + 0.1
        legend.append(d.text(slide, x + 0.32, d.Y_BODY, lw, 0.32, label, 12, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Instance legend"))
        x += 0.32 + lw + 0.3
    top = d.Y_BODY + 0.5
    row_h = _instance_note_rows(pasos)
    notes_h = sum(row_h) + INSTANCE_ROW_GAP * (len(row_h) - 1)
    lane_h = min(0.8, (BOTTOM - notes_h - 0.5 - top) / len(lanes))
    if lane_h < 0.45:
        raise ValueError(f"La línea de tiempo de la lámina '{who}' no cabe: usa menos carriles o tramos más cortos")
    bar_h = min(0.5, lane_h - 0.16)
    tl_x = d.X0 + INSTANCE_LABEL_W + 0.1
    tl_w = d.X1 - tl_x
    unit = tl_w / max(p["hasta"] for p in pasos)
    rows: dict[str, float] = {}
    base = []
    for i, lane in enumerate(lanes):
        ly = top + i * lane_h
        rows[lane["id"]] = ly + (lane_h - bar_h) / 2
        base.append(d.text(slide, d.X0, ly, INSTANCE_LABEL_W, lane_h, lane["titulo"], 13, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Instance lane {i + 1}"))
        base.append(d.rect(slide, tl_x, rows[lane["id"]], tl_w, bar_h, line=d.C["border"], radius=0.08, dash=True, label="Instance track"))
    axis_y = top + len(lanes) * lane_h + 0.08
    base.append(d.line(slide, tl_x, axis_y, d.X1, axis_y, d.C["muted_badge"], 1.25, arrow=True, label="Instance axis"))
    axis_label = lam.get("eje", "Tiempo")
    aw = d.text_width_in(axis_label, 12) + 0.1
    base.append(d.text(slide, d.X1 - aw, axis_y + 0.04, aw, 0.3, axis_label, 12, d.C["text_secondary"], "regular", wrap=False, label="Instance axis label"))
    _after(deck, slide, [*legend, *base], "fade")
    note_y = axis_y + 0.42
    note_w = _instance_note_w(len(pasos))
    for k, p in enumerate(pasos, 1):
        acc = INSTANCE_STATES[p["estado"]][0]
        bx = tl_x + p["desde"] * unit + 0.02
        bw = (p["hasta"] - p["desde"]) * unit - 0.04
        if bw < 0.45:
            raise ValueError(f"El tramo {k} de la lámina '{who}' es demasiado corto para verse: alárgalo o acorta la escala")
        by = rows[p["carril"]]
        bar = [d.rect(slide, bx, by, bw, bar_h, fill=d.tint(d.C[acc], 0.72), line=d.C[acc], line_pt=1.25, radius=0.08, label=f"Instance step {k}"),
               d.name(d.number_chip(slide, bx + 0.07, by + (bar_h - 0.3) / 2, 0.3, str(k), acc, 11), f"Instance chip {k}")]
        r, c = divmod(k - 1, INSTANCE_NOTE_COLS)
        ny = note_y + sum(row_h[:r]) + INSTANCE_ROW_GAP * r
        note = _panel_step(slide, d.X0 + c * (note_w + INSTANCE_NOTE_GAP), ny, note_w, str(k), acc, p["etiqueta"], p["detalle"], f"Instance note {k}")
        _click(deck, slide, bar, "wipe_right")
        _after(deck, slide, note, "fade")
    if note_y + notes_h > BOTTOM + 0.01:
        raise ValueError(f"La línea de tiempo de la lámina '{who}' no cabe: usa menos carriles")


CLUE_COLORS = ["yellow", "blue", "green", "pink"]
ANATOMY_SIZES = (15, 14, 13.5, 13, 12.5, 12)
ANATOMY_PITCH = 1.3


def _wrap_spans(text: str, size: float, width: float, family: str) -> list[tuple[int, int]]:
    """Greedy word wrap that keeps the character span of each line, so a highlight can sit over its words."""
    spans: list[tuple[int, int]] = []
    start = end = -1
    for m in re.finditer(r"\S+", text):
        if start < 0:
            start, end = m.start(), m.end()
            continue
        if d.text_width_in(text[start:m.end()], size, family) > width:
            spans.append((start, end))
            start = m.start()
        end = m.end()
    if start >= 0:
        spans.append((start, end))
    return spans


def _validate_question_anatomy(lam: dict[str, Any], where: str) -> None:
    stem = str(lam.get("enunciado", "")).strip()
    if not stem or words(stem) > 80:
        raise ValueError(f"{where}: 'enunciado' necesita entre 1 y 80 palabras")
    if not str(lam.get("fuente", "")).strip() or not str(lam.get("por_que", "")).strip():
        raise ValueError(f"{where}: faltan 'fuente' o 'por_que'")
    pistas = lam.get("pistas") or []
    if not 2 <= len(pistas) <= 4:
        raise ValueError(f"{where}: usa entre 2 y 4 'pistas'")
    spans = []
    for k, p in enumerate(pistas, 1):
        frase = str(p.get("frase", ""))
        if not frase.strip() or frase not in stem:
            raise ValueError(f"{where}: la 'frase' de la pista {k} debe copiarse tal cual del 'enunciado'")
        if not str(p.get("nota", "")).strip():
            raise ValueError(f"{where}: la pista {k} necesita 'nota'")
        s = stem.find(frase)
        spans.append((s, s + len(frase)))
    spans.sort()
    if any(b[0] < a[1] for a, b in zip(spans, spans[1:])):
        raise ValueError(f"{where}: dos pistas marcan el mismo texto")
    opciones = lam.get("opciones") or []
    letras = [o.get("letra") for o in opciones]
    if not 2 <= len(opciones) <= 4 or len(set(letras)) != len(letras) or not all(str(o.get("texto", "")).strip() for o in opciones):
        raise ValueError(f"{where}: usa entre 2 y 4 'opciones' con 'letra' única y 'texto'")
    if lam.get("respuesta") not in letras:
        raise ValueError(f"{where}: 'respuesta' debe ser la letra de una opción")


def r_question_anatomy(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Exam style question: each click highlights the words that decide it and explains them, the last click answers."""
    stem, pistas, opciones = lam["enunciado"].strip(), lam["pistas"], lam["opciones"]
    who = lam.get("titular", "")
    left_w, max_h, pad = 0.58 * d.CONTENT_W, BOTTOM - d.Y_BODY, 0.22
    tw, ow = left_w - 2 * pad, left_w - 0.55
    family = d.FONT["regular"]
    opt_h = [max(0.36, len(d.wrap_lines(o["texto"], 13, ow)) * d.line_height_in(13)) for o in opciones]
    plan = None
    for size in ANATOMY_SIZES:
        spans = _wrap_spans(stem, size, tw, family)
        pitch = size * ANATOMY_PITCH / 72
        card_h = 0.5 + len(spans) * pitch + pad
        if card_h + 0.15 + sum(h + 0.1 for h in opt_h) <= max_h:
            plan = size, spans, pitch, card_h
            break
    if plan is None:
        raise ValueError(f"El enunciado y las opciones de la lámina '{who}' no caben: acórtalos")
    size, spans, pitch, card_h = plan
    px = d.X0 + left_w + 0.35
    pw = d.X1 - px
    note_h = [max(0.42, len(d.wrap_lines(p["nota"], 13, pw - 0.6)) * d.line_height_in(13)) for p in pistas]
    why_h = len(d.wrap_lines(lam["por_que"], 13, pw - 0.5)) * d.line_height_in(13)
    chosen = next(o["texto"] for o in opciones if o["letra"] == lam["respuesta"])
    chosen_h = len(d.wrap_lines(chosen, 12, pw - 0.5, d.FONT["medium"])) * d.line_height_in(12)
    answer_h = 0.2 + d.line_height_in(15) + 0.06 + chosen_h + 0.1 + why_h + 0.2
    if sum(h + 0.16 for h in note_h) + answer_h > max_h:
        raise ValueError(f"Las notas y la respuesta de la lámina '{who}' no caben en el panel: acórtalas")
    card = d.rect(slide, d.X0, d.Y_BODY, left_w, card_h, fill=d.C["bg_content"], line=d.C["border"], radius=0.14, label="Anatomy card")
    source = d.text(slide, d.X0 + pad, d.Y_BODY + 0.12, tw, 0.3, f"Fuente: {lam['fuente']}", 12, d.C["text_secondary"], "medium", wrap=False, label="Anatomy source")
    tx, ty = d.X0 + pad, d.Y_BODY + 0.5
    raw = lambda s: d.text_width_in(s, size, family) / d.MEASURE_SAFETY  # noqa: E731
    marks = []
    for k, p in enumerate(pistas, 1):
        s = stem.find(p["frase"])
        e = s + len(p["frase"])
        segs = []
        for i, (ls, le) in enumerate(spans):
            a, b = max(s, ls), min(e, le)
            if a < b:
                suffix = "" if not segs else chr(ord("a") + len(segs))
                segs.append(d.rect(slide, tx + raw(stem[ls:a]) - 0.03, ty + i * pitch, raw(stem[a:b]) + 0.06, pitch, fill=d.tint(d.C[CLUE_COLORS[k - 1]], 0.62), radius=0.04, label=f"Clue highlight {k}{suffix}"))
        marks.append(segs)
    stem_box = slide.shapes.add_textbox(Inches(tx), Inches(ty), Inches(tw + 0.1), Inches(len(spans) * pitch))
    tf = stem_box.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (ls, le) in enumerate(spans):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.line_spacing = Pt(size * ANATOMY_PITCH)
        para.space_after = Pt(0)
        r = para.add_run()
        r.text = stem[ls:le]
        d._style_run(r, size, d.C["text_primary"], family)
    d.name(stem_box, "!!Quiz source stem")
    y = d.Y_BODY + card_h + 0.15
    answer_row = None
    rows = []
    for o, h in zip(opciones, opt_h):
        if o["letra"] == lam["respuesta"]:
            answer_row = d.rect(slide, d.X0 - 0.05, y - 0.05, left_w + 0.1, h + 0.1, fill=d.tint(d.C["green"], 0.8), radius=0.08, label="Anatomy answer row")
        rows.append(d.number_chip(slide, d.X0 + 0.05, y + 0.01, 0.34, o["letra"], "blue", 12))
        rows.append(d.text(slide, d.X0 + 0.55, y, ow, h, o["texto"], 13, d.C["text_primary"], "regular", label=f"!!Quiz source option {o['letra']}"))
        y += h + 0.1
    _after(deck, slide, [card, source, stem_box, *rows], "fade")
    py = d.Y_BODY
    for k, (p, h) in enumerate(zip(pistas, note_h), 1):
        chip = d.number_chip(slide, px, py + 0.02, 0.42, str(k), CLUE_COLORS[k - 1], 13)
        note = d.text(slide, px + 0.6, py, pw - 0.6, h, p["nota"], 13, d.C["text_primary"], "regular", markup=True, label=f"Clue note {k}")
        _click(deck, slide, marks[k - 1], "fade")
        _after(deck, slide, [chip, note], "wipe_right")
        py += h + 0.16
    box = d.rect(slide, px, py, pw, answer_h, fill=d.tint(d.C["green"], 0.85), line=d.C["green"], radius=0.12, label="Anatomy answer card")
    hy = py + 0.2 + d.line_height_in(15) + 0.06
    head = d.text(slide, px + 0.25, py + 0.2, pw - 0.5, d.line_height_in(15), f"Respuesta {lam['respuesta']}", 15, d.C["text_green"], "semibold", label="Anatomy answer")
    option = d.text(slide, px + 0.25, hy, pw - 0.5, chosen_h, chosen, 12, d.C["text_secondary"], "medium", label="!!Quiz source answer")
    why = d.text(slide, px + 0.25, hy + chosen_h + 0.1, pw - 0.5, why_h, lam["por_que"], 13, d.C["text_primary"], "regular", markup=True, label="Anatomy why")
    _click(deck, slide, [answer_row], "fade")
    _after(deck, slide, [box, head, option, why], "wipe_right")


BLANK = "____"
FILL_SIZES = (14, 13.5, 13, 12.5, 12, 11.5, 11, 10.5, 10)


def _validate_fill_command(lam: dict[str, Any], where: str) -> None:
    lines = lam.get("lineas") or []
    if not 1 <= len(lines) <= 8 or not all(isinstance(ln, str) for ln in lines):
        raise ValueError(f"{where}: usa entre 1 y 8 'lineas' de texto")
    if sum(ln.count(BLANK) for ln in lines) != 1:
        raise ValueError(f"{where}: escribe exactamente un hueco {BLANK} en 'lineas'")
    opciones = lam.get("opciones") or []
    letras = [o.get("letra") for o in opciones]
    if not 2 <= len(opciones) <= 4 or len(set(letras)) != len(letras) or not all(str(o.get("texto", "")).strip() for o in opciones):
        raise ValueError(f"{where}: usa entre 2 y 4 'opciones' con 'letra' única y 'texto'")
    if lam.get("respuesta") not in letras:
        raise ValueError(f"{where}: 'respuesta' debe ser la letra de una opción")
    if not str(lam.get("por_que", "")).strip():
        raise ValueError(f"{where}: falta 'por_que'")


def r_fill_command(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """A real command with one blank, split in two slides: the question shows the options and the empty blank, the answer fills it and explains it."""
    who = lam.get("titular", "")
    answering = (lam.get("_fill") or {}).get("part", "question") == "answer"
    opciones = lam["opciones"]
    answer = next(o["texto"] for o in opciones if o["letra"] == lam["respuesta"])
    lines = [ln if ln[:1].isspace() or ln.startswith("#") else f"$ {ln}" for ln in lam["lineas"]]
    filled = [ln.replace(BLANK, answer) for ln in lines]
    row = next(i for i, ln in enumerate(lines) if BLANK in ln)
    before, after = lines[row].split(BLANK)
    pad_l = 0.03 if (before and not before.endswith(" ")) else 0.0
    pad_r = 0.03 if after else 0.0
    card_w, max_h = 0.58 * d.CONTENT_W, BOTTOM - d.Y_BODY
    mono = d.FONT["mono"]
    exact = lambda t, sz: d.text_width_in(t, sz, mono) / d.MEASURE_SAFETY  # noqa: E731  a monospaced width is exact
    fits_line = lambda s: all(exact(ln, s) + 0.05 <= card_w - 0.6 for ln in filled)
    fits_blank = lambda s: exact(before, s) + pad_l + exact(answer, s) + pad_r + exact(after, s) + 0.04 <= card_w - 0.6
    size = next((s for s in FILL_SIZES if fits_line(s) and fits_blank(s) and len(lines) * s * 1.4 / 72 <= max_h - 0.9), None)
    if size is None:
        raise ValueError(f"El comando de la lámina '{who}' no cabe en la tarjeta: acorta sus líneas")
    pitch = size * 1.4 / 72
    px = d.X0 + card_w + 0.4
    pw = d.X1 - px
    ow = pw - 0.55
    words_ = [w for o in opciones for w in o["texto"].split()]
    osz = next((sz for sz in (12, 11.5, 11, 10.5, 10) if all(exact(w, sz) <= ow for w in words_)), None)
    if osz is None:
        raise ValueError(f"Una opción de la lámina '{who}' tiene una palabra más ancha que el panel: acórtala")
    opt_h = [max(0.36, len(d.wrap_lines(o["texto"], osz, ow, mono)) * d.line_height_in(osz)) for o in opciones]
    hint = str(lam.get("pista", "")).strip()
    hint_h = len(d.wrap_lines(f"Pista: {hint}", 13, pw - 0.5)) * d.line_height_in(13) + 0.3 if hint else 0.0
    why_h = len(d.wrap_lines(lam["por_que"], 13, pw - 0.5)) * d.line_height_in(13)
    answer_h = 0.2 + d.line_height_in(15) + 0.06 + why_h + 0.2
    panel_h = (hint_h + 0.18 if hint else 0.0) + sum(h + 0.1 for h in opt_h) + 0.1 + answer_h
    if panel_h > max_h:
        raise ValueError(f"La pista, las opciones y la respuesta de la lámina '{who}' no caben: acórtalas")
    card_h = min(max_h, 0.9 + len(lines) * pitch)
    card = _dark_card(slide, d.X0, d.Y_BODY, card_w, card_h, lam.get("titulo", "Cloud Shell"), "Fill")
    top = d.Y_BODY + 0.6
    tx = d.X0 + 0.3
    line_colors = [d.C["text_on_dark_muted"] if ln.strip().startswith("#") else d.C["text_inverse"] for ln in lines]
    parts: list[Any] = []
    if row > 0:
        parts.append(_code_box(slide, tx, top, card_w - 0.6, row * pitch, lines[:row], size, line_colors[:row], PP_ALIGN.LEFT, "Terminal code"))
    by = top + row * pitch
    before_w = exact(before, size)
    ans_w = exact(answer, size)
    bx = tx + before_w + pad_l
    if before:
        parts.append(_code_box(slide, tx, by, max(d.text_width_in(before, size, mono), before_w + 0.04), pitch, [before], size, [d.C["text_inverse"]], PP_ALIGN.LEFT, "Terminal code before"))
    slot = d.rect(slide, bx - 0.025, by - 0.01, ans_w + 0.05, pitch + 0.02, line=d.C["yellow"], line_pt=1.25, radius=0.04, dash=True, label="Fill blank")
    fill = _code_box(slide, bx, by, max(d.text_width_in(answer, size, mono), ans_w + 0.04), pitch, [answer], size, [d.C["green_light"]], PP_ALIGN.LEFT, "Terminal code answer") if answering else None
    if after:
        ax = bx + ans_w + pad_r
        after_w = max(exact(after, size) + 0.04, card_w - 0.6 - (ax - tx))
        parts.append(_code_box(slide, ax, by, after_w, pitch, [after], size, [d.C["text_inverse"]], PP_ALIGN.LEFT, "Terminal code after"))
    if row + 1 < len(lines):
        parts.append(_code_box(slide, tx, top + (row + 1) * pitch, card_w - 0.6, (len(lines) - row - 1) * pitch, lines[row + 1:], size, line_colors[row + 1:], PP_ALIGN.LEFT, "Terminal code below"))
    _after(deck, slide, [*card, *parts, slot], "fade")
    if answering:
        right = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
        d.link_button(slide, right, "◂ Ver pregunta", deck.slides[n - 2][1], False)
    y = d.Y_BODY
    if hint:
        _after(deck, slide, [d.rect(slide, px, y, pw, hint_h, fill=d.tint(d.C["yellow"], 0.82), radius=0.12, label="Fill hint card"),
                             d.text(slide, px + 0.25, y + 0.15, pw - 0.5, hint_h - 0.3, f"Pista: {hint}", 13, d.C["text_primary"], "regular", markup=True, label="Fill hint")], "fade")
        y += hint_h + 0.18
    rows, answer_row = [], None
    for o, h in zip(opciones, opt_h):
        if answering and o["letra"] == lam["respuesta"]:
            answer_row = d.rect(slide, px - 0.05, y - 0.05, pw + 0.1, h + 0.1, fill=d.tint(d.C["green"], 0.8), radius=0.08, label="Fill answer row")
        rows.append(d.number_chip(slide, px + 0.05, y + 0.01, 0.34, o["letra"], "blue", 12))
        rows.append(d.text(slide, px + 0.55, y, ow, h, o["texto"], osz, d.C["text_primary"], "mono", label=f"Terminal code option {o['letra']}"))
        y += h + 0.1
    _after(deck, slide, rows, "fade")
    if not answering:
        return
    y += 0.1
    box = d.rect(slide, px, y, pw, answer_h, fill=d.tint(d.C["green"], 0.85), line=d.C["green"], radius=0.12, label="Fill answer card")
    head = d.text(slide, px + 0.25, y + 0.2, pw - 0.5, d.line_height_in(15), f"Respuesta {lam['respuesta']}", 15, d.C["text_green"], "semibold", label="Fill answer")
    why = d.text(slide, px + 0.25, y + 0.2 + d.line_height_in(15) + 0.06, pw - 0.5, why_h, lam["por_que"], 13, d.C["text_primary"], "regular", markup=True, label="Fill why")
    _after(deck, slide, [answer_row, fill], "fade")
    _after(deck, slide, [box, head, why], "wipe_right")


MATRIX_VALUES = {"si": ("green", "check_circle", "Sí", "text_green"), "no": ("red", "close", "No", "text_red")}
MATRIX_HEAD_W = 2.7
MATRIX_NOTE_GAP = 0.3


def _validate_permission_matrix(lam: dict[str, Any], where: str) -> None:
    filas, columnas = lam.get("identidades") or [], lam.get("destinos") or []
    if not 2 <= len(filas) <= 3 or not 2 <= len(columnas) <= 3 or len(filas) * len(columnas) > 6:
        raise ValueError(f"{where}: usa 2 o 3 'identidades' y 2 o 3 'destinos', con 6 celdas como máximo")
    if len(set(filas)) != len(filas) or len(set(columnas)) != len(columnas):
        raise ValueError(f"{where}: los nombres de 'identidades' y de 'destinos' no se repiten")
    celdas = lam.get("celdas") or []
    keys = [(c.get("identidad"), c.get("destino")) for c in celdas]
    if sorted(keys) != sorted((f, c) for f in filas for c in columnas):
        raise ValueError(f"{where}: 'celdas' lleva una entrada por cada identidad y destino, sin repetir")
    for k, c in enumerate(celdas, 1):
        if c.get("valor") not in MATRIX_VALUES:
            raise ValueError(f"{where}: el 'valor' de la celda {k} es 'si' o 'no'")
        if not str(c.get("motivo", "")).strip():
            raise ValueError(f"{where}: la celda {k} necesita 'motivo'")


def r_permission_matrix(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Who can call what: the grid starts empty and each click fills one cell with yes or no and its numbered reason."""
    who = lam.get("titular", "")
    filas, columnas, celdas = lam["identidades"], lam["destinos"], lam["celdas"]
    cols = min(3, len(celdas))
    note_w = (d.CONTENT_W - MATRIX_NOTE_GAP * (cols - 1)) / cols
    note_rows = [celdas[i:i + cols] for i in range(0, len(celdas), cols)]
    note_h = [max(sum(_step_h(str(i * cols + j + 1), c["motivo"], note_w)) for j, c in enumerate(r)) for i, r in enumerate(note_rows)]
    for c in celdas:
        if len(d.wrap_lines(c["motivo"], 13, note_w - 0.6)) > 2:
            raise ValueError(f"El motivo '{c['motivo'][:30]}' de la lámina '{who}' ocupa más de 2 líneas: acórtalo")
    notes_h = sum(note_h) + 0.12 * (len(note_h) - 1)
    head_h = 0.5
    cell_h = min(0.8, (BOTTOM - d.Y_BODY - notes_h - 0.35 - head_h) / len(filas))
    if cell_h < 0.5:
        raise ValueError(f"La matriz de la lámina '{who}' no cabe: acorta los motivos o quita una fila")
    cw = (d.CONTENT_W - MATRIX_HEAD_W) / len(columnas)
    base = []
    for j, col in enumerate(columnas):
        x = d.X0 + MATRIX_HEAD_W + j * cw
        base.append(d.text(slide, x + 0.1, d.Y_BODY, cw - 0.2, head_h, col, 14, d.C["text_primary"], "semibold", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, label=f"Matrix column {j + 1}"))
    cells: dict[tuple[str, str], tuple[float, float]] = {}
    for i, fila in enumerate(filas):
        y = d.Y_BODY + head_h + i * cell_h
        base.append(d.text(slide, d.X0, y, MATRIX_HEAD_W - 0.2, cell_h, fila, 14, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Matrix row {i + 1}"))
        for j, col in enumerate(columnas):
            x = d.X0 + MATRIX_HEAD_W + j * cw
            cells[(fila, col)] = (x + 0.08, y + 0.06)
            base.append(d.rect(slide, x + 0.08, y + 0.06, cw - 0.16, cell_h - 0.12, line=d.C["border"], radius=0.1, dash=True, label="Matrix slot"))
    _after(deck, slide, base, "fade")
    note_y = d.Y_BODY + head_h + len(filas) * cell_h + 0.35
    for k, c in enumerate(celdas, 1):
        acc, icon, word, ink = MATRIX_VALUES[c["valor"]]
        x, y = cells[(c["identidad"], c["destino"])]
        w, h = cw - 0.16, cell_h - 0.12
        ww = d.text_width_in(word, 15, d.FONT["semibold"]) + 0.1
        gx = x + (w - 0.36 - 0.1 - ww) / 2
        fill = [d.rect(slide, x, y, w, h, fill=d.tint(d.C[acc], 0.8), line=d.C[acc], line_pt=1.25, radius=0.1, label=f"Matrix step {k}"),
                d.name(d.number_chip(slide, x + 0.1, y + 0.08, 0.26, str(k), acc, 10), f"Matrix chip {k}")]
        fill += deck.symbol(slide, icon, gx, y + (h - 0.36) / 2, 0.36, acc)
        fill.append(d.text(slide, gx + 0.46, y, ww, h, word, 15, d.C[ink], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Matrix value {k}"))
        r, col = divmod(k - 1, cols)
        ny = note_y + sum(note_h[:r]) + 0.12 * r
        note = _panel_step(slide, d.X0 + col * (note_w + MATRIX_NOTE_GAP), ny, note_w, str(k), acc, f"{c['identidad']} y {c['destino']}", c["motivo"], f"Matrix note {k}")
        _click(deck, slide, fill, "zoom")
        _after(deck, slide, note, "fade")
    if note_y + notes_h > BOTTOM + 0.01:
        raise ValueError(f"La matriz de la lámina '{who}' y sus motivos no caben: acorta los motivos")


def _validate_order_steps(lam: dict[str, Any], where: str) -> None:
    pasos = lam.get("pasos") or []
    if not 3 <= len(pasos) <= 5:
        raise ValueError(f"{where}: usa entre 3 y 5 'pasos', escritos en el orden correcto")
    if not all(str(p.get("titulo", "")).strip() for p in pasos):
        raise ValueError(f"{where}: cada paso necesita 'titulo'")
    orden = lam.get("desorden") or []
    if sorted(orden) != list(range(1, len(pasos) + 1)):
        raise ValueError(f"{where}: 'desorden' es una permutación de 1 a {len(pasos)}: el número de paso que va en cada posición")
    if orden == sorted(orden):
        raise ValueError(f"{where}: 'desorden' no puede dejar los pasos en su orden correcto")


ORDER_PAD = 0.18  # space above the icon row and under the last line of an order card
ORDER_HEAD = 0.56  # icon row (0.44) plus the gap to the title
ORDER_BANNER = 0.8  # challenge or solution banner and the space under it


def r_order_steps(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Order challenge split into two slides: shuffled '?' challenge first, then ordered 1..N solution."""
    who = lam.get("titular", "")
    pasos, orden = lam["pasos"], lam["desorden"]
    count = len(pasos)
    part = (lam.get("_order") or {}).get("part", "challenge")
    gap = 0.3
    cw = (d.CONTENT_W - gap * (count - 1)) / count
    tw = cw - 0.5
    consigna = str(lam.get("consigna", "")).strip()
    need = 0.0
    for p in pasos:
        th = len(d.wrap_lines(p["titulo"], 15, tw, d.FONT["semibold"])) * d.line_height_in(15)
        bh = len(d.wrap_lines(p.get("detalle", ""), 13, tw)) * d.line_height_in(13) if p.get("detalle") else 0.0
        need = max(need, ORDER_PAD + ORDER_HEAD + th + (0.1 + bh if bh else 0.0) + ORDER_PAD)
    if d.Y_BODY + ORDER_BANNER + need > BOTTOM:
        raise ValueError(f"Los pasos de la lámina '{who}' no caben: acorta sus textos o quita un paso")
    ch = need
    y_group = d.Y_BODY + max(0.0, (CARD_BOTTOM - d.Y_BODY - ORDER_BANNER - ch) / 2)
    y0 = y_group + ORDER_BANNER
    if part == "solution":
        right = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
        d.link_button(slide, right, "◂ Ver reto", deck.slides[n - 2][1], False)
        head_txt = f"Orden correcto de los {count} pasos, de izquierda a derecha"
        _after(deck, slide, band(slide, y_group, 0.55, head_txt, 14, "green", "check_circle"), "fade")
    else:
        head_txt = f"Reto (pasos desordenados): {consigna}" if consigna else "Reto: los pasos están desordenados. Decide el orden antes de ver la solución."
        _after(deck, slide, band(slide, y_group, 0.55, head_txt, 14, "yellow", "format_list_numbered"), "fade")
    base, chips = [], {}
    seq = list(range(1, count + 1)) if part == "solution" else orden
    for pos, step_no in enumerate(seq):
        p = pasos[step_no - 1]
        x = d.X0 + pos * (cw + gap)
        base.append(d.rect(slide, x, y0, cw, ch, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Order card {pos + 1}"))
        slot = d.rect(slide, x + cw - 0.6, y0 + ORDER_PAD, 0.4, 0.4, line=d.C["border"], radius=0.2, dash=True, label="Order slot")
        if part == "challenge":
            d.shape_text(slot, "?", 13, d.C["text_secondary"], "semibold", inset=0.0)
        base.append(slot)
        if p.get("icono"):
            base += deck.symbol(slide, p["icono"], x + 0.25, y0 + ORDER_PAD, 0.44, CHAPTER_COLORS[(step_no - 1) % 4])
        ty = y0 + ORDER_PAD + ORDER_HEAD
        th = len(d.wrap_lines(p["titulo"], 15, tw, d.FONT["semibold"])) * d.line_height_in(15)
        base.append(d.text(slide, x + 0.25, ty, tw, th, p["titulo"], 15, d.C["text_primary"], "semibold", label=f"Order title {pos + 1}"))
        if p.get("detalle"):
            bh = len(d.wrap_lines(p["detalle"], 13, tw)) * d.line_height_in(13)
            base.append(d.text(slide, x + 0.25, ty + th + 0.1, tw, bh, p["detalle"], 13, d.C["text_secondary"], "regular", markup=True))
        if part == "solution":
            col = CHAPTER_COLORS[(step_no - 1) % 4]
            chips[step_no] = [d.name(d.number_chip(slide, x + cw - 0.6, y0 + ORDER_PAD, 0.4, str(step_no), col, 13), f"Order step {step_no}"),
                              d.rect(slide, x, y0, cw, ch, line=d.C[col], line_pt=2.0, radius=0.14, label=f"Order ring {step_no}")]
    _after(deck, slide, base, "fade")
    if part == "solution":
        for k in range(1, count + 1):
            _click(deck, slide, chips[k], "zoom")


MYTH_VALUES = {"mito": ("red", "Mito", "text_red"), "realidad": ("green", "Realidad", "text_green")}
MYTH_SPLIT = 0.56


def _validate_myth_reality(lam: dict[str, Any], where: str) -> None:
    frases = lam.get("frases") or []
    if not 3 <= len(frases) <= 4:
        raise ValueError(f"{where}: usa entre 3 y 4 'frases'")
    for k, f in enumerate(frases, 1):
        if f.get("veredicto") not in MYTH_VALUES:
            raise ValueError(f"{where}: el 'veredicto' de la frase {k} es 'mito' o 'realidad'")
        if not str(f.get("frase", "")).strip() or not str(f.get("motivo", "")).strip():
            raise ValueError(f"{where}: la frase {k} necesita 'frase' y 'motivo'")
    if len({f["veredicto"] for f in frases}) < 2:
        raise ValueError(f"{where}: mezcla mitos y realidades, si todas valen lo mismo la mecánica no enseña")


def r_myth_reality(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Statements a beginner may believe: each click flips one to Mito or Realidad with its reason."""
    who = lam.get("titular", "")
    frases = lam["frases"]
    lw = MYTH_SPLIT * d.CONTENT_W
    rx = d.X0 + lw + 0.3
    rw = d.X1 - rx - 0.25
    heights = []
    for f in frases:
        fh = len(d.wrap_lines(f["frase"], 15, lw - 0.9, d.FONT["medium"])) * d.line_height_in(15)
        mh = d.PILL_H + 0.08 + len(d.wrap_lines(f["motivo"], 13, rw)) * d.line_height_in(13)
        heights.append(max(fh, mh) + 0.36)
    gap = 0.14
    if sum(heights) + gap * (len(frases) - 1) > BOTTOM - d.Y_BODY:
        raise ValueError(f"Las frases de la lámina '{who}' no caben: acórtalas o quita una")
    y = d.Y_BODY
    base = []
    for k, (f, h) in enumerate(zip(frases, heights), 1):
        acc, word, ink = MYTH_VALUES[f["veredicto"]]
        base.append(d.rect(slide, d.X0, y, d.CONTENT_W, h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label=f"Myth card {k}"))
        if f.get("icono"):
            base += deck.symbol(slide, f["icono"], d.X0 + 0.2, y + 0.18, 0.38, acc)
        else:
            base.append(d.number_chip(slide, d.X0 + 0.2, y + 0.18, 0.38, str(k), "blue", 12))
        base.append(d.text(slide, d.X0 + 0.75, y + 0.18, lw - 0.9, h - 0.3, f["frase"], 15, d.C["text_primary"], "medium", markup=True, label=f"Myth statement {k}"))
        pill = d.pill(slide, rx, y + 0.16, word, d.C["bg_content"], d.C[ink], d.C[acc], 1.5, size=12, label_name=f"Myth step {k}")
        why = d.text(slide, rx, y + 0.16 + d.PILL_H + 0.08, rw, h - 0.3 - d.PILL_H, f["motivo"], 13, d.C["text_secondary"], "regular", markup=True, label=f"Myth reason {k}")
        _click(deck, slide, [pill], "zoom")
        _after(deck, slide, [why], "fade")
        y += h + gap
    deck.anims.setdefault(id(slide), []).insert(0, {"shapes": base, "effect": "fade", "trigger": "after"})


LAYER_STATES = {
    "cache": ("green", "En caché", "text_green"),
    "nueva": ("yellow", "Se reconstruye", "text_primary"),
    "descartada": ("red", "Descartada", "text_red"),
}


def _validate_image_layers(lam: dict[str, Any], where: str) -> None:
    layers = lam.get("capas_imagen") or []
    if not 3 <= len(layers) <= 6:
        raise ValueError(f"{where}: usa entre 3 y 6 'capas_imagen'")
    for k, layer in enumerate(layers, 1):
        for key in ("instruccion", "detalle", "tamano"):
            if not str(layer.get(key, "")).strip():
                raise ValueError(f"{where}: la capa {k} necesita '{key}'")
        if layer.get("estado") not in LAYER_STATES:
            raise ValueError(f"{where}: el 'estado' de la capa {k} es 'cache', 'nueva' o 'descartada'")


def r_image_layers(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Dockerfile layers revealed one click at a time with cache status, size and final takeaway."""
    who = lam.get("titular", "")
    layers = lam["capas_imagen"]
    resumen = str(lam.get("resumen", "")).strip()
    band_h = 0.0
    if resumen:
        rlines = d.wrap_lines(resumen, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.54, len(rlines) * d.line_height_in(13.5) + 0.24)
    avail_h = BOTTOM - d.Y_BODY - (band_h + 0.16 if resumen else 0.0)
    gap = 0.09 if len(layers) >= 5 else 0.12
    ch = min(0.86, (avail_h - gap * (len(layers) - 1)) / len(layers))
    if ch < 0.54:
        raise ValueError(f"Las capas de la lámina '{who}' no caben: quita una capa o acorta el resumen")
    mono = d.FONT["mono"]
    exact = lambda t, sz: d.text_width_in(t, sz, mono) / d.MEASURE_SAFETY  # noqa: E731
    mw = d.CONTENT_W - 0.75 - 2.95
    pill_w = max(d.pill_width(label, 10.5) for _, label, _ in LAYER_STATES.values()) + 0.08
    size_w = 0.95
    slots = []
    for k in range(len(layers)):
        y = d.Y_BODY + k * (ch + gap)
        slots.append(d.rect(slide, d.X0, y, d.CONTENT_W, ch, line=d.C["border"], radius=0.12, dash=True, label="Layer slot"))
    _after(deck, slide, slots, "fade")

    det_size = 11.5 if ch < 0.64 else 12.0
    for k, layer in enumerate(layers, 1):
        y = d.Y_BODY + (k - 1) * (ch + gap)
        acc, state_label, ink = LAYER_STATES[layer["estado"]]
        isz = next((s for s in ((12.0, 11.5, 11.0, 10.5) if ch < 0.64 else (12.5, 12.0, 11.5, 11.0, 10.5)) if exact(layer["instruccion"], s) <= mw), None)
        if isz is None:
            raise ValueError(f"La instrucción '{layer['instruccion'][:30]}' de la lámina '{who}' no cabe en una línea")
        if len(d.wrap_lines(layer["detalle"], det_size, mw)) > 1:
            raise ValueError(f"El detalle '{layer['detalle'][:30]}' de la lámina '{who}' ocupa más de 1 línea: acórtalo")
        ih = d.line_height_in(isz)
        dh = d.line_height_in(det_size)
        ty = y + (ch - ih - dh - 0.02) / 2
        pill_fill = d.tint(d.C[acc], 0.78) if acc == "yellow" else d.C["bg_content"]
        card = d.rect(slide, d.X0, y, d.CONTENT_W, ch, fill=d.C["bg_content"], line=d.C[acc], line_pt=1.25, radius=0.12, label=f"Layer step {k}")
        bar = d.rect(slide, d.X0 + 0.08, y + 0.10, 0.05, max(0.18, ch - 0.20), fill=d.C[acc], radius=0.025, label=f"Layer bar {k}")
        chip = d.number_chip(slide, d.X0 + 0.22, y + (ch - 0.34) / 2, 0.34, str(k), acc, 11)
        cmd = d.text(slide, d.X0 + 0.72, ty, mw, ih, layer["instruccion"], isz, d.C["text_primary"], "mono", wrap=False, label=f"Terminal code layer {k}")
        det = d.text(slide, d.X0 + 0.72, ty + ih + 0.02, mw, dh, layer["detalle"], det_size, d.C["text_secondary"], "regular", wrap=False, markup=True, label=f"Layer detail {k}")
        sz_box = d.text(slide, d.X1 - 0.24 - pill_w - 0.18 - size_w, y + (ch - 0.28) / 2, size_w, 0.28, layer["tamano"], 12, d.C["text_primary"], "mono", align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Layer size {k}")
        st_pill = d.pill(slide, d.X1 - 0.2 - pill_w, y + (ch - d.PILL_H) / 2, state_label, pill_fill, d.C[ink], d.C[acc], 1.25, size=10.5, w=pill_w, label_name=f"Layer pill {k}")
        _click(deck, slide, [card, bar, chip, cmd, det, sz_box, st_pill], "fade")

    if resumen:
        by = d.Y_BODY + len(layers) * (ch + gap) - gap + 0.16
        _after(deck, slide, band(slide, by, band_h, resumen, 13.5, "blue", "layers"), "wipe_right")


PIPELINE_STATES = ("ok", "bloqueo")


def _validate_pipeline_cicd(lam: dict[str, Any], where: str) -> None:
    stages = lam.get("etapas") or []
    if not 3 <= len(stages) <= 5:
        raise ValueError(f"{where}: usa entre 3 y 5 'etapas'")
    for k, st in enumerate(stages, 1):
        if not str(st.get("titulo", "")).strip() or not str(st.get("salida", "")).strip():
            raise ValueError(f"{where}: la etapa {k} necesita 'titulo' y 'salida'")
        if st.get("estado", "ok") not in PIPELINE_STATES:
            raise ValueError(f"{where}: el 'estado' de la etapa {k} es 'ok' o 'bloqueo'")


def r_pipeline_cicd(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Horizontal CI/CD stages revealed one click at a time with arrows and optional gate state."""
    who = lam.get("titular", "")
    stages = lam["etapas"]
    nota = str(lam.get("nota_pipeline", "")).strip()
    band_h = 0.0
    if nota:
        nlines = d.wrap_lines(nota, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.54, len(nlines) * d.line_height_in(13.5) + 0.24)
    avail_h = BOTTOM - d.Y_BODY - (band_h + 0.25 if nota else 0.0)
    gap = 0.36
    cw = (d.CONTENT_W - gap * (len(stages) - 1)) / len(stages)
    tw = cw - 0.4
    need = 0.0
    for st in stages:
        th = len(d.wrap_lines(st["titulo"], 14, tw, d.FONT["semibold"])) * d.line_height_in(14)
        sh = 0.36 if st.get("servicio") else 0.0
        eh = len(d.wrap_lines(f"Entra: {st['entrada']}", 11.5, tw)) * d.line_height_in(11.5) + 0.08 if st.get("entrada") else 0.0
        oh = len(d.wrap_lines(f"Sale: {st['salida']}", 12, tw)) * d.line_height_in(12)
        bh = 0.42 if st.get("estado") == "bloqueo" else 0.0
        need = max(need, 0.78 + th + 0.1 + sh + eh + oh + bh + 0.24)
    if need > avail_h:
        raise ValueError(f"Las etapas de la lámina '{who}' no caben: acorta los textos o reduce el número de etapas")
    ch = min(avail_h, max(need, 2.55))

    for k, st in enumerate(stages, 1):
        x = d.X0 + (k - 1) * (cw + gap)
        y = d.Y_BODY
        blocked = st.get("estado") == "bloqueo"
        col = "red" if blocked else CHAPTER_COLORS[(k - 1) % 4]
        shapes: list[Any] = [
            d.rect(slide, x, y, cw, ch, fill=d.C["bg_content"], line=d.C[col], line_pt=1.75 if blocked else 1.25, radius=0.14, label=f"Pipeline step {k}"),
            d.name(d.number_chip(slide, x + cw - 0.54, y + 0.18, 0.34, str(k), col, 12), f"Pipeline chip {k}"),
        ]
        if st.get("icono"):
            shapes += deck.symbol(slide, st["icono"], x + 0.2, y + 0.18, 0.38, col)
        cy = y + 0.72
        th = len(d.wrap_lines(st["titulo"], 14, tw, d.FONT["semibold"])) * d.line_height_in(14)
        shapes.append(d.text(slide, x + 0.2, cy, tw, th, st["titulo"], 14, d.C["text_primary"], "semibold", label=f"Pipeline title {k}"))
        cy += th + 0.1
        if st.get("servicio"):
            pw = min(tw, d.pill_width(st["servicio"], 10.0))
            shapes.append(d.pill(slide, x + 0.2, cy, st["servicio"], d.C["bg_content"], d.C["text_blue"], d.C["border"], 1.0, size=10.0, h=0.28, w=pw, label_name=f"Pipeline svc {k}"))
            cy += 0.36
        if st.get("entrada"):
            eh = len(d.wrap_lines(f"Entra: {st['entrada']}", 11.5, tw)) * d.line_height_in(11.5)
            shapes.append(d.text(slide, x + 0.2, cy, tw, eh, f"Entra: {st['entrada']}", 11.5, d.C["text_secondary"], "regular", markup=True, label=f"Pipeline in {k}"))
            cy += eh + 0.08
        oh = len(d.wrap_lines(f"Sale: {st['salida']}", 12, tw)) * d.line_height_in(12)
        shapes.append(d.text(slide, x + 0.2, cy, tw, oh, f"Sale: {st['salida']}", 12, d.C["text_primary"], "medium", markup=True, label=f"Pipeline out {k}"))
        if blocked:
            gp = "Frena fallo"
            gw = min(tw, d.pill_width(gp, 10.0))
            shapes.append(d.pill(slide, x + 0.2, y + ch - 0.44, gp, d.C["bg_content"], d.C["text_red"], d.C["red"], 1.25, size=10.0, h=0.28, w=gw, label_name=f"Pipeline gate {k}"))
        if k > 1:
            ax1 = x - gap + 0.07
            ax2 = x - 0.07
            ay = y + ch / 2
            shapes.append(d.line(slide, ax1, ay, ax2, ay, d.C[col], 2.25, arrow=True, label=f"Pipeline arrow {k}"))
        _click(deck, slide, shapes, "fade")

    if nota:
        by = d.Y_BODY + ch + 0.25
        _after(deck, slide, band(slide, by, band_h, nota, 13.5, "blue", "rocket_launch"), "wipe_right")


def _validate_platform_duel(lam: dict[str, Any], where: str) -> None:
    if not str(lam.get("escenario", "")).strip():
        raise ValueError(f"{where}: falta 'escenario'")
    if not str(lam.get("regla", "")).strip():
        raise ValueError(f"{where}: falta 'regla'")
    cands = lam.get("candidatos") or []
    if not 2 <= len(cands) <= 3:
        raise ValueError(f"{where}: usa 2 o 3 'candidatos'")
    winners = [c for c in cands if c.get("gana") is True]
    if len(winners) != 1:
        raise ValueError(f"{where}: exactamente un candidato debe tener 'gana': true")
    for k, c in enumerate(cands, 1):
        if not str(c.get("nombre", "")).strip() or not str(c.get("motivo", "")).strip():
            raise ValueError(f"{where}: el candidato {k} necesita 'nombre' y 'motivo'")


def r_platform_duel(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Compare 2 or 3 platforms for an exam scenario: click 1 rules out losers, click 2 crowns winner and rule."""
    who = lam.get("titular", "")
    cands = lam["candidatos"]
    scen_lines = d.wrap_lines(lam["escenario"], 14, d.CONTENT_W - 0.9)
    scen_h = max(0.56, len(scen_lines) * d.line_height_in(14) + 0.24)
    regla_text = f"Regla de examen: {lam['regla']}"
    regla_lines = d.wrap_lines(regla_text, 13.5, d.CONTENT_W - 0.9)
    regla_h = max(0.56, len(regla_lines) * d.line_height_in(13.5) + 0.24)
    y0 = d.Y_BODY + scen_h + 0.22
    ry = BOTTOM - regla_h
    ch = ry - 0.22 - y0
    if ch < 1.85:
        raise ValueError(f"La lámina '{who}' no tiene altura suficiente para las tarjetas: acorta el escenario o la regla")

    gap = 0.28
    cw = (d.CONTENT_W - gap * (len(cands) - 1)) / len(cands)
    tw = cw - 0.45
    _after(deck, slide, band(slide, d.Y_BODY, scen_h, lam["escenario"], 14, "blue", "quiz"), "fade")

    base = []
    losers: list[Any] = []
    winner: list[Any] = []
    loser_named = False
    for idx, c in enumerate(cands):
        x = d.X0 + idx * (cw + gap)
        base.append(d.rect(slide, x, y0, cw, ch, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Duel card {idx + 1}"))
        ny = y0 + 0.22
        if c.get("icono"):
            base += deck.symbol(slide, c["icono"], x + 0.22, ny, 0.38, "blue")
        nh = len(d.wrap_lines(c["nombre"], 15, tw - (0.5 if c.get("icono") else 0), d.FONT["semibold"])) * d.line_height_in(15)
        nx = x + (0.72 if c.get("icono") else 0.22)
        nw = cw - (0.94 if c.get("icono") else 0.44)
        base.append(d.text(slide, nx, ny + 0.02, nw, nh, c["nombre"], 15, d.C["text_primary"], "semibold", label=f"Duel name {idx + 1}"))
        content_top = max(ny + 0.44, ny + nh + 0.14) + 0.14
        pw = d.pill_width("Descartada", 10.5)
        mh = len(d.wrap_lines(c["motivo"], 13, tw)) * d.line_height_in(13)
        if content_top + d.PILL_H + 0.14 + mh > y0 + ch - 0.16:
            raise ValueError(f"El motivo de '{c['nombre']}' en '{who}' no cabe en la tarjeta: acórtalo")

        is_win = bool(c.get("gana"))
        acc = "green" if is_win else "red"
        ink = "text_green" if is_win else "text_red"
        label_txt = "Elegida" if is_win else "Descartada"
        pill_name = "Duel step 2" if is_win else ("Duel step 1" if not loser_named else f"Duel loser {idx + 1}")
        if not is_win:
            loser_named = True
        ring = d.rect(slide, x, y0, cw, ch, fill=None, line=d.C[acc], line_pt=2.0 if is_win else 1.5, radius=0.14, label=f"Duel ring {idx + 1}")
        st = d.pill(slide, x + 0.22, content_top, label_txt, d.C["bg_content"], d.C[ink], d.C[acc], 1.5, size=10.5, w=pw if not is_win else d.pill_width("Elegida", 10.5), label_name=pill_name)
        why = d.text(slide, x + 0.22, content_top + d.PILL_H + 0.14, tw, mh, c["motivo"], 13, d.C["text_primary"] if is_win else d.C["text_secondary"], "regular", markup=True, label=f"Duel reason {idx + 1}")
        target = winner if is_win else losers
        target.extend([ring, st, why])

    _after(deck, slide, base, "fade")
    _click(deck, slide, losers, "fade")
    _click(deck, slide, winner, "zoom")
    _after(deck, slide, band(slide, ry, regla_h, regla_text, 13.5, "green", "verified"), "wipe_right")


CYCLE_BILLING = {
    "cobra": ("blue", "Cobra CPU", "text_blue"),
    "sin_cobro": ("green", "Sin cobro", "text_green"),
    "opcional": ("yellow", "Según plan", "text_primary"),
}


def _validate_container_cycle(lam: dict[str, Any], where: str) -> None:
    states = lam.get("estados") or []
    if not 3 <= len(states) <= 5:
        raise ValueError(f"{where}: usa entre 3 y 5 'estados'")
    for k, st in enumerate(states, 1):
        if not str(st.get("nombre", "")).strip() or not str(st.get("detalle", "")).strip():
            raise ValueError(f"{where}: el estado {k} necesita 'nombre' y 'detalle'")
        if st.get("cobro") not in CYCLE_BILLING:
            raise ValueError(f"{where}: el 'cobro' del estado {k} es 'cobra', 'sin_cobro' o 'opcional'")


def r_container_cycle(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Container lifecycle states revealed one click at a time with billing pill, optional signal and transitions."""
    who = lam.get("titular", "")
    states = lam["estados"]
    nota = str(lam.get("nota_ciclo", "")).strip()
    band_h = 0.0
    if nota:
        nlines = d.wrap_lines(nota, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.54, len(nlines) * d.line_height_in(13.5) + 0.24)
    avail_h = BOTTOM - d.Y_BODY - (band_h + 0.25 if nota else 0.0)
    gap = 0.36
    cw = (d.CONTENT_W - gap * (len(states) - 1)) / len(states)
    tw = cw - 0.32
    mono = d.FONT["mono"]
    exact = lambda t, sz: d.text_width_in(t, sz, mono) / d.MEASURE_SAFETY  # noqa: E731
    pill_w = min(cw - 0.56, max(d.pill_width(lbl, 10.0, pad=0.10) for _, lbl, _ in CYCLE_BILLING.values()))

    need = 0.0
    sig_sizes: list[float | None] = []
    for st in states:
        nh = len(d.wrap_lines(st["nombre"], 14, tw, d.FONT["semibold"])) * d.line_height_in(14)
        senal = str(st.get("senal", "")).strip()
        ssz = None
        if senal:
            ssz = next((s for s in (11.5, 11.0, 10.5, 10.0) if exact(senal, s) <= tw - 0.14), None)
            if ssz is None:
                raise ValueError(f"La señal '{senal[:25]}' en '{who}' no cabe en una línea")
        sig_sizes.append(ssz)
        sh = 0.38 if senal else 0.0
        dh = len(d.wrap_lines(st["detalle"], 12.5, tw)) * d.line_height_in(12.5)
        need = max(need, 0.58 + nh + 0.1 + sh + dh + 0.22)
    if need > avail_h:
        raise ValueError(f"Los estados de la lámina '{who}' no caben: acorta los textos o quita un estado")
    ch = min(avail_h, max(need, 2.55))

    slots = [
        d.rect(slide, d.X0 + k * (cw + gap), d.Y_BODY, cw, ch, line=d.C["border"], radius=0.14, dash=True, label="Cycle slot")
        for k in range(len(states))
    ]
    _after(deck, slide, slots, "fade")

    for k, (st, ssz) in enumerate(zip(states, sig_sizes), 1):
        x = d.X0 + (k - 1) * (cw + gap)
        y = d.Y_BODY
        acc, bill_label, ink = CYCLE_BILLING[st["cobro"]]
        pill_fill = d.tint(d.C[acc], 0.78) if acc == "yellow" else d.C["bg_content"]
        shapes: list[Any] = [
            d.rect(slide, x, y, cw, ch, fill=d.C["bg_content"], line=d.C[acc], line_pt=1.5, radius=0.14, label=f"Cycle step {k}"),
            d.name(d.number_chip(slide, x + 0.16, y + 0.16, 0.32, str(k), acc, 11), f"Cycle chip {k}"),
            d.pill(slide, x + cw - 0.14 - pill_w, y + 0.18, bill_label, pill_fill, d.C[ink], d.C[acc], 1.25, size=10.0, h=0.28, w=pill_w, label_name=f"Cycle pill {k}"),
        ]
        cy = y + 0.58
        nh = len(d.wrap_lines(st["nombre"], 14, tw, d.FONT["semibold"])) * d.line_height_in(14)
        shapes.append(d.text(slide, x + 0.16, cy, tw, nh, st["nombre"], 14, d.C["text_primary"], "semibold", label=f"Cycle name {k}"))
        cy += nh + 0.1
        senal = str(st.get("senal", "")).strip()
        if senal and ssz is not None:
            shapes.append(d.rect(slide, x + 0.16, cy, tw, 0.30, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.08, label=f"Cycle sigbox {k}"))
            shapes.append(d.text(slide, x + 0.22, cy, tw - 0.12, 0.30, senal, ssz, d.C["text_primary"], "mono", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Terminal code cycle {k}"))
            cy += 0.38
        dh = len(d.wrap_lines(st["detalle"], 12.5, tw)) * d.line_height_in(12.5)
        shapes.append(d.text(slide, x + 0.16, cy, tw, dh, st["detalle"], 12.5, d.C["text_secondary"], "regular", markup=True, label=f"Cycle detail {k}"))
        if k > 1:
            shapes.append(d.line(slide, x - gap + 0.07, y + ch / 2, x - 0.07, y + ch / 2, d.C[acc], 2.25, arrow=True, label=f"Cycle arrow {k}"))
        _click(deck, slide, shapes, "fade")

    if nota:
        _after(deck, slide, band(slide, d.Y_BODY + ch + 0.25, band_h, nota, 13.5, "blue", "autorenew"), "wipe_right")


CASCADE_EFFECTS = {
    "permite": ("green", "Permite", "text_green"),
    "hereda": ("blue", "Heredado", "text_blue"),
    "bloquea": ("red", "Deniega", "text_red"),
}


def _validate_iam_cascade(lam: dict[str, Any], where: str) -> None:
    levels = lam.get("niveles") or []
    if not 3 <= len(levels) <= 4:
        raise ValueError(f"{where}: usa 3 o 4 'niveles'")
    for k, lv in enumerate(levels, 1):
        for key in ("nivel", "recurso", "politica"):
            if not str(lv.get(key, "")).strip():
                raise ValueError(f"{where}: el nivel {k} necesita '{key}'")
        if lv.get("efecto") not in CASCADE_EFFECTS:
            raise ValueError(f"{where}: el 'efecto' del nivel {k} es 'permite', 'hereda' o 'bloquea'")


def r_iam_cascade(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Resource hierarchy IAM policy inheritance revealed top to bottom one level per click."""
    who = lam.get("titular", "")
    levels = lam["niveles"]
    nota = str(lam.get("nota_iam", "")).strip()
    band_h = 0.0
    if nota:
        nlines = d.wrap_lines(nota, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.54, len(nlines) * d.line_height_in(13.5) + 0.24)
    avail_h = BOTTOM - d.Y_BODY - (band_h + 0.20 if nota else 0.0)
    gap = 0.16
    ch = min(0.95, (avail_h - gap * (len(levels) - 1)) / len(levels))
    if ch < 0.68:
        raise ValueError(f"Los niveles de la lámina '{who}' no caben: quita un nivel o acorta la nota")

    indent = 0.55
    pill_w = max(d.pill_width(lbl, 10.5) for _, lbl, _ in CASCADE_EFFECTS.values()) + 0.08
    slots = []
    for k in range(len(levels)):
        x = d.X0 + k * indent
        y = d.Y_BODY + k * (ch + gap)
        slots.append(d.rect(slide, x, y, d.X1 - x, ch, line=d.C["border"], radius=0.12, dash=True, label="Cascade slot"))
    _after(deck, slide, slots, "fade")

    for k, lv in enumerate(levels, 1):
        x = d.X0 + (k - 1) * indent
        w = d.X1 - x
        y = d.Y_BODY + (k - 1) * (ch + gap)
        acc, eff_label, ink = CASCADE_EFFECTS[lv["efecto"]]
        shapes: list[Any] = [
            d.rect(slide, x, y, w, ch, fill=d.C["bg_content"], line=d.C[acc], line_pt=1.5, radius=0.12, label=f"Cascade step {k}"),
            d.rect(slide, x + 0.08, y + 0.10, 0.05, max(0.18, ch - 0.20), fill=d.C[acc], radius=0.025, label=f"Cascade bar {k}"),
            d.name(d.number_chip(slide, x + 0.20, y + (ch - 0.34) / 2, 0.34, str(k), acc, 11), f"Cascade chip {k}"),
            d.pill(slide, x + w - 0.20 - pill_w, y + (ch - d.PILL_H) / 2, eff_label, d.C["bg_content"], d.C[ink], d.C[acc], 1.25, size=10.5, w=pill_w, label_name=f"Cascade pill {k}"),
        ]
        tx = x + (1.08 if lv.get("icono") else 0.66)
        if lv.get("icono"):
            shapes += deck.symbol(slide, lv["icono"], x + 0.64, y + (ch - 0.34) / 2, 0.34, acc)
        mw = x + w - 0.34 - pill_w - tx
        head = f"{lv['nivel']}: {lv['recurso']}"
        hsz = next((s for s in (13.5, 13.0, 12.5, 12.0) if d.text_width_in(head, s, d.FONT["semibold"]) <= mw), None)
        if hsz is None:
            raise ValueError(f"El título '{head[:30]}' del nivel {k} en '{who}' no cabe en una línea")
        hh = d.line_height_in(hsz)
        psz = next((s for s in (12.5, 12.0) if len(d.wrap_lines(lv["politica"], s, mw)) * d.line_height_in(s) + hh + 0.03 <= ch - 0.12), None)
        if psz is None:
            raise ValueError(f"La política '{lv['politica'][:30]}' del nivel {k} en '{who}' no cabe en la tarjeta: acórtala")
        ph = len(d.wrap_lines(lv["politica"], psz, mw)) * d.line_height_in(psz)
        ty = y + (ch - hh - ph - 0.03) / 2
        shapes.append(d.text(slide, tx, ty, mw, hh, head, hsz, d.C["text_primary"], "semibold", wrap=False, label=f"Cascade head {k}"))
        shapes.append(d.text(slide, tx, ty + hh + 0.03, mw, ph, lv["politica"], psz, d.C["text_secondary"], "regular", markup=True, label=f"Cascade policy {k}"))
        if k > 1:
            px = d.X0 + (k - 2) * indent
            cy = y + ch / 2
            shapes.append(d.line(slide, px + 0.28, y - gap + 0.02, px + 0.28, cy, d.C[acc], 1.75, label=f"Cascade link {k}a"))
            shapes.append(d.line(slide, px + 0.28, cy, x - 0.06, cy, d.C[acc], 1.75, arrow=True, label=f"Cascade link {k}b"))
        _click(deck, slide, shapes, "fade")

    if nota:
        by = d.Y_BODY + len(levels) * (ch + gap) - gap + 0.20
        _after(deck, slide, band(slide, by, band_h, nota, 13.5, "blue", "account_tree"), "wipe_right")


TRAFFIC_REV_STATES = {
    "activa": "blue",
    "nueva": "green",
    "respaldo": "yellow",
}


def _validate_traffic_splitter(lam: dict[str, Any], where: str) -> None:
    if not str(lam.get("escenario", "")).strip():
        raise ValueError(f"{where}: falta 'escenario'")
    steps = lam.get("pasos_trafico") or []
    if not 2 <= len(steps) <= 4:
        raise ValueError(f"{where}: usa entre 2 y 4 'pasos_trafico'")
    for k, st in enumerate(steps, 1):
        if not str(st.get("etiqueta", "")).strip() or not str(st.get("nota", "")).strip():
            raise ValueError(f"{where}: el paso {k} necesita 'etiqueta' y 'nota'")
        revs = st.get("revisiones") or []
        if not 1 <= len(revs) <= 3:
            raise ValueError(f"{where}: el paso {k} usa entre 1 y 3 'revisiones'")
        total = 0
        for r_idx, rev in enumerate(revs, 1):
            if not str(rev.get("nombre", "")).strip():
                raise ValueError(f"{where}: la revisión {r_idx} del paso {k} necesita 'nombre'")
            pct = rev.get("porcentaje")
            if not isinstance(pct, int) or isinstance(pct, bool) or not 0 <= pct <= 100:
                raise ValueError(f"{where}: el porcentaje de '{rev['nombre']}' en paso {k} debe ser entero de 0 a 100")
            if rev.get("estado") not in TRAFFIC_REV_STATES:
                raise ValueError(f"{where}: el estado de '{rev['nombre']}' en paso {k} es 'activa', 'nueva' o 'respaldo'")
            total += pct
        if total != 100:
            raise ValueError(f"{where}: los porcentajes del paso {k} suman {total} (deben sumar 100)")


def r_traffic_splitter(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Immutable Cloud Run revisions and traffic splitting stages revealed one click at a time."""
    who = lam.get("titular", "")
    steps = lam["pasos_trafico"]
    scen_lines = d.wrap_lines(lam["escenario"], 13.0, d.CONTENT_W - 0.9)
    scen_h = max(0.46, len(scen_lines) * d.line_height_in(13.0) + 0.18)
    regla = str(lam.get("regla", "")).strip()
    regla_h = 0.0
    if regla:
        rlines = d.wrap_lines(regla, 13.0, d.CONTENT_W - 0.9)
        regla_h = max(0.46, len(rlines) * d.line_height_in(13.0) + 0.18)

    y0 = d.Y_BODY + scen_h + 0.12
    ry = BOTTOM - regla_h - 0.12 if regla else BOTTOM
    gap = 0.10 if len(steps) >= 4 else 0.12
    rh = min(1.08, (ry - y0 - gap * (len(steps) - 1)) / len(steps))
    if rh < 0.64:
        raise ValueError(f"Los pasos de tráfico de '{who}' no caben: acorta escenario/regla o quita un paso")

    _after(deck, slide, band(slide, d.Y_BODY, scen_h, lam["escenario"], 13.0, "blue", "alt_route"), "fade")
    slots = [
        d.rect(slide, d.X0, y0 + k * (rh + gap), d.CONTENT_W, rh, line=d.C["border"], radius=0.12, dash=True, label="Traffic slot")
        for k in range(len(steps))
    ]
    _after(deck, slide, slots, "fade")

    lx = d.X0 + 0.66
    lw = 2.60
    bx = d.X0 + 3.42
    bw = d.X1 - 0.20 - bx
    bh = 0.28 if rh < 0.78 else 0.32
    top_pad = 0.09 if rh < 0.78 else 0.12
    for k, st in enumerate(steps, 1):
        y = y0 + (k - 1) * (rh + gap)
        revs = st["revisiones"]
        zero_revs = [r for r in revs if r["porcentaje"] == 0]
        active_revs = [r for r in revs if r["porcentaje"] > 0]
        main_col = TRAFFIC_REV_STATES[active_revs[-1]["estado"]] if active_revs else "blue"

        eh = len(d.wrap_lines(st["etiqueta"], 13.5, lw, d.FONT["semibold"])) * d.line_height_in(13.5)
        if eh > rh - 0.14:
            raise ValueError(f"La etiqueta '{st['etiqueta'][:25]}' en '{who}' no cabe: acórtala")
        nh = len(d.wrap_lines(st["nota"], 12.0, bw)) * d.line_height_in(12.0)
        if top_pad + bh + 0.06 + nh > rh - 0.06:
            raise ValueError(f"La nota '{st['nota'][:25]}' del paso {k} en '{who}' no cabe: acórtala")

        shapes: list[Any] = [
            d.rect(slide, d.X0, y, d.CONTENT_W, rh, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label=f"Traffic step {k}"),
            d.name(d.number_chip(slide, d.X0 + 0.18, y + (rh - 0.34) / 2, 0.34, str(k), main_col, 11), f"Traffic chip {k}"),
            d.text(slide, lx, y + (rh - eh) / 2, lw, eh, st["etiqueta"], 13.5, d.C["text_primary"], "semibold", label=f"Traffic stage {k}"),
        ]

        zero_labels = [
            f"{zr['nombre']} 0% ({zr['tag']})" if zr.get("tag") else f"{zr['nombre']} 0%"
            for zr in zero_revs
        ]
        zero_widths = [d.pill_width(zl, 10.0, pad=0.10) for zl in zero_labels]
        zero_reserve = sum(zero_widths) + 0.08 * max(0, len(zero_widths) - 1) + (0.14 if zero_widths else 0.0)
        bar_w = bw - zero_reserve
        if bar_w < 3.2:
            raise ValueError(f"Las etiquetas de revisión en 0% del paso {k} en '{who}' dejan poco espacio para la barra: acórtalas")

        by = y + top_pad
        cx = bx
        for r_idx, rev in enumerate(active_revs):
            seg_w = (bx + bar_w - cx) if r_idx == len(active_revs) - 1 else bar_w * (rev["porcentaje"] / 100.0)
            col_name = TRAFFIC_REV_STATES[rev["estado"]]
            fill_rgb, txt_rgb = d.chip_colors(col_name, 11.5)
            seg = d.rect(slide, cx, by, seg_w, bh, fill=fill_rgb, line=d.C["bg_content"], line_pt=1.0, radius=0.06, label=f"Traffic bar {k}_{r_idx + 1}")
            shapes.append(seg)
            full_lbl = f"{rev['nombre']} ({rev['tag']}) {rev['porcentaje']}%" if rev.get("tag") else f"{rev['nombre']} {rev['porcentaje']}%"
            short_lbl = f"{rev['nombre']} {rev['porcentaje']}%"
            pct_lbl = f"{rev['porcentaje']}%"
            inner = next(
                (lbl for lbl in (full_lbl, short_lbl, pct_lbl) if d.text_width_in(lbl, 11.5, d.FONT["semibold"]) <= seg_w - 0.12),
                "",
            )
            if inner:
                shapes.append(d.text(slide, cx + 0.04, by, seg_w - 0.08, bh, inner, 11.5, txt_rgb, "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Traffic bar text {k}_{r_idx + 1}"))
            cx += seg_w

        zx = bx + bar_w + 0.14
        for z_idx, (zr, zlbl, zw) in enumerate(zip(zero_revs, zero_labels, zero_widths)):
            zcol = TRAFFIC_REV_STATES[zr["estado"]]
            zink = d.TEXT_SAFE.get(zcol, "text_primary")
            zfill = d.tint(d.C[zcol], 0.80) if zcol == "yellow" else d.C["bg_content"]
            shapes.append(d.pill(slide, zx, by + (bh - 0.28) / 2, zlbl, zfill, d.C[zink] if zcol != "yellow" else d.C["text_primary"], d.C[zcol], 1.25, size=10.0, h=0.28, w=zw, label_name=f"Traffic tag {k}_{z_idx + 1}"))
            zx += zw + 0.08

        shapes.append(d.text(slide, bx, by + bh + 0.06, bw, nh, st["nota"], 12.0, d.C["text_secondary"], "regular", markup=True, label=f"Traffic note {k}"))
        _click(deck, slide, shapes, "fade")

    if regla:
        _after(deck, slide, band(slide, BOTTOM - regla_h, regla_h, regla, 13.0, "green", "verified"), "wipe_right")


PROMPT_EFFECTS = {
    "preciso": ("blue", "Preciso", "text_blue"),
    "creativo": ("yellow", "Creativo", "text_primary"),
    "bloqueado": ("red", "Bloqueado", "text_red"),
    "estructurado": ("green", "Estructurado", "text_green"),
    "ahorro": ("green", "Ahorro", "text_green"),
}


def _validate_prompt_lab(lam: dict[str, Any], where: str) -> None:
    inp = lam.get("prompt_entrada")
    if not isinstance(inp, dict) or not str(inp.get("texto", "")).strip():
        raise ValueError(f"{where}: falta 'prompt_entrada.texto'")
    adj = inp.get("adjuntos") or []
    if len(adj) > 3:
        raise ValueError(f"{where}: 'prompt_entrada.adjuntos' admite hasta 3 elementos")
    params = lam.get("parametros") or []
    if len(params) > 4:
        raise ValueError(f"{where}: 'parametros' admite hasta 4 elementos")
    for k, pr in enumerate(params, 1):
        if not str(pr.get("clave", "")).strip() or not str(pr.get("valor", "")).strip():
            raise ValueError(f"{where}: el parámetro {k} necesita 'clave' y 'valor'")
    scenarios = lam.get("escenarios") or []
    if not 2 <= len(scenarios) <= 3:
        raise ValueError(f"{where}: usa 2 o 3 'escenarios'")
    for k, sc in enumerate(scenarios, 1):
        for key in ("etiqueta", "config", "salida"):
            if not str(sc.get(key, "")).strip():
                raise ValueError(f"{where}: el escenario {k} necesita '{key}'")
        if sc.get("efecto") not in PROMPT_EFFECTS:
            raise ValueError(f"{where}: el 'efecto' del escenario {k} es 'preciso', 'creativo', 'bloqueado', 'estructurado' o 'ahorro'")


def r_prompt_lab(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Multimodal input prompt + base parameters on the left; 2 or 3 configuration outputs revealed per click on the right."""
    who = lam.get("titular", "")
    inp = lam["prompt_entrada"]
    adjuntos = [str(a).strip() for a in (inp.get("adjuntos") or []) if str(a).strip()]
    params = lam.get("parametros") or []
    scenarios = lam["escenarios"]
    regla = str(lam.get("regla", "")).strip()

    regla_h = 0.0
    if regla:
        rlines = d.wrap_lines(regla, 13.0, d.CONTENT_W - 0.9)
        regla_h = max(0.48, len(rlines) * d.line_height_in(13.0) + 0.18)
    avail_h = BOTTOM - d.Y_BODY - (regla_h + 0.18 if regla else 0.0)
    if avail_h < 2.8:
        raise ValueError(f"La lámina '{who}' deja poca altura útil: acorta la regla inferior")

    lx, lw = d.X0, 4.18
    ltw = lw - 0.40
    in_lines = d.wrap_lines(inp["texto"], 12.5, ltw)
    in_h = len(in_lines) * d.line_height_in(12.5)
    adj_h = (0.34 * len(adjuntos)) if adjuntos else 0.0
    param_h = (len(params) * d.line_height_in(10.5) + 0.24) if params else 0.0
    left_need = 0.62 + in_h + (0.14 + adj_h if adjuntos else 0.0) + (0.16 + param_h if params else 0.0) + 0.20
    if left_need > avail_h:
        raise ValueError(f"El panel de entrada en '{who}' no cabe: acorta 'prompt_entrada.texto' o los parámetros")

    mono = d.FONT["mono"]
    rx = d.X0 + lw + 0.28
    rw = d.X1 - rx
    rtw = rw - 0.40
    gap = 0.14 if len(scenarios) == 2 else 0.10
    max_rh = (avail_h - gap * (len(scenarios) - 1)) / len(scenarios)
    need_r = 0.0
    for k, sc in enumerate(scenarios, 1):
        acc, eff_lbl, _ = PROMPT_EFFECTS[sc["efecto"]]
        pw = d.pill_width(eff_lbl, 10.0, pad=0.12)
        cfg = sc["config"]
        lbl_w = d.text_width_in(sc["etiqueta"], 13.0, d.FONT["semibold"])
        cfg_w = min(rtw - 0.16, d.text_width_in(cfg, 10.0, mono) / d.MEASURE_SAFETY + 0.20)
        inline_avail = rw - 0.56 - pw - 0.28
        inline_cfg = lbl_w + 0.14 + cfg_w <= inline_avail
        top_need = 0.48 if inline_cfg else (0.13 + max(0.30, len(d.wrap_lines(sc["etiqueta"], 13.0, rw - 0.70 - pw - 0.20, d.FONT["semibold"])) * d.line_height_in(13.0)) + 0.38)
        out_need = len(d.wrap_lines(sc["salida"], 12.0, rtw)) * d.line_height_in(12.0)
        need_r = max(need_r, top_need + out_need + 0.18)
    rh = min(max_rh, max(1.00, need_r + 0.26))
    right_total = len(scenarios) * rh + gap * (len(scenarios) - 1)
    if rh < 1.00 or need_r > max_rh:
        raise ValueError(f"Los escenarios de '{who}' no caben: quita un escenario o acorta la regla")
    left_h = max(left_need, right_total)
    panel_h = min(avail_h, left_h)
    y_cards = d.Y_BODY + max(0.0, (avail_h - panel_h) / 2 - 0.05)

    base: list[Any] = [
        d.rect(slide, lx, y_cards, lw, panel_h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.14, label="Prompt input card"),
        d.pill(slide, lx + 0.20, y_cards + 0.18, "Prompt de entrada", d.C["bg_content"], d.C["text_blue"], d.C["blue"], 1.0, size=10.5, h=0.28, label_name="Prompt input pill"),
    ]
    cy = y_cards + 0.58
    base.append(d.text(slide, lx + 0.20, cy, ltw, in_h, inp["texto"], 12.5, d.C["text_primary"], "regular", markup=True, label="Prompt input text"))
    cy += in_h + 0.14
    for a_idx, att in enumerate(adjuntos, 1):
        pw = min(ltw, d.pill_width(att, 10.0, pad=0.14))
        base.append(d.pill(slide, lx + 0.20, cy, att, d.C["bg_content"], d.C["text_primary"], d.C["border"], 1.0, size=10.0, h=0.28, w=pw, label_name=f"Prompt attach {a_idx}"))
        cy += 0.34
    if params:
        py = y_cards + panel_h - param_h - 0.18
        base.append(d.rect(slide, lx + 0.18, py, lw - 0.36, param_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Prompt params box"))
        plines = [f"{pr['clave']}: {pr['valor']}" for pr in params]
        psz = next((s for s in (10.5, 10.0, 9.5) if all(d.text_width_in(ln, s, mono) / d.MEASURE_SAFETY <= lw - 0.56 for ln in plines)), None)
        if psz is None:
            raise ValueError(f"Un parámetro en '{who}' no cabe en una línea: acórtalo")
        base.append(d.text(slide, lx + 0.28, py + 0.10, lw - 0.56, param_h - 0.18, plines, psz, d.C["text_primary"], "mono", wrap=False, label="Terminal code prompt params"))
    _after(deck, slide, base, "fade")

    ry0 = y_cards + max(0.0, (panel_h - right_total) / 2)
    slots = [
        d.rect(slide, rx, ry0 + (k - 1) * (rh + gap), rw, rh, line=d.C["border"], radius=0.14, dash=True, label="Prompt slot")
        for k in range(1, len(scenarios) + 1)
    ]
    _after(deck, slide, slots, "fade")

    for k, sc in enumerate(scenarios, 1):
        y = ry0 + (k - 1) * (rh + gap)
        acc, eff_lbl, eff_ink = PROMPT_EFFECTS[sc["efecto"]]
        eff_fill = d.tint(d.C[acc], 0.80) if acc == "yellow" else d.C["bg_content"]
        pw = d.pill_width(eff_lbl, 10.0, pad=0.12)
        cfg = sc["config"]
        lbl_w = d.text_width_in(sc["etiqueta"], 13.0, d.FONT["semibold"])
        cfg_w = min(rtw - 0.16, d.text_width_in(cfg, 10.0, mono) / d.MEASURE_SAFETY + 0.20)
        inline_avail = rw - 0.56 - pw - 0.28
        inline_cfg = lbl_w + 0.14 + cfg_w <= inline_avail

        shapes: list[Any] = [
            d.rect(slide, rx, y, rw, rh, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Prompt step {k}"),
            d.name(d.number_chip(slide, rx + 0.16, y + 0.12, 0.30, str(k), acc, 10.5), f"Prompt chip {k}"),
            d.pill(slide, rx + rw - 0.14 - pw, y + 0.13, eff_lbl, eff_fill, d.C[eff_ink], d.C[acc], 1.25, size=10.0, h=0.26, w=pw, label_name=f"Prompt effect {k}"),
        ]

        if inline_cfg:
            shapes.append(d.text(slide, rx + 0.54, y + 0.14, lbl_w + 0.06, 0.28, sc["etiqueta"], 13.0, d.C["text_primary"], "semibold", wrap=False, label=f"Prompt title {k}"))
            cx_cfg = rx + 0.54 + lbl_w + 0.14
            shapes.append(d.rect(slide, cx_cfg, y + 0.13, cfg_w, 0.26, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.06, label=f"Prompt cfgbox {k}"))
            shapes.append(d.text(slide, cx_cfg + 0.08, y + 0.13, cfg_w - 0.16, 0.26, cfg, 10.0, d.C["text_primary"], "mono", PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Terminal code prompt {k}"))
            out_y = y + 0.48
        else:
            ew = rw - 0.70 - pw - 0.20
            eh = len(d.wrap_lines(sc["etiqueta"], 13.0, ew, d.FONT["semibold"])) * d.line_height_in(13.0)
            csz = next((s for s in (10.5, 10.0, 9.5) if d.text_width_in(cfg, s, mono) / d.MEASURE_SAFETY <= rtw - 0.16), None)
            if csz is None:
                raise ValueError(f"El 'config' del escenario {k} en '{who}' no cabe en una línea")
            top_h = max(0.30, eh)
            shapes.append(d.text(slide, rx + 0.54, y + 0.13, ew, eh, sc["etiqueta"], 13.0, d.C["text_primary"], "semibold", label=f"Prompt title {k}"))
            shapes.append(d.rect(slide, rx + 0.18, y + 0.13 + top_h + 0.06, rtw, 0.26, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.06, label=f"Prompt cfgbox {k}"))
            shapes.append(d.text(slide, rx + 0.26, y + 0.13 + top_h + 0.06, rtw - 0.16, 0.26, cfg, csz, d.C["text_primary"], "mono", PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Terminal code prompt {k}"))
            out_y = y + 0.13 + top_h + 0.06 + 0.26 + 0.08

        rem_h = y + rh - 0.08 - out_y
        osz = 12.0
        if len(d.wrap_lines(sc["salida"], osz, rtw)) * d.line_height_in(osz) > rem_h:
            raise ValueError(f"La 'salida' del escenario {k} en '{who}' no cabe en la tarjeta: acórtala")
        oh = len(d.wrap_lines(sc["salida"], osz, rtw)) * d.line_height_in(osz)
        shapes.append(d.text(slide, rx + 0.18, out_y, rtw, oh, sc["salida"], osz, d.C["text_secondary"], "regular", markup=True, label=f"Prompt out {k}"))
        _click(deck, slide, shapes, "fade")

    if regla:
        _after(deck, slide, band(slide, BOTTOM - regla_h, regla_h, regla, 13.0, "green", "verified"), "wipe_right")


MODEL_COSTS = {
    "bajo": ("green", "Costo: bajo", "text_green"),
    "medio": ("yellow", "Costo: medio", "text_primary"),
    "alto": ("red", "Costo: alto", "text_red"),
}


def _validate_model_selector(lam: dict[str, Any], where: str) -> None:
    if not str(lam.get("escenario", "")).strip():
        raise ValueError(f"{where}: falta 'escenario'")
    models = lam.get("modelos") or []
    if not 3 <= len(models) <= 4:
        raise ValueError(f"{where}: usa 3 o 4 'modelos'")
    if not any(m.get("recomendado") is True for m in models):
        raise ValueError(f"{where}: al menos un modelo debe tener 'recomendado': true")
    for k, m in enumerate(models, 1):
        for key in ("nombre", "familia", "contexto", "fortaleza", "razon"):
            if not str(m.get(key, "")).strip():
                raise ValueError(f"{where}: el modelo {k} necesita '{key}'")
        if m.get("costo") not in MODEL_COSTS:
            raise ValueError(f"{where}: el 'costo' del modelo {k} es 'bajo', 'medio' o 'alto'")


def r_model_selector(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Compare 3 or 4 AI models against a workload scenario; click reveals each verdict and highlights recommended model(s)."""
    who = lam.get("titular", "")
    models = lam["modelos"]
    scen_lines = d.wrap_lines(lam["escenario"], 13.0, d.CONTENT_W - 0.9)
    scen_h = max(0.46, len(scen_lines) * d.line_height_in(13.0) + 0.18)
    regla = str(lam.get("regla", "")).strip()
    regla_h = 0.0
    if regla:
        rlines = d.wrap_lines(regla, 13.0, d.CONTENT_W - 0.9)
        regla_h = max(0.46, len(rlines) * d.line_height_in(13.0) + 0.18)

    y0 = d.Y_BODY + scen_h + 0.14
    ry = BOTTOM - regla_h - 0.14 if regla else BOTTOM
    ch = ry - y0
    if ch < 2.25:
        raise ValueError(f"Los modelos en '{who}' no tienen altura suficiente: acorta escenario o regla")

    _after(deck, slide, band(slide, d.Y_BODY, scen_h, lam["escenario"], 13.0, "blue", "tune"), "fade")

    gap = 0.22
    cw = (d.CONTENT_W - gap * (len(models) - 1)) / len(models)
    tw = cw - 0.32
    vtw = cw - 0.44
    need_vh = max(
        0.40 + len(d.wrap_lines(m["razon"], 12.0, vtw)) * d.line_height_in(12.0) + 0.10
        for m in models
    )
    verdict_h = min(1.42, max(0.88, need_vh))
    verdict_y = y0 + ch - verdict_h - 0.12

    base: list[Any] = []
    verdict_clicks: list[list[Any]] = []
    for k, m in enumerate(models, 1):
        x = d.X0 + (k - 1) * (cw + gap)
        base.append(d.rect(slide, x, y0, cw, ch, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Model card {k}"))
        cy = y0 + 0.16
        nx = x + (0.58 if m.get("icono") else 0.16)
        nw = cw - (0.74 if m.get("icono") else 0.32)
        if m.get("icono"):
            base += deck.symbol(slide, m["icono"], x + 0.16, cy, 0.34, "blue")
        nh = len(d.wrap_lines(m["nombre"], 13.5, nw, d.FONT["semibold"])) * d.line_height_in(13.5)
        base.append(d.text(slide, nx, cy, nw, nh, m["nombre"], 13.5, d.C["text_primary"], "semibold", label=f"Model name {k}"))
        cy = max(cy + 0.38, cy + nh + 0.10)

        fw = min(tw, d.pill_width(m["familia"], 9.5, pad=0.10))
        ctx_w = min(tw, d.pill_width(m["contexto"], 9.5, pad=0.10))
        if fw + 0.08 + ctx_w <= tw:
            base.append(d.pill(slide, x + 0.16, cy, m["familia"], d.C["bg_content"], d.C["text_blue"], d.C["blue"], 0.75, size=9.5, h=0.25, w=fw, label_name=f"Model fam {k}"))
            base.append(d.pill(slide, x + 0.16 + fw + 0.08, cy, m["contexto"], d.C["bg_content"], d.C["text_secondary"], d.C["border"], 0.75, size=9.5, h=0.25, w=ctx_w, label_name=f"Model ctx {k}"))
            cy += 0.33
        else:
            base.append(d.pill(slide, x + 0.16, cy, m["familia"], d.C["bg_content"], d.C["text_blue"], d.C["blue"], 0.75, size=9.5, h=0.24, w=fw, label_name=f"Model fam {k}"))
            cy += 0.28
            base.append(d.pill(slide, x + 0.16, cy, m["contexto"], d.C["bg_content"], d.C["text_secondary"], d.C["border"], 0.75, size=9.5, h=0.24, w=ctx_w, label_name=f"Model ctx {k}"))
            cy += 0.28

        c_acc, c_lbl, c_ink = MODEL_COSTS[m["costo"]]
        c_fill = d.tint(d.C[c_acc], 0.80) if c_acc == "yellow" else d.C["bg_content"]
        cpw = min(tw, d.pill_width(c_lbl, 9.5, pad=0.10))
        fh = len(d.wrap_lines(m["fortaleza"], 12.0, tw)) * d.line_height_in(12.0)
        if cy + fh + 0.34 > verdict_y - 0.08:
            raise ValueError(f"La fortaleza de '{m['nombre']}' en '{who}' no cabe sobre el veredicto: acórtala")
        base.append(d.text(slide, x + 0.16, cy, tw, fh, m["fortaleza"], 12.0, d.C["text_secondary"], "regular", markup=True, label=f"Model strength {k}"))
        base.append(d.pill(slide, x + 0.16, verdict_y - 0.34, c_lbl, c_fill, d.C[c_ink], d.C[c_acc], 1.0, size=9.5, h=0.25, w=cpw, label_name=f"Model cost {k}"))
        base.append(d.rect(slide, x + 0.12, verdict_y, cw - 0.24, verdict_h, line=d.C["border"], radius=0.10, dash=True, label="Model slot"))

        is_rec = bool(m.get("recomendado"))
        v_acc = "green" if is_rec else "red"
        v_ink = "text_green" if is_rec else "text_red"
        v_lbl = "Recomendado" if is_rec else "Descartado"
        v_fill = d.tint(d.C["green"], 0.88) if is_rec else d.C["bg_content"]
        vtw = cw - 0.44
        vpw = min(vtw, d.pill_width(v_lbl, 9.5, pad=0.10))
        rsz = 12.0
        if len(d.wrap_lines(m["razon"], rsz, vtw)) * d.line_height_in(rsz) + 0.42 > verdict_h - 0.08:
            raise ValueError(f"La razón de '{m['nombre']}' en '{who}' no cabe: acórtala")
        rh = len(d.wrap_lines(m["razon"], rsz, vtw)) * d.line_height_in(rsz)

        click_shapes: list[Any] = [
            d.rect(slide, x + 0.12, verdict_y, cw - 0.24, verdict_h, fill=v_fill, line=d.C[v_acc], line_pt=1.5, radius=0.10, label=f"Model step {k}"),
            d.pill(slide, x + 0.22, verdict_y + 0.10, v_lbl, d.C["bg_content"], d.C[v_ink], d.C[v_acc], 1.25, size=9.5, h=0.24, w=vpw, label_name=f"Model pill {k}"),
            d.text(slide, x + 0.22, verdict_y + 0.40, vtw, rh, m["razon"], rsz, d.C["text_primary"] if is_rec else d.C["text_secondary"], "regular", markup=True, label=f"Model reason {k}"),
        ]
        if is_rec:
            click_shapes.insert(0, d.rect(slide, x, y0, cw, ch, fill=None, line=d.C["green"], line_pt=2.25, radius=0.14, label=f"Model ring {k}"))
        verdict_clicks.append(click_shapes)

    _after(deck, slide, base, "fade")
    for shapes in verdict_clicks:
        _click(deck, slide, shapes, "fade")
    if regla:
        _after(deck, slide, band(slide, BOTTOM - regla_h, regla_h, regla, 13.0, "green", "verified"), "wipe_right")


AGENT_LAYERS = {
    "entrada": ("blue", "Entrada", "text_blue"),
    "razonamiento": ("yellow", "Razonamiento", "text_primary"),
    "herramienta": ("green", "Herramienta", "text_green"),
    "gobernanza": ("red", "Gobernanza", "text_red"),
    "operacion": ("blue", "Operación", "text_blue"),
}


def _validate_agent_anatomy(lam: dict[str, Any], where: str) -> None:
    pieces = lam.get("piezas") or []
    if not 4 <= len(pieces) <= 5:
        raise ValueError(f"{where}: usa 4 o 5 'piezas'")
    for k, p in enumerate(pieces, 1):
        for key in ("rol", "componente", "detalle"):
            if not str(p.get(key, "")).strip():
                raise ValueError(f"{where}: la pieza {k} necesita '{key}'")
        if p.get("capa") not in AGENT_LAYERS:
            raise ValueError(f"{where}: la 'capa' de la pieza {k} es 'entrada', 'razonamiento', 'herramienta', 'gobernanza' u 'operacion'")
        layer_lbl = AGENT_LAYERS[p["capa"]][1]
        if p["rol"].strip().lower() == layer_lbl.lower():
            raise ValueError(f"{where}: el 'rol' de la pieza {k} ('{p['rol']}') repite la etiqueta de capa '{layer_lbl}'")
    ct = lam.get("capa_transversal")
    if ct is not None:
        if not isinstance(ct, dict) or not str(ct.get("etiqueta", "")).strip() or not str(ct.get("componentes", "")).strip():
            raise ValueError(f"{where}: 'capa_transversal' necesita 'etiqueta' y 'componentes'")


def r_agent_anatomy(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Horizontal 4 or 5 step agent anatomy with clean neutral cards, top progress rail and optional cross-cutting layer."""
    who = lam.get("titular", "")
    pieces = lam["piezas"]
    nota = str(lam.get("nota_agente", "")).strip()
    ct = lam.get("capa_transversal")
    band_h = 0.0
    if nota:
        nlines = d.wrap_lines(nota, 13.5, d.CONTENT_W - 0.8)
        band_h = max(0.52, len(nlines) * d.line_height_in(13.5) + 0.22)
    ct_h = 0.0
    if ct:
        cdet = str(ct.get("detalle", "")).strip()
        clines = len(d.wrap_lines(cdet, 12.0, d.CONTENT_W - 1.2)) if cdet else 0
        ct_h = 0.44 + (clines * d.line_height_in(12.0) + 0.08 if cdet else 0.0) + 0.22
    rail_top_h = 0.46  # top progress rail (1 -> 2 -> 3 -> 4)
    cards_y = d.Y_BODY + rail_top_h
    reserved = (ct_h + 0.26 if ct else 0.0) + (band_h + 0.18 if nota else 0.0)
    avail_h = BOTTOM - cards_y - reserved
    gap = 0.36
    cw = (d.CONTENT_W - gap * (len(pieces) - 1)) / len(pieces)
    tw = cw - 0.32

    need = 0.0
    for p in pieces:
        rh = len(d.wrap_lines(p["rol"], 10.5, tw, d.FONT["semibold"])) * d.line_height_in(10.5)
        ch_t = len(d.wrap_lines(p["componente"], 13.5, tw, d.FONT["semibold"])) * d.line_height_in(13.5)
        dh = len(d.wrap_lines(p["detalle"], 12.0, tw)) * d.line_height_in(12.0)
        icon_h = 0.42 if p.get("icono") else 0.0
        need = max(need, 0.46 + icon_h + rh + 0.06 + ch_t + 0.08 + dh + 0.20)
    if need > avail_h:
        raise ValueError(f"Las piezas de la lámina '{who}' no caben: acorta los textos o reduce a 4 piezas")
    ch = min(avail_h, max(need + 0.14, 1.95))

    rail_y = d.Y_BODY + 0.16
    first_cx = d.X0 + cw / 2
    last_cx = d.X1 - cw / 2
    rail_shapes: list[Any] = [
        d.line(slide, first_cx, rail_y, last_cx, rail_y, d.C["border"], 1.75, label="Agent progress rail"),
    ]
    slots = [
        d.rect(slide, d.X0 + k * (cw + gap), cards_y, cw, ch, line=d.C["border"], radius=0.14, dash=True, label="Agent slot")
        for k in range(len(pieces))
    ]
    _after(deck, slide, rail_shapes + slots, "fade")

    for k, p in enumerate(pieces, 1):
        x = d.X0 + (k - 1) * (cw + gap)
        y = cards_y
        acc, layer_lbl, layer_ink = AGENT_LAYERS[p["capa"]]
        pill_fill = d.tint(d.C[acc], 0.80) if acc == "yellow" else d.C["bg_content"]
        pw = min(cw - 0.28, d.pill_width(layer_lbl, 9.5, pad=0.10))
        shapes: list[Any] = [
            d.name(d.number_chip(slide, x + cw / 2 - 0.16, rail_y - 0.16, 0.32, str(k), acc, 11), f"Agent chip {k}"),
            d.rect(slide, x, y, cw, ch, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Agent step {k}"),
            d.pill(slide, x + cw - 0.14 - pw, y + 0.16, layer_lbl, pill_fill, d.C[layer_ink], d.C[acc], 1.15, size=9.5, h=0.25, w=pw, label_name=f"Agent pill {k}"),
        ]
        cy = y + 0.16
        if p.get("icono"):
            shapes += deck.symbol(slide, p["icono"], x + 0.16, cy, 0.34, acc)
            cy += 0.42
        else:
            cy += 0.32
        rh = len(d.wrap_lines(p["rol"], 10.5, tw, d.FONT["semibold"])) * d.line_height_in(10.5)
        shapes.append(d.text(slide, x + 0.16, cy, tw, rh, p["rol"], 10.5, d.C["text_secondary"], "semibold", label=f"Agent role {k}"))
        cy += rh + 0.06
        comp_h = len(d.wrap_lines(p["componente"], 13.5, tw, d.FONT["semibold"])) * d.line_height_in(13.5)
        shapes.append(d.text(slide, x + 0.16, cy, tw, comp_h, p["componente"], 13.5, d.C["text_primary"], "semibold", label=f"Agent comp {k}"))
        cy += comp_h + 0.08
        dh = len(d.wrap_lines(p["detalle"], 12.0, tw)) * d.line_height_in(12.0)
        shapes.append(d.text(slide, x + 0.16, cy, tw, dh, p["detalle"], 12.0, d.C["text_secondary"], "regular", markup=True, label=f"Agent detail {k}"))
        if k > 1:
            shapes.append(d.line(slide, x - gap + 0.07, y + ch / 2, x - 0.07, y + ch / 2, d.C[acc], 2.0, arrow=True, label=f"Agent arrow {k}"))
        _click(deck, slide, shapes, "fade")

    next_y = cards_y + ch + 0.24
    if ct:
        ccol = color_name(ct.get("color"), "red")
        cink = "text_red" if ccol == "red" else "text_blue" if ccol == "blue" else "text_green" if ccol == "green" else "text_primary"
        ct_shapes: list[Any] = [
            d.rect(slide, d.X0, next_y, d.CONTENT_W, ct_h, fill=d.tint(d.C[ccol], 0.88), line=d.C[ccol], line_pt=1.25, radius=0.14, label="Agent cross layer"),
        ]
        for k in range(len(pieces)):
            ux = d.X0 + k * (cw + gap) + cw / 2
            ct_shapes.append(d.line(slide, ux, next_y - 0.02, ux, cards_y + ch + 0.04, d.C[ccol], 1.5, arrow=True, label=f"Agent cross arrow {k + 1}"))
        et_w = d.pill_width(ct["etiqueta"], 10.0, pad=0.12)
        cicon = ct.get("icono", "verified_user")
        ct_shapes += deck.symbol(slide, cicon, d.X0 + 0.18, next_y + 0.14, 0.34, ccol)
        ct_shapes.append(d.pill(slide, d.X0 + 0.62, next_y + 0.17, ct["etiqueta"], d.C["bg_content"], d.C[cink], d.C[ccol], 1.15, size=10.0, h=0.26, w=et_w, label_name="Agent cross pill"))
        cx_comp = d.X0 + 0.62 + et_w + 0.16
        ct_shapes.append(d.text(slide, cx_comp, next_y + 0.16, d.X1 - cx_comp - 0.20, 0.28, ct["componentes"], 13.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Agent cross comps"))
        cdet = str(ct.get("detalle", "")).strip()
        if cdet:
            ct_shapes.append(d.text(slide, d.X0 + 0.62, next_y + 0.50, d.CONTENT_W - 0.84, ct_h - 0.56, cdet, 12.0, d.C["text_secondary"], "regular", markup=True, label="Agent cross detail"))
        _click(deck, slide, ct_shapes, "wipe_right")
        next_y += ct_h + 0.18

    if nota:
        _after(deck, slide, band(slide, min(BOTTOM - band_h, next_y), band_h, nota, 13.5, "blue", "smart_toy"), "wipe_right")


def _key_concept(lam: dict[str, Any], where: str) -> None:
    """Validate the optional `concepto_clave` takeaway shared by the Kubernetes learning types."""
    kc = lam.get("concepto_clave")
    if kc is None:
        return
    if not isinstance(kc, str) or not kc.strip():
        raise ValueError(f"{where}: 'concepto_clave' es un texto no vacío")
    if len(kc.split()) > 24:
        raise ValueError(f"{where}: 'concepto_clave' tiene {len(kc.split())} palabras: déjalo en unas 20")


def _key_band_h(lam: dict[str, Any]) -> float:
    kc = str(lam.get("concepto_clave") or "").strip()
    if not kc:
        return 0.0
    return max(0.52, len(d.wrap_lines(kc, 13.5, d.CONTENT_W - 0.8)) * d.line_height_in(13.5) + 0.22)


def _key_band(deck: Deck, slide: Any, lam: dict[str, Any]) -> None:
    """Takeaway band at the bottom of the body, shown after the last click."""
    h = _key_band_h(lam)
    if h:
        _after(deck, slide, band(slide, BOTTOM - h, h, str(lam["concepto_clave"]).strip(), 13.5, "blue", "lightbulb"), "wipe_right")


def _is_count(v: Any, lo: int = 0, hi: int = 6) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


def _validate_reconcile_loop(lam: dict[str, Any], where: str) -> None:
    if not str(lam.get("objeto", "")).strip():
        raise ValueError(f"{where}: falta 'objeto' (por ejemplo 'Pod')")
    if len(str(lam["objeto"])) > 12:
        raise ValueError(f"{where}: 'objeto' admite hasta 12 caracteres")
    want = lam.get("deseado")
    if not isinstance(want, dict) or not str(want.get("texto", "")).strip():
        raise ValueError(f"{where}: falta 'deseado.texto'")
    if not _is_count(want.get("cantidad"), 1, 6):
        raise ValueError(f"{where}: 'deseado.cantidad' es un entero de 1 a 6")
    events = lam.get("eventos") or []
    if not 1 <= len(events) <= 3:
        raise ValueError(f"{where}: usa entre 1 y 3 'eventos'")
    for k, ev in enumerate(events, 1):
        if not str(ev.get("accion", "")).strip() or not str(ev.get("reaccion", "")).strip():
            raise ValueError(f"{where}: el evento {k} necesita 'accion' y 'reaccion'")
        if not _is_count(ev.get("real")):
            raise ValueError(f"{where}: 'real' del evento {k} es un entero de 0 a 6")
        if "final" in ev and not _is_count(ev["final"]):
            raise ValueError(f"{where}: 'final' del evento {k} es un entero de 0 a 6")
        if "icono" in ev and not (isinstance(ev["icono"], str) and ev["icono"].strip()):
            raise ValueError(f"{where}: 'icono' del evento {k} es el id de un Material Symbol")
    _key_concept(lam, where)


def r_reconcile_loop(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Desired vs actual state with an observe, compare, act loop. Each event takes two clicks: what breaks, then the reaction.
    The tiles of the actual panel change by stacking opaque overlays in time order, so a static export ends on the final state."""
    who = lam.get("titular", "")
    obj = str(lam["objeto"]).strip()
    want = lam["deseado"]["cantidad"]
    events = lam["eventos"]
    reals = [ev["real"] for ev in events]
    finals = [ev.get("final", want) for ev in events]
    slots_n = max([want, *reals, *finals])

    loop_w = 2.5
    pw = (d.CONTENT_W - loop_w) / 2
    need_w = d.text_width_in(f"{obj} {slots_n}", 11.0, d.FONT["semibold"]) + 0.16
    cols = next((c for c in (slots_n, 3, 2) if c <= slots_n and (pw - 0.4) / c - 0.12 >= need_w), None)
    if cols is None:
        raise ValueError(f"El objeto '{obj}' de '{who}' no cabe en una ficha: usa un nombre más corto")
    rows = -(-slots_n // cols)
    cell_w = (pw - 0.4) / cols
    tile_w = cell_w - 0.12
    few = len(events) <= 2
    name_sz = next((sz for sz in ((14.0, 12.0) if few else (12.0,)) if d.text_width_in(f"{obj} {slots_n}", sz, d.FONT["semibold"]) + 0.16 <= tile_w), 11.0)
    ev_sz = 14.0 if few else 12.5
    cw = (d.CONTENT_W - 0.46 - 0.3) / 2
    chip_w = max(d.pill_width(f"Real {a} de {want}", 11.0, pad=0.14) for a in range(0, 7))
    row_lines = 1
    for ev in events:
        for txt in (f"Evento: {ev['accion']}", f"Reacción: {ev['reaccion']}"):
            ind = 0.42 if ev.get("icono") and txt.startswith("Evento") else 0.0
            row_lines = max(row_lines, len(d.wrap_lines(txt, ev_sz, cw - chip_w - 0.5 - ind)))
    if row_lines > 2:
        raise ValueError(f"Los textos de los eventos de '{who}' ocupan más de 2 líneas: acórtalos")
    row_h = max(0.44, row_lines * d.line_height_in(ev_sz) + 0.16)
    row_gap = 0.06

    band_h = _key_band_h(lam)
    avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0)
    tile_h = 0.40
    head_h = 0.40
    ev_total = len(events) * row_h + row_gap * (len(events) - 1)
    need = lambda th: max(head_h + rows * (th + 0.28) + 0.06, 1.3) + 0.14 + ev_total  # noqa: E731
    if need(tile_h) > avail + 1e-6:
        raise ValueError(f"La lámina '{who}' no cabe: usa menos eventos, menos Pods o un concepto_clave más corto")
    spare = avail - need(tile_h)
    tile_h = min(1.0 if few else 0.7, tile_h + spare * (0.55 if few else 0.4) / rows)
    row_h = min(1.1 if few else 0.8, row_h + (avail - need(tile_h)) / len(events))
    ph = max(head_h + rows * (tile_h + 0.30) + 0.06, 1.3)
    ph = min(ph, avail - 0.14 - len(events) * row_h - row_gap * (len(events) - 1))
    leftover = avail - (ph + 0.14 + len(events) * row_h + row_gap * (len(events) - 1))

    y0 = d.Y_BODY + (max(0.0, leftover) / 2 if few else 0.0)
    lx, rx = d.X0, d.X0 + pw + loop_w

    def cell(i: int, px: float) -> tuple[float, float]:
        r, c = divmod(i, cols)
        return px + 0.2 + c * cell_w + 0.06, y0 + head_h + r * (tile_h + 0.30)

    code_w = d.text_width_in(lam["deseado"]["texto"], 11.0, d.FONT["mono"]) + 0.2
    base: list[Any] = []
    for px, title, edge in ((lx, "Estado deseado", "green"), (rx, "Estado real", "blue")):
        base.append(d.rect(slide, px, y0, pw, ph, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label="Loop panel"))
        base.append(d.text(slide, px + 0.2, y0 + 0.08, pw - 0.4 - (code_w if edge == "green" else 0), 0.3, title, 14, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Tile panel title"))
    base.append(d.text(slide, lx + pw - 0.2 - code_w, y0 + 0.08, code_w, 0.3, lam["deseado"]["texto"], 11.0, d.C["text_primary"], "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, wrap=False, label="Terminal code desired"))

    ok_fill, new_fill, extra_fill = d.tint(d.C["blue"], 0.82), d.tint(d.C["green"], 0.80), d.tint(d.C["yellow"], 0.70)
    for i in range(want):
        x, y = cell(i, lx)
        base.append(d.rect(slide, x, y, tile_w, tile_h, fill=ok_fill, line=d.C["blue"], line_pt=1.25, radius=0.10, label="Loop desired tile"))
    for i in range(slots_n):
        x, y = cell(i, rx)
        base.append(d.rect(slide, x, y, tile_w, tile_h, line=d.C["border"], line_pt=1.0, radius=0.10, dash=True, label="Loop slot"))
    for i in range(want):
        x, y = cell(i, rx)
        base.append(d.rect(slide, x, y, tile_w, tile_h, fill=ok_fill, line=d.C["blue"], line_pt=1.25, radius=0.10, label="Loop real tile"))

    # The loop in the middle: observe, compare, act, and back to observe.
    cx = d.X0 + pw + loop_w / 2
    pill_w, pill_h = 1.3, 0.30
    top = y0 + (ph - (3 * pill_h + 2 * 0.2)) / 2
    ys = [top + k * (pill_h + 0.2) for k in range(3)]
    px0 = cx - pill_w / 2
    for k, word in enumerate(("Observar", "Comparar", "Actuar")):
        base.append(d.pill(slide, px0, ys[k], word, d.C["bg_content"], d.C["text_primary"], d.C["blue"], 1.5, size=12.0, h=pill_h, w=pill_w, label_name="Tile stage"))
        if k < 2:
            base.append(d.line(slide, px0 + pill_w / 2, ys[k] + pill_h + 0.02, px0 + pill_w / 2, ys[k + 1] - 0.03, d.C["blue"], 1.75, arrow=True, label="Loop stage arrow"))
    ret = px0 - 0.22
    mid = pill_h / 2
    base.append(d.line(slide, px0 - 0.02, ys[2] + mid, ret, ys[2] + mid, d.C["blue"], 1.75, label="Loop return a"))
    base.append(d.line(slide, ret, ys[2] + mid, ret, ys[0] + mid, d.C["blue"], 1.75, label="Loop return b"))
    base.append(d.line(slide, ret, ys[0] + mid, px0 - 0.03, ys[0] + mid, d.C["blue"], 1.75, arrow=True, label="Loop return c"))
    base.append(d.line(slide, rx - 0.03, ys[0] + mid, px0 + pill_w + 0.03, ys[0] + mid, d.C["green"], 1.75, arrow=True, label="Loop read real"))
    base.append(d.line(slide, px0 + pill_w + 0.03, ys[2] + mid, rx - 0.03, ys[2] + mid, d.C["blue"], 1.75, arrow=True, label="Loop act real"))

    # Event rows: what happens, then how the controller reacts.
    ey = y0 + ph + 0.14
    slots: list[Any] = []
    for k in range(len(events)):
        yy = ey + k * (row_h + row_gap)
        slots.append(d.rect(slide, d.X0 + 0.46, yy, cw, row_h, line=d.C["border"], line_pt=1.0, radius=0.12, dash=True, label="Loop slot"))
        slots.append(d.rect(slide, d.X0 + 0.46 + cw + 0.3, yy, cw, row_h, line=d.C["border"], line_pt=1.0, radius=0.12, dash=True, label="Loop slot"))

    # Per slot, the state after each phase: ok, new, extra, missing or empty.
    def state(p: int, target: int, before: str, part: str) -> str:
        if p >= target:
            return "missing" if p < want else "empty"
        if p >= want:
            return "extra"
        if before in ("missing", "empty"):
            return "new" if part == "b" else "ok"
        return before

    cur = ["ok" if p < want else "empty" for p in range(slots_n)]
    overlays: list[list[Any]] = []
    marks: list[list[Any]] = []
    new_seen: set[int] = set()
    for k, (ev, r, f) in enumerate(zip(events, reals, finals), 1):
        for part, target in (("a", r), ("b", f)):
            group: list[Any] = []
            for p in range(slots_n):
                nxt = state(p, target, cur[p], part)
                if nxt == cur[p]:
                    continue
                x, y = cell(p, rx)
                if nxt in ("ok", "new"):
                    fill, line = (new_fill, d.C["green"]) if nxt == "new" else (ok_fill, d.C["blue"])
                    group.append(d.rect(slide, x, y, tile_w, tile_h, fill=fill, line=line, line_pt=1.5, radius=0.10, label="Loop overlay"))
                    if nxt == "new" and p not in new_seen:
                        new_seen.add(p)
                        group.append(("badge", p))
                elif nxt == "extra":
                    group.append(d.rect(slide, x, y, tile_w, tile_h, fill=extra_fill, line=d.C["yellow"], line_pt=1.5, radius=0.10, dash=True, label="Loop overlay"))
                    group += deck.symbol(slide, "warning", x + tile_w - 0.30, y + 0.06, 0.24, "yellow", chip=False)
                elif nxt == "missing":
                    group.append(d.rect(slide, x, y, tile_w, tile_h, fill=d.C["bg_content"], line=d.C["red"], line_pt=1.5, radius=0.10, dash=True, label="Loop overlay"))
                    group += deck.symbol(slide, "close", x + tile_w - 0.30, y + 0.06, 0.24, "red", chip=False)
                else:
                    group.append(d.rect(slide, x, y, tile_w, tile_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.10, dash=True, label="Loop overlay"))
                cur[p] = nxt
            overlays.append(group)

    # Names go on top of every overlay, one per slot of the desired count.
    names: list[Any] = []
    for p in range(want):
        x, y = cell(p, lx)
        names.append(d.text(slide, x, y, tile_w, tile_h, f"{obj} {p + 1}", name_sz, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Tile name"))
        x, y = cell(p, rx)
        names.append(d.text(slide, x, y, tile_w, tile_h, f"{obj} {p + 1}", name_sz, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Tile name"))

    _after(deck, slide, [*base, *slots], "fade")
    _after(deck, slide, names, "fade")
    for k, ev in enumerate(events, 1):
        yy = ey + (k - 1) * (row_h + row_gap)
        d_chip = d.name(d.number_chip(slide, d.X0, yy + (row_h - 0.34) / 2, 0.34, str(k), "blue", 11), f"Loop chip {k}")
        for part, txt, x, col, shown in (
            ("a", f"Evento: {ev['accion']}", d.X0 + 0.46, "red", f"Real {ev['real']} de {want}"),
            ("b", f"Reacción: {ev['reaccion']}", d.X0 + 0.46 + cw + 0.3, "green", f"Real {finals[k - 1]} de {want}"),
        ):
            idx = 2 * (k - 1) + (0 if part == "a" else 1)
            pw_chip = d.pill_width(shown, 11.0, pad=0.14)
            shapes: list[Any] = [d.rect(slide, x, yy, cw, row_h, fill=d.C["bg_content"], line=d.C[col], line_pt=1.5, radius=0.12, label=f"Loop step {idx + 1}")]
            if part == "a":
                shapes.append(d_chip)
            else:
                shapes.append(d.line(slide, x - 0.28, yy + row_h / 2, x - 0.04, yy + row_h / 2, d.C[col], 2.0, arrow=True, label=f"Loop link {k}"))
            ind = 0.42 if part == "a" and ev.get("icono") else 0.0
            if ind:
                shapes += deck.symbol(slide, ev["icono"], x + 0.14, yy + (row_h - 0.30) / 2, 0.30, col, chip=False)
            shapes.append(d.text(slide, x + 0.16 + ind, yy, cw - pw_chip - 0.46 - ind, row_h, txt, ev_sz, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, markup=True, label=f"Loop event {idx + 1}"))
            shapes.append(d.pill(slide, x + cw - 0.14 - pw_chip, yy + (row_h - 0.30) / 2, shown, d.C["bg_content"], d.C[d.TEXT_SAFE.get(col, "text_primary")], d.C[col], 1.0, size=11.0, h=0.30, w=pw_chip, label_name=f"Tile count {idx + 1}"))
            for item in overlays[idx]:
                if isinstance(item, tuple):
                    p = item[1]
                    x2, y2 = cell(p, rx)
                    bw = min(d.pill_width("nuevo", 11.0, pad=0.04), tile_w + 0.06)
                    shapes.append(d.pill(slide, x2 + (tile_w - bw) / 2, y2 + tile_h + 0.03, "nuevo", d.C["bg_content"], d.C["text_green"], d.C["green"], 1.0, size=11.0, h=0.24, w=bw, label_name="Tile badge"))
                else:
                    shapes.append(item)
            _click(deck, slide, shapes, "fade")
    _key_band(deck, slide, lam)


def _prose(slide: Any, x: float, y: float, w: float, h: float, content: str, size: float, color: Any, weight: str = "regular", anchor: Any = MSO_ANCHOR.TOP, label: str | None = None) -> Any:
    """Prose that breaks only at spaces. Each wrapped line is its own paragraph and the box does not wrap on its own,
    so a token such as --type=LoadBalancer never splits after its hyphens."""
    if "[[" in content or "{{" in content:
        return d.text(slide, x, y, w, h, content, size, color, weight, anchor=anchor, markup=True, label=label)
    lines = [ln for ln in d.wrap_lines(content, size, w, d.FONT[weight]) if ln]
    return d.text(slide, x, y, w, h, lines, size, color, weight, anchor=anchor, para_gap_pt=0.0, wrap=False, label=label)


def _label_pairs(obj: Any, lo: int, hi: int, where: str, what: str) -> list[tuple[str, str]]:
    if not isinstance(obj, dict) or not lo <= len(obj) <= hi:
        raise ValueError(f"{where}: {what} lleva entre {lo} y {hi} pares clave: valor")
    pairs = []
    for key, val in obj.items():
        key, val = str(key).strip(), str(val).strip()
        if not key or not val:
            raise ValueError(f"{where}: {what} tiene una clave o un valor vacío")
        if len(key) > 18 or len(val) > 18:
            raise ValueError(f"{where}: en {what}, '{key}: {val}' pasa de 18 caracteres por clave o valor")
        pairs.append((key, val))
    return pairs


def _selector_matches(pod: dict[str, Any], selector: dict[str, Any]) -> bool:
    labels = {str(k): str(v) for k, v in pod["etiquetas"].items()}
    return all(labels.get(str(k)) == str(v) for k, v in selector.items())


def _validate_label_selector(lam: dict[str, Any], where: str) -> None:
    pods = lam.get("pods") or []
    if not 3 <= len(pods) <= 6:
        raise ValueError(f"{where}: usa entre 3 y 6 'pods'")
    names = [str(p.get("nombre", "")).strip() for p in pods]
    if not all(names) or len(set(names)) != len(names):
        raise ValueError(f"{where}: cada pod necesita un 'nombre' único")
    for p in pods:
        _label_pairs(p.get("etiquetas"), 1, 3, where, f"'etiquetas' de {p['nombre']}")
    sels = lam.get("selectores") or []
    if not 1 <= len(sels) <= 3:
        raise ValueError(f"{where}: usa entre 1 y 3 'selectores'")
    for k, sel in enumerate(sels, 1):
        if not str(sel.get("servicio", "")).strip() or not str(sel.get("explicacion", "")).strip():
            raise ValueError(f"{where}: el selector {k} necesita 'servicio' y 'explicacion'")
        _label_pairs(sel.get("selector"), 1, 2, where, f"el 'selector' {k}")
        hits = [p for p in pods if _selector_matches(p, sel["selector"])]
        if not hits and not sel.get("sin_coincidencias"):
            raise ValueError(f"{where}: el selector {k} no coincide con ningún pod: corrígelo o marca 'sin_coincidencias': true")
        if hits and sel.get("sin_coincidencias"):
            raise ValueError(f"{where}: el selector {k} dice 'sin_coincidencias' pero coincide con {len(hits)} pod(s)")
    _key_concept(lam, where)


def r_label_selector(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Pods with label stickers. Each click applies one Service selector: its rings and numbered chips mark the matching Pods,
    and its row lists the matches by name, so a static export reads without depending on the stacked rings.
    Up to 4 Pods share one row, 5 or 6 go in two rows of 3 so the tiles stay wide."""
    who = lam.get("titular", "")
    pods, sels = lam["pods"], lam["selectores"]
    count = len(pods)
    gap = 0.12
    cols = count if count <= 4 else 3
    nrows = -(-count // cols)
    tile_w = min(4.0, (d.CONTENT_W - gap * (cols - 1)) / cols)
    row_x0 = d.X0 + (d.CONTENT_W - (tile_w * cols + gap * (cols - 1))) / 2
    inner = tile_w - 0.28
    sticker_gap = 0.06
    flow: list[list[list[tuple[str, float]]]] = []
    for p in pods:
        if d.text_width_in(p["nombre"], 12.0, d.FONT["semibold"]) + len(sels) * 0.30 + 0.28 > tile_w:
            raise ValueError(f"El nombre '{p['nombre']}' de '{who}' no cabe en la ficha junto a las marcas: acórtalo")
        lines: list[list[tuple[str, float]]] = [[]]
        used = 0.0
        for k, v in p["etiquetas"].items():
            w = d.text_width_in(f"{k}: {v}", 11.0, d.FONT["mono"]) + 0.2
            if w > inner:
                raise ValueError(f"La etiqueta '{k}: {v}' de '{who}' no cabe en la ficha: acórtala")
            if lines[-1] and used + sticker_gap + w > inner:
                lines.append([])
                used = 0.0
            used += (sticker_gap if lines[-1] else 0.0) + w
            lines[-1].append((f"{k}: {v}", w))
        flow.append(lines)
    max_lines = max(len(x) for x in flow)
    tile_h = 0.36 + max_lines * 0.27 + 0.03
    tgap = 0.06

    band_h = _key_band_h(lam)
    row_w = d.CONTENT_W - 0.5
    row_info = []
    for k, sel in enumerate(sels, 1):
        hits = [p["nombre"] for p in pods if _selector_matches(p, sel["selector"])]
        tail = "Coincide con: " + (", ".join(hits) if hits else "ningún Pod")
        lines_n = len(d.wrap_lines(f"{sel['explicacion']} {tail}", 12.5, row_w - 0.3))
        if lines_n > 2:
            raise ValueError(f"La explicación del selector {k} de '{who}' ocupa más de 2 líneas con los Pods que coinciden: acórtala")
        row_info.append((hits, tail, 0.40 + lines_n * d.line_height_in(12.5) + 0.02))
    rgap = 0.05
    rows_h = sum(r[2] for r in row_info) + rgap * (len(sels) - 1)
    grid_h = nrows * tile_h + (nrows - 1) * tgap
    avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0)
    if grid_h + 0.12 + rows_h > avail + 1e-6:
        raise ValueError(f"La lámina '{who}' no cabe: usa menos etiquetas por pod, menos selectores o un concepto_clave más corto")
    spare = avail - (grid_h + 0.12 + rows_h)
    tile_h += min(0.3 / nrows, spare * 0.4 / nrows)
    grid_h = nrows * tile_h + (nrows - 1) * tgap
    y0 = d.Y_BODY
    pos_xy = [(row_x0 + (i % cols) * (tile_w + gap), y0 + (i // cols) * (tile_h + tgap)) for i in range(count)]
    base: list[Any] = []
    for (x, y), p, lines in zip(pos_xy, pods, flow):
        base.append(d.rect(slide, x, y, tile_w, tile_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label="Tile pod"))
        base.append(d.text(slide, x + 0.14, y + 0.05, tile_w - 0.28 - len(sels) * 0.30, 0.28, p["nombre"], 12.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Tile name"))
        for j, line in enumerate(lines):
            sx = x + 0.14
            sy = y + 0.36 + j * 0.27
            for label, w in line:
                base.append(d.rect(slide, sx, sy, w, 0.23, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.06, label="Tile sticker"))
                base.append(d.text(slide, sx + 0.06, sy, w - 0.12, 0.23, label, 11.0, d.C["text_primary"], "mono", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Terminal code label"))
                sx += w + sticker_gap
    ry = y0 + grid_h + 0.12
    slots = []
    pos = ry
    for _, _, rh in row_info:
        slots.append(d.rect(slide, d.X0, pos, d.CONTENT_W, rh, line=d.C["border"], line_pt=1.0, radius=0.12, dash=True, label="Selector slot"))
        pos += rh + rgap
    _after(deck, slide, [*base, *slots], "fade")

    pos = ry
    for k, (sel, (hits, tail, rh)) in enumerate(zip(sels, row_info), 1):
        col = CHAPTER_COLORS[(k - 1) % 4]
        shapes: list[Any] = [
            d.rect(slide, d.X0, pos, d.CONTENT_W, rh, fill=d.C["bg_content"], line=d.C[col], line_pt=1.5, radius=0.12, label=f"Selector step {k}"),
            d.number_chip(slide, d.X0 + 0.14, pos + 0.05, 0.28, str(k), col, 11),
        ]
        svc = f"Service {sel['servicio']}"
        sw = d.pill_width(svc, 11.5, pad=0.14)
        shapes.append(d.pill(slide, d.X0 + 0.52, pos + 0.05, svc, d.C["bg_content"], d.C[d.TEXT_SAFE.get(col, "text_primary")], d.C[col], 1.25, size=11.5, h=0.28, w=sw, label_name="Selector service"))
        code = "selector: " + ", ".join(f"{a}: {b}" for a, b in sel["selector"].items())
        shapes.append(d.text(slide, d.X0 + 0.52 + sw + 0.16, pos + 0.05, d.CONTENT_W - sw - 1.5, 0.28, code, 11.5, d.C["text_primary"], "mono", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Terminal code selector"))
        count_txt = f"{len(hits)} de {count} Pods"
        cpw = d.pill_width(count_txt, 11.0, pad=0.14)
        shapes.append(d.pill(slide, d.X0 + d.CONTENT_W - 0.14 - cpw, pos + 0.05, count_txt, d.C["bg_content"], d.C["text_primary"], d.C["border"], 1.0, size=11.0, h=0.28, w=cpw, label_name="Tile count"))
        shapes.append(_prose(slide, d.X0 + 0.52, pos + 0.37, row_w - 0.26, rh - 0.39, f"{sel['explicacion']} {tail}", 12.5, d.C["text_secondary"], label=f"Selector text {k}"))
        for (x, y), p in zip(pos_xy, pods):
            if p["nombre"] not in hits:
                continue
            inset = 0.02 + (k - 1) * 0.045
            shapes.append(d.rect(slide, x + inset, y + inset, tile_w - 2 * inset, tile_h - 2 * inset, line=d.C[col], line_pt=2.25, radius=0.10, label=f"Tile ring {k}"))
            cx = x + tile_w - 0.14 - 0.26 - (len(sels) - k) * 0.30
            shapes.append(d.name(d.number_chip(slide, cx, y + 0.06, 0.26, str(k), col, 10.5), f"Tile mark {k}"))
        _click(deck, slide, shapes, "fade")
        pos += rh + rgap
    _key_band(deck, slide, lam)


ROLLOUT_STATES = {
    "actual": ("blue", "lista", "old"),
    "nueva": ("green", "lista", "new"),
    "creando": ("yellow", "creando", "new"),
    "terminando": ("border", "terminando", "old"),
    "falla": ("red", "readiness ✗", "new"),
}


def _validate_rollout(lam: dict[str, Any], where: str) -> None:
    for key in ("version_actual", "version_nueva"):
        v = str(lam.get(key, "")).strip()
        if not v or len(v) > 10:
            raise ValueError(f"{where}: '{key}' es un texto de 1 a 10 caracteres, por ejemplo 'v1'")
    if lam["version_actual"] == lam["version_nueva"]:
        raise ValueError(f"{where}: 'version_actual' y 'version_nueva' deben ser distintas")
    reps = lam.get("replicas")
    if not isinstance(reps, int) or isinstance(reps, bool) or not 2 <= reps <= 6:
        raise ValueError(f"{where}: 'replicas' es un entero de 2 a 6")
    for key in ("max_surge", "max_unavailable"):
        v = lam.get(key)
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= reps:
            raise ValueError(f"{where}: '{key}' es un entero de 0 a {reps}")
    if lam["max_surge"] == 0 and lam["max_unavailable"] == 0:
        raise ValueError(f"{where}: 'max_surge' y 'max_unavailable' no pueden ser 0 a la vez, el despliegue no avanzaría")
    steps = lam.get("pasos") or []
    if not 2 <= len(steps) <= 6:
        raise ValueError(f"{where}: usa entre 2 y 6 'pasos'")
    for k, st in enumerate(steps, 1):
        if not str(st.get("texto", "")).strip():
            raise ValueError(f"{where}: el paso {k} necesita 'texto'")
        pods = st.get("pods")
        if not isinstance(pods, list) or not pods or any(s not in ROLLOUT_STATES for s in pods):
            raise ValueError(f"{where}: 'pods' del paso {k} es una lista con estados de {sorted(ROLLOUT_STATES)}")
        if len(pods) > reps + lam["max_surge"]:
            raise ValueError(f"{where}: el paso {k} tiene {len(pods)} Pods y 'replicas' + 'max_surge' permite {reps + lam['max_surge']}")
        failed = "falla" in pods
        if failed and k != len(steps):
            raise ValueError(f"{where}: 'falla' solo va en el último paso, porque el despliegue se detiene ahí")
        ready = sum(1 for s in pods if s in ("actual", "nueva"))
        if ready < reps - lam["max_unavailable"] and not failed:
            raise ValueError(f"{where}: el paso {k} deja {ready} Pods listos y 'max_unavailable' exige al menos {reps - lam['max_unavailable']}")
    _key_concept(lam, where)


def r_rollout_live(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Rolling update timeline: the starting row is there on entry and every click adds the next row of Pods and its sentence."""
    who = lam.get("titular", "")
    v_old, v_new = lam["version_actual"], lam["version_nueva"]
    reps, steps = lam["replicas"], lam["pasos"]
    rows = [{"texto": f"Inicio: {reps} Pods en {v_old}.", "pods": ["actual"] * reps}, *steps]
    m = max(len(r["pods"]) for r in rows)
    tiles_x = d.X0 + 0.52
    tiles_w = 6.9
    gap = 0.1
    tile_w = min(1.45, (tiles_w - gap * (m - 1)) / m)
    ver = {"old": v_old, "new": v_new}
    for r in rows:
        for s in r["pods"]:
            col, word, which = ROLLOUT_STATES[s]
            label = f"{ver[which]}: {word}"
            if d.text_width_in(label, 11.0, d.FONT["semibold"]) + 0.12 > tile_w:
                raise ValueError(f"La ficha '{label}' de '{who}' no cabe: usa menos réplicas o versiones más cortas")
    tx = tiles_x + tiles_w + 0.2
    tw = d.X1 - tx - 0.16
    pill_w = d.pill_width("Detenido", 11.0, pad=0.14)
    need = 0.42
    for k, r in enumerate(rows):
        w = tw - (pill_w + 0.1 if "falla" in r["pods"] else 0.0)
        need = max(need, len(d.wrap_lines(r["texto"], 12.0, w)) * d.line_height_in(12.0) + 0.12)
    band_h = _key_band_h(lam)
    head_h = 0.42
    avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0) - head_h - 0.1
    gap_r = 0.06
    if len(rows) * need + gap_r * (len(rows) - 1) > avail + 1e-6:
        raise ValueError(f"La lámina '{who}' no cabe: usa menos pasos, textos más cortos o quita el concepto_clave")
    row_h = min(0.78, (avail - gap_r * (len(rows) - 1)) / len(rows))
    tile_h = min(0.5, row_h - 0.1)

    y0 = d.Y_BODY
    head = [d.text(slide, d.X0, y0, 6.0, head_h, f"Actualización gradual {v_old} → {v_new}", 14.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Tile head")]
    px = d.X1
    for word, val in (("maxUnavailable", lam["max_unavailable"]), ("maxSurge", lam["max_surge"])):
        txt = f"{word}: {val}"
        w = d.text_width_in(txt, 11.5, d.FONT["mono"]) + 0.3
        px -= w
        head.append(d.rect(slide, px, y0 + 0.05, w, 0.32, fill=d.C["bg_architecture"], line=d.C["blue"], line_pt=1.25, radius=0.16, label="Tile badge"))
        head.append(d.text(slide, px, y0 + 0.05, w, 0.32, txt, 11.5, d.C["text_primary"], "mono", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Terminal code param"))
        px -= 0.12
    ry = y0 + head_h + 0.1

    def draw(k: int, r: dict[str, Any]) -> list[Any]:
        y = ry + k * (row_h + gap_r)
        failed = "falla" in r["pods"]
        edge = d.C["red"] if failed else d.C["border"]
        name = f"Rollout step {k}" if k else "Rollout start"
        out: list[Any] = [d.rect(slide, d.X0, y, d.CONTENT_W, row_h, fill=d.C["bg_content"], line=edge, line_pt=1.5 if failed else 1.0, radius=0.12, label=name)]
        out.append(d.name(d.number_chip(slide, d.X0 + 0.1, y + (row_h - 0.30) / 2, 0.30, str(k), "blue", 11), f"Rollout chip {k}"))
        for i, s in enumerate(r["pods"]):
            col, word, which = ROLLOUT_STATES[s]
            x = tiles_x + i * (tile_w + gap)
            ty = y + (row_h - tile_h) / 2
            if s == "creando":
                fill, dash, lw = d.tint(d.C["yellow"], 0.70), True, 1.5
            elif s == "terminando":
                fill, dash, lw = d.tint(d.C["border"], 0.5), True, 1.5
            elif s == "falla":
                fill, dash, lw = d.C["bg_content"], False, 2.5
            else:
                fill, dash, lw = d.tint(d.C[col], 0.82), False, 1.25
            line_col = d.C["text_secondary"] if s == "terminando" else d.C[col]
            out.append(d.rect(slide, x, ty, tile_w, tile_h, fill=fill, line=line_col, line_pt=lw, radius=0.10, dash=dash, label="Tile pod"))
            out.append(d.text(slide, x, ty, tile_w, tile_h, f"{ver[which]}: {word}", 11.0, d.C["text_red"] if failed and s == "falla" else d.C["text_primary"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Tile name"))
        w = tw - (pill_w + 0.1 if failed else 0.0)
        out.append(d.text(slide, tx, y, w, row_h, r["texto"], 12.0, d.C["text_primary"] if k else d.C["text_secondary"], "medium", anchor=MSO_ANCHOR.MIDDLE, label=f"Rollout text {k}"))
        if failed:
            out.append(d.pill(slide, d.X1 - 0.16 - pill_w, y + (row_h - 0.28) / 2, "Detenido", d.C["bg_content"], d.C["text_red"], d.C["red"], 1.25, size=11.0, h=0.28, w=pill_w, label_name="Tile badge stop"))
        return out

    _after(deck, slide, [*head, *draw(0, rows[0])], "fade")
    for k in range(1, len(rows)):
        _click(deck, slide, draw(k, rows[k]), "fade")
    _key_band(deck, slide, lam)


DETECTIVE_CODE_PREFIXES = ("kubectl ", "helm ", "gcloud ", "docker ", "curl ")


def _validate_symptom_detective(lam: dict[str, Any], where: str) -> None:
    sym = lam.get("sintoma")
    if not isinstance(sym, dict) or not str(sym.get("titulo", "")).strip():
        raise ValueError(f"{where}: falta 'sintoma.titulo'")
    clues = lam.get("pistas") or []
    if not 2 <= len(clues) <= 3:
        raise ValueError(f"{where}: usa 2 o 3 'pistas'")
    for k, c in enumerate(clues, 1):
        if not isinstance(c.get("comando"), str) or not c["comando"].strip():
            raise ValueError(f"{where}: la pista {k} necesita 'comando' de una línea")
        out = c.get("salida")
        if not isinstance(out, list) or not 1 <= len(out) <= 3 or not all(isinstance(o, str) for o in out):
            raise ValueError(f"{where}: la 'salida' de la pista {k} es una lista de 1 a 3 líneas")
        if not str(c.get("lectura", "")).strip():
            raise ValueError(f"{where}: la pista {k} necesita 'lectura'")
    for key in ("causa", "solucion"):
        if not str(lam.get(key, "")).strip():
            raise ValueError(f"{where}: falta '{key}'")
    _key_concept(lam, where)


def r_symptom_detective(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Symptom card on the left, one terminal clue per click on the right with its reading, and a verdict card at the end."""
    who = lam.get("titular", "")
    sym, clues = lam["sintoma"], lam["pistas"]
    band_h = _key_band_h(lam)
    avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0)
    lw = 3.9
    rx = d.X0 + lw + 0.25
    term_w = d.X1 - rx
    read_x = rx
    read_w = term_w
    tw = term_w - 0.3

    size = None
    for s in (11.0, 10.5, 10.0):
        lines = [ln for c in clues for ln in (f"$ {c['comando']}", *c["salida"])]
        if all(d.text_width_in(ln, s, d.FONT["mono"]) <= tw for ln in lines):
            size = s
            break
    if size is None:
        raise ValueError(f"Una línea de comando o salida de '{who}' no cabe en la terminal a 10 pt: acórtala")
    pitch = size * TERMINAL_STEP_PITCH / 72
    heights = []
    for c in clues:
        term_h = 0.22 + (1 + len(c["salida"])) * pitch
        read_h = max(0.3, len(d.wrap_lines(c["lectura"], 12.5, read_w - 0.44)) * d.line_height_in(12.5) + 0.06)
        heights.append((term_h, read_h, term_h + 0.04 + read_h))
    cgap = 0.08
    if sum(h[2] for h in heights) + cgap * (len(clues) - 1) > avail + 1e-6:
        raise ValueError(f"Las pistas de '{who}' no caben: acorta las lecturas o las salidas")
    spare = avail - sum(h[2] for h in heights) - cgap * (len(clues) - 1)
    stretch = min(0.1, spare / len(clues))

    # Left column: symptom card, then the verdict card.
    evid = str(sym.get("evidencia", "")).strip()
    iw = lw - 0.36
    th = len(d.wrap_lines(sym["titulo"], 14.0, iw, d.FONT["semibold"])) * d.line_height_in(14.0)
    ev_h = 0.0
    if evid:
        ev_w = [d.text_width_in(evid, s, d.FONT["mono"]) for s in (11.0, 10.5, 10.0)]
        if min(ev_w) > iw:
            raise ValueError(f"La evidencia de '{who}' no cabe en la tarjeta del síntoma: acórtala")
        ev_h = 0.36
    sym_h = 0.56 + th + ev_h + 0.10
    sol = str(lam["solucion"]).strip()
    is_code = sol.startswith(DETECTIVE_CODE_PREFIXES)
    cause_h = len(d.wrap_lines(lam["causa"], 12.5, iw)) * d.line_height_in(12.5)
    if is_code:
        sol_lines = len(d.wrap_lines(sol, 11.0, iw, d.FONT["mono"]))
        sol_h = sol_lines * (11.0 * TERMINAL_STEP_PITCH / 72) + 0.06
    else:
        sol_h = len(d.wrap_lines(sol, 12.5, iw)) * d.line_height_in(12.5)
    verdict_h = 0.12 + 0.27 + cause_h + 0.12 + 0.27 + sol_h + 0.12
    if sym_h + 0.15 + verdict_h > avail + 1e-6:
        raise ValueError(f"El síntoma, la causa y la solución de '{who}' no caben en la columna izquierda: acórtalos")
    left_spare = avail - (sym_h + 0.15 + verdict_h)
    sym_h += min(0.3, left_spare * 0.4)
    y0 = d.Y_BODY
    vy = y0 + sym_h + 0.15

    sym_shapes = [d.rect(slide, d.X0, y0, lw, sym_h, fill=d.C["bg_content"], line=d.C["red"], line_pt=1.5, radius=0.14, label="Detective symptom")]
    sym_shapes += deck.symbol(slide, "search", d.X0 + 0.18, y0 + 0.16, 0.44, "red")
    sym_shapes.append(d.pill(slide, d.X0 + 0.72, y0 + 0.2, "Síntoma", d.C["bg_content"], d.C["text_red"], d.C["red"], 1.0, size=11.0, h=0.26, w=d.pill_width("Síntoma", 11.0, pad=0.14), label_name="Tile badge"))
    ty = y0 + 0.56
    sym_shapes.append(d.text(slide, d.X0 + 0.18, ty, iw, th, sym["titulo"], 14.0, d.C["text_primary"], "semibold", label="Detective symptom text"))
    if evid:
        ey = ty + th + 0.08
        sym_shapes.append(d.rect(slide, d.X0 + 0.18, ey, iw, 0.28, fill=d.C["bg_cover"], radius=0.06, label="Detective evidence"))
        esz = next(s for s in (11.0, 10.5, 10.0) if d.text_width_in(evid, s, d.FONT["mono"]) <= iw - 0.16)
        sym_shapes.append(d.text(slide, d.X0 + 0.26, ey, iw - 0.16, 0.28, evid, esz, d.C["text_on_dark_muted"], "mono", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Terminal code evidence"))

    slots = [d.rect(slide, d.X0, vy, lw, verdict_h, line=d.C["border"], line_pt=1.0, radius=0.14, dash=True, label="Detective slot")]
    pos = y0
    for (th_, rh_, h_) in heights:
        slots.append(d.rect(slide, rx, pos, term_w, h_ + stretch, line=d.C["border"], line_pt=1.0, radius=0.12, dash=True, label="Detective slot"))
        pos += h_ + stretch + cgap
    _after(deck, slide, [*sym_shapes, *slots], "fade")

    pos = y0
    for k, (c, (term_h, read_h, h_)) in enumerate(zip(clues, heights), 1):
        h_ += stretch
        card = d.rect(slide, rx, pos, term_w, term_h + stretch, fill=d.C["bg_cover"], radius=0.12, label=f"Detective clue {k}")
        paras = [[("$ ", d.C["green_light"]), (c["comando"], d.C["text_inverse"])]]
        cmd = _mono_box(slide, rx + 0.15, pos + 0.11, tw, pitch, paras, size, f"Terminal code step {k}")
        out = _mono_box(slide, rx + 0.15, pos + 0.11 + pitch, tw, len(c["salida"]) * pitch, [[(o, d.C["text_on_dark_muted"])] for o in c["salida"]], size, f"Terminal code output {k}")
        ry_ = pos + term_h + stretch + 0.04
        chip = d.number_chip(slide, read_x, ry_ + (read_h - 0.28) / 2, 0.28, str(k), "blue", 11)
        read = _prose(slide, read_x + 0.4, ry_, read_w - 0.44, read_h, c["lectura"], 12.5, d.C["text_primary"], anchor=MSO_ANCHOR.MIDDLE, label=f"Detective reading {k}")
        _click(deck, slide, [card, cmd, out, chip, read], "fade")
        pos += h_ + cgap

    vs: list[Any] = [d.rect(slide, d.X0, vy, lw, verdict_h, fill=d.tint(d.C["green"], 0.90), line=d.C["green"], line_pt=1.5, radius=0.14, label="Detective verdict")]
    vy2 = vy + 0.12
    vs.append(d.pill(slide, d.X0 + 0.18, vy2, "Causa", d.C["bg_content"], d.C["text_green"], d.C["green"], 1.0, size=11.0, h=0.26, w=d.pill_width("Causa", 11.0, pad=0.14), label_name="Tile badge"))
    vy2 += 0.27
    vs.append(_prose(slide, d.X0 + 0.18, vy2, iw, cause_h, lam["causa"], 12.5, d.C["text_primary"], label="Detective cause"))
    vy2 += cause_h + 0.12
    vs.append(d.pill(slide, d.X0 + 0.18, vy2, "Arreglo", d.C["bg_content"], d.C["text_green"], d.C["green"], 1.0, size=11.0, h=0.26, w=d.pill_width("Arreglo", 11.0, pad=0.14), label_name="Tile badge"))
    vy2 += 0.27
    if is_code:
        vs.append(d.text(slide, d.X0 + 0.18, vy2, iw, sol_h, sol, 11.0, d.C["text_primary"], "mono", label="Terminal code fix"))
    else:
        vs.append(_prose(slide, d.X0 + 0.18, vy2, iw, sol_h, sol, 12.5, d.C["text_primary"], label="Detective fix"))
    _click(deck, slide, vs, "fade")
    _key_band(deck, slide, lam)


def _validate_hint_challenge(lam: dict[str, Any], where: str) -> None:
    for key in ("tarea", "criterio"):
        if not str(lam.get(key, "")).strip():
            raise ValueError(f"{where}: falta '{key}'")
    hints = lam.get("pistas") or []
    if not 2 <= len(hints) <= 3 or not all(isinstance(h, str) and h.strip() for h in hints):
        raise ValueError(f"{where}: usa 2 o 3 'pistas', cada una una frase corta de texto")
    sol = lam.get("solucion")
    lines = sol.get("lineas") if isinstance(sol, dict) else None
    if not isinstance(lines, list) or not 1 <= len(lines) <= 8 or not all(isinstance(x, str) for x in lines):
        raise ValueError(f"{where}: 'solucion.lineas' es una lista de 1 a 8 líneas de comando o código")
    if not str(sol.get("explicacion", "")).strip():
        raise ValueError(f"{where}: falta 'solucion.explicacion'")
    mins = lam.get("minutos")
    if mins is not None and (not isinstance(mins, int) or isinstance(mins, bool) or not 1 <= mins <= 120):
        raise ValueError(f"{where}: 'minutos' es un entero de 1 a 120")
    _key_concept(lam, where)


def r_hint_challenge(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Challenge lab split into two slides. The challenge shows the task, the check and hints that turn face up one per click.
    The solution slide holds the code and its explanation, so the challenge never carries the answer."""
    who = lam.get("titular", "")
    part = (lam.get("_reto") or {}).get("part", "challenge")
    band_h = _key_band_h(lam)
    if part == "solution":
        sol = lam["solucion"]
        right = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
        d.link_button(slide, right, "◂ Ver reto", deck.slides[n - 2][1], False)
        lines = sol["lineas"]
        cw = d.CONTENT_W - 0.6
        expl = f"Por qué funciona: {sol['explicacion']}"
        eh = max(0.55, len(d.wrap_lines(expl, 14.0, d.CONTENT_W - 1.0, d.FONT["medium"])) * d.line_height_in(14.0) + 0.24)
        avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0)
        size = code_h = pitch = None
        for sz in (14.0, 13.0, 12.0, 11.0, 10.0):
            if not all(d.text_width_in(ln, sz, d.FONT["mono"]) <= cw for ln in lines):
                continue
            p_ = sz * TERMINAL_STEP_PITCH / 72
            h_ = 0.55 + len(lines) * p_ + 0.18
            if h_ + 0.18 + eh <= avail + 1e-6:
                size, pitch, code_h = sz, p_, h_
                break
        if size is None:
            raise ValueError(f"La solución de '{who}' no cabe: usa menos líneas, líneas más cortas o una explicación más corta")
        extra = min(0.2, (avail - code_h - 0.18 - eh) * 0.5)
        code_h += extra
        card = _dark_card(slide, d.X0, d.Y_BODY, d.CONTENT_W, code_h, "Solución", "Terminal")
        paras = [[(ln or " ", d.C["text_inverse"])] for ln in lines]
        code = _mono_box(slide, d.X0 + 0.3, d.Y_BODY + 0.55, cw, len(lines) * pitch, paras, size, "Terminal code solution")
        _after(deck, slide, [*card, code], "fade")
        _after(deck, slide, band(slide, d.Y_BODY + code_h + 0.18, eh, expl, 14.0, "green", "check_circle"), "wipe_right")
        _key_band(deck, slide, lam)
        return

    band_h = 0.0  # the takeaway belongs to the solution slide
    hints = lam["pistas"]
    count = len(hints)
    gap = 0.2
    hw = (d.CONTENT_W - gap * (count - 1)) / count
    tw = hw - 0.4
    task, crit = lam["tarea"].strip(), lam["criterio"].strip()
    mins = lam.get("minutos")
    pill_c = d.pill_width("Criterio", 11.0, pad=0.14)
    th = len(d.wrap_lines(task, 15.0, d.CONTENT_W - 0.5, d.FONT["medium"])) * d.line_height_in(15.0)
    ch = len(d.wrap_lines(crit, 13.0, d.CONTENT_W - 0.5 - pill_c - 0.12)) * d.line_height_in(13.0)
    task_h = 0.14 + 0.28 + 0.08 + th + 0.12 + max(ch, 0.28) + 0.14
    hint_need = max(0.46 + len(d.wrap_lines(h, 15.0, tw)) * d.line_height_in(15.0) + 0.16 for h in hints)
    avail = BOTTOM - d.Y_BODY - (band_h + 0.14 if band_h else 0.0)
    if task_h + 0.2 + hint_need > avail + 1e-6:
        raise ValueError(f"La lámina '{who}' no cabe: acorta la tarea, el criterio o las pistas")
    hint_h = hint_need
    y0 = d.Y_BODY + (avail - task_h - 0.2 - hint_h) / 2
    base: list[Any] = [d.rect(slide, d.X0, y0, d.CONTENT_W, task_h, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.5, radius=0.14, label="Hint task card")]
    base.append(d.pill(slide, d.X0 + 0.2, y0 + 0.14, "Tarea", d.C["bg_content"], d.C["text_blue"], d.C["blue"], 1.0, size=11.0, h=0.28, w=d.pill_width("Tarea", 11.0, pad=0.14), label_name="Tile badge"))
    if mins:
        mtxt = f"{mins} min"
        mw = d.pill_width(mtxt, 11.0, pad=0.14) + 0.34
        base += deck.symbol(slide, "timer", d.X0 + d.CONTENT_W - 0.2 - mw, y0 + 0.14, 0.28, "blue", chip=False)
        base.append(d.pill(slide, d.X0 + d.CONTENT_W - 0.2 - mw + 0.32, y0 + 0.14, mtxt, d.C["bg_content"], d.C["text_primary"], d.C["border"], 1.0, size=11.0, h=0.28, w=mw - 0.32, label_name="Tile badge"))
    ty = y0 + 0.14 + 0.28 + 0.08
    base.append(_prose(slide, d.X0 + 0.25, ty, d.CONTENT_W - 0.5, th, task, 15.0, d.C["text_primary"], "medium", label="Hint task"))
    cy = ty + th + 0.12
    base.append(d.pill(slide, d.X0 + 0.25, cy, "Criterio", d.C["bg_content"], d.C["text_green"], d.C["green"], 1.0, size=11.0, h=0.28, w=pill_c, label_name="Tile badge"))
    base.append(_prose(slide, d.X0 + 0.25 + pill_c + 0.12, cy, d.CONTENT_W - 0.5 - pill_c - 0.12, max(ch, 0.28), crit, 13.0, d.C["text_secondary"], anchor=MSO_ANCHOR.MIDDLE, label="Hint criterion"))

    hy = y0 + task_h + 0.2
    labels: list[Any] = []
    faces: list[list[Any]] = []
    for k, h in enumerate(hints, 1):
        x = d.X0 + (k - 1) * (hw + gap)
        base.append(d.rect(slide, x, hy, hw, hint_h, line=d.C["border"], line_pt=1.25, radius=0.14, dash=True, label="Hint slot"))
        base += deck.symbol(slide, "lock", x + hw - 0.62, hy + (hint_h - 0.44) / 2 + 0.12, 0.44, "yellow")
        face: list[Any] = [d.rect(slide, x, hy, hw, hint_h, fill=d.tint(d.C["yellow"], 0.88), line=d.C["yellow"], line_pt=1.5, radius=0.14, label=f"Hint step {k}")]
        face.append(_prose(slide, x + 0.2, hy + 0.46, tw, hint_h - 0.5, h, 15.0, d.C["text_primary"], label=f"Hint text {k}"))
        faces.append(face)
        labels.append(d.pill(slide, x + 0.2, hy + 0.12, f"Pista {k}", d.C["bg_content"], d.C["text_primary"], d.C["yellow"], 1.25, size=11.0, h=0.28, w=d.pill_width(f"Pista {k}", 11.0, pad=0.14), label_name="Tile badge hint"))
    _after(deck, slide, [*base, *labels], "fade")
    for face in faces:
        _click(deck, slide, face, "fade")


MINI_FLOW_GAP = 0.32  # room between two cards of a small flow for a short arrow and its breathing space
MINI_FLOW_BREATH = 0.07
MINI_FLOW_WIDE_W = 8.0  # a flow wider than this is drawn as a horizontal pipeline
MINI_FLOW_WIDE_GAP = 0.42
MINI_FLOW_NODE_PAD = 0.14  # clear space under the last line of a wide node
MINI_FLOW_NARROW_PAD = 0.2


def _flow_spec(spec: Any) -> tuple[list[dict[str, Any]], str]:
    if isinstance(spec, dict):
        return spec.get("nodos") or [], str(spec.get("ejemplo", "")).strip()
    return spec or [], ""


def _wide_flow_node_h(nd: dict[str, Any], cw: float) -> float:
    """Height a wide flow node needs for its header and its note or branches."""
    ramas = (nd.get("ramas") or [])[:2]
    if ramas:
        rows = [max(0.46, len(d.wrap_lines(f"{rm['etiqueta']}: {rm['texto']}", 12.0, cw - 0.44)) * d.line_height_in(12.0) + 0.16) for rm in ramas]
        return 0.70 + max(rows) * len(rows) + 0.10 * (len(rows) - 1) + MINI_FLOW_NODE_PAD
    note = str(nd.get("nota", "")).strip()
    return 0.72 + (len(d.wrap_lines(note, 12.0, cw - 0.32)) * d.line_height_in(12.0) if note else 0.0) + MINI_FLOW_NODE_PAD


def mini_flow_height(spec: Any, w: float, h_max: float) -> float:
    """Height a small flow needs, at most h_max, so its cards hold their content instead of stretching over the body."""
    nodes, ejemplo = _flow_spec(spec)
    if w > MINI_FLOW_WIDE_W:
        cw = (w - 0.44 - MINI_FLOW_WIDE_GAP * (len(nodes) - 1)) / len(nodes)
        top = 0.72 if ejemplo else 0.20
        return min(h_max, top + max(_wide_flow_node_h(nd, cw) for nd in nodes) + 0.20)
    content = max(max(0.36, d.line_height_in(14) + (d.line_height_in(12) if nd.get("nota") else 0.0)) for nd in nodes)
    nh = max(0.6, content + 0.16)
    return min(h_max, 2 * MINI_FLOW_NARROW_PAD + nh * len(nodes) + MINI_FLOW_GAP * (len(nodes) - 1))


def _mini_flow(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: Any, who: str) -> list[Any]:
    """Flow diagram: narrow vertical steps (50/50) or wide horizontal pipeline with optional quote and branches."""
    nodes, ejemplo = _flow_spec(spec)
    if not 2 <= len(nodes) <= 4:
        raise ValueError(f"La lámina '{who}': 'visual.flujo' usa entre 2 y 4 nodos")
    if w > MINI_FLOW_WIDE_W:
        out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual flow panel")]
        cy = y + 0.20
        if ejemplo:
            out.append(d.rect(slide, x + 0.22, y + 0.16, w - 0.44, 0.44, fill=d.tint(d.C["blue"], 0.90), line=d.C["blue"], line_pt=1.0, radius=0.10, label="Visual flow example"))
            out += deck.symbol(slide, "chat", x + 0.34, y + 0.23, 0.30, "blue", chip=False)
            out.append(d.text(slide, x + 0.72, y + 0.16, w - 1.06, 0.44, ejemplo, 12.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Visual flow example text"))
            cy = y + 0.72
        ch = (y + h - 0.20) - cy
        gap = MINI_FLOW_WIDE_GAP
        cw = (w - 0.44 - gap * (len(nodes) - 1)) / len(nodes)
        for i, nd in enumerate(nodes):
            col = color_name(nd.get("color"), CHAPTER_COLORS[i % 4])
            nx = x + 0.22 + i * (cw + gap)
            out.append(d.rect(slide, nx, cy, cw, ch, fill=d.C["bg_content"], line=d.C[col], line_pt=1.25, radius=0.12, label=f"Visual flow node {i + 1}"))
            out.append(d.number_chip(slide, nx + 0.16, cy + 0.16, 0.32, str(i + 1), col, 11))
            if nd.get("icono"):
                out += deck.symbol(slide, nd["icono"], nx + cw - 0.48, cy + 0.15, 0.34, col)
            out.append(d.text(slide, nx + 0.56, cy + 0.16, cw - 1.12, 0.34, nd["texto"], 13.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual flow text {i + 1}"))
            out.append(d.line(slide, nx + 0.16, cy + 0.60, nx + cw - 0.16, cy + 0.60, d.C["border"], 0.75, label=f"Visual flow sep {i + 1}"))
            ramas = nd.get("ramas") or []
            if ramas:
                r_gap = 0.10
                rh = (ch - 0.84 - r_gap * (len(ramas) - 1)) / len(ramas)
                for r_idx, rm in enumerate(ramas[:2]):
                    rcol = color_name(rm.get("color"), CHAPTER_COLORS[(i + r_idx + 1) % 4])
                    ry = cy + 0.70 + r_idx * (rh + r_gap)
                    out.append(d.rect(slide, nx + 0.14, ry, cw - 0.28, rh, fill=d.tint(d.C[rcol], 0.90), line=d.C[rcol], line_pt=0.75, radius=0.08, label=f"Visual flow branch {i + 1}.{r_idx + 1}"))
                    out.append(d.text(slide, nx + 0.22, ry + 0.06, cw - 0.44, rh - 0.12, f"{rm['etiqueta']}: {rm['texto']}", 12.0, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual flow branch text {i + 1}.{r_idx + 1}"))
            elif nd.get("nota"):
                note = str(nd["nota"]).strip()
                out.append(d.text(slide, nx + 0.16, cy + 0.72, cw - 0.32, len(d.wrap_lines(note, 12.0, cw - 0.32)) * d.line_height_in(12.0), note, 12.0, d.C["text_secondary"], "regular", label=f"Visual flow note {i + 1}"))
            if i > 0:
                out.append(d.line(slide, nx - gap + 0.06, cy + ch / 2, nx - 0.06, cy + ch / 2, d.C["blue"], FLOW_LINE_PT, arrow=True, label=f"Visual flow arrow {i}"))
        return out
    pad = MINI_FLOW_NARROW_PAD
    nh = (h - 2 * pad - MINI_FLOW_GAP * (len(nodes) - 1)) / len(nodes)
    nx, nw = x + 0.4, w - 0.8
    tx, tw = nx + 0.75, nw - 0.95
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], radius=0.16, label="Visual flow panel")]
    for i, nd in enumerate(nodes):
        ny = y + pad + i * (nh + MINI_FLOW_GAP)
        col = color_name(nd.get("color"), CHAPTER_COLORS[i % 4])
        note = str(nd.get("nota", "")).strip()
        th, noh = d.line_height_in(14), d.line_height_in(12) if note else 0.0
        if any(d.text_width_in(t, sz, d.FONT[f]) > tw for t, sz, f in ((nd["texto"], 14, "semibold"), (note, 12, "regular")) if t) or th + noh > nh - 0.08:
            raise ValueError(f"La lámina '{who}': el nodo '{nd['texto']}' de 'visual.flujo' no cabe en una línea: acórtalo")
        top = ny + (nh - th - noh) / 2
        out.append(d.rect(slide, nx, ny, nw, nh, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label=f"Visual flow node {i + 1}"))
        out += deck.symbol(slide, nd["icono"], nx + 0.22, ny + (nh - 0.36) / 2, 0.36, col)
        out.append(d.text(slide, tx, top, tw, th, nd["texto"], 14, d.C["text_primary"], "semibold", wrap=False, label=f"Visual flow text {i + 1}"))
        if note:
            out.append(d.text(slide, tx, top + th, tw, noh, note, 12, d.C["text_secondary"], "regular", wrap=False, label=f"Visual flow note {i + 1}"))
        if i:
            ax = nx + nw / 2
            out.append(d.line(slide, ax, ny - MINI_FLOW_GAP + MINI_FLOW_BREATH, ax, ny - MINI_FLOW_BREATH, d.C["blue"], FLOW_LINE_PT, arrow=True, label=f"Visual flow arrow {i}"))
    return out


def _mini_tokens(slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Native vector token-splitting diagram, workbench breakdown and proportional context-window bar."""
    chips = [str(c) for c in (spec.get("chips") or []) if str(c).strip()]
    if not 2 <= len(chips) <= 10:
        raise ValueError(f"La lámina '{who}': 'visual.tokens.chips' usa entre 2 y 10 tokens")
    oracion = str(spec.get("oracion", "")).strip()
    cap = str(spec.get("capacidad", "")).strip() or "Ventana de contexto"
    mesa = [str(m) for m in (spec.get("mesa") or ["Prompt", "Adjuntos", "Historial", "Respuesta"]) if str(m).strip()]
    usados = spec.get("usados")
    total = spec.get("total")
    ratio = None
    if isinstance(usados, (int, float)) and isinstance(total, (int, float)) and total > 0:
        ratio = max(0.0, min(1.0, float(usados) / float(total)))
    nota_barra = str(spec.get("nota_barra", "")).strip() or ("< 0.01% usado" if (ratio is not None and ratio < 0.001) else "")
    out = [
        d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual tokens panel"),
        d.text(slide, x + 0.25, y + 0.14, w - 0.5, 0.22, "FRASE DE ENTRADA", 10.0, d.C["text_secondary"], "semibold", label="Visual tokens head"),
        d.rect(slide, x + 0.25, y + 0.38, w - 0.5, 0.42, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Visual tokens input"),
        d.text(slide, x + 0.38, y + 0.38, w - 0.76, 0.42, oracion, 12.5, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, label="Visual tokens phrase"),
        d.text(slide, x + 0.25, y + 0.88, w - 0.5, 0.22, f"SE DIVIDE EN {len(chips)} TOKENS", 10.0, d.C["text_secondary"], "semibold", label="Visual tokens split head"),
    ]
    cx, cy = x + 0.25, y + 1.14
    max_x = x + w - 0.25
    row_h = 0.34
    for idx, ch_txt in enumerate(chips):
        col = CHAPTER_COLORS[idx % 4]
        pw = min(max_x - x - 0.5, d.pill_width(ch_txt, 10.5, pad=0.14))
        if cx + pw > max_x:
            cx = x + 0.25
            cy += row_h
        out.append(d.pill(slide, cx, cy, ch_txt, d.C["bg_content"], d.C["text_primary"], d.C[col], 1.15, size=10.5, h=0.28, w=pw, label_name=f"Token chip {idx + 1}"))
        cx += pw + 0.08
    wb_y = cy + 0.40
    by = y + h - 0.68
    wb_h = by - wb_y - 0.12
    if wb_h >= 0.72 and mesa:
        out.append(d.rect(slide, x + 0.25, wb_y, w - 0.5, wb_h, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Visual tokens workbench"))
        out.append(d.text(slide, x + 0.38, wb_y + 0.08, w - 0.76, 0.22, "Mesa de trabajo (todo suma)", 10.0, d.C["text_secondary"], "semibold", label="Visual tokens bench head"))
        m_gap = 0.08
        mw = (w - 0.76 - m_gap * (len(mesa) - 1)) / len(mesa)
        my = wb_y + 0.36
        mh = min(0.32, wb_h - 0.44)
        for m_idx, m_lbl in enumerate(mesa[:4]):
            mcol = CHAPTER_COLORS[m_idx % 4]
            mx = x + 0.38 + m_idx * (mw + m_gap)
            out.append(d.pill(slide, mx, my, m_lbl, d.tint(d.C[mcol], 0.88), d.C["text_primary"], d.C[mcol], 1.0, size=9.5, h=mh, w=mw, label_name=f"Token desk {m_idx + 1}"))
    cap_w = (w - 0.5) * (0.64 if nota_barra else 1.0)
    out.append(d.text(slide, x + 0.25, by, cap_w, 0.22, cap, 10.0, d.C["text_secondary"], "semibold", wrap=False, label="Visual tokens cap"))
    if nota_barra:
        out.append(d.text(slide, x + 0.25 + cap_w, by, (w - 0.5) - cap_w, 0.22, nota_barra, 9.5, d.C["text_primary"], "semibold", PP_ALIGN.RIGHT, wrap=False, label="Visual tokens pct"))
    track_w = w - 0.5
    fill_w = max(0.18, track_w * ratio) if ratio is not None else 0.22
    out.append(d.rect(slide, x + 0.25, by + 0.26, track_w, 0.22, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.11, label="Visual tokens track"))
    out.append(d.rect(slide, x + 0.25, by + 0.26, min(track_w, fill_w), 0.22, fill=d.C["blue"], radius=0.11, label="Visual tokens fill"))
    return out


def _mini_vector_map(slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Two-step embedding diagram: Step A (text -> numeric vectors) and Step B (2D proximity map)."""
    close = [str(c) for c in (spec.get("cercanos") or []) if str(c).strip()]
    far = str(spec.get("lejano", "")).strip()
    if len(close) != 2 or not far:
        raise ValueError(f"La lámina '{who}': 'visual.mapa_vectorial' requiere exactamente 2 'cercanos' y 1 'lejano'")
    vecs = [str(v) for v in (spec.get("vectores") or ["[0.81, 0.24]", "[0.79, 0.26]", "[-0.40, 0.91]"])]
    if len(vecs) != 3:
        raise ValueError(f"La lámina '{who}': 'visual.mapa_vectorial.vectores' requiere exactamente 3 vectores")
    cerca_lbl = str(spec.get("etiqueta_cerca", "Distancia corta = mismo tema")).strip()
    lejos_lbl = str(spec.get("etiqueta_lejos", "Distancia larga = distinto")).strip()
    ax, ay, aw, ah = x + 0.20, y + 0.14, w - 0.40, 1.38
    bx, by, bw, bh = x + 0.20, y + 1.62, w - 0.40, h - 1.76
    cx, cy, cw, ch = bx + 0.14, by + 0.36, bw * 0.56, bh - 0.46
    c1w = min(cw - 0.58, d.pill_width(close[0], 10.5, pad=0.12))
    c2w = min(cw - 0.78, d.pill_width(close[1], 10.5, pad=0.12))
    fw = min(bw * 0.38, d.pill_width(far, 10.5, pad=0.12))
    g1x, g1y = cx + 0.18, cy + 0.46
    g2x, g2y = cx + 0.38, cy + 0.90
    rx_dot, ry_dot = bx + bw - 0.42, cy + 0.56
    out = [
        d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Vector map panel"),
        d.rect(slide, ax, ay, aw, ah, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Vector step A"),
        d.text(slide, ax + 0.16, ay + 0.08, aw - 0.32, 0.22, "Paso A: texto a números", 10.0, d.C["text_secondary"], "semibold", label="Vector step A head"),
    ]
    rows = [(close[0], vecs[0], "green"), (close[1], vecs[1], "green"), (far, vecs[2], "red")]
    for idx, (phrase, vec, col) in enumerate(rows):
        ry = ay + 0.36 + idx * 0.32
        out.append(d.rect(slide, ax + 0.16, ry + 0.08, 0.10, 0.10, fill=d.C[col], shape_type=MSO_SHAPE.OVAL, label=f"Vector dot {idx + 1}"))
        out.append(d.text(slide, ax + 0.34, ry, aw - 2.02, 0.26, phrase, 10.5, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Vector phrase {idx + 1}"))
        out.append(d.text(slide, ax + aw - 1.66, ry, 0.26, 0.26, "→", 11.0, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Vector arrow {idx + 1}"))
        out.append(d.text(slide, ax + aw - 1.38, ry, 1.22, 0.26, vec, 9.5, d.C["text_secondary"], "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Vector coords {idx + 1}"))
    out += [
        d.rect(slide, bx, by, bw, bh, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Vector step B"),
        d.text(slide, bx + 0.16, by + 0.08, bw - 0.32, 0.22, "Paso B: mapa de cercanía", 10.0, d.C["text_secondary"], "semibold", label="Vector step B head"),
        d.rect(slide, cx, cy, cw, ch, fill=d.tint(d.C["green"], 0.90), line=d.C["green"], line_pt=1.25, radius=0.12, dash=True, label="Vector cluster"),
        d.text(slide, cx + 0.12, cy + 0.07, cw - 0.24, 0.22, cerca_lbl, 9.5, d.C["text_green"], "semibold", wrap=False, label="Vector close label"),
        d.line(slide, g1x + 0.08, g1y + 0.08, g2x + 0.08, g2y + 0.08, d.C["green"], 2.0, label="Vector close edge"),
        d.rect(slide, g1x, g1y, 0.16, 0.16, fill=d.C["green"], shape_type=MSO_SHAPE.OVAL, label="Vector close dot 1"),
        d.rect(slide, g2x, g2y, 0.16, 0.16, fill=d.C["green"], shape_type=MSO_SHAPE.OVAL, label="Vector close dot 2"),
        d.pill(slide, g1x + 0.28, cy + 0.40, close[0], d.C["bg_content"], d.C["text_primary"], d.C["green"], 1.15, size=10.5, h=0.28, w=c1w, label_name="Vector close 1"),
        d.pill(slide, g2x + 0.28, cy + 0.84, close[1], d.C["bg_content"], d.C["text_primary"], d.C["green"], 1.15, size=10.5, h=0.28, w=c2w, label_name="Vector close 2"),
        d.text(slide, bx + bw - 1.98, cy + 0.07, 1.84, 0.22, lejos_lbl, 9.5, d.C["text_red"], "semibold", PP_ALIGN.RIGHT, wrap=False, label="Vector far label"),
        d.line(slide, cx + cw + 0.06, ry_dot + 0.08, rx_dot - 0.08, ry_dot + 0.08, d.C["border"], 1.25, dash=True, label="Vector far edge"),
        d.rect(slide, rx_dot, ry_dot, 0.16, 0.16, fill=d.C["red"], shape_type=MSO_SHAPE.OVAL, label="Vector far dot"),
        d.pill(slide, bx + bw - fw - 0.14, cy + 0.84, far, d.C["bg_content"], d.C["text_primary"], d.C["red"], 1.15, size=10.5, h=0.28, w=fw, label_name="Vector far 1"),
    ]
    return out


def _mini_grid(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: Any, who: str) -> list[Any]:
    """2x2 grid of non-sequential categories (supports optional top bar and full-width mode)."""
    if isinstance(spec, dict):
        items = spec.get("items") or []
        barra = str(spec.get("barra", "")).strip()
        icono_barra = str(spec.get("icono_barra", "image")).strip()
    else:
        items = spec or []
        barra = ""
        icono_barra = ""
    if not 2 <= len(items) <= 4:
        raise ValueError(f"La lámina '{who}': 'visual.cuadrante' usa entre 2 y 4 tarjetas")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual grid panel")]
    top_off = 0.0
    if barra:
        out.append(d.rect(slide, x + 0.20, y + 0.16, w - 0.40, 0.44, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.0, radius=0.10, label="Visual grid topbar"))
        out += deck.symbol(slide, icono_barra, x + 0.34, y + 0.23, 0.30, "blue", chip=False)
        out.append(d.text(slide, x + 0.72, y + 0.16, w - 1.04, 0.44, barra, 12.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Visual grid topbar text"))
        top_off = 0.56
    pad = 0.20 if w > 8.0 else 0.18
    gap = 0.22 if w > 8.0 else 0.16
    gy = y + top_off + pad
    gh = (y + h - pad) - gy
    cw = (w - 2 * pad - gap) / 2
    ch = (gh - gap) / 2
    title_sz = 14.5 if w > 8.0 else 12.0
    det_sz = 12.5 if w > 8.0 else 12.0
    ico_sz = 0.40 if w > 8.0 else 0.34
    for idx, it in enumerate(items):
        col = color_name(it.get("color"), CHAPTER_COLORS[idx % 4])
        cx = x + pad + (idx % 2) * (cw + gap)
        cy = gy + (idx // 2) * (ch + gap)
        out.append(d.rect(slide, cx, cy, cw, ch, fill=d.C["bg_content"], line=d.C[col] if w > 8.0 else d.C["border"], line_pt=1.25 if w > 8.0 else 1.0, radius=0.12, label=f"Visual grid card {idx + 1}"))
        out += deck.symbol(slide, it["icono"], cx + 0.18, cy + 0.16, ico_sz, col)
        tag = str(it.get("etiqueta", "")).strip()
        tw = cw - 0.86
        if tag:
            fill_t, fg_t = d.chip_colors(col, 9.5)
            pw = min(1.8, d.pill_width(tag, 9.5, pad=0.10))
            out.append(d.pill(slide, cx + cw - 0.18 - pw, cy + 0.20, tag, fill_t, fg_t, w=pw, h=0.26, size=9.5, label_name=f"Visual grid pill {idx + 1}"))
            tw -= pw + 0.10
        out.append(d.text(slide, cx + 0.66 if w > 8.0 else cx + 0.58, cy + 0.16, tw, ico_sz, it["titulo"], title_sz, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual grid title {idx + 1}"))
        out.append(d.text(slide, cx + 0.18, cy + (0.64 if w > 8.0 else 0.56), cw - 0.36, ch - (0.76 if w > 8.0 else 0.66), it["detalle"], det_sz, d.C["text_secondary"], "regular", label=f"Visual grid detail {idx + 1}"))
    return out


def _mini_columns(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: Any, who: str) -> list[Any]:
    """Two or three parallel vertical shelves inside a light panel (no vertical flow arrows)."""
    groups = spec.get("grupos") or []
    if not 2 <= len(groups) <= 3:
        raise ValueError(f"La lámina '{who}': 'visual.columnas.grupos' usa 2 o 3 grupos")
    head = str(spec.get("titulo", "")).strip()
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual columns panel")]
    if head and w <= 8.0:
        out.append(d.text(slide, x + 0.20, y + 0.14, w - 0.40, 0.24, head, 10.5, d.C["text_secondary"], "semibold", PP_ALIGN.CENTER, wrap=False, label="Visual columns head"))
    wide = w > 8.0
    cy = y + (0.20 if wide else (0.44 if head else 0.20))
    ch = (y + h - 0.20) - cy
    gap = 0.24 if wide else 0.14
    cw = (w - 0.40 - gap * (len(groups) - 1)) / len(groups)
    for idx, grp in enumerate(groups):
        col = color_name(grp.get("color"), CHAPTER_COLORS[idx % 4])
        cx = x + 0.20 + idx * (cw + gap)
        out.append(d.rect(slide, cx, cy, cw, ch, fill=d.C["bg_content"], line=d.C[col] if wide else d.C["border"], line_pt=1.25 if wide else 1.0, radius=0.12, label=f"Visual col card {idx + 1}"))
        if wide:
            out += deck.symbol(slide, grp["icono"], cx + 0.20, cy + 0.18, 0.42, col)
            out.append(d.text(slide, cx + 0.72, cy + 0.18, cw - 0.92, 0.42, grp["titulo"], 14.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual col title {idx + 1}"))
            out.append(d.line(slide, cx + 0.20, cy + 0.70, cx + cw - 0.20, cy + 0.70, d.C["border"], 1.0, label=f"Visual col sep {idx + 1}"))
            items = [str(it) for it in (grp.get("items") or []) if str(it).strip()][:4]
            px, py_c = cx + 0.20, cy + 0.84
            for j, it in enumerate(items):
                pw = min(cw - 0.40, d.pill_width(it, 10.5, pad=0.12))
                if px + pw > cx + cw - 0.20:
                    px = cx + 0.20
                    py_c += 0.36
                out.append(d.pill(slide, px, py_c, it, d.tint(d.C[col], 0.90), d.C["text_primary"], d.C[col], 0.75, size=10.5, h=0.30, w=pw, label_name=f"Visual col pill {idx + 1}.{j + 1}"))
                px += pw + 0.10
            det = str(grp.get("detalle", "")).strip()
            if det:
                dy = max(cy + 1.66, py_c + 0.44)
                out.append(d.text(slide, cx + 0.20, dy, cw - 0.40, cy + ch - dy - 0.16, det, 12.5, d.C["text_secondary"], "regular", label=f"Visual col det {idx + 1}"))
        else:
            out += deck.symbol(slide, grp["icono"], cx + cw / 2 - 0.19, cy + 0.14, 0.38, col)
            out.append(d.text(slide, cx + 0.08, cy + 0.58, cw - 0.16, 0.26, grp["titulo"], 12.0, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, wrap=False, label=f"Visual col title {idx + 1}"))
            out.append(d.line(slide, cx + 0.16, cy + 0.90, cx + cw - 0.16, cy + 0.90, d.C["border"], 1.0, label=f"Visual col sep {idx + 1}"))
            items = [str(it) for it in (grp.get("items") or []) if str(it).strip()][:4]
            if items:
                slot_h = min(0.48, (ch - 1.04) / len(items))
                for j, it in enumerate(items):
                    iy = cy + 0.98 + j * slot_h
                    box_h = slot_h - 0.08
                    out.append(d.rect(slide, cx + 0.12, iy, cw - 0.24, box_h, fill=d.tint(d.C[col], 0.90), line=d.C[col], line_pt=0.75, radius=0.08, label=f"Visual col item {idx + 1}.{j + 1}"))
                    out.append(d.text(slide, cx + 0.16, iy, cw - 0.32, box_h, it, 9.5, d.C["text_primary"], "medium", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.05, label=f"Visual col text {idx + 1}.{j + 1}"))
    return out


def _mini_ladder(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Stepped model-tier chart plus optional dedicated media card."""
    levels = spec.get("niveles") or []
    if not 2 <= len(levels) <= 4:
        raise ValueError(f"La lámina '{who}': 'visual.escalera.niveles' usa entre 2 y 4 niveles")
    extra = spec.get("extra")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual ladder panel")]
    if w > 8.0:
        lw = (w - 0.58) * (0.68 if extra else 1.0)
        gap = 0.18
        rh = (h - 0.40 - gap * (len(levels) - 1)) / len(levels)
        min_w, max_w = lw * 0.74, lw
        for idx, lv in enumerate(levels):
            col = color_name(lv.get("color"), CHAPTER_COLORS[idx % 4])
            frac = idx / max(1, len(levels) - 1)
            bw = min_w + (max_w - min_w) * frac
            ry = y + 0.20 + idx * (rh + gap)
            out.append(d.rect(slide, x + 0.20, ry, bw, rh, fill=d.C["bg_content"], line=d.C[col], line_pt=1.5, radius=0.12, label=f"Visual ladder step {idx + 1}"))
            fill, fg = d.chip_colors(col, 11.5)
            pw = min(1.55, max(1.05, d.pill_width(lv["titulo"], 11.5, pad=0.14)))
            out.append(d.pill(slide, x + 0.36, ry + (rh - 0.34) / 2, lv["titulo"], fill, fg, w=pw, h=0.34, size=11.5, label_name=f"Visual ladder pill {idx + 1}"))
            out.append(d.text(slide, x + 0.52 + pw, ry + 0.08, bw - pw - 0.68, rh - 0.16, lv["sub"], 12.5, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual ladder sub {idx + 1}"))
        if extra:
            ex = x + 0.20 + lw + 0.18
            ew = (x + w - 0.20) - ex
            eh = h - 0.40
            out.append(d.rect(slide, ex, y + 0.20, ew, eh, fill=d.C["bg_content"], line=d.C["red"], line_pt=1.5, radius=0.12, label="Visual ladder extra"))
            out += deck.symbol(slide, extra.get("icono", "play_circle"), ex + 0.20, y + 0.38, 0.44, "red")
            out.append(d.text(slide, ex + 0.74, y + 0.38, ew - 0.92, 0.44, extra["titulo"], 14.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label="Visual ladder extra title"))
            out.append(d.line(slide, ex + 0.20, y + 0.96, ex + ew - 0.20, y + 0.96, d.C["border"], 1.0, label="Visual ladder divider"))
            out.append(d.text(slide, ex + 0.20, y + 1.12, ew - 0.40, eh - 1.28, extra["detalle"], 12.5, d.C["text_secondary"], "regular", label="Visual ladder extra detail"))
        return out
    top_h = h - (1.08 if extra else 0.36)
    gap = 0.12
    rh = (top_h - 0.18 - gap * (len(levels) - 1)) / len(levels)
    min_w = (w - 0.40) * 0.68
    max_w = w - 0.40
    for idx, lv in enumerate(levels):
        col = color_name(lv.get("color"), CHAPTER_COLORS[idx % 4])
        frac = idx / max(1, len(levels) - 1)
        bw = min_w + (max_w - min_w) * frac
        ry = y + 0.18 + idx * (rh + gap)
        out.append(d.rect(slide, x + 0.20, ry, bw, rh, fill=d.C["bg_content"], line=d.C[col], line_pt=1.25, radius=0.10, label=f"Visual ladder step {idx + 1}"))
        fill, fg = d.chip_colors(col, 10.5)
        pw = min(1.15, max(0.82, d.pill_width(lv["titulo"], 10.5, pad=0.10)))
        out.append(d.pill(slide, x + 0.32, ry + (rh - 0.30) / 2, lv["titulo"], fill, fg, w=pw, h=0.30, size=10.5, label_name=f"Visual ladder pill {idx + 1}"))
        out.append(d.text(slide, x + 0.40 + pw, ry, bw - pw - 0.28, rh, lv["sub"], 10.5, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual ladder sub {idx + 1}"))
    if extra:
        ey = y + h - 0.96
        out.append(d.line(slide, x + 0.24, ey - 0.10, x + w - 0.24, ey - 0.10, d.C["border"], 1.0, dash=True, label="Visual ladder divider"))
        out.append(d.rect(slide, x + 0.20, ey, w - 0.40, 0.76, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.10, label="Visual ladder extra"))
        out += deck.symbol(slide, extra.get("icono", "play_circle"), x + 0.34, ey + 0.20, 0.36, "red")
        out.append(d.text(slide, x + 0.80, ey + 0.10, w - 1.12, 0.24, extra["titulo"], 12.0, d.C["text_primary"], "semibold", wrap=False, label="Visual ladder extra title"))
        out.append(d.text(slide, x + 0.80, ey + 0.36, w - 1.12, 0.30, extra["detalle"], 12.0, d.C["text_secondary"], "regular", wrap=False, label="Visual ladder extra detail"))
    return out


def _mini_before_after(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Two comparison/transition cards (stacked in 50/50 or side-by-side at full width)."""
    antes = spec.get("antes")
    ahora = spec.get("ahora")
    if not isinstance(antes, dict) or not isinstance(ahora, dict):
        raise ValueError(f"La lámina '{who}': 'visual.antes_ahora' requiere 'antes' y 'ahora'")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual transition panel")]
    if w > 8.0:
        gap = 0.62
        cw = (w - 0.44 - gap) / 2
        ch = h - 0.40
        cy = y + 0.20
        for idx, (card, def_col) in enumerate(((antes, "yellow"), (ahora, "green"))):
            col = color_name(card.get("color"), def_col)
            cx = x + 0.22 + idx * (cw + gap)
            out.append(d.rect(slide, cx, cy, cw, ch, fill=d.C["bg_content"], line=d.C[col], line_pt=1.5, radius=0.12, label=f"Visual state {idx + 1}"))
            out += deck.symbol(slide, card.get("icono", "info"), cx + 0.24, cy + 0.22, 0.42, col)
            fill, fg = d.chip_colors(col, 10.5)
            pw = min(cw - 1.10, d.pill_width(card["etiqueta"], 10.5, pad=0.14))
            out.append(d.pill(slide, cx + 0.78, cy + 0.27, card["etiqueta"], fill, fg, w=pw, h=0.30, size=10.5, label_name=f"Visual state pill {idx + 1}"))
            out.append(d.text(slide, cx + 0.24, cy + 0.76, cw - 0.48, 0.38, card["titulo"], 15.0, d.C["text_primary"], "semibold", wrap=False, label=f"Visual state title {idx + 1}"))
            nota_card = str(card.get("nota", "")).strip()
            det_h = (ch - 1.96) if nota_card else (ch - 1.32)
            out.append(d.text(slide, cx + 0.24, cy + 1.18, cw - 0.48, det_h, card["detalle"], 12.5, d.C["text_secondary"], "regular", label=f"Visual state detail {idx + 1}"))
            if nota_card:
                out.append(d.rect(slide, cx + 0.24, cy + ch - 0.68, cw - 0.48, 0.46, fill=d.tint(d.C[col], 0.90), line=d.C[col], line_pt=0.75, radius=0.08, label=f"Visual state notebox {idx + 1}"))
                out.append(d.text(slide, cx + 0.36, cy + ch - 0.68, cw - 0.72, 0.46, nota_card, 12.0, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual state note {idx + 1}"))
        conn = str(spec.get("conector", "arrow")).strip().lower()
        mid_x = x + w / 2
        mid_y = cy + ch / 2
        if conn == "vs.":
            out.append(d.rect(slide, mid_x - 0.24, mid_y - 0.24, 0.48, 0.48, fill=d.C["bg_cover"], shape_type=MSO_SHAPE.OVAL, label="Visual transition vs"))
            out.append(d.text(slide, mid_x - 0.24, mid_y - 0.24, 0.48, 0.48, "vs.", 12.0, d.C["text_inverse"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Visual transition vstext"))
        else:
            out.append(d.line(slide, x + 0.22 + cw + 0.08, mid_y, x + 0.22 + cw + gap - 0.08, mid_y, d.C["blue"], 2.25, arrow=True, label="Visual transition arrow"))
        return out
    gap = 0.36
    ch = (h - 0.36 - gap) / 2
    for idx, (card, def_col) in enumerate(((antes, "yellow"), (ahora, "green"))):
        col = color_name(card.get("color"), def_col)
        cy = y + 0.18 + idx * (ch + gap)
        out.append(d.rect(slide, x + 0.20, cy, w - 0.40, ch, fill=d.C["bg_content"], line=d.C[col], line_pt=1.25, radius=0.12, label=f"Visual state {idx + 1}"))
        out += deck.symbol(slide, card.get("icono", "info"), x + 0.36, cy + 0.16, 0.34, col)
        fill, fg = d.chip_colors(col, 9.5)
        pw = min(w - 1.10, d.pill_width(card["etiqueta"], 9.5, pad=0.12))
        out.append(d.pill(slide, x + 0.80, cy + 0.19, card["etiqueta"], fill, fg, w=pw, h=0.26, size=9.5, label_name=f"Visual state pill {idx + 1}"))
        out.append(d.text(slide, x + 0.36, cy + 0.58, w - 0.72, 0.28, card["titulo"], 12.5, d.C["text_primary"], "semibold", wrap=False, label=f"Visual state title {idx + 1}"))
        out.append(d.text(slide, x + 0.36, cy + 0.86, w - 0.72, ch - 0.94, card["detalle"], 12.0, d.C["text_secondary"], "regular", label=f"Visual state detail {idx + 1}"))
    ax = x + w / 2
    out.append(d.line(slide, ax, y + 0.18 + ch + 0.06, ax, y + 0.18 + ch + gap - 0.06, d.C["blue"], FLOW_LINE_PT, arrow=True, label="Visual transition arrow"))
    return out


def _mini_routes(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Two side-by-side source routes converging into one unified destination card."""
    routes = spec.get("rutas") or []
    dest = spec.get("destino") or {}
    if len(routes) != 2 or not dest.get("codigo"):
        raise ValueError(f"La lámina '{who}': 'visual.rutas' requiere 2 'rutas' y 'destino.codigo'")
    wide = w > 8.0
    gap = 0.28 if wide else 0.16
    rw = (w - 0.44 - gap) / 2 if wide else (w - 0.40 - gap) / 2
    rh = 1.46 if wide else 1.62
    ry = y + 0.18
    dy = ry + rh + (0.34 if wide else 0.36)
    dh = (y + h - 0.18) - dy
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual routes panel")]
    for idx, rt in enumerate(routes):
        col = color_name(rt.get("color"), CHAPTER_COLORS[idx % 4])
        rx = x + (0.22 if wide else 0.20) + idx * (rw + gap)
        out.append(d.rect(slide, rx, ry, rw, rh, fill=d.C["bg_content"], line=d.C[col] if wide else d.C["border"], line_pt=1.25 if wide else 1.0, radius=0.12, label=f"Visual route {idx + 1}"))
        out += deck.symbol(slide, rt["icono"], rx + 0.20 if wide else rx + 0.16, ry + 0.16, 0.38 if wide else 0.34, col)
        if wide:
            out.append(d.text(slide, rx + 0.68, ry + 0.16, rw - 0.88, 0.38, rt["titulo"], 14.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual route title {idx + 1}"))
            out.append(d.text(slide, rx + 0.20, ry + 0.64, rw - 0.40, rh - 0.74, rt["detalle"], 12.5, d.C["text_secondary"], "regular", label=f"Visual route detail {idx + 1}"))
        else:
            out.append(d.text(slide, rx + 0.16, ry + 0.52, rw - 0.32, 0.28, rt["titulo"], 12.0, d.C["text_primary"], "semibold", wrap=False, label=f"Visual route title {idx + 1}"))
            out.append(d.text(slide, rx + 0.16, ry + 0.82, rw - 0.32, rh - 0.90, rt["detalle"], 12.0, d.C["text_secondary"], "regular", label=f"Visual route detail {idx + 1}"))
        ax = rx + rw / 2
        out.append(d.line(slide, ax, ry + rh + 0.05, ax, dy - 0.05, d.C[col], FLOW_LINE_PT, arrow=True, label=f"Visual route arrow {idx + 1}"))
    px_d = 0.22 if wide else 0.20
    code_w = min(4.6, w - 0.88) if wide else (w - 0.88)
    out += [
        d.rect(slide, x + px_d, dy, w - 2 * px_d, dh, fill=d.tint(d.C["green"], 0.90), line=d.C["green"], line_pt=1.5 if wide else 1.25, radius=0.12, label="Visual route target"),
        d.text(slide, x + 0.32, dy + 0.08, w - 0.64, 0.24, str(dest.get("titulo", "Mismo código")).strip(), 11.5 if wide else 10.0, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, wrap=False, label="Visual route target head"),
        d.rect(slide, x + (w - code_w) / 2, dy + 0.36, code_w, 0.36, fill=d.C["bg_content"], line=d.C["green"], line_pt=0.75, radius=0.08, label="Visual route code box"),
        d.text(slide, x + (w - code_w) / 2 + 0.08, dy + 0.36, code_w - 0.16, 0.36, dest["codigo"], 12.0 if wide else 11.0, d.C["text_primary"], "mono", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Visual route code"),
        d.text(slide, x + 0.32, dy + 0.76, w - 0.64, dh - 0.82, str(dest.get("nota", "")), 12.5 if wide else 12.0, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, label="Visual route target note"),
    ]
    return out


def _mini_probability(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Three-stage full-width LLM token probability prediction diagram."""
    ent = spec.get("entrada") or {}
    mot = spec.get("motor") or {}
    sal = spec.get("salida") or {}
    opts = mot.get("opciones") or []
    if not ent.get("texto") or len(opts) < 2 or not sal.get("texto"):
        raise ValueError(f"La lámina '{who}': 'visual.probabilidad' requiere 'entrada', 'motor.opciones' y 'salida'")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual prob panel")]
    gap = 0.40
    avail = w - 0.44 - 2 * gap
    w1, w2, w3 = avail * 0.29, avail * 0.42, avail * 0.29
    xs = (x + 0.22, x + 0.22 + w1 + gap, x + 0.22 + w1 + w2 + 2 * gap)
    ws = (w1, w2, w3)
    cy, ch = y + 0.20, h - 0.40

    # Card 1: Input prompt
    out.append(d.rect(slide, xs[0], cy, w1, ch, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.25, radius=0.12, label="Visual prob card 1"))
    out += deck.symbol(slide, ent.get("icono", "person"), xs[0] + 0.18, cy + 0.18, 0.36, "blue")
    f1, fg1 = d.chip_colors("blue", 10.5)
    out.append(d.pill(slide, xs[0] + 0.62, cy + 0.21, "1. Tu prompt", f1, fg1, w=min(w1 - 0.80, d.pill_width("1. Tu prompt", 10.5, pad=0.12)), h=0.28, size=10.5, label_name="Visual prob pill 1"))
    out.append(d.rect(slide, xs[0] + 0.18, cy + 0.72, w1 - 0.36, 0.82, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Visual prob in box"))
    out.append(d.text(slide, xs[0] + 0.28, cy + 0.72, w1 - 0.56, 0.82, ent["texto"], 13.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label="Visual prob in text"))
    out.append(d.text(slide, xs[0] + 0.18, cy + 1.68, w1 - 0.36, ch - 1.80, ent.get("detalle", ""), 12.0, d.C["text_secondary"], "regular", label="Visual prob in det"))

    # Card 2: Probability calculation bars
    out.append(d.rect(slide, xs[1], cy, w2, ch, fill=d.C["bg_content"], line=d.C["green"], line_pt=1.25, radius=0.12, label="Visual prob card 2"))
    out += deck.symbol(slide, mot.get("icono", "psychology"), xs[1] + 0.18, cy + 0.18, 0.36, "green")
    f2, fg2 = d.chip_colors("green", 10.5)
    out.append(d.pill(slide, xs[1] + 0.62, cy + 0.21, "2. Calcula probabilidades", f2, fg2, w=min(w2 - 0.80, d.pill_width("2. Calcula probabilidades", 10.5, pad=0.12)), h=0.28, size=10.5, label_name="Visual prob pill 2"))
    lbl_w = 1.12
    pct_w = 0.56
    track_w = w2 - 0.44 - lbl_w - pct_w - 0.16
    for idx, op in enumerate(opts[:3]):
        ry = cy + 0.72 + idx * 0.42
        col = color_name(op.get("color"), CHAPTER_COLORS[idx % 4])
        pct = max(1, min(100, int(op["pct"])))
        out.append(d.text(slide, xs[1] + 0.20, ry, lbl_w, 0.30, op["texto"], 12.0, d.C["text_primary"], "semibold" if idx == 0 else "regular", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual prob opt {idx + 1}"))
        tx = xs[1] + 0.20 + lbl_w + 0.08
        out.append(d.rect(slide, tx, ry + 0.06, track_w, 0.18, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.09, label=f"Visual prob track {idx + 1}"))
        fw = max(0.14, track_w * (pct / 100.0))
        out.append(d.rect(slide, tx, ry + 0.06, min(track_w, fw), 0.18, fill=d.C[col], radius=0.09, label=f"Visual prob fill {idx + 1}"))
        out.append(d.text(slide, tx + track_w + 0.06, ry, pct_w, 0.30, f"{pct}%", 11.5, d.C["text_primary"], "mono", PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual prob pct {idx + 1}"))
    out.append(d.text(slide, xs[1] + 0.20, cy + 2.02, w2 - 0.40, ch - 2.12, mot.get("detalle", ""), 12.0, d.C["text_secondary"], "regular", label="Visual prob mot det"))

    # Card 3: Output word by word
    out.append(d.rect(slide, xs[2], cy, w3, ch, fill=d.C["bg_content"], line=d.C["yellow"], line_pt=1.25, radius=0.12, label="Visual prob card 3"))
    out += deck.symbol(slide, sal.get("icono", "auto_awesome"), xs[2] + 0.18, cy + 0.18, 0.36, "yellow")
    f3, fg3 = d.chip_colors("yellow", 10.5)
    out.append(d.pill(slide, xs[2] + 0.62, cy + 0.21, "3. Redacta la respuesta", f3, fg3, w=min(w3 - 0.80, d.pill_width("3. Redacta la respuesta", 10.5, pad=0.12)), h=0.28, size=10.5, label_name="Visual prob pill 3"))
    out.append(d.rect(slide, xs[2] + 0.18, cy + 0.72, w3 - 0.36, 0.82, fill=d.tint(d.C["green"], 0.90), line=d.C["green"], line_pt=1.0, radius=0.10, label="Visual prob out box"))
    out.append(d.text(slide, xs[2] + 0.28, cy + 0.72, w3 - 0.56, 0.82, sal["texto"], 13.5, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label="Visual prob out text"))
    out.append(d.text(slide, xs[2] + 0.18, cy + 1.68, w3 - 0.36, ch - 1.80, sal.get("detalle", ""), 12.0, d.C["text_secondary"], "regular", label="Visual prob out det"))

    for i in range(2):
        ax1 = xs[i] + ws[i] + 0.06
        ax2 = xs[i + 1] - 0.06
        out.append(d.line(slide, ax1, cy + ch / 2, ax2, cy + ch / 2, d.C["blue"], 2.25, arrow=True, label=f"Visual prob arrow {i + 1}"))
    return out


def _mini_turns(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Full-width Turn 1 vs Turn 2 scene showing stateless calls and context growth."""
    t1 = spec.get("turno1") or {}
    t2 = spec.get("turno2") or {}
    if not t1.get("envia") or not t2.get("envia"):
        raise ValueError(f"La lámina '{who}': 'visual.turnos' requiere 'turno1' y 'turno2'")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual turns panel")]
    gap = 0.52
    cw = (w - 0.44 - gap) / 2
    ch = h - 0.40
    cy = y + 0.20
    for idx, (turn, col) in enumerate(((t1, "blue"), (t2, "green"))):
        cx = x + 0.22 + idx * (cw + gap)
        out.append(d.rect(slide, cx, cy, cw, ch, fill=d.C["bg_content"], line=d.C[col], line_pt=1.5, radius=0.12, label=f"Visual turn card {idx + 1}"))
        out += deck.symbol(slide, turn.get("icono", "chat"), cx + 0.20, cy + 0.18, 0.38, col)
        fill, fg = d.chip_colors(col, 10.5)
        out.append(d.pill(slide, cx + 0.66, cy + 0.22, turn["titulo"], fill, fg, w=min(cw - 2.30, d.pill_width(turn["titulo"], 10.5, pad=0.12)), h=0.28, size=10.5, label_name=f"Visual turn pill {idx + 1}"))
        tag = str(turn.get("etiqueta", "")).strip()
        if tag:
            tcol = "red" if idx == 0 else "yellow"
            tf_c, tfg = d.chip_colors(tcol, 9.5)
            tw = min(1.55, d.pill_width(tag, 9.5, pad=0.10))
            out.append(d.pill(slide, cx + cw - 0.20 - tw, cy + 0.22, tag, tf_c, tfg, w=tw, h=0.26, size=9.5, label_name=f"Visual turn tag {idx + 1}"))
        out.append(d.text(slide, cx + 0.20, cy + 0.66, cw - 0.40, 0.24, "Tu app envía a Gemini:", 11.0, d.C["text_secondary"], "semibold", wrap=False, label=f"Visual turn sendhead {idx + 1}"))
        items = list(turn["envia"])
        i_gap = 0.10
        iw = (cw - 0.40 - i_gap * (len(items) - 1)) / len(items)
        for j, seg in enumerate(items):
            scol = CHAPTER_COLORS[(idx + j) % 4]
            sx = cx + 0.20 + j * (iw + i_gap)
            out.append(d.rect(slide, sx, cy + 0.94, iw, 0.62, fill=d.tint(d.C[scol], 0.90), line=d.C[scol], line_pt=1.0, radius=0.08, label=f"Visual turn item {idx + 1}.{j + 1}"))
            out.append(d.text(slide, sx + 0.06, cy + 0.96, iw - 0.12, 0.58, seg, 11.5, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, label=f"Visual turn itext {idx + 1}.{j + 1}"))
        out.append(d.rect(slide, cx + 0.20, cy + 1.72, cw - 0.40, ch - 1.88, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=0.75, radius=0.10, label=f"Visual turn resbox {idx + 1}"))
        out.append(d.text(slide, cx + 0.32, cy + 1.78, cw - 0.64, ch - 2.00, turn["resultado"], 12.0, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE, label=f"Visual turn result {idx + 1}"))
    out.append(d.line(slide, x + 0.22 + cw + 0.06, cy + ch / 2, x + 0.22 + cw + gap - 0.06, cy + ch / 2, d.C["blue"], 2.25, arrow=True, label="Visual turn arrow"))
    return out


def _mini_video_timeline(deck: Deck, slide: Any, x: float, y: float, w: float, h: float, spec: dict[str, Any], who: str) -> list[Any]:
    """Full-width Cloud Storage video timeline with timestamp marks and 3 Gemini output cards."""
    marcas = spec.get("marcas") or []
    salidas = spec.get("salidas") or []
    if not spec.get("fuente") or len(marcas) != 3 or len(salidas) != 3:
        raise ValueError(f"La lámina '{who}': 'visual.video_linea' requiere 'fuente', 3 'marcas' y 3 'salidas'")
    out = [d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Visual video panel")]
    bx, bw = x + 0.20, w - 0.40
    # Top source bar
    out.append(d.rect(slide, bx, y + 0.16, bw, 0.50, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.0, radius=0.10, label="Visual video topbar"))
    out += deck.symbol(slide, "cloud_upload", bx + 0.16, y + 0.24, 0.34, "blue", chip=False)
    out.append(d.text(slide, bx + 0.58, y + 0.16, bw - 0.78, 0.50, spec["fuente"], 12.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Visual video src"))
    # Middle timeline track
    ty, th = y + 0.76, 1.06
    out.append(d.rect(slide, bx, ty, bw, th, fill=d.C["bg_content"], line=d.C["border"], line_pt=0.75, radius=0.10, label="Visual video timeline"))
    ax0, ax1, ay = bx + 1.20, bx + bw - 1.20, ty + 0.34
    out.append(d.line(slide, ax0, ay, ax1, ay, d.C["blue"], 3.0, label="Visual video axis"))
    for idx, mc in enumerate(marcas):
        col = color_name(mc.get("color"), CHAPTER_COLORS[idx % 4])
        cx = ax0 + idx * (ax1 - ax0) / 2
        fill, fg = d.chip_colors(col, 10.5)
        out.append(d.pill(slide, cx - 0.48, ay - 0.16, mc["tiempo"], fill, fg, w=0.96, h=0.32, size=10.5, label_name=f"Visual video time {idx + 1}"))
        out.append(d.text(slide, cx - 1.40, ay + 0.24, 2.80, 0.34, mc["tema"], 12.0, d.C["text_primary"], "medium", PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual video mark {idx + 1}"))
    # Bottom 3 output cards
    sy = ty + th + 0.12
    sh = (y + h - 0.16) - sy
    sgap = 0.20
    sw = (bw - 2 * sgap) / 3
    for idx, sal in enumerate(salidas):
        col = color_name(sal.get("color"), CHAPTER_COLORS[idx % 4])
        sx = bx + idx * (sw + sgap)
        out.append(d.rect(slide, sx, sy, sw, sh, fill=d.C["bg_content"], line=d.C[col], line_pt=1.25, radius=0.12, label=f"Visual video card {idx + 1}"))
        out += deck.symbol(slide, sal["icono"], sx + 0.16, sy + 0.14, 0.36, col)
        out.append(d.text(slide, sx + 0.60, sy + 0.14, sw - 0.74, 0.36, sal["titulo"], 13.0, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label=f"Visual video otitle {idx + 1}"))
        out.append(d.text(slide, sx + 0.16, sy + 0.56, sw - 0.32, sh - 0.64, sal["detalle"], 12.0, d.C["text_secondary"], "regular", label=f"Visual video odet {idx + 1}"))
    return out


CONCEPT_STEP_MIN = 1.0  # height each step beside a visual needs
CONCEPT_BAND_GAP = 0.14
CONCEPT_BAND_H = 0.54


def _fitted_visual_h(vis: dict[str, Any], w: float, h_max: float) -> float | None:
    """Height of a visual drawn only as tall as its content (terminal, code file, small flow), or None for a visual that fills its area."""
    if vis.get("terminal") and not vis.get("imagen"):
        return terminal_height(vis["terminal"], w, h_max)
    if vis.get("codigo") and not vis.get("imagen"):
        return terminal_height(vis["codigo"], w, h_max)
    if vis.get("flujo") and not (vis.get("imagen") or vis.get("terminal") or vis.get("codigo")):
        return mini_flow_height(vis["flujo"], w, h_max)
    return None


def r_concept(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Learning layout: split visual + steps, or full-width visual when pasos is empty."""
    vis = lam.get("visual") or {}
    steps = lam.get("pasos") or []
    key = lam.get("hallazgo")
    full_width = len(steps) == 0
    left_w = d.CONTENT_W if full_width else d.CONTENT_W * 0.42
    vh = 3.5 if key else 4.15
    vx, vy = d.X0, d.Y_BODY
    fit = _fitted_visual_h(vis, left_w, vh)
    if fit is not None:
        vis_h = fit
        vh = min(vh, max(vis_h, len(steps) * CONCEPT_STEP_MIN))
        block = vh + (CONCEPT_BAND_GAP + CONCEPT_BAND_H if key else 0.0)
        vy = d.Y_BODY + max(0.0, (CARD_BOTTOM - d.Y_BODY - block) / 2)
        vis_y = vy + (vh - vis_h) / 2
    first: list[Any] = []
    if vis.get("imagen"):
        first = deck.photo(slide, vis["imagen"], vx, vy, left_w, vh, vis.get("ajuste", "cubrir"))
    elif vis.get("terminal"):
        first = terminal(slide, vx, vis_y, left_w, vis_h, vis["terminal"], vis.get("titulo", "Cloud Shell"))
    elif vis.get("codigo"):
        first = terminal(slide, vx, vis_y, left_w, vis_h, vis["codigo"], vis.get("archivo", "main.py"), prompt=False)
    elif vis.get("flujo"):
        first = _mini_flow(deck, slide, vx, vis_y, left_w, vis_h, vis["flujo"], lam.get("titular", ""))
    elif vis.get("cuadrante"):
        first = _mini_grid(deck, slide, vx, vy, left_w, vh, vis["cuadrante"], lam.get("titular", ""))
    elif vis.get("columnas"):
        first = _mini_columns(deck, slide, vx, vy, left_w, vh, vis["columnas"], lam.get("titular", ""))
    elif vis.get("escalera"):
        first = _mini_ladder(deck, slide, vx, vy, left_w, vh, vis["escalera"], lam.get("titular", ""))
    elif vis.get("antes_ahora"):
        first = _mini_before_after(deck, slide, vx, vy, left_w, vh, vis["antes_ahora"], lam.get("titular", ""))
    elif vis.get("rutas"):
        first = _mini_routes(deck, slide, vx, vy, left_w, vh, vis["rutas"], lam.get("titular", ""))
    elif vis.get("probabilidad"):
        first = _mini_probability(deck, slide, vx, vy, left_w, vh, vis["probabilidad"], lam.get("titular", ""))
    elif vis.get("turnos"):
        first = _mini_turns(deck, slide, vx, vy, left_w, vh, vis["turnos"], lam.get("titular", ""))
    elif vis.get("video_linea"):
        first = _mini_video_timeline(deck, slide, vx, vy, left_w, vh, vis["video_linea"], lam.get("titular", ""))
    elif vis.get("tokens"):
        first = _mini_tokens(slide, vx, vy, left_w, vh, vis["tokens"], lam.get("titular", ""))
    elif vis.get("mapa_vectorial"):
        first = _mini_vector_map(slide, vx, vy, left_w, vh, vis["mapa_vectorial"], lam.get("titular", ""))
    elif vis.get("icono"):
        first = [d.rect(slide, vx, vy, left_w, vh, fill=d.C["bg_architecture"], radius=0.16)]
        first += deck.symbol(slide, vis["icono"], vx + left_w / 2 - 0.9, vy + vh / 2 - 0.9, 1.8, color_name(vis.get("color"), "blue"))
    if first:
        deck.anim(slide, first, "dissolve")
    if steps:
        rx = d.X0 + left_w + 0.45
        rw = d.X1 - rx
        step_h = vh / len(steps)
        for i, st in enumerate(steps):
            y = vy + i * step_h
            col = color_name(st.get("color"), CHAPTER_COLORS[i % 4])
            if st.get("icono"):
                chip_shapes = deck.symbol(slide, st["icono"], rx, y + 0.02, 0.5, col)
            else:
                chip_shapes = [d.number_chip(slide, rx, y + 0.04, 0.46, str(i + 1), col, 14)]
            group = list(chip_shapes)
            if i < len(steps) - 1:
                group.append(d.line(slide, rx + 0.25, y + 0.58, rx + 0.25, y + step_h - 0.04, d.C["border"], 1.25, dash=True))
            group.append(d.text(slide, rx + 0.7, y + 0.02, rw - 0.80, 0.36, st["titulo"], 16, d.C["text_primary"], "semibold", label=f"Step {i + 1}"))
            group.append(d.text(slide, rx + 0.7, y + 0.4, rw - 0.80, step_h - 0.45, st.get("detalle", ""), 13, d.C["text_secondary"], "regular", markup=True))
            deck.anim(slide, chip_shapes, "zoom")
            deck.anim(slide, group[len(chip_shapes):], "wipe_right", follow=True)
    if key:
        deck.anim(slide, band(slide, vy + vh + CONCEPT_BAND_GAP, CONCEPT_BAND_H, f"Concepto clave: {key}", 14, "green", "lightbulb"), "fade")


ORIGIN_CARD_W = 3.3
ORIGIN_PHOTO_W = 3.0
ORIGIN_TEXT_W = d.X1 - (d.X0 + ORIGIN_CARD_W + 0.4)


def _origin_initials(name: str) -> str:
    words = [w for w in re.split(r"[\s.\-]+", name.strip()) if w[:1].isalpha()]
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[-1][0]).upper()


def _validate_origin(lam: dict[str, Any], where: str, photos: set[str]) -> None:
    for key in ("año", "nombre", "rol", "organizacion", "problema"):
        if not str(lam.get(key, "")).strip():
            raise ValueError(f"{where}: falta '{key}'")
    cases = lam.get("casos")
    if not isinstance(cases, list) or not 1 <= len(cases) <= 3 or any(not str(c).strip() for c in cases):
        raise ValueError(f"{where}: 'casos' necesita entre 1 y 3 textos cortos")
    if lam.get("imagen") and lam["imagen"] not in photos:
        raise ValueError(f"{where}: 'imagen' debe ser una foto registrada en assets/photos/manifest.json: '{lam['imagen']}'")
    if lam.get("imagen_pie") is not None:
        cap = str(lam["imagen_pie"]).strip()
        if not cap or not lam.get("imagen"):
            raise ValueError(f"{where}: 'imagen_pie' necesita un texto y una 'imagen'")
        if len(d.wrap_lines(cap, 12, ORIGIN_PHOTO_W)) > 2:
            raise ValueError(f"{where}: 'imagen_pie' no cabe en dos líneas bajo la foto: acórtalo")
    if lam.get("retrato") and lam["retrato"] not in photos:
        raise ValueError(f"{where}: 'retrato' debe ser una foto registrada en assets/photos/manifest.json: '{lam['retrato']}'")
    foco = lam.get("retrato_foco")
    if foco is not None:
        ok = isinstance(foco, dict) and all(isinstance(foco.get(k, 0.5), (int, float)) and not isinstance(foco.get(k, 0.5), bool) and 0 <= foco.get(k, 0.5) <= 1 for k in ("x", "y")) and set(foco) <= {"x", "y"}
        if not ok:
            raise ValueError(f"{where}: 'retrato_foco' es {{x, y}} con fracciones de 0 a 1")
    pie = str(lam.get("retrato_pie") or "").strip()
    if lam.get("retrato_pie") is not None and not pie:
        raise ValueError(f"{where}: 'retrato_pie' no puede estar vacío")
    if pie and d.text_width_in(pie, 11, d.FONT["regular"]) > ORIGIN_CARD_W - 0.5:
        raise ValueError(f"{where}: 'retrato_pie' no cabe en una línea bajo el retrato: acórtalo")
    text_w = ORIGIN_TEXT_W - (ORIGIN_PHOTO_W + 0.3 if lam.get("imagen") else 0)
    if len(d.wrap_lines(lam["problema"], 18, text_w, d.FONT["semibold"])) > 3:
        raise ValueError(f"{where}: el 'problema' no cabe en tres líneas: acórtalo")
    for c in cases:
        if len(d.wrap_lines(str(c), 14, text_w - 0.62)) > 2:
            raise ValueError(f"{where}: el caso '{c}' no cabe en dos líneas: acórtalo")
    inner = ORIGIN_CARD_W - 0.5
    if len(d.wrap_lines(lam["nombre"], 18, inner, d.FONT["semibold"])) > 2 or len(d.wrap_lines(lam["rol"], 13, inner)) > 2 or len(d.wrap_lines(lam["organizacion"], 12, inner)) > 2:
        raise ValueError(f"{where}: el nombre, el rol o la organización no caben en la tarjeta del retrato")
    if pie:
        used = 2.35 + 0.32 * len(d.wrap_lines(lam["nombre"], 18, inner, d.FONT["semibold"])) + 0.06 + d.line_height_in(13) * len(d.wrap_lines(lam["rol"], 13, inner)) + 0.04 + d.line_height_in(12) * len(d.wrap_lines(lam["organizacion"], 12, inner))
        if used > BOTTOM - d.Y_BODY - 0.1 - 0.82:
            raise ValueError(f"{where}: con 'retrato_pie' el nombre, el rol y la organización no caben sobre el año: acórtalos")


def _validate_mockup(lam: dict[str, Any], where: str) -> None:
    if not str(lam.get("ventana", "")).strip():
        raise ValueError(f"{where}: falta 'ventana' (el título de la barra)")
    menu = lam.get("menu") or []
    if not 2 <= len(menu) <= 6 or any(not str(m).strip() for m in menu):
        raise ValueError(f"{where}: 'menu' necesita entre 2 y 6 textos")
    panels = lam.get("paneles") or []
    if not 2 <= len(panels) <= 4:
        raise ValueError(f"{where}: usa entre 2 y 4 'paneles'")
    if any(not str(p.get("titulo", "")).strip() or not str(p.get("icono", "")).strip() for p in panels):
        raise ValueError(f"{where}: cada panel necesita 'titulo' e 'icono'")


def _clip(text: str, size: float, width: float, family: str, max_lines: int) -> str:
    """The text wrapped to at most `max_lines` lines, the last one cut with an ellipsis when more was left."""
    lines = d.wrap_lines(text, size, width, family)
    if len(lines) <= max_lines:
        return "\n".join(lines)
    last = lines[max_lines - 1] + " " + " ".join(lines[max_lines:])
    while last and d.text_width_in(last + "…", size, family) > width:
        last = last[:-1]
    return "\n".join(lines[:max_lines - 1] + [last.rstrip() + "…"])


def r_origin(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Who created a concept, when, which problem it solved and where it shows up, with a geometric portrait card."""
    tone = CHAPTER_COLORS[sum(map(ord, lam["nombre"])) % 4]
    x, y, w, h = d.X0, d.Y_BODY, ORIGIN_CARD_W, BOTTOM - d.Y_BODY - 0.1
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_architecture"], line=d.C["border"], line_pt=1.0, radius=0.16, label="Origin card")
    cx = x + w / 2
    up = 0.13 if lam.get("retrato_pie") else 0.0
    ring = d.rect(slide, cx - 0.95, y + 0.25 - up, 1.9, 1.9, line=d.C[tone], line_pt=2.0, shape_type=MSO_SHAPE.OVAL, label="Origin ring")
    if lam.get("retrato"):
        foco = lam.get("retrato_foco") or {}
        disc = deck.portrait(slide, lam["retrato"], cx - 0.78, y + 0.42 - up, 1.56, (float(foco.get("x", 0.5)), float(foco.get("y", 0.4))))
    else:
        fill, fg = d.chip_colors(tone, 40)
        disc = d.rect(slide, cx - 0.78, y + 0.42 - up, 1.56, 1.56, fill=fill, shape_type=MSO_SHAPE.OVAL, label="Origin portrait")
        d.shape_text(disc, _origin_initials(lam["nombre"]), 40, fg, "semibold", inset=0.0)
    inner = w - 0.5
    ty = y + 2.35
    pie = None
    if lam.get("retrato_pie"):
        pie = d.text(slide, x + 0.25, y + 2.06, inner, 0.24, str(lam["retrato_pie"]).strip(), 11, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, wrap=False, label="Origin portrait caption")
    n_lines = len(d.wrap_lines(lam["nombre"], 18, inner, d.FONT["semibold"]))
    name = d.text(slide, x + 0.25, ty, inner, 0.32 * n_lines, lam["nombre"], 18, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, label="Origin name")
    ty += 0.32 * n_lines + 0.06
    r_h = d.line_height_in(13) * len(d.wrap_lines(lam["rol"], 13, inner))
    role = d.text(slide, x + 0.25, ty, inner, r_h, lam["rol"], 13, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, label="Origin role")
    ty += r_h + 0.04
    o_h = d.line_height_in(12) * len(d.wrap_lines(lam["organizacion"], 12, inner))
    org = d.text(slide, x + 0.25, ty, inner, o_h, lam["organizacion"], 12, d.C["text_secondary"], "regular", PP_ALIGN.CENTER, label="Origin organization")
    year = d.text(slide, x + 0.25, y + h - 0.7, inner, 0.5, str(lam["año"]), 28, d.C["text_blue"], "mono", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.0, label="Origin year")
    rule = d.line(slide, x + 0.6, y + h - 0.78, x + w - 0.6, y + h - 0.78, d.C["border"], 1.0)
    _after(deck, slide, [card, ring, disc, pie, name, role, org, year, rule], "fade")

    tx = d.X0 + ORIGIN_CARD_W + 0.4
    tw = ORIGIN_TEXT_W - (ORIGIN_PHOTO_W + 0.3 if lam.get("imagen") else 0)
    label = d.text(slide, tx, y, tw, 0.3, "EL PROBLEMA", 12, d.C["text_secondary"], "semibold", label="Origin problem label")
    p_lines = len(d.wrap_lines(lam["problema"], 18, tw, d.FONT["semibold"]))
    problem = d.text(slide, tx, y + 0.34, tw, p_lines * d.line_height_in(18), lam["problema"], 18, d.C["text_primary"], "semibold", label="Origin problem")
    _after(deck, slide, [label, problem], "wipe_right")
    cy = y + 0.34 + 3 * d.line_height_in(18) + 0.35
    head = d.text(slide, tx, cy, tw, 0.3, "CASOS REALES", 12, d.C["text_secondary"], "semibold", label="Origin cases label")
    _after(deck, slide, [head], "fade")
    cy += 0.42
    for i, case in enumerate(lam["casos"], 1):
        chip = d.number_chip(slide, tx, cy + 0.04, 0.42, str(i), CHAPTER_COLORS[(i - 1) % 4], 14)
        t = d.text(slide, tx + 0.62, cy, tw - 0.62, 0.5, str(case), 14, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE, label=f"Origin case {i}")
        _click(deck, slide, [chip, t], "wipe_right")
        cy += 0.78
    if lam.get("imagen"):
        cap = str(lam.get("imagen_pie") or "").strip()
        cap_lines = d.wrap_lines(cap, 12, ORIGIN_PHOTO_W) if cap else []
        cap_h = len(cap_lines) * d.line_height_in(12) + 0.1 if cap else 0.0
        shots = deck.photo(slide, lam["imagen"], d.X1 - ORIGIN_PHOTO_W, y, ORIGIN_PHOTO_W, h - cap_h)
        if cap:
            shots.append(d.text(slide, d.X1 - ORIGIN_PHOTO_W, y + h - cap_h + 0.08, ORIGIN_PHOTO_W, cap_h - 0.08, cap, 12, d.C["text_secondary"], "regular", label="Origin photo caption"))
        _after(deck, slide, shots, "dissolve")
    deck.credit_box = slide


def r_mockup(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """A geometric mockup of a console or an app window, for when there is no real screenshot to show."""
    x, y, w, h = d.X0, d.Y_BODY, d.CONTENT_W, BOTTOM - d.Y_BODY - 0.1
    bar_h, side_w = 0.45, 2.55
    frame = d.rect(slide, x, y, w, h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.25, radius=0.14, label="Mockup window")
    bar = d.rect(slide, x, y, w, bar_h, fill=d.C["bg_current_state"], radius=0.14, label="Mockup title bar")
    bar_fix = d.rect(slide, x, y + bar_h - 0.14, w, 0.14, fill=d.C["bg_current_state"], label="Mockup title bar base")
    dots = [d.rect(slide, x + 0.22 + i * 0.24, y + bar_h / 2 - 0.07, 0.14, 0.14, fill=d.C[c], shape_type=MSO_SHAPE.OVAL, label=f"Mockup dot {i + 1}") for i, c in enumerate(("red", "yellow", "green"))]
    title = d.text(slide, x + 1.1, y, w - 1.4, bar_h, lam["ventana"], 13, d.C["text_primary"], "medium", anchor=MSO_ANCHOR.MIDDLE, wrap=False, label="Mockup title")
    side = d.rect(slide, x + 0.01, y + bar_h, side_w - 0.01, h - bar_h - 0.02, fill=d.C["bg_architecture"], label="Mockup sidebar")
    divider = d.line(slide, x + side_w, y + bar_h, x + side_w, y + h, d.C["border"], 1.0)
    items = []
    menu_w = side_w - 0.48
    for i, item in enumerate(lam["menu"]):
        iy = y + bar_h + 0.25 + i * 0.5
        if i == 0:
            items.append(d.rect(slide, x + 0.14, iy - 0.06, side_w - 0.28, 0.42, fill=d.tint(d.C["blue"], 0.86), radius=0.08, label="Mockup menu active"))
        msz = next((s for s in (13, 12.5, 12) if d.text_width_in(str(item), s, d.FONT["medium"]) <= menu_w), 12)
        items.append(d.text(slide, x + 0.24, iy, menu_w, 0.3, _clip(str(item), msz, menu_w, d.FONT["medium"], 1), msz, d.C["text_primary"], "semibold" if i == 0 else "medium", wrap=False, label=f"Mockup menu {i + 1}"))
    _after(deck, slide, [frame, bar, bar_fix, *dots, title, side, divider, *items], "fade")
    panels = lam["paneles"]
    gap = 0.25
    bx, bw = x + side_w + 0.3, w - side_w - 0.6
    pw = (bw - gap * (len(panels) - 1)) / len(panels)
    ph = h - bar_h - 0.6
    for i, p in enumerate(panels):
        px, py = bx + i * (pw + gap), y + bar_h + 0.3
        card = d.rect(slide, px, py, pw, ph, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.12, label=f"Mockup panel {i + 1}")
        icon = deck.symbol(slide, p["icono"], px + 0.25, py + 0.25, 0.6, CHAPTER_COLORS[i % 4])
        tw = pw - 0.5
        ls = next((s for s in (15, 14, 13, 12) if all(d.text_width_in(w, s, d.FONT["semibold"]) <= tw for w in str(p["titulo"]).split())), 12)
        label = d.text(slide, px + 0.25, py + 1.05, tw, 2 * d.line_height_in(15), _clip(str(p["titulo"]), ls, tw, d.FONT["semibold"], 2), ls, d.C["text_primary"], "semibold", label=f"Mockup label {i + 1}")
        group = [card, *icon, label]
        if p.get("detalle"):
            group.append(d.text(slide, px + 0.25, py + 1.1 + 2 * d.line_height_in(15) + 0.1, tw, 3 * d.line_height_in(12), _clip(str(p["detalle"]), 12, tw, d.FONT["regular"], 3), 12, d.C["text_secondary"], "regular", label=f"Mockup detail {i + 1}"))
        _click(deck, slide, group, "zoom")


def r_responsibility(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    cols = lam["columnas"]
    gap = 0.3
    col_w = (d.CONTENT_W - gap * (len(cols) - 1)) / len(cols)
    n_layers = max(len(c["capas_usuario"]) + len(c["capas_proveedor"]) for c in cols)
    lh = (3.15 - 0.08 * (n_layers - 1)) / n_layers
    for i, c in enumerate(cols):
        x = d.X0 + i * (col_w + gap)
        group = [d.text(slide, x, d.Y_BODY, col_w, 0.34, c["titulo"], 15, d.C["text_primary"], "semibold", PP_ALIGN.CENTER)]
        group.append(d.text(slide, x, d.Y_BODY + 0.34, col_w, 0.3, c.get("subtitulo", ""), 12, d.C["text_secondary"], "regular", PP_ALIGN.CENTER))
        y = d.Y_BODY + 0.78
        for lname in c["capas_usuario"]:
            b = d.rect(slide, x, y, col_w, lh, fill=d.C["bg_current_state"], radius=0.08)
            d.shape_text(b, lname, 12, d.C["text_primary"], "regular")
            group.append(b)
            y += lh + 0.08
        for lname in c["capas_proveedor"]:
            b = d.rect(slide, x, y, col_w, lh, fill=d.C["blue"], radius=0.08)
            d.set_gradient_fill(b, "grad.gcp.blue")
            d.shape_text(b, lname, 12, d.C["text_primary"], "medium")
            group.append(b)
            y += lh + 0.08
        deck.anim(slide, group, "wipe_up")
    ly = 6.12
    a = d.rect(slide, d.X0, ly + 0.06, 0.22, 0.22, fill=d.C["bg_current_state"], line=d.C["border"], radius=0.04)
    d.text(slide, d.X0 + 0.32, ly, 3.5, 0.34, lam.get("leyenda_usuario", "Administrado por tu equipo"), 12, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE)
    b = d.rect(slide, d.X0 + 4.0, ly + 0.06, 0.22, 0.22, fill=d.C["blue"], radius=0.04)
    d.set_gradient_fill(b, "grad.gcp.blue")
    d.text(slide, d.X0 + 4.32, ly, 4.0, 0.34, lam.get("leyenda_proveedor", "Administrado por Google Cloud"), 12, d.C["text_secondary"], "regular", anchor=MSO_ANCHOR.MIDDLE)
    _ = a


def _money(value: float, currency: str) -> str:
    return f"{currency} {value:,.0f}"


def r_financial(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam.get("tipo") == "desglose_financiero":
        return r_financial_breakdown(deck, slide, lam, n)
    cur = lam.get("moneda", "USD")
    a_val = float(lam["actual"]["valor"])
    p_val = float(lam["propuesta"]["valor"])
    inv = float(lam["inversion_inicial"])
    saving = a_val - p_val
    pct = round(100 * saving / a_val)
    payback = inv / saving
    base_y, max_h = 5.75, 2.7
    bar_w = 1.45
    xs = [d.X0 + 0.55, d.X0 + 0.55 + bar_w + 0.85]
    tops = [base_y - max_h, base_y - max_h * p_val / a_val]
    labels = [lam["actual"].get("etiqueta", "Actual"), lam["propuesta"].get("etiqueta", "Google Cloud")]
    vals = [a_val, p_val]
    d.text(slide, d.X0, d.Y_BODY, 5.8, 0.34, lam.get("titulo_grafico", f"Gasto mensual ({cur}/mes)"), 13, d.C["text_secondary"], "semibold")
    shapes = []
    for i in range(2):
        bar = d.rect(slide, xs[i], tops[i], bar_w, base_y - tops[i], fill=d.C["border"], radius=0.14, shape_type=MSO_SHAPE.ROUND_2_SAME_RECTANGLE, label=f"Bar {i + 1}")
        if i == 1:
            d.set_gradient_fill(bar, "grad.gcp.blue")
        vcol = d.C["text_secondary"] if i == 0 else d.C["blue"]
        v = d.text(slide, xs[i] - 0.3, tops[i] - 0.5, bar_w + 0.6, 0.42, f"${vals[i]:,.0f}", 22, vcol, "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.BOTTOM, spacing=1.0)
        lab = d.text(slide, xs[i] - 0.3, base_y + 0.1, bar_w + 0.6, 0.6, labels[i], 12, d.C["text_secondary"], "regular", PP_ALIGN.CENTER)
        shapes += [bar, v, lab]
    d.line(slide, d.X0 + 0.2, base_y, 6.75, base_y, d.C["border"], 1.0, label="Chart baseline")
    guide_x = 6.75
    g1 = d.line(slide, xs[0] + bar_w, tops[0], guide_x, tops[0], d.C["border"], 1.0, dash=True)
    g2 = d.line(slide, xs[1] + bar_w, tops[1], guide_x, tops[1], d.C["border"], 1.0, dash=True)
    br = d.rect(slide, guide_x - 0.04, tops[0], 0.08, tops[1] - tops[0], fill=d.C["green"], label="Saving bracket")
    deck.anim(slide, shapes, "wipe_up")
    rx, rw = 7.05, d.X1 - 7.05
    blk = [g1, g2, br]
    blk.append(d.text(slide, rx, d.Y_BODY, rw, 0.3, "Ahorro neto mensual", 12, d.C["text_secondary"], "medium"))
    blk.append(d.text(slide, rx, d.Y_BODY + 0.28, rw, 0.62, f"{cur} {saving:,.0f}", 36, d.C["green"], "semibold", spacing=1.0, label="Net saving"))
    blk.append(d.text(slide, rx, d.Y_BODY + 0.95, rw, 0.3, f"-{pct} % frente a {cur} {a_val:,.0f}/mes", 13, d.C["text_primary"], "regular"))
    deck.anim(slide, blk, "zoom")
    d.line(slide, rx, 3.62, d.X1, 3.62, d.C["border"], 0.75)
    half = rw / 2
    k = [
        d.text(slide, rx, 3.75, half, 0.3, "Inversión inicial", 12, d.C["text_secondary"], "medium"),
        d.text(slide, rx, 4.02, half, 0.5, _money(inv, cur), 24, d.C["text_primary"], "semibold", spacing=1.0, label="Initial investment"),
        d.text(slide, rx + half, 3.75, half, 0.3, "Payback", 12, d.C["text_secondary"], "medium"),
        d.text(slide, rx + half, 4.02, half, 0.5, f"{payback:.1f} meses", 24, d.C["blue"], "semibold", spacing=1.0, label="Payback"),
        d.text(slide, rx, 4.6, rw, 0.3, f"{_money(inv, cur)} / {_money(saving, cur)} por mes = {payback:.1f} meses", 12, d.C["text_secondary"], "regular", label="Payback formula"),
    ]
    deck.anim(slide, k, "fade")
    levers = lam.get("palancas", [])[:3]
    if levers:
        d.line(slide, rx, 5.02, d.X1, 5.02, d.C["border"], 0.75)
        grp = [d.text(slide, rx, 5.12, rw, 0.3, f"{len(levers)} palancas FinOps", 12, d.C["text_secondary"], "medium")]
        for i, lev in enumerate(levers):
            y = 5.45 + i * 0.36
            grp.append(d.number_chip(slide, rx, y + 0.03, 0.26, str(i + 1), "green", 10))
            grp.append(d.text(slide, rx + 0.4, y, rw - 0.4, 0.32, lev, 13, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE, wrap=False))
        deck.anim(slide, grp, "wipe_right")
    if lam.get("fuente"):
        d.text(slide, d.X0, 6.2, 6.0, 0.3, lam["fuente"], 11, d.C["text_secondary"], "regular", label="Source")


def r_financial_breakdown(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    items = lam["desglose"]
    cur = lam.get("moneda", "USD")
    total = sum(float(i["valor"]) for i in items)
    vmax = max(float(i["valor"]) for i in items)
    left_w = d.CONTENT_W * 0.55
    d.text(slide, d.X0, d.Y_BODY, left_w, 0.34, lam.get("titulo_grafico", f"Aporte mensual al ahorro ({cur} {total:,.0f}/mes)"), 13, d.C["text_secondary"], "semibold")
    label_w, bar_max = 2.2, left_w - 2.2 - 1.3
    for i, it in enumerate(items):
        y = d.Y_BODY + 0.6 + i * 0.78
        lab = d.text(slide, d.X0, y, label_w - 0.15, 0.42, it["etiqueta"], 13, d.C["text_primary"], "regular", anchor=MSO_ANCHOR.MIDDLE)
        bw = max(0.2, bar_max * float(it["valor"]) / vmax)
        bar = d.rect(slide, d.X0 + label_w, y + 0.05, bw, 0.32, fill=d.C["blue"], radius=0.08)
        d.set_gradient_fill(bar, "grad.gcp.blue", 0)
        v = d.text(slide, d.X0 + label_w + bw + 0.12, y, 1.2, 0.42, f"${float(it['valor']):,.0f}", 13, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        deck.anim(slide, [lab, bar, v], "wipe_right")
    tab = lam.get("tabla")
    if tab:
        rx = d.X0 + left_w + 0.4
        rw = d.X1 - rx
        card = d.rect(slide, rx, d.Y_BODY, rw, 3.25, fill=d.C["bg_content"], line=d.C["border"], radius=0.14)
        d.text(slide, rx + 0.25, d.Y_BODY + 0.18, rw - 0.5, 0.32, tab.get("titulo", ""), 14, d.C["text_primary"], "semibold")
        ncol = len(tab["encabezados"])
        cw = (rw - 0.5) / ncol
        y = d.Y_BODY + 0.65
        for ci, h in enumerate(tab["encabezados"]):
            d.text(slide, rx + 0.25 + ci * cw, y, cw - 0.1, 0.3, h, 12, d.C["text_secondary"], "semibold", label=f"Header c{ci}")
        y += 0.38
        for ri, row in enumerate(tab["filas"]):
            hl = ri == tab.get("fila_destacada")
            if hl:
                d.rect(slide, rx + 0.15, y - 0.04, rw - 0.3, 0.6, fill=d.tint(d.C["green"], 0.88), radius=0.08)
            for ci, cell in enumerate(row):
                col = d.C["text_primary"] if (hl or ci == 0) else d.C["text_secondary"]
                d.text(slide, rx + 0.25 + ci * cw, y, cw - 0.1, 0.55, str(cell), 12.5, col, "semibold" if (hl or ci == 0) else "regular", label=f"Cell r{ri} c{ci}")
            y += 0.66
        _ = card
    if lam.get("regla"):
        rx = d.X0 + left_w + 0.4
        d.text(slide, rx, 5.6, d.X1 - rx, 0.8, lam["regla"], 12.5, d.C["text_secondary"], "regular", markup=True, label="Protection rule")


PILLAR_NOTE_H = 0.55


def r_pillars(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam.get("tipo") == "arbol_decision":
        return r_decision_tree(deck, slide, lam, n)
    cols = lam.get("columnas") or [{"estado": "", "badge": b.get("pilar", ""), "titulo": b.get("pilar", ""), "vinetas": b.get("vinetas", []), "color": b.get("color_hex")} for b in lam.get("bloques", [])]
    y_cards = d.Y_BODY + 0.35
    if lam.get("pregunta") or lam.get("criterio"):
        head = lam.get("pregunta", "")
        if lam.get("criterio"):
            head = f"{head}  Criterio: {lam['criterio']}" if head else f"Criterio: {lam['criterio']}"
        band(slide, d.Y_BODY, 0.62, head, 14)
        y_cards = d.Y_BODY + 1.05
    gap = 0.35
    ncol = len(cols)
    col_w = (d.CONTENT_W - gap * (ncol - 1)) / ncol
    def needed(c: dict[str, Any]) -> float:
        hh = 0.38 + (0.62 if (c.get("icon_id") or c.get("icono")) else 0) + 0.36 * len(d.wrap_lines(c.get("titulo", ""), 16, col_w - 0.6, d.FONT["semibold"])) + 0.08
        hh += 0.36 if c.get("horizonte") else 0
        body = c.get("vinetas") or [c.get("detalle", "")]
        hh += sum(len(d.wrap_lines(b, 13, col_w - 0.6)) for b in body) * d.line_height_in(13) + 0.07 * len(body) + 0.35
        return hh
    note = str(lam.get("nota", "")).strip()
    bottom = d.Y_BODY_END - (PILLAR_NOTE_H + 0.2 if note else 0)
    h = min(bottom - y_cards - 0.1, max(2.6 if not note else 2.0, max(needed(c) for c in cols)))
    for i, c in enumerate(cols):
        x = d.X0 + i * (col_w + gap)
        state = str(c.get("estado", "")).lower().strip()
        badge, bcol, highlight = STATE_STYLES.get(state, (str(c.get("badge") or "").upper(), color_name(c.get("color"), CHAPTER_COLORS[i % 4]), False))
        badge = str(c.get("badge") or badge).upper()
        discarded = state == "descartado"
        card = d.rect(slide, x, y_cards, col_w, h, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.16, label=f"Pillar {i + 1}")
        if highlight:
            d.set_gradient_line(card, "grad.gcp.border", 2.0)
        group = [card]
        if not badge:
            group.append(d.rect(slide, x + 0.3, y_cards + 0.18, 0.9, 0.07, fill=d.C[bcol], radius=0.03, label=f"Pillar accent {i + 1}"))
        if badge:
            fill = d.desaturate(d.C[bcol], 0.6) if discarded else d.C[bcol]
            fg = d.C["text_inverse"] if d.contrast(d.C["text_inverse"], fill) >= 4.5 else d.C["text_primary"]
            bw = d.pill_width(badge, 10.5) + 0.1
            group.append(d.pill(slide, x + (col_w - bw) / 2, y_cards - d.PILL_H / 2, badge, fill, fg, fill, w=bw, label_name=f"Badge {i + 1}"))
        ty = y_cards + 0.38
        tcol = d.C["text_secondary"] if discarded else d.C["text_primary"]
        if c.get("icon_id"):
            group.append(deck.icon(slide, c["icon_type"], c["icon_id"], x + 0.3, ty, 0.5, f"pillars-{n}"))
            ty += 0.62
        elif c.get("icono"):
            group += deck.symbol(slide, c["icono"], x + 0.3, ty, 0.5, bcol)
            ty += 0.62
        group.append(d.text(slide, x + 0.3, ty, col_w - 0.6, 0.7, c.get("titulo", ""), 16, tcol, "semibold"))
        ty += 0.36 * len(d.wrap_lines(c.get("titulo", ""), 16, col_w - 0.6, d.FONT["semibold"])) + 0.08
        if c.get("horizonte"):
            group.append(d.text(slide, x + 0.3, ty, col_w - 0.6, 0.3, c["horizonte"], 11.5, d.C["text_secondary"], "mono"))
            ty += 0.36
        body = c.get("vinetas") or c.get("detalle", "")
        group.append(d.text(slide, x + 0.3, ty, col_w - 0.6, y_cards + h - ty - 0.2, body, 13, d.C["text_secondary"], "regular", para_gap_pt=5))
        deck.anim(slide, group, "box")
    if note:
        deck.anim(slide, band(slide, y_cards + h + 0.2, PILLAR_NOTE_H, note, 14, "yellow", "info"), "box")


TREE_BOX_H = 0.85
TREE_LABEL_CLEAR = 0.12  # clear space between an edge label and any box
TREE_MIN_GAP = d.PILL_H + 2 * TREE_LABEL_CLEAR  # the gap between two rows of boxes that fits one label


def _tree_is_chain(node: dict[str, Any]) -> bool:
    """True when every question has an answer on one side, so the tree reads as a ladder."""
    if "respuesta" in node:
        return True
    leaf_side = "respuesta" in node["si"] or "respuesta" in node["no"]
    return leaf_side and _tree_is_chain(node["si"]) and _tree_is_chain(node["no"])


def _ladder_sides(entry: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """(entry drawn to the right, entry that continues down). The leaf goes right, the Sí one when both are leaves."""
    si, no = entry["si"], entry["no"]
    if si["leaf"]:
        return si, no
    return no, si


def _chain_rows(root: dict[str, Any]) -> Any:
    """The questions of a chain from top to bottom."""
    e = root
    while not e["leaf"]:
        yield e
        e = _ladder_sides(e)[1]


def r_decision_tree(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """A yes or no tree: the root question is there from the start and each click opens one question."""
    where = f"La lámina '{lam.get('titular', '')}'"
    leaves: list[dict[str, Any]] = []
    entries: list[dict[str, Any]] = []  # question or leaf, with depth and the entries of its two branches

    def build(node: dict[str, Any], depth: int) -> dict[str, Any]:
        entry: dict[str, Any] = {"node": node, "depth": depth, "leaf": "respuesta" in node}
        if entry["leaf"]:
            entry["index"] = len(leaves)
            leaves.append(entry)
        else:
            entry["si"], entry["no"] = build(node["si"], depth + 1), build(node["no"], depth + 1)
        return entry

    root = build(lam["arbol"], 0)
    count = len(leaves)
    slot_w = d.CONTENT_W / count
    levels = max(e["depth"] for e in leaves) + 1
    avail = BOTTOM - d.Y_BODY
    ladder = _tree_is_chain(lam["arbol"])
    if ladder:
        levels = sum(1 for _ in _chain_rows(root)) + 1
    vgap = min(0.8, max(TREE_MIN_GAP, (avail - levels * TREE_BOX_H) / max(1, levels - 1)))
    bh = min(TREE_BOX_H, (avail - vgap * (levels - 1)) / levels)  # a tall tree trades box height for the gap

    def place(entry: dict[str, Any]) -> None:
        if entry["leaf"]:
            entry["cx"] = d.X0 + slot_w * (entry["index"] + 0.5)
        else:
            place(entry["si"])
            place(entry["no"])
            entry["cx"] = (entry["si"]["cx"] + entry["no"]["cx"]) / 2
        entry["y"] = d.Y_BODY + entry["depth"] * (bh + vgap)
        entries.append(entry)

    if ladder:
        col_w, hgap = 4.9, 1.7
        x0 = d.X0 + (d.CONTENT_W - 2 * col_w - hgap) / 2
        for r, e in enumerate(_chain_rows(root)):
            e["right"], e["down"] = _ladder_sides(e)
            e["cx"], e["y"], e["row"] = x0 + col_w / 2, d.Y_BODY + r * (bh + vgap), r
            e["right"]["cx"], e["right"]["y"] = x0 + col_w + hgap + col_w / 2, e["y"]
            entries += [e, e["right"]]
        last = entries[-2]["down"]  # the leaf that closes the ladder
        last["cx"], last["y"] = x0 + col_w / 2, d.Y_BODY + (levels - 1) * (bh + vgap)
        entries.append(last)
        leaf_w = q_w = col_w
    else:
        place(root)
        leaf_w = min(2.8, slot_w - 0.2)
        q_w = min(3.2, max(2.2, 1.6 * slot_w))
    while not ladder and q_w > 1.4 and any(
        abs(a["cx"] - b["cx"]) < (q_w if not a["leaf"] else leaf_w) / 2 + (q_w if not b["leaf"] else leaf_w) / 2 + 0.15
        for a in entries for b in entries if a is not b and a["depth"] == b["depth"]
    ):
        q_w -= 0.1
    order: list[dict[str, Any]] = []  # questions breadth first
    queue = [root]
    while queue:
        e = queue.pop(0)
        if not e["leaf"]:
            order.append(e)
            queue += [e["si"], e["no"]]
    for q, e in enumerate(order, 1):
        e["q"] = q
    for e in entries:
        e["w"] = leaf_w if e["leaf"] else q_w
    for a in entries:
        for b in entries:
            if not ladder and a is not b and a["depth"] == b["depth"] and a["cx"] < b["cx"] and a["cx"] + a["w"] / 2 + 0.15 > b["cx"] - b["w"] / 2:
                raise ValueError(f"{where}: las cajas del árbol no caben en una fila: simplifica el 'arbol'")

    def draw(e: dict[str, Any]) -> list[Any]:
        x, y, w, cy = e["cx"] - e["w"] / 2, e["y"], e["w"], e["y"] + bh / 2
        node = e["node"]
        if not e["leaf"]:
            if len(d.wrap_lines(node["pregunta"], 13, w - 0.3, d.FONT["semibold"])) > 2:
                raise ValueError(f"{where}: la pregunta '{node['pregunta']}' no cabe en dos líneas")
            box = d.rect(slide, x, y, w, bh, fill=d.C["bg_content"], line=d.C["blue"], line_pt=1.5, radius=0.14, label=f"Tree question {e['q']}")
            return [box, d.text(slide, x + 0.15, y, w - 0.3, bh, node["pregunta"], 13, d.C["text_primary"], "semibold", PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spacing=1.05)]
        color = CHAPTER_COLORS[e["index"] % 4]
        box = d.rect(slide, x, y, w, bh, fill=d.tint(d.C[color], 0.85), line=d.C[color], line_pt=1.5, radius=0.14, label=f"Tree leaf {e['index'] + 1}")
        shapes = [box]
        icon = node.get("icono")
        if icon:
            shapes += deck.symbol(slide, icon, x + 0.15, cy - 0.21, 0.42, color, chip=False)
        tx, tw = (x + 0.65, w - 0.75) if icon else (x + 0.1, w - 0.2)
        align = PP_ALIGN.LEFT if icon else PP_ALIGN.CENTER
        detail = node.get("detalle", "")
        r_lines = len(d.wrap_lines(node["respuesta"], 14, tw, d.FONT["semibold"]))
        d_lines = len(d.wrap_lines(detail, 12, tw, d.FONT["regular"])) if detail else 0
        if r_lines + d_lines > 2:
            raise ValueError(f"{where}: la respuesta '{node['respuesta']}' no cabe en dos líneas con su detalle")
        r_h, d_h = r_lines * d.line_height_in(14), d_lines * d.line_height_in(12)
        top = cy - (r_h + d_h) / 2
        shapes.append(d.text(slide, tx, top, tw, r_h, node["respuesta"], 14, d.C["text_primary"], "semibold", align))
        if detail:
            shapes.append(d.text(slide, tx, top + r_h, tw, d_h, detail, 12, d.C["text_secondary"], "regular", align))
        return shapes

    for e in entries:
        e["shapes"] = draw(e)
    steps: list[tuple[list[Any], list[Any]]] = []
    for e in order:
        edges: list[Any] = []
        for branch, suffix, fallback, tone in (("si", "a", "Sí", "green"), ("no", "b", "No", "red")):
            child = e[branch]
            label = e["node"].get(f"etiqueta_{branch}") or fallback
            lw = d.pill_width(label)
            if ladder and child is e["right"]:  # the answer is beside the question
                x1, x2, ey = e["cx"] + e["w"] / 2, child["cx"] - child["w"] / 2, e["y"] + bh / 2
                edges.append(d.line(slide, x1, ey, x2, ey, d.C["text_secondary"], 1.5, arrow=True, label=f"Tree edge {e['q']}{suffix}"))
                lx, ly = (x1 + x2) / 2 - lw / 2, ey - d.PILL_H / 2
            elif ladder:  # the next row goes straight down, with its label to the side of the arrow
                x1, y1, y2 = e["cx"], e["y"] + bh, child["y"]
                edges.append(d.line(slide, x1, y1, x1, y2, d.C["text_secondary"], 1.5, arrow=True, label=f"Tree edge {e['q']}{suffix}"))
                lx, ly = x1 + 0.12, (y1 + y2) / 2 - d.PILL_H / 2
            else:
                x1, y1, x2, y2 = e["cx"], e["y"] + bh, child["cx"], child["y"]
                edges.append(d.line(slide, x1, y1, x2, y2, d.C["text_secondary"], 1.5, arrow=True, label=f"Tree edge {e['q']}{suffix}"))
                lx, ly = (x1 + x2) / 2 - lw / 2, (y1 + y2) / 2 - d.PILL_H / 2
            edges.append(d.pill(slide, lx, ly, label, d.C["bg_content"], d.text_color(tone, 10.5, True), d.C[tone], label_name=f"Tree label {e['q']}{suffix}"))
        steps.append((edges, e["si"]["shapes"] + e["no"]["shapes"]))
    _after(deck, slide, root["shapes"], "fade")
    for edges, children in steps:
        _click(deck, slide, edges, "wipe_up")
        _after(deck, slide, children, "zoom")


CARD_SCALES = ((20, 16), (18, 15), (17, 14), (16, 13))
CARD_COMPACT_SCALES = ((16, 13), (15, 12))
CARD_BOTTOM = 6.30
CARD_TAG_H = 0.30
CARD_CHIP = 0.48
CARD_MIN_FILL = 0.70


def _card_tag_size(tag: str, room: float) -> float | None:
    """Font size of a card badge, the largest that fits in one line, or None when it does not fit."""
    for size in (11, 10):
        if d.pill_width(tag, size) <= room:
            return size
    return None


def _card_box(cw: float, compact: bool) -> tuple[float, float, float]:
    """Padding, text column offset and text column width of a card."""
    pad = 0.18 if compact else 0.22
    tx = pad + CARD_CHIP + 0.22
    return pad, tx, cw - tx - pad


def _card_need(it: dict[str, Any], tag: str, cw: float, tsize: float, bsize: float, compact: bool, strict: bool = True) -> float:
    """Height a card needs. Roomy cards put the badge on top, compact cards put it under the title."""
    pad, _, inner = _card_box(cw, compact)
    body = it.get("detalle", "")
    if strict:
        for content, size, family in ((it["titulo"], tsize, d.FONT["semibold"]), (body, bsize, d.FONT["regular"])):
            if any(d.text_width_in(word, size, family) > inner for word in content.split()):
                return float("inf")
    title_h = len(d.wrap_lines(it["titulo"], tsize, inner, d.FONT["semibold"])) * d.line_height_in(tsize)
    body_h = 0.1 + len(d.wrap_lines(body, bsize, inner)) * d.line_height_in(bsize) if body else 0.0
    if compact:
        return pad + max(CARD_CHIP, title_h + (0.06 + CARD_TAG_H if tag else 0.0)) + body_h + pad
    return pad + (CARD_TAG_H + 0.12 if tag else 0.0) + max(CARD_CHIP, title_h) + body_h + pad


def r_cards(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Cards with a colored badge, sized to their text, and the takeaway band right under them.

    The text takes the largest size that fits. Cards then grow while their visible content still fills
    CARD_MIN_FILL of their height, and the block of cards and band is centered in the body, so short cards
    do not leave the lower part of the slide empty. When two rows do not fit with the badge on top, the badge moves under the title.
    """
    tipo = lam["tipo"]
    if tipo == "indice_qa":
        return r_index(deck, slide, lam, n)
    if tipo == "quiz":
        return r_quiz(deck, slide, lam, n)
    if tipo == "prediccion":
        return r_prediction(deck, slide, lam, n)
    items = lam.get("tarjetas") or [{"titulo": q["pregunta"], "detalle": q["respuesta"], "etiqueta": q.get("etiqueta", ""), **{k: q[k] for k in ("icono", "color") if q.get(k)}} for q in lam.get("preguntas", [])]
    review = tipo in ("repaso", "repaso_progresivo")
    asking = review and (lam.get("_review") or {}).get("part", "question") == "question"
    if asking:
        items = [{k: v for k, v in it.items() if k != "detalle"} for it in items]
    risk = tipo == "riesgos"
    tags = ["Mitigación" if risk else it.get("etiqueta", "") for it in items]
    ik = None if asking else lam.get("idea_clave")
    band_text = (f"{ik['etiqueta']}: {ik['texto']}" if ik.get("etiqueta") else ik["texto"]) if ik else ""
    band_h = 0.54 + (len(d.wrap_lines(band_text, 14, d.CONTENT_W - 0.95, d.FONT["medium"])) - 1) * d.line_height_in(14) if band_text else 0.0
    band_gap = 0.22 if band_text else 0.0
    ncol = 2 if len(items) in (2, 4) else min(3, len(items))
    nrow = (len(items) + ncol - 1) // ncol
    gap = 0.3
    cw = (d.CONTENT_W - gap * (ncol - 1)) / ncol
    row_room = (CARD_BOTTOM - d.Y_BODY - band_h - band_gap - gap * (nrow - 1)) / nrow
    plans = []
    for compact, scales in ((False, CARD_SCALES), (True, CARD_COMPACT_SCALES)):
        pad, _, inner = _card_box(cw, compact)
        sizes = [_card_tag_size(tag, inner if compact else cw - 2 * pad) if tag else 0.0 for tag in tags]
        if None not in sizes:
            plans += [(compact, tsize, bsize, sizes) for tsize, bsize in scales]
    if not plans:
        raise ValueError(f"Una etiqueta de tarjeta no cabe en una línea: acórtala ({tags})")
    for compact, tsize, bsize, tag_sizes in plans:
        ch = max(_card_need(it, tag, cw, tsize, bsize, compact) for it, tag in zip(items, tags))
        if ch <= row_room:
            break
    else:
        ch = min(row_room, max(_card_need(it, tag, cw, tsize, bsize, compact, strict=False) for it, tag in zip(items, tags)))
    pad, tx, inner = _card_box(cw, compact)
    need = ch
    ch = min(row_room, max(need, (need - 2 * pad) / CARD_MIN_FILL))
    block = nrow * ch + gap * (nrow - 1) + band_gap + band_h
    y0 = d.Y_BODY + max(0.0, (CARD_BOTTOM - d.Y_BODY - block) / 2)
    for i, it in enumerate(items):
        x = d.X0 + (i % ncol) * (cw + gap)
        y = y0 + (i // ncol) * (ch + gap)
        col = "red" if risk else color_name(it.get("color_hex") or it.get("color"), CHAPTER_COLORS[i % 4])
        card = d.rect(slide, x, y, cw, ch, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Card {i + 1}")
        group = [card]
        tag = tags[i]
        badge_fill, badge_fg = d.chip_colors("green" if risk else col, tag_sizes[i] or 11)
        cy = y + pad + (ch - need) / 2
        if tag and not compact:
            group.append(d.pill(slide, x + pad, cy, tag, badge_fill, badge_fg, size=tag_sizes[i], h=CARD_TAG_H, label_name=f"Verdict badge {i + 1}"))
            cy += CARD_TAG_H + 0.12
        icon_id = it.get("icono") or ("help" if review and deck.learning else None)
        if icon_id:
            group += deck.symbol(slide, icon_id, x + pad, cy, CARD_CHIP, col)
        else:
            group.append(d.number_chip(slide, x + pad + 0.01, cy + 0.01, CARD_CHIP - 0.02, str(i + 1), col, 14))
        title_h = len(d.wrap_lines(it["titulo"], tsize, inner, d.FONT["semibold"])) * d.line_height_in(tsize)
        stack = title_h + (0.06 + CARD_TAG_H if tag and compact else 0.0)
        head = max(CARD_CHIP, stack)
        ty = cy + (head - stack) / 2
        group.append(d.text(slide, x + tx, ty, inner, title_h, it["titulo"], tsize, d.C["text_primary"], "semibold"))
        if tag and compact:
            group.append(d.pill(slide, x + tx, ty + title_h + 0.06, tag, badge_fill, badge_fg, size=tag_sizes[i], h=CARD_TAG_H, label_name=f"Verdict badge {i + 1}"))
        body = None
        if it.get("detalle"):
            by = cy + head + 0.1
            body = d.text(slide, x + tx, by, inner, y + ch - (ch - need) / 2 - by - pad + 0.06, it["detalle"], bsize, d.C["text_secondary"], "regular")
        if review:
            deck.anim(slide, group + ([body] if body is not None else []), "fade")
        else:
            deck.anim(slide, group + ([body] if body is not None else []), "circle" if risk else "zoom")
    if review and not asking:
        right = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
        d.link_button(slide, right, "◂ Ver preguntas", deck.slides[n - 2][1], False)
    if band_text:
        band_y = y0 + nrow * ch + gap * (nrow - 1) + band_gap
        deck.anim(slide, band(slide, band_y, band_h, band_text, 14, "green", "lightbulb" if deck.learning else None), "fade")


def r_prediction(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Quick prediction split into two slides: neutral options first, then marked answer and explanation."""
    part = (lam.get("_pred") or {}).get("part", "question")
    consigna = lam.get("consigna") or "Responde en voz alta antes del clic"
    head = band(slide, d.Y_BODY, 0.55, consigna, 14, "yellow", "bolt")
    opts = lam["opciones"]
    nopt = len(opts)
    gap = 0.3
    ty = d.Y_BODY + 0.8
    tw = (d.CONTENT_W - gap * (nopt - 1)) / nopt
    text_w = tw - 1.0
    lines = max(len(d.wrap_lines(o["texto"], 15, text_w, d.FONT["semibold"])) for o in opts)
    th = min(2.0, max(1.2, 0.6 + lines * d.line_height_in(15)))
    rows: list[dict[str, Any]] = []
    highlight = part == "answer"
    for i, o in enumerate(opts):
        letter = "ABCD"[i]
        x = d.X0 + i * (tw + gap)
        box = d.rect(slide, x, ty, tw, th, fill=d.C["bg_content"], line=d.C["border"], radius=0.14, label=f"!!Quiz option box {letter}")
        chip_y = ty + (th - 0.4) / 2
        chip_col = "green" if (highlight and o.get("correcta")) else "blue"
        chip = d.number_chip(slide, x + 0.18, chip_y, 0.4, letter, chip_col, 13)
        d.name(chip, f"!!Quiz option chip {letter}")
        txt = d.text(slide, x + 0.75, ty, text_w, th, o["texto"], 15, d.C["text_primary"], "semibold", anchor=MSO_ANCHOR.MIDDLE, label=f"Prediction option {letter}")
        row = {"letter": letter, "shapes": [box, chip, txt], "correct": bool(o.get("correcta")), "y": ty, "h": th, "chip_y": chip_y, "x": x}
        rows.append(row)
    ey = ty + th + 0.35
    why_h = 0.0
    if part == "answer" and any(o.get("motivo") for o in opts):
        why_w = tw - 0.58
        why_lines = max(len(d.wrap_lines(str(o["motivo"]), 12, why_w, d.FONT["medium"])) for o in opts if o.get("motivo"))
        why_h = why_lines * d.line_height_in(12) + 0.1
        ey += why_h + 0.08
    text = f"Por qué: {lam['explicacion']}"
    eh = max(0.62, len(d.wrap_lines(text, 14, d.CONTENT_W - 1.0, d.FONT["medium"])) * d.line_height_in(14) + 0.25)
    if ey + eh > BOTTOM:
        raise ValueError(f"La explicación de la predicción no cabe en la lámina ('{lam.get('titular', '')}'): acorta 'explicacion'")
    _after(deck, slide, head, "fade")
    for r in rows:
        _after(deck, slide, r["shapes"], "fly_up")
    if part == "answer":
        right = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
        d.link_button(slide, right, "◂ Ver pregunta", deck.slides[n - 2][1], False)
        for r in rows:
            _draw_marks(slide, [r], r["x"], tw)
        for r, o in zip(rows, opts):
            if o.get("motivo") and not o.get("correcta"):
                wy = r["y"] + r["h"] + 0.1
                ic = deck.symbol(slide, "close", r["x"] + 0.12, wy + 0.01, 0.26, "red", chip=False, label="Why not icon")
                wt = d.text(slide, r["x"] + 0.46, wy, tw - 0.58, why_h, str(o["motivo"]), 12, d.C["text_red"], "medium", label=f"Why not {r['letter']}")
                _after(deck, slide, [*ic, wt], "fade")
        expl = band(slide, ey, eh, text, 14, "green", "lightbulb")
        _after(deck, slide, expl, "wipe_right")



# ---------------------------------------------------------------------------
# Quiz: an exam question kept verbatim, click reveals and a link to the concept slide
# ---------------------------------------------------------------------------

QUIZ_TOP = 1.72
QUIZ_BOTTOM = 6.40
QUIZ_GAP = 0.25
QUIZ_LEFT_W = 6.15
QUIZ_PAD = 0.2
QUIZ_SUMMARY_SIZE = 12
QUIZ_SUMMARY_WORDS = 25
QUIZ_IMG_MAX_H = 2.4
QUIZ_OPT_IMG_MAX_H = 1.3
QUIZ_GRID_BOTTOM = d.Y_FOOTER - 0.17  # the options slide carries only source text, so it never gets a footnote
QUIZ_IMG_MAX_H_WIDE = 3.0  # a stem drawn at full width has the slide to itself
QUIZ_BLOCK_GAP = 0.1
QUIZ_SIZES = (13.0, 12.5, 12.0)
QUIZ_TITLE_SIZES = (24, 22, 20)
QUIZ_OPT_GAP = 0.1
QUIZ_REF_ROW = 0.4  # a reference row is at least this tall, a title that wraps makes it taller
QUIZ_DIM_OPACITY = 62  # percent: a wrong option fades but stays readable


def quiz_image_path(p: str) -> Path:
    """Absolute paths are used as they are, relative ones resolve against the template root, then the working folder."""
    path = Path(p)
    if path.is_absolute():
        return path
    return ROOT / p if (ROOT / p).exists() else Path.cwd() / p


def _quiz_paras(content: str) -> list[str]:
    return [p.strip() for p in str(content).replace("\r", "").split("\n") if p.strip()]


def _paras_h(paras: list[str], size: float, width: float, gap_pt: float = 4.0, family: str | None = None) -> float:
    lines = sum(len(d.wrap_lines(p, size, width, family)) for p in paras)
    return lines * d.line_height_in(size) + max(0, len(paras) - 1) * gap_pt / 72.0


def _quiz_image_box(p: str, w: float, max_h: float = QUIZ_IMG_MAX_H) -> tuple[float, float]:
    """Fit the image to the width, never enlarged past 96 dpi and never taller than max_h."""
    from PIL import Image

    with Image.open(quiz_image_path(p)) as im:
        iw, ih = im.size
    sw = min(w, iw / 96)
    sh = sw * ih / iw
    if sh > max_h:
        sh, sw = max_h, max_h * iw / ih
    return sw, sh


def _as_list(value: Any) -> list[Any]:
    if not value:
        return []
    return value if isinstance(value, list) else [value]


def quiz_stem_blocks(lam: dict[str, Any]) -> list[tuple[str, Any]]:
    """The stem as ordered blocks: ("text", paragraphs) and ("image", path).

    'pregunta' is a string or a list that mixes strings and {"imagen": path}, so an image keeps its place
    in the question. Images listed in 'imagen' go after the text.
    """
    blocks: list[tuple[str, Any]] = []
    for seg in _as_list(lam.get("pregunta")) + [{"imagen": i} for i in _as_list(lam.get("imagen"))]:
        if isinstance(seg, dict):
            blocks.append(("image", seg["imagen"]))
        elif _quiz_paras(seg):
            blocks.append(("text", _quiz_paras(seg)))
    return blocks


def _blocks_h(blocks: list[tuple[str, Any]], size: float, w: float, max_img_h: float) -> float:
    parts = [_paras_h(v, size, w) if kind == "text" else _quiz_image_box(v, w, max_img_h)[1] for kind, v in blocks]
    return sum(parts) + QUIZ_BLOCK_GAP * max(0, len(parts) - 1)


def _option_blocks(opt: dict[str, Any]) -> list[tuple[str, Any]]:
    blocks: list[tuple[str, Any]] = [("text", _quiz_paras(opt["texto"]))] if _quiz_paras(opt.get("texto", "")) else []
    return blocks + [("image", i) for i in _as_list(opt.get("imagen"))]


def _quiz_right() -> tuple[float, float]:
    rx = d.X0 + QUIZ_LEFT_W + 0.3
    return rx, d.X1 - rx


def _stem_img_max(w: float) -> float:
    return QUIZ_IMG_MAX_H_WIDE if w >= d.CONTENT_W - 0.01 else QUIZ_IMG_MAX_H


def _summary_h(lam: dict[str, Any], w: float) -> float:
    """Height of the Spanish one line summary under the stem label, 0 without 'resumen'."""
    text = str(lam.get("resumen", "")).strip()
    if not text:
        return 0.0
    return _paras_h([f"En corto: {text}"], QUIZ_SUMMARY_SIZE, w - 2 * QUIZ_PAD, family=d.FONT["medium"]) + 0.1


def _stem_h(lam: dict[str, Any], size: float, w: float) -> float:
    return QUIZ_PAD + 0.36 + _summary_h(lam, w) + _blocks_h(quiz_stem_blocks(lam), size, w - 2 * QUIZ_PAD, _stem_img_max(w)) + QUIZ_PAD


def _prefers_wide(lam: dict[str, Any]) -> bool:
    """True when a stem image would shrink below 60 % in the left column but reads clearly larger at full width."""
    from PIL import Image

    for kind, path in quiz_stem_blocks(lam):
        if kind != "image":
            continue
        with Image.open(quiz_image_path(path)) as im:
            iw, ih = im.size[0] / 96, im.size[1] / 96
        narrow = min(1.0, (QUIZ_LEFT_W - 2 * QUIZ_PAD) / iw, QUIZ_IMG_MAX_H / ih)
        wide = min(1.0, (d.CONTENT_W - 2 * QUIZ_PAD) / iw, QUIZ_IMG_MAX_H_WIDE / ih)
        if narrow < 0.6 and wide > narrow * 1.2:
            return True
    return False


def _opt_h(opt: dict[str, Any], size: float, w: float) -> float:
    return max(0.5, _blocks_h(_option_blocks(opt), size, w - 0.95, QUIZ_OPT_IMG_MAX_H) + 0.22)


def _opts_h(lam: dict[str, Any], size: float, w: float) -> float:
    alts = lam["alternativas"]
    return sum(_opt_h(o, size, w) for o in alts) + QUIZ_OPT_GAP * (len(alts) - 1)


def _why_h(opt: dict[str, Any], w: float) -> float:
    """Height of the motivo block under a wrong option, 0 when it has none."""
    if opt.get("correcta") or not str(opt.get("motivo") or "").strip():
        return 0.0
    return len(d.wrap_lines(str(opt["motivo"]).strip(), 12, w - 0.5, d.FONT["medium"])) * d.line_height_in(12) + 0.12


def _opts_why_h(lam: dict[str, Any], size: float, w: float) -> float:
    return _opts_h(lam, size, w) + sum(_why_h(o, w) + 0.04 for o in lam["alternativas"] if _why_h(o, w))


def _draw_why(deck: Deck, slide: Any, o: dict[str, Any], x: float, y: float, w: float) -> list[Any]:
    h = _why_h(o, w)
    ic = deck.symbol(slide, "close", x + 0.14, y + 0.04, 0.24, "red", chip=False, label="Why not icon")
    return [*ic, d.text(slide, x + 0.5, y, w - 0.5, h, str(o["motivo"]).strip(), 12, d.C["text_red"], "medium", label=f"Why not {o['letra']}")]


def _grid_w() -> float:
    return (d.CONTENT_W - 0.3) / 2


def _grid_h(lam: dict[str, Any], size: float) -> float:
    hs = [_opt_h(o, size, _grid_w()) for o in lam["alternativas"]]
    rows = [max(hs[i:i + 2]) for i in range(0, len(hs), 2)]
    return sum(rows) + QUIZ_OPT_GAP * (len(rows) - 1)


def _correct_h(lam: dict[str, Any], size: float) -> float:
    right = [o for o in lam["alternativas"] if o.get("correcta")]
    return sum(_opt_h(o, size, _quiz_right()[1]) for o in right) + QUIZ_OPT_GAP * (len(right) - 1)


def _source_note(lam: dict[str, Any]) -> str:
    src = lam.get("respuesta_fuente") or []
    return f"La fuente marcaba {', '.join(src)}. Esta respuesta está verificada con la documentación oficial." if src else ""


def _ref_row(title: str, tw: float, bw: float) -> tuple[float, float]:
    """Height of a 'Repasa lámina' row and the width left for the title beside the pill. A long title wraps, it is never cut."""
    room = tw - bw - 0.15
    lines = len(d.wrap_lines(title, 12, room, d.FONT["medium"])) if title else 1
    return max(QUIZ_REF_ROW, lines * d.line_height_in(12) + 0.1), room


def _expl_h(lam: dict[str, Any], size: float, w: float) -> float:
    tw = w - 0.3 - QUIZ_PAD
    h = QUIZ_PAD + 0.38
    if _source_note(lam):
        h += _paras_h([_source_note(lam)], 12, tw) + 0.08
    h += _paras_h(_quiz_paras(lam["explicacion"]), size, tw)
    refs = (lam.get("referencias") or [])[:2]
    if refs:
        bw = d.pill_width("Repasa lámina 999 ▸", float(d.TYPE_SCALE["label.pill"]["size_pt"]), pad=0.16)
        h += 0.14 + sum(_ref_row((lam.get("_ref_titles") or {}).get(rid, ""), tw, bw)[0] for rid in refs)
    return h + QUIZ_PAD


def quiz_plan(lam: dict[str, Any], allow_narrow: bool | None = None) -> dict[str, Any]:
    """Choose a multi-slide layout so the question never shares a slide or PDF page with the answer.

    dos: question and options, then an answer slide with the options marked and the explanation.
    largo: the question alone at full width, options on a second slide, then the answer slide.
    rejilla: the question at full width, the options in two columns, then the explanation with the right option.
    """
    room = QUIZ_BOTTOM - QUIZ_TOP
    _, rw = _quiz_right()
    wide = _prefers_wide(lam) if allow_narrow is None else not allow_narrow
    for s in () if wide else QUIZ_SIZES:
        if _stem_h(lam, s, QUIZ_LEFT_W) <= room and _opts_h(lam, s, rw) <= room and _expl_h(lam, s, QUIZ_LEFT_W) <= room:
            return {"mode": "dos", "size": s}
    for s in QUIZ_SIZES:
        if _stem_h(lam, s, d.CONTENT_W) <= room and _opts_h(lam, s, rw) <= room and _expl_h(lam, s, QUIZ_LEFT_W) <= room:
            return {"mode": "largo", "size": s}
    for s in QUIZ_SIZES:
        if _stem_h(lam, s, d.CONTENT_W) <= room and _grid_h(lam, s) <= QUIZ_GRID_BOTTOM - QUIZ_TOP and _expl_h(lam, s, QUIZ_LEFT_W) <= room and _correct_h(lam, s) <= room:
            return {"mode": "rejilla", "size": s}
    if wide:
        return quiz_plan(lam, allow_narrow=True)
    raise ValueError(f"La pregunta '{d.strip_markup(lam.get('titular', ''))}' no cabe a 12 pt: acorta la explicación o divide la imagen")


def expand_quiz(laminas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Expand each quiz, prediccion, repaso, completa_comando, ordena_pasos and reto_pistas into question/challenge and answer/solution slides."""
    out: list[dict[str, Any]] = []
    titles = {x["id"]: x.get("titular") or x.get("titulo", "") for x in laminas if x.get("id")}
    for lam in laminas:
        tipo = lam.get("tipo")
        if tipo == "prediccion":
            out.append({**lam, "_pred": {"part": "question"}})
            ans = {k: v for k, v in lam.items() if k != "id"}
            ans["subtema"] = f"{lam.get('subtema') or 'Predice'} | Respuesta"
            ans["_pred"] = {"part": "answer"}
            out.append(ans)
            continue
        if tipo in ("repaso", "repaso_progresivo"):
            out.append({**lam, "_review": {"part": "question"}})
            ans = {k: v for k, v in lam.items() if k != "id"}
            ans["subtema"] = f"{lam.get('subtema') or 'Repaso'} | Respuestas"
            ans["_review"] = {"part": "answer"}
            out.append(ans)
            continue
        if tipo == "completa_comando":
            out.append({**lam, "_fill": {"part": "question"}})
            ans = {k: v for k, v in lam.items() if k != "id"}
            ans["subtema"] = f"{lam.get('subtema') or 'Completa el comando'} | Respuesta"
            ans["_fill"] = {"part": "answer"}
            out.append(ans)
            continue
        if tipo == "reto_pistas":
            out.append({**lam, "_reto": {"part": "challenge"}})
            sol = {k: v for k, v in lam.items() if k != "id"}
            sol["subtema"] = f"{lam.get('subtema') or 'Reto'} | Solución"
            sol["_reto"] = {"part": "solution"}
            out.append(sol)
            continue
        if tipo == "ordena_pasos":
            out.append({**lam, "_order": {"part": "challenge"}})
            sol = {k: v for k, v in lam.items() if k != "id"}
            sol["subtema"] = f"{lam.get('subtema') or 'Ordena los pasos'} | Solución"
            sol["_order"] = {"part": "solution"}
            out.append(sol)
            continue
        if tipo != "quiz":
            out.append(lam)
            continue
        if lam.get("referencias"):
            lam = {**lam, "_ref_titles": {rid: d.strip_markup(titles.get(rid, "")) for rid in lam["referencias"][:2]}}
        plan = quiz_plan(lam)
        if any(o.get("motivo") for o in lam["alternativas"]):
            fits = plan["mode"] != "rejilla" and _opts_why_h(lam, plan["size"], _quiz_right()[1]) <= QUIZ_BOTTOM - QUIZ_TOP
            plan["why"] = "inline" if fits else "slide"
        out.append({**lam, "_quiz": {**plan, "part": "question"}})
        if plan["mode"] in ("largo", "rejilla"):
            options = {k: v for k, v in lam.items() if k != "id"}
            options["subtema"] = f"{lam.get('subtema') or 'Quiz'} | Alternativas"
            options["_quiz"] = {**plan, "part": "options"}
            out.append(options)
        answer = {k: v for k, v in lam.items() if k != "id"}
        answer["notas"] = lam.get("notas_respuesta") or lam["notas"]
        answer["subtema"] = f"{lam.get('subtema') or 'Quiz'} | Respuesta"
        answer["_quiz"] = {**plan, "part": "answer"}
        out.append(answer)
        if plan.get("why") == "slide":
            pages = _discard_pages(lam, plan["size"])
            for k, letters in enumerate(pages, 1):
                why = {k2: v for k2, v in answer.items() if k2 != "id"}
                why["titular"] = "¿Por qué no las otras?" + (f" ({k} de {len(pages)})" if len(pages) > 1 else "")
                why["subtema"] = f"{lam.get('subtema') or 'Quiz'} | Descartes"
                why["_quiz"] = {**plan, "part": "descartes", "page": k, "letters": letters, "shown_images": pages.shown_images}
                out.append(why)
    return out


class _Pages(list):
    shown_images = True


def _discard_row_h(o: dict[str, Any], size: float) -> float:
    return _opt_h(o, size, d.CONTENT_W) + _why_h(o, d.CONTENT_W) + 0.04 + 0.14


def _discard_opts(lam: dict[str, Any], size: float, images: bool) -> list[dict[str, Any]]:
    """Wrong options for the Descartes slides. Without images, an image is replaced by a short label with the letter."""
    out = []
    for o in lam["alternativas"]:
        if o.get("correcta"):
            continue
        if not images and o.get("imagen"):
            label = f"Opción {o['letra']} (imagen)"
            o = {**{k: v for k, v in o.items() if k != "imagen"}, "texto": f"{o['texto'].strip()}\n\n{label}" if str(o.get("texto", "")).strip() else label}
        out.append(o)
    return out


def _discard_pages(lam: dict[str, Any], size: float) -> _Pages:
    """Wrong options in order, as many slides as needed. Images stay only when everything fits on one slide."""
    room = QUIZ_BOTTOM - QUIZ_TOP + 0.14
    pages = _Pages()
    for images in (True, False):
        pages.clear()
        opts = _discard_opts(lam, size, images)
        used = 0.0
        for o in opts:
            h = _discard_row_h(o, size)
            if h > room:
                raise ValueError(f"El descarte de la alternativa {o['letra']} de '{d.strip_markup(lam.get('titular', ''))}' no cabe en una lámina: acorta su 'motivo'")
            if not pages or used + h > room:
                pages.append([])
                used = 0.0
            pages[-1].append(o["letra"])
            used += h
        pages.shown_images = images
        if len(pages) == 1 or not any(o.get("imagen") for o in lam["alternativas"] if not o.get("correcta")):
            break
    return pages


def _set_alpha(shape: Any, opacity_pct: int) -> None:
    clr = shape._element.spPr.find(qn("a:solidFill"))
    if clr is not None and len(clr):
        etree.SubElement(clr[0], qn("a:alpha"), val=str(opacity_pct * 1000))


def _draw_stem(deck: Deck, slide: Any, lam: dict[str, Any], x: float, y: float, w: float, size: float) -> list[Any]:
    h = _stem_h(lam, size, w)
    k = sum(1 for o in lam["alternativas"] if o.get("correcta"))
    accent = deck.chapter_color(lam.get("capitulo"))
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_content"], line=d.C["border"], radius=0.14, label="!!Quiz stem card")
    bar = d.rect(slide, x, y + 0.14, 0.07, h - 0.28, fill=d.C[accent], label="!!Quiz stem bar")
    label = f"{lam.get('etiqueta_pregunta') or 'Pregunta'}  |  Elige {k}"
    head = d.text(slide, x + QUIZ_PAD, y + QUIZ_PAD - 0.02, w - 2 * QUIZ_PAD, 0.3, label, 12, d.C["text_secondary"], "semibold", label="Quiz label")
    shapes = [card, bar, head]
    sy = y + QUIZ_PAD + 0.36
    sh = _summary_h(lam, w)
    if sh:
        shapes.append(d.text(slide, x + QUIZ_PAD, sy, w - 2 * QUIZ_PAD, sh - 0.08, f"En corto: {lam['resumen'].strip()}", QUIZ_SUMMARY_SIZE, d.C["text_secondary"], "medium", label="Quiz summary"))
        sy += sh
    shapes += _draw_blocks(slide, quiz_stem_blocks(lam), x + QUIZ_PAD, sy, w - 2 * QUIZ_PAD, size, _stem_img_max(w), "stem", lam.get("claves") or [])
    return shapes


def _mark_keys(para: str, claves: list[str]) -> str:
    """Wrap the first occurrence of each key phrase in [[...]] so it renders highlighted."""
    for k in sorted(claves, key=para.find, reverse=True):
        at = para.find(k)
        if at >= 0:
            para = f"{para[:at]}[[{k}]]{para[at + len(k):]}"
    return para


def _draw_blocks(slide: Any, blocks: list[tuple[str, Any]], x: float, y: float, w: float, size: float, max_img_h: float, tag: str, claves: list[str] | None = None) -> list[Any]:
    """Draw text and image blocks top to bottom. Every shape is named '!!Quiz source ...' so the source rules skip it.
    Key phrases of the stem ('claves') are colored and underlined, so the color is not the only cue."""
    shapes = []
    for i, (kind, value) in enumerate(blocks, 1):
        if kind == "text":
            h = _paras_h(value, size, w)
            paras = [_mark_keys(p, claves) for p in value] if claves else value
            box = d.text(slide, x, y, w, h + 0.04, paras, size, d.C["text_primary"], "regular", para_gap_pt=4, markup=bool(claves), label=f"!!Quiz source {tag} {i}")
            for p in box.text_frame.paragraphs if claves else []:
                for r in p.runs:
                    if r.text in claves:
                        r.font.underline = True
            shapes.append(box)
        else:
            iw, h = _quiz_image_box(value, w, max_img_h)
            pic = slide.shapes.add_picture(str(quiz_image_path(value)), Inches(x), Inches(y), Inches(iw), Inches(h))
            pic.line.color.rgb = d.C["border"]
            pic.line.width = Pt(0.75)
            d.name(pic, f"!!Quiz source {tag} image {i}")
            shapes.append(pic)
        y += h + QUIZ_BLOCK_GAP
    return shapes


def _draw_options(slide: Any, lam: dict[str, Any], x: float, y: float, w: float, size: float, highlight_correct: bool = False, deck: Deck | None = None) -> list[dict[str, Any]]:
    """With a deck, the motivo of each wrong option is drawn under its card and kept in row['why']."""
    rows = []
    cy = y
    for o in lam["alternativas"]:
        h = _opt_h(o, size, w)
        letter = o["letra"]
        box = d.rect(slide, x, cy, w, h, fill=d.C["bg_content"], line=d.C["border"], radius=0.1, label=f"!!Quiz option box {letter}")
        chip_y = cy + 0.1 if h > 0.62 else cy + (h - 0.4) / 2
        chip_col = "green" if (highlight_correct and o.get("correcta")) else "blue"
        chip = d.number_chip(slide, x + 0.18, chip_y, 0.4, letter, chip_col, 13)
        d.name(chip, f"!!Quiz option chip {letter}")
        content_h = _blocks_h(_option_blocks(o), size, w - 0.95, QUIZ_OPT_IMG_MAX_H)
        parts = _draw_blocks(slide, _option_blocks(o), x + 0.75, cy + (h - content_h) / 2, w - 0.95, size, QUIZ_OPT_IMG_MAX_H, f"option {letter}")
        row = {"letter": letter, "shapes": [box, chip, *parts], "correct": bool(o.get("correcta")), "y": cy, "h": h, "chip_y": chip_y}
        cy += h + QUIZ_OPT_GAP
        if deck is not None and _why_h(o, w):
            row["why"] = _draw_why(deck, slide, o, x, cy - QUIZ_OPT_GAP + 0.04, w)
            cy += _why_h(o, w) + 0.04
        rows.append(row)
    return rows


def _draw_marks(slide: Any, rows: list[dict[str, Any]], x: float, w: float) -> tuple[list[Any], list[Any]]:
    """Green ring on the right options (preserving the visible letter chip), white veil on the others."""
    marks: list[Any] = []
    boxes: list[Any] = []
    for r in rows:
        if r["correct"]:
            marks.append(d.rect(slide, x - 0.03, r["y"] - 0.03, w + 0.06, r["h"] + 0.06, line=d.C["green"], line_pt=2.75, radius=0.12, label=f"Quiz mark ring {r['letter']}"))
            boxes.append(r["shapes"][0])
        else:
            veil = d.rect(slide, x, r["y"], w, r["h"], fill=d.C["bg_content"], radius=0.1, label=f"Quiz mark veil {r['letter']}")
            _set_alpha(veil, QUIZ_DIM_OPACITY)
            marks.append(veil)
    return marks, boxes


def _draw_explanation(deck: Deck, slide: Any, lam: dict[str, Any], x: float, y: float, w: float, size: float) -> list[Any]:
    h = _expl_h(lam, size, w)
    card = d.rect(slide, x, y, w, h, fill=d.C["bg_content"], line=d.C["green"], line_pt=1.5, radius=0.14, label="Quiz explanation card")
    bar = d.rect(slide, x, y + 0.14, 0.07, h - 0.28, fill=d.C["green"], label="Quiz explanation bar")
    tx, tw = x + 0.3, w - 0.3 - QUIZ_PAD
    ty = y + QUIZ_PAD
    letters = ", ".join(o["letra"] for o in lam["alternativas"] if o.get("correcta"))
    shapes = [card, bar, d.text(slide, tx, ty - 0.02, tw, 0.34, f"Respuesta correcta: {letters}", 15, d.C["text_green"], "semibold", label="Quiz answer head")]
    ty += 0.38
    note = _source_note(lam)
    if note:
        nh = _paras_h([note], 12, tw)
        shapes.append(d.text(slide, tx, ty, tw, nh + 0.02, note, 12, d.C["text_amber"], "medium", label="Quiz source note"))
        ty += nh + 0.08
    paras = _quiz_paras(lam["explicacion"])
    eh = _paras_h(paras, size, tw)
    shapes.append(d.text(slide, tx, ty, tw, eh + 0.04, paras, size, d.C["text_primary"], "regular", para_gap_pt=4, markup=True, label="Quiz explanation"))
    ty += eh + 0.14
    pill_size = float(d.TYPE_SCALE["label.pill"]["size_pt"])
    for rid in (lam.get("referencias") or [])[:2]:
        target, num, ref_lam = deck.by_id[rid]
        label = f"Repasa lámina {num} ▸"
        bw = d.pill_width(label, pill_size, pad=0.16)
        title = d.strip_markup(ref_lam.get("titular") or ref_lam.get("titulo", ""))
        row_h, room = _ref_row(title, tw, bw)
        btns, _ = d.link_button(slide, tx + bw, label, target, True, y=ty + (row_h - d.PILL_H) / 2, return_pair=True)
        shapes.extend(btns)
        shapes.append(d.text(slide, tx + bw + 0.15, ty, room, row_h, title, 12, d.C["text_secondary"], "medium", anchor=MSO_ANCHOR.MIDDLE, spacing=1.0, label="Quiz reference title"))
        ty += row_h
    return shapes


def _click(deck: Deck, slide: Any, shapes: list[Any], effect: str) -> None:
    deck.anims.setdefault(id(slide), []).append({"shapes": [s for s in shapes if s is not None], "effect": effect, "trigger": "click"})


def _after(deck: Deck, slide: Any, shapes: list[Any], effect: str) -> None:
    deck.anims.setdefault(id(slide), []).append({"shapes": [s for s in shapes if s is not None], "effect": effect, "trigger": "after"})


def r_quiz(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Exam question split cleanly: question/options have zero marks, answer slide shows green mark and explanation."""
    plan = lam["_quiz"]
    size, part, mode = plan["size"], plan["part"], plan["mode"]
    style_title(slide, lam["titular"], box=(d.X0, d.Y_TITLE, d.CONTENT_W, 0.6), sizes=QUIZ_TITLE_SIZES, max_lines=1, accent=deck.chapter_color(lam.get("capitulo")))
    rx, rw = _quiz_right()
    if part == "question":
        if mode in ("largo", "rejilla"):
            _after(deck, slide, _draw_stem(deck, slide, lam, d.X0, QUIZ_TOP, d.CONTENT_W, size), "fade")
            return
        stem = _draw_stem(deck, slide, lam, d.X0, QUIZ_TOP, QUIZ_LEFT_W, size)
        _after(deck, slide, stem, "fade")
        rows = _draw_options(slide, lam, rx, QUIZ_TOP, rw, size, highlight_correct=False)
        for r in rows:
            _after(deck, slide, r["shapes"], "fly_up")
        return
    back = 3 if mode in ("largo", "rejilla") and part in ("answer", "descartes") else 2
    if part == "descartes":
        back += plan["page"]
    right_x = deck.badge_left.get(id(slide), d.X1) - (0.12 if id(slide) in deck.badge_left else 0.0)
    d.link_button(slide, right_x, "◂ Ver pregunta", deck.slides[n - back][1], False)
    if part == "options":
        if mode == "rejilla":
            gw = _grid_w()
            hs = [_opt_h(o, size, gw) for o in lam["alternativas"]]
            y = QUIZ_TOP
            for i in range(0, len(lam["alternativas"]), 2):
                pair = lam["alternativas"][i:i + 2]
                for j, o in enumerate(pair):
                    x = d.X0 + j * (gw + 0.3)
                    r = _draw_options(slide, {"alternativas": [o]}, x, y, gw, size, highlight_correct=False)[0]
                    _after(deck, slide, r["shapes"], "fly_up")
                y += max(hs[i:i + 2]) + QUIZ_OPT_GAP
            return
        rows = _draw_options(slide, lam, rx, QUIZ_TOP, rw, size, highlight_correct=False)
        for r in rows:
            _after(deck, slide, r["shapes"], "fly_up")
        return
    if part == "descartes":
        _draw_discards(deck, slide, lam, size, plan)
        return
    if mode == "rejilla":
        right = [o for o in lam["alternativas"] if o.get("correcta")]
        rows = _draw_options(slide, {"alternativas": right}, rx, QUIZ_TOP, rw, size, highlight_correct=True)
        _draw_marks(slide, rows, rx, rw)
        _after(deck, slide, _draw_explanation(deck, slide, lam, d.X0, QUIZ_TOP, QUIZ_LEFT_W, size), "wipe_right")
        return
    rows = _draw_options(slide, lam, rx, QUIZ_TOP, rw, size, highlight_correct=True, deck=deck if plan.get("why") == "inline" else None)
    _draw_marks(slide, rows, rx, rw)
    for r in rows:
        if r.get("why"):
            _after(deck, slide, r["why"], "fade")
    expl = _draw_explanation(deck, slide, lam, d.X0, QUIZ_TOP, QUIZ_LEFT_W, size)
    _after(deck, slide, expl, "wipe_right")


def _draw_discards(deck: Deck, slide: Any, lam: dict[str, Any], size: float, plan: dict[str, Any]) -> None:
    """One row per wrong option of this page, faded with its letter and text, and the reason it fails under it. Each row enters on a click."""
    opts = {o["letra"]: o for o in _discard_opts(lam, size, plan["shown_images"])}
    w = d.CONTENT_W
    y = QUIZ_TOP
    for letter in plan["letters"]:
        o = opts[letter]
        row = _draw_options(slide, {"alternativas": [o]}, d.X0, y, w, size, highlight_correct=False, deck=deck)[0]
        veil = d.rect(slide, d.X0, row["y"], w, row["h"], fill=d.C["bg_content"], radius=0.1, label=f"Quiz discard veil {row['letter']}")
        _set_alpha(veil, QUIZ_DIM_OPACITY)
        _click(deck, slide, [*row["shapes"], veil, *row.get("why", [])], "fade")
        y += _discard_row_h(o, size)


def r_index(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    annex = [(l, s) for l, s in deck.slides if l.get("anexo")]
    ncol = 3 if len(annex) > 4 else 2
    nrow = (len(annex) + ncol - 1) // ncol
    gap = 0.3
    cw = (d.CONTENT_W - gap * (ncol - 1)) / ncol
    ch = min(1.95, (d.Y_BODY_END - d.Y_BODY - gap * (nrow - 1)) / nrow)
    for i, (al, target) in enumerate(annex):
        x = d.X0 + (i % ncol) * (cw + gap)
        y = d.Y_BODY + (i // ncol) * (ch + gap)
        card = d.rect(slide, x, y, cw, ch, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.0, radius=0.14, label=f"Index card {al['codigo']}")
        code = d.pill(slide, x + 0.25, y + 0.25, al["codigo"], d.C["text_blue"], d.C["text_inverse"], d.C["text_blue"], label_name=f"Index code {al['codigo']}")
        t = d.text(slide, x + 0.25, y + 0.68, cw - 0.5, 0.36, al.get("titulo_indice") or al.get("subtema", ""), 15, d.C["text_primary"], "semibold")
        s = d.text(slide, x + 0.25, y + 1.05, cw - 0.5, ch - 1.35, al.get("resumen_indice", ""), 12.5, d.C["text_secondary"], "regular")
        go = d.text(slide, x + cw - 1.3, y + ch - 0.38, 1.05, 0.28, "Ver ▸", 11, d.C["text_blue"], "medium", PP_ALIGN.RIGHT, wrap=False)
        for shp in (card, code, t, s, go):
            shp.click_action.target_slide = target
        deck.anim(slide, [card, code, t, s, go], "dissolve")


def r_progress_map(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    """Where the learner stands inside a chapter: done, current and upcoming blocks on one axis."""
    bloques = lam["bloques"]
    m = len(bloques)
    actual = lam["actual"]
    color = deck.chapter_color(lam.get("capitulo"))
    ay = 3.55
    inset = _progress_inset(m)
    spacing = (d.CONTENT_W - 2 * inset) / (m - 1)
    centers = [d.X0 + inset + i * spacing for i in range(m)]
    alternate = _progress_alternates([b["titulo"] for b in bloques], m)
    # Alternating: odd blocks put the title below the axis, even blocks above it.
    # The "Ahora" pill then sits on the title's side, beyond its last line, so no neighbour title shares its band.
    pill_below = alternate and actual % 2 == 1
    axis = d.line(slide, centers[0], ay, centers[-1], ay, d.C["border"], 3.0, label="Progress axis")
    done_line = d.line(slide, centers[0], ay, centers[actual - 1], ay, d.C[color], 4.0, label="Progress line") if actual > 1 else None
    auto: list[Any] = [axis]
    current_shapes: list[Any] = []
    current_circle: Any = None
    for i, b in enumerate(bloques):
        k = i + 1
        cx = centers[i]
        if k < actual:
            node = d.rect(slide, cx - 0.25, ay - 0.25, 0.5, 0.5, fill=d.C["green"], shape_type=MSO_SHAPE.OVAL, label=f"Progress node {k}")
            check = si.add_icon(slide, "check", cx - 0.15, ay - 0.15, 0.3, d.C["text_inverse"], f"Progress check {k}")
            auto += [node, check]
        elif k == actual:
            current_circle = d.rect(slide, cx - 0.45, ay - 0.45, 0.9, 0.9, fill=d.C["bg_content"], line=d.C[color], line_pt=3.0, shape_type=MSO_SHAPE.OVAL, label=f"Progress node {k}")
            icon = deck.symbol(slide, b.get("icono") or "flag", cx - 0.25, ay - 0.25, 0.5, color, chip=False)
            fill, fg = d.chip_colors(color, 10.5)
            if alternate:
                cur_h = d.line_height_in(14) * len(d.wrap_lines(b["titulo"], 14, _progress_title_width(m, cx, True), d.FONT["semibold"]))
                pill_y = ay + 0.6 + cur_h + 0.08 if pill_below else ay - 0.6 - cur_h - 0.08 - d.PILL_H
            else:
                pill_y = ay - 0.95
            now = d.pill(slide, cx - 0.45, pill_y, "Ahora", fill, fg, w=0.9, label_name="Progress now")
            current_shapes = [current_circle] + icon + [now]
        else:
            node = d.rect(slide, cx - 0.25, ay - 0.25, 0.5, 0.5, fill=d.C["bg_content"], line=d.C["border"], line_pt=1.5, shape_type=MSO_SHAPE.OVAL, label=f"Progress node {k}")
            d.shape_text(node, str(k), 12, d.C["text_secondary"], "semibold")
            auto.append(node)
        tw = _progress_title_width(m, cx, alternate)
        is_current = k == actual
        above = alternate and k % 2 == 0
        if above:
            ty, th, anchor = ay - 1.35, 0.75, MSO_ANCHOR.BOTTOM
        else:
            ty, th, anchor = ay + 0.6, 0.75, MSO_ANCHOR.TOP
        if alternate and is_current:
            th = cur_h
            ty = ay - 0.6 - th if above else ty
        auto.append(d.text(slide, cx - tw / 2, ty, tw, th, b["titulo"], 14 if is_current else 13,
                           d.C["text_primary"] if is_current else d.C["text_secondary"],
                           "semibold" if is_current else "regular", PP_ALIGN.CENTER, anchor=anchor, label=f"Progress title {k}"))
    goal = band(slide, 5.25, 0.7, f"Meta de este bloque: {lam['meta']}", 15, color, "target")
    _after(deck, slide, auto, "fade")
    if done_line is not None:
        _after(deck, slide, [done_line], "wipe_right")
    _after(deck, slide, current_shapes, "zoom")
    _after(deck, slide, [current_circle], "pulse")
    _after(deck, slide, goal, "wipe_right")


def r_timeline(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    if lam["tipo"] == "mapa_progreso":
        return r_progress_map(deck, slide, lam, n)
    phases = lam["fases"]
    count = len(phases)
    ax0, ax1, ay = d.X0 + 0.15, d.X1 - 0.1, 4.12
    seg = (ax1 - ax0) / count
    for i, f in enumerate(phases):
        col = color_name(f.get("color") or f.get("color_hex"), CHAPTER_COLORS[i % 4])
        x = ax0 + i * seg
        last = i == count - 1
        axis = d.line(slide, x, ay, x + seg - (0.05 if not last else 0.0), ay, d.C[col], 4.0, dash=last and bool(f.get("continuo", True)), arrow=last, label=f"Axis {i + 1}")
        node = d.rect(slide, x - 0.17, ay - 0.17, 0.34, 0.34, fill=d.C[col], line=d.C["bg_content"], line_pt=2.0, shape_type=MSO_SHAPE.OVAL, label=f"Node {i + 1}")
        up = i % 2 == 0
        cw = seg * 1.55 if count > 1 else seg
        cw = min(cw, ax1 - x)
        hz = f.get("horizonte", "")
        sym: list[Any] = []
        nx = x
        if f.get("icono"):
            sym = deck.symbol(slide, f["icono"], x, (2.58 if up else 5.0), 0.42, col)
            nx = x + 0.52
        name, nw = f.get("fase", ""), cw - (nx - x)
        ns = next((sz for sz in (16, 15, 14, 13) if len(d.wrap_lines(name, sz, nw, d.FONT["semibold"])) == 1), 13)
        nh = len(d.wrap_lines(name, ns, nw, d.FONT["semibold"])) * d.line_height_in(ns)
        if up:
            tick = d.line(slide, x, ay - 0.2, x, 3.72, d.C["border"], 1.0)
            ph = d.pill(slide, x, 2.2, hz, d.C["bg_content"], d.text_color(col, 10.5, True), d.C[col], 1.0, label_name=f"Horizon {i + 1}") if hz else None
            name_t = d.text(slide, nx, 2.62, nw, max(0.36, nh), name, ns, d.C["text_primary"], "semibold")
            by = max(2.98, 2.62 + nh + 0.06)
            body = d.text(slide, x, by, cw, 3.73 - by, f.get("entregable", ""), 13, d.C["text_secondary"], "regular")
        else:
            tick = d.line(slide, x, ay + 0.2, x, 4.52, d.C["border"], 1.0)
            ph = d.pill(slide, x, 4.62, hz, d.C["bg_content"], d.text_color(col, 10.5, True), d.C[col], 1.0, label_name=f"Horizon {i + 1}") if hz else None
            name_t = d.text(slide, nx, 5.04, nw, max(0.36, nh), name, ns, d.C["text_primary"], "semibold")
            by = max(5.4, 5.04 + nh + 0.06)
            body = d.text(slide, x, by, cw, 6.3 - by, f.get("entregable", ""), 13, d.C["text_secondary"], "regular")
        deck.anim(slide, [axis], "wipe_right")
        deck.anim(slide, [node], "zoom", follow=True)
        deck.anim(slide, [tick, ph, name_t, body] + sym, "fade", follow=True)


def r_closure(deck: Deck, slide: Any, lam: dict[str, Any], n: int) -> None:
    concl = lam.get("conclusion", "")
    s = d.fit_size(concl, d.CONTENT_W, 0.85, (19, 18, 17, 16), d.FONT["medium"], 1.15)
    d.text(slide, d.X0, d.Y_BODY, d.CONTENT_W, 0.95, concl, s, d.C["text_primary"], "medium", spacing=1.15, markup=True, label="Executive conclusion")
    dec = lam.get("decisiones") or [{"decision": r[0], "responsable": r[1], "semana": r[2]} for r in lam.get("acciones", [])]
    cols = ["blue", "green", "yellow"]
    gap = 0.35
    cw = (d.CONTENT_W - gap * (len(dec) - 1)) / len(dec)
    y, h = 3.35, 2.45
    for i, item in enumerate(dec):
        x = d.X0 + i * (cw + gap)
        col = cols[i % 3]
        card = d.rect(slide, x, y, cw, h, fill=d.C["bg_content"], line=d.C[col], line_pt=2.0, radius=0.14, label=f"Decision {i + 1}")
        chip = deck.symbol(slide, item["icono"], x + 0.28, y + 0.28, 0.46, col) if item.get("icono") else d.number_chip(slide, x + 0.28, y + 0.28, 0.46, str(i + 1), col, 13)
        text_dec = re.sub(r"^\d+\.\s*", "", item["decision"])
        t = d.text(slide, x + 0.28, y + 0.9, cw - 0.56, 0.85, text_dec, 15, d.C["text_primary"], "semibold")
        r1 = d.text(slide, x + 0.28, y + 1.7, cw - 0.56, 0.26, lam.get("etiqueta_responsable", "Responsable"), 11, d.C["text_secondary"], "medium")
        r2 = d.text(slide, x + 0.28, y + 1.94, cw - 0.56, 0.4, item["responsable"], 13, d.C["text_primary"], "regular")
        wk = d.pill(slide, x + cw - 0.28 - d.pill_width(item["semana"]), y + 0.35, item["semana"], d.C["bg_content"], d.text_color(col, 10.5, True), d.C[col], label_name=f"Week {i + 1}")
        deck.anim(slide, [card, *(chip if isinstance(chip, list) else [chip]), t, r1, r2, wk], "split")
    deck.credit_box = slide


RENDERERS: dict[str, Callable[..., None]] = {
    "M01_Cover_Dark": r_cover,
    "M02_Section_Break": r_section,
    "M03_Executive_KPI_Hero": r_kpi,
    "M04_Agenda_Pills": r_agenda,
    "M05_Architecture_Flow": r_architecture,
    "M06_Before_After_Split": r_before_after,
    "M07_Layered_Stack_Detail": r_layers,
    "M08_Financial_Chart": r_financial,
    "M09_Phased_Pillars": r_pillars,
    "M10_Risk_Cards_Grid": r_cards,
    "M11_Timeline_Roadmap": r_timeline,
    "M12_Decision_Closure": r_closure,
}

DEFAULT_SUBTOPIC = {
    "concepto_visual": "Concepto",
    "kpi_heroe": "Resumen ejecutivo",
    "resumen_impacto": "Resumen ejecutivo",
    "arquitectura": "Vista lógica",
    "antes_despues": "Comparativa",
    "tabla": "Comparativa",
    "comparativa": "Comparativa",
    "capas": "Seguridad",
    "caso_financiero": "Caso financiero",
    "pilares": "Alcance",
    "riesgos": "Riesgos",
    "hoja_de_ruta": "Hoja de ruta",
    "ruta_pasos": "Hoja de ruta",
    "mapa_progreso": "Mapa del capítulo",
    "cierre": "Decisiones",
    "quiz": "Quiz",
    "prediccion": "Predice",
    "pausa": "Pausa",
    "codigo_paso": "Código",
    "caza_error": "Caza el error",
    "terminal_paso": "Terminal",
    "linea_instancias": "Instancias",
    "anatomia_pregunta": "Anatomía de pregunta",
    "completa_comando": "Completa el comando",
    "matriz_permisos": "Matriz de permisos",
    "ordena_pasos": "Ordena los pasos",
    "mito_realidad": "Mito o realidad",
    "flujo_eventos": "Flujo de eventos",
    "arbol_decision": "Decisión",
    "origen": "Origen",
    "maqueta": "Maqueta",
    "laboratorio_prompt": "Laboratorio de prompt",
    "selector_modelo": "Selector de modelo",
    "anatomia_agente": "Anatomía de agente",
    "bucle_reconciliacion": "Bucle de reconciliación",
    "selector_etiquetas": "Selector de etiquetas",
    "rollout_en_vivo": "Despliegue en vivo",
    "detective_sintomas": "Detective de síntomas",
    "reto_pistas": "Reto con pistas",
}


# ---------------------------------------------------------------------------
# Credits, buttons and deck assembly
# ---------------------------------------------------------------------------

FONT_LICENSES = {
    "Plus Jakarta Sans": "Plus Jakarta Sans (SIL OFL 1.1)",
    "Roboto": "Roboto (SIL OFL 1.1)",
    "Roboto Mono": "Roboto Mono (SIL OFL 1.1)",
}
ICON_CREDITS = {
    "core": "iconos Core 2026",
    "category": "iconos de Categoría 2026",
    "legacy": "iconos Legacy aprobados",
    "community": "SVG Repo (iconos complementarios en assets/icons/community)",
}
MATERIAL_CREDIT = "Material Symbols (Apache 2.0)"
PHOTO_CREDIT = "Fotografías con autor, licencia y fuente en las notas de cada lámina y en CREDITS.md"


def used_font_families(prs: Presentation) -> list[str]:
    fams: set[str] = set()
    for slide in prs.slides:
        for shp in slide.shapes:
            if not shp.has_text_frame:
                continue
            for p in shp.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.strip() and r.font.name:
                        base = r.font.name
                        for root in ("Plus Jakarta Sans", "Roboto Mono", "Roboto"):
                            if base.startswith(root):
                                fams.add(root)
                                break
    order = ["Plus Jakarta Sans", "Roboto", "Roboto Mono"]
    return [f for f in order if f in fams]


def credits_text(fonts: list[str], icon_sets: set[str], photos: bool = False) -> str:
    font_part = ", ".join(FONT_LICENSES[f] for f in fonts)
    icons = [ICON_CREDITS[k] for k in ("core", "category", "legacy") if k in icon_sets]
    icon_part = f"Google Cloud ({', '.join(icons)}) de cloud.google.com/icons" if icons else ""
    parts = [f"Tipografías {font_part}"]
    if icon_part:
        parts.append(icon_part)
    if "community" in icon_sets:
        parts.append(ICON_CREDITS["community"])
    if "material" in icon_sets:
        parts.append(MATERIAL_CREDIT)
    if photos:
        parts.append(PHOTO_CREDIT)
    parts.append("Gráficos decorativos originales de la plantilla")
    parts.append("Marcas de Google LLC, plantilla comunitaria independiente")
    return "Créditos: " + " | ".join(parts) + "."


def slide_visible_text(slide: Any, footnotes: bool = True) -> str:
    chunks = []
    for shp in slide.shapes:
        if not shp.has_text_frame or shp.name.startswith(("Link ", "Credits line", "!!Footer", "!!Quiz source")):
            continue
        if not footnotes and shp.name == "Term footnote":
            continue
        chunks.append(shp.text_frame.text)
    return "\n".join(chunks)


def term_variants(term: str) -> list[str]:
    return [t.strip() for t in re.split(r"\s*/\s*", term) if t.strip()]


def term_in_text(term: str, text: str) -> bool:
    for v in term_variants(term):
        if re.search(rf"(?<![\w]){re.escape(v)}(?![\w])", text, re.IGNORECASE):
            return True
    return False


FOOTNOTE_SEP = "   |   "
FOOTNOTE_SIZES = (10.5, 10, 9.5)
FOOTNOTE_MAX_LINES = 2
FOOTNOTE_SPACING = 1.1
FOOTNOTE_ONE_LINE_H = 0.28
FOOTNOTE_SAFETY = 0.15  # the term runs are semibold, wider than the regular font used to measure


def footnote_layout(items: list[str]) -> tuple[float | None, int, set[int]]:
    """Fit the definitions in one line, else in two lines broken between terms, else wrapped freely.

    Returns (size, lines, indexes that start a new line). Size is None when two lines are not enough.
    """
    room = d.CONTENT_W - FOOTNOTE_SAFETY
    fits = lambda parts, s: d.text_width_in(FOOTNOTE_SEP.join(parts), s) <= room  # noqa: E731
    for s in FOOTNOTE_SIZES:
        if fits(items, s):
            return s, 1, set()
    for s in FOOTNOTE_SIZES:
        for k in range(1, len(items)):
            if fits(items[:k], s) and fits(items[k:], s):
                return s, 2, {k}
    for s in FOOTNOTE_SIZES:
        n = len(d.wrap_lines(FOOTNOTE_SEP.join(items), s, room))
        if n <= FOOTNOTE_MAX_LINES:
            return s, n, set()
    return None, 0, set()


def first_mention_footnotes(deck: Deck) -> None:
    """Define each dictionary term (acronyms and English concepts) once, at the foot of the slide where it first appears."""
    if not deck.terms:
        return
    defined = set()
    pending_order = list(deck.terms)
    for idx, (lam, slide) in enumerate(deck.slides, 1):
        if lam["tipo"] in ("portada", "cierre"):
            continue
        text = slide_visible_text(slide, footnotes=False)
        new = [t for t in pending_order if t not in defined and term_in_text(t, text)]
        inplace = [t for t in new if any(term_in_text(t, name) for name in deck.inplace.get(id(slide), set()))]
        defined.update(inplace)
        new = [t for t in new if t not in inplace][:3]
        if not new:
            continue
        on_color = lam["tipo"] == "portadilla_capitulo"
        fg = d.chip_colors(deck.chapter_color(lam.get("capitulo")), 10.5)[1] if on_color else d.C["text_secondary"]
        size, lines, wrap = footnote_layout([f"{t}: {deck.terms[t].rstrip('.')}" for t in new])
        if size is None:
            raise ValueError(f"La nota al pie de {new} no cabe en {FOOTNOTE_MAX_LINES} líneas: acorta las definiciones")
        h = FOOTNOTE_ONE_LINE_H if lines == 1 else lines * d.line_height_in(size, FOOTNOTE_SPACING) + 0.06
        box = slide.shapes.add_textbox(Inches(d.X0), Inches(d.Y_FOOTER - 0.04 - h), Inches(d.CONTENT_W), Inches(h))
        tf = box.text_frame
        tf.word_wrap = lines > 1
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE if lines == 1 else MSO_ANCHOR.BOTTOM
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        for i, t in enumerate(new):
            if i in wrap:
                p = tf.add_paragraph()
            elif i:
                sep = p.add_run()
                sep.text = FOOTNOTE_SEP
                d._style_run(sep, size, fg, d.FONT["regular"])
            if lines > 1:
                p.line_spacing = FOOTNOTE_SPACING
            r1 = p.add_run()
            r1.text = f"{t}: "
            d._style_run(r1, size, fg, d.FONT["semibold"])
            r2 = p.add_run()
            r2.text = deck.terms[t].rstrip(".")
            d._style_run(r2, size, fg, d.FONT["regular"])
        d.name(box, "Term footnote")
        defined.update(new)
        deck.anim(slide, [box], "fade", follow=True)
    used = [t for t in deck.terms if any(term_in_text(t, slide_visible_text(s, footnotes=False)) for _, s in deck.slides)]
    missing = [t for t in used if t not in defined]
    if missing:
        raise ValueError(f"Términos sin nota al pie en su primera aparición (más de 3 nuevos en una lámina): {missing}")
    orphans = [t for t in deck.terms if t not in used]
    if orphans:
        raise ValueError(f"Términos definidos en 'terminos' que no aparecen en ninguna lámina: {orphans}")


def add_buttons(deck: Deck, slide: Any, lam: dict[str, Any]) -> None:
    tipo = lam["tipo"]
    if tipo in ("portada", "portadilla_capitulo", "agenda"):
        return
    right = deck.badge_left.get(id(slide), d.X1)
    if id(slide) in deck.badge_left:
        right -= 0.12
    idx = deck.special.get("indice_qa")
    close = deck.special.get("cierre")
    buttons: list[tuple[str, Any, bool]] = []
    if tipo == "cierre" and idx is not None:
        buttons.append(("Índice Q&A ▸", idx, True))
    if tipo == "indice_qa" and close is not None:
        buttons.append(("◂ Cierre", close, False))
    if lam.get("anexo"):
        if close is not None:
            buttons.append(("◂ Cierre", close, False))
        if idx is not None:
            buttons.append(("◂ Índice Q&A", idx, False))
    refs = lam.get("respaldos") or []
    if refs:
        label = f"Ver {refs[0]} ▸" if len(refs) == 1 else f"Ver {refs[0]}–{refs[-1]} ▸"
        buttons.append((label, deck.by_code[refs[0]], True))
    for label, target, primary in buttons:
        _, right = d.link_button(slide, right, label, target, primary)
        right -= 0.12


def render_deck(spec: dict[str, Any], catalog: dict[str, Any] | None = None) -> Presentation:
    catalog = catalog or load_catalog()
    spec = normalize_spec(spec)
    if spec.get("tipografia") == "roboto":
        d.use_font_profile("roboto")
    validate_spec(spec, catalog)
    prs = Presentation()
    prs.slide_width = Inches(d.SLIDE_W)
    prs.slide_height = Inches(d.SLIDE_H)
    apply_theme(prs)
    props = prs.core_properties
    props.title = d.strip_markup(spec["titulo_presentacion"])
    props.author = spec.get("organizacion_autora") or "gcp-pptx-template"
    props.keywords = "siglas_comunes: " + ", ".join(spec.get("siglas_comunes", []))
    layouts = build_masters(prs)
    deck = Deck(spec, catalog)

    for lam in expand_quiz(spec["laminas"]):
        lname = TYPE_TO_LAYOUT[lam["tipo"]]
        slide = prs.slides.add_slide(layouts[lname])
        prune_placeholders(slide)
        deck.slides.append((lam, slide))
        if lam.get("id"):
            deck.by_id[lam["id"]] = (slide, len(deck.slides), lam)
        if lam.get("anexo"):
            deck.by_code[lam["codigo"]] = slide
        if lam["tipo"] in ("indice_qa", "cierre"):
            deck.special[lam["tipo"]] = slide

    for number, (lam, slide) in enumerate(deck.slides, 1):
        lname = TYPE_TO_LAYOUT[lam["tipo"]]
        if lname not in ("M01_Cover_Dark", "M02_Section_Break", "M04_Agenda_Pills"):
            if lam.get("anexo"):
                section, sub, accent = "Anexo", f"{lam['codigo']} {lam.get('titulo_indice', '')}".strip(), "text_secondary"
            elif lam["tipo"] == "indice_qa":
                section, sub, accent = "Anexo", "Índice Q&A", "text_secondary"
            else:
                section = deck.chapters[lam["capitulo"] - 1]
                sub, accent = lam.get("subtema") or DEFAULT_SUBTOPIC.get(lam["tipo"], ""), deck.chapter_color(lam["capitulo"])
            content_chrome(deck, slide, lam, number, section, sub, accent)
        RENDERERS[lname](deck, slide, lam, number)
        if lam.get("progreso") and lname not in ("M01_Cover_Dark", "M02_Section_Break", "M04_Agenda_Pills"):
            footer_progress(deck, slide, lam)
        notes = lam["notas"]
        if deck.photo_notes.get(id(slide)):
            notes += "\n\nCRÉDITO DE FOTO (no se muestra en la lámina): " + " | ".join(deck.photo_notes[id(slide)])
        d.set_notes(slide, notes)

    first_mention_footnotes(deck)
    for lam, slide in deck.slides:
        add_buttons(deck, slide, lam)

    if deck.credit_box is not None and spec.get("creditos_incluidos", True):
        frame = deck.credit_box.notes_slide.notes_text_frame
        frame.text = frame.text + "\n\nCRÉDITOS DEL ARCHIVO (detalle y fuentes en CREDITS.md): " + credits_text(used_font_families(prs), deck.icon_sets, bool(deck.photos_used))

    _motion_and_sections(deck, prs, spec)
    return prs


def _motion_and_sections(deck: Deck, prs: Presentation, spec: dict[str, Any]) -> None:
    trans = spec.get("transiciones", {})
    mode = trans.get("modo", "morph_y_fade")
    anims_on = trans.get("animaciones_progresivas", True)
    prev = None
    for lam, slide in deck.slides:
        tipo = lam["tipo"]
        if prev is None or mode != "morph_y_fade":
            pm.set_transition_fade(slide, speed="med")
        elif prev["tipo"] == "portada":
            pm.set_transition_p14(slide, "reveal", {"thruBlk": "0", "dir": "r"})  # smooth reveal out of the dark cover
        elif tipo == "cierre":
            pm.set_transition_p14(slide, "doors", {"dir": "vert"})  # doors open onto the decisions
        elif tipo == "indice_qa":
            pm.set_transition_p14(slide, "prism", {"dir": "u"})  # turn into the annex
        elif lam.get("anexo"):
            pm.set_transition_p14(slide, "gallery", {"dir": "l"})  # flip through the backups
        elif tipo == "quiz" and lam["_quiz"]["part"] in ("options", "answer", "descartes"):
            pm.set_transition_morph(slide, speed="med")  # the options stay and the explanation replaces the question
        elif tipo == "prediccion" and (lam.get("_pred") or {}).get("part") == "answer":
            pm.set_transition_morph(slide, speed="med")
        elif tipo == "ordena_pasos" and (lam.get("_order") or {}).get("part") == "solution":
            pm.set_transition_morph(slide, speed="med")
        elif tipo in ("repaso", "repaso_progresivo") and (lam.get("_review") or {}).get("part") == "answer":
            pm.set_transition_morph(slide, speed="med")
        elif tipo == "completa_comando" and (lam.get("_fill") or {}).get("part") == "answer":
            pm.set_transition_morph(slide, speed="med")
        elif tipo == "reto_pistas" and (lam.get("_reto") or {}).get("part") == "solution":
            pm.set_transition_morph(slide, speed="med")
        elif tipo == "quiz":
            pm.set_transition_p14(slide, "gallery", {"dir": "r"})  # turn the page to the next question
        else:
            pm.set_transition_morph(slide, speed="slow")  # chapter icon and pill travel with Morph
        prev = lam
        steps = deck.anims.get(id(slide))
        if anims_on and steps:
            pm.set_slide_animations(slide, steps)

    sections: list[tuple[str, list[int]]] = []
    current: tuple[str, list[int]] | None = None
    for i, (lam, _) in enumerate(deck.slides):
        if lam.get("anexo") or lam["tipo"] == "indice_qa":
            label = "Anexo Q&A"
        elif lam["tipo"] in ("portada", "agenda", "mapa_mental"):
            label = "Inicio"
        else:
            ch = lam["capitulo"]
            label = f"{ch}. {deck.chapters[ch - 1]}"
        if current is None or current[0] != label:
            current = (label, [])
            sections.append(current)
        current[1].append(i)
    pm.add_native_sections(prs, sections)


