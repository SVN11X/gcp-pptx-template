"""Flow, order and comparison cards and terminals are sized to their content: at most 30% empty, centered in the body, with a gap above the footnote."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, render, shapes, slide_of  # noqa: E402

from pptx.enum.text import MSO_ANCHOR  # noqa: E402

import gcp_design as d  # noqa: E402
import gcp_layouts as gl  # noqa: E402

MAX_EMPTY = 0.30
TOL = 0.06


def ink(s):
    """Box of what a shape really draws: a text shape is as tall as its wrapped lines, anchored like the shape."""
    x0, y0, x1, y1 = box(s)
    if s.has_text_frame and s.text_frame.text.strip() and s.text_frame.word_wrap is not False and not s.name.startswith("Terminal code"):
        run = next(r for p in s.text_frame.paragraphs for r in p.runs)
        h = len(d.wrap_lines(s.text_frame.text, run.font.size.pt, x1 - x0)) * d.line_height_in(run.font.size.pt)
        if h < y1 - y0:
            if s.text_frame.vertical_anchor == MSO_ANCHOR.MIDDLE:
                y0 += (y1 - y0 - h) / 2
            y1 = y0 + h
    return x0, y0, x1, y1


def empty_share(slide, card, skip=("Order ring",)):
    """Share of a card's height not covered by the span of the shapes inside it."""
    x0, y0, x1, y1 = box(card)
    inner = [ink(s) for s in slide.shapes if s is not card and not s.name.startswith(skip) and box(s)[0] >= x0 - 0.01 and box(s)[2] <= x1 + 0.01
             and box(s)[1] >= y0 - 0.01 and box(s)[3] <= y1 + 0.01 and (box(s)[3] - box(s)[1]) < (y1 - y0) - 0.01]
    assert inner, f"{card.name} has no content"
    return 1 - (max(b[3] for b in inner) - min(b[1] for b in inner)) / (y1 - y0)


def assert_filled(slide, cards, what):
    for c in cards:
        share = empty_share(slide, c)
        assert share <= MAX_EMPTY + 0.005, f"{what} '{c.name}' is {share:.0%} empty (limit {MAX_EMPTY:.0%})"


def text_shape(slide, fragment):
    return next(s for s in slide.shapes if s.has_text_frame and fragment in s.text_frame.text)


def assert_centered(slide, top, bottom, what, limit=gl.CARD_BOTTOM):
    above, below = top - d.Y_BODY, limit - bottom
    assert abs(above - below) <= TOL, f"{what} is not centered in the body: {above:.2f} above, {below:.2f} below"


wide = {"tipo": "concepto_visual", "titular": "Cloud Storage guarda objetos dentro de buckets sin carpetas",
        "visual": {"flujo": {"ejemplo": "gs://bookshelf/2026/libro.jpg usa barras en el nombre",
                             "nodos": [{"texto": "Bucket único", "icono": "inventory_2", "nota": "Contenedor con nombre global y ubicación fija."},
                                       {"texto": "Prefijo simulado", "icono": "folder", "nota": "Las barras organizan sin crear carpetas reales."},
                                       {"texto": "Objeto", "icono": "description", "nota": "Bytes planos leídos por una ruta de HTTP."}]}},
        "hallazgo": "el espacio de nombres es plano y las carpetas son solo prefijos."}
narrow = {"tipo": "concepto_visual", "titular": "Tres pasos suben una imagen al registro",
          "visual": {"flujo": [{"texto": "Construir", "icono": "build", "nota": "docker build"}, {"texto": "Subir", "icono": "cloud_upload", "nota": "docker push"},
                               {"texto": "Desplegar", "icono": "rocket_launch", "nota": "kubectl apply"}]},
          "pasos": [{"titulo": "Construir", "detalle": "Crea la imagen."}, {"titulo": "Subir", "detalle": "La envía al registro."}, {"titulo": "Desplegar", "detalle": "Corre en el clúster."}]}
terminal = {"tipo": "concepto_visual", "titular": "Dos comandos dejan listo un proyecto de práctica",
            "visual": {"titulo": "Cloud Shell", "terminal": ["gcloud config set project mi-proyecto", "gcloud services enable run.googleapis.com"]},
            "pasos": [{"titulo": "Consola", "detalle": "La interfaz web.", "icono": "web"}, {"titulo": "Cloud Shell", "detalle": "Terminal en el navegador.", "icono": "terminal"}],
            "hallazgo": "cada servicio necesita su API activada."}
order = {"tipo": "ordena_pasos", "titular": "Ordena los cuatro pasos de una versión nueva", "consigna": "Antes del clic, ordénalos de memoria",
         "pasos": [{"titulo": "Subir marcador:v2 al registro", "icono": "cloud_upload"}, {"titulo": "Cambiar la imagen con set image", "icono": "edit_note"},
                   {"titulo": "Vigilar con rollout status", "icono": "visibility"}, {"titulo": "Volver con rollout undo si falla", "icono": "history"}],
         "desorden": [3, 1, 4, 2]}
