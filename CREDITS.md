# Créditos, atribuciones y cumplimiento de marca

Este repositorio combina plantillas propias, scripts de automatización y recursos oficiales o abiertos del ecosistema Google Cloud. Mantén siempre esta sección de créditos y respeta las directrices de uso de marca al reutilizar o distribuir presentaciones generadas con esta plantilla.

> **Aviso legal y de marca (Google Cloud):**
> Este proyecto es una plantilla comunitaria independiente y **no es un producto oficial ni cuenta con respaldo de Google LLC**. Los nombres de productos, iconos y logotipos de Google Cloud pertenecen a Google LLC. Su uso está permitido únicamente para referirse fielmente a los servicios de Google Cloud en diagramas técnicos, propuestas o materiales de co-branding autorizados (vía *Partner Marketing Hub*).
>
> - Coloca **siempre tu marca primero** y luego Google Cloud cuando presentes soluciones propias sobre GCP.
> - No modifiques colores, proporciones ni agregues sombras o efectos a los iconos o logotipos oficiales.
> - Google Cloud, BigQuery, Vertex AI, Cloud Run, GKE y los logotipos relacionados son marcas de Google LLC. Este repositorio es una plantilla comunitaria independiente, sin afiliación ni respaldo de Google.
> - No utilices este estilo ni los iconos para hacer pasar un documento de terceros como documentación oficial de Google.

---

## 1. Recursos oficiales de Google Cloud

