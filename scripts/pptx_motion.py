#!/usr/bin/env python3
"""OOXML helpers for transitions (Morph and Fade), progressive animations and native sections."""

from __future__ import annotations

import itertools
import uuid
from typing import Any

from lxml import etree
from pptx import Presentation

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


def set_transition_push(slide: Any, direction: str = "u", speed: str = "slow") -> None:
    """Push transition: the new slide pushes the previous one (used to enter the annex)."""
    sld = slide._element
    _remove_existing_transitions(sld)
    tr = etree.Element(f"{{{P_NS}}}transition", nsmap=NSMAP_P, spd=speed)
    etree.SubElement(tr, f"{{{P_NS}}}push", dir=direction)
    _insert_before_tags(sld, tr, (f"{{{P_NS}}}timing", f"{{{P_NS}}}extLst"))


def set_transition_p14(slide: Any, effect: str, attrs: dict[str, str] | None = None, duration_ms: int = 1400) -> None:
    """PowerPoint 2010+ transition (reveal, doors, prism, gallery, ripple, window...) with a Fade fallback."""
    sld = slide._element
    _remove_existing_transitions(sld)
    alt = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={"p": P_NS, "mc": MC_NS, "p14": P14_NS})
    choice = etree.SubElement(alt, f"{{{MC_NS}}}Choice", Requires="p14")
    tr = etree.SubElement(choice, f"{{{P_NS}}}transition", spd="slow")
    tr.set(f"{{{P14_NS}}}dur", str(duration_ms))
    etree.SubElement(tr, f"{{{P14_NS}}}{effect}", **(attrs or {}))
    fallback = etree.SubElement(alt, f"{{{MC_NS}}}Fallback")
    fb = etree.SubElement(fallback, f"{{{P_NS}}}transition", spd="slow")
    etree.SubElement(fb, f"{{{P_NS}}}fade")
    _insert_before_tags(sld, alt, (f"{{{P_NS}}}timing", f"{{{P_NS}}}extLst"))


def _anim_prop(parent, ctn_id_gen, spid: int, attr: str, start: str, end: str, dur: str) -> None:
    anim = etree.SubElement(parent, f"{{{P_NS}}}anim", calcmode="lin", valueType="num")
    bhvr = etree.SubElement(anim, f"{{{P_NS}}}cBhvr", additive="base")
    etree.SubElement(bhvr, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur=dur, fill="hold")
    tgt = etree.SubElement(bhvr, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt, f"{{{P_NS}}}spTgt", spid=str(spid))
    names = etree.SubElement(bhvr, f"{{{P_NS}}}attrNameLst")
    etree.SubElement(names, f"{{{P_NS}}}attrName").text = attr
    tav_lst = etree.SubElement(anim, f"{{{P_NS}}}tavLst")
    for tm, val in (("0", start), ("100000", end)):
        tav = etree.SubElement(tav_lst, f"{{{P_NS}}}tav", tm=tm)
        v = etree.SubElement(tav, f"{{{P_NS}}}val")
        etree.SubElement(v, f"{{{P_NS}}}strVal", val=val)


# effect -> (presetID, presetSubtype, animEffect filter or None, duration ms)
ENTRANCE_EFFECTS = {
    "fade": ("10", "0", "fade", "400"),
    "wipe_right": ("22", "8", "wipe(left)", "380"),
    "wipe_up": ("22", "4", "wipe(down)", "450"),
    "zoom": ("53", "16", "fade", "500"),
    "split": ("16", "21", "barn(outVertical)", "500"),
    "circle": ("6", "32", "circle(out)", "550"),
    "box": ("4", "32", "box(out)", "450"),
    "wheel": ("21", "1", "wheel(1)", "650"),
    "dissolve": ("9", "0", "dissolve", "600"),
    "fly_up": ("42", "0", "fade", "500"),
}


