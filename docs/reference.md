# Plantilla PowerPoint y Brand Kit para Google Cloud (Edición 2026)

Repositorio dual —diseñado tanto para **personas en PowerPoint** como para **herramientas de IA** (**Microsoft Copilot**, **Gemini**, **Claude**, **ChatGPT** y **MCP**)— para crear presentaciones ejecutivas y técnicas sobre **Google Cloud (GCP)** con el sistema visual **Google Cloud Executive** (12 masters, tipografía Plus Jakarta Sans, degradados originales y contraste WCAG AA), metodología *Assertion-Evidence* y el sistema oficial de iconos vigente (2026).

> **Aviso de marca y créditos:** Este repositorio es una plantilla comunitaria independiente y **no es un producto oficial ni cuenta con respaldo de Google LLC**. Google Cloud, BigQuery, Vertex AI, Cloud Run, GKE y los logotipos relacionados son marcas de Google LLC. Conserva las atribuciones descritas en [`CREDITS.md`](../CREDITS.md).

---

## Descarga directa por perfil (GitHub Releases)

Descarga únicamente el archivo que necesitas en [**GitHub Releases**](https://github.com/SVN11X/gcp-pptx-template/releases):

| Archivo en Releases | Para quién es | Qué incluye exactamente |
| :--- | :--- | :--- |
| **`gcp-kit-completo-<ver>.pptx`** | **Claude para PowerPoint**, plugins y chats que **no admiten `.zip`** | **Todo el kit en un solo `.pptx`**: 12 Slide Masters reales (`M01_Cover_Dark` a `M12_Decision_Closure`), tema de 12 colores, tipografía y escala, zonas y conectores, degradados, gráfica de columnas y tabla FinOps editables, **19 iconos Core + 26 Categoría + 8 Legacy aprobados + 3 comunidad SVG Repo**, **Material Symbols vectoriales recoloreables**, **imágenes con contexto** y las **24 láminas vivas** de la plantilla. |
| **`gcp-copilot-brand-kit-<ver>.zip`** | Microsoft Copilot Brand Kit y PowerPoint Copilot | **1 plantilla unificada** (`plantilla-gcp-2026.pptx`, 12 masters M01 a M12 y 24 láminas de ejemplo sin tope de láminas), **imágenes**, **45 iconos PNG 2026**, **Material Symbols SVG**, **12 fuentes `.ttf` estáticas** (`Plus Jakarta Sans` + `Roboto` + `Roboto Mono`), **6 Skills `.zip`** (incl. aprendizaje GCP y guía visual), manual PDF y `README.md`. |
| **`gcp-pptx-humano-<ver>.zip`** | Editores directos en PowerPoint | `plantilla-gcp-2026.pptx` + `.potx` (12 masters reales M01 a M12, plantilla de 24 láminas ampliable de 6 a 40+, secciones nativas, *Morph* y animaciones), fuentes `.ttf` listas para instalar, **45 iconos 2026 + 3 SVG Repo**, **Material Symbols**, **fotos con guía *Cuándo usar*** y catálogos con descripción y uso (`catalogo-iconos-2026.md` + `catalogo-iconos-legacy.md`). |
| **`gcp-material-symbols-completo-<ver>.zip`** | Diseñadores / bancos completos de UI | Todos los **4,300+ iconos Material Symbols Outlined (48px SVG)** con licencia Apache 2.0 y guía de uso por dominio. |
| **`gcp-ia-pack-gemini-claude-<ver>.zip`** | Gemini, Claude y ChatGPT | Protocolo narrativo en 4 fases, esquema JSON modular sin límite de láminas (`ai/ejemplo-plantilla-ejecutiva.json` de 24 láminas + `ai/ejemplo-estudio-gcp.json`), purga de meta-texto, prompts ampliados, compilador `.json -> .pptx`, linter `scripts/ux_lint.py` y catálogos completos con descripción y uso de iconos. |
| **`gcp-mcp-server-<ver>.zip`** | Claude Desktop/Code, Copilot, Cursor, Gemini CLI | Servidor MCP Python stdio (`mcp/server.py`, 9 tools incl. búsqueda con descripción/uso de iconos 2026, SVG Repo y 216 legacy + directorio oficial GCP), ejemplo `.mcp.json`, catálogos e índice completo de 4,304 símbolos. |
| **`gcp-icons-legacy-opcional-<ver>.zip`** | Solo diagramas heredados | 216 iconos antiguos de 2 tonos azul (**deprecados desde 2026**, incl. `tensorflow_enterprise` / `transfer_appliance`) y su catálogo descriptivo [`docs/catalogo-iconos-legacy.md`](catalogo-iconos-legacy.md) con reemplazo 2026. |

---

## 1. Configuración paso a paso en Microsoft Copilot Brand Kit

Microsoft 365 Copilot **no** lee repositorios de GitHub ni carpetas locales por enlace. Todo se carga una sola vez en las **8 tarjetas** de `https://m365.cloud.microsoft/create/brandkit`.

> **Kit Personal vs. Kit Oficial:** si tu cuenta no pertenece al grupo corporativo de *Brand Managers*, puedes crear, compartir (**Share**) y publicar (**Publish**) tu Brand Kit como **Personal** sin permisos de administrador TI ni PowerShell.

### Mapa 1 a 1 con las 8 tarjetas de `Overview` (`Ctrl+A` seguro)

Las subcarpetas de [`brand-kit/copilot-upload/`](../brand-kit/copilot-upload) vienen separadas y limpias **sin archivos `.md`, `.txt` ni `.json` mezclados** para que puedas usar **`Ctrl+A`** sin errores:

| Tarjeta en Copilot | Qué carpeta o archivo subir | Contenido exacto y regla clave |
| :--- | :--- | :--- |
| **1. Templates** | `brand-kit/copilot-upload/01_Templates/` | **1 plantilla unificada:** [`plantilla-gcp-2026.pptx`](../brand-kit/copilot-upload/01_Templates/plantilla-gcp-2026.pptx) (12 masters reales M01 a M12 en **Inicio -> Nueva diapositiva** y 24 láminas de ejemplo, sin límite estricto: puedes reducir a 6 o ampliar a 40+ para estudio GCP, propuestas o temas abiertos; trae capítulos, *Morph*/*Fade*, animaciones y secciones nativas). Borra versiones previas si ves duplicados. |
| **2. Images** | `brand-kit/copilot-upload/02_Images/` (`Ctrl+A`) | **34 imágenes 16:9** (`< 1.3 MB`): 4 fondos editoriales (`bg-*.png`), **las 3 fotos GCP (`ref-*.jpg`)** y **27 fotos abiertas** (centros de datos verdes/solar/eólico, Google TPU v3/v4, mapas globales, modelos IaaS/PaaS/SaaS, fibra óptica, racks, IA y equipos DevOps). |
| **3. Icons** | `brand-kit/copilot-upload/03_Icons_PNG/` (`Ctrl+A`) | **45 iconos PNG oficiales GCP 2026** (`19` `core-*` + `26` `category-*`). *(Opcional UI: `03_Icons_UI_SVG/` trae **155 Material Symbols UI SVG** curados con `fill="#5F6368"` inline; Copilot limita a 4,000 activos por kit, por eso los 4,300+ completos van aparte en Releases).* |
| **4. Logos** | Logotipo propio (`.png` transparente, `< 10 MB`) | **Opcional:** súbelo únicamente si tu presentación lleva marca corporativa. Si prefieres plantilla neutra, déjalo vacío. Nunca subas el símbolo aislado de Google Cloud aquí. |
| **5. Colors** | Ingreso manual de los 12 colores (`Color name` + `Código HEX`) | Pega cada `Color name` y `Hex code` de la tabla de abajo (paleta ejecutiva v3, idéntica a `powerpoint_theme_colors` en `brand-kit/brand-tokens.json`). |
| **6. Fonts** | `brand-kit/copilot-upload/05_Fonts/` (`Ctrl+A`) | **12 archivos `.ttf` estáticos ya descargados** (4 `Plus Jakarta Sans` Regular/Medium/SemiBold/Bold + 5 `Roboto` Regular/Medium/Bold/Italic/BoldItalic + 3 `Roboto Mono` Regular/Medium/Bold). Verificados sin tabla `fvar`. **Nunca subas `VariableFont`.** |
| **7. Brand voice** | Copiar y pegar el bloque en texto plano | Usa el bloque exacto de abajo (sin Markdown). |
| **8. Plugins -> Skills** | `brand-kit/copilot-upload/07_Skills/` | **6 Skills nativas `.zip`** listas para subir una a una: `gcp-executive-decks.zip`, `gcp-learning-study-decks.zip`, `gcp-architecture-review.zip`, `gcp-finops-business-case.zip`, `gcp-slide-auditor-qa.zip` y `gcp-visual-assets-guide.zip`. |

### Paleta para pegar en **5. Colors** (`Color name` + `Código HEX`)

Los 12 colores del tema se cargan en Copilot Brand Kit con **`Color name`** y **`Hex code`**. Colores extra del sistema: `#F1F3F4` (situación actual o descartado) y `#FF7AF5` (inicio del degradado cálido). Contraste WCAG AA: `#4285F4` y `#34A853` solo para texto grande (18 pt o más, o 14 pt en negrita). El texto pequeño usa `#1A73E8` (azul), `#188038` (verde), `#9A6700` (ámbar) y `#C5221F` (rojo). Nunca texto `#FBBC04` sobre blanco.

| Color name | Código HEX | Referencia y uso en presentaciones GCP |
| :--- | :--- | :--- |
| `Fondo claro 1` | `#FFFFFF` | Blanco puro (fondo de contenido y separadores) |
| `Texto oscuro 1` | `#202124` | Carbón Google (texto principal y fondo de portada oscura) |
| `Fondo claro 2` | `#F8F9FA` | Gris arquitectura (zonas de arquitectura y paneles suaves) |
| `Texto oscuro 2` | `#5F6368` | Gris secundario (texto secundario, evidencia y pie de página) |
| `Acento 1 (Primario)` | `#4285F4` | Google Blue (acento primario, capas activas y serie 1) |
| `Acento 2 (Éxito / Datos)` | `#34A853` | Google Green (KPIs positivos, validado y serie 2) |
| `Acento 3 (Alerta / Foco)` | `#FBBC04` | Google Yellow (fases y alertas, nunca como texto sobre blanco) |
| `Acento 4 (Crítico)` | `#EA4335` | Google Red (acento puntual de riesgo) |
| `Acento 5 (Neutro UI)` | `#DADCE0` | Gris borde (bordes finos de 1 pt y líneas punteadas) |
| `Acento 6 (Soporte)` | `#8AB4F8` | Azul claro degradado (final del degradado azul y énfasis sobre fondo oscuro) |
| `Hipervínculo` | `#1A73E8` | Azul enlace (enlaces y texto azul pequeño con contraste AA) |
| `Hipervínculo visitado` | `#5F6368` | Gris secundario (referencias secundarias) |

Referencia ampliada (incluyendo fondos de zonas de diagramas): [`brand-kit/01-colores.md`](../brand-kit/01-colores.md).

### Texto plano para pegar en **7. Brand voice**

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Organización opcional (preguntar primero): nunca incluyas nombres de organización ni placeholders tipo "[Tu Organización]" sin confirmación previa del usuario.
- Cero meta-texto en pantalla: nunca imprimas reglas de metodología ("Regla de 3 Números Ancla", "viven en Notas del orador") ni etiquetas de librería ("Core 4 colores") sobre las láminas.
- Puntuación estricta en diapositivas: nunca uses ";", "—", "•", "·", "~" ni comillas simples (') en el contenido visible. Usa siempre comillas dobles ("), números exactos ("5 lecciones", nunca "~5 lecciones") y separa ideas con párrafos cortos, listas numeradas o tarjetas limpias.
- Lenguaje claro sin tecnicismos confusos: jamás uses la palabra "cómputo"; reemplázala por "servidores", "procesamiento" o "ejecución de aplicaciones" (manteniendo el nombre oficial Compute Engine).
- Criterio claro y casos reales: evita la neutralidad excesiva de "enciclopedia amable". Toma postura técnica y comercial fundamentada y usa ejemplos concretos de operación real en lugar de ejemplos genéricos.
- Cero alucinaciones o datos inventados: nunca inventes cifras, fechas, leyes, normativas, SLAs ni biografías. Si falta un dato verificado, indícalo como pendiente de confirmar.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 puntos cortos (hasta 12 palabras por punto).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real). SKUs y fórmulas van únicamente a Notas del orador.
- Terminología oficial: mantén en inglés Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub y Secret Manager.
- Extensión flexible (24 láminas NO es límite): usa la plantilla como base modular adaptable desde 6 hasta 40+ diapositivas con 12 masters (M01 a M12) para propuestas, estudio/aprendizaje GCP, certificaciones o temas abiertos definidos por el usuario.
- Legibilidad proyectada y contraste: cuerpo de 13 a 14 pt (nunca menos de 12 pt), titular de acción de 26 a 30 pt con 2 o 3 palabras clave en azul o verde, portada de 52 a 60 pt y pie de 9 a 10 pt. Contraste WCAG AA: prohibido texto amarillo #FBBC04 sobre blanco #FFFFFF. Una sola píldora de contexto arriba a la izquierda (nombre e icono del capítulo), términos explicados una sola vez en notas al pie y diagramas visuales (1 tema por lámina).
- Evita siempre: adjetivos vacíos ("revolucionario", "disruptivo", "sin fricciones") y signos de exclamación.
```

### Publicar y activar en PowerPoint

1. Haz clic en **Publish** arriba a la derecha en tu Brand Kit.
2. En **PowerPoint**, abre el panel de **Copilot**:
   - Pulsa **`+` -> Select brand** y elige tu Brand Kit **GCP**.
   - Pulsa **`+` -> Choose skills** y activa las Skills según tu uso (por ejemplo **`gcp-learning-study-decks`** para estudiar GCP o **`gcp-executive-decks`** + **`gcp-visual-assets-guide`**).
3. Copia cualquiera de los 7 prompts listos de [`ai/prompts/copilot-powerpoint.md`](../ai/prompts/copilot-powerpoint.md).

### Solución rápida a fallos en Copilot Brand Kit

| Error al cargar | Causa frecuente | Solución exacta |
| :--- | :--- | :--- |
| Falla al subir con `Ctrl+A` en **Images** o **Icons** | Entró un `.md` o `.json` | Selecciona únicamente dentro de `02_Images/` (`34`) o `03_Icons_PNG/` (`45`). |
| Falla **Icons** con `.svg` de producto GCP | Illustrator usa `<style>` rechazado por la carga web | Usa `03_Icons_PNG/` (**45 PNG**). Si quieres UI SVGs, usa `03_Icons_UI_SVG/` (**155 SVG** con `fill="#5F6368"` inline). |
| Falla **Fonts** (`FontFamilyNameValidation`) | Archivo `VariableFont` con tabla `fvar` | Sube únicamente los 12 `.ttf` estáticos en `05_Fonts/`, o elige `Roboto` / `Aptos` integrado. |
| Copilot muestra `2 templates` | Quedó una versión previa | Deja solo `01_Templates/plantilla-gcp-2026.pptx`. |
| Falla al subir `.md` en **Skills** | Copilot exige ZIP con `<nombre>/SKILL.md` | Sube los 6 archivos `.zip` dentro de `07_Skills/`. |

---

## 2. Uso directo en PowerPoint (personas)

1. **Instala las fuentes ya incluidas:** abre [`assets/fonts/plus-jakarta-sans/`](../assets/fonts/plus-jakarta-sans), [`assets/fonts/roboto/`](../assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](../assets/fonts/roboto-mono), selecciona todos los `.ttf`, clic derecho -> **Instalar**.
2. **Abre la plantilla maestra unificada:** [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx) (12 masters reales M01 a M12 y 24 láminas de ejemplo generadas desde [`ai/ejemplo-plantilla-ejecutiva.json`](../ai/ejemplo-plantilla-ejecutiva.json), sin tope de láminas: puedes reducirla o ampliarla duplicando capítulos y respaldos `R1..Rn`, manteniendo *Morph*/*Fade* y animaciones).
3. **Elige iconos y fotos con criterio ("Cuándo usar"):**
   - Core (4 colores, 19 productos): [`assets/icons/core/`](../assets/icons/core) | Categoría (2 colores, 26): [`assets/icons/category/`](../assets/icons/category) | Comunidad SVG Repo (3): [`assets/icons/community/`](../assets/icons/community)
   - Material Symbols UI (155 SVG incluidos): [`assets/icons/material-symbols/svg/`](../assets/icons/material-symbols/svg)
   - Fotografías y fondos limpios (34+ archivos): [`assets/photos/`](../assets/photos)
   - Catálogos con descripción (**Qué es**) y uso (**Cuándo usar**): [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md), [`docs/catalogo-iconos-legacy.md`](catalogo-iconos-legacy.md), [`docs/catalogo-material-symbols.md`](catalogo-material-symbols.md) y [`docs/catalogo-imagenes.md`](catalogo-imagenes.md).

---

## 3. Gemini, Claude, ChatGPT y servidor MCP

- **Protocolo y esquema IA:** [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md) (4 fases con extensión libre, estudio GCP y purga de meta-texto), [`ai/instrucciones-sistema.md`](../ai/instrucciones-sistema.md), [`ai/esquema-presentacion.json`](../ai/esquema-presentacion.json) (v3: modo modular ilimitado `laminas` recomendado + modo clásico `diapositivas`), [`ai/ejemplo-plantilla-ejecutiva.json`](../ai/ejemplo-plantilla-ejecutiva.json) (24 láminas, 4 capítulos), [`ai/ejemplo-presentacion.json`](../ai/ejemplo-presentacion.json) (clásico, 18 diapositivas) y [`ai/ejemplo-estudio-gcp.json`](../ai/ejemplo-estudio-gcp.json) (28 diapositivas).
- **Prompts ampliados:** [`ai/prompts/copilot-powerpoint.md`](../ai/prompts/copilot-powerpoint.md), [`ai/prompts/claude.md`](../ai/prompts/claude.md) y [`ai/prompts/gemini.md`](../ai/prompts/gemini.md).
- **Compilador JSON -> `.pptx`:** `python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx`. Con Roboto en lugar de Plus Jakarta Sans añade `--tipografia roboto` (o `"tipografia": "roboto"` en el JSON).
- **Linter UX:** `python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx` (también acepta un `.json`, que se renderiza primero). Revisa capítulos y agenda, notas al pie (cada término definido una sola vez donde aparece por primera vez), siglas explicadas, densidad de texto, mezcla de iconos, enlaces internos, payback con inversión inicial, contraste WCAG AA y créditos en las notas (nunca en las láminas).
- **Servidor MCP stdio (9 tools):** `python mcp/server.py` (detalle en [`docs/mcp-integraciones.md`](mcp-integraciones.md)).
- **Directorio de fuentes oficiales de Google Cloud:** [`docs/fuentes-oficiales-gcp.md`](fuentes-oficiales-gcp.md).

---

## 3.1 Sistema visual Google Cloud Executive (v3)

- **Lienzo y márgenes:** 16:9 (13,333 x 7,5 in), márgenes seguros de 0,65 in a los lados, 0,50 in arriba y 0,45 in abajo, con al menos 30 % de espacio en blanco en contenido y 50 % en portada y portadillas. Los tokens viven en `executive_design_system` de [`brand-kit/brand-tokens.json`](../brand-kit/brand-tokens.json).
- **Tipografía:** Plus Jakarta Sans como principal (SIL OFL 1.1), Roboto como alternativa y Roboto Mono para cifras y código. Escala: portada 52 a 60 pt, portadilla 48 a 56 pt, titular de acción 26 a 30 pt, cifra héroe 64 a 84 pt, cuerpo 13 a 14 pt, etiqueta 10 a 11 pt y pie 9 a 10 pt.
- **Degradados y arcos originales:** generados en código en [`scripts/gcp_design.py`](../scripts/gcp_design.py) (`grad.gcp.blue`, `grad.gcp.border` y `grad.next.warm`), bajo licencia MIT. No se copió ninguna imagen de presentaciones de terceros.
- **Navegación mínima:** una sola píldora de contexto arriba a la izquierda con el nombre y el icono del capítulo, y pie con marca y número de lámina. No hay lámina de glosario ni botón "Glosario": las siglas y conceptos en inglés se definen en la clave `terminos` del JSON y cada uno se explica una sola vez, como nota al pie de la lámina donde aparece por primera vez (máximo 3 por lámina, nunca en portada ni cierre; una tarjeta de arquitectura con servicio y función cuenta como explicación). Un término que nunca aparece, o más de 3 nuevos en una lámina, hace fallar el render. Los "glosario" antiguos se convierten solos en `terminos`.
- **Titulares bicolor:** marca 2 o 3 palabras clave con `[[azul]]` o `{{verde}}` dentro del título del JSON.

### Los 12 masters (Inicio -> Nueva diapositiva)

| Master | Uso |
| :--- | :--- |
| `M01_Cover_Dark` | Portada oscura con título grande, subtítulo de una línea y arcos de degradado |
| `M02_Section_Break` | Portadilla con el color del capítulo como fondo, número, título, resumen de una línea e icono grande del capítulo |
| `M03_Executive_KPI_Hero` | Titular bicolor, pregunta y 3 cifras héroe con evidencia |
| `M04_Agenda_Pills` | Agenda con píldoras numeradas sincronizadas con los capítulos |
| `M05_Architecture_Flow` | 3 columnas con flechas e iconos oficiales |
| `M06_Before_After_Split` | Situación actual en gris frente a propuesta con deltas |
| `M07_Layered_Stack_Detail` | Pila de 4 capas, tarjeta de detalle, concepto visual y matriz IaaS/PaaS/SaaS |
| `M08_Financial_Chart` | Barras, ahorro neto, inversión inicial explícita, payback y 3 palancas FinOps |
| `M09_Phased_Pillars` | 3 columnas con insignia HOY, ESCALAMIENTO, EVOLUCIÓN o ELEGIDO, DESCARTADO, MEJORA FUTURA |
| `M10_Risk_Cards_Grid` | Cuadrícula 2x2 de riesgos, tarjetas, repasos e índice Q&A |
| `M11_Timeline_Roadmap` | Línea de tiempo con hitos y entregables alternados |
| `M12_Decision_Closure` | Conclusión y 3 tarjetas de decisión con responsable y semana |

La plantilla [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx) (y su `.potx`) se construye desde [`ai/ejemplo-plantilla-ejecutiva.json`](../ai/ejemplo-plantilla-ejecutiva.json): 24 láminas en 4 capítulos (1 Impacto, 2 Arquitectura y Seguridad, 3 FinOps y Alcance, 4 Plan y Decisiones). La agenda y las portadillas se generan desde `capitulos`, por lo que siempre coinciden.

### Colores, iconos, portadillas y movimiento

- **Color por capítulo:** en orden, 1 azul (`#1A73E8`), 2 verde (`#188038`), 3 amarillo (`#FBBC04` con texto oscuro) y 4 rojo (`#C5221F`). El campo `color` de `capitulos` puede cambiarlo. El color pinta el fondo de la portadilla, la píldora de contexto y las palabras `[[...]]` del titular (`{{...}}` sigue en verde). Las láminas de detalle mantienen fondo blanco.
- **Iconos de capítulo recoloreables:** `icono` en `capitulos` es el id de un Material Symbol (genérico, no necesariamente de GCP). Se recolorea como vector para fundirse con el fondo: blanco u oscuro sobre el color del capítulo en la píldora, color del capítulo sobre círculo tintado en la agenda y sobre círculo blanco en la portadilla. Los iconos de GCP (`icon_type` e `icon_id`) son opcionales en capítulos y siguen siendo la regla para productos y servicios.
- **Portadillas con Morph:** `M02_Section_Break` usa el color del capítulo, el número (01, 02...), el título, el resumen de `capitulos[].resumen` y el icono grande. El mismo icono viaja con *Morph* desde la agenda hasta la portadilla y se encoge en la píldora de las láminas de detalle.
- **Movimiento:** transiciones por momento: *Reveal* al salir de la portada, *Morph* entre láminas del cuerpo (el icono del capítulo viaja de la agenda al separador y a la píldora), *Puertas* al llegar a las decisiones, *Prisma* al entrar al anexo y *Galería* entre respaldos, todas con respaldo *Fade*. Entradas distintas por contenido: *Barrido* en flujos, tablas y agenda, *Split* en comparativa y cierre, *Círculo* en riesgos y el halo del separador, *Caja* en pilares y concepto clave, *Zoom* con pulso en cifras héroe, *Disolver* en fotos e índice. En modo aprendizaje el contenido aparece una idea por clic.
- **Fotos reales:** láminas `concepto_visual` con foto, autor y licencia: "Escenario actual" (técnico ante un rack de servidores) y "Piloto" (equipo frente a pantallas) en la plantilla, y "Red privada" (switch de red) en el estudio. Puedes descargar más imágenes abiertas con `scripts/fetch_gcp_images.py`, siempre con créditos.
- **Material Symbols:** 155 incluidos. `python scripts/fetch_material_symbols.py` descarga más por nombre desde `github.com/google/material-design-icons` (Apache 2.0) y los registra en el catálogo.
- **Ahorra tokens al revisar:** `python scripts/inspect_deck.py <archivo.pptx|.json>` imprime una línea de texto por lámina (master, color de capítulo, título, notas al pie, iconos, fotos, transición, animaciones y palabras). `python scripts/preview_deck.py` genera hojas de contacto PNG en `dist/preview` (Windows con PowerPoint). `python scripts/snap_slideshow.py archivo.pptx --slides 8,36` corre la presentación real en una ventana y captura cada lámina antes del primer clic y después de cada clic, para ver lo que ve el público (respuestas que se adelantan, pasos que esperan un clic). `python scripts/pdf_text.py archivo.pptx --slides 46,55 --grep "source"` exporta a PDF con PowerPoint e imprime lo que un lector de PDF encuentra en esas láminas, para comprobar en una llamada un error que alguien reportó leyendo un PDF. Úsalos antes de renderizar imágenes.

### Modo aprendizaje GCP

Con `modo_uso` igual a `aprendizaje_gcp` (ejemplo: [`ai/ejemplo-estudio-gcp.json`](../ai/ejemplo-estudio-gcp.json)), el contenido aparece una idea por clic (`transiciones.revelado` igual a `clic`), con iconos de capítulo junto a los títulos, láminas `concepto_visual` (foto real, con su crédito en las notas y en `CREDITS.md`, o terminal oscura con comandos `gcloud`, de 2 a 4 pasos numerados y recuadro "Concepto clave"), términos explicados al pie de la lámina donde aparecen por primera vez y láminas "Repaso rápido" en dos láminas, una con las preguntas y otra con las respuestas. Está pensado para personas con dificultades de atención: una idea a la vez, anclas visuales fuertes y texto corto.

---

## 4. Política de iconos y colecciones (`2026` vs. `Legacy`)

| Conjunto | Ubicación | Cantidad | Política 2026 |
| :--- | :--- | :---: | :--- |
| **Core (4 colores)** | [`assets/icons/core/`](../assets/icons/core) y `03_Icons_PNG/` | **19** | **Vigente (Predeterminado)** para `BigQuery`, `Cloud Run`, `GKE`, `Vertex AI`, etc. |
| **Category (2 colores)** | [`assets/icons/category/`](../assets/icons/category) y `03_Icons_PNG/` | **26** | **Vigente (Predeterminado)** para `Pub/Sub`, `VPC`, `Cloud IAM`, `Migration`, etc., con nombre oficial y función debajo. |
| **Material Symbols UI** | [`assets/icons/material-symbols/svg/`](../assets/icons/material-symbols/svg) y `03_Icons_UI_SVG/` | **155** (+ 4,304 en Release) | **Complementario vigente** (eco, mapas, hardware/Transfer Appliance, IA/TPU, modelos IaaS/PaaS/SaaS, seguridad, FinOps). |
| **Comunidad / Históricos (SVG Repo)** | [`assets/icons/community/`](../assets/icons/community) | **3** | **Complementario con restricciones** (`gcp-folder`, `gcp-folder-opened` para carpetas de proyecto/IaC y `gcp-logo-hexagonal-legacy` solo histórico pre-2020; no sustituyen iconos 2026). |
| **Legacy (2 tonos azul)** | [`assets/icons/legacy/`](../assets/icons/legacy) | **216** | **Deprecado desde 2026.** Catalogado uno a uno con descripción y reemplazo 2026 en [`docs/catalogo-iconos-legacy.md`](catalogo-iconos-legacy.md). Excluido de Copilot; solo se usa el subconjunto aprobado `legacy_semantic` de `assets/icons/catalog.json` cuando ningún icono 2026 expresa la función, siempre para todo el grupo de tarjetas y sin mezclar con *Core*. Disponible aparte en `gcp-icons-legacy-opcional-<ver>.zip`. |

---

## 5. Dónde obtener información oficial de Google Cloud (Documentación, Precios, Aprendizaje y SLAs)

Para evitar datos desactualizados o cifras inventadas, consulta siempre las fuentes oficiales recopiladas en [`docs/fuentes-oficiales-gcp.md`](fuentes-oficiales-gcp.md):

| Qué necesitas consultar | Portal oficial de Google Cloud | Para qué sirve |
| :--- | :--- | :--- |
| **Documentación técnica y productos** | [cloud.google.com/docs](https://cloud.google.com/docs) · [cloud.google.com/products](https://cloud.google.com/products) | Guías oficiales, límites, cuotas, APIs y novedades ([Release Notes](https://cloud.google.com/release-notes)). |
| **Precios, calculadora y planes gratuitos** | [cloud.google.com/products/calculator](https://cloud.google.com/products/calculator) · [cloud.google.com/pricing](https://cloud.google.com/pricing) · [cloud.google.com/free](https://cloud.google.com/free) | Estimaciones FinOps verificables por región/SKU, descuentos CUD 1 y 3 años, *Free Tier* y [planes de soporte](https://cloud.google.com/support). |
| **Aprendizaje, laboratorios y certificaciones** | [cloudskillsboost.google](https://www.cloudskillsboost.google/) · [cloud.google.com/learn/training](https://cloud.google.com/learn/training) · [cloud.google.com/learn/certification](https://cloud.google.com/learn/certification) | Rutas guiadas, laboratorios en consola real y certificaciones por rol para respaldar adopción del equipo. |
| **Arquitectura, regiones y sostenibilidad** | [cloud.google.com/architecture](https://cloud.google.com/architecture) · [cloud.google.com/about/locations](https://cloud.google.com/about/locations) · [cloud.google.com/sustainability](https://cloud.google.com/sustainability) | Patrones oficiales, disponibilidad de regiones y datos de energía libre de carbono. |
| **Seguridad, cumplimiento y SLAs** | [cloud.google.com/trust-center](https://cloud.google.com/trust-center) · [cloud.google.com/security/compliance](https://cloud.google.com/security/compliance) · [cloud.google.com/terms/sla](https://cloud.google.com/terms/sla) | Certificaciones por servicio (ISO/SOC/PCI/GDPR) y SLAs contractuales exactos. |
| **Estado del servicio y blog** | [status.cloud.google.com](https://status.cloud.google.com/) · [cloud.google.com/blog](https://cloud.google.com/blog) | Disponibilidad histórica/en vivo y casos reales publicados. |

---

## 6. Comandos de mantenimiento y validación

`validate_repo.py` ejecuta también el linter sobre la plantilla y los dos ejemplos. En cada pull request, el workflow `Check` corre `python -m unittest discover -s tests` y `validate_repo.py`.

```bash
python scripts/generate_catalog_docs.py
python scripts/fetch_gcp_images.py --rebuild-docs-only
python scripts/build_template.py
python scripts/prepare_copilot_upload.py
python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx
python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx
python scripts/inspect_deck.py templates/plantilla-gcp-2026.pptx
python scripts/preview_deck.py templates/plantilla-gcp-2026.pptx
python scripts/fetch_material_symbols.py --help
python scripts/validate_repo.py
python scripts/build_all_in_one_pptx.py --version v3.1.0 --output dist/gcp-kit-completo-v3.1.0.pptx
python scripts/build_release_bundles.py --version v3.1.0
```

**Lectura complementaria opcional:** [`docs/fuentes-oficiales-gcp.md`](fuentes-oficiales-gcp.md) | [`docs/metodologia-presentaciones-ejecutivas.md`](metodologia-presentaciones-ejecutivas.md) | [`docs/guia-diagramas-arquitectura.md`](guia-diagramas-arquitectura.md) | [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md) | [`docs/catalogo-iconos-legacy.md`](catalogo-iconos-legacy.md) | [`docs/catalogo-material-symbols.md`](catalogo-material-symbols.md) | [`docs/catalogo-imagenes.md`](catalogo-imagenes.md) | [`brand-kit/manual-de-marca-gcp.pdf`](../brand-kit/manual-de-marca-gcp.pdf).
