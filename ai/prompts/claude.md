# Flujo y prompts para Claude

## Opción A: Claude Projects

1. Crea un Proyecto en Claude e inserta [`ai/instrucciones-sistema.md`](../instrucciones-sistema.md) en *Project Instructions*.
2. Añade al conocimiento del proyecto [`assets/icons/catalog.json`](../../assets/icons/catalog.json) y [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json).

## Opción B: Generar un `.pptx` personalizado con Claude Code o scripts

> Usando [`scripts/build_template.py`](../../scripts/build_template.py) y [`assets/icons/catalog.json`](../../assets/icons/catalog.json) como base, genera una nueva presentación sobre **[caso de uso en Google Cloud]** aplicando exactamente los 12 colores de [`brand-kit/brand-tokens.json`](../../brand-kit/brand-tokens.json), iconos 2026 reales en PNG y notas del orador (*Note steering*). Al finalizar, valida el archivo generado con `python scripts/validate_repo.py`.
