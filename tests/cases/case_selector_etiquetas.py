import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

selector = {
    "tipo": "selector_etiquetas",
    "titular": "Un Service encuentra sus Pods por etiquetas y no por nombre",
    "pods": [
        {"nombre": "web-a1", "etiquetas": {"app": "web", "tier": "front"}},
        {"nombre": "web-b2", "etiquetas": {"app": "web", "tier": "front"}},
        {"nombre": "api-c3", "etiquetas": {"app": "api", "tier": "back"}},
        {"nombre": "db-d4", "etiquetas": {"app": "db"}},
    ],
    "selectores": [
        {"servicio": "web-svc", "selector": {"app": "web"}, "explicacion": "Elige cada Pod con app web."},
        {"servicio": "back-svc", "selector": {"tier": "back"}, "explicacion": "Solo cuenta la etiqueta tier."},
        {"servicio": "vacio-svc", "selector": {"app": "cache"}, "explicacion": "Ninguna etiqueta coincide.", "sin_coincidencias": True},
    ],
    "concepto_clave": "El Service nunca mira nombres: solo busca Pods cuyas etiquetas incluyan todo su selector.",
}

prs, rep = render([selector])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
rows = sorted((x for x in s.shapes if x.name.startswith("Selector step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in rows] == [1, 2, 3], ap
assert all(ap.get(x.shape_id, 0) == 0 for x in shapes(s, "Tile pod")), "pods show on entry"
assert all(ap.get(x.shape_id, 0) == 0 for x in shapes(s, "Tile name"))
rings = shapes(s, "Tile ring ")
by = {}
for r in rings:
    by.setdefault(r.name.split()[-1], []).append(ap[r.shape_id])
assert by == {"1": [1, 1], "2": [2]}, by
texts = {x.name: x.text_frame.text for x in s.shapes if x.name.startswith("Selector text ")}
assert "web-a1, web-b2" in texts["Selector text 1"] and "api-c3" in texts["Selector text 2"] and "ningún Pod" in texts["Selector text 3"], texts
assert_inside(s, ("Selector ", "Tile "))

expect_error([{**selector, "selectores": [{**selector["selectores"][2], "sin_coincidencias": False}]}], "ningún pod")
expect_error([{**selector, "selectores": [{**selector["selectores"][0], "sin_coincidencias": True}]}], "sin_coincidencias")
expect_error([{**selector, "pods": selector["pods"][:2]}], "pods")
expect_error([{**selector, "pods": [{**selector["pods"][0], "etiquetas": {"app": "un-valor-demasiado-largo"}}, *selector["pods"][1:]]}], "18")
print("selector_etiquetas OK")
