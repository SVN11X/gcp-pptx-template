# Flujo y prompts para Gemini

## Opción A: Crear un Gem dedicado en Gemini

1. Crea un Gem nuevo y pega el contenido completo de [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md) en las instrucciones.
2. Adjunta como archivos de conocimiento:
   - [`assets/icons/catalog.json`](../../assets/icons/catalog.json)
   - [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json)
   - [`CREDITS.md`](../../CREDITS.md)

## Opción B: Prompt directo en chat o Gemini CLI

> Lee [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md), [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json) y [`assets/icons/catalog.json`](../../assets/icons/catalog.json).  
> Genera la especificación JSON válida según [`ai/esquema-presentacion.json`](../esquema-presentacion.json) para una presentación de **[tema de la solución en GCP]** dirigida a **[audiencia]**.  
> Indica exactamente qué icono `core` o `category` de 2026 corresponde a cada servicio (nunca iconos `legacy`) e incluye el texto de notas del orador y créditos.
