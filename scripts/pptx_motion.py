#!/usr/bin/env python3
"""Helpers OOXML puros para transiciones (Morph/Fade), animaciones, secciones nativas y barras de capitulos/subsecciones."""

from __future__ import annotations

import itertools
import uuid
from typing import Any

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"

SECTION_EXT_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"

NSMAP_MORPH = {"p": P_NS, "mc": MC_NS, "p159": P159_NS}
NSMAP_P = {"p": P_NS}
NSMAP_P14 = {"p": P_NS, "p14": P14_NS}


def set_shape_name(shape: Any, name: str) -> Any:
    """Asigna el nombre de forma (ej. prefijo '!!') en p:cNvPr para emparejamiento Morph."""
    shape.name = name
    return shape


def _remove_existing_transitions(sld_el) -> None:
    for child in list(sld_el):
        if child.tag == f"{{{P_NS}}}transition":
            sld_el.remove(child)
        elif child.tag == f"{{{MC_NS}}}AlternateContent":
            if child.find(f".//{{{P_NS}}}transition") is not None:
                sld_el.remove(child)


def _insert_before_tags(parent, element, before_tags: tuple[str, ...]) -> None:
    for idx, child in enumerate(list(parent)):
        if child.tag in before_tags:
            parent.insert(idx, element)
            return
    parent.append(element)


def set_transition_morph(slide: Any, speed: str = "slow", option: str = "byObject") -> None:
    """Aplica transicion Transformacion (Morph) con respaldo Fade compatible con versiones previas."""
    sld = slide._element
    _remove_existing_transitions(sld)

    alt = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap=NSMAP_MORPH)
    choice = etree.SubElement(alt, f"{{{MC_NS}}}Choice", Requires="p159")
    tr_choice = etree.SubElement(choice, f"{{{P_NS}}}transition", spd=speed)
    etree.SubElement(tr_choice, f"{{{P159_NS}}}morph", option=option)

    fallback = etree.SubElement(alt, f"{{{MC_NS}}}Fallback")
    tr_fb = etree.SubElement(fallback, f"{{{P_NS}}}transition", spd=speed)
    etree.SubElement(tr_fb, f"{{{P_NS}}}fade")

    _insert_before_tags(sld, alt, (f"{{{P_NS}}}timing", f"{{{P_NS}}}extLst"))


def set_transition_fade(slide: Any, speed: str = "med") -> None:
    """Aplica transicion Desvanecer (Fade) limpia y sobria."""
    sld = slide._element
    _remove_existing_transitions(sld)

    tr = etree.Element(f"{{{P_NS}}}transition", nsmap=NSMAP_P, spd=speed)
    etree.SubElement(tr, f"{{{P_NS}}}fade")

    _insert_before_tags(sld, tr, (f"{{{P_NS}}}timing", f"{{{P_NS}}}extLst"))


def _build_entrance_anim_par(
    ctn_id_gen,
    spid: int,
    node_type: str,
    effect: str,
    delay_ms: int = 0,
) -> etree._Element:
    if effect == "wipe_right":
        preset_id, preset_subtype, filt, dur = "22", "8", "wipe(left)", "380"
    else:
        preset_id, preset_subtype, filt, dur = "10", "0", "fade", "400"

    par = etree.Element(f"{{{P_NS}}}par")
    ctn = etree.SubElement(
        par,
        f"{{{P_NS}}}cTn",
        id=str(next(ctn_id_gen)),
        presetID=preset_id,
        presetClass="entr",
        presetSubtype=preset_subtype,
        fill="hold",
        grpId="0",
        nodeType=node_type,
    )
    st = etree.SubElement(ctn, f"{{{P_NS}}}stCondLst")
    etree.SubElement(st, f"{{{P_NS}}}cond", delay=str(delay_ms))
    children = etree.SubElement(ctn, f"{{{P_NS}}}childTnLst")

    # 1. Visibilidad inmediata
    s_el = etree.SubElement(children, f"{{{P_NS}}}set")
    bhvr_s = etree.SubElement(s_el, f"{{{P_NS}}}cBhvr")
    ctn_s = etree.SubElement(bhvr_s, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur="1", fill="hold")
    st_s = etree.SubElement(ctn_s, f"{{{P_NS}}}stCondLst")
    etree.SubElement(st_s, f"{{{P_NS}}}cond", delay="0")
    tgt_s = etree.SubElement(bhvr_s, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_s, f"{{{P_NS}}}spTgt", spid=str(spid))
    attr_lst = etree.SubElement(bhvr_s, f"{{{P_NS}}}attrNameLst")
    attr = etree.SubElement(attr_lst, f"{{{P_NS}}}attrName")
    attr.text = "style.visibility"
    to_el = etree.SubElement(s_el, f"{{{P_NS}}}to")
    etree.SubElement(to_el, f"{{{P_NS}}}strVal", val="visible")

    # 2. Efecto visual de entrada
    anim = etree.SubElement(children, f"{{{P_NS}}}animEffect", transition="in", filter=filt)
    bhvr_a = etree.SubElement(anim, f"{{{P_NS}}}cBhvr")
    etree.SubElement(bhvr_a, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur=dur)
    tgt_a = etree.SubElement(bhvr_a, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_a, f"{{{P_NS}}}spTgt", spid=str(spid))

    return par


