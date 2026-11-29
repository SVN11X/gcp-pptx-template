# Ámbito 2: Tipografías (*Fonts*)

Configura estas fuentes en la tarjeta **Fonts** del Kit de marcas de Microsoft Copilot y en las diapositivas maestras de PowerPoint.

## Jerarquía tipográfica

- **Primaria (títulos y cuerpo):** `Plus Jakarta Sans` (Regular, Medium, SemiBold, Bold).
- **Respaldo:** `Roboto`. Se activa al renderizar con `--tipografia roboto` (o `"tipografia": "roboto"` en el JSON) cuando no puedes instalar Plus Jakarta Sans.
- **Especializada (cifras, código, CLI `gcloud`, APIs y nombres de recursos):** `Roboto Mono` (Regular, Medium, Bold).

## Escala tipográfica

| Token | Tamaño | Uso |
| :--- | :--- | :--- |
| `display.cover` | 52 a 60 pt Medium | Portada (máx. 2 líneas) |
| `display.section` | 48 a 56 pt | Portadilla de capítulo (2 a 4 palabras) |
| `title.action` | 26 a 30 pt Medium | Titular de acción (máx. 14 palabras) |
| `kpi.hero` | 64 a 84 pt | Cifras héroe |
| `body.default` | 13 a 14 pt | Cuerpo (nunca menos de 12 pt en contenido principal) |
| `label.pill` | 10 a 11 pt | Píldora de contexto y etiquetas |
| `meta.footer` | 9 a 10 pt en `#5F6368` | Pie y créditos |

## Nombres de familia en Windows

Al instalar los `.ttf` estáticos, Windows y PowerPoint reconocen estas familias:

- `Plus Jakarta Sans` (Regular y Bold)
- `Plus Jakarta Sans Medium`
- `Plus Jakarta Sans SemiBold`

Usa exactamente esos nombres al asignar fuentes en el tema de PowerPoint.

## Fuentes estáticas ya incluidas (sin descarga adicional)

El repositorio incluye **12 archivos `.ttf` estáticos** listos para instalar en Windows o macOS, o para subir con `Ctrl+A` en Copilot Brand Kit: 4 de Plus Jakarta Sans, 5 de Roboto y 3 de Roboto Mono.

- **Copilot Brand Kit (`Ctrl+A`):** [`brand-kit/copilot-upload/05_Fonts/`](copilot-upload/05_Fonts) (`PlusJakartaSans-Regular.ttf`, `PlusJakartaSans-Medium.ttf`, `PlusJakartaSans-SemiBold.ttf`, `PlusJakartaSans-Bold.ttf`, `Roboto-Regular.ttf`, `Roboto-Medium.ttf`, `Roboto-Bold.ttf`, `Roboto-Italic.ttf`, `Roboto-BoldItalic.ttf`, `RobotoMono-Regular.ttf`, `RobotoMono-Medium.ttf`, `RobotoMono-Bold.ttf`).
- **Instalación en equipo local (con licencias):** [`assets/fonts/plus-jakarta-sans/`](../assets/fonts/plus-jakarta-sans), [`assets/fonts/roboto/`](../assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](../assets/fonts/roboto-mono).

## Licencias

Las tres familias se distribuyen bajo **SIL Open Font License 1.1 (SIL OFL 1.1)**, con su `LICENSE.txt` local:

- **Plus Jakarta Sans:** Copyright 2020 The Plus Jakarta Sans Project Authors. Fuentes: [github.com/tokotype/PlusJakartaSans](https://github.com/tokotype/PlusJakartaSans) y [fonts.google.com/specimen/Plus+Jakarta+Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans). Licencia en [`assets/fonts/plus-jakarta-sans/LICENSE.txt`](../assets/fonts/plus-jakarta-sans/LICENSE.txt).
- **Roboto:** [`assets/fonts/roboto/LICENSE.txt`](../assets/fonts/roboto/LICENSE.txt).
- **Roboto Mono:** [`assets/fonts/roboto-mono/LICENSE.txt`](../assets/fonts/roboto-mono/LICENSE.txt).

## Notas técnicas sobre Variable Fonts, Google Sans y PowerPoint Web

- **Por qué no incluimos `VariableFont`:** Microsoft Copilot Brand Kit suele rechazar archivos variables durante la validación (`FontFamilyNameValidation`). Todos los `.ttf` de `05_Fonts/` son fuentes estáticas (sin tabla OpenType `fvar`).
- **Por qué no usar Google Sans:** es una fuente propietaria con restricciones de licencia para terceros y no debe distribuirse en plantillas editables.
- **Respaldo automático en PowerPoint Web:** si abres presentaciones sin fuentes instaladas, usa `Aptos` o `Segoe UI` para texto y `Consolas` para código.
