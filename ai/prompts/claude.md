# Flujo y prompts completos para Claude (PowerPoint plugin, Projects y Claude Code)

Guía operativa para usar Claude como arquitecto narrativo en 4 fases y generar presentaciones reales `.pptx` válidas contra las reglas de Google Cloud 2026.

---

## Opción 0: Plugin de Claude para PowerPoint o adjunto único `.pptx` (sin `.zip`)

Si usas **Claude para PowerPoint** o cualquier chat donde **no se admiten archivos `.zip`**, descarga o abre directamente el activo único **`gcp-kit-completo-<ver>.pptx`** desde [**GitHub Releases**](https://github.com/SVN11X/gcp-pptx-template/releases) (o genera el local con `python scripts/build_all_in_one_pptx.py`).

Ese único PowerPoint contiene los **12 Slide Masters reales**, el tema XML de 12 colores, la escala tipográfica, zonas y conectores de arquitectura, degradados originales, gráfica y tabla FinOps editables, **todos los iconos GCP 2026**, los **242 Material Symbols vectoriales**, las **98 imágenes abiertas con su contexto** y las **24 láminas vivas** de la plantilla ejecutiva.

### Prompt listo para Claude para PowerPoint (usando `gcp-kit-completo-<ver>.pptx`)

> Trabaja directamente sobre este archivo `gcp-kit-completo.pptx` respetando todas sus reglas embebidas en la sección `Kit: Guía y Reglas`:
> 1. Usa únicamente sus **12 Slide Masters reales** (`M01_Cover_Dark` a `M12_Decision_Closure`), la paleta del tema (`theme1.xml`), la tipografía `Plus Jakarta Sans` (con `Roboto` de respaldo) y la píldora de contexto por capítulo.
> 2. Reutiliza los componentes nativos, la gráfica de columnas y tabla FinOps editables, los iconos PNG de `Kit: Iconos GCP 2026`, los símbolos vectoriales de `Kit: Material Symbols` y las imágenes de `Kit: Banco de Imágenes` (conservando sus créditos en Notas del orador).
> 3. Cumple titulares *Assertion-Evidence* (máx. 14 palabras), máx. 3 cifras ancla por lámina, cuerpo >= 12 pt, cero `;`, `—`, `•`, `·`, `~`, comillas simples `'` ni la palabra "cómputo", y pregunta primero si el deck lleva organización.
> 4. Diseña la presentación para: **[describe tu tema, audiencia y si es propuesta ejecutiva, arquitectura, FinOps o aprendizaje GCP]**.
> 5. Antes de guardar la versión final, **elimina todas las secciones `Kit: ...`** para entregar únicamente las láminas finales y la sección de créditos.

---

## Opción A: Configurar Claude Projects (uso sin código)

1. Crea un Proyecto nuevo en Claude.
2. En **Project Instructions**, pega el contenido completo de [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) (flujo interactivo de 4 fases) o [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md).
3. En **Project Knowledge**, adjunta estos 5 archivos clave del repositorio:
   - [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json) (paleta HEX, zonas de arquitectura y tipografías)
   - [`assets/icons/catalog.json`](../../assets/icons/catalog.json) (los 45 iconos oficiales GCP 2026: 19 Core + 26 Category, más el subconjunto aprobado `legacy_semantic`)
   - [`assets/icons/material-symbols/catalog.json`](../../assets/icons/material-symbols/catalog.json) (242 Material Symbols Outlined curados + guía de uso)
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

> Plano narrativo aprobado. Ahora genera **exclusivamente un JSON válido** en modo modular `laminas` que cumpla al 100 % con `ai/esquema-presentacion.json` v3. Usa `ai/ejemplo-plantilla-ejecutiva.json` como modelo ejecutivo o `ai/ejemplo-estudio-gcp.json` como modelo de aprendizaje:
> - `capitulos` es la única fuente de capítulos: la agenda y las portadillas se generan desde ahí. Estructura ejecutiva de 4 capítulos: Impacto, Arquitectura y Seguridad, FinOps y Alcance, Plan y Decisiones. Cada capítulo lleva `icono` (Material Symbol genérico elegido por su significado) y `color` opcional. La identidad del capítulo la dan las portadillas a color y la píldora de contexto.
> - Usa solo los tipos de lámina del esquema (`portada`, `agenda`, `portadilla_capitulo`, `kpi_heroe`, `arquitectura`, `antes_despues`, `tabla`, `capas`, `concepto_visual`, `caso_financiero`, `desglose_financiero`, `pilares`, `riesgos`, `tarjetas`, `repaso`, `hoja_de_ruta`, `cierre`, `indice_qa`, `matriz_responsabilidad`).
> - Titulares de máximo 14 palabras con 2 o 3 énfasis `[[azul]]` o `{{verde}}`, cuerpo de máximo 65 palabras (85 en respaldos) y máximo 4 tarjetas por fila.
> - Añade `respaldos` simétricos ("Ver R1 ▸"), respaldos con `anexo: true` y `codigo`, y enlaces "◂ Índice Q&A" y "◂ Cierre" (nunca "Volver"). Siglas y conceptos en inglés en `terminos` (primer nivel), explicados una sola vez como nota al pie en su primera aparición (máximo 3 por lámina, nunca en portada ni cierre), sin lámina de glosario ni botón `Glosario`.
> - Todo payback o ROI declara `inversion_inicial`. Las columnas numéricas llevan cifras o rangos reales.
> - Iconos: 2026 por defecto (`catalog.json`), `legacy_semantic` aprobado solo para grupos completos y sin mezclar con Core, y ids `"icono"` de `assets/icons/material-symbols/catalog.json` para conceptos y capítulos. Los iconos GCP se reservan para productos. Añade láminas `concepto_visual` con fotos registradas reales (o terminal `gcloud`), también en decks ejecutivos.
> - Incluye `notas` en cada lámina con Escenario y Diccionario (supuestos, SKUs y objeción probable).
> - Cumple cero `;`, `—`, `•`, `·`, `~` y comillas simples `'` en texto visible (usa siempre comillas dobles `"` y números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), sin la palabra "cómputo", postura técnica/comercial decidida sin neutralidad tibia, anclaje a casos operativos reales y cero cifras, fechas o normativas inventadas.
> - Mantén máximo 3 cifras ancla por lámina con comparativa explícita (*Antes vs. Después*).
> - Para estudio de GCP usa `"modo_uso": "aprendizaje_gcp"` con `transiciones.revelado: "clic"`, `icono` en cada capítulo (y `color` opcional), `concepto_visual` (foto registrada o terminal `gcloud`, `pasos` por clic y `hallazgo`) y láminas `repaso`.
> - Antes de entregar ejecuta `python scripts/ux_lint.py` sobre el JSON y corrige todos los errores.

### Prompt 3: Enfoque FinOps & Business Case (CFO / Compras)

> Genera la sección económica del deck aplicando el marco **Dato -> Significado -> Impacto**:
> - Compara TCO actual vs. escenario optimizado en Google Cloud evaluando CUDs a 1/3 años, `Cloud Run` scale-to-zero, `BigQuery` Editions/particionamiento y `Cloud Storage` Autoclass.
> - Usa `caso_financiero` con `actual`, `propuesta`, `inversion_inicial` obligatoria (el payback se calcula como inversión inicial / ahorro mensual), 3 `palancas` y 3 números ancla (`ahorro %`, `ahorro USD/mes`, `meses de payback`). Detalla en `desglose_financiero` (respaldo) con cifras o rangos reales.
> - Traslada todos los SKUs, precios unitarios y sensibilidad financiera exclusivamente a `notas`.

### Prompt 4: Auditar un guion o presentación existente (Fase 4 QA)

> Actúa como revisor estricto de calidad ejecutiva y audita el siguiente texto/guion de diapositivas:
> 1. Evalúa el test secuencial leyendo únicamente los titulares y reescribe cualquier título genérico al formato *Assertion-Evidence*.
> 2. Detecta violaciones a la regla de los 5 segundos (> 5 viñetas, > 12 palabras por viñeta o exceso de números ancla).
> 3. Indica qué contenido técnico o fórmulas deben moverse a Notas del orador y marca cualquier icono o gráfico incompatible con el estándar GCP 2026 (iconos legacy fuera de `legacy_semantic`, mezcla de Core con legacy en un grupo, gráficos circulares/3D).
> 4. Comprueba titulares de más de 14 palabras, cuerpo de más de 65 palabras (85 en respaldos), más de 4 tarjetas por fila, más de 3 términos nuevos por lámina o términos que nunca aparecen, botones "Volver" y paybacks sin `inversión inicial`.
>
> **[Pega aquí tu guion o contenido por lámina]**

---

## Opción C: Flujo automatizado en Claude Code (compilar `.pptx` y validar)

> Lee `ai/instrucciones-sistema.md`, `ai/prompt-arquitecto-narrativo.md`, `ai/esquema-presentacion.json` (v3), `ai/ejemplo-plantilla-ejecutiva.json` (modelo ejecutivo de 24 láminas) y `ai/ejemplo-estudio-gcp.json` (modelo de aprendizaje de 28 láminas).
> 1. Completa la FASE 1 y FASE 2 para **[caso de uso, aprendizaje/certificación GCP o tema abierto]** definiendo la cantidad exacta de láminas que requiera el tema (6 a 40+, sin límite) y espera mi confirmación sobre la tabla del guion.
> 2. Una vez confirmada, guarda el JSON en `dist/deck.json` usando el array modular `laminas` y `capitulos` como única fuente de agenda y portadillas, con IDs reales de `assets/icons/catalog.json` y `assets/icons/material-symbols/catalog.json`.
> 3. Ejecuta `python scripts/ux_lint.py dist/deck.json` y corrige cada error (capítulos, notas al pie, densidad, iconos, enlaces, payback sin `inversion_inicial`, contraste y créditos) hasta que no quede ninguno.
> 4. Compila con `python scripts/render_from_json.py --input dist/deck.json --output dist/presentacion-gcp.pptx` (añade `--tipografia roboto` si falta Plus Jakarta Sans).
> 5. Ejecuta `python scripts/validate_repo.py` y corrige cualquier error antes de entregarme el `.pptx`. No modifiques `scripts/` ni `templates/` para resolver un deck concreto.
