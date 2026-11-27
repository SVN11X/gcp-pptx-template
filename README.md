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
1. Exporta a PDF [`brand-kit/manual-de-marca-gcp.html`](brand-kit/manual-de-marca-gcp.html) desde tu navegador (*Brand Guidelines PDF*).
2. Sube [`templates/plantilla-gcp-copilot.pptx`](templates/plantilla-gcp-copilot.pptx) (8 diapositivas con *Note steering* integrado).
3. Carga los tokens, logotipos, voz y el paquete curado de [`brand-kit/copilot-upload/04_Iconos/`](brand-kit/copilot-upload/04_Iconos) siguiendo [`brand-kit/README.md`](brand-kit/README.md).

### 3. Si trabajas con Gemini, Claude o agentes de IA
1. Usa [`ai/prompt-arquitecto-narrativo.md`](ai/prompt-arquitecto-narrativo.md) (flujo guiado en 4 fases) o [`ai/instrucciones-sistema.md`](ai/instrucciones-sistema.md) junto con [`assets/icons/catalog.json`](assets/icons/catalog.json), [`assets/icons/material-symbols/catalog.json`](assets/icons/material-symbols/catalog.json) y [`brand-kit/brand-tokens.json`](brand-kit/brand-tokens.json).
2. Revisa las guías específicas en [`ai/prompts/gemini.md`](ai/prompts/gemini.md), [`ai/prompts/claude.md`](ai/prompts/claude.md) y [`ai/esquema-presentacion.json`](ai/esquema-presentacion.json).

---

## Política de iconos: sistema 2026 vs. Legacy opcional

| Conjunto | Carpeta | Estado | Regla de uso |
| :--- | :--- | :--- | :--- |
| **Core Product Icons (19 a 4 colores)** | [`assets/icons/core/`](assets/icons/core) | **Vigente (Predeterminado)** | Usar siempre para productos clave (`BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `Vertex AI`, etc.). |
| **Category Icons (26 a 2 colores)** | [`assets/icons/category/`](assets/icons/category) | **Vigente (Predeterminado)** | Usar para productos generales (`Pub/Sub`, `Cloud Functions`, `VPC`, `Cloud IAM`, etc.) acompañado del nombre exacto del servicio. |
| **Material Symbols (52 SVG + índice 4,304)** | [`assets/icons/material-symbols/`](assets/icons/material-symbols/README.md) | **Complementario vigente** | Usuarios, candados, alertas, dispositivos y flechas ([`catalogo-material-symbols.md`](docs/catalogo-material-symbols.md), [`google/material-design-icons`](https://github.com/google/material-design-icons)). |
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
│   ├── icons/                    <- core/ (19), category/ (26), legacy/ (216 deprecados) y catalog.json
│   ├── fonts/                    <- Guía de instalación Roboto y Roboto Mono
│   └── photos/                   <- 3 fotos de referencia (completar autor/licencia antes de publicar)
├── ai/                           <- Instrucciones de sistema, esquema JSON y prompts por plataforma
├── docs/                         <- Guía de usuario, anatomía de diagramas, catálogo 2026 y enlaces
└── scripts/                      <- Importación, generación de catálogo, build .pptx y validación
```

---

## Comandos principales (para automatización y mantenimiento)

```bash
# Regenerar docs/catalogo-iconos-2026.md desde assets/icons/catalog.json
python scripts/generate_catalog_docs.py

# Regenerar templates/plantilla-gcp-2026.pptx y templates/plantilla-gcp-copilot.pptx
python scripts/build_template.py

# Validar integridad completa del repositorio, enlaces, JSON y archivos .pptx
python scripts/validate_repo.py
```

---

## Créditos principales

- **Google Cloud Product Icons (mayo 2026), Architecture Center y Developer Style Guide:** Google LLC ([cloud.google.com/icons](https://cloud.google.com/icons)).
- **Material Symbols / Material Design Icons:** Google LLC ([github.com/google/material-design-icons](https://github.com/google/material-design-icons), Apache 2.0).
- **Tipografías Roboto y Roboto Mono:** Google Fonts / Christian Robertson.

Consulta el detalle completo y las tareas pendientes de atribución fotográfica en [`CREDITS.md`](CREDITS.md).
