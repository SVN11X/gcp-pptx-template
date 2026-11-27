# Instrucciones para agentes de IA (`AGENTS.md`)

Este archivo define las reglas operativas para cualquier agente de código o redacción (Copilot, Gemini, Claude, Codex) que modifique o utilice este repositorio.

## Propósito del repositorio

Plantilla reutilizable de PowerPoint y Kit de marcas en **español** para presentaciones sobre **Google Cloud (GCP)**, pensada tanto para editores humanos como para generación asistida por IA.

## Reglas no negociables

1. **Idioma:** Todo el contenido orientado al usuario (documentación, plantillas `.pptx`, Brand Kit y prompts) debe estar en **español**, conservando en inglés únicamente los nombres oficiales de productos y servicios de Google Cloud (`BigQuery`, `Cloud Run`, `Compute Engine`, `Vertex AI`, `Google Kubernetes Engine (GKE)`, etc.).
2. **Sistema de iconos 2026 por defecto:** Usa siempre `assets/icons/catalog.json` (`core/` de 4 colores y `category/` de 2 colores). Nunca recomiendes ni insertes iconos de `assets/icons/legacy/` en plantillas o ejemplos nuevos; `legacy/` es estrictamente opcional y está deprecado desde 2026.
3. **Tokens y metodología ejecutiva:** No inventes colores ni fuentes. Lee siempre `brand-kit/brand-tokens.json` y aplica las reglas de `docs/metodologia-presentaciones-ejecutivas.md` (titulares *Assertion-Evidence*, máximo 3 números ancla, Escenario vs. Diccionario en Notas del orador y Cierre circular).
4. **Créditos y marca:** Mantén intactas las atribuciones en `CREDITS.md` y el aviso de marca (no implicar respaldo oficial de Google LLC; la marca del autor/empresa siempre va primero).
5. **Fuente de verdad generada:**
   - Si modificas `assets/icons/catalog.json` o `assets/icons/material-symbols/catalog.json`, ejecuta `python scripts/generate_catalog_docs.py`.
   - Si necesitas capturar nuevas imágenes abiertas durante una conversación, usa `python scripts/fetch_gcp_images.py` (o la tool MCP `search_open_images`) para guardarlas en `assets/photos/collected/` con atribución automática en `assets/photos/manifest.json` y `docs/catalogo-imagenes.md`.
   - Si modificas `scripts/build_template.py` o `brand-kit/brand-tokens.json`, ejecuta `python scripts/build_template.py` para regenerar ambos archivos `.pptx`.
6. **Verificación obligatoria antes de terminar:** Ejecuta `python scripts/validate_repo.py` y asegúrate de que termine con código `0`.
7. **Codificación de archivos en Windows:** Lee y escribe archivos de texto siempre en `UTF-8` con saltos de línea `LF`.
