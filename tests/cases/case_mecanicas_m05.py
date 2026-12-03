import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402

cycle = {
    "tipo": "ciclo_contenedor",
    "titular": "Un contenedor pasa por cinco estados con cobro solo al servir o arrancar",
    "estados": [
        {"nombre": "Arrancando", "detalle": "Carga imagen y abre puerto.", "cobro": "cobra", "senal": ":8080"},
        {"nombre": "Sirviendo", "detalle": "Atiende solicitudes web.", "cobro": "cobra", "senal": "HTTP"},
        {"nombre": "Inactivo", "detalle": "Acelera CPU casi a cero.", "cobro": "opcional", "senal": "100 ms"},
        {"nombre": "Apagando", "detalle": "Cierra conexiones limpias.", "cobro": "cobra", "senal": "10 s"},
        {"nombre": "Detenido", "detalle": "Libera toda la instancia.", "cobro": "sin_cobro", "senal": "0 CPU"},
    ],
    "nota_ciclo": "Con instancias mínimas activas, el estado inactivo mantiene memoria reservada.",
}

cascade = {
    "tipo": "cascada_iam",
    "titular": "Un permiso otorgado arriba en la jerarquía se hereda abajo",
    "niveles": [
        {"nivel": "Organización", "recurso": "rutaexpress.com", "politica": "Define límites globales de seguridad.", "efecto": "hereda", "icono": "shield"},
        {"nivel": "Carpeta", "recurso": "producción", "politica": "Agrupa proyectos de envíos activos.", "efecto": "hereda", "icono": "account_tree"},
        {"nivel": "Proyecto", "recurso": "ruta-api-prod", "politica": "Evita dar invocador a nivel de proyecto.", "efecto": "bloquea", "icono": "lock"},
        {"nivel": "Servicio", "recurso": "despachos-api", "politica": "Otorga invocador solo a la cuenta autorizada.", "efecto": "permite", "icono": "verified"},
    ],
    "nota_iam": "Nunca quitas en un hijo lo que ya permitiste en el padre.",
}

splitter = {
    "tipo": "divisor_trafico",
    "titular": "Las revisiones inmutables permiten probar en cero porciento y migrar gradualmente",
    "escenario": "RutaExpress despliega rev-02 sin afectar pedidos en vivo.",
    "pasos_trafico": [
        {
            "etiqueta": "Prueba sin tráfico",
            "nota": "Etiqueta canary permite probar rev-02 sin usuarios reales.",
            "revisiones": [
                {"nombre": "rev-01", "porcentaje": 100, "estado": "activa"},
                {"nombre": "rev-02", "porcentaje": 0, "tag": "canary", "estado": "nueva"},
            ],
        },
        {
            "etiqueta": "Canario al 10 %",
            "nota": "Solo 10 % llega a rev-02.",
            "revisiones": [
                {"nombre": "rev-01", "porcentaje": 90, "estado": "activa"},
                {"nombre": "rev-02", "porcentaje": 10, "tag": "canary", "estado": "nueva"},
            ],
        },
        {
            "etiqueta": "Cambio completo",
            "nota": "rev-01 queda lista para revertir.",
            "revisiones": [
                {"nombre": "rev-01", "porcentaje": 0, "tag": "previa", "estado": "respaldo"},
                {"nombre": "rev-02", "porcentaje": 100, "estado": "nueva"},
            ],
        },
    ],
    "regla": "Despliega sin tráfico, prueba la etiqueta y sube el porcentaje.",
}

prs, rep = render(
    [cycle, cascade, splitter],
    terms=[{"termino": "CPU", "definicion": "Unidad de procesamiento del contenedor."}],
)
assert_clean(rep)

s1 = slide_of(prs, 1)
ap1 = clicks(s1)
cycle_cards = sorted((x for x in s1.shapes if x.name.startswith("Cycle step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap1[x.shape_id] for x in cycle_cards] == [1, 2, 3, 4, 5], ap1
assert sum(1 for x in s1.shapes if x.name == "Cycle slot") == 5
assert sum(1 for x in s1.shapes if x.name.startswith("Cycle arrow ")) == 4
assert_inside(s1, ("Cycle ", "Terminal code cycle "))

s2 = slide_of(prs, 2)
ap2 = clicks(s2)
casc_cards = sorted((x for x in s2.shapes if x.name.startswith("Cascade step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap2[x.shape_id] for x in casc_cards] == [1, 2, 3, 4], ap2
assert sum(1 for x in s2.shapes if x.name == "Cascade slot") == 4
assert sum(1 for x in s2.shapes if x.name.startswith("Cascade link ")) == 6
assert_inside(s2, ("Cascade ",))

s3 = slide_of(prs, 3)
ap3 = clicks(s3)
tr_cards = sorted((x for x in s3.shapes if x.name.startswith("Traffic step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap3[x.shape_id] for x in tr_cards] == [1, 2, 3], ap3
assert sum(1 for x in s3.shapes if x.name == "Traffic slot") == 3
assert_inside(s3, ("Traffic ",))

expect_error([{**cycle, "estados": cycle["estados"][:2]}], "estados")
expect_error([{**cascade, "niveles": cascade["niveles"][:2]}], "niveles")
expect_error(
    [{**splitter, "pasos_trafico": [{**splitter["pasos_trafico"][0], "revisiones": [{"nombre": "r1", "porcentaje": 70, "estado": "activa"}]}, splitter["pasos_trafico"][1]]}],
    "sumar 100",
)
print("mecanicas m05 OK")
