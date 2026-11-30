import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

mapa = {"tipo": "mapa_progreso", "titular": "Vas en el bloque 2 de 4 de este capítulo",
        "bloques": [{"titulo": "Coordinar servicios"}, {"titulo": "Coreografía con Eventarc", "icono": "hub"}, {"titulo": "Orquestación con Workflows"}, {"titulo": "Cuál elegir"}],
        "actual": 2, "meta": "explicar cómo viaja un evento desde Cloud Storage hasta Cloud Run"}
prs, rep = render([mapa])
assert_clean(rep)
s1 = slide_of(prs, 1)
assert s1.slide_layout.name == "M11_Timeline_Roadmap"
assert len([s for s in shapes(s1, "Progress node") if s.name.split()[-1].isdigit()]) == 4
assert len(shapes(s1, "Progress title")) == 4
assert shapes(s1, "Progress now") and shapes(s1, "Progress line")
assert all(v == 0 for v in clicks(s1).values()), "el mapa no espera clics"
assert_inside(s1, ("Progress",))
expect_error([{**mapa, "actual": 9}], "actual")
print("T2c OK")