def _build_pulse_anim_par(
    ctn_id_gen,
    spid: int,
    node_type: str,
    delay_ms: int = 0,
) -> etree._Element:
    par = etree.Element(f"{{{P_NS}}}par")
    ctn = etree.SubElement(
        par,
        f"{{{P_NS}}}cTn",
        id=str(next(ctn_id_gen)),
        presetID="26",
        presetClass="emph",
        presetSubtype="0",
        fill="hold",
        grpId="0",
        nodeType=node_type,
    )
    st = etree.SubElement(ctn, f"{{{P_NS}}}stCondLst")
    etree.SubElement(st, f"{{{P_NS}}}cond", delay=str(delay_ms))
    children = etree.SubElement(ctn, f"{{{P_NS}}}childTnLst")

    scale = etree.SubElement(children, f"{{{P_NS}}}animScale")
    bhvr = etree.SubElement(scale, f"{{{P_NS}}}cBhvr")
    etree.SubElement(bhvr, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur="300", autoRev="1", fill="hold")
    tgt = etree.SubElement(bhvr, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt, f"{{{P_NS}}}spTgt", spid=str(spid))
    etree.SubElement(scale, f"{{{P_NS}}}by", x="104000", y="104000")

    return par


def set_slide_animations(slide: Any, steps: list[dict[str, Any]]) -> None:
    """Construye el arbol OOXML <p:timing> + <p:bldLst> para revelacion progresiva al clic o tras transicion.

    Cada paso en `steps`:
      {"shapes": [shape, ...], "effect": "fade"|"wipe_right"|"pulse", "trigger": "click"|"after"}
    """
    sld = slide._element
    for child in list(sld):
        if child.tag == f"{{{P_NS}}}timing":
            sld.remove(child)

    valid_steps = [st for st in steps if st.get("shapes")]
    if not valid_steps:
        return

    ids = itertools.count(1)
    timing = etree.Element(f"{{{P_NS}}}timing", nsmap=NSMAP_P)
    tn_lst = etree.SubElement(timing, f"{{{P_NS}}}tnLst")

    root_par = etree.SubElement(tn_lst, f"{{{P_NS}}}par")
    root_ctn = etree.SubElement(
        root_par,
        f"{{{P_NS}}}cTn",
        id=str(next(ids)),
        dur="indefinite",
        restart="never",
        nodeType="tmRoot",
    )
    root_children = etree.SubElement(root_ctn, f"{{{P_NS}}}childTnLst")

    seq = etree.SubElement(root_children, f"{{{P_NS}}}seq", concurrent="1", nextAc="seek")
    seq_ctn = etree.SubElement(seq, f"{{{P_NS}}}cTn", id=str(next(ids)), dur="indefinite", nodeType="mainSeq")
    seq_children = etree.SubElement(seq_ctn, f"{{{P_NS}}}childTnLst")

    bld_spids: list[int] = []
    seen_spids: set[int] = set()

    for step in valid_steps:
        shapes = step["shapes"]
        effect = step.get("effect", "fade")
        trigger = step.get("trigger", "click")
        first_node_type = "afterEffect" if trigger == "after" else "clickEffect"

        outer_par = etree.SubElement(seq_children, f"{{{P_NS}}}par")
        outer_ctn = etree.SubElement(outer_par, f"{{{P_NS}}}cTn", id=str(next(ids)), fill="hold")
        outer_st = etree.SubElement(outer_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(outer_st, f"{{{P_NS}}}cond", delay="indefinite")
        if trigger == "after":
            cond_begin = etree.SubElement(outer_st, f"{{{P_NS}}}cond", evt="onBegin", delay="0")
            etree.SubElement(cond_begin, f"{{{P_NS}}}tn", val="2")
        outer_children = etree.SubElement(outer_ctn, f"{{{P_NS}}}childTnLst")

        mid_par = etree.SubElement(outer_children, f"{{{P_NS}}}par")
        mid_ctn = etree.SubElement(mid_par, f"{{{P_NS}}}cTn", id=str(next(ids)), fill="hold")
        mid_st = etree.SubElement(mid_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(mid_st, f"{{{P_NS}}}cond", delay="0")
        mid_children = etree.SubElement(mid_ctn, f"{{{P_NS}}}childTnLst")

        for s_idx, sh in enumerate(shapes):
            spid = int(sh.shape_id)
            if spid not in seen_spids:
                seen_spids.add(spid)
                bld_spids.append(spid)
            nt = first_node_type if s_idx == 0 else "withEffect"
            if effect == "pulse":
                anim_par = _build_pulse_anim_par(ids, spid, nt, delay_ms=0)
            else:
                anim_par = _build_entrance_anim_par(ids, spid, nt, effect=effect, delay_ms=0)
            mid_children.append(anim_par)

    prev_lst = etree.SubElement(seq, f"{{{P_NS}}}prevCondLst")
    prev_cond = etree.SubElement(prev_lst, f"{{{P_NS}}}cond", evt="onPrev", delay="0")
    etree.SubElement(prev_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(prev_cond[0], f"{{{P_NS}}}sldTgt")

    next_lst = etree.SubElement(seq, f"{{{P_NS}}}nextCondLst")
    next_cond = etree.SubElement(next_lst, f"{{{P_NS}}}cond", evt="onNext", delay="0")
    tgt_next = etree.SubElement(next_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_next, f"{{{P_NS}}}sldTgt")

    bld_lst = etree.SubElement(timing, f"{{{P_NS}}}bldLst")
    for spid in bld_spids:
        etree.SubElement(bld_lst, f"{{{P_NS}}}bldP", spid=str(spid), grpId="0", animBg="1")

    _insert_before_tags(sld, timing, (f"{{{P_NS}}}extLst",))


def add_native_sections(prs: Presentation, sections: list[tuple[str, list[int]]]) -> None:
    """Agrega secciones nativas <p14:sectionLst> en ppt/presentation.xml usando slide_id reales."""
    pres_el = prs.element
    ext_lst = pres_el.find(f"{{{P_NS}}}extLst")
    if ext_lst is None:
        ext_lst = etree.SubElement(pres_el, f"{{{P_NS}}}extLst")

    for child in list(ext_lst):
        if child.get("uri") == SECTION_EXT_URI:
            ext_lst.remove(child)

    ext = etree.SubElement(ext_lst, f"{{{P_NS}}}ext", uri=SECTION_EXT_URI)
    sec_lst = etree.SubElement(ext, f"{{{P14_NS}}}sectionLst", nsmap={"p14": P14_NS})

    for sec_name, slide_indices in sections:
        sec_guid = "{" + str(uuid.uuid4()).upper() + "}"
        sec = etree.SubElement(sec_lst, f"{{{P14_NS}}}section", name=sec_name, id=sec_guid)
        sld_id_lst = etree.SubElement(sec, f"{{{P14_NS}}}sldIdLst")
        for s_idx in slide_indices:
            sld_id = prs.slides[s_idx].slide_id
            etree.SubElement(sld_id_lst, f"{{{P14_NS}}}sldId", id=str(sld_id))


def add_chapter_nav_bar(
    slide: Any,
    chapters: list[str],
    active_idx: int | None,
    colors: dict[str, RGBColor],
    font_mono: str,
    extra_label: str | None = None,
) -> None:
    """Barra superior de capitulos con indicador deslizante '!!Nav active' para Morph y kicker sin bordes."""
    if extra_label is not None:
        accent_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.60), Inches(0.11), Inches(0.06), Inches(0.25)
        )
        accent_bar.fill.solid()
        accent_bar.fill.fore_color.rgb = colors["blue"]
        accent_bar.line.fill.background()
        set_shape_name(accent_bar, "!!Extra nav bar")

        lbl = slide.shapes.add_textbox(Inches(0.72), Inches(0.10), Inches(5.60), Inches(0.27))
        tf = lbl.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)
        tf.margin_top = Inches(0.0)
        tf.margin_bottom = Inches(0.0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = extra_label
        r.font.name = font_mono
        r.font.size = Pt(10.5)
        r.font.bold = True
        r.font.color.rgb = colors["blue"]
        set_shape_name(lbl, "!!Extra nav label")
        return

    n = len(chapters)
    gap = 0.14
    pill_w = (12.133 - gap * (n - 1)) / n
    inactive_col = colors.get("gray_text", colors["tech_gray"])
    for idx, label in enumerate(chapters):
        x = 0.6 + idx * (pill_w + gap)
        is_active = idx == active_idx

        lbl_box = slide.shapes.add_textbox(Inches(x), Inches(0.09), Inches(pill_w), Inches(0.24))
        tf = lbl_box.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)
        tf.margin_top = Inches(0.0)
        tf.margin_bottom = Inches(0.0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label.upper()
        r.font.name = font_mono
        r.font.size = Pt(9.0 if n >= 5 else 9.5)
        r.font.bold = is_active
        r.font.color.rgb = colors["blue"] if is_active else inactive_col
        set_shape_name(lbl_box, f"!!Nav {idx}")

        base_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(x + 0.06), Inches(0.35), Inches(pill_w - 0.12), Inches(0.032)
        )
        base_bar.fill.solid()
        base_bar.fill.fore_color.rgb = colors["border"]
        base_bar.line.fill.background()
        set_shape_name(base_bar, f"!!Nav bar {idx}")

    if active_idx is not None and 0 <= active_idx < n:
        ax = 0.6 + active_idx * (pill_w + gap) + 0.06
        act_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(ax), Inches(0.345), Inches(pill_w - 0.12), Inches(0.048)
        )
        act_bar.fill.solid()
        act_bar.fill.fore_color.rgb = colors["blue"]
        act_bar.line.fill.background()
        set_shape_name(act_bar, "!!Nav active")


