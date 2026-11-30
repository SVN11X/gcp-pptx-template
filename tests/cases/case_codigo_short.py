import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, render, shapes, slide_of  # noqa: E402

code = {"tipo": "codigo_paso", "titular": "Un workflow es una lista de pasos con nombre", "archivo": "workflow.yaml",
        "lineas": ["main:", "  steps:", "    - leer:", "        call: http.get", "        result: pedido"],
        "focos": [{"desde": 1, "hasta": 2, "titulo": "Punto de entrada", "detalle": "main es el flujo que corre."},
                  {"desde": 3, "hasta": 4, "titulo": "Un paso", "detalle": "call hace la petición."},
                  {"desde": 5, "hasta": 5, "titulo": "Resultado", "detalle": "result guarda la respuesta."}]}
prs, rep = render([code])
assert_clean(rep)
s = slide_of(prs, 1)
card = shapes(s, "Code card")[0]
cx0, cy0, cx1, cy1 = box(card)
assert cy1 - cy0 < 3.2, cy1 - cy0
hls = [x for x in s.shapes if x.name.startswith("Code highlight ") and "bar" not in x.name]
assert len(hls) == 3
for h in hls:
    x0, y0, x1, y1 = box(h)
    assert x0 >= cx0 and x1 <= cx1 and y0 >= cy0 and y1 <= cy1, (h.name, box(h), box(card))
size = shapes(s, "Terminal code")[0]
sizes = {r.font.size.pt for p in size.text_frame.paragraphs for r in p.runs}
assert min(sizes) >= 14, sizes
print("T3g OK")
