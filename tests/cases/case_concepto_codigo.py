import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402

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
