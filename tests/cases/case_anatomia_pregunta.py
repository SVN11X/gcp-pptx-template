import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import EMU, assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402

an = {"tipo": "anatomia_pregunta", "titular": "Dos frases del enunciado deciden la respuesta",
      "fuente": "Práctica propia",
      "enunciado": "A ticketing company runs a Cloud Run function that receives payment notifications. Traffic spikes when a festival opens sales, and the first buyers see slow responses. You need to reduce latency during the spike with minimal code changes. What should you do?",
      "pistas": [{"frase": "the first buyers see slow responses", "nota": "Lentitud solo al inicio: suena a arranque en frío."},
                 {"frase": "minimal code changes", "nota": "La solución es de configuración, no de código."}],
      "opciones": [{"letra": "A", "texto": "Rewrite the function in Go."}, {"letra": "B", "texto": "Set a minimum number of instances."},
                   {"letra": "C", "texto": "Move the function to Compute Engine."}],
      "respuesta": "B", "por_que": "Las instancias mínimas quedan calientes y evitan el arranque en frío sin tocar el código."}
prs, rep = render([an])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
by = {x.name: x for x in s.shapes}
assert ap[by["Clue highlight 1"].shape_id] == 1 and ap[by["Clue note 1"].shape_id] == 1
assert ap[by["Clue highlight 2"].shape_id] == 2
assert ap[by["Anatomy answer row"].shape_id] == 3 and ap[by["Anatomy answer card"].shape_id] == 3
chosen = next(o["texto"] for o in an["opciones"] if o["letra"] == an["respuesta"])
assert by["!!Quiz source answer"].text_frame.text == chosen and ap[by["!!Quiz source answer"].shape_id] == 3
assert ap[by["!!Quiz source option B"].shape_id] == 0
stem = by["!!Quiz source stem"]
hl = by["Clue highlight 2"]
assert stem.left <= hl.left + 0.05 * EMU and hl.left + hl.width <= stem.left + stem.width + 0.1 * EMU
ids = [x.shape_id for x in s.shapes]
assert ids.index(by["Clue highlight 1"].shape_id) < ids.index(stem.shape_id), "el resaltado va bajo el texto"
assert_inside(s, ("Anatomy", "Clue", "!!Quiz source"))
expect_error([{**an, "pistas": [{"frase": "not in the stem", "nota": "x"}, an["pistas"][1]]}], "frase")
expect_error([{**an, "respuesta": "D"}], "respuesta")
print("anatomia_pregunta OK")
