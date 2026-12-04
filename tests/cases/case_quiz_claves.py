import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, expect_error, render, slide_of  # noqa: E402

q = {"tipo": "quiz", "titular": "¿Qué servicio reacciona a cada archivo nuevo?",
     "pregunta": "A team must process every new file in a bucket with the least operational effort. What should they do?",
     "alternativas": [{"letra": "A", "texto": "Use a Cloud Storage trigger.", "correcta": True},
                      {"letra": "B", "texto": "Poll the bucket from a VM."}],
     "explicacion": "El disparador despierta la función con cada archivo.",
     "claves": ["every new file", "least operational effort"],
     "resumen": "Hay que procesar cada archivo nuevo de un bucket con poco trabajo de operación."}
prs, rep = render([q])
assert_clean(rep)
assert len(prs.slides) == 6, "todo quiz se divide en pregunta y respuesta"
s = slide_of(prs, 1)
s_ans = slide_of(prs, 2)
assert not [x for x in s.shapes if x.name.startswith("Quiz mark")], "sin marcas de respuesta en la pregunta"
ans_chips = {x.name.rsplit(" ", 1)[1]: x.text_frame.text for x in s_ans.shapes if x.name.startswith("!!Quiz option chip")}
assert ans_chips == {"A": "A", "B": "B"}, f"letras visibles en la respuesta: {ans_chips}"
by = {x.name: x for x in s.shapes}
stem = next(x for x in s.shapes if x.name.startswith("!!Quiz source stem"))
assert stem.text_frame.text == q["pregunta"], "the exam text stays verbatim"
marked = [r for p in stem.text_frame.paragraphs for r in p.runs if r.font.underline]
assert [r.text for r in marked] == q["claves"], [r.text for r in marked]
assert by["Quiz summary"].text_frame.text == "En corto: " + q["resumen"]
assert by["Quiz summary"].top < stem.top
expect_error([{**q, "claves": ["not in the stem"]}], "claves")
expect_error([{**q, "resumen": " ".join(["palabra"] * 30)}], "resumen")
print("quiz claves OK")
