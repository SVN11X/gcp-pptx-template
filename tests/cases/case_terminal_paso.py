import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402
import pptx_motion as pm  # noqa: E402
import ux_lint  # noqa: E402

term = {"tipo": "terminal_paso", "titular": "Tres comandos despliegan y prueban una función HTTP", "titulo": "Cloud Shell",
        "nota_salida": "Salida resumida de la documentación oficial",
        "pasos": [{"comando": ["gcloud functions deploy vender \\", "  --gen2 --runtime=python312 \\", "  --region=us-central1 --trigger-http"],
                   "salida": ["state: ACTIVE"], "titulo": "Desplegar", "detalle": "Sube el código y crea la función."},
                  {"comando": "gcloud functions describe vender --region=us-central1", "salida": ["url: https://vender-...run.app"],
                   "titulo": "Ver la URL", "detalle": "La URL sale en la descripción."},
                  {"comando": "curl -H \"Authorization: bearer $(gcloud auth print-identity-token)\" $URL", "titulo": "Probar",
                   "detalle": "Llama con un token de identidad."}]}
prs, rep = render([term])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
by = {x.name: x for x in s.shapes}
assert [ap[by[f"Terminal code step {k}"].shape_id] for k in (1, 2, 3)] == [1, 2, 3]
assert ap[by["Terminal code output 1"].shape_id] == 1 and ap[by["Terminal note 2"].shape_id] == 2
assert "Terminal code output 3" not in by
assert ap[by["Terminal output note"].shape_id] == 0
assert_inside(s, ("Terminal",))
pm.set_slide_animations(s, [{"shapes": [by["Terminal code step 1"], by["Terminal code step 2"]], "effect": "fade", "trigger": "click"}])
r = ux_lint.Report()
ux_lint.check_learning_steps(ux_lint.SlideInfo(4, s), r)
assert any("Terminal code step" in str(e) for e in r.errors), r.errors
expect_error([{**term, "pasos": term["pasos"][:1]}], "pasos")
expect_error([{**term, "pasos": [{**term["pasos"][0], "comando": []}, term["pasos"][1]]}], "comando")
print("terminal_paso OK")
