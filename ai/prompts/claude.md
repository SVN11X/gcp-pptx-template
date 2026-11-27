# Flujo y prompts para Claude

## Opción A: Claude Projects

1. Crea un Proyecto en Claude e inserta [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) o [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md) en *Project Instructions*.
2. Añade al conocimiento del proyecto [`assets/icons/catalog.json`](../../assets/icons/catalog.json), [`assets/icons/material-symbols/catalog.json`](../../assets/icons/material-symbols/catalog.json) y [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json).

## Opción B: Diseñar en 4 fases y generar `.pptx` con Claude Code

> Empieza por la FASE 1 y FASE 2 definidas en [`ai/prompt-arquitecto-narrativo.md`](../prompt-arquitecto-narrativo.md) para una presentación sobre **[caso de uso en Google Cloud]**. Una vez apruebe la tabla de guion, genera el `.pptx` extendiendo [`scripts/build_template.py`](../../scripts/build_template.py) con iconos 2026, titulares Assertion-Evidence, anexos Q&A interactivos y notas del orador (Diccionario). Valida al final con `python scripts/validate_repo.py`.
