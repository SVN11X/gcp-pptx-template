import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, assert_inside, clicks, expect_error, render, slide_of  # noqa: E402

prompt_lab = {
    "tipo": "laboratorio_prompt",
    "titular": "Ajustar temperatura y esquema cambia la salida de Gemini",
    "prompt_entrada": {
        "texto": "Resume la pizarra en tres puntos clave.",
        "adjuntos": ["pizarra.jpg"],
    },
    "parametros": [
        {"clave": "model", "valor": "gemini-2.5-flash"},
        {"clave": "max_output_tokens", "valor": "400"},
    ],
    "escenarios": [
        {
            "etiqueta": "Temperatura baja",
            "config": "temperature=0.1",
            "salida": "Lista directa y fiel a la pizarra.",
            "efecto": "preciso",
        },
        {
            "etiqueta": "Temperatura alta",
            "config": "temperature=0.95",
            "salida": "Analogías nuevas con tono creativo.",
            "efecto": "creativo",
        },
        {
            "etiqueta": "Salida JSON",
            "config": "response_mime_type=\"application/json\"",
            "salida": "Objeto JSON válido con título y resumen.",
            "efecto": "estructurado",
        },
    ],
    "regla": "Usa temperatura baja y esquema JSON para salidas automáticas.",
}

model_sel = {
    "tipo": "selector_modelo",
    "titular": "Elige la variante Gemini según latencia, costo y complejidad",
    "escenario": "MenteClara lee miles de pizarras en menos de dos segundos.",
    "modelos": [
        {
            "nombre": "Gemini 2.5 Pro",
            "familia": "Pro",
            "contexto": "1M",
            "fortaleza": "Razonamiento y código complejo.",
            "costo": "alto",
            "recomendado": False,
            "icono": "psychology",
            "razon": "Sobra potencia aquí.",
        },
        {
            "nombre": "Gemini 2.5 Flash",
            "familia": "Flash",
            "contexto": "1M",
            "fortaleza": "Velocidad multimodal equilibrada.",
            "costo": "medio",
            "recomendado": True,
            "icono": "speed",
            "razon": "Preciso y veloz.",
        },
        {
            "nombre": "Gemini 2.5 Flash-Lite",
            "familia": "Lite",
            "contexto": "1M",
            "fortaleza": "Clasificación masiva económica.",
            "costo": "bajo",
            "recomendado": False,
            "icono": "savings",
            "razon": "Menos detalle visual.",
        },
    ],
    "regla": "Usa Flash primero y escala a Pro solo si hace falta.",
}

agent_anat = {
    "tipo": "anatomia_agente",
    "titular": "Un agente en Agent Platform separa modelo, herramientas y gobernanza",
    "piezas": [
        {
            "rol": "Acceso",
            "componente": "Usuario y App",
            "detalle": "Envía texto y archivo.",
            "capa": "entrada",
            "icono": "person",
        },
        {
            "rol": "Cerebro",
            "componente": "Modelo Gemini",
            "detalle": "Decide respuesta o acción.",
            "capa": "razonamiento",
            "icono": "auto_awesome",
        },
        {
            "rol": "Acciones",
            "componente": "Tools y ADK",
            "detalle": "Consulta datos o APIs.",
            "capa": "herramienta",
            "icono": "extension",
        },
        {
            "rol": "Ejecución",
            "componente": "Agent Runtime",
            "detalle": "Escala con métricas.",
            "capa": "operacion",
            "icono": "monitoring",
        },
    ],
    "capa_transversal": {
        "etiqueta": "Gobernanza transversal",
        "componentes": "Agent Identity + Registry + Gateway",
        "detalle": "Controla identidad, catálogo y tráfico en cada paso.",
        "icono": "verified_user",
        "color": "red",
    },
}

tok_slide = {
    "tipo": "concepto_visual",
    "titular": "Cada oración entra partida en tokens a la ventana de contexto",
    "visual": {
        "tokens": {
            "oracion": "MenteClara resume clases",
            "chips": ["Mente", "Clara", "resume", "clases"],
            "capacidad": "Uso: 4 de 1,048,576 tokens",
        }
    },
    "pasos": [
        {"titulo": "Divide piezas", "detalle": "Separa texto en unidades.", "icono": "tune"},
        {"titulo": "Cuida el límite", "detalle": "Entrada y salida comparten ventana.", "icono": "layers"},
    ],
}

vec_slide = {
    "tipo": "concepto_visual",
    "titular": "Los embeddings acercan frases con significado similar",
    "visual": {
        "mapa_vectorial": {
            "cercanos": ["¿cuánto vale?", "precio del curso"],
            "lejano": "clima de hoy",
        }
    },
    "pasos": [
        {"titulo": "Cercanía semántica", "detalle": "Une intención similar.", "icono": "hub"},
        {"titulo": "Búsqueda rápida", "detalle": "Recupera apuntes útiles.", "icono": "search"},
    ],
}

prs, rep = render(
    [prompt_lab, model_sel, agent_anat, tok_slide, vec_slide],
    terms=[
        {"termino": "ADK", "definicion": "Kit de código abierto para crear agentes de IA."},
    ],
)
assert_clean(rep)

s1 = slide_of(prs, 1)
ap1 = clicks(s1)
p_cards = sorted((x for x in s1.shapes if x.name.startswith("Prompt step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap1[x.shape_id] for x in p_cards] == [1, 2, 3], ap1
assert sum(1 for x in s1.shapes if x.name == "Prompt slot") == 3
assert not any("Prompt bar" in x.name or "Prompt input bar" in x.name for x in s1.shapes)
assert_inside(s1, ("Prompt ", "Terminal code prompt "))

s2 = slide_of(prs, 2)
ap2 = clicks(s2)
m_cards = sorted((x for x in s2.shapes if x.name.startswith("Model step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap2[x.shape_id] for x in m_cards] == [1, 2, 3], ap2
assert sum(1 for x in s2.shapes if x.name == "Model slot") == 3
assert_inside(s2, ("Model ",))

s3 = slide_of(prs, 3)
ap3 = clicks(s3)
a_cards = sorted((x for x in s3.shapes if x.name.startswith("Agent step ")), key=lambda x: int(x.name.split()[-1]))
assert [ap3[x.shape_id] for x in a_cards] == [1, 2, 3, 4], ap3
assert sum(1 for x in s3.shapes if x.name == "Agent slot") == 4
assert sum(1 for x in s3.shapes if x.name.startswith("Agent arrow ")) == 3
assert sum(1 for x in s3.shapes if x.name.startswith("Agent cross arrow ")) == 4
assert any(x.name == "Agent progress rail" for x in s3.shapes)
assert not any(x.name.startswith("Agent bar ") for x in s3.shapes)
assert_inside(s3, ("Agent ",))

expect_error([{**prompt_lab, "escenarios": prompt_lab["escenarios"][:1]}], "escenarios")
expect_error([{**model_sel, "modelos": [{**m, "recomendado": False} for m in model_sel["modelos"]]}], "recomendado")
expect_error([{**agent_anat, "piezas": agent_anat["piezas"][:3]}], "piezas")
expect_error([{**agent_anat, "piezas": [{**agent_anat["piezas"][0], "rol": "Entrada"}, *agent_anat["piezas"][1:]]}], "repite la etiqueta")
print("mecanicas m06 OK")
