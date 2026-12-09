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
