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
> Necesito diseñar una presentación de **[N diapositivas, sin límite de 20: ej. 12 para comité o 24–35 para estudio/certificación GCP]** sobre **[tema en Google Cloud o caso general]** dirigida a **[audiencia: ej. estudiante cloud, equipo técnico o directivos]**.
>
> Ejecuta primero la **FASE 1 (Diagnóstico)** y la **FASE 2 (Plano narrativo en tabla)**:
> - Define la pregunta/tesis central y dónde se responde en el cierre circular.
> - Redacta cada titular en formato *Assertion-Evidence* (conclusión concreta, nunca títulos genéricos).
> - Asigna a cada lámina máximo **3 números ancla** con comparativa (*Antes vs. Después*) y especifica qué parámetros técnicos/SKUs van únicamente a Notas del orador.
> - Indica los IDs exactos de iconos 2026 (`core` / `category`) y Material Symbols para cada nodo visual.
>
> **Detente tras la tabla** y pídeme confirmación antes de generar el JSON final.

### Prompt 2: Exportar JSON estricto listo para PowerPoint (Fase 3)

> Aprobado el plano narrativo. Genera el documento JSON completo validando cada campo contra `ai/esquema-presentacion.json` y usando `ai/ejemplo-presentacion.json` como modelo:
> - No inventes IDs de iconos: verifica cada `icon_id` en `assets/icons/catalog.json` (solo Core y Category 2026).
> - Usa la paleta oficial HEX (`#4285F4`, `#34A853`, `#FBBC04`, `#EA4335`, `#1F1F1F`, `#F2F2F2`).
> - En todo texto visible de diapositiva respeta cero `;`, `—`, `•`, `·`, `~` y comillas simples `'` (usa siempre comillas dobles `"` y números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), evita neutralidad tibia, incluye casos operativos reales y nunca inventes datos, leyes ni fechas sin fuente verificada.
> - Rellena `speaker_notes` en el 100 % de las diapositivas (guion de 30 segundos, supuestos/fórmulas/SKUs y respuesta a 1 objeción esperada).
> - Añade la lámina final de créditos oficiales (`cloud.google.com/icons`, `Material Symbols`, `Roboto`) y el bloque de co-branding poniendo al cliente primero.

### Prompt 3: Diseñar arquitectura técnica de referencia GCP 2026

> Propón una diapositiva de arquitectura de referencia para **[caso de uso técnico en GCP]** siguiendo el **Cloud Architecture Center**:
> - Flujo estricto de izquierda a derecha en 4 bloques (`Origen/Usuario -> Red VPC/Borde -> Servidores y Apps -> Datos/IA y Seguridad`).
> - Asigna a cada contenedor el código HEX oficial de zona de `brand-tokens.json` (Red `#F3E8FD`, Servidores y Apps `#E8F0FE`, Datos `#E6F4EA`, Seguridad `#FCE8E6`).
> - Lista la relación exacta `Componente -> Tipo de icono (Core o Category) -> Etiqueta oficial en inglés debajo del icono -> Micro-justificación en 1 línea`.
> - Traslada subredes CIDR, puertos, políticas IAM y comandos `gcloud` a Notas del orador.

### Prompt 4: Revisión crítica y reescritura ejecutiva (QA)

> Revisa el borrador de presentación que te comparto aplicando la **regla de los 5 segundos** y el protocolo *Assertion-Evidence*:
> 1. Lista todos los titulares actuales seguidos y corrige cualquiera que sea genérico o vago.
> 2. Marca las láminas que tengan más de 3 números ancla, más de 5 viñetas cortas o párrafos largos.
> 3. Separa claramente qué texto queda en pantalla y qué texto pasa al Diccionario de **Notas del orador**.
> 4. Reemplaza cualquier referencia a iconos antiguos/legacy por su equivalente vigente en `assets/icons/catalog.json`.

---

## Opción C: Compilar con Gemini CLI + MCP (`mcp/server.py`)

Si conectaste el servidor MCP del repositorio (`docs/mcp-integraciones.md`), pide a Gemini CLI:

> Consulta `get_brand_tokens`, `lookup_gcp_icon`, `search_material_symbols`, `get_example_deck_json` (`ejemplo="estudio_gcp"` para modo modular sin tope de 20 o `"ejecutivo"`) y `list_repository_images` vía MCP para diseñar un deck completo sobre **[tema GCP o aprendizaje]**. Guarda el JSON validado en `dist/deck.json`, compila el PowerPoint con `python scripts/render_from_json.py --input dist/deck.json --output dist/mi-deck-gcp.pptx` y verifica el repositorio con `python scripts/validate_repo.py`.
