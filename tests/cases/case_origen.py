import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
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
expect_error([{**origen, "casos": []}], "casos")
expect_error([{**origen, "casos": ["a", "b", "c", "d"]}], "casos")
expect_error([{**origen, "año": ""}], "año")
expect_error([{**origen, "imagen": "assets/photos/no-existe.jpg"}], "imagen")
print("T7 OK")
