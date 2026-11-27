# Plantilla PowerPoint y Brand Kit para Google Cloud (Edición 2026)

Repositorio dual —diseñado tanto para **personas en PowerPoint** como para **herramientas de IA** (**Microsoft Copilot**, **Gemini**, **Claude**, **ChatGPT** y **MCP**)— para crear presentaciones ejecutivas y técnicas sobre **Google Cloud (GCP)** siguiendo la metodología *Assertion-Evidence* y el sistema oficial de iconos vigente (2025/2026).

> **Aviso de marca y créditos:** Este repositorio es una plantilla comunitaria independiente y **no es un producto oficial ni cuenta con respaldo de Google LLC**. Respeta las reglas de co-branding (**tu logotipo siempre va primero**) y conserva las atribuciones descritas en [`CREDITS.md`](CREDITS.md).

---

## Descarga directa por perfil (GitHub Releases)

Si no quieres clonar el repositorio completo, descarga únicamente el paquete ZIP de tu perfil en [**GitHub Releases**](https://github.com/SVN11X/gcp-pptx-template/releases):

| Paquete en Releases | Para quién es | Qué incluye exactamente |
| :--- | :--- | :--- |
| **`gcp-copilot-brand-kit-<ver>.zip`** | Microsoft Copilot Brand Kit y PowerPoint Copilot | 1 plantilla `.pptx`, **21 imágenes 16:9**, **45 iconos PNG 2026**, **97 Material Symbols SVG**, **8 fuentes `.ttf` estáticas** (`Roboto` + `Roboto Mono`), **4 Skills `.zip`**, manual PDF y un único `README.md`. |
| **`gcp-pptx-humano-<ver>.zip`** | Editores directos en PowerPoint | `plantilla-gcp-2026.pptx` (14 láminas), fuentes `.ttf` listas para instalar, **45 iconos 2026**, **97 Material Symbols**, **21 fotos** y guías visuales. |
| **`gcp-ia-pack-gemini-claude-<ver>.zip`** | Gemini, Claude y ChatGPT | Protocolo narrativo en 4 fases, prompts detallados, esquema JSON, catálogos 2026 y compilador `.json -> .pptx`. |
| **`gcp-mcp-server-<ver>.zip`** | Claude Desktop/Code, Copilot, Cursor, Gemini CLI | Servidor MCP Python stdio (`mcp/server.py`, 8 tools), ejemplo `.mcp.json`, catálogos e índice completo de 4,304 símbolos. |
| **`gcp-icons-legacy-opcional-<ver>.zip`** | Solo diagramas heredados | 216 iconos antiguos de 2 tonos azul (**deprecados desde 2026**; no incluidos en Copilot ni en la plantilla base). |

---

## 1. Configuración paso a paso en Microsoft Copilot Brand Kit

Microsoft 365 Copilot **no** lee repositorios de GitHub ni carpetas locales por enlace. Todo se carga una sola vez en las **8 tarjetas** de `https://m365.cloud.microsoft/create/brandkit`.

> **Kit Personal vs. Kit Oficial:** si tu cuenta no pertenece al grupo corporativo de *Brand Managers*, puedes crear, compartir (**Share**) y publicar (**Publish**) tu Brand Kit como **Personal** sin permisos de administrador TI ni PowerShell.

### Mapa 1 a 1 con las 8 tarjetas de `Overview` (`Ctrl+A` seguro)

Las subcarpetas de [`brand-kit/copilot-upload/`](brand-kit/copilot-upload) vienen separadas y limpias **sin archivos `.md`, `.txt` ni `.json` mezclados** para que puedas usar **`Ctrl+A`** en cada carpeta sin errores de formato:

| Tarjeta en Copilot | Qué carpeta o archivo subir | Contenido exacto y regla clave |
| :--- | :--- | :--- |
| **1. Templates** | `brand-kit/copilot-upload/01_Templates/` | **1 archivo:** [`plantilla-gcp-copilot.pptx`](brand-kit/copilot-upload/01_Templates/plantilla-gcp-copilot.pptx). Borra duplicados previos si ves más de 1. |
| **2. Images** | `brand-kit/copilot-upload/02_Images/` (`Ctrl+A`) | **21 imágenes 16:9** (`< 1.3 MB` cada una): 4 fondos limpios (`bg-*.png`), **las 3 fotos GCP (`ref-*.jpg`)** y 14 fotos abiertas verificadas (`collected/*.jpg`). |
| **3. Icons** | `brand-kit/copilot-upload/03_Icons_PNG/` (`Ctrl+A`) | **45 iconos PNG oficiales GCP 2026** (`19` `core-*` a 4 colores + `26` `category-*` a 2 colores). *(Opcional UI: `03_Icons_UI_SVG/` incluye los **97 Material Symbols SVG** con `fill="#5F6368"` inline).* |
| **4. Logos** | Tu logotipo corporativo propio (`.png` transparente, `< 10 MB`) | Opcional. Coloca tu logo a color (sobre blanco) y blanco (sobre `#1F1F1F`). **No** subas aquí el símbolo aislado de Google Cloud. |
| **5. Colors** | Ingreso manual de los 9 códigos HEX | Pega uno a uno los códigos de la paleta oficial de abajo. |
| **6. Fonts** | `brand-kit/copilot-upload/05_Fonts/` (`Ctrl+A`) | **8 archivos `.ttf` estáticos ya descargados** (`Roboto` Regular/Medium/Bold/Italic/BoldItalic + `Roboto Mono` Regular/Medium/Bold). También puedes elegir `Roboto` o `Aptos` integrado en Office. **Nunca subas `VariableFont`.** |
| **7. Brand voice** | Copiar y pegar el bloque en texto plano | Usa el bloque exacto de abajo (sin Markdown). |
| **8. Plugins -> Skills** | `brand-kit/copilot-upload/07_Skills/` | **4 Skills nativas `.zip`** listas para subir una a una: `gcp-executive-decks.zip`, `gcp-architecture-review.zip`, `gcp-finops-business-case.zip` y `gcp-slide-auditor-qa.zip`. |

### Códigos HEX para pegar en **5. Colors**

```text
#4285F4   Primary / Google Cloud Blue (arquitectura y acento principal)
#1F1F1F   Primary Dark (títulos principales y portadas oscuras)
#FFFFFF   Background (fondo base limpio)
#34A853   Accent Green (ahorro FinOps, SLA y estado óptimo)
#FBBC04   Accent Yellow (alertas, transición y pilotos)
#EA4335   Accent Red (riesgos, incidentes y cuellos de botella)
#F2F2F2   Surface Light (tarjetas, franjas de glosario y zonas neutras)
#474747   Secondary Text (cuerpo de texto y etiquetas)
#E3E3E3   Border (líneas divisorias sutiles)
```

### Texto plano para pegar en **7. Brand voice**

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 viñetas cortas (hasta 12 palabras por viñeta).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real) y veredicto claro. Cálculos detallados, SKUs y supuestos van únicamente a Notas del orador.
- Terminología oficial: mantén en inglés Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub y Secret Manager.
- Evita siempre: adjetivos vacíos ("revolucionario", "disruptivo", "sin fricciones"), signos de exclamación y jerga sin contexto.
- Co-branding: coloca el logotipo del cliente primero y conserva atribución final a Google LLC para los iconos.
```

### Publicar y activar en PowerPoint

1. Haz clic en **Publish** (esquina superior derecha del Brand Kit en Microsoft 365).
2. Abre **PowerPoint** y abre el panel de **Copilot**.
3. En la caja del prompt pulsa **`+` -> Select brand** y elige tu Brand Kit **GCP**.
4. Pulsa **`+` -> Choose skills** y activa la Skill deseada (`gcp-executive-decks`, `gcp-architecture-review`, `gcp-finops-business-case` o `gcp-slide-auditor-qa`).
5. Copia cualquiera de los 6 prompts listos de [`ai/prompts/copilot-powerpoint.md`](ai/prompts/copilot-powerpoint.md).

### Solución rápida a fallos en Copilot Brand Kit

| Error al cargar | Causa frecuente | Solución exacta |
| :--- | :--- | :--- |
| Falla al subir con `Ctrl+A` en **Images** o **Icons** | Se seleccionó un `.md` o `.json` junto con imágenes | Selecciona únicamente dentro de `02_Images/` o `03_Icons_PNG/` (ya vienen puras). |
| Falla **Icons** con `.svg` de producto GCP | Los `.svg` complejos de Illustrator llevan `<style>` que la validación web rechaza | Usa siempre `03_Icons_PNG/` (**45 PNG**). Si quieres SVGs UI, usa `03_Icons_UI_SVG/` (ya incluyen `fill="#5F6368"` inline). |
| Falla **Fonts** al subir `.ttf` manual | Archivo `VariableFont` rechazado por `FontFamilyNameValidation` | Usa únicamente los 8 `.ttf` estáticos incluidos en `05_Fonts/` (verificados sin tabla `fvar`), o selecciona `Roboto` / `Aptos` integrado. |
| `2 templates` o ignora plantilla | Se cargó `.pptx` y `.potx` juntos | Deja únicamente `01_Templates/plantilla-gcp-copilot.pptx`. |
| Falla al subir `.md` en **Skills** | Copilot exige ZIP con `<nombre>/SKILL.md` y frontmatter YAML | Sube los archivos `.zip` dentro de `07_Skills/`. |

---

## 2. Uso directo en PowerPoint (personas)

1. **Instala las fuentes ya incluidas en el repositorio:** abre [`assets/fonts/roboto/`](assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](assets/fonts/roboto-mono), selecciona todos los `.ttf`, clic derecho -> **Instalar**. *(No necesitas descargarlas desde sitios externos; ya vienen listas en formato estático).*
2. **Abre la plantilla principal:** [`templates/plantilla-gcp-2026.pptx`](templates/plantilla-gcp-2026.pptx) (14 diapositivas: 8 base *Assertion-Evidence* + mapa mental, alcance/objeciones, anexo Q&A interactivo ida/vuelta, kit de diagramación y portada oscura alternativa con créditos).
3. **Inserta iconos y fotos vigentes:**
   - Core (4 colores, 19 productos clave): [`assets/icons/core/`](assets/icons/core)
   - Categoría (2 colores, 26 categorías): [`assets/icons/category/`](assets/icons/category)
   - Material Symbols UI (97 SVG Outlined): [`assets/icons/material-symbols/svg/`](assets/icons/material-symbols/svg)
   - Fotografías y fondos limpios (21 archivos): [`assets/photos/`](assets/photos)

---

## 3. Política de iconos: ¿por qué ves 45 iconos GCP 2026 + 97 UI y dónde están los 216 antiguos?

| Conjunto | Ubicación | Cantidad | Política 2026 |
| :--- | :--- | :--- | :--- |
| **Core Product Icons (4 colores)** | [`assets/icons/core/`](assets/icons/core) y `03_Icons_PNG/core-*` | **19** | **Vigente (Predeterminado)** para `BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `Vertex AI`, `AlloyDB`, etc. |
| **Category Icons (2 colores)** | [`assets/icons/category/`](assets/icons/category) y `03_Icons_PNG/category-*` | **26** | **Vigente (Predeterminado)** para `Pub/Sub`, `Dataflow`, `VPC`, `Cloud IAM`, `Secret Manager`, etc., siempre con su nombre oficial debajo. |
| **Material Symbols UI (Outlined)** | [`assets/icons/material-symbols/svg/`](assets/icons/material-symbols/svg) y `03_Icons_UI_SVG/` | **97 SVG** (+ índice 4,304) | **Complementario vigente** para usuarios, candados, dispositivos, métricas y alertas. |
| **Legacy Console Icons (2 tonos azul)** | [`assets/icons/legacy/`](assets/icons/legacy) | **216** | **Deprecado desde 2026.** Se excluyen de Copilot Brand Kit y de la plantilla principal para cumplir las guías oficiales de Google Cloud; solo se distribuyen aparte en `gcp-icons-legacy-opcional-<ver>.zip`. |

