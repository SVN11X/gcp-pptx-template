# Ámbito 4: Estilo visual e iconografía (*Visual Styles & Icons*)

Referencia complementaria para la configuración visual del **Kit de marcas de Microsoft Copilot** y diagramación técnica en PowerPoint.

---

> - **Estética general:** Limpia, luminosa y modular (inspirada en Material Design). Abundante espacio en blanco (`#FFFFFF`), bordes sutiles (`#E3E3E3`) y acentos de color usados con intención semántica, no decorativa.
> - **Sistema de iconos vigente (2025/2026):** Usa por defecto los **19 iconos Core (4 colores)** y los **26 iconos de Categoría (2 colores)** descargados de [cloud.google.com/icons](https://cloud.google.com/icons), sin deformarlos ni recolorearlos. Acompaña siempre cada icono con el nombre oficial del servicio debajo o al lado.
> - **Iconos complementarios:** Utiliza **Material Symbols** ([`google/material-design-icons`](https://github.com/google/material-design-icons)) para usuarios, dispositivos, alertas, candados y flujos genéricos.
> - **Iconos Legacy:** Los iconos azules de dos tonos anteriores están deprecados desde 2026 y quedan estrictamente opcionales para diagramas heredados.
> - **Diagramas de arquitectura:** Organiza los flujos de izquierda a derecha (origen/usuario -> ingesta/red -> ejecución y procesamiento -> datos/IA). Agrupa los recursos dentro de cajas suaves (`#F2F2F2` o tintes de zona oficiales) etiquetadas por Proyecto, VPC, Región o Zona.

---

## Paquetes completos listos para Copilot (`copilot-upload/`)

- [`brand-kit/copilot-upload/03_Icons_PNG/`](copilot-upload/03_Icons_PNG): **todos los 45 iconos PNG oficiales GCP 2026** (`19` `core-*.png` de 4 colores + `26` `category-*.png` de 2 colores), listos para seleccionar con `Ctrl+A`.
- [`brand-kit/copilot-upload/03_Icons_UI_SVG/`](copilot-upload/03_Icons_UI_SVG): **todos los 97 iconos Material Symbols UI SVG** ligeros con atributo `fill="#5F6368"` explícito.

Consulta el mapeo completo de servicios en [`docs/catalogo-iconos-2026.md`](../docs/catalogo-iconos-2026.md) y [`docs/catalogo-material-symbols.md`](../docs/catalogo-material-symbols.md).
