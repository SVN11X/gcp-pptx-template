# Flujo y prompts completos para Gemini (Gems y Gemini CLI)

Guía práctica para configurar un **Gem dedicado en Gemini** o trabajar con **Gemini CLI + servidor MCP** generando presentaciones Google Cloud 2026 válidas desde el primer intento.

---

## Opción A: Crear un Gem dedicado en Gemini (recomendado)

1. Abre Gemini -> **Explore Gems -> New Gem**.
2. En **Instructions**, pega [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) (si quieres trabajo guiado en 4 fases) o [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md) (si prefieres generación directa).
3. En **Knowledge** (Archivos de conocimiento), adjunta:
   - [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json)
   - [`assets/icons/catalog.json`](../../assets/icons/catalog.json)
   - [`assets/icons/material-symbols/catalog.json`](../../assets/icons/material-symbols/catalog.json)
   - [`ai/esquema-presentacion.json`](../esquema-presentacion.json)
   - [`CREDITS.md`](../../CREDITS.md)

---

## Opción B: Prompts listos para Gemini

### Prompt 1: Flujo guiado en 4 fases (Diagnóstico + Plano narrativo)

> Usa los archivos adjuntos (`prompt-arquitecto-narrativo.md`, `brand-tokens.json`, `catalog.json` y `material-symbols/catalog.json`) y respeta la **regla crítica de organización opcional** (pregunta primero si lleva logotipo/organización o versión neutra) más **cero meta-texto en pantalla**.
> Necesito diseñar una presentación de **[N diapositivas, sin límite: ej. 24 para comité (4 capítulos) o 28–35 para estudio/certificación GCP]** sobre **[tema en Google Cloud o caso general]** dirigida a **[audiencia: ej. estudiante cloud, equipo técnico o directivos]**.
>
> Ejecuta primero la **FASE 1 (Diagnóstico)** y la **FASE 2 (Plano narrativo en tabla)**:
> - Define la pregunta/tesis central y dónde se responde en el cierre circular.
> - Redacta cada titular en formato *Assertion-Evidence* (conclusión concreta, máximo 14 palabras, nunca títulos genéricos).
> - Organiza el relato en los 4 capítulos ejecutivos Impacto, Arquitectura y Seguridad, FinOps y Alcance, Plan y Decisiones (o capítulos de estudio si usas `aprendizaje_gcp`).
> - Asigna a cada lámina máximo **3 números ancla** con comparativa (*Antes vs. Después*) y especifica qué parámetros técnicos/SKUs van únicamente a Notas del orador.
> - Indica los IDs exactos de iconos 2026 (`core` / `category`) y Material Symbols para cada nodo visual.
>
> **Detente tras la tabla** y pídeme confirmación antes de generar el JSON final.

### Prompt 2: Exportar JSON estricto listo para PowerPoint (Fase 3)

> Aprobado el plano narrativo. Genera el documento JSON completo en modo modular `laminas`, validando cada campo contra `ai/esquema-presentacion.json` v3 y usando `ai/ejemplo-plantilla-ejecutiva.json` (ejecutivo) o `ai/ejemplo-estudio-gcp.json` (aprendizaje) como modelo:
> - `capitulos` es la única fuente de agenda y portadillas. Usa solo los tipos de lámina del esquema (`portada`, `agenda`, `portadilla_capitulo`, `kpi_heroe`, `arquitectura`, `antes_despues`, `tabla`, `capas`, `concepto_visual`, `caso_financiero`, `desglose_financiero`, `pilares`, `riesgos`, `tarjetas`, `repaso`, `hoja_de_ruta`, `cierre`, `indice_qa`, `matriz_responsabilidad`).
> - Titular de máximo 14 palabras con 2 o 3 énfasis `[[azul]]` o `{{verde}}`, cuerpo de máximo 65 palabras (85 en respaldos) y máximo 4 tarjetas por fila.
> - Respaldos `anexo: true` con `codigo`, atajos simétricos `respaldos` ("Ver R1 ▸"), enlaces "◂ Índice Q&A" y "◂ Cierre" (nunca "Volver") y siglas y conceptos en inglés en `terminos` (primer nivel), explicados una sola vez como nota al pie en su primera aparición (máximo 3 por lámina, nunca en portada ni cierre), sin lámina de glosario ni botón `Glosario`.
> - Todo payback o ROI declara `inversion_inicial`. Las columnas numéricas llevan cifras o rangos reales.
> - No inventes IDs de iconos: verifica cada `icon_id` en `assets/icons/catalog.json` (Core y Category 2026, `legacy_semantic` aprobado solo para grupos completos sin mezclar con Core) y cada `"icono"` en `assets/icons/material-symbols/catalog.json`. Los iconos GCP se reservan para productos. La identidad de cada capítulo la dan las portadillas a color y la píldora de contexto. Añade láminas `concepto_visual` con fotos registradas reales (o terminal `gcloud`), también en decks ejecutivos.
> - Usa la paleta oficial HEX (`#4285F4`, `#34A853`, `#FBBC04`, `#EA4335`, `#202124`, `#F8F9FA`). Texto pequeño con `#1A73E8`, `#188038`, `#9A6700` o `#C5221F`, y nunca amarillo `#FBBC04` sobre blanco.
> - En todo texto visible de diapositiva respeta cero `;`, `—`, `•`, `·`, `~` y comillas simples `'` (usa siempre comillas dobles `"` y números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), sin la palabra "cómputo", evita neutralidad tibia, incluye casos operativos reales y nunca inventes datos, leyes ni fechas sin fuente verificada.
> - Rellena `notas` en el 100 % de las láminas con Escenario y Diccionario (guion de 30 segundos, supuestos/fórmulas/SKUs y respuesta a 1 objeción esperada).
> - Para estudio usa `"modo_uso": "aprendizaje_gcp"`, `transiciones.revelado: "clic"`, `icono` en cada capítulo (Material Symbol genérico elegido por su significado, `color` opcional), `concepto_visual` (foto registrada o terminal `gcloud`, `pasos` por clic y `hallazgo`) y láminas `repaso`.
> - Los créditos no van en las láminas: se generan en las notas del orador y en `CREDITS.md`. Pon al cliente primero si hay co-branding.
> - Guarda el JSON y ejecuta `python scripts/ux_lint.py` sobre él. Corrige todos los errores antes de entregar.

