import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402

bug = {"tipo": "caza_error", "titular": "La función responde dos veces cuando falta un dato", "archivo": "main.py",
       "pista": "Mira qué pasa después del error 400.",
       "lineas": ["import functions_framework", "", "@functions_framework.http", "def precio(request):", "    zona = request.args.get(\"zona\")",
                  "    if zona is None:", "        resp = (\"Falta la zona\", 400)", "    return f\"Zona {zona}: 30 USD\""],
       "error": {"desde": 6, "hasta": 7, "titulo": "El 400 no sale", "detalle": "Se arma la respuesta de error, pero la función sigue y responde 200."},
       "arreglo": {"lineas": ["    if zona is None:", "        return (\"Falta la zona\", 400)"], "titulo": "Devuelve el error",
                   "detalle": "Con return la función termina en cuanto falta el dato."}}
prs, rep = render([bug])
assert_clean(rep)
s = slide_of(prs, 1)
assert s.slide_layout.name == "M07_Layered_Stack_Detail"
ap = clicks(s)
by = {x.name: x for x in s.shapes}
assert ap[by["Bug highlight"].shape_id] == 1 and ap[by["Bug step 1"].shape_id] == 1
assert ap[by["Bug step 2"].shape_id] == 2 and ap[by["Terminal code fix"].shape_id] == 2
assert ap[by["Bug hint"].shape_id] == 0 and ap[by["Terminal code"].shape_id] == 0
ids = [x.shape_id for x in s.shapes]
assert ids.index(by["Bug highlight"].shape_id) < ids.index(by["Terminal code"].shape_id), "el resaltado va bajo el texto"
assert_inside(s, ("Bug", "Terminal code"))
expect_error([{**bug, "error": {**bug["error"], "hasta": 30}}], "error")
expect_error([{**bug, "arreglo": {"titulo": "x", "detalle": "y", "lineas": []}}], "arreglo")
print("caza_error OK")