def _build_entrance_anim_par(
    ctn_id_gen,
    spid: int,
    node_type: str,
    effect: str,
    delay_ms: int = 0,
    grp_id: int = 0,
) -> etree._Element:
    preset_id, preset_subtype, filt, dur = ENTRANCE_EFFECTS.get(effect, ENTRANCE_EFFECTS["fade"])

    par = etree.Element(f"{{{P_NS}}}par")
    ctn = etree.SubElement(
        par,
        f"{{{P_NS}}}cTn",
        id=str(next(ctn_id_gen)),
        presetID=preset_id,
        presetClass="entr",
        presetSubtype=preset_subtype,
        fill="hold",
        grpId=str(grp_id),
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

    # 2. Movimiento o escala (Zoom crece desde 0, Fly In sube desde abajo)
    if effect == "zoom":
        _anim_prop(children, ctn_id_gen, spid, "ppt_w", "0", "#ppt_w", dur)
        _anim_prop(children, ctn_id_gen, spid, "ppt_h", "0", "#ppt_h", dur)
    elif effect == "fly_up":
        _anim_prop(children, ctn_id_gen, spid, "ppt_x", "#ppt_x", "#ppt_x", dur)
        _anim_prop(children, ctn_id_gen, spid, "ppt_y", "#ppt_y+0.08", "#ppt_y", dur)

    # 3. Efecto visual de entrada
    if filt:
        anim = etree.SubElement(children, f"{{{P_NS}}}animEffect", transition="in", filter=filt)
        bhvr_a = etree.SubElement(anim, f"{{{P_NS}}}cBhvr")
        etree.SubElement(bhvr_a, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur=dur)
        tgt_a = etree.SubElement(bhvr_a, f"{{{P_NS}}}tgtEl")
        etree.SubElement(tgt_a, f"{{{P_NS}}}spTgt", spid=str(spid))

    return par


def _build_exit_anim_par(
    ctn_id_gen,
    spid: int,
    node_type: str,
    delay_ms: int = 0,
    grp_id: int = 0,
) -> etree._Element:
    par = etree.Element(f"{{{P_NS}}}par")
    ctn = etree.SubElement(
        par,
        f"{{{P_NS}}}cTn",
        id=str(next(ctn_id_gen)),
        presetID="10",
        presetClass="exit",
        presetSubtype="0",
        fill="hold",
        grpId=str(grp_id),
        nodeType=node_type,
    )
    st = etree.SubElement(ctn, f"{{{P_NS}}}stCondLst")
    etree.SubElement(st, f"{{{P_NS}}}cond", delay=str(delay_ms))
    children = etree.SubElement(ctn, f"{{{P_NS}}}childTnLst")

    # 1. Efecto visual de salida
    anim = etree.SubElement(children, f"{{{P_NS}}}animEffect", transition="out", filter="fade")
    bhvr_a = etree.SubElement(anim, f"{{{P_NS}}}cBhvr")
    etree.SubElement(bhvr_a, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur="400")
    tgt_a = etree.SubElement(bhvr_a, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_a, f"{{{P_NS}}}spTgt", spid=str(spid))

    # 2. Ocultar la forma al terminar el desvanecido
    s_el = etree.SubElement(children, f"{{{P_NS}}}set")
    bhvr_s = etree.SubElement(s_el, f"{{{P_NS}}}cBhvr")
    ctn_s = etree.SubElement(bhvr_s, f"{{{P_NS}}}cTn", id=str(next(ctn_id_gen)), dur="1", fill="hold")
    st_s = etree.SubElement(ctn_s, f"{{{P_NS}}}stCondLst")
    etree.SubElement(st_s, f"{{{P_NS}}}cond", delay="399")
    tgt_s = etree.SubElement(bhvr_s, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_s, f"{{{P_NS}}}spTgt", spid=str(spid))
    attr_lst = etree.SubElement(bhvr_s, f"{{{P_NS}}}attrNameLst")
    attr = etree.SubElement(attr_lst, f"{{{P_NS}}}attrName")
    attr.text = "style.visibility"
    to_el = etree.SubElement(s_el, f"{{{P_NS}}}to")
    etree.SubElement(to_el, f"{{{P_NS}}}strVal", val="hidden")

    return par


def _build_pulse_anim_par(
    ctn_id_gen,
    spid: int,
    node_type: str,
    delay_ms: int = 0,
    grp_id: int = 0,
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
        grpId=str(grp_id),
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


PULSE_MS = 600
EXIT_MS = 400


def _effect_ms(effect: str) -> int:
    if effect == "pulse":
        return PULSE_MS
    if effect == "fade_out":
        return EXIT_MS
    return int(ENTRANCE_EFFECTS.get(effect, ENTRANCE_EFFECTS["fade"])[3])


def click_groups(steps: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Split the steps the way PowerPoint plays them: a click step opens a group, an after step joins the
    current one. After steps before the first click form an opening group that plays when the slide appears."""
    groups: list[list[dict[str, Any]]] = []
    for st in steps:
        if st.get("trigger", "click") == "click" or not groups:
            groups.append([st])
        else:
            groups[-1].append(st)
    return groups


def set_slide_animations(slide: Any, steps: list[dict[str, Any]]) -> None:
    """Construye el arbol OOXML <p:timing> + <p:bldLst> para revelacion progresiva al clic o tras transicion.

    Cada paso en `steps`:
      {"shapes": [shape, ...], "effect": "fade"|"wipe_right"|"pulse"|"fade_out", "trigger": "click"|"after"}

    Each click is one group of the main sequence. An after step goes inside the group of the step before it,
    delayed until that step ends, as PowerPoint writes After Previous. A group of its own would wait for a click.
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

    # Each effect on the same shape needs its own build group. With a shared grpId, PowerPoint keeps
    # a shape that also pulses visible from the start, which gave away the right quiz option.
    builds: list[tuple[int, int]] = []
    groups: dict[int, int] = {}

    for group in click_groups(valid_steps):
        opening = group[0].get("trigger", "click") == "after"
        outer_par = etree.SubElement(seq_children, f"{{{P_NS}}}par")
        outer_ctn = etree.SubElement(outer_par, f"{{{P_NS}}}cTn", id=str(next(ids)), fill="hold")
        outer_st = etree.SubElement(outer_ctn, f"{{{P_NS}}}stCondLst")
        etree.SubElement(outer_st, f"{{{P_NS}}}cond", delay="indefinite")
        if opening:
            cond_begin = etree.SubElement(outer_st, f"{{{P_NS}}}cond", evt="onBegin", delay="0")
            etree.SubElement(cond_begin, f"{{{P_NS}}}tn", val="2")
        outer_children = etree.SubElement(outer_ctn, f"{{{P_NS}}}childTnLst")

        offset = 0
        for s_pos, step in enumerate(group):
            effect = step.get("effect", "fade")
            first_node_type = "clickEffect" if s_pos == 0 and not opening else "afterEffect"
            mid_par = etree.SubElement(outer_children, f"{{{P_NS}}}par")
            mid_ctn = etree.SubElement(mid_par, f"{{{P_NS}}}cTn", id=str(next(ids)), fill="hold")
            mid_st = etree.SubElement(mid_ctn, f"{{{P_NS}}}stCondLst")
            etree.SubElement(mid_st, f"{{{P_NS}}}cond", delay=str(offset))
            mid_children = etree.SubElement(mid_ctn, f"{{{P_NS}}}childTnLst")
            for s_idx, sh in enumerate(step["shapes"]):
                spid = int(sh.shape_id)
                grp = groups.get(spid, -1) + 1
                groups[spid] = grp
                builds.append((spid, grp))
                nt = first_node_type if s_idx == 0 else "withEffect"
                if effect == "pulse":
                    anim_par = _build_pulse_anim_par(ids, spid, nt, delay_ms=0, grp_id=grp)
                elif effect == "fade_out":
                    anim_par = _build_exit_anim_par(ids, spid, nt, delay_ms=0, grp_id=grp)
                else:
                    anim_par = _build_entrance_anim_par(ids, spid, nt, effect=effect, delay_ms=0, grp_id=grp)
                mid_children.append(anim_par)
            offset += _effect_ms(effect)

    prev_lst = etree.SubElement(seq, f"{{{P_NS}}}prevCondLst")
    prev_cond = etree.SubElement(prev_lst, f"{{{P_NS}}}cond", evt="onPrev", delay="0")
    etree.SubElement(prev_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(prev_cond[0], f"{{{P_NS}}}sldTgt")

    next_lst = etree.SubElement(seq, f"{{{P_NS}}}nextCondLst")
    next_cond = etree.SubElement(next_lst, f"{{{P_NS}}}cond", evt="onNext", delay="0")
    tgt_next = etree.SubElement(next_cond, f"{{{P_NS}}}tgtEl")
    etree.SubElement(tgt_next, f"{{{P_NS}}}sldTgt")

    bld_lst = etree.SubElement(timing, f"{{{P_NS}}}bldLst")
    for spid, grp in builds:
        etree.SubElement(bld_lst, f"{{{P_NS}}}bldP", spid=str(spid), grpId=str(grp), animBg="1")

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