compare = {"tipo": "antes_despues", "titular": "Una retención con Bucket Lock vuelve imborrables los datos",
           "criterios": [{"criterio": "Borrado", "actual": "Cualquier editor puede borrar objetos", "propuesta": "Nadie borra antes de 7 años", "delta": "Política de retención"},
                         {"criterio": "Cambio de la política", "actual": "Se puede acortar o quitar", "propuesta": "Queda bloqueada para siempre", "delta": "Bucket Lock"},
                         {"criterio": "Costo en el tiempo", "actual": "Todo en Standard", "propuesta": "Lifecycle a Coldline o Archive", "delta": "Ahorro continuo"}]}
terms = [{"termino": "Bucket Lock", "definicion": "Bloquea de forma permanente la política de retención de un bucket."}]

prs, rep = render([wide, narrow, terminal, order, compare], terms=terms)
assert_clean(rep)

s = slide_of(prs, 1)
nodes = shapes(s, "Visual flow node ")
assert len(nodes) == 3
assert_filled(s, nodes, "wide flow node")
panel = shapes(s, "Visual flow panel")[0]
band = text_shape(s, "Concepto clave")
assert_centered(s, box(panel)[1], box(band)[3], "wide flow with its band")
assert 0 <= box(band)[1] - box(panel)[3] <= 0.3, "the takeaway band sits right under the flow"

s = slide_of(prs, 2)
nodes = [x for x in shapes(s, "Visual flow node ") if x.name[len("Visual flow node "):].isdigit()]
assert len(nodes) == 3
assert_filled(s, nodes, "narrow flow node")

s = slide_of(prs, 3)
term = shapes(s, "Terminal")[0]
assert empty_share(s, term) <= MAX_EMPTY, f"terminal is {empty_share(s, term):.0%} empty"
assert box(term)[3] - box(term)[1] < 3.0, "the terminal is sized to two commands"

for k, word in ((4, "Reto"), (5, "Orden correcto")):
    s = slide_of(prs, k)
    cards = shapes(s, "Order card ")
    assert len(cards) == 4
    assert_filled(s, cards, "order card")
    banner = text_shape(s, word)
    assert_centered(s, box(banner)[1], max(box(c)[3] for c in cards), "order challenge" if k == 4 else "order solution")

s = slide_of(prs, 6)
rows = shapes(s, "Compare ")
assert len(rows) == 6, "three criteria in two rows of cards"
assert_filled(s, rows, "comparison card")
foot = shapes(s, "Term footnote")[0]
low = max(box(c)[3] for c in rows)
assert box(foot)[1] - low >= 0.1, f"the footnote touches the cards: cards end at {low:.2f}, footnote starts at {box(foot)[1]:.2f}"
assert_centered(s, min(box(x)[1] for x in s.shapes if x.has_text_frame and x.text_frame.text == "Situación actual"), low, "comparison cards", gl.COMPARE_BOTTOM)
LONG_DETAIL = "Explica qué hace este comando en el laboratorio."
steps = {"tipo": "terminal_paso", "titular": "Cuatro comandos cortos junto a un panel largo",
         "pasos": [{"comando": f"kubectl config {c}", "titulo": f"Paso {k}", "detalle": LONG_DETAIL}
                   for k, c in enumerate(("get-contexts", "current-context", "use-context my-cluster", "view"), 1)]}
bug = {"tipo": "caza_error", "titular": "Una ruta con barras rompe el separador de sed", "archivo": "deploy.sh",
       "pista": "Cuenta las barras de la segunda línea después de reemplazar la variable.",
       "lineas": ["IMG=us-docker.pkg.dev/proyecto/repo/app:v1", "sed -i \"s/IMAGE_HERE/${IMG}/g\" k8s/deployment.yaml", "kubectl apply -f k8s/deployment.yaml"],
       "error": {"desde": 2, "hasta": 2, "titulo": "Barras repetidas", "detalle": "La ruta de la variable trae barras y sed las toma como parte de su orden."},
       "arreglo": {"lineas": ["sed -i \"s#IMAGE_HERE#${IMG}#g\" \\", "  k8s/deployment.yaml"], "titulo": "Otro separador", "detalle": "Con # la ruta ya no estorba."}}
fill = {"tipo": "completa_comando", "titular": "Una bandera enciende el autoscaler del clúster",
        "lineas": ["gcloud container clusters create mi-cluster \\", "  --enable-____ \\", "  --location=us-central1"],
        "pista": "Nodos que se suman solos.",
        "opciones": [{"letra": "A", "texto": "autorepair"}, {"letra": "B", "texto": "autoscaling"}, {"letra": "C", "texto": "vertical-pod-autoscaling"}],
        "respuesta": "B", "por_que": "Suma y quita nodos según la demanda."}
prs, rep = render([steps, bug, fill])
assert_clean(rep)
for k, name in ((1, "Terminal card"), (2, "Bug card"), (3, "Fill card"), (4, "Fill card")):
    s = slide_of(prs, k)
    card = shapes(s, name)[0]
    share = empty_share(s, card)
    assert share <= MAX_EMPTY + 0.005, f"slide {k} '{name}' is {share:.0%} empty under short code (limit {MAX_EMPTY:.0%})"
print("card fill OK")
