import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, overlaps, render, slide_of  # noqa: E402

chain = {"tipo": "arbol_decision", "titular": "Tres preguntas eligen el servicio de integración",
         "arbol": {"pregunta": "¿Hay que coordinar varios pasos con estado?",
                   "si": {"respuesta": "Workflows", "detalle": "orquesta y reintenta", "icono": "account_tree"},
                   "no": {"pregunta": "¿El emisor decide quién recibe y cuándo?",
                          "si": {"respuesta": "Cloud Tasks", "detalle": "entrega controlada", "icono": "low_priority"},
                          "no": {"pregunta": "¿Lo dispara el reloj?",
                                 "si": {"respuesta": "Cloud Scheduler", "detalle": "tareas cron", "icono": "event_repeat"},
                                 "no": {"respuesta": "Pub/Sub o Eventarc", "detalle": "eventos desacoplados", "icono": "hub"}}}}}
balanced = {"tipo": "arbol_decision", "titular": "Dos preguntas bastan para ubicar el patrón",
            "arbol": {"pregunta": "¿Hay un coordinador central?",
                      "si": {"pregunta": "¿Necesita esperar respuestas?", "si": {"respuesta": "Orquestación"}, "no": {"respuesta": "Cola de tareas"}},
                      "no": {"pregunta": "¿Los servicios publican hechos?", "si": {"respuesta": "Coreografía"}, "no": {"respuesta": "Llamadas directas"}}}}
prs, rep = render([chain, balanced])
assert_clean(rep)
for k, n_questions, n_leaves in ((1, 3, 4), (2, 3, 4)):
    s = slide_of(prs, k)
    assert s.slide_layout.name == "M09_Phased_Pillars"
    qs = [x for x in s.shapes if x.name.startswith("Tree question ")]
    leaves = [x for x in s.shapes if x.name.startswith("Tree leaf ")]
    assert len(qs) == n_questions and len(leaves) == n_leaves, (len(qs), len(leaves))
    boxes = qs + leaves
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert not overlaps(a, b), f"{a.name} y {b.name} se tapan"
    assert_inside(s, ("Tree",))
    ap = clicks(s)
    root = [x for x in qs if x.name == "Tree question 1"][0]
    assert ap.get(root.shape_id, 0) == 0, "la raíz entra sola"
    edges = [x for x in s.shapes if x.name.startswith("Tree edge ")]
    assert len(edges) == 2 * n_questions
    assert max(ap[e.shape_id] for e in edges) == n_questions, "una pregunta se abre por clic"
expect_error([{**chain, "arbol": {"pregunta": "¿Uno?", "si": {"respuesta": "A"}, "no": {"pregunta": "¿Dos?", "si": {"respuesta": "B"},
               "no": {"pregunta": "¿Tres?", "si": {"respuesta": "C"}, "no": {"pregunta": "¿Cuatro?", "si": {"respuesta": "D"}, "no": {"respuesta": "E"}}}}}}], "arbol")
print("T5 OK")