def add_subsection_footer(
    slide: Any,
    chapter_label: str,
    subsections: list[str],
    active_idx: int,
    page_label: str,
    colors: dict[str, RGBColor],
    font_main: str,
    font_mono: str,
) -> None:
    """Franja inferior limpia de subsecciones sin cajas web ni texto duplicado, con subrayado deslizante '!!Sub active' para Morph."""
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(6.94), Inches(12.133), Inches(0.012))
    rule.fill.solid()
    rule.fill.fore_color.rgb = colors["border"]
    rule.line.fill.background()
    set_shape_name(rule, "!!Footer rule")

    foot_gray = colors.get("gray_text", colors["tech_gray"])
    lbl = slide.shapes.add_textbox(Inches(0.6), Inches(6.98), Inches(2.45), Inches(0.28))
    tf = lbl.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.02)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = chapter_label
    r.font.name = font_main
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = foot_gray
    set_shape_name(lbl, "!!Sub label")

    cur_x = 3.15
    active_geom = None
    pill_gap = 0.16
    widths = [max(1.25, min(2.45, 0.34 + len(s) * 0.095)) for s in subsections]
    total_needed = sum(widths) + pill_gap * max(0, len(widths) - 1)
    max_span = 7.60
    if total_needed > max_span and total_needed > 0:
        scale = max_span / total_needed
        widths = [w * scale for w in widths]
        pill_gap *= scale

    for idx, (sub_name, w) in enumerate(zip(subsections, widths)):
        is_active = idx == active_idx
        if is_active:
            active_geom = (cur_x, w)
        box = slide.shapes.add_textbox(Inches(cur_x), Inches(6.98), Inches(w), Inches(0.28))
        btf = box.text_frame
        btf.word_wrap = False
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        btf.margin_left = Inches(0.04)
        btf.margin_right = Inches(0.04)
        btf.margin_top = Inches(0.0)
        btf.margin_bottom = Inches(0.0)
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = sub_name
        br.font.name = font_mono
        br.font.size = Pt(10)
        br.font.bold = is_active
        br.font.color.rgb = colors["blue"] if is_active else foot_gray
        set_shape_name(box, f"!!Sub {idx}")
        cur_x += w + pill_gap

    if active_geom is not None:
        ax, aw = active_geom
        act_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(ax + 0.08), Inches(7.27), Inches(max(0.40, aw - 0.16)), Inches(0.04)
        )
        act_bar.fill.solid()
        act_bar.fill.fore_color.rgb = colors["blue"]
        act_bar.line.fill.background()
        set_shape_name(act_bar, "!!Sub active")

    pg = slide.shapes.add_textbox(Inches(11.0), Inches(6.98), Inches(1.73), Inches(0.28))
    ptf = pg.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ptf.margin_right = Inches(0.02)
    ptf.margin_top = Inches(0.0)
    ptf.margin_bottom = Inches(0.0)
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pr = pp.add_run()
    pr.text = page_label
    pr.font.name = font_mono
    pr.font.size = Pt(10)
    pr.font.bold = True
    pr.font.color.rgb = foot_gray
    set_shape_name(pg, "Footer page")
