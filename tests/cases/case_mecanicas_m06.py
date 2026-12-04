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

# Phase 1 engine checks: PNG flattening, Unicode sanitization, new non-sequential visuals, ahorro effect, flow nota
import io  # noqa: E402
from PIL import Image  # noqa: E402
import gcp_design as d  # noqa: E402

assert d.sanitize_text("up\u2011to\u2011date\u200b test") == "up-to-date test"

extra_slides = [
    {
        **prompt_lab,
        "escenarios": [
            {**prompt_lab["escenarios"][0], "efecto": "ahorro"},
            prompt_lab["escenarios"][1],
        ],
    },
    {
        "tipo": "concepto_visual",
        "titular": "Cuatro bloques en cuadrante sin flechas secuenciales",
        "visual": {
            "cuadrante": [
                {"titulo": "Construir", "detalle": "Diseño y código", "icono": "code", "color": "blue"},
                {"titulo": "Acelerar", "detalle": "Agent Garden", "icono": "menu_book", "color": "green"},
                {"titulo": "Escalar", "detalle": "Agent Runtime", "icono": "deployed_code", "color": "yellow"},
                {"titulo": "Proteger", "detalle": "Model Armor", "icono": "shield", "color": "red"},
            ]
        },
        "pasos": [
            {"titulo": "Paso 1", "detalle": "Detalle uno.", "icono": "code"},
            {"titulo": "Paso 2", "detalle": "Detalle dos.", "icono": "shield"},
        ],
        "hallazgo": "sin flechas falsas.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Tres estanterías paralelas en Model Garden",
        "visual": {
            "columnas": {
                "titulo": "Model Garden",
                "grupos": [
                    {"titulo": "Google", "icono": "auto_awesome", "color": "blue", "items": ["Gemini", "Imagen y Veo"]},
                    {"titulo": "Socios", "icono": "hub", "color": "green", "items": ["Anthropic Claude", "Mistral"]},
                    {"titulo": "Abiertos", "icono": "code", "color": "yellow", "items": ["Llama", "DeepSeek"]},
                ],
            }
        },
        "pasos": [
            {"titulo": "Fundacionales", "detalle": "Listos en la nube.", "icono": "auto_awesome"},
            {"titulo": "Abiertos", "detalle": "Pesos propios.", "icono": "code"},
        ],
    },
    {
        "tipo": "concepto_visual",
        "titular": "Escalera de variantes Gemini y medios dedicados",
        "visual": {
            "escalera": {
                "niveles": [
                    {"titulo": "Flash-Lite", "sub": "Volumen alto y costo mínimo", "color": "green"},
                    {"titulo": "Flash", "sub": "Rápido multimodal equilibrado", "color": "blue"},
                    {"titulo": "Pro", "sub": "Razonamiento profundo", "color": "yellow"},
                ],
                "extra": {"titulo": "Medios: Imagen y Veo", "detalle": "Creación visual y video", "icono": "play_circle"},
            }
        },
        "pasos": [
            {"titulo": "Flash", "detalle": "Uso general rápido.", "icono": "speed"},
            {"titulo": "Pro", "detalle": "Análisis complejo.", "icono": "psychology"},
        ],
    },
    {
        "tipo": "concepto_visual",
        "titular": "Migración de biblioteca legada a unificada",
        "visual": {
            "antes_ahora": {
                "antes": {"etiqueta": "Legado", "titulo": "vertexai.generative_models", "detalle": "Separada y retirada.", "icono": "warning", "color": "red"},
                "ahora": {"etiqueta": "Vigente", "titulo": "google-genai (vertexai=True)", "detalle": "Unificada en Python.", "icono": "verified", "color": "green"},
            }
        },
        "pasos": [
            {"titulo": "Antes", "detalle": "Dos paquetes distintos.", "icono": "warning"},
            {"titulo": "Ahora", "detalle": "Un solo paquete.", "icono": "verified"},
        ],
    },
    {
        "tipo": "concepto_visual",
        "titular": "Dos rutas hacia el mismo código automático",
        "visual": {
            "rutas": {
                "rutas": [
                    {"titulo": "Equipo local", "detalle": "application-default login", "icono": "terminal", "color": "blue"},
                    {"titulo": "Cloud Run", "detalle": "Cuenta de servicio", "icono": "deployed_code", "color": "green"},
                ],
                "destino": {"titulo": "Mismo código", "codigo": "genai.Client(vertexai=True)", "nota": "Sin llaves fijas"},
            }
        },
        "pasos": [
            {"titulo": "Local", "detalle": "Credencial de prueba.", "icono": "terminal"},
            {"titulo": "Nube", "detalle": "Token temporal seguro.", "icono": "deployed_code"},
        ],
    },
    {
        "tipo": "flujo_eventos",
        "titular": "Flujo con nota inferior sobre herramientas",
        "nodos": [
            {"id": "a", "titulo": "Usuario", "icono": "person"},
            {"id": "b", "titulo": "Gemini", "icono": "auto_awesome"},
            {"id": "c", "titulo": "Backend", "icono": "code"},
        ],
        "eventos": [
            {"desde": "a", "hasta": "b", "evento": "Prompt", "detalle": "Envía consulta."},
            {"desde": "b", "hasta": "c", "evento": "function_calls", "detalle": "Pide ejecutar función."},
        ],
        "nota": "Function Calling pide ejecutar la función y el protocolo estándar conecta herramientas externas.",
    },
    {
        "tipo": "arquitectura",
        "titular": "Arquitectura con icono aplanado sobre fondo blanco",
        "servicios_2026": [
            {"servicio": "Cloud Run", "funcion_cotidiana": "App web", "icon_type": "core", "icon_id": "cloud-run", "zona": "1. Entrada"},
            {"servicio": "Cloud Storage", "funcion_cotidiana": "Videos", "icon_type": "core", "icon_id": "cloud-storage", "zona": "2. Datos"},
        ],
    },
]
prs2, rep2 = render(extra_slides)
assert_clean(rep2)
arch_slide = slide_of(prs2, len(extra_slides))
pics = [s for s in arch_slide.shapes if s.name.startswith("Icon|")]
assert len(pics) == 2
for p in pics:
    im = Image.open(io.BytesIO(p.image.blob))
    assert im.mode == "RGB", (p.name, im.mode)
print("mecanicas m06 OK")
