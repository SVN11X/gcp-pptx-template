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
texts = {x.name: x.text_frame.text for x in s.shapes if x.name.startswith("Tile selector text ")}
assert "web-a1, web-b2" in texts["Tile selector text 1"] and "api-c3" in texts["Tile selector text 2"] and "ningún Pod" in texts["Tile selector text 3"], texts
assert_inside(s, ("Selector ", "Tile "))

six = {
    **selector,
    "titular": "Seis Pods con nombres largos caben en dos filas de tres",
    "pods": [
        {"nombre": "marcador-7f2", "etiquetas": {"app": "marc", "track": "stable"}},
        {"nombre": "marcador-9c1", "etiquetas": {"app": "marc", "track": "canary"}},
        {"nombre": "auth-1", "etiquetas": {"app": "auth", "track": "stable"}},
        {"nombre": "auth-2", "etiquetas": {"app": "auth", "track": "stable"}},
        {"nombre": "secure-fortune", "etiquetas": {"app": "web"}},
        {"nombre": "frontend-8e0", "etiquetas": {"app": "frontend", "secure": "enabled"}},
    ],
    "selectores": [
        {"servicio": "marcador", "selector": {"app": "marc"}, "explicacion": "Toma los dos Pods del marcador, estables y canary."},
        {"servicio": "marcador-estable", "selector": {"app": "marc", "track": "stable"}, "explicacion": "Exige los dos pares, así que deja fuera al canary."},
        {"servicio": "pagos", "selector": {"app": "pagos"}, "explicacion": "Ningún Pod tiene app pagos, así que no hay destinos.", "sin_coincidencias": True},
    ],
}
prs2, rep2 = render([six])
assert_clean(rep2)
s6 = slide_of(prs2, 1)
clicks(s6)
assert len(shapes(s6, "Tile pod")) == 6
assert_inside(s6, ("Selector ", "Tile "))

expect_error([{**selector, "selectores": [{**selector["selectores"][2], "sin_coincidencias": False}]}], "ningún pod")
expect_error([{**selector, "selectores": [{**selector["selectores"][0], "sin_coincidencias": True}]}], "sin_coincidencias")
expect_error([{**selector, "pods": selector["pods"][:2]}], "pods")
expect_error([{**selector, "pods": [{**selector["pods"][0], "etiquetas": {"app": "un-valor-demasiado-largo"}}, *selector["pods"][1:]]}], "18")
print("selector_etiquetas OK")
