# Tipografías oficiales (`assets/fonts/`)

Google utiliza **Google Sans** en su identidad corporativa, pero es una fuente propietaria con restricciones de uso para terceros y no debe distribuirse ni embeberse en plantillas editables externas.

La alternativa oficial, gratuita y utilizada por Google Cloud en diagramas técnicos y documentación es la familia **Roboto** junto con **Roboto Mono**.

## Descarga e instalación recomendada

1. Descarga **Roboto** desde [fonts.google.com/specimen/Roboto](https://fonts.google.com/specimen/Roboto).
2. Descarga **Roboto Mono** desde [fonts.google.com/specimen/Roboto+Mono](https://fonts.google.com/specimen/Roboto+Mono).
3. En cada archivo ZIP descargado de Google Fonts, entra en la carpeta `static/` e instala los archivos `.ttf` necesarios en tu sistema operativo:
   - `Roboto-Regular.ttf`
   - `Roboto-Medium.ttf`
   - `Roboto-Bold.ttf`
   - `RobotoMono-Regular.ttf`
4. Si configuras **Microsoft Copilot Brand Kit**, sube estos archivos `.ttf` de `static/` en la sección **Fuentes (Fonts)**.

## Respaldo en PowerPoint Web o equipos sin fuentes instaladas

Si compartes presentaciones `.pptx` con personas que abren PowerPoint Web sin fuentes personalizadas instaladas:
- Configura el respaldo visual con `Aptos` o `Segoe UI` (disponibles de forma nativa en Microsoft 365 / Windows).
- Para código, comandos `gcloud`, URIs de APIs o nombres de recursos cuando `Roboto Mono` no esté disponible, usa `Consolas` o `Cascadia Mono`.

## Licencias

- **Roboto** y **Roboto Mono**: licenciadas por Google / Christian Robertson bajo Apache License 2.0 / SIL OFL 1.1. Ver [CREDITS.md](../../CREDITS.md).
