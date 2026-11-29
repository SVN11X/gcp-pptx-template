# Ámbito 4: Estilo visual e iconografía (*Visual Styles & Icons*)

Referencia complementaria para la configuración visual del **Kit de marcas de Microsoft Copilot** y diagramación técnica en PowerPoint.

---

> - **Estética general:** Limpia, luminosa y modular (inspirada en Material Design). Abundante espacio en blanco (`#FFFFFF`), bordes sutiles (`#DADCE0`) y acentos de color usados con intención semántica, no decorativa.
> - **Sistema de iconos vigente (2025/2026):** Usa por defecto los **19 iconos Core (4 colores)** y los **26 iconos de Categoría (2 colores)** descargados de [cloud.google.com/icons](https://cloud.google.com/icons), sin deformarlos ni recolorearlos, con sus colores oficiales. Son la regla para productos y servicios. Acompaña siempre cada icono con el nombre oficial del servicio debajo o al lado.
> - **Iconos complementarios:** utiliza **Material Symbols** (Apache 2.0, [`google/material-design-icons`](https://github.com/google/material-design-icons)) para conceptos (usuarios, dispositivos, alertas, candados y flujos genéricos). Se dibujan como **formas vectoriales nativas** (`scripts/svg_icons.py`) y se recolorean con los colores de marca.
> - **Iconos de capítulo:** son Material Symbols genéricos (clave `icono` en `capitulos`), no necesariamente de GCP, y se recolorean según el contexto para fundirse con el fondo: blanco u oscuro sobre el color del capítulo en la píldora, color del capítulo sobre círculo tintado en la agenda y color del capítulo sobre círculo blanco en la portadilla. Un icono GCP en un capítulo es opcional y conserva sus colores oficiales sobre círculo blanco.
> - **Iconos Legacy:** los 216 iconos azules de dos tonos están deprecados desde 2026. Solo se usa el subconjunto `legacy_semantic` de [`assets/icons/catalog.json`](../assets/icons/catalog.json) (`cloud_armor`, `identity_and_access_management`, `key_management_service`, `secret_manager`, `cloud_monitoring`, `cloud_audit_logs`, `security_command_center`, `identity_aware_proxy`), únicamente cuando ningún icono 2026 expresa la función (escudo de Cloud Armor, llave de Cloud KMS) y siempre para todo el grupo de tarjetas.
> - **Nunca mezcles core y legacy:** en un mismo grupo no se combinan iconos core (4 colores) con legacy (azul mono). El linter lo marca como R5.
> - **Decoración original:** los arcos y degradados decorativos son 100 % originales, generados en código (`cover_decoration`, `section_decoration` en `scripts/gcp_design.py`), sin copiar imágenes de presentaciones de terceros.
> - **Diagramas de arquitectura:** Organiza los flujos de izquierda a derecha (origen/usuario -> ingesta/red -> ejecución y procesamiento -> datos/IA). Agrupa los recursos dentro de cajas suaves (`#F8F9FA` o tintes de zona oficiales) etiquetadas por Proyecto, VPC, Región o Zona.

---

## Paquetes completos listos para Copilot (`copilot-upload/`)

- [`brand-kit/copilot-upload/03_Icons_PNG/`](copilot-upload/03_Icons_PNG): **todos los 45 iconos PNG oficiales GCP 2026** (`19` `core-*.png` de 4 colores + `26` `category-*.png` de 2 colores), listos para seleccionar con `Ctrl+A`.
- [`brand-kit/copilot-upload/03_Icons_UI_SVG/`](copilot-upload/03_Icons_UI_SVG): **todos los 155 iconos Material Symbols UI SVG** ligeros con atributo `fill="#5F6368"` explícito.

Consulta el mapeo completo de servicios en [`docs/catalogo-iconos-2026.md`](../docs/catalogo-iconos-2026.md) y [`docs/catalogo-material-symbols.md`](../docs/catalogo-material-symbols.md).