| Recurso | Autor / Titular | Fuente oficial | Términos / Uso en este repositorio |
| :--- | :--- | :--- | :--- |
| **Google Cloud Product Icons (Sistema 2025/2026)** | Google LLC | [cloud.google.com/icons](https://cloud.google.com/icons) | Conjuntos `core/` (19 iconos, 4 colores) y `category/` (26 iconos, 2 colores) incluidos en `assets/icons/core/` y `assets/icons/category/` como estándar predeterminado. |
| **Guía PDF: Google Cloud product icons (Actualizado: mayo 2026)** | Google LLC | [cloud.google.com/icons](https://cloud.google.com/icons) | Fuente oficial del mapeo entre productos de GCP e iconos *Core* o de *Categoría* codificado en `assets/icons/catalog.json` y `docs/catalogo-iconos-2026.md`. |
| **Iconos Legacy de consola (2 tonos azul)** | Google LLC | [cloud.google.com/icons](https://cloud.google.com/icons) | Conjunto `legacy/` (216 iconos) en `assets/icons/legacy/` catalogado con descripción y reemplazo en [`docs/catalogo-iconos-legacy.md`](docs/catalogo-iconos-legacy.md). **Deprecados desde 2026** según la guía oficial de Google Cloud. En las plantillas solo se usa el subconjunto aprobado `legacy_semantic` de `assets/icons/catalog.json`, nunca mezclado con `core/` en un mismo grupo. |
| **Google Cloud Official Icons and Solution Architectures (deck de referencia)** | Google LLC | [docs.cloud.google.com/architecture](https://docs.cloud.google.com/architecture) | Referencia visual para zonas de red, tarjetas de servicio, conectores direccionales y flujos de arquitectura izquierda a derecha. |
| **Cloud Architecture Center** | Google LLC | [docs.cloud.google.com/architecture](https://docs.cloud.google.com/architecture) | Patrones oficiales de arquitectura de referencia para soluciones empresariales en GCP. |
| **Google Developer Documentation Style Guide** | Google LLC | [developers.google.com/style](https://developers.google.com/style) | Base para las reglas de voz, tono, redacción directa y nomenclatura oficial en `brand-kit/05-voz-y-terminologia.md`. |

---

## 2. Iconografía complementaria y tipografías abiertas

| Recurso | Autor / Titular | Fuente oficial | Licencia |
| :--- | :--- | :--- | :--- |
| **Material Design Icons / Material Symbols** | Google LLC (`google/material-design-icons`) | [github.com/google/material-design-icons](https://github.com/google/material-design-icons) y [fonts.google.com/icons](https://fonts.google.com/icons) | Apache License 2.0 ([copia local](assets/icons/material-symbols/LICENSE-APACHE-2.0.txt)). En las láminas se dibujan como formas vectoriales nativas con `scripts/svg_icons.py`. Se incluyen 155 SVG Outlined (48px) en `assets/icons/material-symbols/svg/` (se pueden descargar más con `scripts/fetch_material_symbols.py` desde el repositorio oficial, Apache 2.0), sus 155 copias UI en `brand-kit/copilot-upload/03_Icons_UI_SVG/ms-*.svg`, el índice completo `material-symbols-outlined.codepoints` (4,304 símbolos) y el bundle completo en GitHub Releases (`gcp-material-symbols-completo-<ver>.zip`). |
| **Iconos complementarios de comunidad e identidad histórica (`assets/icons/community/`)** | SVG Repo / Colaboradores | [svgrepo.com](https://www.svgrepo.com/) | Tres iconos adicionales no duplicados (`gcp-folder`, `gcp-folder-opened` y el logotipo hexagonal histórico `gcp-logo-hexagonal-legacy` previo a 2020; los otros 215 del paquete `google-cloud-solutions-icons` ya existían idénticos en `assets/icons/legacy/`). Uso sujeto al aviso de marca de Google LLC: no sustituyen los iconos 2026 en diagramas de producto ni deben subirse a *Logos* de Copilot. |
| **Plus Jakarta Sans** | Copyright 2020 The Plus Jakarta Sans Project Authors | [github.com/tokotype/PlusJakartaSans](https://github.com/tokotype/PlusJakartaSans) y [fonts.google.com/specimen/Plus+Jakarta+Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans) | SIL OFL 1.1 ([licencia local](assets/fonts/plus-jakarta-sans/LICENSE.txt)). Tipografía principal. Se incluyen 4 fuentes estáticas `.ttf` (Regular, Medium, SemiBold y Bold) en `assets/fonts/plus-jakarta-sans/` y `brand-kit/copilot-upload/05_Fonts/`. |
| **Roboto** | Copyright 2011 The Roboto Project Authors | [github.com/googlefonts/roboto-2](https://github.com/googlefonts/roboto-2) y [fonts.google.com/specimen/Roboto](https://fonts.google.com/specimen/Roboto) | SIL OFL 1.1 ([licencia local](assets/fonts/roboto/LICENSE.txt)). Tipografía alternativa. Se incluyen 5 fuentes estáticas `.ttf` en `assets/fonts/roboto/` y `brand-kit/copilot-upload/05_Fonts/`. |
| **Roboto Mono** | Copyright 2015 The Roboto Mono Project Authors | [github.com/googlefonts/RobotoMono](https://github.com/googlefonts/RobotoMono) y [fonts.google.com/specimen/Roboto+Mono](https://fonts.google.com/specimen/Roboto+Mono) | SIL OFL 1.1 ([licencia local](assets/fonts/roboto-mono/LICENSE.txt)). Para cifras y código. Se incluyen 3 fuentes estáticas `.ttf` en `assets/fonts/roboto-mono/` y `brand-kit/copilot-upload/05_Fonts/`. |

### Gráficos decorativos originales

Los arcos, degradados y formas geométricas decorativas del sistema *Google Cloud Executive* son **100 % originales** y se generan en código (`scripts/gcp_design.py`: `cover_decoration` y `section_decoration`) bajo la licencia [MIT](LICENSE). Se inspiran únicamente en principios generales del diseño moderno en la nube y de Material Design. No se copió ni extrajo ninguna imagen de presentaciones de terceros ni de plantillas "Proprietary".

### Créditos fuera de las láminas

Las láminas no muestran créditos porque estorban. El render escribe en las notas del orador del cierre (`M12_Decision_Closure`) las tipografías, conjuntos de iconos, Material Symbols y fotografías que el archivo realmente usa, y en las notas de cada lámina con foto su autor, licencia y fuente. `scripts/ux_lint.py` (regla R9) lo comprueba. El bloque siguiente, generado por `scripts/generate_catalog_docs.py`, registra en el repositorio el origen de cada recurso usado por las presentaciones de ejemplo. Los iconos de capítulo son Material Symbols recoloreados como vectores.

---

## 3. Herramientas y buscadores recomendados

| Recurso | Propósito | Enlace | Notas de atribución |
| :--- | :--- | :--- | :--- |
| **draw.io / Diagrams.net** | Diagramas vectoriales editables con librería oficial *Google Cloud Platform* | [app.diagrams.net](https://app.diagrams.net) | Software libre (Apache 2.0); las formas de GCP mantienen sus términos de marca. |
| **GCP Icons Search** | Búsqueda rápida de iconos de GCP | [gcpicons.com](https://gcpicons.com) | Herramienta de consulta rápida; verifica siempre contra el catálogo 2026 antes de usar iconos antiguos. |
| **Unsplash y Pexels** | Fotografía luminosa libre para portadas y contextos corporativos | [unsplash.com](https://unsplash.com) · [pexels.com](https://pexels.com) | Acredita al fotógrafo cuando corresponda según la licencia de cada fotografía descargada. |

---

## 4. Fotografías y fondos incluidos (`assets/photos/`)

### A. Fotografías de referencia proporcionadas (`ref-*.jpg`)

Las siguientes tres fotografías fueron proporcionadas desde **Unsplash** ([unsplash.com](https://unsplash.com/)) bajo la **Licencia Unsplash** (uso gratuito comercial y no comercial; consulta los términos en [unsplash.com/license](https://unsplash.com/license)). Conservan el aviso de marca de Google LLC cuando muestran logotipos de Google Cloud:

| Archivo en el repositorio | Descripción | Fuente y Licencia | Aviso de marca |
| :--- | :--- | :--- | :--- |
| `assets/photos/ref-pizarra-arquitectura-gcp.jpg` | Pizarra con imanes de arquitectura legacy de GCP (referencia visual) | [Unsplash](https://unsplash.com/) — Licencia Unsplash (autor no especificado; puedes añadir `@usuario` si lo conservas) | Muestra nombres e iconos legacy de GCP. |
| `assets/photos/ref-logo-gcp-oscuro.jpg` | Logotipo tridimensional de Google Cloud sobre superficie gris carbón | [Unsplash](https://unsplash.com/) — Licencia Unsplash | **Uso restringido por marca:** muestra el logotipo de Google Cloud de forma protagónica; respetar reglas de co-branding. |
| `assets/photos/ref-movil-logo-gcp.jpg` | Teléfono sobre escritorio de madera mostrando el logotipo de Google Cloud | [Unsplash](https://unsplash.com/) — Licencia Unsplash | **Uso restringido por marca:** muestra los logotipos de Google Cloud y Google. |

### B. Fondos editoriales 16:9 limpios sin marcas de terceros (`bg-*.png`)

Generados específicamente para este repositorio como fondos libres de marcas comerciales externas y listos para presentaciones con clientes bajo licencia [MIT](LICENSE):

- `assets/photos/bg-portada-clara-arquitectura.png` (arquitectura minimalista luminosa)
- `assets/photos/bg-gradiente-azul-material.png` (curvas Material Design en azul `#4285F4` y verde `#34A853` sobre blanco)
- `assets/photos/bg-infraestructura-cloud-limpia.png` (centro de datos moderno luminoso)
- `assets/photos/bg-portada-oscura-geometrica.png` (fondo oscuro `#1F1F1F` con acentos geométricos sutiles)

### C. Fotografías capturadas de fuentes abiertas (`assets/photos/collected/`)

Capturadas mediante [`scripts/fetch_gcp_images.py`](scripts/fetch_gcp_images.py) desde APIs públicas sancionadas (**Wikimedia Commons**, **Openverse** y **NASA Image Library**, además de soporte opcional mediante `.env` para **Pexels**, **Unsplash** y **Pixabay**) con verificación de licencia compatible con uso comercial. Cada archivo conserva su autor, enlace original y licencia exacta en [`assets/photos/manifest.json`](assets/photos/manifest.json) y [`docs/catalogo-imagenes.md`](docs/catalogo-imagenes.md).

---

<!-- example-assets:start -->
### Recursos usados en las presentaciones de ejemplo (generado por `scripts/generate_catalog_docs.py`)

Las láminas no muestran créditos para no estorbar. Cada recurso queda registrado aquí con su origen y, en el caso de las fotos, también en las notas del orador de la lámina donde aparece.

| Fotografía | Autor | Licencia | Fuente |
| :--- | :--- | :--- | :--- |
| `assets/photos/collected/unsplash-a-close-up-of-a-network-switch-box.jpg` | Dimitri Karastelev | Unsplash License | https://unsplash.com/photos/a-close-up-of-a-network-switch-box-pl6My-v7gnE |
| `assets/photos/collected/unsplash-two-people-working-on-computer-code-at-monitors-in-a-br.jpg` | Compagnons | Unsplash License | https://unsplash.com/photos/people-coding-at-monitors-in-workspace-Im_cQ6hQo10 |
| `assets/photos/collected/wikimedia-google-data-center-the-dalles.jpg` | Visitor7 | CC BY-SA 3.0 | https://commons.wikimedia.org/wiki/File:Google_Data_Center,_The_Dalles.jpg |
| `assets/photos/collected/wikimedia-technician-with-laptop-working-on-server-rack-at-nersc.jpg` | Derrick Coetzee from Berkeley, CA, USA | CC0 | https://commons.wikimedia.org/wiki/File:Technician_with_laptop_working_on_server_rack_at_NERSC.jpg |

Iconos de concepto y de capítulo (Material Symbols, Apache 2.0, descargados de [github.com/google/material-design-icons](https://github.com/google/material-design-icons) con `scripts/fetch_material_symbols.py`): `account_tree`, `alt_route`, `analytics`, `architecture`, `attach_money`, `bolt`, `build`, `check_circle`, `checklist`, `code`, `corporate_fare`, `database`, `dataset`, `deployed_code`, `directions_walk`, `edit_note`, `energy_savings_leaf`, `event_repeat`, `fact_check`, `flag`, `hard_drive`, `host`, `hub`, `insights`, `lan`, `local_cafe`, `low_priority`, `menu_book`, `public`, `query_stats`, `quiz`, `receipt_long`, `rocket_launch`, `savings`, `school`, `shield`, `shield_lock`, `sync`, `terminal`, `trending_up`, `vpn_key`, `warning`, `widgets`, `workspace_premium`.

Iconos de producto (Google Cloud, [cloud.google.com/icons](https://cloud.google.com/icons)): `category/data-analytics`, `core/bigquery`, `core/cloud-run`, `core/cloud-storage`, `core/compute-engine`, `core/gke`, `core/vertex-ai`, `legacy/cloud_armor`, `legacy/cloud_monitoring`, `legacy/identity_and_access_management`, `legacy/key_management_service`.
<!-- example-assets:end -->

---

## 5. Marcos de comunicación ejecutiva y narrativa visual

La metodología pedagógica documentada en [`docs/metodologia-presentaciones-ejecutivas.md`](docs/metodologia-presentaciones-ejecutivas.md) adapta principios consolidados de comunicación técnica y ejecutiva:

- **The Pyramid Principle** — Barbara Minto (estructura deductiva y titulares orientados a conclusión).
- **Assertion-Evidence Approach** — Michael Alley, Penn State University (titulares como hallazgos respaldados por evidencia visual).
- **Making Numbers Count** — Chip Heath y Karla Starr (traducción de métricas técnicas a escala humana comprensible).

---

## 6. Código y plantillas del repositorio

- Los scripts Python (`scripts/`), esquemas JSON (`ai/`, `brand-kit/brand-tokens.json`), prompts y documentación original de este repositorio se distribuyen bajo la licencia [MIT](LICENSE).
- Si utilizas este repositorio como base en tu organización, conserva `CREDITS.md` y el bloque de atribución en la diapositiva final de créditos o en las notas de tu presentación.
