import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

rollout = {
    "tipo": "rollout_en_vivo",
    "titular": "Una actualización gradual cambia Pods de uno en uno y se detiene si falla",
    "version_actual": "v1",
    "version_nueva": "v2",
    "replicas": 3,
    "max_surge": 1,
    "max_unavailable": 0,
    "pasos": [
        {"texto": "Crea un Pod v2 extra.", "pods": ["actual", "actual", "actual", "creando"]},
        {"texto": "El Pod v2 queda listo y recibe tráfico.", "pods": ["actual", "actual", "actual", "nueva"]},
        {"texto": "Retira un Pod v1.", "pods": ["actual", "actual", "terminando", "nueva"]},
        {"texto": "El siguiente Pod v2 falla y todo se detiene.", "pods": ["actual", "actual", "nueva", "falla"]},
    ],
    "concepto_clave": "Solo los Pods listos reciben tráfico, así un Pod roto no tumba la app.",
}

prs, rep = render([rollout])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
rows = sorted((x for x in s.shapes if x.name.startswith("Rollout step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in rows] == [1, 2, 3, 4], ap
assert ap.get(next(x for x in s.shapes if x.name == "Rollout start").shape_id, 0) == 0, "the starting row waits for a click"
names = [x.text_frame.text for x in shapes(s, "Tile name")]
assert names.count("v1: lista") == 3 + 3 + 3 + 2 + 2 and "v2: readiness ✗" in names and "v1: terminando" in names, names
assert not any("\u00b7" in n for n in names), "the validator forbids the middle dot on slides"
fail_row = [x for x in shapes(s, "Tile badge stop")]
assert len(fail_row) == 1 and ap[fail_row[0].shape_id] == 4
assert len(shapes(s, "Terminal code param")) == 2
assert_inside(s, ("Rollout ", "Tile "))

ok = [{"texto": "Paso uno.", "pods": ["actual"] * 3 + ["creando"]}, {"texto": "Paso dos.", "pods": ["actual"] * 3 + ["nueva"]}]
expect_error([{**rollout, "pasos": [{"texto": "Demasiados Pods.", "pods": ["actual"] * 5}, ok[1]]}], "permite")
expect_error([{**rollout, "pasos": [{"texto": "Quita dos.", "pods": ["actual", "creando", "terminando"]}, ok[1]]}], "max_unavailable")
expect_error([{**rollout, "pasos": [{"texto": "Falla antes.", "pods": ["actual", "actual", "actual", "falla"]}, ok[1]]}], "último paso")
expect_error([{**rollout, "max_surge": 0, "max_unavailable": 0}], "a la vez")
expect_error([{**rollout, "pasos": ok[:1]}], "pasos")
print("rollout_en_vivo OK")
