# Iconos complementarios: Material Symbols (`google/material-design-icons`)

Para representar **actores, dispositivos, seguridad genérica, alertas y conceptos de negocio** que no son servicios específicos de Google Cloud, este repositorio incluye una selección curada extraída directamente de [`google/material-design-icons`](https://github.com/google/material-design-icons) bajo licencia **Apache License 2.0**.

## Vigente vs. Legacy en Material Design

- **Vigente (incluido aquí):** **Material Symbols Outlined (48px SVG)** — familia actual mantenida por Google (abril 2022+) basada en fuente variable y trazos limpios compatibles con la consola de GCP.
- **Legacy (excluido):** **Material Icons clásico** (`action/`, `png/`, `android/`, `ios/`) — conjunto antiguo que Google ya no actualiza.

## Qué incluye esta carpeta

- `svg/`: **97 iconos SVG Outlined (48px)** listos para insertar en PowerPoint o herramientas de diagramación, cubriendo 6 dominios (actores y negocio, dispositivos y conectividad, seguridad y gobernanza, arquitectura/datos/IA, métricas/FinOps y alertas/operación/Q&A).
- [`catalog.json`](catalog.json): Metadatos y descripción en español de los 52 iconos incluidos.
- `material-symbols-outlined.codepoints`: Índice completo oficial de **4,304 entradas** disponibles en Material Symbols Outlined.
- `LICENSE-APACHE-2.0.txt`: Copia íntegra de la licencia oficial **Apache License 2.0** extraída del paquete original.

## Extraer más símbolos bajo demanda

Si necesitas cualquier otro símbolo listado en `material-symbols-outlined.codepoints` sin descomprimir todo el archivo ZIP de `google/material-design-icons`:

```bash
python scripts/import_material_symbols.py --zip "C:\ruta\material-design-icons-master.zip" --icons <nombre_simbolo>
```

## Reglas visuales recomendadas

1. En diagramas de arquitectura sobre fondo `#FFFFFF`, colorea los iconos de usuario o dispositivos externos en gris técnico `#757575` (equivalente visual a negro 54% de opacidad).
2. Usa acentos semánticos (`#4285F4`, `#34A853`, `#FBBC04`, `#EA4335`) solo en tarjetas de métricas, alertas o estados.
3. **Nunca** uses un icono de Material Symbols para reemplazar un producto oficial de Google Cloud existente en [`../catalog.json`](../catalog.json).

Consulta el catálogo completo en [`docs/catalogo-material-symbols.md`](../../../docs/catalogo-material-symbols.md).