---

## 4. Gemini, Claude, ChatGPT y servidor MCP

- **Protocolo y esquema IA:** [`ai/prompt-arquitecto-narrativo.md`](ai/prompt-arquitecto-narrativo.md) (4 fases guiadas), [`ai/instrucciones-sistema.md`](ai/instrucciones-sistema.md), [`ai/esquema-presentacion.json`](ai/esquema-presentacion.json) y [`ai/ejemplo-presentacion.json`](ai/ejemplo-presentacion.json).
- **Prompts ampliados por plataforma:** [`ai/prompts/copilot-powerpoint.md`](ai/prompts/copilot-powerpoint.md), [`ai/prompts/claude.md`](ai/prompts/claude.md) y [`ai/prompts/gemini.md`](ai/prompts/gemini.md).
- **Catálogos JSON para adjuntar:** [`brand-kit/brand-tokens.json`](brand-kit/brand-tokens.json), [`assets/icons/catalog.json`](assets/icons/catalog.json) y [`assets/icons/material-symbols/catalog.json`](assets/icons/material-symbols/catalog.json).
- **Compilador automático JSON -> PowerPoint:**

```bash
python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output dist/presentacion.pptx
```

- **Servidor MCP stdio (8 tools):** ejecuta `python mcp/server.py` usando [`mcp/mcp-config.example.json`](mcp/mcp-config.example.json). Detalle en [`docs/mcp-integraciones.md`](docs/mcp-integraciones.md).

