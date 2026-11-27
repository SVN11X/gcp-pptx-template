# Cómo integrar este repositorio en Microsoft 365 Copilot Brand Kit

## Confirmación directa: cómo funciona realmente Microsoft Copilot Brand Kit

Microsoft 365 Copilot **no** se conecta directamente a una URL de repositorio GitHub ni lee archivos Markdown/JSON de Git de forma automática. Su motor de marca funciona cargando activos y reglas desde **Microsoft 365 Copilot Brand Kit** y una **SharePoint Organization Asset Library (OAL)**.

Esto significa que **sí puedes aplicar el 100% de este repositorio dentro de Microsoft Copilot**, distribuyendo cada parte del repo en los cuatro puntos donde Copilot lee instrucciones:

---

## 1. Dónde viven las instrucciones dentro de Copilot Brand Kit

| Qué parte de este repo usas | Dónde se carga en Microsoft 365 | Qué logra Copilot con ello |
| :--- | :--- | :--- |
| [`templates/plantilla-gcp-copilot.pptx`](../templates/plantilla-gcp-copilot.pptx) y [`.potx`](../templates/plantilla-gcp-copilot.potx) | **Plantillas de PowerPoint** del Brand Kit (vía SharePoint OAL o carga directa) | Aprende los 12 colores del tema `theme1.xml`, `Roboto`, marcadores nativos (`Title Slide` / `Title Only`), proporciones 16:9 y *Note steering* + Diccionario técnico. |
| [`brand-kit/manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf) (generado desde [`manual-de-marca-gcp.html`](manual-de-marca-gcp.html)) | Campo **Brand Guidelines PDF** del Brand Kit | Lee reglas visuales, tonos semánticos, co-branding, jerarquía *Assertion-Evidence* y política de iconos 2026 sin conversión manual previa. |
| [`01-colores.md`](01-colores.md), [`02-tipografias.md`](02-tipografias.md), [`03-logotipos.md`](03-logotipos.md), [`04-estilo-visual-iconos.md`](04-estilo-visual-iconos.md), [`05-voz-y-terminologia.md`](05-voz-y-terminologia.md) | Campos nativos de **Colors, Fonts, Logos, Visual Styles y Brand Voice** del Brand Kit | Aplica códigos HEX exactos, tipografía `Roboto`, tu logotipo primero y estilo de redacción sin muletillas comerciales. |
| [`copilot-upload/04_Iconos/`](copilot-upload/04_Iconos/README.md) y `assets/photos/bg-*.png` | Biblioteca de activos en **SharePoint OAL** vinculada al Brand Kit | Inserta los iconos oficiales 2026 (`core-*`, `category-*`), `ms-*.svg` y fondos limpios aprobados sin recurrir a iconos legacy ni marcas ajenas. |

---

## 2. Paso a paso para conectarlo desde un Release (recomendado para equipos)

En lugar de copiar carpetas sueltas del repositorio, descarga el paquete dedicado **`gcp-copilot-brand-kit-<version>.zip`** desde la pestaña **Releases** de GitHub:

1. **Exporta el Manual de Marca a PDF:**
   - Descomprime `gcp-copilot-brand-kit-<version>.zip`.
   - Abre `brand-kit/manual-de-marca-gcp.html` en Edge o Chrome y usa **Imprimir -> Guardar como PDF**.
2. **Prepara la biblioteca oficial en SharePoint (OAL) — recomendado para organizaciones:**
   - Crea una biblioteca de documentos en SharePoint para tu Brand Kit de Google Cloud.
   - Sube allí `plantilla-gcp-copilot.pptx`, tu logotipo propio (versión color y blanca), los iconos de `brand-kit/copilot-upload/04_Iconos/` y los fondos `assets/photos/bg-*.png`.
   - Un administrador de SharePoint registra la biblioteca una sola vez en PowerShell (SharePoint Online Management Shell):
     ```powershell
     Add-SPOOrgAssetsLibrary -LibraryUrl "https://<tu-tenant>.sharepoint.com/sites/BrandAssets/GCP" -OrgAssetType ImageDocumentLibrary
     ```
3. **Configura y publica el Brand Kit en Microsoft Copilot:**
   - En la app **Microsoft Copilot** / centro de administración M365 crea tu Brand Kit oficial (requiere licencia y rol *Brand Manager*).
   - Vincula la biblioteca de SharePoint (o sube `plantilla-gcp-copilot.pptx` y los iconos manualmente).
   - Carga los 12 valores HEX de `01-colores.md`, los `.ttf` `static/` de `Roboto` y `Roboto Mono`, el PDF exportado del paso 1 y los textos de `03-logotipos.md`, `04-estilo-visual-iconos.md` y `05-voz-y-terminologia.md`.
   - Publica el Brand Kit para tu organización.

---

## 3. Cómo ejecutar también la metodología de 4 fases dentro de Copilot (Opcional)

El Brand Kit nativo controla **identidad visual, plantillas y *Note steering***. Si además quieres que Copilot ejecute el flujo conversacional de **4 fases** (*Diagnóstico -> Plano narrativo con aprobación -> Construcción -> Auditoría QA*) antes de generar diapositivas:

1. Crea un agente personalizado en **Microsoft Copilot Studio** (o agente declarativo de Copilot).
2. En **Instrucciones**, pega el contenido de [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md).
3. En **Conocimiento (Knowledge)**, adjunta:
   - El PDF generado de `manual-de-marca-gcp.html`
   - [`brand-kit/brand-tokens.json`](brand-tokens.json)
   - [`assets/icons/catalog.json`](../assets/icons/catalog.json)
   - [`CREDITS.md`](../CREDITS.md)

De esta manera, las **reglas visuales** viven centralizadas en el Brand Kit oficial y el **guion narrativo en 4 fases** vive versionado en tu Agente de Copilot y en los Releases de GitHub.
