# Fotografías y fondos editoriales (`assets/photos/`)

La estética visual de Google Cloud prioriza composiciones **luminosas, limpias, geométricas y centradas en las personas**, evitando fondos oscuros saturados o clichés estilo "Matrix".

## 1. Fondos editoriales 16:9 libres de marcas (`bg-*.png`)

Listos para portadas, separadores de sección y fondos de Copilot Brand Kit sin restricciones de marcas comerciales de terceros (licencia [MIT](../../LICENSE)):

| Archivo | Uso recomendado | Estilo cromático |
| :--- | :--- | :--- |
| `bg-portada-clara-arquitectura.png` | Portadas corporativas claras con texto `#1F1F1F` a la izquierda | Arquitectura minimalista blanca y vidrio con luz natural |
| `bg-gradiente-azul-material.png` | Portadas de producto, resúmenes ejecutivos o secciones de arquitectura | Base `#FFFFFF` con curvas sutiles `#4285F4` y `#34A853` a la derecha |
| `bg-infraestructura-cloud-limpia.png` | Láminas de modernización de infraestructura o migración | Centro de datos luminoso limpio con iluminación azul suave |
| `bg-portada-oscura-geometrica.png` | Portadas oscuras (`#1F1F1F`) usando logotipos invertidos en blanco | Geometría mate carbón con acentos sutiles `#4285F4` y `#34A853` |

## 2. Fotografías abiertas capturadas de Internet (`collected/`)

Capturadas mediante [`scripts/fetch_gcp_images.py`](../../scripts/fetch_gcp_images.py) (APIs públicas de **Wikimedia Commons**, **Openverse** y **NASA** sin clave API; además de **Pexels**, **Unsplash** y **Pixabay** con claves gratuitas en `.env` y filtro por `--color` y `--aspect-16-9`). El inventario completo con autores, licencias, hashes SHA-256 y URLs fuente vive en [`manifest.json`](manifest.json) y [`docs/catalogo-imagenes.md`](../../docs/catalogo-imagenes.md).

Consulta el paso a paso para obtener y configurar claves gratuitas en [`docs/guia-captura-imagenes-apis.md`](../../docs/guia-captura-imagenes-apis.md):

```bash
# Buscar sin descargar
python scripts/fetch_gcp_images.py --provider wikimedia --query "Google Cloud data center" --search-only

# Descargar en 16:9 exacto y regenerar manifest.json + catalogo-imagenes.md
python scripts/fetch_gcp_images.py --provider pexels --query "minimalist white office architecture" --color "#FFFFFF" --aspect-16-9 --limit 4
```

Copia [`.env.example`](../../.env.example) a `.env` para habilitar `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY` y `PIXABAY_API_KEY`.

## 3. Fotografías de referencia de Unsplash (`ref-*.jpg`)

| Archivo | Uso sugerido | Fuente y aviso de marca |
| :--- | :--- | :--- |
| `ref-pizarra-arquitectura-gcp.jpg` | Referencia visual de taller en pizarra (muestra nombres e iconos legacy) | [Unsplash](https://unsplash.com/) — Licencia Unsplash |
| `ref-logo-gcp-oscuro.jpg` | Referencia visual de portada oscura; respetar reglas de co-branding | [Unsplash](https://unsplash.com/) — Licencia Unsplash (contiene logotipo Google Cloud) |
| `ref-movil-logo-gcp.jpg` | Referencia fotográfica corporativa; respetar reglas de co-branding | [Unsplash](https://unsplash.com/) — Licencia Unsplash (contiene logotipos Google Cloud y Google) |

> **Regla de marca:** Las imágenes con el logotipo de Google Cloud protagónico (`ref-logo-gcp-oscuro.jpg` y `ref-movil-logo-gcp.jpg`) no deben sugerir respaldo oficial de Google hacia tu empresa ni reemplazar el co-branding donde tu marca va primero. Para uso externo sin restricciones, prefiere los fondos `bg-*.png` o colecciones verificadas de Unsplash sin logotipos.

## 4. Colecciones verificadas en Unsplash y consultas recomendadas

- **Arquitectura minimalista blanca:** [unsplash.com/s/photos/minimalist-architecture](https://unsplash.com/s/photos/minimalist-architecture) (`"minimalist white geometric architecture"`, `"modern glass building daylight"`)
- **Centros de datos limpios:** [unsplash.com/s/photos/data-center](https://unsplash.com/s/photos/data-center) (`"modern data center clean lighting"`, `"server rack blue light clean"`)
- **Oficinas y escritorios limpios:** [unsplash.com/s/photos/office](https://unsplash.com/s/photos/office) y [unsplash.com/s/photos/minimal-desk-setup](https://unsplash.com/s/photos/minimal-desk-setup) (`"software engineers collaborating bright office"`)
- **Gradientes abstractos azules:** [unsplash.com/s/photos/gradient-background](https://unsplash.com/s/photos/gradient-background) (`"clean blue abstract gradient"`)

Consulta las atribuciones completas en [CREDITS.md](../../CREDITS.md).
