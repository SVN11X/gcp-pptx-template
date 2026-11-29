# Guía para Gemini (`GEMINI.md`)

Sigue íntegramente las reglas definidas en [`AGENTS.md`](AGENTS.md).

Para diseñar presentaciones o generar JSON de diapositivas sobre Google Cloud usando este repositorio, consulta [`ai/instrucciones-sistema.md`](ai/instrucciones-sistema.md), [`ai/esquema-presentacion.json`](ai/esquema-presentacion.json) y [`assets/icons/catalog.json`](assets/icons/catalog.json). Verifica siempre con `python scripts/validate_repo.py`.

El esquema vigente es la versión 3 de `ai/esquema-presentacion.json`, con los 12 masters (M01 a M12) del sistema *Google Cloud Executive*. Revisa el resultado con `python scripts/ux_lint.py` y confirma todo con `python scripts/validate_repo.py`.

Para revisar un archivo ahorrando tokens usa `python scripts/inspect_deck.py` (una línea de texto por lámina) y `python scripts/preview_deck.py` (hojas de contacto PNG en Windows con PowerPoint) antes de renderizar imágenes.
