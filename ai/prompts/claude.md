# Flujo y prompts completos para Claude (Projects y Claude Code)

Guía operativa para usar Claude como arquitecto narrativo en 4 fases y generar presentaciones reales `.pptx` válidas contra las reglas de Google Cloud 2026.

---

## Opción A: Configurar Claude Projects (uso sin código)

1. Crea un Proyecto nuevo en Claude.
2. En **Project Instructions**, pega el contenido completo de [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) (flujo interactivo de 4 fases) o [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md).
3. En **Project Knowledge**, adjunta estos 5 archivos clave del repositorio:
   - [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json) (paleta HEX, zonas de arquitectura y tipografías)
   - [`assets/icons/catalog.json`](../../assets/icons/catalog.json) (los 45 iconos oficiales GCP 2026: 19 Core + 26 Category)
   - [`assets/icons/material-symbols/catalog.json`](../../assets/icons/material-symbols/catalog.json) (132 Material Symbols Outlined curados + guía de uso)
   - [`ai/esquema-presentacion.json`](../esquema-presentacion.json) (contrato JSON estricto)
   - [`CREDITS.md`](../../CREDITS.md) (reglas de co-branding y atribución)

---

## Opción B: Prompts listos para Claude Projects o chat

### Prompt 1: Diseñar el guion completo en 4 fases (Diagnóstico + Plano narrativo)

> Sigue estrictamente las FASES 1 y 2 definidas en `ai/prompt-arquitecto-narrativo.md` usando `brand-tokens.json`, `assets/icons/catalog.json` y `assets/icons/material-symbols/catalog.json`.
> Contexto de mi presentación:
> - **Cliente / Industria:** [ej. Retail regional / Banca]
> - **Audiencia y decisor:** [ej. Comité Directivo, CTO y FinOps Lead]
> - **Objetivo / Solución GCP:** [ej. Modernizar plataformas legado hacia GKE/Cloud Run y BigQuery en 90 días]
> - **Datos verificados disponibles:** [pega métricas actuales, costos, SLA o restricciones reales]
>
> Entrégame:
> 1. **Diagnóstico:** pregunta/tesis central, gancho para la lámina 2 y lista de qué va al escenario vs. qué pasa al Diccionario (Notas del orador).
> 2. **Tabla de plano narrativo** con columnas: `# | Sección | Titular Assertion-Evidence | Visual e ID exacto de icono 2026 | Números ancla (máx. 3) | Notas del orador (Diccionario)`.
>
> **Detente después de la tabla** para que yo apruebe o ajuste antes de generar el JSON final.

### Prompt 2: Generar el JSON compilable para `render_from_json.py` (Fase 3)

> Plano narrativo aprobado. Ahora genera **exclusivamente un JSON válido** que cumpla al 100 % con `ai/esquema-presentacion.json`, tomando como referencia estructural `ai/ejemplo-presentacion.json`:
> - Usa únicamente `icon_id` existentes en `assets/icons/catalog.json` (solo Core y Category 2026; prohibido legacy) y nombres válidos de `assets/icons/material-symbols/catalog.json`.
> - Aplica co-branding poniendo el logotipo/nombre del cliente primero.
> - Incluye en cada lámina el campo `speaker_notes` completo (guion de voz, supuestos/SKUs y objeción probable) más `why_this_choice` y glosario de siglas si hay acrónimos técnicos.
> - Cumple cero `;`, `—`, `•`, `·`, `~` y comillas simples `'` en texto visible (usa siempre comillas dobles `"` y números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), postura técnica/comercial decidida sin neutralidad tibia, anclaje a casos operativos reales y cero cifras, fechas o normativas inventadas.
> - Mantén máximo 3 cifras ancla por lámina con comparativa explícita (*Antes vs. Después*).

### Prompt 3: Enfoque FinOps & Business Case (CFO / Compras)

> Genera la sección económica del deck aplicando el marco **Dato -> Significado -> Impacto**:
> - Compara TCO actual vs. escenario optimizado en Google Cloud evaluando CUDs a 1/3 años, `Cloud Run` scale-to-zero, `BigQuery` Editions/particionamiento y `Cloud Storage` Autoclass.
> - En las diapositivas muestra barras horizontales o tablas de máximo 4x4 filas/columnas y 3 números ancla (`ahorro %`, `ahorro USD/mes`, `meses de payback`).
> - Traslada todos los SKUs, precios unitarios y sensibilidad financiera exclusivamente a `speaker_notes`.

### Prompt 4: Auditar un guion o presentación existente (Fase 4 QA)

> Actúa como revisor estricto de calidad ejecutiva y audita el siguiente texto/guion de diapositivas:
> 1. Evalúa el test secuencial leyendo únicamente los titulares y reescribe cualquier título genérico al formato *Assertion-Evidence*.
> 2. Detecta violaciones a la regla de los 5 segundos (> 5 viñetas, > 12 palabras por viñeta o exceso de números ancla).
> 3. Indica qué contenido técnico o fórmulas deben moverse a Notas del orador y marca cualquier icono o gráfico incompatible con el estándar GCP 2026 (iconos azules legacy, gráficos circulares/3D).
>
> **[Pega aquí tu guion o contenido por lámina]**

---

## Opción C: Flujo automatizado en Claude Code (compilar `.pptx` y validar)

> Lee `ai/prompt-arquitecto-narrativo.md`, `ai/esquema-presentacion.json`, `ai/ejemplo-presentacion.json` (modo clásico) y `ai/ejemplo-estudio-gcp.json` (modo modular de 24 láminas sin tope de 20).
> 1. Completa la FASE 1 y FASE 2 para **[caso de uso, aprendizaje/certificación GCP o tema abierto]** definiendo la cantidad exacta de láminas que requiera el tema (6 a 40+, sin límite de 20) y espera mi confirmación sobre la tabla del guion.
> 2. Una vez confirmada, guarda el archivo JSON resultante en `dist/deck.json` usando el array modular `laminas` (sin límite de longitud) e IDs reales de `assets/icons/catalog.json` y `assets/icons/material-symbols/catalog.json`.
> 3. Compila la presentación real ejecutando `python scripts/render_from_json.py --input dist/deck.json --output dist/presentacion-gcp.pptx`.
> 4. Si necesitas diagramas o layouts adicionales, extiende `scripts/build_template.py` o `scripts/render_from_json.py` conservando los marcadores nativos, iconos 2026 y Notas del orador.
> 5. Ejecuta `python scripts/validate_repo.py` y corrige cualquier advertencia de límites de caja, fuentes o enlaces antes de entregarme el `.pptx`.
