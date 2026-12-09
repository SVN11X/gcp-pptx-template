import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

reto = {
    "tipo": "reto_pistas",
    "titular": "Reto: publica un Deployment y exponlo con un Service",
    "tarea": "Crea un Deployment llamado web con 2 réplicas y exponlo dentro del clúster en el puerto 80.",
    "criterio": "El lab comprueba que existen 2 Pods listos y un Service con puerto 80.",
    "pistas": [
        "Un Deployment mantiene el número de Pods que pides.",
        "Con kubectl create deployment puedes indicar la imagen.",
        "Para exponerlo usa kubectl expose y el puerto.",
    ],
    "solucion": {
        "lineas": [
            "kubectl create deployment web --image=nginx --replicas=2",
            "kubectl expose deployment web --port=80",
            "kubectl get pods,svc",
        ],
        "explicacion": "El Deployment crea los Pods y el Service les da una dirección estable.",
    },
    "minutos": 10,
    "concepto_clave": "Primero crea el Deployment, después el Service que lo expone.",
}

prs, rep = render([reto])
assert_clean(rep)
ch, so = slide_of(prs, 1), slide_of(prs, 2)

ap = clicks(ch)
faces = sorted((x for x in ch.shapes if x.name.startswith("Hint step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in faces] == [1, 2, 3], ap
assert all(ap.get(x.shape_id, 0) == 0 for x in shapes(ch, "Tile badge hint") + shapes(ch, "Hint slot") + shapes(ch, "Hint task card"))
all_text = " ".join(x.text_frame.text for x in ch.shapes if x.has_text_frame)
assert "kubectl create deployment web --image" not in all_text, "the solution leaks onto the challenge slide"
assert "Por qué funciona" not in all_text
assert any(x.has_text_frame and x.text_frame.text.replace("\u00a0", " ") == "10 min" for x in ch.shapes)
assert_inside(ch, ("Hint ", "Tile "))

clicks(so)
sol_text = " ".join(x.text_frame.text for x in so.shapes if x.has_text_frame)
assert "kubectl expose deployment web --port=80" in sol_text and "Por qué funciona" in sol_text
assert not shapes(so, "Hint step "), "the hints stay on the challenge slide"
assert_inside(so, ("Terminal ",))

long_lines = [
    "gcloud container clusters get-credentials liga \\",
    "    --location=us-central1",
    "kubectl create deployment liga-api \\",
    "    --image=us-central1-docker.pkg.dev/PROJECT_ID/liga/api:1.0 \\",
    "    --replicas=3",
    "kubectl expose deployment liga-api --type=LoadBalancer \\",
    "    --port=80 --target-port=4000",
    "kubectl get service liga-api --watch",
]
prs2, rep2 = render([{**reto, "solucion": {**reto["solucion"], "lineas": long_lines}}])
assert_clean(rep2)
full = slide_of(prs2, 2)
clicks(full)
assert_inside(full, ("Terminal ",))
assert "--target-port=4000" in " ".join(x.text_frame.text for x in full.shapes if x.has_text_frame)

expect_error([{**reto, "pistas": reto["pistas"][:1]}], "pistas")
expect_error([{**reto, "solucion": {**reto["solucion"], "lineas": []}}], "lineas")
expect_error([{**reto, "solucion": {**reto["solucion"], "lineas": ["x"] * 9}}], "lineas")
expect_error([{**reto, "solucion": {**reto["solucion"], "lineas": ["kubectl " + "x" * 200]}}], "no cabe")
print("reto_pistas OK")
