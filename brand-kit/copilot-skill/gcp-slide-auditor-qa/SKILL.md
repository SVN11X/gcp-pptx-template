---
name: gcp-slide-auditor-qa
description: Auditor estricto de calidad ejecutiva para presentaciones de Google Cloud (GCP). Detecta y purga meta-texto en pantalla, puntuación y signos prohibidos (";", "—", "•", "·", "~" para aproximaciones y comillas simples "'", exigiendo números exactos como "5 lecciones" y comillas dobles """), tono genérico de IA (neutralidad excesiva, falta de casos reales y datos o leyes inventadas), placeholders no solicitados, sobrecarga >3 cifras ancla, incumplimientos del linter UX R1 a R9 del sistema "Google Cloud Executive" v3, iconos legacy mezclados y enlaces rotos.
---

# Skill: Auditor QA de Presentaciones Google Cloud

Aplica esta auditoría cada vez que revises una presentación existente, un borrador o el resultado recién generado antes de entregarlo al usuario (Fase 4).

## 1. Lista de verificación en 10 criterios críticos (100 puntos)

1. **Purga absoluta de meta-texto en pantalla (15 pts — Bloqueante):**
   - Marca como **FALLO CRÍTICO** cualquier frase que mencione reglas de presentación en diapositivas visibles (*"Título máximo 8 palabras"*, *"Impacto demostrado antes que teoría"*, *"Regla de 3 Números Ancla"*, *"Dato -> Significado -> Impacto"*, *"Stepper secuencial"*, *"CIERRE CIRCULAR"*, *"Tarjeta autocontenida"*).
   - Marca como **FALLO CRÍTICO** avisos tipo *"viven en Notas del orador"*, *"SKUs exactos en Notas"* o *"[Duplica slide...]"*.
   - Marca como **FALLO CRÍTICO** etiquetas de catálogo bajo iconos (*"Core (4 colores)"*, *"Categoría: Networking"*, *"Iconografía GCP 2026"*) o reglas de diseño en titulares (*"izquierda a derecha"*).
2. **Puntuación estricta, cifras exactas, comillas dobles y vocabulario claro en pantalla (15 pts — Bloqueante):**
   - Marca como **FALLO CRÍTICO** cualquier ocurrencia de `;`, `—` (em-dash), `•` (bullet), `·` (punto medio), `~` (aproximación como `"~5 lecciones"`) o comilla simple `'` (recta o tipográfica) dentro del texto visible de diapositivas, tablas o gráficos.
   - Marca como **FALLO CRÍTICO** cualquier aparición de la palabra `"cómputo"` / `"computo"` en láminas o notas: reemplázala siempre por `"servidores"`, `"procesamiento"` o `"ejecución de aplicaciones"` (manteniendo únicamente `Compute Engine`).
   - Exige reemplazar **siempre** comillas simples `'` por **comillas dobles `"`**, `~` por **números exactos** (`"5 lecciones"` en vez de `"~5 lecciones"`), `•` por párrafos separados/tarjetas/listas numeradas, `·` por `|` o `:`, `;` por punto seguido, y `—` por `:` o frases separadas.
3. **Filtro anti-texto genérico de IA y cero alucinaciones (15 pts — Bloqueante):**
   - **Neutralidad excesiva:** marca si el texto suena a *"enciclopedia amable"* sin tomar postura. Exige veredictos claros (qué se elige, qué se descarta y por qué).
   - **Falta de casos reales:** marca ejemplos genéricos universales; exige anclar escenarios concretos de operación real (picos de cierre de mes, despliegues sin madrugada, ERP legado vivo, alertas al 80 %) o solicitarlos al usuario.
   - **Alucinaciones o datos inventados:** marca como **FALLO CRÍTICO** cualquier cifra, fecha, ley, normativa, SLA o biografía sin fuente verificada en los archivos del usuario. Si falta un dato, debe quedar marcado como pendiente por confirmar, nunca inventado.
4. **Regla de organización opcional y cero placeholders forzados (10 pts — Bloqueante):**
   - Verifica que se respetó la decisión del usuario sobre incluir o no organización. Marca como **FALLO** cualquier `[Tu Organización]`, `[Tu Logotipo Primero]` o `[DD/MM/2026]` sin haber sido pedido.
5. **Titulares *Assertion-Evidence* en secuencia (10 pts):**
   - Leer únicamente los titulares del cuerpo principal debe narrar el 100 % de la historia sin depender de un número fijo de láminas (23 es solo la plantilla base y 20 el viejo tope, ninguno es un límite). Máx. 14 palabras por titular, con 2 o 3 palabras clave en azul o verde, y cero títulos genéricos (*"Agenda"*, *"Arquitectura"*, *"Costos"*, *"Seguridad"*).
6. **Legibilidad proyectada, contraste WCAG AA y regla de los 5 segundos (10 pts):**
   - Verifica mínimos de tipografía: cuerpo de **13 a 14 pt** (FALLO si hay texto de contenido bajo 12 pt, y recuerda que 14 pt en negrita o 18 pt son el mínimo para texto grande), titular de acción de 26 a 30 pt, portada de 52 a 60 pt, etiquetas de píldora de 10 a 11 pt y pie de 9 a 10 pt.
   - Verifica contraste: **FALLO CRÍTICO** si aparece amarillo `#FBBC04` como texto sobre blanco `#FFFFFF`, o si `#4285F4` o `#34A853` se usan en texto menor a 18 pt (exige `#1A73E8`, `#188038`, `#9A6700` o `#C5221F`). Exige al menos 30 % de espacio en blanco (50 % en portada y portadillas), 1 tema por lámina, diagramas visuales en lugar de cajas repetitivas y, en Seguridad, 4 pilares o torre de 4 capas. Si es deck de estudio GCP, evalúa claridad didáctica sin exigir bloques FinOps innecesarios.
7. **Chrome mínimo, idioma consistente e hitos verificables (10 pts):**
   - Una sola píldora de contexto (`Sección | Subtema`) arriba a la izquierda, color e icono del capítulo y pie mínimo (marca a la izquierda, número a la derecha). Marca como **FALLO** pestañas superiores, subpestañas al pie, rótulos de capítulo duplicados, pie descriptivo en portada y etiquetas estáticas con borde tipo *"objeto seleccionado"*. Verifica título en español + término oficial inglés en subtítulo o cuerpo y entregables y riesgos distintos por fase.
8. **Iconografía 2026, funciones cotidianas y gráficos planos (5 pts):**
   - Una sola familia por grupo: productos GCP con icono 2026 (core de 4 colores, categoría de 2 colores) + función cotidiana (3 a 5 palabras), conceptos con Material Symbols dibujados como vectores nativos. Los iconos legacy solo valen si salen de `legacy_semantic` y cubren todo el grupo de tarjetas. **FALLO** si se mezclan core y legacy en un mismo grupo, o si hay gráficos circulares o 3D.
9. **Ecosistema interactivo, capítulos, transiciones y numeración limpia (5 pts):**
   - Verifica botones navegables reales (`Ver R1 ▸`, `Ver R2 ▸`, `Ver R3 ▸`, `Ver R4–R6 ▸`, índice Q&A, `◂ Índice Q&A`, `◂ Cierre`), sin botón `Glosario`, secciones nativas, portadillas con el color del capítulo, transiciones Morph (Fade de portada a agenda, Push al anexo), animaciones sobrias (Zoom, Float In, Wipe) y número de lámina limpio. **FALLO** si aparece un "Volver" genérico (se rompe en PDF).
10. **Separación Escenario vs. Notas del orador (5 pts):**
   - El 100 % de las diapositivas tiene Notas con contexto, supuestos reales o pendientes de confirmar y respuestas técnicas fuera de pantalla.

## 2. Formato obligatorio del reporte QA

Entrega siempre:
1. **Resumen de veredicto:** puntaje `/100`, estado de meta-texto (`0` frases filtradas vs. hallazgos), estado de puntuación prohibida (`0` ocurrencias de `;`, `—`, `•`, `·`, `~`, `'`), filtro anti-alucinación y estado de organización/enlaces.
2. **Test secuencial de titulares:** lista exacta de títulos leídos en secuencia y corrección de cualquier titular genérico.
3. **Tabla de correcciones accionables:** `Lámina | Problema detectado | Qué mover a Notas / Respaldo | Texto o cambio exacto propuesto`.

## 3. Lista de verificación del linter UX (`scripts/ux_lint.py`, reglas R1 a R12)

Ejecuta `python scripts/ux_lint.py archivo.pptx` (o un `.json`, que se renderiza primero) y revisa estas reglas como checklist adicional. Cada una es un FALLO si no se cumple:

1. **R1 Capítulos:** capítulos, portadillas y agenda coinciden, sin numeración cruzada (*"CAPÍTULO 01"* junto a *"CAPÍTULO 2 DE 4"*).
2. **R2 Notas al pie:** cada término se define una sola vez, en la lámina donde aparece por primera vez (máx. 3 por lámina), y no existe lámina de glosario.
3. **R3 Siglas:** toda sigla se explica (nota al pie o tarjeta en el lugar) en la lámina donde aparece por primera vez o antes.
4. **R4 Densidad:** títulos de máx. 14 palabras, cuerpo de máx. 65 palabras en láminas principales y 85 en respaldos, máx. 4 tarjetas por fila.
5. **R5 Iconos:** sin mezcla no declarada de core y legacy en un grupo de tarjetas.
6. **R6 Enlaces:** los enlaces internos existen, sin "Volver" genérico ni saltos a la última lámina vista.
7. **R7 Datos:** payback o ROI exige la inversión inicial en pantalla y las columnas numéricas llevan cifras.
8. **R8 Contraste y tamaños:** contraste WCAG AA y tamaños mínimos de texto.
9. **R9 Créditos:** ninguna lámina muestra créditos; las notas del cierre listan exactamente las fuentes, sets de iconos, Material Symbols y fotos usados, y las notas de cada lámina con foto llevan su autor, licencia y fuente.
10. **R10 Animaciones:** cada efecto sobre una forma usa su propio grupo de animación, los pasos automáticos nunca esperan un clic y un quiz muestra todas las alternativas antes del primer clic y la marca de la respuesta solo después.
11. **R11 Una línea:** el texto que no se ajusta cabe en su caja, y la nota al pie cabe en 2 líneas sin tapar contenido.
12. **R12 Pasos de aprendizaje:** dos resaltados de código nunca se ven a la vez ni antes del primer clic, y cada paso de un flujo de eventos, árbol de decisión o código espera su propio clic en orden.

Avisos (no bloquean): **W1** desborde de texto y **W2** espacio en blanco insuficiente.
