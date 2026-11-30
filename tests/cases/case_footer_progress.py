import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

card = {"tipo": "tarjetas", "titular": "Dos ideas para recordar del bloque", "progreso": {"actual": 2, "total": 4},
        "tarjetas": [{"titulo": "Eventos", "detalle": "Un hecho que ya ocurrió."}, {"titulo": "Comandos", "detalle": "Una orden para hacer algo."}]}
prs, rep = render([card])
assert_clean(rep)
s1 = slide_of(prs, 1)
seg = [s for s in shapes(s1, "!!Footer progress ") if s.name != "!!Footer progress label"]
assert len(seg) == 4, [s.name for s in seg]
assert shapes(s1, "!!Footer progress label")[0].text_frame.text == "Bloque 2 de 4"
assert box(sorted(seg, key=lambda s: s.left)[-1])[2] <= 12.683 - 0.74
for s in seg:
    assert box(s)[1] >= 6.79 and box(s)[3] <= 7.1, box(s)
expect_error([{**card, "progreso": {"actual": 5, "total": 4}}], "progreso")
print("T2d OK")
