import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402
from lxml import etree  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402
import ux_lint  # noqa: E402

spec = {"tipo": "concepto_visual", "titular": "Una función despierta solo cuando llega un evento",
        "visual": {"icono": "bolt"},
        "pasos": [{"titulo": "Llega", "detalle": "Un evento entra."}, {"titulo": "Corre", "detalle": "El código responde."}]}


def lint_with(cover_first, alpha=None):
    prs, rep = render([spec])
    assert_clean(rep)
    s = slide_of(prs, 1)
    x, y = Inches(0.6), Inches(5.0)

    def add_cover():
        # 12 pt lines are about 0.2 in tall, so this sits under lines 4 and 5 of the text box
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y + Inches(0.6), Inches(2.5), Inches(0.35))
        r.name = "Cover test"
        r.fill.solid()
        r.fill.fore_color.rgb = RGBColor(0x20, 0x40, 0x80)
        r.line.fill.background()
        if alpha is not None:
            clr = r._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr")
            a = etree.SubElement(clr, "{http://schemas.openxmlformats.org/drawingml/2006/main}alpha")
            a.set("val", str(alpha))

    if cover_first:
        add_cover()
    box = s.shapes.add_textbox(x, y, Inches(2.5), Inches(0.5))
    box.name = "Caption test"
    tf = box.text_frame
    tf.word_wrap = True
    tf.text = "\n".join(f"Linea numero {k}" for k in range(1, 6))
    for p in tf.paragraphs:
        p.runs[0].font.size = Pt(12)
    if not cover_first:
        add_cover()
    return ux_lint.lint_presentation(prs)


rep = lint_with(False)
assert any(e.startswith("[R18]") for e in rep.errors), rep.errors
rep = lint_with(True)
assert not any(e.startswith("[R18]") for e in rep.errors), rep.errors
rep = lint_with(False, alpha=60000)
assert not any(e.startswith("[R18]") for e in rep.errors), rep.errors
print("covered text OK")
