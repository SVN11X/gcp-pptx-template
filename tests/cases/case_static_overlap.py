import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402
from pptx.util import Pt  # noqa: E402
import ux_lint  # noqa: E402

spec = {"tipo": "concepto_visual", "titular": "Una función despierta solo cuando llega un evento",
        "visual": {"icono": "bolt"},
        "pasos": [{"titulo": "Llega", "detalle": "Un evento entra."}, {"titulo": "Corre", "detalle": "El código responde."}]}
prs, rep = render([spec])
assert_clean(rep)
s = slide_of(prs, 1)
step = next(x for x in s.shapes if x.has_text_frame and x.text_frame.text == "Llega")
box = s.shapes.add_textbox(step.left, step.top, step.width, step.height)
box.text_frame.text = "Texto encima"
box.text_frame.paragraphs[0].runs[0].font.size = Pt(15)
rep = ux_lint.lint_presentation(prs)
assert any(e.startswith("[R16]") for e in rep.errors), rep.errors
print("static overlap OK")
