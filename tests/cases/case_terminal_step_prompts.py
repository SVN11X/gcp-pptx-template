"""In a terminal_paso step, every new command gets the $ prompt and a line after a trailing backslash gets none."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, slide_of  # noqa: E402

term = {"tipo": "terminal_paso", "titular": "Dos comandos en un paso guardan el token y llaman a la función", "titulo": "Cloud Shell",
        "pasos": [{"comando": ["TOKEN=$(gcloud auth print-identity-token)", "curl -H \"Authorization: bearer $TOKEN\" \\", "    \"$URL?temp=70\""],
                   "titulo": "Probar", "detalle": "Guarda el token y llama a la función."},
                  {"comando": "gcloud functions describe vender", "titulo": "Ver", "detalle": "Muestra la función."}]}
prs, rep = render([term])
assert_clean(rep)
step = next(x for x in slide_of(prs, 1).shapes if x.name == "Terminal code step 1")
paras = [p.text for p in step.text_frame.paragraphs]
assert paras[0].startswith("$ TOKEN="), paras
assert paras[1].startswith("$ curl"), f"the second command of the step shows no prompt: {paras[1]!r}"
assert not paras[2].lstrip().startswith("$"), f"the continuation line shows a prompt: {paras[2]!r}"
print("terminal step prompts OK")
