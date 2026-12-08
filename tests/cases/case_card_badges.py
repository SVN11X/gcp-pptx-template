"""Cards draw their label as a colored badge, grow to fill the body, and keep the takeaway band right under them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, overlaps, render, shapes, slide_of  # noqa: E402

import gcp_design as d  # noqa: E402
import gcp_layouts as gl  # noqa: E402

three = {"tipo": "tarjetas", "titular": "Tres hábitos evitan cobros sorpresa mientras estudias",
         "idea_clave": {"etiqueta": "Importante", "texto": "Una alerta de presupuesto avisa, pero no apaga recursos."},
         "tarjetas": [{"etiqueta": "Recomendado", "titulo": "Presupuesto", "detalle": "Alertas al 50, 80 y 100 por ciento.", "icono": "notifications", "color": "verde"},
                      {"etiqueta": "Evitar", "titulo": "Recursos encendidos", "detalle": "Cobran mientras existen.", "icono": "warning", "color": "rojo"},
                      {"titulo": "Limpieza", "detalle": "Borra el proyecto de práctica al terminar.", "icono": "autorenew"}]}
four = {"tipo": "tarjetas", "titular": "Cuatro opciones para rendir y renovar el examen",
        "idea_clave": {"etiqueta": "Concepto clave", "texto": "Google recomienda tres años en la industria y uno con Google Cloud."},
        "tarjetas": [{"etiqueta": "Opción 1", "titulo": "En línea", "detalle": "Con supervisión remota desde tu casa u oficina, con cámara.", "icono": "domain"},
                     {"etiqueta": "Opción 2", "titulo": "Centro de evaluación", "detalle": "Presencial, se agenda con anticipación en una sede.", "icono": "apartment"},
                     {"etiqueta": "Requisitos", "titulo": "Ninguno obligatorio", "detalle": "Puedes rendirlo sin otra certificación previa.", "icono": "task_alt"},
                     {"etiqueta": "Vigencia", "titulo": "Renovación", "detalle": "Se renueva dentro del período de elegibilidad oficial.", "icono": "update"}]}
prs, rep = render([three, four])
assert_clean(rep)

s1 = slide_of(prs, 1)
cards = sorted(shapes(s1, "Card "), key=lambda s: s.left)
badges = sorted(shapes(s1, "Verdict badge"), key=lambda s: s.left)
assert len(cards) == 3 and len(badges) == 2, "a card without etiqueta has no badge"
assert badges[0].text_frame.text == "Recomendado" and badges[0].fill.fore_color.rgb == d.chip_colors("green", 11)[0]
assert badges[1].fill.fore_color.rgb == d.chip_colors("red", 11)[0], "the badge takes the card color"
for b, c in zip(badges, cards):
    bx0, by0, _, by1 = box(b)
    cx0, cy0, _, _ = box(c)
    assert by0 >= cy0 + 0.1 and bx0 - cx0 < 0.3, "the badge sits on top of its card"
    assert (by0 - cy0) / (box(c)[3] - cy0) <= 0.16, "a card stays at most 30% empty, half above and half below its content"
top, bottom = box(cards[0])[1], max(box(s)[3] for s in s1.shapes if s.has_text_frame and "Importante" in s.text_frame.text)
assert (bottom - top) / (gl.CARD_BOTTOM - d.Y_BODY) >= 0.7, f"cards and band leave the body empty: {top:.2f} to {bottom:.2f}"
assert abs((top - d.Y_BODY) - (gl.CARD_BOTTOM - bottom)) < 0.05, "the block of cards and band is centered in the body"
assert bottom - box(cards[0])[3] < 1.0, "the takeaway band sits right under the cards"
assert_inside(s1, ("Card ", "Verdict badge"))

s2 = slide_of(prs, 2)
cards = shapes(s2, "Card ")
for b in shapes(s2, "Verdict badge"):
    card = next(c for c in cards if overlaps(c, b))
    assert box(b)[0] - box(card)[0] > 0.6, "two rows with a takeaway put the badge under the title"
assert_inside(s2, ("Card ", "Verdict badge"))
print("card badges OK")
