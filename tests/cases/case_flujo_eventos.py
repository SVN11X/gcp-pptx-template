import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, assert_inside, clicks, expect_error, overlaps, render, shapes, slide_of  # noqa: E402
import gcp_design as d  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.oxml.ns import qn  # noqa: E402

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

COLORS = ["blue", "green", "yellow", "red"]
for k, spec in ((1, fila), (2, estrella)):
    s = slide_of(prs, k)
    steps = sorted((x for x in s.shapes if x.name.startswith("Flow step ")), key=lambda x: int(x.name.split()[-1]))
    for i, st in enumerate(steps, 1):
        name = COLORS[(i - 1) % 4]
        assert st.auto_shape_type == MSO_SHAPE.OVAL, "the number sits in a circle of its own, never in the arrow tip"
        assert st.text_frame.text == str(i), "the number sits inside the badge"
        assert st.fill.fore_color.rgb == d.chip_colors(name, 11)[0], f"marker {i} color"
        assert st.line.color.rgb == d.C["bg_content"], "a white ring cuts the line cleanly"
        arrow = [x for x in s.shapes if x.name.startswith(f"Flow arrow {i}")][0]
        assert arrow.line.color.rgb == d.C[name], f"arrow {i} color"
        last = max((x for x in s.shapes if x.name.split(".")[0] == f"Flow arrow {i}"), key=lambda x: x.name)
        assert last._element.find(".//" + qn("a:tailEnd")) is not None, "every hop ends in a small tip"
        log = [x for x in s.shapes if x.name == f"Flow log {i}"][0]
        assert log.text_frame.paragraphs[0].runs[0].font.color.rgb is not None
    if k == 2:
        assert steps[4].fill.fore_color.rgb == steps[0].fill.fore_color.rgb, "the fifth event cycles back to blue"
        assert not steps[4].fill.fore_color.rgb == steps[1].fill.fore_color.rgb
    for st in steps:
        for ar in (x for x in s.shapes if x.name.startswith("Flow arrow ") and x.name.split()[2].split(".")[0] == st.name.split()[-1]):
            ax0, ay0, ax1, ay1 = box(ar)
            long_side = max(ax1 - ax0, ay1 - ay0)
            if st.rotation in (0.0, 180.0) and ay1 - ay0 < 0.01:
                assert long_side > box(st)[2] - box(st)[0], "the arrow is longer than its marker"
# the pair arc <-> run of the row case runs as two separated lanes with a gap between their markers
row = slide_of(prs, 1)
m2, m3 = (next(x for x in row.shapes if x.name == f"Flow step {n}") for n in (2, 3))
b2, b3 = box(m2), box(m3)
assert max(b2[1], b3[1]) - min(b2[3], b3[3]) > 0, f"markers of a pair touch: {b2} {b3}"
a2, a3 = (next(x for x in row.shapes if x.name == f"Flow arrow {n}") for n in (2, 3))
assert abs(box(a2)[1] - box(a3)[1]) > 0.3, "the arrows of a pair run apart"
long_name = {**fila, "nodos": [{**n, "titulo": "pago-confirmado"} if i == 1 else n for i, n in enumerate(fila["nodos"])]}
long_name["nodos"] += [{"id": f"x{i}", "titulo": f"Nodo {i}", "icono": "hub"} for i in range(5 - len(long_name["nodos"]))]
prs2, rep2 = render([long_name])
assert_clean(rep2)
title = next(x for x in slide_of(prs2, 1).shapes if x.has_text_frame and x.text_frame.text == "pago-confirmado")
assert title.text_frame.paragraphs[0].runs[0].font.size.pt < 13, "a long node name shrinks to fit a row of 5"
print("T4 OK")
