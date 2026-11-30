# Metodología de presentaciones ejecutivas y narrativa visual (Google Cloud 2026)

Esta guía define el estándar pedagógico, narrativo y de experiencia visual aplicado en la plantilla maestra unificada [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx) y [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md).

---

## 1. Filosofía pedagógica

Una presentación no es un informe proyectado en la pared: mientras la audiencia lee texto denso, deja de escuchar al expositor. Toda lámina obedece tres principios:

1. **Empatía con el espectador:** Nadie debe esforzarse recordando un dato de tres láminas atrás ni descifrar siglas sin contexto.
2. **Impacto antes que teoría:** Demuestra primero por qué el tema importa y cuál es el resultado concreto; después explica la arquitectura técnica que lo hace posible.
3. **Doble velocidad de lectura:** Una persona no técnica comprende el valor en **5 segundos** leyendo únicamente el titular y el elemento visual; un perfil técnico percibe criterio, orden y rigor sin ruido innecesario.

---

## 2. Arquitectura narrativa con 12 masters (sin límite estricto de 20 láminas)

Adapta la cantidad de diapositivas desde **6 a 8 láminas** (resumen o servicio puntual) hasta **24 a 50+ láminas** (guías de estudio GCP, certificaciones o cursos). La plantilla base tiene **23 láminas en 4 capítulos** (1 Impacto, 2 Arquitectura y Seguridad, 3 FinOps y Alcance, 4 Plan y Decisiones), pero ni 20 ni 23 son un tope. Conserva este arco con los masters del sistema "Google Cloud Executive":

| Tramo | Master | Propósito |
| :--- | :--- | :--- |
| **A. Apertura con gancho inmediato** | `M01_Cover_Dark`, `M03_Executive_KPI_Hero` | Portada limpia e impacto real con 3 cifras héroe y la pregunta central **antes** de la teoría. |
| **B. Agenda y capítulos** | `M04_Agenda_Pills`, `M02_Section_Break` | Píldoras y portadillas generadas desde `capitulos`, siempre sincronizadas 1 a 1. |
| **C. Arquitectura y seguridad** | `M05_Architecture_Flow`, `M07_Layered_Stack_Detail`, `M06_Before_After_Split` | Flujo en 3 columnas con iconos oficiales, pila de 4 capas con detalle y comparativa actual vs. propuesta con deltas. |
| **D. Caso financiero y alcance** | `M08_Financial_Chart`, `M09_Phased_Pillars`, `M10_Risk_Cards_Grid` | Ahorro con inversión inicial y payback, alcance por etapas (`HOY`, `ESCALAMIENTO`, `EVOLUCIÓN`) y riesgos en lámina propia. |
| **E. Plan y cierre circular** | `M11_Timeline_Roadmap`, `M12_Decision_Closure` | Hoja de ruta con entregables alternados y cierre con 3 decisiones con responsable y semana que responde la pregunta inicial. |

Los atajos son simétricos: `Ver R1 ▸` en Seguridad, `Ver R2 ▸` en el caso financiero, `Ver R3 ▸` en la hoja de ruta y `Ver R4–R6 ▸` en la arquitectura.

---

## 3. Reglas estrictas de contenido y datos

1. **Titulares como hallazgos (*Assertion-Evidence* / Pirámide de Minto):**
   - Prohibido usar títulos genéricos como *"Análisis de datos"*, *"Arquitectura"* o *"Costos"*.
   - Todo titular debe declarar la conclusión o beneficio práctico. Prueba de calidad: leer únicamente los titulares en secuencia debe narrar el 100% del argumento.
2. **Presupuesto de Números Ancla (*Making Numbers Count*):**
   - Máximo **1 a 3 cifras memorables** por lámina (`0` si el hallazgo es visual o conceptual).
   - Traduce cada número a escala humana o comercial (*"-32% de costo operativo"*, *"4x más rápido"*, *"< 120 ms p95"*).
   - Retira parámetros internos, decimales excesivos o métricas intermedias.
   - **Payback o ROI solo con la inversión inicial visible:** el renderizador calcula payback = inversión inicial / ahorro mensual (ejemplo: USD 36,000 / USD 4,350 = 8.3 meses). Sin inversión inicial en pantalla, el linter marca fallo (R7).
   - **Columnas numéricas con cifras:** una columna de descuentos debe mostrar números reales (CUD de referencia: 0 %, 28 a 37 % a 1 año y 46 a 55 % a 3 años). Una mejora como "-6 h por semana" se muestra como 8.5 h a 2.5 h (-71 %).
