# Servidor MCP del repositorio (`mcp/`)

Este directorio incluye un servidor **Model Context Protocol (MCP)** local en Python puro (sin dependencias externas) para que Claude Desktop, Claude Code, VS Code / GitHub Copilot, Cursor, Gemini CLI o Antigravity consulten directamente el Brand Kit GCP 2026, los iconos vigentes y la metodología de 4 fases.

## Herramientas expuestas por `mcp/server.py`

| Herramienta | Propósito |
| :--- | :--- |
| `lookup_gcp_icon(query)` | Devuelve el icono Core (4 colores) o Categoría (2 colores) vigente en 2026 para cualquier servicio GCP. |
| `search_material_symbols(query, limit)` | Busca entre los 97 SVG Material Symbols incluidos y el índice oficial de 4,304 codepoints. |
| `get_brand_tokens()` | Entrega `brand-kit/brand-tokens.json` (12 colores PowerPoint, 9 zonas de diagramas, tipografías, reglas narrativas). |
| `get_slide_steering(slide_number)` | Devuelve las reglas de *Note steering* y Diccionario para una lámina (1–8) o todas (`0`). |
| `get_narrative_prompt()` | Entrega el prompt completo de 4 fases (`ai/prompt-arquitecto-narrativo.md`). |
| `list_repository_images(group)` | Lista los fondos editoriales, referencias Unsplash y fotos abiertas en `assets/photos/manifest.json` con autor y licencia. |
| `search_open_images(query, provider, limit)` | Busca en vivo imágenes abiertas (Wikimedia Commons, Openverse, NASA sin clave; Pexels/Unsplash/Pixabay con `.env`) y entrega comando `16:9`. |
| `get_example_deck_json()` | Entrega `ai/ejemplo-presentacion.json` y el comando `scripts/render_from_json.py` para compilar `.pptx` automáticamente. |

## Prueba rápida local

```bash
python mcp/server.py
```

Para configurar este servidor junto con **Google Developer Knowledge MCP**, **Office-PowerPoint-MCP-Server** y el acceso de archivos, revisa [`mcp-config.example.json`](mcp-config.example.json) y la guía completa en [`docs/mcp-integraciones.md`](../docs/mcp-integraciones.md).
