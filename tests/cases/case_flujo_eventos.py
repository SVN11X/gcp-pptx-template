import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402

fila = {"tipo": "flujo_eventos", "titular": "Un archivo nuevo dispara una cadena de eventos",
        "nodos": [{"id": "gcs", "titulo": "Cloud Storage", "icono": "inventory_2"}, {"id": "arc", "titulo": "Eventarc", "icono": "hub"},
                  {"id": "run", "titulo": "Cloud Run", "icono": "deployed_code"}, {"id": "db", "titulo": "Firestore", "icono": "database"}],
        "eventos": [{"desde": "gcs", "hasta": "arc", "evento": "object.finalized", "detalle": "se subió una foto"},
                    {"desde": "arc", "hasta": "run", "evento": "HTTP POST", "detalle": "entrega el evento al servicio"},
                    {"desde": "run", "hasta": "arc", "evento": "ack 200", "detalle": "confirma la entrega"},
                    {"desde": "gcs", "hasta": "db", "evento": "metadata", "detalle": "guarda los datos de la foto"}]}
estrella = {"tipo": "flujo_eventos", "disposicion": "estrella", "titular": "El orquestador llama a cada servicio y espera su respuesta",
            "nodos": [{"id": "wf", "titulo": "Workflows", "detalle": "orquestador", "icono": "account_tree"},
                      {"id": "pago", "titulo": "Pagos", "detalle": "cobra", "icono": "payments"},
                      {"id": "stock", "titulo": "Inventario", "detalle": "reserva", "icono": "inventory_2"},
                      {"id": "envio", "titulo": "Envíos", "detalle": "despacha", "icono": "local_shipping"},
                      {"id": "mail", "titulo": "Avisos", "detalle": "notifica", "icono": "mail"}],
            "eventos": [{"desde": "wf", "hasta": "pago", "evento": "cobrar", "detalle": "llama al servicio de pagos"},
                        {"desde": "pago", "hasta": "wf", "evento": "ok", "detalle": "el pago fue aprobado"},
                        {"desde": "wf", "hasta": "stock", "evento": "reservar", "detalle": "aparta los productos"},
                        {"desde": "wf", "hasta": "envio", "evento": "despachar", "detalle": "crea la orden de envío"},
                        {"desde": "wf", "hasta": "mail", "evento": "avisar", "detalle": "manda el correo al cliente"}]}
prs, rep = render([fila, estrella])
assert_clean(rep)
for k, spec in ((1, fila), (2, estrella)):
    s = slide_of(prs, k)
    assert s.slide_layout.name == "M05_Architecture_Flow"
    nodes = [x for x in s.shapes if x.name.startswith("Flow node ")]
    assert len(nodes) == len(spec["nodos"]), [x.name for x in nodes]
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            assert not overlaps(a, b), f"{a.name} y {b.name} se tapan"
    assert_inside(s, ("Flow",))
    ap = clicks(s)
    steps = sorted((x for x in s.shapes if x.name.startswith("Flow step ")), key=lambda x: int(x.name.split()[-1]))
    assert [ap[x.shape_id] for x in steps] == list(range(1, len(spec["eventos"]) + 1)), [ap.get(x.shape_id) for x in steps]
    logs = [x for x in s.shapes if x.name.startswith("Flow log ") and x.name.split()[-1].isdigit()]
    assert len(logs) == len(spec["eventos"])
    assert all(ap[x.shape_id] == ap[steps[int(x.name.split()[-1]) - 1].shape_id] for x in logs), "la línea del registro llega con su paso"
    assert all(ap.get(n.shape_id, 0) == 0 for n in nodes), "los nodos entran solos"
expect_error([{**fila, "eventos": [{"desde": "gcs", "hasta": "nada", "evento": "x", "detalle": "y"}, fila["eventos"][0]]}], "evento")
expect_error([{**estrella, "eventos": [{"desde": "pago", "hasta": "stock", "evento": "x", "detalle": "y"}, estrella["eventos"][0]]}], "estrella")
print("T4 OK")
