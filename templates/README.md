# Plantillas PowerPoint (`templates/`)

Esta carpeta contiene las dos versiones listas para usar de la plantilla de Google Cloud (sistema visual e iconos 2026):

| Archivo | Diapositivas | Uso recomendado |
| :--- | :---: | :--- |
| [`plantilla-gcp-2026.pptx`](plantilla-gcp-2026.pptx) | 14 | **Uso humano directo en PowerPoint.** Incluye las 8 diapositivas base con titulares *Assertion-Evidence* y cierre circular + Mapa mental en lenguaje humano + Honestidad estratégica + Anexo Q&A interactivo + kit de diagramación y portada oscura con créditos. |
| [`plantilla-gcp-copilot.pptx`](plantilla-gcp-copilot.pptx) | 8 | **Carga en Microsoft Copilot Brand Kit.** Marcadores nativos del Patrón de Diapositivas (`Title Slide` / `Title Only`), orientación multinivel, micro-glosarios y *Note steering* + Diccionario técnico en Notas. |
| [`plantilla-gcp-copilot.potx`](plantilla-gcp-copilot.potx) | 8 | **Plantilla nativa PowerPoint (`.potx`)** equivalente a `plantilla-gcp-copilot.pptx` para bibliotecas OAL de SharePoint / Microsoft 365. |

## Regeneración reproducible

Ambas presentaciones se generan de forma determinista desde Python leyendo `brand-kit/brand-tokens.json` y `assets/icons/catalog.json`:

```bash
python scripts/build_template.py
```

## Requisitos visuales incluidos en el tema XML

- Formato panorámico **16:9** (`13.333" × 7.5"`).
- Esquema de color `Google Cloud Ecosystem 2026` incrustado en `ppt/theme/theme1.xml` con los 12 valores HEX exactos.
- Esquema tipográfico `Roboto` (con instrucciones de respaldo `Aptos` / `Segoe UI` para PowerPoint Web).
- Notas del orador (*Note steering*) completas en todas las diapositivas.
