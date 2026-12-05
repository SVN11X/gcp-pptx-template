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

assert d.sanitize_text("up\u2011to\u2011date\u00ad\u200b test") == "up-to-date- test"
assert d.normalize_ui_arrows("Texto -> [0.81, 0.24]") == "Texto → [0.81, 0.24]"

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
        "titular": "Un modelo predice probabilidades antes de redactar",
        "visual": {
            "probabilidad": {
                "entrada": {"texto": "La capital de Chile es ___", "icono": "person", "detalle": "Tu consulta entra como texto al modelo."},
                "motor": {
                    "icono": "psychology",
                    "opciones": [
                        {"texto": "Santiago", "pct": 96, "color": "green"},
                        {"texto": "Valparaíso", "pct": 2, "color": "blue"},
                        {"texto": "una", "pct": 1, "color": "yellow"},
                    ],
                    "detalle": "Calcula probabilidades y elige la continuación más coherente.",
                },
                "salida": {"texto": "La capital de Chile es Santiago.", "icono": "auto_awesome", "detalle": "Redacta una palabra tras otra sin leer una base fija."},
            }
        },
        "hallazgo": "predice palabra a palabra.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Sin estado significa que tu aplicación reenvía el historial",
        "visual": {
            "turnos": {
                "turno1": {
                    "titulo": "Turno 1: Primera pregunta",
                    "etiqueta": "Olvida al salir",
                    "icono": "chat",
                    "envia": ["Reglas fijas", "¿Qué es un token?"],
                    "resultado": "Gemini responde y olvida la conversación al terminar.",
                },
                "turno2": {
                    "titulo": "Turno 2: Seguimiento",
                    "etiqueta": "Más tokens",
                    "icono": "history",
                    "envia": ["Reglas fijas", "Turno 1 completo", "Dame un ejemplo"],
                    "resultado": "Tu app reenvía todo el historial en cada nuevo turno.",
                },
            }
        },
        "hallazgo": "el historial acumulado explica el costo.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Video Playground recorre la línea de tiempo desde almacenamiento",
        "visual": {
            "video_linea": {
                "fuente": "gs://menteclara/clase.mp4 -> Part.from_uri + temperature=0.1",
                "marcas": [
                    {"tiempo": "02:15", "tema": "Fórmula clave", "color": "blue"},
                    {"tiempo": "14:30", "tema": "Ejemplo resuelto", "color": "green"},
                    {"tiempo": "28:00", "tema": "Resumen final", "color": "yellow"},
                ],
                "salidas": [
                    {"titulo": "Describe escenas", "detalle": "Resume lo que ocurre y contesta preguntas.", "icono": "description", "color": "blue"},
                    {"titulo": "Extrae momentos", "detalle": "Marca minutos exactos para ir directo al tema.", "icono": "schedule", "color": "green"},
                    {"titulo": "Pistas visuales", "detalle": "Identifica objetos, pizarras y ubicación.", "icono": "public", "color": "yellow"},
                ],
            }
        },
        "hallazgo": "todo llega en un solo pedido.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Cuatro bloques en cuadrante ancho completo",
        "visual": {
            "cuadrante": {
                "barra": "Foto en bucket -> Part.from_uri + temperature=0.1",
                "icono_barra": "image",
                "items": [
                    {"titulo": "Construir", "etiqueta": "Código", "detalle": "Diseña agentes con reglas y pasos claros.", "icono": "code", "color": "blue"},
                    {"titulo": "Acelerar", "etiqueta": "Plantillas", "detalle": "Arranca más rápido con ejemplos probados.", "icono": "menu_book", "color": "green"},
                    {"titulo": "Escalar", "etiqueta": "Ejecución", "detalle": "Atiende miles de pedidos con memoria.", "icono": "deployed_code", "color": "yellow"},
                    {"titulo": "Proteger", "etiqueta": "Seguridad", "detalle": "Filtra entradas y valida identidad siempre.", "icono": "shield", "color": "red"},
                ],
            }
        },
        "hallazgo": "sin flechas falsas.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Tres estanterías paralelas en Model Garden",
        "visual": {
            "columnas": {
                "titulo": "Model Garden",
                "grupos": [
                    {"titulo": "Google", "icono": "auto_awesome", "color": "blue", "items": ["Gemini", "Imagen", "Veo"], "detalle": "Modelos listos administrados bajo tu proyecto."},
                    {"titulo": "Socios", "icono": "hub", "color": "green", "items": ["Claude", "Mistral", "Grok"], "detalle": "Opciones externas con facturación unificada."},
                    {"titulo": "Abiertos", "icono": "code", "color": "yellow", "items": ["Llama", "DeepSeek", "Qwen"], "detalle": "Pesos abiertos para ajustar y controlar mejor."},
                ],
            }
        },
        "hallazgo": "elige según control necesario.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Escalera de variantes Gemini y medios dedicados",
        "visual": {
            "escalera": {
                "niveles": [
                    {"titulo": "Flash-Lite", "sub": "Tareas simples masivas al menor costo posible.", "color": "green"},
                    {"titulo": "Flash", "sub": "Multimodal veloz ideal para aplicaciones en vivo.", "color": "blue"},
                    {"titulo": "Pro", "sub": "Razonamiento profundo sobre código y análisis.", "color": "yellow"},
                ],
                "extra": {"titulo": "Imagen y Veo", "detalle": "Modelos dedicados para crear imágenes y video.", "icono": "play_circle"},
            }
        },
        "hallazgo": "cada familia resuelve una necesidad.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Comparativa vs en ancho completo",
        "visual": {
            "conector": "vs.",
            "antes_ahora": {
                "antes": {"etiqueta": "Variable", "titulo": "Pago por uso", "detalle": "Pagas lo que consumes; ante error 429 esperas y reintentas.", "nota": "Ideal para arrancar rápido.", "icono": "savings", "color": "blue"},
                "ahora": {"etiqueta": "Fija", "titulo": "Capacidad reservada", "detalle": "Reservas capacidad continua sin cortes en tráfico predecible.", "nota": "Evita errores 429 en picos.", "icono": "speed", "color": "green"},
            },
        },
        "hallazgo": "elige según predictibilidad de carga.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Dos rutas hacia el mismo código automático",
        "visual": {
            "rutas": {
                "rutas": [
                    {"titulo": "Equipo local", "detalle": "Guarda credenciales de prueba en tu computadora.", "icono": "terminal", "color": "blue"},
                    {"titulo": "En la nube", "detalle": "Usa una cuenta de servicio sin claves escritas.", "icono": "deployed_code", "color": "green"},
                ],
                "destino": {"titulo": "Mismo código", "codigo": "genai.Client(vertexai=True)", "nota": "Cambias de entorno sin tocar tu código."},
            }
        },
        "hallazgo": "portable de equipo local a nube.",
    },
    {
        "tipo": "concepto_visual",
        "titular": "Flujo horizontal con ejemplo y ramas",
        "visual": {
            "flujo": {
                "ejemplo": "Consulta: ¿Qué dicen los apuntes y noticias?",
                "nodos": [
                    {"texto": "Pregunta", "icono": "person", "nota": "Llega la duda real.", "color": "blue"},
                    {"texto": "Búsqueda", "icono": "search", "color": "green", "ramas": [{"etiqueta": "Web", "texto": "Noticias en vivo", "color": "blue"}, {"etiqueta": "Privado", "texto": "Tus apuntes", "color": "green"}]},
                    {"texto": "Respuesta", "icono": "fact_check", "nota": "Devuelve citas verificables.", "color": "yellow"},
                ],
            }
        },
        "hallazgo": "cada fuente aporta evidencia.",
    },
    {
        "tipo": "flujo_eventos",
        "titular": "Flujo con subtítulos visibles y nota inferior",
        "nodos": [
            {"id": "a", "titulo": "Usuario", "detalle": "¿Qué nota?", "icono": "person"},
            {"id": "b", "titulo": "Gemini", "detalle": "Pide acción", "icono": "auto_awesome"},
            {"id": "c", "titulo": "Backend", "detalle": "Ejecuta", "icono": "code"},
            {"id": "d", "titulo": "Datos", "detalle": "Lee saldo", "icono": "database"},
        ],
        "eventos": [
            {"desde": "a", "hasta": "b", "evento": "Prompt", "detalle": "Envía consulta."},
            {"desde": "b", "hasta": "c", "evento": "function_calls", "detalle": "Pide ejecutar función."},
            {"desde": "c", "hasta": "d", "evento": "Consulta", "detalle": "Valida permisos y responde."},
        ],
        "nota": "Las llamadas a funciones piden acciones y el protocolo estándar conecta herramientas.",
        "insignias": [{"texto": "Pasada 1", "icono": "school", "color": "verde"}],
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
flow_slide = slide_of(prs2, len(extra_slides) - 1)
flow_texts = "\n".join(s.text_frame.text for s in flow_slide.shapes if s.has_text_frame)
assert "¿Qué nota?" in flow_texts and "Lee saldo" in flow_texts, flow_texts
print("mecanicas m06 OK")
