# Plantilla PowerPoint y Brand Kit para Google Cloud (Edición 2026)

Repositorio dual —pensado tanto para **personas** como para **herramientas de IA** (**Microsoft Copilot**, **Gemini**, **Claude**, **ChatGPT**)— para crear presentaciones técnicas y ejecutivas sobre **Google Cloud (GCP)** siguiendo el sistema oficial de iconos vigente (2025/2026).

> **Aviso de marca y créditos:** Este repositorio es una plantilla comunitaria independiente y **no es un producto oficial ni cuenta con respaldo de Google LLC**. Respeta las reglas de co-branding (**tu logotipo siempre va primero**) y conserva las atribuciones descritas en [`CREDITS.md`](CREDITS.md).

---

## Inicio rápido según quién lo usa

### 1. Si eres usuario de PowerPoint (uso humano directo)
1. Instala las fuentes `Roboto` y `Roboto Mono` siguiendo [`assets/fonts/README.md`](assets/fonts/README.md).
2. Abre [`templates/plantilla-gcp-2026.pptx`](templates/plantilla-gcp-2026.pptx) (14 diapositivas: 8 base con titulares *Assertion-Evidence* y cierre circular + mapa mental, alcance/objeciones, anexo Q&A interactivo, kit de diagramación y portada oscura con créditos).
3. Consulta [`docs/guia-usuario.md`](docs/guia-usuario.md), [`docs/metodologia-presentaciones-ejecutivas.md`](docs/metodologia-presentaciones-ejecutivas.md) y [`docs/catalogo-iconos-2026.md`](docs/catalogo-iconos-2026.md).

### 2. Si configuras Microsoft Copilot Brand Kit
1. Lee [`brand-kit/guia-integracion-copilot-brand-kit.md`](brand-kit/guia-integracion-copilot-brand-kit.md): trae el **mapa 1 a 1 con las 8 tarjetas reales** de `m365.cloud.microsoft/create/brandkit` (*Personal* vs. *Official*) y solución a errores de carga manual.
2. Sube las carpetas limpias (sin `.md` ni `.json` mezclados, listas para `Ctrl+A`) desde [`brand-kit/copilot-upload/`](brand-kit/copilot-upload/README.md):
   - **Templates:** `01_Templates/plantilla-gcp-copilot.pptx` (1 solo archivo).
   - **Images:** `02_Images/` (10 fondos 16:9 < 1.3 MB) | **Icons:** `03_Icons_PNG/` (18 PNG oficiales 2026).
   - **Colors / Fonts / Brand voice:** bloques listos para copiar/pegar en la guía (o [`brand-kit/manual-de-marca-gcp.pdf`](brand-kit/manual-de-marca-gcp.pdf) si tu tenant importa PDF).
   - **Plugins -> Skills:** sube `07_Skills/gcp-executive-decks.zip` para activar el protocolo *Assertion-Evidence* directo en PowerPoint Copilot.

### 3. Si trabajas con Gemini, Claude, ChatGPT o servidores MCP
1. Usa [`ai/prompt-arquitecto-narrativo.md`](ai/prompt-arquitecto-narrativo.md) (flujo guiado en 4 fases) o [`ai/instrucciones-sistema.md`](ai/instrucciones-sistema.md) junto con [`assets/icons/catalog.json`](assets/icons/catalog.json), [`assets/icons/material-symbols/catalog.json`](assets/icons/material-symbols/catalog.json) y [`brand-kit/brand-tokens.json`](brand-kit/brand-tokens.json).
2. Compila automáticamente el JSON generado por la IA a PowerPoint real con [`scripts/render_from_json.py`](scripts/render_from_json.py) tomando [`ai/ejemplo-presentacion.json`](ai/ejemplo-presentacion.json) como referencia.
3. Para conectar herramientas por **MCP** (8 tools), usa [`mcp/server.py`](mcp/server.py) y revisa [`docs/mcp-integraciones.md`](docs/mcp-integraciones.md).

---

## Descarga directa por perfil (GitHub Releases)

