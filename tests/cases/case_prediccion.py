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
assert len(prs.slides) == 6, "prediccion se divide en pregunta y respuesta"
s1, s2 = slide_of(prs, 1), slide_of(prs, 2)
assert s1.slide_layout.name == "M10_Risk_Cards_Grid"
assert_inside(s1, ("!!Quiz option", "Prediction"))
assert not shapes(s1, "Quiz mark"), "sin marcas en la lámina de pregunta"
ap1 = clicks(s1)
boxes1 = shapes(s1, "!!Quiz option box")
assert len(boxes1) == 3 and all(ap1.get(b.shape_id, 0) == 0 for b in boxes1), "las opciones entran solas"
assert_inside(s2, ("!!Quiz option", "Prediction", "Quiz mark"))
marks2 = shapes(s2, "Quiz mark")
assert marks2, "la lámina de respuesta marca la correcta"
chips2 = {c.name.rsplit(" ", 1)[1]: c.text_frame.text for c in shapes(s2, "!!Quiz option chip")}
assert chips2 == {"A": "A", "B": "B", "C": "C"}, f"las letras siguen visibles: {chips2}"
expect_error([{**pred, "opciones": [{"texto": "Solo una", "correcta": True}]}], "opciones")
print("T1a OK")

# motivo: why each wrong option fails, shown only on the answer slide
why = {**pred, "opciones": [
    {"texto": "Un orquestador central", "motivo": "Un orquestador dirige cada paso, y eso es orquestación."},
    {"texto": "Cada servicio al recibir un evento", "correcta": True},
    {"texto": "El balanceador de carga", "motivo": "Reparte tráfico entre copias y no decide pasos."}]}
prs, rep = render([why])
assert_clean(rep)
q, a = slide_of(prs, 1), slide_of(prs, 2)
assert not shapes(q, "Why not"), "the question slide never shows a motivo"
assert len(shapes(a, "Why not ")) == 4, "two wrong options give two texts and two icons"
texts = [x for x in shapes(a, "Why not") if x.has_text_frame and x.text_frame.text]
assert len(texts) == 2
card = shapes(a, "!!Quiz option box A")[0]
assert texts[0].top >= card.top + card.height, "the motivo sits under its card"
assert_inside(a, ("Why not",))
for bad, msg in (
    ({**why, "opciones": [why["opciones"][0], why["opciones"][1], {"texto": "El balanceador de carga"}]}, "toda opción incorrecta"),
    ({**why, "opciones": [why["opciones"][0], {**why["opciones"][1], "motivo": "No"}, why["opciones"][2]]}, "no lleva 'motivo'"),
):
    expect_error([bad], msg)
print("prediccion motivo OK")