---

## 5. Estructura del repositorio y documentación complementaria

```text
gcp-pptx-template/
├── README.md                     <- Guía única y completa (este archivo)
├── AGENTS.md / CLAUDE.md / GEMINI.md
├── CREDITS.md / LICENSE
├── templates/                    <- plantilla-gcp-2026.pptx (14), plantilla-gcp-copilot.pptx (8) y .potx
├── brand-kit/
│   ├── copilot-upload/           <- Carpetas Ctrl+A limpias: 01_Templates, 02_Images, 03_Icons_PNG, 03_Icons_UI_SVG, 05_Fonts, 07_Skills
│   ├── copilot-skill/            <- 4 Skills nativas fuente (SKILL.md)
│   ├── brand-tokens.json         <- Tokens oficiales para IA y scripts
│   └── manual-de-marca-gcp.pdf   <- Manual visual A4 de 2 páginas (más 01..06*.md complementarios)
├── assets/
│   ├── fonts/                    <- 8 TTF estáticos ya descargados (roboto/ y roboto-mono/ + LICENSE.txt)
│   ├── icons/                    <- core/ (19), category/ (26), material-symbols/ (97 SVG + 4,304 codepoints), legacy/ (216)
│   └── photos/                   <- 4 bg-*.png, 3 ref-*.jpg, 14 collected/*.jpg y manifest.json
├── ai/                           <- Protocolo de 4 fases, esquema JSON, ejemplo y prompts por herramienta
├── mcp/                          <- Servidor MCP Python (8 tools) y ejemplo de configuración
├── docs/                         <- Documentación complementaria profunda (metodología, diagramas, catálogos, MCP)
└── scripts/                      <- Build .pptx, preparación Copilot, Releases ZIP y validación integral
```

**Lectura complementaria opcional:** [`docs/metodologia-presentaciones-ejecutivas.md`](docs/metodologia-presentaciones-ejecutivas.md) | [`docs/guia-diagramas-arquitectura.md`](docs/guia-diagramas-arquitectura.md) | [`docs/catalogo-iconos-2026.md`](docs/catalogo-iconos-2026.md) | [`docs/catalogo-imagenes.md`](docs/catalogo-imagenes.md) | [`docs/guia-captura-imagenes-apis.md`](docs/guia-captura-imagenes-apis.md) | [`brand-kit/manual-de-marca-gcp.pdf`](brand-kit/manual-de-marca-gcp.pdf).

---

## 6. Comandos de mantenimiento y validación

```bash
python scripts/build_template.py
python scripts/prepare_copilot_upload.py
python scripts/export_brand_manual_pdf.py
python scripts/validate_repo.py
python scripts/build_release_bundles.py --version v1.3.0
```
