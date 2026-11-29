# Instrucciones para agentes de IA (`AGENTS.md`)

Este archivo define las reglas operativas para cualquier agente de código o redacción (Copilot, Gemini, Claude, Codex) que modifique o utilice este repositorio.

## Propósito del repositorio

Plantilla reutilizable de PowerPoint y Kit de marcas en **español** para presentaciones sobre **Google Cloud (GCP)**, pensada tanto para editores humanos como para generación asistida por IA.

## Reglas no negociables

1. **Idioma:** Todo el contenido orientado al usuario (documentación, plantillas `.pptx`, Brand Kit y prompts) debe estar en **español**, conservando en inglés únicamente los nombres oficiales de productos y servicios de Google Cloud (`BigQuery`, `Cloud Run`, `Compute Engine`, `Vertex AI`, `Google Kubernetes Engine (GKE)`, etc.).
2. **Sistema de iconos 2026 por defecto:** Usa siempre `assets/icons/catalog.json` (`core/` de 4 colores y `category/` de 2 colores). `legacy/` está deprecado desde 2026: solo se admiten los iconos del subconjunto `legacy_semantic` de `catalog.json`, cuando ningún icono 2026 expresa la función, aplicados a todo el grupo de tarjetas y nunca mezclando `core` con `legacy` en un mismo grupo.
3. **Tokens y metodología ejecutiva:** No inventes colores ni fuentes. Lee siempre `brand-kit/brand-tokens.json` (incluido `executive_design_system`), respeta las reglas de `scripts/ux_lint.py` y aplica las reglas de `docs/metodologia-presentaciones-ejecutivas.md` (titulares *Assertion-Evidence*, máximo 3 números ancla, Escenario vs. Diccionario en Notas del orador y Cierre circular).
4. **Créditos y marca:** Mantén intactas las atribuciones en `CREDITS.md` y el aviso de marca (no implicar respaldo oficial de Google LLC; la marca del autor/empresa siempre va primero).
5. **Fuente de verdad generada:**
   - Si modificas `assets/icons/catalog.json` o `assets/icons/material-symbols/catalog.json`, ejecuta `python scripts/generate_catalog_docs.py`.
   - Si necesitas capturar nuevas imágenes abiertas durante una conversación, usa `python scripts/fetch_gcp_images.py` (o la tool MCP `search_open_images`) para guardarlas en `assets/photos/collected/` con atribución automática en `assets/photos/manifest.json` y `docs/catalogo-imagenes.md`.
   - `scripts/build_template.py` renderiza `ai/ejemplo-plantilla-ejecutiva.json`. Si modificas `scripts/gcp_design.py`, `scripts/gcp_layouts.py`, `brand-kit/brand-tokens.json` o ese JSON, ejecuta `python scripts/build_template.py` y luego `python scripts/prepare_copilot_upload.py`.
6. **Verificación obligatoria antes de terminar:** Ejecuta `python scripts/validate_repo.py` y asegúrate de que termine con código `0`. Esa validación ejecuta también el linter `scripts/ux_lint.py` sobre la plantilla y los ejemplos.
7. **Modo aprendizaje y créditos generados:** En estudio de GCP usa `modo_uso` igual a `aprendizaje_gcp` (una idea por clic, siglas al pie, repasos). Los créditos no se muestran en las láminas: se generan en las notas del orador (cierre y cada lámina con foto) y en `CREDITS.md` con `python scripts/generate_catalog_docs.py`. No los escribas a mano.
8. **Términos sin glosario:** No crees lámina de glosario. Las siglas y conceptos en inglés van en la clave `terminos` y se explican una sola vez, como nota al pie de la lámina donde aparecen por primera vez.
9. **Iconos de capítulo:** Usa Material Symbols mediante la clave `icono` en `capitulos`. Los iconos de GCP siguen siendo la regla para productos y servicios.
10. **Ahorra tokens:** Ejecuta `python scripts/inspect_deck.py` (una línea de texto por lámina) antes de renderizar imágenes.
11. **Codificación de archivos en Windows:** Lee y escribe archivos de texto siempre en `UTF-8` con saltos de línea `LF`.
