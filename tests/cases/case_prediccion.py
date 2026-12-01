import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

pred = {"tipo": "prediccion", "titular": "¿Quién decide el siguiente paso en una coreografía?",
        "opciones": [{"texto": "Un orquestador central"}, {"texto": "Cada servicio al recibir un evento", "correcta": True}, {"texto": "El balanceador de carga"}],
        "explicacion": "En una coreografía nadie dirige. Cada servicio reacciona a los eventos que le interesan."}
pausa = {"tipo": "pausa", "titular": "Pausa corta para que la memoria guarde lo visto", "minutos": 3,
         "acciones": [{"texto": "Párate y estira la espalda", "icono": "schedule"}, {"texto": "Toma un vaso de agua", "icono": "water_drop"}],
         "al_volver": "veremos cómo Eventarc entrega los eventos"}
prs, rep = render([pred])
assert_clean(rep)
s1 = slide_of(prs, 1)
assert s1.slide_layout.name == "M10_Risk_Cards_Grid"
assert_inside(s1, ("!!Quiz option", "Prediction", "Quiz mark"))
ap = clicks(s1)
boxes = shapes(s1, "!!Quiz option box")
assert len(boxes) == 3 and all(ap.get(b.shape_id, 0) == 0 for b in boxes), "las opciones entran solas"
marks = shapes(s1, "Quiz mark")
assert marks and all(ap[m.shape_id] == 1 for m in marks), "las marcas aparecen con el clic 1"
assert max(ap.values()) == 2, "la explicación aparece con el clic 2"
expect_error([{**pred, "opciones": [{"texto": "Solo una", "correcta": True}]}], "opciones")
print("T1a OK")
