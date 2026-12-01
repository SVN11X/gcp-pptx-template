import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

card = {"tipo": "tarjetas", "titular": "Dos ideas para recordar del bloque",
        "insignias": [{"texto": "Más allá del curso", "icono": "explore"}, {"texto": "Caso Comanda", "icono": "storefront", "color": "azul"}],
        "tarjetas": [{"titulo": "Eventos", "detalle": "Un hecho que ya ocurrió."}, {"titulo": "Comandos", "detalle": "Una orden para hacer algo."}]}
prs, rep = render([card])
assert_clean(rep)
s2 = slide_of(prs, 1)
rects = sorted((s for s in s2.shapes if s.name in ("!!Badge 1", "!!Badge 2")), key=lambda s: s.left)
assert len(rects) == 2 and box(rects[-1])[2] <= 12.69, "insignias alineadas a la derecha"
assert not overlaps(rects[0], rects[1])
for r in rects:
    for p in shapes(s2, "!!Context"):
        assert not overlaps(r, p), "la insignia tapa la píldora"
expect_error([{**card, "insignias": card["insignias"] * 2}], "insignias")
print("T2e OK")
