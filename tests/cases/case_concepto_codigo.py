import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

code = ["import functions_framework", "", "@functions_framework.http", "def vender(request):", "    return \"Reservada\""]
cv = {"tipo": "concepto_visual", "titular": "El punto de entrada es la función que corre primero",
      "visual": {"codigo": code, "archivo": "main.py"},
      "pasos": [{"titulo": "Lo defines", "detalle": "En main.py."}, {"titulo": "Lo declaras", "detalle": "Al desplegar."}]}
prs, rep = render([cv])
assert_clean(rep)
s = slide_of(prs, 1)
box = next(x for x in s.shapes if x.name == "Terminal code")
assert box.text_frame.text.split("\n") == code, "a code file shows its lines with no shell prompt"
assert any(x.has_text_frame and x.text_frame.text == "main.py" for x in s.shapes)

pil = {"tipo": "pilares", "titular": "Cuatro mecánicas te piden actuar antes de mirar",
       "columnas": [{"titulo": t, "icono": "bolt", "detalle": "Una mecánica."} for t in ("Uno", "Dos", "Tres", "Cuatro")],
       "nota": "Las láminas Más allá del curso son opcionales en tu primera vuelta."}
prs, rep = render([pil])
assert_clean(rep)
s = slide_of(prs, 1)
note = next(x for x in s.shapes if x.has_text_frame and x.text_frame.text == pil["nota"])
cards = [x for x in s.shapes if x.name.startswith("Pillar ") and not x.name.startswith("Pillar accent")]
assert all(c.top + c.height <= note.top for c in cards), "the note sits under the cards"
print("concepto codigo and pilares nota OK")

flow = {"tipo": "concepto_visual", "titular": "Una función HTTP recibe su propia URL y responde ahí mismo",
        "visual": {"flujo": [{"texto": "Web o webhook", "icono": "public"},
                             {"texto": "URL HTTPS", "icono": "lock", "nota": "Pide identidad por defecto"},
                             {"texto": "vender", "icono": "functions"},
                             {"texto": "Respuesta inmediata", "icono": "check_circle"}]},
        "hallazgo": "vender responde a la compra de la web.",
        "pasos": [{"titulo": "URL propia", "detalle": "Con un disparador HTTP."}, {"titulo": "Pide identidad", "detalle": "Por defecto."}]}
prs, rep = render([flow])
assert_clean(rep)
s = slide_of(prs, 1)
cards = sorted((x for x in s.shapes if x.name.startswith("Visual flow node ")), key=lambda x: x.top)
arrows = sorted((x for x in s.shapes if x.name.startswith("Visual flow arrow ")), key=lambda x: x.top)
assert len(cards) == 4 and len(arrows) == 3
for up, down, ar in zip(cards, cards[1:], arrows):
    assert ar.begin_y - (up.top + up.height) >= int(0.06 * 914400) and down.top - ar.end_y >= int(0.06 * 914400), "every arrow keeps its breathing space"
    assert ar._element.find(".//" + qn("a:tailEnd")) is not None, "each arrow ends in a small tip"
assert any(x.has_text_frame and x.text_frame.text == "Pide identidad por defecto" for x in s.shapes)
print("concepto flujo OK")
