import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, expect_error, gl, render, shapes, slide_of  # noqa: E402
from PIL import Image  # noqa: E402
from pptx import Presentation  # noqa: E402

WIDE = "assets/photos/collected/wikimedia-tpu-v4.jpg"
concepto = {"tipo": "concepto_visual", "titular": "Una captura entera se ve sin recortes junto a sus pasos",
            "visual": {"imagen": WIDE, "ajuste": "contener"},
            "pasos": [{"titulo": "Abre la consola", "detalle": "Entra al panel del proyecto."}, {"titulo": "Elige el servicio", "detalle": "Busca el nombre en el menú."}]}
prs, rep = render([concepto, {**concepto, "visual": {"imagen": WIDE}}])
assert_clean(rep)
for k, mode in ((1, "contener"), (2, "cubrir")):
    s = slide_of(prs, k)
    pic = shapes(s, "Photo|")[0]
    assert "Foto:" in s.notes_slide.notes_text_frame.text, "the credit stays in the notes"
    if mode == "cubrir":
        assert pic.crop_left > 0 and not shapes(s, "Photo card"), "the default still crops to fill the box"
    else:
        card = shapes(s, "Photo card")[0]
        assert (pic.crop_left, pic.crop_right, pic.crop_top, pic.crop_bottom) == (0, 0, 0, 0), "no crop values"
        px0, py0, px1, py1 = box(pic)
        cx0, cy0, cx1, cy1 = box(card)
        assert px0 >= cx0 and py0 >= cy0 and px1 <= cx1 and py1 <= cy1, "the whole image sits inside the card"
        assert abs((px0 + px1) / 2 - (cx0 + cx1) / 2) < 0.01 and abs((py0 + py1) / 2 - (cy0 + cy1) / 2) < 0.01, "centered"
        assert abs((px1 - px0) / (py1 - py0) - 1920 / 1080) < 0.01, "the image keeps its ratio"
        assert card.line.width.pt > 0 and card.fill.fore_color.rgb == gl.d.C["bg_architecture"]
        assert_inside(s, ("Photo",))

# a wide 16:9 and a tall image both stay inside the box without crop
with tempfile.TemporaryDirectory() as tmp:
    deck = gl.Deck({"titulo_presentacion": "x"}, gl.load_catalog())
    out = Presentation()
    for name, size in (("wide", (1600, 900)), ("tall", (600, 1200))):
        path = Path(tmp) / f"{name}.png"
        Image.new("RGB", size, (66, 133, 244)).save(path)
        slide = out.slides.add_slide(out.slide_layouts[6])
        card, pic = deck.photo(slide, str(path), 1.0, 1.0, 5.0, 3.5, "contener")
        assert (pic.crop_left, pic.crop_right, pic.crop_top, pic.crop_bottom) == (0, 0, 0, 0)
        px0, py0, px1, py1 = box(pic)
        cx0, cy0, cx1, cy1 = box(card)
        assert px0 >= cx0 and py0 >= cy0 and px1 <= cx1 and py1 <= cy1, f"{name} stays inside the box"
        assert abs((px1 - px0) / (py1 - py0) - size[0] / size[1]) < 0.01, f"{name} keeps its ratio"
expect_error([{**concepto, "visual": {"imagen": WIDE, "ajuste": "estirar"}}], "ajuste")
print("T10 OK")
