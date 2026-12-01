import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

pausa = {"tipo": "pausa", "titular": "Pausa corta para que la memoria guarde lo visto", "minutos": 3,
         "acciones": [{"texto": "Párate y estira la espalda", "icono": "self_improvement"}, {"texto": "Toma un vaso de agua", "icono": "water_drop"}],
         "al_volver": "veremos cómo Eventarc entrega los eventos"}
prs, rep = render([pausa])
assert_clean(rep)
s2 = slide_of(prs, 1)
assert s2.slide_layout.name == "M03_Executive_KPI_Hero"
ap2 = clicks(s2)
assert all(v == 0 for v in ap2.values()), "la pausa no espera clics"
assert len(shapes(s2, "Pause action")) == 2 and shapes(s2, "Pause minutes")[0].text_frame.text == "3"
assert_inside(s2, ("Pause",))
expect_error([{**pausa, "minutos": 30}], "minutos")
print("T1b OK")
