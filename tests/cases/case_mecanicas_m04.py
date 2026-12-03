import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, clicks, expect_error, render, slide_of  # noqa: E402

layers = {
    "tipo": "capas_imagen",
    "titular": "Poner lo que cambia al final aprovecha la caché de Docker",
    "capas_imagen": [
        {"instruccion": "FROM python:3.12-slim", "detalle": "Base ligera de Python.", "tamano": "45 MB", "estado": "cache"},
        {"instruccion": "COPY requirements.txt .", "detalle": "Lista de dependencias.", "tamano": "2 KB", "estado": "cache"},
        {"instruccion": "RUN pip install -r requirements.txt", "detalle": "Instala bibliotecas una vez.", "tamano": "38 MB", "estado": "cache"},
        {"instruccion": "COPY app.py .", "detalle": "Solo cambia tu código.", "tamano": "12 KB", "estado": "nueva"},
        {"instruccion": "RUN rm -rf /tmp/build", "detalle": "Restos de compilación fuera.", "tamano": "0 MB", "estado": "descartada"},
    ],
    "resumen": "Cambiar app.py solo reconstruye la capa final en segundos.",
}

pipeline = {
    "tipo": "pipeline_cicd",
    "titular": "Cloud Build convierte el código fuente en una imagen firmada",
    "etapas": [
        {"titulo": "Subir código", "servicio": "Git", "salida": "Commit en main", "icono": "code"},
        {"titulo": "Compilar y probar", "servicio": "Cloud Build", "entrada": "Dockerfile", "salida": "Imagen y pruebas", "icono": "build"},
        {"titulo": "Detener fallo", "servicio": "Vulnerability Scan", "salida": "Bloquea fallo crítico", "icono": "verified_user", "estado": "bloqueo"},
        {"titulo": "Guardar imagen", "servicio": "Artifact Registry", "salida": "Etiqueta lista", "icono": "inventory_2"},
    ],
    "nota_pipeline": "Si una prueba o un escaneo falla, el pipeline frena antes de llegar al registro.",
}

duel = {
    "tipo": "duelo_plataformas",
    "titular": "Cuando no quieres gestionar clústeres, gana Cloud Run",
    "escenario": "Necesitas desplegar una API HTTP en contenedor que escale a cero sin administrar nodos.",
    "candidatos": [
        {"nombre": "Google Kubernetes Engine", "icono": "hub", "gana": False, "motivo": "Exige configurar clúster y administrar nodos."},
        {"nombre": "Cloud Run", "icono": "cloud", "gana": True, "motivo": "Ejecuta el contenedor de forma serverless y escala a cero."},
        {"nombre": "Container-Optimized OS", "icono": "deployed_code", "gana": False, "motivo": "Corre sobre una VM que debes operar tú."},
    ],
    "regla": "Sin requisitos de Kubernetes ni control de nodos, elige Cloud Run.",
}

prs, rep = render([layers, pipeline, duel])
assert_clean(rep)

s1 = slide_of(prs, 1)
ap1 = clicks(s1)
layer_cards = sorted((x for x in s1.shapes if x.name.startswith("Layer step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap1[x.shape_id] for x in layer_cards] == [1, 2, 3, 4, 5], ap1
assert sum(1 for x in s1.shapes if x.name == "Layer slot") == 5

s2 = slide_of(prs, 2)
ap2 = clicks(s2)
pipe_cards = sorted((x for x in s2.shapes if x.name.startswith("Pipeline step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap2[x.shape_id] for x in pipe_cards] == [1, 2, 3, 4], ap2
assert sum(1 for x in s2.shapes if x.name.startswith("Pipeline arrow ")) == 3

s3 = slide_of(prs, 3)
ap3 = clicks(s3)
by3 = {x.name: x for x in s3.shapes}
assert ap3[by3["Duel step 1"].shape_id] == 1
assert ap3[by3["Duel step 2"].shape_id] == 2

expect_error([{**layers, "capas_imagen": layers["capas_imagen"][:2]}], "capas_imagen")
expect_error([{**pipeline, "etapas": pipeline["etapas"][:2]}], "etapas")
expect_error([{**duel, "candidatos": [{**c, "gana": False} for c in duel["candidatos"]]}], "gana")
print("mecanicas m04 OK")
