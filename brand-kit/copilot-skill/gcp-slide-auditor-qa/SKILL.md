---
name: gcp-slide-auditor-qa
description: Auditor estricto de calidad ejecutiva para presentaciones de Google Cloud (GCP). Detecta y purga meta-texto en pantalla, puntuación y signos prohibidos (";", "—", "•", "·", "~" para aproximaciones y comillas simples "'", exigiendo números exactos como "5 lecciones" y comillas dobles """), tono genérico de IA (neutralidad excesiva, falta de casos reales y datos o leyes inventadas), placeholders no solicitados, sobrecarga >3 cifras ancla, iconos legacy y enlaces rotos.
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
   - Leer únicamente los titulares del cuerpo principal (`01..YY`) debe narrar el 100 % de la historia sin depender de que tenga exactamente 12 o 20 láminas (20 es solo la plantilla base, NO un límite estricto); cero títulos genéricos (*"Agenda"*, *"Arquitectura"*, *"Costos"*, *"Seguridad"*).
6. **Legibilidad proyectada, contraste seguro y regla de los 5 segundos (10 pts):**
   - Verifica mínimos de tipografía para Teams/proyector: titulares `22–26 pt` (`30–34 pt` en portada), tarjetas `16–20 pt`, cuerpo **`>= 14 pt`** (FALLO si hay párrafos de `8–11 pt` en contenido), etiquetas `11–13 pt` y pie `10 pt`.
   - Verifica contraste: **FALLO CRÍTICO** si aparece amarillo `#FBBC04` como texto sobre blanco `#FFFFFF` o tarjetas negras `#1F1F1F` rompiendo equilibrio de serie. Exige alto espacio en blanco (`1` tema por lámina, diagramas visuales en lugar de cajas repetitivas, cero quiz con respuestas amontonadas y en Seguridad principal **4 pilares o torre de 4 capas**). Si es deck de estudio GCP, evalúa claridad didáctica y comparadores sin exigir bloques FinOps innecesarios.
7. **Navegación minimalista, idioma consistente e hitos verificables (10 pts):**
   - Marca como **FALLO** la navegación redundante (> 2 pistas, pestañas web duplicadas al pie, pie descriptivo en portada) y etiquetas estáticas con borde azul tipo *"objeto seleccionado"* (`MAPA DEL CURSO`, `MÓDULO 1 | ...`). Verifica regla única de idioma: **título en español + término oficial inglés en subtítulo o cuerpo**, y entregables/riesgos distintos por fase.
8. **Iconografía consistente 2026, funciones cotidianas y gráficos planos (5 pts):**
   - Una sola familia, peso y tamaño de icono por fila: productos GCP reales con `03_Icons_PNG/` + función cotidiana (`3–5 palabras`), conceptos genéricos con `Material Symbols` (`03_Icons_UI_SVG/`), cero iconos legacy de 2 tonos y cero gráficos circulares/3D.
9. **Ecosistema interactivo, capítulos, transiciones y numeración limpia (5 pts):**
   - Verifica botones navegables reales (`Respaldo ▸`, `ÍNDICE` -> `R1..Rn`, `◂ Volver al índice`, `Glosario`, `◂ Volver`), **secciones nativas**, portadillas limpias sin barras decorativas sueltas, indicador subrayado Morph (`!!Nav active`, `!!Sub active` sin texto duplicado), transiciones `Morph`/`Fade`, animaciones sobrias y numeración `XX / YY` limpia (cero pie descriptivo en portada).
10. **Separación Escenario vs. Notas del orador (5 pts):**
   - El 100 % de las diapositivas tiene Notas con contexto, supuestos reales o pendientes de confirmar y respuestas técnicas fuera de pantalla.

## 2. Formato obligatorio del reporte QA

Entrega siempre:
1. **Resumen de veredicto:** puntaje `/100`, estado de meta-texto (`0` frases filtradas vs. hallazgos), estado de puntuación prohibida (`0` ocurrencias de `;`, `—`, `•`, `·`, `~`, `'`), filtro anti-alucinación y estado de organización/enlaces.
2. **Test secuencial de titulares:** lista exacta de títulos leídos en secuencia y corrección de cualquier titular genérico.
3. **Tabla de correcciones accionables:** `Lámina | Problema detectado | Qué mover a Notas / Respaldo | Texto o cambio exacto propuesto`.
