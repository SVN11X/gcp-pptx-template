import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, expect_error, render, shapes, slide_of  # noqa: E402

tabla = {"tipo": "tabla", "titular": "La intensidad de cada decisión se lee de un vistazo",
         "encabezados": ["Servicio", "Dificultad", "Nota"],
         "filas": [["Cloud Run", {"semaforo": "verde", "texto": "Fácil"}, "Despliega un contenedor"],
                   ["Workflows", {"semaforo": "amarillo", "texto": "Media"}, "Pide pensar en pasos"],
                   ["Kubernetes", {"semaforo": "rojo", "texto": "Difícil"}, "Tiene muchas piezas"],
                   ["Cloud Functions", "Fácil", "Una celda de texto sigue igual"]]}
prs, rep = render([tabla])
assert_clean(rep)
s = slide_of(prs, 1)
assert_inside(s, ("Cell", "Traffic"))
for ri, lit in ((0, "green"), (1, "yellow"), (2, "red")):
    houses = shapes(s, f"Traffic light r{ri} c1")
    assert len(houses) == 1
    lamps = shapes(s, f"Traffic lamp ") 
    mine = [x for x in lamps if x.name.split()[3:5] == [f"r{ri}", "c1"]]
    assert len(mine) == 3, [x.name for x in mine]
    on = [x for x in mine if x.name.startswith("Traffic lamp on")]
    assert len(on) == 1 and on[0].name.endswith(lit), [x.name for x in mine]
    text = next(x for x in s.shapes if x.name == f"Cell r{ri} c1")
    assert box(text)[0] >= box(houses[0])[2], "the text sits next to the traffic light"
    assert text.text_frame.text == ("Fácil", "Media", "Difícil")[ri]
assert not shapes(s, "Traffic light r3"), "plain string cells stay plain"
assert next(x for x in s.shapes if x.name == "Cell r3 c1").text_frame.text == "Fácil"
expect_error([{**tabla, "filas": [["A", {"semaforo": "azul", "texto": "x"}, "y"]]}], "semáforo")
expect_error([{**tabla, "filas": [["A", {"semaforo": "rojo"}, "y"]]}], "texto")
print("T6 OK")
