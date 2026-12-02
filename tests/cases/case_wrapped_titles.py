import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render  # noqa: E402

kpi = {"tipo": "kpi_heroe", "titular": "Cada tipo de dato tiene su servicio gestionado", "pregunta": "¿Dónde guardas cada dato?",
       "kpis": [{"valor": "5 TB", "etiqueta": "Tamaño máximo de un objeto en Cloud Storage", "evidencia": "Se lee por HTTP."},
                {"valor": "10 ms", "etiqueta": "Latencia de Bigtable", "evidencia": "Búsquedas por clave."},
                {"valor": "99,999 %", "etiqueta": "Disponibilidad de Spanner multirregión", "evidencia": "Consistencia fuerte."}]}
before = {"tipo": "antes_despues", "titular": "Si una parte falla, el resto sigue funcionando",
          "criterios": [{"criterio": "Servicio de recomendaciones caído", "actual": "Cada página muestra un mensaje de error", "propuesta": "Se oculta la sección", "delta": "Intacta"},
                        {"criterio": "Datos", "actual": "Bloquea", "propuesta": "Asíncrono", "delta": "Rápida"},
                        {"criterio": "Reintentos", "actual": "Sin fin", "propuesta": "Acotados", "delta": "Acotada"}]}
road = {"tipo": "hoja_de_ruta", "titular": "La federación cambia un token externo por acceso",
        "fases": [{"fase": "Tu proveedor emite un token", "horizonte": "Paso 1", "entregable": "Otra nube lo firma."},
                  {"fase": "Google lo valida", "horizonte": "Paso 2", "entregable": "Confía en ese proveedor."},
                  {"fase": "Recibes un token corto", "horizonte": "Paso 3", "entregable": "Un token de acceso."},
                  {"fase": "Actúas como una cuenta de servicio", "horizonte": "Paso 4", "entregable": "Llamas a las APIs sin llaves."}]}
for spec in (kpi, before, road):
    prs, rep = render([spec])
    assert_clean(rep)
print("wrapped titles OK")