### Prompt 3: Diseñar arquitectura técnica de referencia GCP 2026

> Propón una diapositiva de arquitectura de referencia para **[caso de uso técnico en GCP]** siguiendo el **Cloud Architecture Center**:
> - Flujo estricto de izquierda a derecha en 4 bloques (`Origen/Usuario -> Red VPC/Borde -> Servidores y Apps -> Datos/IA y Seguridad`).
> - Usa el tipo `arquitectura` (master M05_Architecture_Flow, 3 columnas con flechas e iconos oficiales) o `capas` (M07_Layered_Stack_Detail), con zonas oficiales de `brand-tokens.json` (Red `#F3E8FD`, Servidores y Apps `#E8F0FE`, Datos `#E6F4EA`, Seguridad `#FCE8E6`).
> - Lista la relación exacta `Componente -> Tipo de icono (Core o Category) -> Etiqueta oficial en inglés debajo del icono -> Micro-justificación en 1 línea`.
> - Traslada subredes CIDR, puertos, políticas IAM y comandos `gcloud` a Notas del orador.

### Prompt 4: Revisión crítica y reescritura ejecutiva (QA)

> Revisa el borrador de presentación que te comparto aplicando la **regla de los 5 segundos** y el protocolo *Assertion-Evidence*:
> 1. Lista todos los titulares actuales seguidos y corrige cualquiera que sea genérico o vago.
> 2. Marca las láminas que tengan más de 3 números ancla, titulares de más de 14 palabras, cuerpo de más de 65 palabras (85 en respaldos), más de 4 tarjetas por fila o párrafos largos.
> 3. Separa claramente qué texto queda en pantalla y qué texto pasa al Diccionario de **Notas del orador**.
> 4. Reemplaza cualquier icono legacy fuera de `legacy_semantic` por su equivalente vigente en `assets/icons/catalog.json`, y no mezcles Core con legacy en un mismo grupo.
5. Revisa que no haya botones "Volver", más de 3 términos nuevos por lámina o términos que nunca aparecen, ni paybacks sin `inversion_inicial`.

---

## Opción C: Compilar con Gemini CLI + MCP (`mcp/server.py`)

Si conectaste el servidor MCP del repositorio (`docs/mcp-integraciones.md`), pide a Gemini CLI:

> Consulta `get_brand_tokens`, `lookup_gcp_icon`, `search_material_symbols`, `get_example_deck_json` (`ejemplo="estudio_gcp"` para modo aprendizaje de 28 láminas o `"ejecutivo"`) y `list_repository_images` vía MCP para diseñar un deck completo sobre **[tema GCP o aprendizaje]**. Guarda el JSON modular `laminas` en `dist/deck.json`, ejecuta `python scripts/ux_lint.py dist/deck.json` y corrige todos los errores, compila el PowerPoint con `python scripts/render_from_json.py --input dist/deck.json --output dist/mi-deck-gcp.pptx` y verifica el repositorio con `python scripts/validate_repo.py`.
