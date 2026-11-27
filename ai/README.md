# Uso con herramientas de IA (`ai/`)

Este repositorio está estructurado para que **Microsoft Copilot**, **Gemini**, **Claude**, **ChatGPT** y agentes de código puedan generar presentaciones coherentes con el sistema visual de **Google Cloud (2026)** sin inventar colores, tipografías ni iconos deprecados.

## Archivos disponibles

- [`instrucciones-sistema.md`](instrucciones-sistema.md): Prompt universal de sistema listo para copiar y pegar en cualquier modelo (Gemini, Claude, ChatGPT).
- [`esquema-presentacion.json`](esquema-presentacion.json): JSON Schema para que una IA devuelva la estructura de las 8 diapositivas lista para revisión o automatización con `python-pptx`.
- [`prompts/copilot-powerpoint.md`](prompts/copilot-powerpoint.md): Guía y prompts para Microsoft Copilot en PowerPoint (con Brand Kit cargado).
- [`prompts/gemini.md`](prompts/gemini.md): Flujo recomendado con Gemini (Canvas, Gems o CLI).
- [`prompts/claude.md`](prompts/claude.md): Flujo recomendado con Claude (Projects o Artifacts).

## Reglas críticas para cualquier IA

1. Usar **siempre** el sistema de iconos 2026 (`assets/icons/catalog.json`): 19 Core + 26 Categoría. Nunca proponer `assets/icons/legacy/` en diseños nuevos.
2. Usar únicamente los tokens cromáticos de [`brand-kit/brand-tokens.json`](../brand-kit/brand-tokens.json).
3. Respetar la voz de marca (*Google Developer Documentation Style Guide*) y el co-branding (marca del usuario primero).
4. Incluir siempre los créditos indicados en [`CREDITS.md`](../CREDITS.md).
