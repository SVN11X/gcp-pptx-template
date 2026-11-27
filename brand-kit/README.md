# Kit de marcas para Microsoft Copilot y uso manual (`brand-kit/`)

Esta carpeta reúne todos los insumos para configurar un **Kit de marcas de Microsoft Copilot** orientado a Google Cloud, así como una versión legible para humanos y exportable a PDF.

## Archivos incluidos

- [`guia-integracion-copilot-brand-kit.md`](guia-integracion-copilot-brand-kit.md): Confirmación de alcance, SharePoint OAL, dónde vive cada instrucción y creación opcional de Agente en Copilot Studio.
- [`brand-tokens.json`](brand-tokens.json): Tokens estructurados (12 colores de tema, tintes de zonas de arquitectura, tipografías, reglas de marca y *Note steering*).
- [`01-colores.md`](01-colores.md) a [`06-notas-del-orador.md`](06-notas-del-orador.md): Contenidos listos para copiar y pegar en cada ámbito del Kit de marcas.
- [`copilot-upload/`](copilot-upload/README.md): Paquete de iconos 2026 (`04_Iconos/`) listo para subir a Copilot.
- [`manual-de-marca-gcp.md`](manual-de-marca-gcp.md): Versión Markdown completa del manual de marca.
- [`manual-de-marca-gcp.html`](manual-de-marca-gcp.html): Manual maquetado editable para imprimir a PDF.
- [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf): **PDF ya compilado y listo** para subir directamente al campo *Brand Guidelines PDF* de Microsoft Copilot.

## Flujo rápido para Microsoft Copilot Brand Kit

1. Sube [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf) directamente al campo *Brand Guidelines PDF* de Copilot (si editas el HTML, regenera el PDF con `python scripts/export_brand_manual_pdf.py`).
2. Sube [`templates/plantilla-gcp-copilot.pptx`](../templates/plantilla-gcp-copilot.pptx) (o [`plantilla-gcp-copilot.potx`](../templates/plantilla-gcp-copilot.potx)) con marcadores nativos y *Note steering*.
3. Carga los 12 colores HEX de [`01-colores.md`](01-colores.md) y los `.ttf` de `Roboto` y `Roboto Mono`.
4. Sube tu logotipo corporativo primero siguiendo [`03-logotipos.md`](03-logotipos.md) y los iconos de [`copilot-upload/04_Iconos/`](copilot-upload/04_Iconos).
5. Pega la voz de marca de [`05-voz-y-terminologia.md`](05-voz-y-terminologia.md).
