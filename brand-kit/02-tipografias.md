# Ámbito 2: Tipografías (*Fonts*)

Configura estas fuentes en la tarjeta **Fonts** del Kit de marcas de Microsoft Copilot y en las diapositivas maestras de PowerPoint.

## Jerarquía tipográfica

- **Primaria (Títulos):** `Roboto` (Bold / Medium) — **28 a 36 pt** (`#1F1F1F` sobre claro, `#FFFFFF` sobre oscuro).
- **Secundaria (Cuerpo y diagramas):** `Roboto` (Regular / Medium) — **14 a 16 pt** (etiquetas de diagramas de 10 a 12 pt).
- **Especializada (Código, CLI `gcloud`, APIs y nombres de recursos):** `Roboto Mono` (Regular / Medium / Bold) — **12 a 14 pt**.

## Fuentes estáticas ya incluidas (sin descarga adicional)

El repositorio ya incluye los **8 archivos `.ttf` estáticos oficiales** listos para instalar en Windows/macOS o subir directo con `Ctrl+A` en Copilot Brand Kit:

- **Copilot Brand Kit (`Ctrl+A`):** [`brand-kit/copilot-upload/05_Fonts/`](copilot-upload/05_Fonts) (`Roboto-Regular.ttf`, `Roboto-Medium.ttf`, `Roboto-Bold.ttf`, `Roboto-Italic.ttf`, `Roboto-BoldItalic.ttf`, `RobotoMono-Regular.ttf`, `RobotoMono-Medium.ttf`, `RobotoMono-Bold.ttf`).
- **Instalación en equipo local (con licencias):** [`assets/fonts/roboto/`](../assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](../assets/fonts/roboto-mono).

## Notas técnicas sobre Variable Fonts, Google Sans y PowerPoint Web

- **Por qué no incluimos `VariableFont`:** Microsoft Copilot Brand Kit suele rechazar archivos como `Roboto-VariableFont_wdth,wght.ttf` durante la validación (`FontFamilyNameValidation`). Todos los `.ttf` de `05_Fonts/` están verificados como fuentes estáticas (sin tabla OpenType `fvar`).
- **Por qué no usar Google Sans:** es una fuente propietaria con restricciones de licencia para terceros y no debe distribuirse en plantillas editables.
- **Respaldo automático en PowerPoint Web:** si abres presentaciones sin fuentes instaladas, usa `Aptos` o `Segoe UI` para texto y `Consolas` para código.
