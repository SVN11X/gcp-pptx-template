import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import render, slide_of, ux_lint  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

EMU = 914400
fila = {"tipo": "flujo_eventos", "titular": "Un archivo nuevo dispara una cadena de eventos",
        "nodos": [{"id": "gcs", "titulo": "Cloud Storage", "icono": "inventory_2"}, {"id": "arc", "titulo": "Eventarc", "icono": "hub"},
                  {"id": "run", "titulo": "Cloud Run", "icono": "deployed_code"}],
        "eventos": [{"desde": "gcs", "hasta": "arc", "evento": "subir", "detalle": "se subió una foto"},
                    {"desde": "arc", "hasta": "run", "evento": "entregar", "detalle": "entrega el evento"},
                    {"desde": "run", "hasta": "arc", "evento": "confirmar", "detalle": "confirma la entrega"}]}
arbol = {"tipo": "arbol_decision", "titular": "Dos preguntas bastan para ubicar el patrón",
         "arbol": {"pregunta": "¿Hay un coordinador central?",
                   "si": {"pregunta": "¿Necesita esperar respuestas?", "si": {"respuesta": "Orquestación"}, "no": {"respuesta": "Cola de tareas"}},
                   "no": {"pregunta": "¿Los servicios publican hechos?", "si": {"respuesta": "Coreografía"}, "no": {"respuesta": "Llamadas directas"}}}}


def rules(rep):
    return {e.split("]")[0].lstrip("[") for e in rep.errors}


def named(slide, name):
    return next(x for x in slide.shapes if x.name == name)


# the decks the layouts produce pass R13 to R15
prs, rep = render([fila, arbol])
assert not rules(rep) & {"R13", "R14", "R15"}, rep.errors
row, tree = slide_of(prs, 1), slide_of(prs, 2)

# R13: an arrow shorter than its marker
arrow = named(row, "Flow arrow 1")
x2 = arrow.end_x
arrow.end_x = arrow.begin_x + int(0.1 * EMU)
bad = ux_lint.lint_presentation(prs, "corta")
assert "R13" in rules(bad) and any("más corta" in e for e in bad.errors), bad.errors
arrow.end_x = x2
assert "R13" not in rules(ux_lint.lint_presentation(prs, "ok"))

# R13: a marker that covers its arrow
marker = named(row, "Flow step 1")
width = marker.width
marker.width = int((abs(arrow.end_x - arrow.begin_x) / EMU * 0.9) * EMU)
marker.left = marker.left + width - marker.width
bad = ux_lint.lint_presentation(prs, "tapa")
assert any("tapa" in e for e in bad.errors), bad.errors
marker.left = marker.left - (width - marker.width)
marker.width = width
assert "R13" not in rules(ux_lint.lint_presentation(prs, "ok"))

# R13: a tip that touches the card it points to, and a number inside an arrow shape
card = named(row, "Flow node arc")
end = arrow.end_x
arrow.end_x = card.left
bad = ux_lint.lint_presentation(prs, "punta")
assert any("punta de la flecha del paso 1" in e for e in bad.errors), bad.errors
arrow.end_x = end
geom = marker._element.spPr.find(qn("a:prstGeom"))
geom.set("prst", "homePlate")
bad = ux_lint.lint_presentation(prs, "pentagono")
assert any("forma de flecha" in e for e in bad.errors), bad.errors
geom.set("prst", "ellipse")
assert "R13" not in rules(ux_lint.lint_presentation(prs, "ok"))

# R14: two connectors that overlap, and the pair that runs apart
a2, a3 = named(row, "Flow arrow 2"), named(row, "Flow arrow 3")
assert "R14" not in rules(ux_lint.lint_presentation(prs, "separadas"))
saved = (a3.begin_y, a3.end_y)
a3.begin_y = a3.end_y = a2.begin_y
bad = ux_lint.lint_presentation(prs, "tocan")
assert "R14" in rules(bad), bad.errors
a3.begin_y, a3.end_y = saved
assert "R14" not in rules(ux_lint.lint_presentation(prs, "ok"))

# R15: a label 0.02 in from a box is flagged, one at 0.12 in is not
label = named(tree, "Tree label 1a")
box = named(tree, "Tree question 1")
top = label.top
label.top = box.top + box.height + int(0.02 * EMU)
bad = ux_lint.lint_presentation(prs, "etiqueta")
assert "R15" in rules(bad), bad.errors
label.top = box.top + box.height + int(0.12 * EMU)
assert "R15" not in rules(ux_lint.lint_presentation(prs, "ok"))
label.top = top
print("T9 OK")
