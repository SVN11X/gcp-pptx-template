# Uso con herramientas de IA (`ai/`)

Este repositorio está estructurado para que **Microsoft Copilot**, **Gemini**, **Claude**, **ChatGPT** y agentes de código generen presentaciones de alto impacto sobre **Google Cloud (2026)** combinando iconos vigentes, tokens cromáticos exactos y narrativa ejecutiva *Assertion-Evidence*.

## Archivos disponibles

- [`prompt-arquitecto-narrativo.md`](prompt-arquitecto-narrativo.md): Prompt completo de **4 fases** (Diagnóstico -> Plano narrativo con aprobación -> Construcción -> Auditoría QA) listo para copiar en Gemini, Claude o ChatGPT.
- [`instrucciones-sistema.md`](instrucciones-sistema.md): Reglas compactas de sistema (*System Prompt*) para Gems, Projects o Custom GPTs.
- [`esquema-presentacion.json`](esquema-presentacion.json): JSON Schema compatible con el flujo ejecutivo 2026 (titulares como hallazgos, tesis central + cierre circular, números ancla, micro-justificación, glosario discreto, notas del orador y anexos Q&A).
- [`ejemplo-presentacion.json`](ejemplo-presentacion.json): Ejemplo completo listo para compilar a `.pptx` con `python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output dist/ejemplo.pptx`.
- [`prompts/copilot-powerpoint.md`](prompts/copilot-powerpoint.md): Guía y prompts para Microsoft Copilot en PowerPoint (con Brand Kit cargado).
- [`prompts/gemini.md`](prompts/gemini.md): Flujo recomendado con Gemini (Canvas, Gems o CLI).
- [`prompts/claude.md`](prompts/claude.md): Flujo recomendado con Claude (Projects o Claude Code).

## Reglas críticas para cualquier IA

1. Redactar titulares como **hallazgos/conclusiones** (*Assertion-Evidence*) y mantener máximo **1 a 3 números ancla** por lámina, enviando el detalle crudo a Notas del orador.
2. Usar **siempre** el sistema de iconos 2026 (`assets/icons/catalog.json` + `assets/icons/material-symbols/catalog.json`). Nunca proponer `assets/icons/legacy/` en diseños nuevos.
3. Usar únicamente los tokens cromáticos de [`brand-kit/brand-tokens.json`](../brand-kit/brand-tokens.json).
4. Respetar la voz de marca (*Google Developer Documentation Style Guide*), el co-branding (marca del usuario primero) y los créditos en [`CREDITS.md`](../CREDITS.md).
