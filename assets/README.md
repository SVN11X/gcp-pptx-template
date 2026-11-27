# Activos visuales y tipográficos (`assets/`)

Esta carpeta concentra los activos gráficos usados por las plantillas de PowerPoint y el Kit de marcas de Google Cloud.

## Estructura

- `icons/`: Iconografía oficial de Google Cloud (sistema 2025/2026 por defecto y respaldo legacy opcional) más guía de *Material Symbols*.
- `fonts/`: Instrucciones para descargar e instalar `Roboto` y `Roboto Mono` desde Google Fonts.
- `photos/`: Fotografías de referencia y guía de términos de búsqueda seguros en Unsplash y Pexels.

## Regla de prioridad de iconos

1. Usa siempre primero `icons/core/` (19 productos clave a 4 colores).
2. Para el resto de servicios de Google Cloud, usa `icons/category/` (26 categorías a 2 colores) junto con el nombre oficial del servicio debajo o al lado.
3. Para conceptos genéricos (usuarios, candado, alertas, flechas, dispositivos), usa **Material Symbols** ([`google/material-design-icons`](https://github.com/google/material-design-icons)).
4. Evita `icons/legacy/` en presentaciones nuevas: esos iconos están deprecados desde 2026.

Consulta las atribuciones y restricciones de marca completas en [CREDITS.md](../CREDITS.md).
