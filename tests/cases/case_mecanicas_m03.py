import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, clicks, expect_error, render, slide_of  # noqa: E402

fill = {"tipo": "completa_comando", "titular": "Una bandera elige qué evento del bucket despierta la función",
        "lineas": ["gcloud functions deploy crear-entrada \\", "  --gen2 --region=us-central1 \\",
                   "  --trigger-event-filters=\"type=____\" \\", "  --trigger-event-filters=\"bucket=ordenes\""],
        "pista": "Busca el evento de un objeto que terminó de subir.",
        "opciones": [{"letra": "A", "texto": "google.cloud.storage.object.v1.finalized"},
                     {"letra": "B", "texto": "google.cloud.storage.object.v1.deleted"},
                     {"letra": "C", "texto": "google.cloud.pubsub.topic.v1.messagePublished"}],
        "respuesta": "A", "por_que": "finalized llega cuando un objeto nuevo termina de escribirse en el bucket."}
matrix = {"tipo": "matriz_permisos", "titular": "Solo quien tiene el rol de invocador puede llamar a cada función",
          "identidades": ["allUsers", "Cuenta del lector"], "destinos": ["vender", "validar-puerta"],
          "celdas": [{"identidad": "allUsers", "destino": "vender", "valor": "si", "motivo": "vender permite llamadas sin autenticar."},
                     {"identidad": "allUsers", "destino": "validar-puerta", "valor": "no", "motivo": "Sin rol de invocador, la llamada se rechaza."},
                     {"identidad": "Cuenta del lector", "destino": "vender", "valor": "si", "motivo": "Si vender es pública, cualquiera entra."},
                     {"identidad": "Cuenta del lector", "destino": "validar-puerta", "valor": "si", "motivo": "Tiene el rol de invocador en esa función."}]}
order = {"tipo": "ordena_pasos", "titular": "Una función remota de BigQuery se arma en tres pasos",
         "consigna": "Antes de cada clic, decide qué paso va ahora.",
         "pasos": [{"titulo": "Crear la conexión", "detalle": "Una conexión de BigQuery.", "icono": "hub"},
                   {"titulo": "Dar el rol de invocador", "detalle": "A la cuenta de la conexión."},
                   {"titulo": "Crear la función", "detalle": "La sentencia que la declara."}],
         "desorden": [2, 3, 1]}
myth = {"tipo": "mito_realidad", "titular": "Tres ideas sobre funciones que conviene revisar",
        "frases": [{"frase": "Una variable global se pierde en cada llamada.", "veredicto": "mito", "motivo": "Vive mientras la instancia sigue activa."},
                   {"frase": "Un reintento puede ejecutar dos veces el mismo evento.", "veredicto": "realidad", "motivo": "Por eso la función debe ser idempotente."},
                   {"frase": "Más memoria nunca cambia la velocidad.", "veredicto": "mito", "motivo": "La capacidad de cálculo depende de la memoria elegida."}]}
prs, rep = render([fill, matrix, order, myth])
assert_clean(rep)

q = slide_of(prs, 1)
assert not any(x.name in ("Terminal code answer", "Fill answer row", "Fill answer card") for x in q.shapes), "the question slide holds no answer"
s = slide_of(prs, 2)
by = {x.name: x for x in s.shapes}
ap = clicks(s)
assert by["Terminal code answer"].text_frame.text == "google.cloud.storage.object.v1.finalized"
assert ap.get(by["Terminal code answer"].shape_id, 0) == 0 and ap.get(by["Fill answer row"].shape_id, 0) == 0, "the answer slide shows the answer without a click"
assert ap.get(by["Terminal code option B"].shape_id, 0) == 0, "the options wait from the start"
before, slot, after, below = by["Terminal code before"], by["Fill blank"], by["Terminal code after"], by["Terminal code below"]
assert abs(before.top - slot.top) < 914400 * 0.05, "the blank sits on its line"
order_names = [x.name for x in s.shapes]
assert order_names.index("Terminal code") < order_names.index("Terminal code before") < order_names.index("Terminal code after") < order_names.index("Terminal code below"), order_names
assert slot.left + slot.width <= after.left + 1e-6 * 914400, "blank slot never overlaps after text"

s = slide_of(prs, 3)
ap = clicks(s)
steps = sorted((x for x in s.shapes if x.name.startswith("Matrix step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in steps] == [1, 2, 3, 4]
assert sum(1 for x in s.shapes if x.name == "Matrix slot") == 4

s_chal = slide_of(prs, 4)
assert not any(x.name.startswith("Order step ") for x in s_chal.shapes), "el reto no revela números"
slots = [x for x in s_chal.shapes if x.name == "Order slot"]
assert len(slots) == 3 and all(sl.text_frame.text == "?" for sl in slots)

s_sol = slide_of(prs, 5)
ap = clicks(s_sol)
chips = {int(x.name.split()[-1]): x for x in s_sol.shapes if x.name.startswith("Order step ")}
assert [ap[chips[k].shape_id] for k in (1, 2, 3)] == [1, 2, 3]
assert chips[1].left < chips[2].left < chips[3].left, "la solución ordena de izquierda a derecha"

s = slide_of(prs, 6)
ap = clicks(s)
pills = sorted((x for x in s.shapes if x.name.startswith("Myth step ")), key=lambda x: int(x.name.split()[-1]))
assert [p.text_frame.text for p in pills] == ["Mito", "Realidad", "Mito"]
assert [ap[p.shape_id] for p in pills] == [1, 2, 3]

expect_error([{**fill, "lineas": ["gcloud functions deploy x"]}], "hueco")
expect_error([{**matrix, "celdas": matrix["celdas"][:3]}], "celdas")
expect_error([{**order, "desorden": [1, 2, 3]}], "desorden")
expect_error([{**myth, "frases": [{**f, "veredicto": "mito"} for f in myth["frases"]]}], "mezcla")
print("mecanicas m03 OK")
