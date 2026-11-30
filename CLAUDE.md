# Guía para Claude (`CLAUDE.md`)

Sigue íntegramente las reglas definidas en [`AGENTS.md`](AGENTS.md).

Para redactar presentaciones o prompts orientados al usuario sobre Google Cloud usando este repositorio, aplica además las reglas de [`ai/instrucciones-sistema.md`](ai/instrucciones-sistema.md) y valida cualquier cambio técnico con `python scripts/validate_repo.py`.

El esquema vigente es [`ai/esquema-presentacion.json`](ai/esquema-presentacion.json) v3, que usa los 12 masters (M01 a M12) del sistema *Google Cloud Executive*. Revisa el resultado con `python scripts/ux_lint.py` (acepta un `.pptx` o un `.json`) y confirma todo con `python scripts/validate_repo.py`.

Para revisar un archivo ahorrando tokens usa `python scripts/inspect_deck.py` (una línea de texto por lámina) y `python scripts/preview_deck.py` (hojas de contacto PNG en Windows con PowerPoint) antes de renderizar imágenes. Para revisar animaciones usa `python scripts/snap_slideshow.py` (captura la presentación real antes y después de cada clic).