3. **Consolidación Dato -> Significado -> Impacto:**
   - Empareja siempre cada métrica con su referencia comparativa (*Antes vs. Después*, *Estándar vs. Logrado*, *Meta vs. Real*) y un veredicto claro.
4. **Didáctica para audiencias mixtas:**
   - **Analogía o definición de 1 línea** para conceptos técnicos clave.
   - **Micro-justificación:** franja discreta al pie respondiendo *"¿Por qué elegimos esta opción?"* cuando se justifica un servicio o arquitectura.
   - **Notas al pie sin fricción:** no hay lámina de glosario ni botón `Glosario`. Cada sigla o concepto en inglés se explica una sola vez, al pie de la lámina donde aparece por primera vez (clave `terminos`, máx. 3 por lámina, nunca en portada ni cierre). Una tarjeta de arquitectura con el servicio y su función cuenta como explicación en el lugar. Toda sigla (`VPC`, `GKE`, `IAM`, `KMS`, `CUD`) debe estar explicada en la lámina donde aparece o antes (R2 y R3).
5. **Separación Escenario vs. Diccionario:**
   - **Escenario (lámina):** titular, visual principal, máximo 3 números ancla, micro-franja.
   - **Diccionario (Notas del orador):** supuestos de cálculo, fórmulas, SKUs, regiones detalladas y tablas completas.
6. **Puntuación limpia y estilo editorial anti-texto genérico de IA:**
   - **Caracteres y vocabulario prohibidos:** cero `;`, `—`, `•`, `·`, `~` (números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), cero comillas simples `'` y **jamás usar la palabra `"cómputo"`** (reemplazarla por `"servidores"`, `"procesamiento"` o `"ejecución de aplicaciones"`, conservando `Compute Engine`); usar siempre comillas dobles `"` y separar elementos mediante párrafos limpios, tarjetas o numeración.
   - **Criterio claro (sin neutralidad excesiva):** evitar el tono tibio de *"enciclopedia amable"* y fundamentar abiertamente por qué se elige una arquitectura y se descarta otra.
   - **Casos reales y cero alucinaciones:** aterrizar el relato en incidentes o hitos operativos reales y prohibir cifras, fechas, leyes, normativas o biografías inventadas.

---

## 4. Sistema visual, UX y orientación

