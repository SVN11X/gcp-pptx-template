import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

loop = {
    "tipo": "bucle_reconciliacion",
    "titular": "Kubernetes compara lo deseado con lo real y actúa hasta que coincidan",
    "objeto": "Pod",
    "deseado": {"texto": "replicas: 3", "cantidad": 3},
    "eventos": [
        {"accion": "Se cae un Pod por un error del nodo.", "real": 2, "reaccion": "El controlador crea un Pod nuevo.", "final": 3},
        {"accion": "Alguien crea un Pod extra a mano.", "real": 4, "reaccion": "El controlador borra el sobrante."},
    ],
    "concepto_clave": "El controlador nunca descansa: observa, compara y actúa hasta igualar lo deseado.",
}
big = {
    **loop,
    "titular": "Con seis réplicas la misma lógica sigue valiendo",
    "deseado": {"texto": "replicas: 6", "cantidad": 6},
    "eventos": [
        {"accion": "Se caen tres Pods.", "real": 3, "reaccion": "Crea tres Pods nuevos."},
        {"accion": "El nodo falla.", "real": 0, "reaccion": "Recrea todos los Pods."},
        {"accion": "Se borra uno a mano.", "real": 5, "reaccion": "Crea el que falta."},
    ],
}

prs, rep = render([loop, big])
assert_clean(rep)

s = slide_of(prs, 1)
ap = clicks(s)
rows = sorted((x for x in s.shapes if x.name.startswith("Loop step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in rows] == [1, 2, 3, 4], ap
assert len([x for x in s.shapes if x.name == "Tile stage"]) == 3
assert {x.text_frame.text for x in s.shapes if x.name == "Tile stage"} == {"Observar", "Comparar", "Actuar"}
assert {x.text_frame.text for x in s.shapes if x.name == "Tile panel title"} == {"Estado deseado", "Estado real"}
names = shapes(s, "Tile name")
assert len(names) == 6 and all(ap.get(x.shape_id, 0) == 0 for x in names), "tile names show before the first click"
assert all(ap.get(x.shape_id, 0) == 0 for x in shapes(s, "Tile stage")), "the loop shows on entry"
overlays = shapes(s, "Loop overlay")
assert overlays and all(ap[x.shape_id] >= 1 for x in overlays), "a changed tile shows before its click"
first = [x for x in overlays if ap[x.shape_id] == 1]
assert len(first) == 1, "event 1 click 1 changes one tile (3 to 2)"
badges = shapes(s, "Tile badge")
assert len(badges) == 1 and ap[badges[0].shape_id] == 2, "the new tile is marked at the reaction click"
for e in range(1, 5):
    assert all(ap[x.shape_id] == e for x in rows if int(x.name.split()[-1]) == e)
assert_inside(s, ("Loop ",))

s2 = slide_of(prs, 2)
clicks(s2)
assert len(shapes(s2, "Tile name")) == 12
assert_inside(s2, ("Loop ",))

dense = {
    **loop,
    "titular": "Con cinco réplicas y textos largos la lámina sigue cabiendo",
    "deseado": {"texto": "replicas: 5", "cantidad": 5},
    "eventos": [
        {"accion": "Un nodo falla el domingo a las 18:00 y se lleva dos Pods del marcador.", "real": 3, "reaccion": "El controlador crea dos Pods nuevos en otro nodo.", "final": 5},
        {"accion": "Alguien crea a mano un Pod extra con las mismas etiquetas.", "real": 6, "reaccion": "El controlador borra el Pod que sobra.", "final": 5},
        {"accion": "Borras un Pod con kubectl delete pod para probar.", "real": 4, "reaccion": "El controlador lo reemplaza en segundos.", "final": 5},
    ],
    "concepto_clave": "Declaras cuántos Pods quieres y el controlador corrige cualquier diferencia sin que lo pidas.",
}
prs2, rep2 = render([dense])
assert_clean(rep2)
sd = slide_of(prs2, 1)
clicks(sd)
assert len(shapes(sd, "Tile name")) == 10
assert_inside(sd, ("Loop ", "Tile "))

expect_error([{**loop, "eventos": []}], "eventos")
expect_error([{**loop, "deseado": {"texto": "replicas: 9", "cantidad": 9}}], "cantidad")
expect_error([{**loop, "eventos": [{**loop["eventos"][0], "real": 8}]}], "real")
expect_error([{**loop, "concepto_clave": "palabra " * 30}], "concepto_clave")
print("bucle_reconciliacion OK")
