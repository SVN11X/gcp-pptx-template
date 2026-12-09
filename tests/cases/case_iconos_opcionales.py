"""Optional `icono` fields of existing types: with them the icon is drawn, without them the slide stays as before."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, expect_error, render, shapes, slide_of  # noqa: E402

ICON_PREFIX = "Symbol|"


def icons(slide, name=None):
    return [x for x in slide.shapes if x.name.startswith(ICON_PREFIX) and (name is None or x.name == ICON_PREFIX + name)]


# antes_despues: icon before the criterion and before the delta
ba = {
    "tipo": "antes_despues", "titular": "Un Deployment reemplaza el cuidado manual de cada Pod",
    "etiqueta_actual": "Con Pods sueltos", "etiqueta_propuesta": "Con un Deployment",
    "criterios": [
        {"criterio": "Un Pod se cae", "actual": "Alguien lo nota y lo crea a mano.", "propuesta": "El controlador crea otro solo.", "delta": "0 min", "delta_color": "green", "icono": "restart_alt"},
        {"criterio": "Subir a 5 réplicas", "actual": "Cinco comandos, uno por Pod.", "propuesta": "Cambias un número en el archivo.", "delta": "1 línea", "delta_color": "blue", "icono": "open_in_full"},
        {"criterio": "Limpiar pruebas", "actual": "Borras cada Pod con su nombre.", "propuesta": "Borras el Deployment y se van todos.", "delta": "1 comando", "delta_color": "red", "icono": "delete"},
    ],
}
plain_ba = {**ba, "criterios": [{k: v for k, v in c.items() if k != "icono"} for c in ba["criterios"]]}

prs, rep = render([ba, plain_ba])
assert_clean(rep)
s1, s2 = slide_of(prs, 1), slide_of(prs, 2)
assert len(icons(s1)) == 6, "each criterion has an icon in the top and in the bottom card"
assert not icons(s2), "a slide without icono has no icons"
for name in ("restart_alt", "open_in_full", "delete"):
    top, bottom = sorted(icons(s1, name), key=lambda x: x.top)
    assert top.top < bottom.top
    crit = next(x for x in s1.shapes if x.has_text_frame and x.text_frame.text in {c["criterio"] for c in ba["criterios"]} and abs(x.top - top.top) < 914400 * 0.1 and abs(x.left - top.left) < 914400 * 0.6)
    assert box(top)[2] <= box(crit)[0] + 0.01, "the icon sits before the criterion text"
print("iconos opcionales antes_despues OK")

# mito_realidad: the icon takes the place of the number badge, red for a myth and green for a reality
myth = {
    "tipo": "mito_realidad", "titular": "Lo que suele creerse de los Pods y lo que pasa de verdad",
    "frases": [
        {"frase": "Un Pod caído se arregla solo.", "veredicto": "mito", "motivo": "Solo si un controlador lo vigila.", "icono": "wifi_off"},
        {"frase": "Un Deployment repone los Pods.", "veredicto": "realidad", "motivo": "Compara lo deseado con lo real.", "icono": "restart_alt"},
        {"frase": "Dos Pods comparten IP.", "veredicto": "mito", "motivo": "Cada Pod tiene la suya."},
    ],
}
prs, rep = render([myth, {**myth, "frases": [{k: v for k, v in f.items() if k != "icono"} for f in myth["frases"]]}])
assert_clean(rep)
m1, m2 = slide_of(prs, 1), slide_of(prs, 2)
assert len(icons(m1, "wifi_off")) == 1 and len(icons(m1, "restart_alt")) == 1
assert not icons(m2)
chips1 = [x for x in m1.shapes if x.shape_type is not None and x.has_text_frame and x.text_frame.text in ("1", "2", "3")]
assert sorted(x.text_frame.text for x in chips1) == ["3"], "only the phrase without icono keeps its number"
chips2 = [x for x in m2.shapes if x.has_text_frame and x.text_frame.text in ("1", "2", "3")]
assert len(chips2) == 3, "a slide without icono keeps all its number badges"
def fill_of(shape):
    return str(shape.fill.fore_color.rgb)
circles = {x.name: x for x in m1.shapes if x.name.startswith("Symbol chip|")}
assert fill_of(circles["Symbol chip|wifi_off"]) != fill_of(circles["Symbol chip|restart_alt"]), "mito and realidad use different tints"
print("iconos opcionales mito_realidad OK")

# repaso: its own icon and color per card instead of the same question mark
review = {
    "tipo": "repaso", "titular": "Repasa qué hace cada objeto de Kubernetes",
    "preguntas": [
        {"pregunta": "¿Qué hace un Pod?", "respuesta": "Agrupa uno o más contenedores.", "icono": "deployed_code", "color": "red"},
        {"pregunta": "¿Y un Service?", "respuesta": "Da una dirección estable a los Pods.", "icono": "lan", "color": "green"},
        {"pregunta": "¿Y un Deployment?", "respuesta": "Mantiene el número de Pods deseado.", "icono": "restart_alt"},
    ],
}
plain_review = {**review, "preguntas": [{k: v for k, v in q.items() if k not in ("icono", "color")} for q in review["preguntas"]]}
prs, rep = render([review, plain_review])
assert_clean(rep)
r1, r2 = slide_of(prs, 1), slide_of(prs, 2)
for name in ("deployed_code", "lan", "restart_alt"):
    assert len(icons(r1, name)) == 1
assert not icons(r1, "help"), "no card keeps the shared question mark"
assert len(icons(r2, "help")) == 3, "without icono every card keeps the question mark"
c1 = {x.name: x for x in r1.shapes if x.name.startswith("Symbol chip|")}
assert str(c1["Symbol chip|deployed_code"].fill.fore_color.rgb) != str(c1["Symbol chip|lan"].fill.fore_color.rgb), "each card has its own color"
print("iconos opcionales repaso OK")

# kpi_heroe: an icon above each value, in the color of the KPI
kpi = {
    "tipo": "kpi_heroe", "titular": "Tres señales muestran que el clúster está sano",
    "pregunta": "¿Cómo sabes que el despliegue salió bien?",
    "kpis": [
        {"valor": "3 de 3", "etiqueta": "Pods listos", "evidencia": "kubectl get pods", "color": "green", "icono": "thumb_up"},
        {"valor": "0", "etiqueta": "Reinicios en la última hora", "evidencia": "Columna RESTARTS", "color": "blue", "icono": "health_and_safety"},
        {"valor": "120 ms", "etiqueta": "Respuesta del Service", "evidencia": "Prueba con curl", "color": "red", "icono": "timer_off"},
    ],
}
plain_kpi = {**kpi, "kpis": [{k: v for k, v in x.items() if k != "icono"} for x in kpi["kpis"]]}
prs, rep = render([kpi, plain_kpi])
assert_clean(rep)
k1, k2 = slide_of(prs, 1), slide_of(prs, 2)
assert len(icons(k1)) == 3 and not icons(k2)
values = sorted((x for x in k1.shapes if x.name.startswith("KPI ")), key=lambda x: x.left)
for ic, name in zip(sorted(icons(k1), key=lambda x: x.left), ("thumb_up", "health_and_safety", "timer_off")):
    assert ic.name == ICON_PREFIX + name
for ic, v in zip(sorted(icons(k1), key=lambda x: x.left), values):
    assert box(ic)[3] <= box(v)[1] + 1.0, "the icon sits above the value"
    assert abs(box(ic)[0] - box(v)[0]) < 0.12, "the icon starts at the value's left edge"
print("iconos opcionales kpi_heroe OK")

# bucle_reconciliacion: icon at the start of the event card, and larger tiles and text with 1 or 2 events
loop = {
    "tipo": "bucle_reconciliacion", "titular": "Kubernetes compara lo deseado con lo real y actúa hasta que coincidan",
    "objeto": "Pod", "deseado": {"texto": "replicas: 3", "cantidad": 3},
    "eventos": [
        {"accion": "Se cae un Pod por un error del nodo.", "real": 2, "reaccion": "El controlador crea un Pod nuevo.", "final": 3, "icono": "cloud_off"},
        {"accion": "Alguien borra un Pod a mano.", "real": 2, "reaccion": "El controlador crea otro.", "final": 3, "icono": "delete"},
    ],
}
three = {**loop, "eventos": [*loop["eventos"], {"accion": "Se agrega un Pod extra.", "real": 4, "reaccion": "Borra el sobrante.", "icono": "add_circle"}]}
plain_loop = {**loop, "eventos": [{k: v for k, v in e.items() if k != "icono"} for e in loop["eventos"]]}
prs, rep = render([loop, three, plain_loop])
assert_clean(rep)
l2, l3, l0 = slide_of(prs, 1), slide_of(prs, 2), slide_of(prs, 3)
assert len(icons(l2, "cloud_off")) == 1 and len(icons(l2, "delete")) == 1
assert len(icons(l3, "add_circle")) == 1 and len(icons(l3, "cloud_off")) == 1 and len(icons(l3, "delete")) == 1
assert not any(icons(l0, n) for n in ("cloud_off", "delete", "add_circle"))
card = next(x for x in l2.shapes if x.name == "Loop step 1")
ic = icons(l2, "cloud_off")[0]
assert box(card)[0] < box(ic)[0] and box(ic)[2] < box(card)[2], "the icon sits inside the event card, at its start"
txt = next(x for x in l2.shapes if x.name == "Loop event 1")
assert box(ic)[2] <= box(txt)[0] + 0.01, "the event text starts after the icon"
def tile_h(sl):
    return box(next(x for x in sl.shapes if x.name == "Loop real tile"))[3] - box(next(x for x in sl.shapes if x.name == "Loop real tile"))[1]
def row_h(sl):
    return box(next(x for x in sl.shapes if x.name == "Loop step 1"))[3] - box(next(x for x in sl.shapes if x.name == "Loop step 1"))[1]
assert tile_h(l2) > tile_h(l3) and row_h(l2) > row_h(l3), "with 2 events the freed height goes to tiles and rows"
assert next(x for x in l2.shapes if x.name == "Loop event 1").text_frame.paragraphs[0].runs[0].font.size.pt > next(x for x in l3.shapes if x.name == "Loop event 1").text_frame.paragraphs[0].runs[0].font.size.pt
expect_error([{**loop, "eventos": [{**loop["eventos"][0], "icono": 3}]}], "icono")
print("iconos opcionales bucle_reconciliacion OK")

# cierre: the icon takes the place of the number badge of a decision
close = {
    "titular": "Tres decisiones para seguir con el clúster",
    "conclusion": "Empieza con el modo más simple y mide antes de cambiar.",
    "decisiones": [
        {"decision": "Crear el clúster de pruebas", "responsable": "Plataforma", "semana": "Semana 1", "icono": "add_circle"},
        {"decision": "Definir las sondas de salud", "responsable": "Desarrollo", "semana": "Semana 2", "icono": "health_and_safety"},
        {"decision": "Revisar los costos", "responsable": "Finanzas", "semana": "Semana 3"},
    ],
}
prs, rep = render([], closing=close)
assert_clean(rep)
c = slide_of(prs, 1)
assert len(icons(c, "add_circle")) == 1 and len(icons(c, "health_and_safety")) == 1
nums = [x.text_frame.text for x in c.shapes if x.has_text_frame and x.text_frame.text in ("1", "2", "3")]
assert nums == ["3"], "only the decision without icono keeps its number"
print("iconos opcionales cierre OK")
