import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, box, expect_error, render, shapes, slide_of  # noqa: E402

maqueta = {"tipo": "maqueta", "titular": "Un monolito vive en una sola ventana con un script y una base",
           "ventana": "Aplicación de tienda", "menu": ["Inicio", "Variables y secretos", "Inventario con un nombre larguísimo que no cabe"],
           "paneles": [{"titulo": "Script único", "icono": "code", "detalle": "Pagos, envíos y avisos viven en el mismo archivo."},
                       {"titulo": "Base de datos compartida con un título que es demasiado largo para su panel", "icono": "database",
                        "detalle": "Todas las funciones leen y escriben las mismas tablas, así que un cambio toca a todas las demás y nadie se atreve a mover nada."}]}
prs, rep = render([maqueta])
assert_clean(rep)
s = slide_of(prs, 1)
assert_inside(s, ("Mockup",))
assert shapes(s, "Mockup title bar") and shapes(s, "Mockup sidebar"), "title bar and sidebar"
panels = shapes(s, "Mockup panel ")
assert len(panels) == 2
assert not [x for x in s.shapes if x.shape_type == 13], "no image file: only shapes and icons"
assert shapes(s, "Symbol|code") and shapes(s, "Symbol|database"), "each panel has its registered icon"
for i, p in enumerate(panels, 1):
    px0, py0, px1, py1 = box(p)
    for x in s.shapes:
        if x.name.startswith((f"Mockup label {i}", f"Mockup detail {i}")):
            x0, y0, x1, y1 = box(x)
            assert x0 >= px0 and x1 <= px1 and y1 <= py1, f"{x.name} sale de su panel"
assert shapes(s, "Mockup label 2")[0].text_frame.text.endswith("…"), "a long label is cut with an ellipsis"
assert shapes(s, "Mockup menu 2")[0].text_frame.text == "Variables y secretos", "sidebar fits Variables y secretos without ellipsis"
assert shapes(s, "Mockup menu 3")[0].text_frame.text.endswith("…")
assert box(shapes(s, "Mockup menu 3")[0])[2] <= box(shapes(s, "Mockup sidebar")[0])[2], "menu text stays in the sidebar"
expect_error([{**maqueta, "paneles": maqueta["paneles"][:1]}], "paneles")
expect_error([{**maqueta, "menu": ["Solo uno"]}], "menu")
expect_error([{**maqueta, "paneles": [{"titulo": "A", "icono": "no_existe_xyz"}, {"titulo": "B", "icono": "code"}]}], "Material Symbol")
print("T8 OK")