En lugar de clonar todo el repositorio, descarga el ZIP específico para tu perfil en [**Releases**](https://github.com/SVN11X/gcp-pptx-template/releases):

| Paquete en Releases | Dirigido a | Qué incluye |
| :--- | :--- | :--- |
| `gcp-pptx-humano-<ver>.zip` | Editores en PowerPoint | `plantilla-gcp-2026.pptx` (14 láminas), manual HTML->PDF, guías, iconos 2026, 97 Material Symbols y fondos limpios. |
| `gcp-copilot-brand-kit-<ver>.zip` | Administradores y creadores Microsoft 365 | `plantilla-gcp-copilot.pptx`, carpetas limpias `01_Templates`..`07_Skills` (listas para `Ctrl+A`), Skill nativa `gcp-executive-decks.zip`, guía 8 tarjetas, manual y tokens. |
| `gcp-ia-pack-gemini-claude-<ver>.zip` | Usuarios de Gemini, Claude y ChatGPT | Prompt de 4 fases, instrucciones de sistema, esquema JSON, tokens y catálogos 2026 listos para adjuntar. |
| `gcp-mcp-server-<ver>.zip` | Claude Desktop/Code, Copilot, Cursor, Gemini CLI | Servidor MCP Python (`mcp/server.py`), ejemplo `.mcp.json`, catálogos e índice completo de 4,304 símbolos. |
| `gcp-icons-legacy-opcional-<ver>.zip` | Solo diagramas heredados | 216 iconos antiguos de 2 tonos azul (**deprecados desde 2026**). |

---

## Política de iconos: sistema 2026 vs. Legacy opcional

| Conjunto | Carpeta | Estado | Regla de uso |
| :--- | :--- | :--- | :--- |
| **Core Product Icons (19 a 4 colores)** | [`assets/icons/core/`](assets/icons/core) | **Vigente (Predeterminado)** | Usar siempre para productos clave (`BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `Vertex AI`, etc.). |
| **Category Icons (26 a 2 colores)** | [`assets/icons/category/`](assets/icons/category) | **Vigente (Predeterminado)** | Usar para productos generales (`Pub/Sub`, `Cloud Functions`, `VPC`, `Cloud IAM`, etc.) acompañado del nombre exacto del servicio. |
| **Material Symbols (97 SVG + índice 4,304)** | [`assets/icons/material-symbols/`](assets/icons/material-symbols/README.md) | **Complementario vigente** | Usuarios, candados, alertas, FinOps, dispositivos y navegación Q&A ([`catalogo-material-symbols.md`](docs/catalogo-material-symbols.md), [`google/material-design-icons`](https://github.com/google/material-design-icons)). |
| **Legacy Console Icons (216 azules)** | [`assets/icons/legacy/`](assets/icons/legacy/README.md) | **Deprecado desde 2026 (Opcional)** | No usar en presentaciones nuevas; conservado solo para mantenimiento de diagramas heredados. |

---

## Mapa del repositorio

```text
gcp-pptx-template/
├── README.md                     <- Punto de entrada principal
├── AGENTS.md / CLAUDE.md / GEMINI.md <- Reglas para agentes de IA
├── CREDITS.md                    <- Créditos, licencias y avisos de marca
├── LICENSE                       <- MIT (scripts y guías) + exclusión de activos de terceros
├── templates/                    <- Plantillas .pptx generadas (humana 10 slides y Copilot 8 slides)
├── brand-kit/                    <- Tokens JSON, 6 ámbitos de Copilot, manual HTML->PDF e iconos curados
├── assets/
│   ├── icons/                    <- core/ (19), category/ (26), material-symbols/ (97), legacy/ (216 deprecados) y catálogos JSON
│   ├── fonts/                    <- Guía de instalación Roboto y Roboto Mono
│   └── photos/                   <- 4 fondos 16:9 limpios, 6 fotos abiertas + 3 Unsplash y manifest.json (guía APIs en docs/)
├── ai/                           <- Prompt de 4 fases, instrucciones, esquema JSON y guías Gemini/Claude/Copilot
├── mcp/                          <- Servidor MCP Python stdio (7 herramientas) y configuración .mcp.json
├── docs/                         <- Metodología ejecutiva, guía usuario, guía captura de imágenes, MCP y catálogos
└── scripts/                      <- Importación, colector de imágenes (`fetch_gcp_images.py`), build .pptx, Releases y validación
```

---

## Comandos principales (para automatización y mantenimiento)

```bash
# Regenerar docs/catalogo-iconos-2026.md desde assets/icons/catalog.json
python scripts/generate_catalog_docs.py

# Regenerar templates .pptx / .potx, carpetas limpias Copilot y exportar manual PDF
python scripts/build_template.py
python scripts/prepare_copilot_upload.py
python scripts/export_brand_manual_pdf.py

# Compilar una presentación .pptx directamente desde JSON IA
python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output dist/presentacion.pptx

# Validar integridad completa del repositorio, enlaces, JSON, PDF, MCP y archivos .pptx
python scripts/validate_repo.py
```

---

## Créditos principales

- **Google Cloud Product Icons (mayo 2026), Architecture Center y Developer Style Guide:** Google LLC ([cloud.google.com/icons](https://cloud.google.com/icons)).
- **Material Symbols / Material Design Icons:** Google LLC ([github.com/google/material-design-icons](https://github.com/google/material-design-icons), Apache 2.0).
- **Tipografías Roboto y Roboto Mono:** Google Fonts / Christian Robertson.

Consulta el detalle completo y las tareas pendientes de atribución fotográfica en [`CREDITS.md`](CREDITS.md).
