# Flujo y prompts para Gemini

## Opción A: Crear un Gem dedicado en Gemini

1. Crea un Gem nuevo y pega el contenido de [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) (flujo interactivo de 4 fases) o [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md) (reglas directas).
2. Adjunta como archivos de conocimiento:
   - [`assets/icons/catalog.json`](../../assets/icons/catalog.json)
   - [`assets/icons/material-symbols/catalog.json`](../../assets/icons/material-symbols/catalog.json)
   - [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json)
   - [`CREDITS.md`](../../CREDITS.md)

## Opción B: Prompt directo en 4 fases (Gemini / Gemini CLI)

> Sigue el protocolo completo de [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) usando los tokens de [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json) y los catálogos 2026 (`assets/icons/catalog.json` y `assets/icons/material-symbols/catalog.json`).  
> Completa la FASE 1 (Diagnóstico) y FASE 2 (Plano narrativo con tabla) para una presentación de **[tema de la solución en GCP]** dirigida a **[audiencia]**, y detente para pedir mi aprobación antes de generar el JSON conforme a [`ai/esquema-presentacion.json`](../esquema-presentacion.json).
