# Kit de marcas para Microsoft Copilot y uso manual (`brand-kit/`)

Esta carpeta reúne todos los insumos para configurar un **Kit de marcas de Microsoft Copilot** (`https://m365.cloud.microsoft/create/brandkit`) orientado a Google Cloud, así como el manual legible para humanos y exportable a PDF.

## Guía recomendada paso a paso

- **[`guia-integracion-copilot-brand-kit.md`](guia-integracion-copilot-brand-kit.md)**: Mapa 1 a 1 con las **8 tarjetas reales** de Copilot (`Templates`, `Images`, `Icons`, `Logos`, `Colors`, `Fonts`, `Brand voice`, `Skills`), bloque listo para copiar/pegar y solución a los errores típicos de carga manual.

## Archivos y paquetes incluidos

- [`copilot-upload/`](copilot-upload/README.md): Carpetas limpias listas para seleccionar con `Ctrl+A` sin archivos `.md` ni `.json` mezclados:
  - `01_Templates/` (`plantilla-gcp-copilot.pptx`)
  - `02_Images/` (10 fondos 16:9 limpios `.png` / `.jpg`, < 1.3 MB)
  - `03_Icons_PNG/` (18 iconos oficiales GCP 2026 `.png`)
  - `03_Icons_UI_SVG/` (20 iconos Material Symbols `.svg` con `fill="#5F6368"` inline)
  - `07_Skills/` (`gcp-executive-decks.zip` y `SKILL.md` nativos para la tarjeta **Skills**)
  - [`04_Iconos/`](copilot-upload/04_Iconos/README.md) (carpeta histórica completa con PNG + SVG + `README.md`)
- [`copilot-skill/gcp-executive-decks/SKILL.md`](copilot-skill/gcp-executive-decks/SKILL.md): Código fuente de la Skill oficial para Copilot Brand Kit.
- [`brand-tokens.json`](brand-tokens.json): Tokens estructurados (12 colores de tema, tintes de zonas de arquitectura, tipografías, reglas de marca y *Note steering*).
- [`01-colores.md`](01-colores.md) a [`06-notas-del-orador.md`](06-notas-del-orador.md): Referencia detallada por ámbito para copiar o documentar.
- [`manual-de-marca-gcp.md`](manual-de-marca-gcp.md), [`manual-de-marca-gcp.html`](manual-de-marca-gcp.html) y [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf): Manual completo listo para referencia o carga de lineamientos PDF.

## Flujo rápido en `m365.cloud.microsoft/create/brandkit`

1. **Templates:** sube **solo** `copilot-upload/01_Templates/plantilla-gcp-copilot.pptx`.
2. **Images:** selecciona todo con `Ctrl+A` en `copilot-upload/02_Images/`.
3. **Icons:** selecciona todo con `Ctrl+A` en `copilot-upload/03_Icons_PNG/`.
4. **Colors & Fonts:** ingresa los HEX de [`01-colores.md`](01-colores.md) y elige `Roboto` / `Aptos` integrado (o solo `.ttf` de `static/`).
5. **Brand voice & Skills:** pega el bloque de texto plano de [`05-voz-y-terminologia.md`](05-voz-y-terminologia.md) y sube `copilot-upload/07_Skills/gcp-executive-decks.zip`.
6. Haz clic en **Publish** (arriba a la derecha) y luego actívalo en PowerPoint desde el botón **`+`** -> **Select brand** + **Choose skills**.
