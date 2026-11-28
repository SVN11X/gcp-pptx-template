# Metodología de presentaciones ejecutivas y narrativa visual (Google Cloud 2026)

Esta guía define el estándar pedagógico, narrativo y de experiencia visual aplicado en la plantilla maestra unificada [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx) y [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md).

---

## 1. Filosofía pedagógica

Una presentación no es un informe proyectado en la pared: mientras la audiencia lee texto denso, deja de escuchar al expositor. Toda lámina obedece tres principios:

1. **Empatía con el espectador:** Nadie debe esforzarse recordando un dato de tres láminas atrás ni descifrar siglas sin contexto.
2. **Impacto antes que teoría:** Demuestra primero por qué el tema importa y cuál es el resultado concreto; después explica la arquitectura técnica que lo hace posible.
3. **Doble velocidad de lectura:** Una persona no técnica comprende el valor en **5 segundos** leyendo únicamente el titular y el elemento visual; un perfil técnico percibe criterio, orden y rigor sin ruido innecesario.

---

## 2. Arquitectura narrativa reutilizable y escalable (Sin límite estricto de 20 láminas)

Adapta libremente la cantidad de diapositivas desde **6–8 láminas** (resumen o servicio puntual) hasta **24–50+ láminas** (guías de estudio GCP, certificaciones, cursos o programas complejos) sin quedarte restringido a las **20 láminas base** de la plantilla maestra, conservando este arco según el propósito:

| Tramo | Láminas sugeridas | Propósito |
| :--- | :---: | :--- |
| **A. Apertura con gancho inmediato** | 1 y 2 | Portada limpia + impacto real (antes/después, resultado o demo) **antes** de explicar teoría o antecedentes. |
| **B. Mapa mental en lenguaje humano** | 3 (o guía de sala) | 4 a 6 bloques numerados con subtítulos cotidianos (*Para qué sirve*, *Cómo funciona*, *Qué protege*, *Cuánto cuesta*, *Cómo llegamos*). |
| **C. Tesis central y Cierre circular** | Primer tercio y cierre | Enuncia explícitamente la pregunta o tesis central al inicio; respóndela de forma directa en el cierre con base en la evidencia presentada. |
| **D. Despliegue Macro -> Micro** | Bloque central | Avanza de lo tangible a lo abstracto: 1) el todo visible, 2) piezas y actores, 3) flujo izquierda a derecha, 4) detalle diferencial. Mantén continuidad visual entre láminas consecutivas. |
| **E. Honestidad estratégica y defensa proactiva** | Antes del cierre | Explicita alcance y limitaciones reales conectados a etapas (`Hoy -> Escalamiento -> Visión futura`) y responde proactivamente 1 o 2 objeciones probables en pantalla. |

---

## 3. Reglas estrictas de contenido y datos

1. **Titulares como hallazgos (*Assertion-Evidence* / Pirámide de Minto):**
   - Prohibido usar títulos genéricos como *"Análisis de datos"*, *"Arquitectura"* o *"Costos"*.
   - Todo titular debe declarar la conclusión o beneficio práctico. Prueba de calidad: leer únicamente los titulares en secuencia debe narrar el 100% del argumento.
2. **Presupuesto de Números Ancla (*Making Numbers Count*):**
   - Máximo **1 a 3 cifras memorables** por lámina (`0` si el hallazgo es visual o conceptual).
   - Traduce cada número a escala humana o comercial (*"-32% de costo operativo"*, *"4x más rápido"*, *"< 120 ms p95"*).
   - Retira parámetros internos, decimales excesivos o métricas intermedias.
3. **Consolidación Dato -> Significado -> Impacto:**
   - Empareja siempre cada métrica con su referencia comparativa (*Antes vs. Después*, *Estándar vs. Logrado*, *Meta vs. Real*) y un veredicto claro.
4. **Didáctica para audiencias mixtas:**
   - **Analogía o definición de 1 línea** para conceptos técnicos clave.
   - **Micro-justificación:** franja discreta al pie respondiendo *"¿Por qué elegimos esta opción?"* cuando se justifica un servicio o arquitectura.
   - **Glosario sin fricción:** franja discreta que traduce siglas técnicas usadas en esa diapositiva (`VPC`, `GKE`, `IAM`, `KMS`, `CUD`).
5. **Separación Escenario vs. Diccionario:**
   - **Escenario (lámina):** titular, visual principal, máximo 3 números ancla, micro-franja.
   - **Diccionario (Notas del orador):** supuestos de cálculo, fórmulas, SKUs, regiones detalladas y tablas completas.
