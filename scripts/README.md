# Scripts de automatización y validación (`scripts/`)

| Script | Propósito | Comando de ejemplo |
| :--- | :--- | :--- |
| [`import_assets.py`](import_assets.py) | Extrae los ZIP oficiales (Core 2026, Categoría 2026, Legacy opcional), prepara `brand-kit/copilot-upload/04_Iconos/` y copia fotos de referencia. | `python scripts/import_assets.py --source-dir <carpeta>` |
| [`import_material_symbols.py`](import_material_symbols.py) | Extrae selectivamente 97 SVG Outlined (48px), `.codepoints` (4,304 entradas) y `LICENSE` Apache 2.0 desde `material-design-icons-master.zip`. | `python scripts/import_material_symbols.py --zip <ruta_zip>` |
| [`fetch_gcp_images.py`](fetch_gcp_images.py) | Busca y descarga imágenes abiertas (Wikimedia, Openverse, NASA sin clave; Pexels, Unsplash, Pixabay con `.env`), soporta `--color` y `--aspect-16-9`, y regenera `manifest.json` + `docs/catalogo-imagenes.md`. | `python scripts/fetch_gcp_images.py --provider pexels --query "minimalist white office" --color "#FFFFFF" --aspect-16-9` |
| [`generate_catalog_docs.py`](generate_catalog_docs.py) | Genera `docs/catalogo-iconos-2026.md` y `docs/catalogo-material-symbols.md` desde sus `catalog.json`. | `python scripts/generate_catalog_docs.py` |
| [`build_template.py`](build_template.py) | Construye `templates/plantilla-gcp-2026.pptx` (14 diapositivas) y `templates/plantilla-gcp-copilot.pptx` (8 diapositivas). | `python scripts/build_template.py` |
| [`build_release_bundles.py`](build_release_bundles.py) | Genera los 5 paquetes ZIP de Release por audiencia (Humano, Copilot, IA, MCP y Legacy opcional) en `dist/releases/`. | `python scripts/build_release_bundles.py --version v1.0.0` |
| [`validate_repo.py`](validate_repo.py) | Verifica integridad de JSON, conteo de iconos, fondos, MCP stdio, enlaces Markdown, XML `.pptx` y navegación Q&A. | `python scripts/validate_repo.py` |

## Dependencias Python requeridas

- `python-pptx`
- `lxml`
- `Pillow` (opcional para utilidades gráficas; librería estándar suficiente para `import_assets.py`, `generate_catalog_docs.py` y `validate_repo.py`).
