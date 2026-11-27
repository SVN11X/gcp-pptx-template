# Ámbito 2: Tipografías (*Fonts*)

Configura estas fuentes en la sección **Tipografías** del Kit de marcas de Microsoft Copilot y en las diapositivas maestras de PowerPoint.

## Jerarquía tipográfica

- **Primaria (Títulos):** `Roboto` (Bold / Medium) — **28 a 36 pt** (color `#1F1F1F` sobre claro, `#FFFFFF` sobre oscuro).
- **Secundaria (Cuerpo y diagramas):** `Roboto` (Regular / Medium) — **14 a 16 pt** (etiquetas de diagramas desde 10 a 12 pt).
- **Especializada (Código, CLI `gcloud`, APIs y nombres de recursos):** `Roboto Mono` (Regular) — **12 a 14 pt**.

## Nota sobre Google Sans, fuentes variables y compatibilidad Web

- **Por qué falla la subida manual de fuentes en Copilot (`VariableFont`):** al descargar `Roboto` desde Google Fonts, la raíz del ZIP trae un archivo llamado `Roboto-VariableFont_wdth,wght.ttf`. Las bibliotecas de marcas de Microsoft 365 suelen rechazar fuentes variables. En Copilot Brand Kit elige primero una fuente integrada (**`Roboto`** si está disponible, o **`Aptos`** / **`Segoe UI`**); si subes archivos manuales en **Fonts**, entra a la subcarpeta **`static/`** y sube únicamente `Roboto-Regular.ttf`, `Roboto-Medium.ttf` y `Roboto-Bold.ttf` (< 10 MB cada uno).
- **Por qué no usar Google Sans:** Google Sans es una fuente propietaria con restricciones de licencia para terceros y no debe distribuirse en plantillas editables.
- **Descarga oficial:** Obtén `Roboto` y `Roboto Mono` de forma gratuita en [fonts.google.com](https://fonts.google.com) e instala los archivos `.ttf` de la carpeta `static/` (ver [assets/fonts/README.md](../assets/fonts/README.md)).
- **Respaldo en PowerPoint Web:** Si tu organización abre presentaciones en PowerPoint Web sin fuentes personalizadas instaladas, utiliza `Aptos` o `Segoe UI` para texto general y `Consolas` para código.