6. **Puntuación limpia y estilo editorial anti-texto genérico de IA:**
   - **Caracteres y vocabulario prohibidos:** cero `;`, `—`, `•`, `·`, `~` (números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), cero comillas simples `'` y **jamás usar la palabra `"cómputo"`** (reemplazarla por `"servidores"`, `"procesamiento"` o `"ejecución de aplicaciones"`, conservando `Compute Engine`); usar siempre comillas dobles `"` y separar elementos mediante párrafos limpios, tarjetas o numeración.
   - **Criterio claro (sin neutralidad excesiva):** evitar el tono tibio de *"enciclopedia amable"* y fundamentar abiertamente por qué se elige una arquitectura y se descarta otra.
   - **Casos reales y cero alucinaciones:** aterrizar el relato en incidentes o hitos operativos reales y prohibir cifras, fechas, leyes, normativas o biografías inventadas.

---

## 4. Sistema visual, UX y orientación

- **Legibilidad proyectada y regla de los 5 segundos:** Espacio en blanco amplio (`#FFFFFF`), portada `30–34 pt`, titulares `22–26 pt`, tarjetas `16–20 pt`, cuerpo mínimo `14 pt`, pie `10 pt` (cero pie descriptivo en portada), bordes sutiles (`#E3E3E3`) y alto contraste (`#1F1F1F`).
- **Orientación minimalista sin cajas seleccionadas:** Barra superior de capítulos (`!!Nav active`) con transición *Morph*, portadillas limpias con barra real de progreso de capítulos, subrayado deslizante de subsecciones (`!!Sub active` sin texto duplicado), secciones nativas de PowerPoint (`<p14:sectionLst>`) y *stepper* horizontal en procesos. Cero rótulos estáticos con borde azul tipo objeto seleccionado.
- **Animaciones y transiciones sobrias:** *Transformación (Morph)* entre láminas del cuerpo principal y *Desvanecer (Fade)* en portada y anexos. Animaciones de entrada progresiva al clic (`Fade` por grupos lógicos o respuestas de quiz y `Wipe derecha` en flechas) para dirigir la atención sin ruido ni efectos distractores (prohibidos rebotes y giros).
- **Codificación cromática semántica y contraste seguro:** `#4285F4` arquitectura/primario, `#34A853` ahorro/cumplimiento, `#FBBC04` alertas/transición, `#EA4335` riesgos/bloqueos. **Prohibido** usar amarillo `#FBBC04` como color de texto sobre blanco (`#9A6700` sobre blanco o `#1F1F1F` sobre relleno amarillo) ni asignar bloques negros `#1F1F1F` a tarjetas iguales.
- **Diagramas visuales, idioma e iconografía:** Prioriza diagramas (`matriz_capas` para responsabilidad IaaS/PaaS/SaaS y torre de seguridad, `repaso_progresivo`, flujos izquierda a derecha y gráficos planos sin 3D ni circulares), usa título en español con término oficial inglés en subtítulo y mantén una sola familia iconográfica por fila.

---

## 5. Arquitectura de respaldos Q&A

Para responder preguntas difíciles sin recargar el cuerpo principal:
- **Índice temático al final** agrupado por categorías con enlace directo a cada lámina de respaldo.
- **Botón fijo `"<- Volver al índice Q&A"`** en cada respaldo usando navegación interna de PowerPoint (`click_action.target_slide`).
- **Autocontención total:** cada respaldo responde una sola pregunta difícil sin exigir recordar láminas previas.
- **Formato Tarjeta Ejecutiva:** barra visual de rango riesgo -> holgura, badges de estado (`Actual`, `Descartado`, `Mejora futura`) y criterio claro de decisión.

---

## 6. Protocolo de 4 fases y Auditoría QA

El flujo completo asistido por IA está empaquetado en [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md) (Fase 1 Diagnóstico -> Fase 2 Plano narrativo con pausa para aprobación -> Fase 3 Construcción -> Fase 4 Auditoría QA):

1. Ninguna lámina supera 3 cifras ancla ni contiene bloques densos de parámetros crudos al pie.
2. Todos los titulares expresan hallazgos y narran la historia completa por sí solos.
3. Toda lámina cumple la prueba de los 5 segundos y mantiene coherencia cromática y de navegación.
4. Todos los enlaces, numeraciones y botones entre cuerpo principal e índice Q&A funcionan sin desbordamiento.
