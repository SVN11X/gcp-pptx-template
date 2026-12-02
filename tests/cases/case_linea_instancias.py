import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402
import ux_lint  # noqa: E402

tl = {"tipo": "linea_instancias", "titular": "La primera petición espera el arranque y las siguientes no",
      "carriles": [{"id": "a", "titulo": "Instancia 1"}, {"id": "b", "titulo": "Instancia 2"}],
      "tramos": [{"carril": "a", "desde": 0, "hasta": 2, "estado": "frio", "etiqueta": "Arranque en frío", "detalle": "Sin instancias, la primera petición espera."},
                {"carril": "a", "desde": 2, "hasta": 4, "estado": "atiende", "etiqueta": "Atiende", "detalle": "La instancia responde la petición."},
                {"carril": "a", "desde": 4, "hasta": 7, "estado": "ociosa", "etiqueta": "Lista", "detalle": "Queda caliente y reutiliza lo cargado."},
                {"carril": "b", "desde": 3, "hasta": 5, "estado": "frio", "etiqueta": "Otra arranca", "detalle": "Un pico pide otra instancia."},
                {"carril": "a", "desde": 7, "hasta": 9, "estado": "apagada", "etiqueta": "Se apaga", "detalle": "Sin tráfico, escala a cero."}]}
prs, rep = render([tl])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
gone = ux_lint.disappear(s)
by = {x.name: x for x in s.shapes}
assert [ap[by[f"Instance step {k}"].shape_id] for k in range(1, 6)] == [1, 2, 3, 4, 5]
assert [ap[by[f"Instance note {k}"].shape_id] for k in range(1, 6)] == [1, 2, 3, 4, 5]
assert not gone, "every narration stays, so a static export shows them all in order"
notes = [by[f"Instance note {k}"] for k in range(1, 6)]
assert notes[0].top == notes[1].top == notes[2].top < notes[3].top == notes[4].top
assert notes[0].left < notes[1].left < notes[2].left and notes[3].left == notes[0].left
assert len([x for x in s.shapes if x.name == "Instance legend"]) == 4
assert_inside(s, ("Instance",))
expect_error([{**tl, "tramos": [*tl["tramos"], {"carril": "a", "desde": 1, "hasta": 3, "estado": "atiende", "etiqueta": "x", "detalle": "y"}]}], "superponen")
expect_error([{**tl, "tramos": [{**tl["tramos"][0], "estado": "tibia"}, tl["tramos"][1]]}], "estado")
print("linea_instancias OK")
