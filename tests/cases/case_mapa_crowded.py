import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import BOTTOM, assert_clean, assert_inside, box, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

TITLES = ["Coordinar servicios", "Coreografía con Pub/Sub", "Coreografía con Eventarc", "Orquestación con Workflows",
          "¿Coreografía u orquestación?", "Cloud Tasks", "Cloud Scheduler", "Laboratorio guiado"]
mapa = {"tipo": "mapa_progreso", "titular": "Vas en el bloque 4 de 8 de este capítulo",
        "bloques": [{"titulo": t} for t in TITLES], "actual": 4, "meta": "elegir entre coreografía y orquestación"}
for actual in (1, 4, 8):
    prs, rep = render([{**mapa, "actual": actual}])
    assert_clean(rep)
    s1 = slide_of(prs, 1)
    titles = shapes(s1, "Progress title")
    assert len(titles) == 8
    for t in titles:
        x0, y0, x1, y1 = box(t)
        assert 0.6 <= x0 and x1 <= 12.73 and y1 <= BOTTOM, (t.name, box(t))
    for i, a in enumerate(titles):
        for b in titles[i + 1:]:
            assert not overlaps(a, b), (a.name, b.name)
    now = shapes(s1, "Progress now")[0]
    cur = titles[actual - 1]
    assert (box(now)[1] < 3.55) == (box(cur)[1] < 3.55), "Ahora va del mismo lado que el título actual"
    assert box(now)[3] <= BOTTOM, box(now)
    for t in titles:
        assert not overlaps(t, now, 0.0 if t is cur else -0.1), (t.name, "Progress now")
    assert_inside(s1, ("Progress title",))
expect_error([{**mapa, "bloques": [{"titulo": "Orquestación con Workflows y Cloud Tasks en un solo flujo largo de ejemplo"}] * 8}], "no cabe en dos líneas")
print("T2f OK")