- **Legibilidad proyectada y contraste:** cuerpo de 13 a 14 pt (nunca menos de 12 pt), titular de acción de 26 a 30 pt con 2 o 3 palabras clave en azul o verde (`[[azul]]` o `{{verde}}`), portada de 52 a 60 pt y pie de 9 a 10 pt. Márgenes seguros de 0.65 in laterales, 0.50 in arriba y 0.45 in abajo, con al menos 30 % de espacio en blanco (50 % en portada y portadillas).
- **Chrome mínimo:** una sola píldora de contexto arriba a la izquierda con el nombre y el icono del capítulo padre, y pie con marca a la izquierda y número limpio a la derecha. Sin botón `Glosario`, pestañas superiores, subpestañas inferiores ni rótulos de capítulo duplicados.
- **Color e icono por capítulo:** 1 azul `#1A73E8`, 2 verde `#188038`, 3 amarillo `#FBBC04` con texto oscuro y 4 rojo `#C5221F` (`color` en `capitulos` lo cambia). El color pinta la portadilla, la píldora y las palabras `[[...]]` del titular (`{{...}}` sigue en verde). Las láminas de detalle conservan fondo blanco. El `icono` del capítulo es un Material Symbol genérico recoloreado para fundirse con el fondo (blanco u oscuro en la píldora, color del capítulo sobre círculo tintado en la agenda y sobre círculo blanco en la portadilla). Los iconos GCP se reservan para productos y servicios.
- **Portadillas de color:** `M02_Section_Break` muestra el número (01, 02...), el título, el resumen de una línea (`capitulos[].resumen`) y el icono grande. Ese icono viaja con Morph desde la agenda hasta la portadilla y se reduce dentro de la píldora de las láminas de detalle.
- **Densidad (R4):** titulares de máx. 14 palabras, cuerpo de máx. 65 palabras en láminas principales y 85 en respaldos, máx. 4 tarjetas por fila.
- **Animaciones y transiciones sobrias:** *Morph (Transformación)* en el cuerpo (de portada a agenda se usa *Fade*), *Push* al entrar al anexo Q&A, *Zoom* para cifras héroe y nodos de la línea de tiempo, *Float In* para tarjetas, pilares y pasos y *Wipe* para flujos, barras y el eje de la línea de tiempo. En modo aprendizaje el contenido aparece una idea por clic. Prohibidos rebotes y giros.
- **Fotos reales:** láminas `concepto_visual` con foto, sin leyenda en la lámina (autor, licencia y fuente en las notas y en `CREDITS.md`) ("Escenario actual", "Piloto" y, en el estudio, "Red privada"). Más imágenes abiertas con `scripts/fetch_gcp_images.py`, siempre con créditos.
- **Herramientas:** `python scripts/inspect_deck.py` resume cada lámina en una línea (acepta `.pptx` o `.json`), `python scripts/preview_deck.py` genera hojas de contacto PNG en `dist/preview` (Windows con PowerPoint) y `python scripts/fetch_material_symbols.py` baja más Material Symbols por nombre (hay 155 incluidos).
- **Codificación cromática semántica y WCAG AA:** `#4285F4` arquitectura y primario, `#34A853` ahorro y cumplimiento, `#FBBC04` alertas y foco, `#EA4335` riesgos. `#4285F4` y `#34A853` solo en texto grande (18 pt o más, o 14 pt en negrita). En texto pequeño usa `#1A73E8`, `#188038`, `#9A6700` y `#C5221F`. **Prohibido** texto `#FBBC04` sobre blanco.
- **Diagramas visuales, idioma e iconografía:** prioriza diagramas (pila de capas en `M07`, flujo en `M05`, línea de tiempo en `M11`, gráficos planos sin 3D ni circulares), título en español con término oficial inglés en subtítulo y una sola familia de iconos por grupo (nunca core con legacy).

---

## 5. Arquitectura de respaldos Q&A

Para responder preguntas difíciles sin recargar el cuerpo principal:
- **Índice Q&A:** cuadrícula simétrica de 2x3 (`M10_Risk_Cards_Grid`) con enlace directo a cada respaldo `R1..R6` (`"anexo": true`, `"codigo": "R1"`).
- **Enlaces explícitos de regreso:** `◂ Índice Q&A` en cada respaldo y `◂ Cierre` en el índice, y el cierre lleva `Índice Q&A ▸`. Sin botón `Glosario`. Nunca un `"Volver"` genérico, porque se rompe al exportar a PDF (R6).
- **Autocontención total:** cada respaldo responde una sola pregunta difícil sin exigir recordar láminas previas.
- **Formato Tarjeta Ejecutiva:** badges `ELEGIDO`, `DESCARTADO` (desaturado al 60 %) y `MEJORA FUTURA`, y criterio claro de decisión.

---

## 6. Protocolo de 4 fases y Auditoría QA

El flujo completo asistido por IA está empaquetado en [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md) (Fase 1 Diagnóstico -> Fase 2 Plano narrativo con pausa para aprobación -> Fase 3 Construcción -> Fase 4 Auditoría QA):

1. Ninguna lámina supera 3 cifras ancla ni contiene bloques densos de parámetros crudos al pie.
2. Todos los titulares expresan hallazgos y narran la historia completa por sí solos.
3. Toda lámina cumple la prueba de los 5 segundos y mantiene coherencia cromática y de navegación.
4. Todos los enlaces, numeraciones y botones entre cuerpo principal e índice Q&A funcionan sin desbordamiento.
5. `python scripts/ux_lint.py` sobre el resultado no marca fallos R1 a R11.
