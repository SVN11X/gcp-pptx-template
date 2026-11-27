# Carpetas limpias para carga manual en Microsoft Copilot (`brand-kit/copilot-upload/`)

Cada subcarpeta numerada aquí corresponde a una tarjeta de la pantalla **Overview** de Microsoft Copilot Brand Kit (`https://m365.cloud.microsoft/create/brandkit`) y contiene **únicamente archivos admitidos** (sin `.md` ni `.json` dentro) para que `Ctrl+A` funcione sin errores:

| Carpeta | Tarjeta en Copilot Brand Kit | Contenido exacto |
| :--- | :--- | :--- |
| `01_Templates/` | **Templates** | 1 archivo único: `plantilla-gcp-copilot.pptx` (marcadores nativos `Title Slide` / `Title Only` y *Note steering*). |
| `02_Images/` | **Images** | 10 fondos limpios 16:9 (`.png` / `.jpg`, < 1.3 MB cada uno). |
| `03_Icons_PNG/` | **Icons** *(recomendado)* | 18 iconos oficiales Google Cloud 2026 en `.png` (`core-*` y `category-*`). |
| `03_Icons_UI_SVG/` | **Icons** *(opcional UI)* | 20 iconos **Material Symbols UI** en `.svg` ligero con `fill="#5F6368"` inline. |
| `07_Skills/` | **Plugins -> Skills** | Paquete listo para subir: `gcp-executive-decks.zip` (y `SKILL.md` directo). |
| [`04_Iconos/`](04_Iconos/README.md) | *(Compatibilidad / archivo histórico)* | Mezcla PNG + SVG + `README.md`. **No uses `Ctrl+A` aquí**; usa `03_Icons_PNG/` para subir a Copilot. |

## Qué completar además desde las tarjetas de texto

1. **Logos:** agrega tu logotipo corporativo en `.png` con fondo transparente (< 10 MB; color sobre `#FFFFFF` y blanco sobre `#1F1F1F`).
2. **Colors y Brand voice:** copia los HEX y el texto plano desde [`guia-integracion-copilot-brand-kit.md`](../guia-integracion-copilot-brand-kit.md).
3. **Fonts:** elige `Roboto` / `Aptos` en las fuentes integradas de Office o instala/sube solo los `.ttf` dentro de `static/` según [`assets/fonts/README.md`](../../assets/fonts/README.md) (nunca `VariableFont`).

Para regenerar automáticamente todas estas carpetas desde las fuentes maestras del repositorio, ejecuta:

```bash
python scripts/prepare_copilot_upload.py
```
