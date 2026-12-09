import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from harness import assert_clean, assert_inside, box, clicks, expect_error, render, shapes, slide_of  # noqa: E402

FOTO = "assets/photos/collected/wikimedia-tpu-v4.jpg"
origen = {"tipo": "origen", "titular": "Un servicio pequeño nació para repartir el trabajo entre equipos",
          "año": 2012, "nombre": "Ada María Lovelace", "rol": "Ingeniera de software", "organizacion": "Equipo de plataforma",
          "problema": "Un programa único crecía sin control y cada cambio rompía algo lejano.",
          "casos": ["Una tienda separó pagos de envíos", "Un banco aisló sus consultas de saldo", "Una app de viajes dividió reservas y avisos"]}
prs, rep = render([origen, {**origen, "imagen": FOTO, "casos": origen["casos"][:1]}])
assert_clean(rep)
for k, with_photo in ((1, False), (2, True)):
    s = slide_of(prs, k)
    assert_inside(s, ("Origin", "Photo"))
    assert shapes(s, "Origin portrait")[0].text_frame.text == "AL", "the initials come from the name"
    assert shapes(s, "Origin name")[0].text_frame.text == origen["nombre"]
    assert shapes(s, "Origin role")[0].text_frame.text == origen["rol"]
    assert shapes(s, "Origin year")[0].text_frame.text == "2012"
    assert next(x for x in s.shapes if x.name == "Origin problem").text_frame.text == origen["problema"]
    cases = shapes(s, "Origin case ")
    assert len(cases) == (1 if with_photo else 3)
    assert len(clicks(s)) and max(clicks(s).values()) == len(cases), "each case waits for its click"
    assert bool(shapes(s, "Photo|")) == with_photo, "the photo shows only when imagen is given"
    if with_photo:
        assert box(shapes(s, "Photo|")[0])[0] > max(box(c)[2] for c in cases), "the photo does not cover the cases"
        notes = s.notes_slide.notes_text_frame.text
        assert "Foto:" in notes, "the credit goes in the notes"
RETRATO = "assets/photos/collected/wikimedia-tnw-con-eu15-eric-brewer-scientist-2.jpg"
con_retrato = {**origen, "nombre": "Eric Brewer", "retrato": RETRATO, "retrato_foco": {"x": 0.52, "y": 0.38}, "retrato_pie": "Foto: TNW 2015"}
prs2, rep2 = render([con_retrato, {**con_retrato, "imagen": FOTO, "casos": origen["casos"][:1], "retrato_foco": None, "retrato_pie": None}])
assert_clean(rep2)
for k in (1, 2):
    s = slide_of(prs2, k)
    assert_inside(s, ("Origin", "Photo"))
    assert not shapes(s, "Origin portrait") or all(x.name == "Origin portrait caption" for x in shapes(s, "Origin portrait")), "the photo replaces the initials"
    pics = [x for x in shapes(s, "Photo|") if RETRATO in x.name]
    assert len(pics) == 1 and pics[0].auto_shape_type == MSO_SHAPE.OVAL
    assert abs(pics[0].width - pics[0].height) < 10, "the circle crop is square"
    assert abs((1 - pics[0].crop_left - pics[0].crop_right) - 2 / 3) < 0.01, "a 3:2 photo keeps the central two thirds"
    assert "Vera de Kok" in s.notes_slide.notes_text_frame.text, "the credit goes in the notes"
s1 = slide_of(prs2, 1)
assert shapes(s1, "Origin portrait caption")[0].text_frame.text == "Foto: TNW 2015"
assert abs(shapes(s1, "Photo|")[0].crop_left - (0.52 - 1 / 3)) < 0.01, "the crop is centered on retrato_foco"
s2 = slide_of(prs2, 2)
assert len(shapes(s2, "Photo|")) == 2, "retrato and imagen can share a slide"
assert not shapes(s2, "Origin portrait caption")
expect_error([{**origen, "retrato": "assets/photos/no-existe.jpg"}], "retrato")
expect_error([{**con_retrato, "retrato_foco": {"x": 2, "y": 0.4}}], "retrato_foco")
expect_error([{**con_retrato, "retrato_pie": "Una leyenda demasiado larga para caber en una sola línea bajo el círculo"}], "retrato_pie")
prs3, rep3 = render([{**origen, "imagen": FOTO, "imagen_pie": "Charla de Kubernetes, Google Cloud Summit 2017", "casos": origen["casos"][:1]}])
assert_clean(rep3)
s3 = slide_of(prs3, 1)
cap = shapes(s3, "Origin photo caption")[0]
assert cap.text_frame.text.startswith("Charla de Kubernetes")
assert box(cap)[1] >= box(shapes(s3, "Photo|")[0])[3], "the caption sits under the photo"
assert shapes(s3, "Origin portrait")[0].text_frame.text == "AL", "initials stay when there is no retrato"
expect_error([{**origen, "imagen_pie": "Sin foto"}], "imagen_pie")
expect_error([{**origen, "imagen": FOTO, "imagen_pie": "palabra " * 20}], "imagen_pie")
expect_error([{**origen, "casos": []}], "casos")
expect_error([{**origen, "casos": ["a", "b", "c", "d"]}], "casos")
expect_error([{**origen, "año": ""}], "año")
expect_error([{**origen, "imagen": "assets/photos/no-existe.jpg"}], "imagen")
print("T7 OK")
