"""A static PDF never shows a question with its answer: repaso and completa_comando split in two slides, the order solution drops the challenge banner, a quiz reference title wraps instead of being cut."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, render, shapes, slide_of  # noqa: E402


def visible(slide):
    return " | ".join(s.text_frame.text for s in slide.shapes if s.has_text_frame)


review = {"tipo": "repaso", "titular": "Repaso rápido de los objetos de Kubernetes", "subtema": "Repaso",
          "preguntas": [{"pregunta": "¿Qué es un Pod?", "respuesta": "La unidad mínima que corre contenedores."},
                        {"pregunta": "¿Qué hace un Service?", "respuesta": "Da una dirección estable a un grupo de Pods."},
                        {"pregunta": "¿Qué hace un Deployment?", "respuesta": "Mantiene las réplicas y actualiza versiones."}],
          "idea_clave": {"etiqueta": "Concepto clave", "texto": "El Deployment cuida a los Pods y el Service los encuentra."}}
fill = {"tipo": "completa_comando", "titular": "Una bandera elige cuántos nodos tendrá el clúster",
        "lineas": ["gcloud container clusters create mi-cluster \\", "  --zone us-central1-a \\", "  --num-nodes ____"],
        "pista": "Piensa en repartir la carga entre varias máquinas.",
        "opciones": [{"letra": "A", "texto": "1"}, {"letra": "B", "texto": "3"}, {"letra": "C", "texto": "30"}],
        "respuesta": "B", "por_que": "Tres nodos reparten la carga y toleran la caída de uno."}
order = {"tipo": "ordena_pasos", "titular": "Ordena los cuatro pasos de una versión nueva", "consigna": "Antes del clic, ordénalos de memoria",
         "pasos": [{"titulo": "Subir la imagen", "icono": "cloud_upload"}, {"titulo": "Cambiar la imagen", "icono": "edit_note"},
                   {"titulo": "Vigilar el avance", "icono": "visibility"}, {"titulo": "Volver si falla", "icono": "history"}],
         "desorden": [3, 1, 4, 2]}
LONG = "Un Deployment mantiene el número de Pods deseado y actualiza versiones sin cortar el servicio a nadie"
ref = {"tipo": "concepto_visual", "id": "ref1", "titular": LONG, "visual": {"icono": "deployed_code"},
       "pasos": [{"titulo": "Uno", "detalle": "a"}, {"titulo": "Dos", "detalle": "b"}]}
quiz = {"tipo": "quiz", "titular": "¿Qué objeto actualiza versiones sin cortar el servicio?",
        "pregunta": "A team must roll out a new version of a stateless app on GKE without downtime. Which object should they use?",
        "alternativas": [{"letra": "A", "texto": "A Deployment with a rolling update.", "correcta": True}, {"letra": "B", "texto": "A bare Pod."}],
        "explicacion": "El Deployment reemplaza Pods poco a poco.", "referencias": ["ref1"]}

prs, rep = render([review, fill, order, ref, quiz])
assert not [e for e in rep.errors if "R4" not in str(e)], rep.errors
slides = list(prs.slides)[3:]
assert len(slides) == 2 + 2 + 2 + 1 + 2 + 1, f"repaso, completa_comando and ordena_pasos take two slides each: {len(slides)}"
rq, ra, fq, fa, oc, os_ = slides[:6]

answers = ["La unidad mínima", "dirección estable", "réplicas y actualiza", "El Deployment cuida"]
for part in answers:
    assert part not in visible(rq), f"the review question slide shows the answer '{part}'"
    assert part in visible(ra), f"the review answer slide lacks '{part}'"
assert "¿Qué es un Pod?" in visible(rq) and "¿Qué es un Pod?" in visible(ra)
assert "Ver preguntas" in visible(ra), "the answer slide links back to the questions"

assert "Tres nodos" not in visible(fq) and "Respuesta" not in visible(fq), "the command question shows no answer"
assert not shapes(fq, "Terminal code answer") and not shapes(fq, "Fill answer row") and not shapes(fq, "Fill answer card")
assert shapes(fq, "Fill blank") and shapes(fq, "Fill hint"), "the blank and the hint stay on the question"
assert len(shapes(fq, "Terminal code option ")) == 3, "the options are visible before the answer"
assert shapes(fa, "Terminal code answer") and shapes(fa, "Fill answer row") and "Tres nodos" in visible(fa)
assert "Ver pregunta" in visible(fa)

assert "Antes del clic" in visible(oc), "the challenge keeps its instruction"
assert "Antes del clic" not in visible(os_), "the solution slide does not repeat the challenge banner"
assert "Orden correcto" in visible(os_)

quiz_answer = slides[-2]
title = next(s for s in quiz_answer.shapes if s.name == "Quiz reference title")
assert "…" not in visible(quiz_answer) and "..." not in visible(quiz_answer), "a reference title is never cut"
assert title.text_frame.text == LONG, "the whole title of the referenced slide is shown"
card = shapes(quiz_answer, "Quiz explanation card")[0]
assert box(title)[3] <= box(card)[3] + 0.001 and box(title)[2] <= box(card)[2], "the wrapped title stays inside the explanation card"
print("static answers OK")
