import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402
import pptx_motion as pm  # noqa: E402
import ux_lint  # noqa: E402

code = {"tipo": "codigo_paso", "titular": "Un workflow es una lista de pasos con nombre", "archivo": "workflow.yaml",
        "lineas": ["main:", "  steps:", "    - leer_pedido:", "        call: http.get", "        args:", "          url: https://example.com/pedido",
                   "        result: pedido", "    # devuelve el total", "    - responder:", "        return: ${pedido.body.total}"],
        "focos": [{"desde": 1, "hasta": 2, "titulo": "Punto de entrada", "detalle": "main es el flujo que corre al ejecutar el workflow."},
                  {"desde": 3, "hasta": 7, "titulo": "Un paso llama una URL", "detalle": "call hace la petición y result guarda la respuesta."},
                  {"desde": 9, "hasta": 10, "titulo": "Devolver un valor", "detalle": "return termina el flujo con el total del pedido."}]}
prs, rep = render([code])
assert_clean(rep)
s = slide_of(prs, 1)
assert s.slide_layout.name == "M07_Layered_Stack_Detail"
hls = sorted((x for x in s.shapes if x.name.startswith("Code highlight ") and "bar" not in x.name), key=lambda x: x.name)
assert len(hls) == 3
ap = clicks(s)
gone = ux_lint.disappear(s)
assert [ap[h.shape_id] for h in hls] == [1, 2, 3], [ap[h.shape_id] for h in hls]
assert gone.get(hls[0].shape_id) == 2 and gone.get(hls[1].shape_id) == 3 and hls[2].shape_id not in gone
ids = [x.shape_id for x in s.shapes]
code_box = [x for x in s.shapes if x.name == "Terminal code"][0]
assert all(ids.index(h.shape_id) < ids.index(code_box.shape_id) for h in hls), "el resaltado va bajo el texto"
assert_inside(s, ("Code", "Terminal code"))
assert len([x for x in s.shapes if x.name.startswith("Code step ") and "chip" not in x.name]) == 3
pm.set_slide_animations(s, [{"shapes": [hls[0]], "effect": "fade", "trigger": "click"}, {"shapes": [hls[1]], "effect": "fade", "trigger": "click"}])
r = ux_lint.Report()
ux_lint.check_learning_steps(ux_lint.SlideInfo(4, s), r)
assert any("R12" in str(e) for e in r.errors), r.errors
expect_error([{**code, "focos": [{"desde": 4, "hasta": 40, "titulo": "x", "detalle": "y"}, code["focos"][0]]}], "focos")
tight = {**code, "lineas": ["const functions = require('@google-cloud/functions-framework');", *code["lineas"][1:]],
         "focos": [{"desde": 1, "hasta": 1, "titulo": "La biblioteca", "detalle": "Conecta el código."},
                   {"desde": 2, "hasta": 2, "titulo": "Los pasos", "detalle": "Empieza la lista."},
                   {"desde": 3, "hasta": 3, "titulo": "Un paso", "detalle": "Tiene nombre."}]}
prs, rep = render([tight])
assert_clean(rep)
s = slide_of(prs, 1)
chips = sorted((x for x in s.shapes if x.name.startswith("Code step chip")), key=lambda x: x.top)
assert all(b.top - a.top >= int(0.3 * 914400) for a, b in zip(chips, chips[1:])), "chips of neighbor lines never overlap"
code_box = next(x for x in s.shapes if x.name == "Terminal code")
assert code_box.left + code_box.width <= chips[0].left, "the code never runs under a chip"
noted = {**code, "nota": "Contexto: Pub/Sub es el buzón de eventos asíncronos que veremos en el capítulo 3."}
prs_note, rep_note = render([noted])
assert_clean(rep_note)
assert_inside(slide_of(prs_note, 1), ("Code", "Terminal code"))
assert shapes(slide_of(prs_note, 1), "Code note"), "optional beginner note renders under the code card"
print("T3 OK")
