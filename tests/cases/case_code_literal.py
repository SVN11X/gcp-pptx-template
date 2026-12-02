import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402
import validate_repo  # noqa: E402

code = {"tipo": "codigo_paso", "titular": "El laboratorio registra la función con su nombre", "archivo": "index.js",
        "lineas": ["const functions = require('@google-cloud/functions-framework');", "functions.http('convertTemp', (req, res) => {",
                   "  var dirn = req.query.convert;", "});"],
        "focos": [{"desde": 1, "hasta": 1, "titulo": "Importar", "detalle": "Trae el Functions Framework."},
                  {"desde": 2, "hasta": 4, "titulo": "Registrar", "detalle": "Asocia el nombre con el código."}]}
term = {"tipo": "terminal_paso", "titular": "Dos comandos preparan el laboratorio",
        "pasos": [{"comando": "mkdir ~/temp-data-checker && cd $_", "titulo": "Carpeta", "detalle": "Crea la carpeta y entra."},
                  {"comando": "BUCKET=\"gs://gcf-temperature-data-$PROJECT_ID\"", "titulo": "Variable", "detalle": "Guarda el nombre del bucket."}]}
prs, rep = render([code, term])
assert_clean(rep)
errors = []
validate_repo.check_forbidden_slide_chars(prs, Path("prueba.pptx"), errors)
assert not errors, errors
prose = {"tipo": "tarjetas", "titular": "La prosa sigue sin punto y coma", "tarjetas": [{"titulo": "Uno", "detalle": "Primero; luego."}, {"titulo": "Dos", "detalle": "Bien."}]}
prs, rep = render([prose])
errors = []
validate_repo.check_forbidden_slide_chars(prs, Path("prueba.pptx"), errors)
assert any("';'" in e for e in errors), errors
print("code literal OK")
