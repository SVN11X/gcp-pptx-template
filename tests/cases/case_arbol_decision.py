import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, assert_inside, clicks, expect_error, overlaps, render, slide_of  # noqa: E402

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
deep = {"tipo": "arbol_decision", "titular": "Un árbol profundo mantiene aire entre etiquetas y cajas",
        "arbol": {"pregunta": "¿Uno?", "si": {"pregunta": "¿Dos?", "si": {"respuesta": "A"}, "no": {"pregunta": "¿Tres?", "si": {"respuesta": "B"}, "no": {"respuesta": "C"}}},
                  "no": {"pregunta": "¿Cuatro?", "si": {"respuesta": "D"}, "no": {"respuesta": "E"}}}}
prs, rep = render([chain, balanced, deep])
assert_clean(rep)
for k, n_questions, n_leaves in ((1, 3, 4), (2, 3, 4), (3, 4, 5)):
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


def gap(a, b):
    ax0, ay0, ax1, ay1 = box(a)
    bx0, by0, bx1, by1 = box(b)
    return max(bx0 - ax1, ax0 - bx1, by0 - ay1, ay0 - by1, 0.0)


for k in (2, 3):
    s = slide_of(prs, k)
    boxes = [x for x in s.shapes if x.name.startswith(("Tree question ", "Tree leaf "))]
    labels = [x for x in s.shapes if x.name.startswith("Tree label ")]
    assert len(labels) == 2 * (len(boxes) - len([b for b in boxes if b.name.startswith("Tree leaf ")]))
    for lab in labels:
        for b in boxes:
            assert gap(lab, b) >= 0.12 - 1e-6, f"{lab.name} está a {gap(lab, b):.2f} in de {b.name}"

# the chain is a ladder: one question per row, Sí to the right, No down
s = slide_of(prs, 1)
qs = sorted((x for x in s.shapes if x.name.startswith("Tree question ")), key=lambda x: int(x.name.split()[-1]))
ys = [box(q)[1] for q in qs]
assert ys == sorted(set(ys)) and len(ys) == 3, f"one question per row: {ys}"
assert len({round(box(q)[0], 3) for q in qs}) == 1, "the questions share one column"
for q in qs:
    n = q.name.split()[-1]
    sí, no = (next(x for x in s.shapes if x.name == f"Tree edge {n}{c}") for c in "ab")
    sx0, sy0, sx1, sy1 = box(sí)
    nx0, ny0, nx1, ny1 = box(no)
    assert sy1 - sy0 < 0.01 and sx0 >= box(q)[2] - 0.01, "the Sí arrow leaves to the right"
    assert nx1 - nx0 < 0.01 and ny0 >= box(q)[3] - 0.01, "the No arrow goes down"
leaf1 = next(x for x in s.shapes if x.name == "Tree leaf 1")
assert box(leaf1)[0] > box(qs[0])[2] and abs(box(leaf1)[1] - box(qs[0])[1]) < 0.01, "the answer sits to the right on the same row"
expect_error([{**chain, "arbol": {"pregunta": "¿Uno?", "si": {"respuesta": "A"}, "no": {"pregunta": "¿Dos?", "si": {"respuesta": "B"},
               "no": {"pregunta": "¿Tres?", "si": {"respuesta": "C"}, "no": {"pregunta": "¿Cuatro?", "si": {"respuesta": "D"}, "no": {"respuesta": "E"}}}}}}], "arbol")
print("T5 OK")
