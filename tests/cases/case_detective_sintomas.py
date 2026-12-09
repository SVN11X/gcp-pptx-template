import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, shapes, slide_of  # noqa: E402

detective = {
    "tipo": "detective_sintomas",
    "titular": "Ante un Pod que no arranca, cada comando acerca a la causa",
    "sintoma": {"titulo": "La app no responde y el Pod reinicia sin parar.", "evidencia": "STATUS: CrashLoopBackOff"},
    "pistas": [
        {"comando": "kubectl get pods", "salida": ["NAME      READY  STATUS", "web-1     0/1    CrashLoopBackOff"], "lectura": "El Pod existe pero reinicia sin parar."},
        {"comando": "kubectl describe pod web-1", "salida": ["Last State: Terminated", "Reason: OOMKilled"], "lectura": "El contenedor murió por falta de memoria."},
        {"comando": "kubectl logs web-1 --previous", "salida": ["Killed"], "lectura": "No hay error de código: el sistema lo mató."},
    ],
    "causa": "El límite de memoria es menor que lo que usa la app.",
    "solucion": "kubectl set resources deploy/web --limits=memory=512Mi",
    "concepto_clave": "Un síntoma no es la causa: lee estado, eventos y registros.",
}

prs, rep = render([detective])
assert_clean(rep)
s = slide_of(prs, 1)
ap = clicks(s)
steps = sorted((x for x in s.shapes if x.name.startswith("Terminal code step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap[x.shape_id] for x in steps] == [1, 2, 3], ap
verdict = next(x for x in s.shapes if x.name == "Detective verdict")
assert ap[verdict.shape_id] == 4, "the verdict waits for the last click"
assert all(ap.get(x.shape_id, 0) == 0 for x in shapes(s, "Detective symptom")), "the symptom shows on entry"
assert all(ap[x.shape_id] == 4 for x in shapes(s, "Detective cause") + shapes(s, "Terminal code fix"))
fix = shapes(s, "Terminal code fix")
assert fix and fix[0].text_frame.text.startswith("kubectl set resources")
assert_inside(s, ("Detective ", "Terminal code "))

wide = {
    **detective,
    "titular": "Una terminal de 55 caracteres por línea cabe sin partirse",
    "pistas": [
        {"comando": "docker ps -a", "salida": ["CONTAINER ID   IMAGE          STATUS", "3f9c2e1a7b4d   liga-api:0.2   Exited (1)"], "lectura": "El contenedor terminó con error."},
        {"comando": "docker logs 3f9c2e1a7b4d", "salida": ["Error: Cannot find module '/app/server.js'"], "lectura": "No encuentra el archivo de inicio."},
        {"comando": "docker inspect --format='{{.Config.Cmd}}' liga-api:0.2", "salida": ["[node server.js]"], "lectura": "La imagen arranca otro archivo."},
    ],
}
prs2, rep2 = render([wide])
assert_clean(rep2)
sw = slide_of(prs2, 1)
clicks(sw)
assert_inside(sw, ("Detective ", "Terminal code ", "Tile "))

expect_error([{**detective, "pistas": detective["pistas"][:1]}], "pistas")
expect_error([{**detective, "pistas": [{**detective["pistas"][0], "salida": ["a", "b", "c", "d"]}, detective["pistas"][1]]}], "salida")
expect_error([{**detective, "pistas": [{**detective["pistas"][0], "comando": "kubectl get pods " + "x" * 80}, detective["pistas"][1]]}], "no cabe")
expect_error([{**detective, "causa": ""}], "causa")
print("detective_sintomas OK")
