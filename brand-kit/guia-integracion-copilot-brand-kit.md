# Guía complementaria: Microsoft 365 Copilot Brand Kit (`m365.cloud.microsoft`)

Microsoft 365 Copilot **no** lee repositorios de GitHub ni carpetas locales por URL. Debes cargar cada activo en las **8 tarjetas** de `Overview` en `https://m365.cloud.microsoft/create/brandkit` (las instrucciones resumidas también están directamente en el [`README.md`](../README.md) principal).

---

## 0. Kit Personal vs. Kit Oficial

En la esquina superior derecha verás **`Build -> Share -> Publish -> Official`**:

- **Brand Kit Personal (`Personal`):** cualquier usuario con licencia Microsoft 365 Copilot puede crearlo, editarlo, compartirlo (**Share**) y publicarlo (**Publish**) sin permisos de administrador TI ni PowerShell.
- **Kit Oficial (`Official`):** reservado para usuarios dentro del grupo corporativo de *Brand Managers* configurado por TI en SharePoint Brand Center.

---

## 1. Mapa exacto con las 8 tarjetas de `Overview` (`Ctrl+A` seguro)

Las subcarpetas de `brand-kit/copilot-upload/` contienen **únicamente archivos compatibles** (cero `.md`, `.txt` o `.json` mezclados):

| Tarjeta en pantalla (`Overview`) | Qué carpeta o archivo usar | Contenido y regla clave |
| :--- | :--- | :--- |
| **1. Templates** | [`copilot-upload/01_Templates/plantilla-gcp-copilot.pptx`](copilot-upload/01_Templates/plantilla-gcp-copilot.pptx) | Sube **solo 1 archivo** (`.pptx`). Borra plantillas previas si ves duplicados. |
| **2. Images** | [`copilot-upload/02_Images/`](copilot-upload/02_Images) (`Ctrl+A`) | **21 imágenes 16:9** (`< 1.3 MB` cada una): 4 fondos editoriales (`bg-*.png`), **las 3 fotos GCP (`ref-*.jpg`)** y 14 fotos abiertas verificadas (`collected/*.jpg`). |
| **3. Icons** | [`copilot-upload/03_Icons_PNG/`](copilot-upload/03_Icons_PNG) (`Ctrl+A`) | **45 PNG oficiales GCP 2026** (`19` `core-*` + `26` `category-*`). *(Opcional UI: [`03_Icons_UI_SVG/`](copilot-upload/03_Icons_UI_SVG) trae los **97 Material Symbols SVG** con `fill="#5F6368"` inline).* |
| **4. Logos** | Tu logotipo corporativo propio (`.png` transparente, `< 10 MB`) | Opcional. Versión a color (sobre blanco) y versión blanca (sobre `#1F1F1F`). No subas el símbolo aislado de Google Cloud aquí. |
| **5. Colors** | Ingreso manual de los 9 HEX (Sección 2 o [`01-colores.md`](01-colores.md)) | Copilot solicita códigos HEX en el formulario de **Colors**. |
| **6. Fonts** | [`copilot-upload/05_Fonts/`](copilot-upload/05_Fonts) (`Ctrl+A`) o selector integrado `Roboto`/`Aptos` | **8 archivos `.ttf` estáticos ya descargados** (`Roboto` Regular/Medium/Bold/Italic/BoldItalic + `Roboto Mono` Regular/Medium/Bold). Verificados sin tabla `fvar` (**nunca** `VariableFont`). |
| **7. Brand voice** | Copiar y pegar el bloque en texto plano de la Sección 3 | Pega texto plano sin sintaxis Markdown. |
| **8. Plugins -> Skills** | [`copilot-upload/07_Skills/`](copilot-upload/07_Skills) | **4 Skills `.zip` listas para subir:** `gcp-executive-decks.zip`, `gcp-architecture-review.zip`, `gcp-finops-business-case.zip` y `gcp-slide-auditor-qa.zip`. |

> **Nota sobre importar `manual-de-marca-gcp.pdf`:** si subes [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf) en *Brand Guidelines PDF*, hazlo **antes** de ajustar **Colors** y **Brand voice**, porque la importación automática de PDF puede sobrescribir ambos campos.

---

## 2. Paleta lista para copiar en **Colors**

```text
#4285F4   (Primary / Google Cloud Blue — arquitectura y acento principal)
#1F1F1F   (Primary Dark / Títulos y portadas oscuras)
#FFFFFF   (Background / Fondo base limpio)
#34A853   (Accent Green — ahorro FinOps, SLA y éxito)
#FBBC04   (Accent Yellow — alertas y pilotos)
#EA4335   (Accent Red — riesgos y bloqueos)
#F2F2F2   (Surface Light — tarjetas y zonas VPC)
#474747   (Secondary Text — subtítulos y etiquetas)
#E3E3E3   (Border / Líneas divisorias sutiles)
```

---

## 3. Texto plano listo para copiar en **Brand voice**

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Titulares como hallazgos (Assertion-Evidence): cada título de diapositiva debe declarar la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: un directivo debe entender el mensaje principal en 5 segundos leyendo el titular y el visual. Usa alto espacio en blanco y máximo 3 a 5 viñetas cortas (hasta 12 palabras por viñeta).
- Presupuesto de números ancla: muestra máximo 1 a 3 cifras clave por lámina, siempre con referencia comparativa (Antes vs. Después o Meta vs. Real) y un veredicto claro. Envía cálculos detallados, SKUs y supuestos técnicos únicamente a Notas del orador.
- Terminología oficial: mantén en inglés los nombres de productos (Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub, Secret Manager).
- Evita siempre: adjetivos vacíos de marketing ("revolucionario", "disruptivo", "sin fricciones"), signos de exclamación, jerga sin contexto y muletillas condescendientes ("es muy fácil", "simplemente").
- Co-branding: coloca el logotipo del cliente primero y mantén atribución a Google LLC para los iconos de productos en la lámina de cierre.
```

---

## 4. Publicar el Brand Kit y activar las 4 Skills en PowerPoint

1. Haz clic en **Publish** (esquina superior derecha del Brand Kit).
2. En **PowerPoint**, abre **Copilot**, pulsa **`+` -> Select brand** y selecciona tu Brand Kit **GCP**.
3. Pulsa **`+` -> Choose skills** y elige la Skill según la tarea:
   - `gcp-executive-decks`: presentaciones completas de 8 a 14 láminas.
   - `gcp-architecture-review`: diagramas con zonas oficiales, flujos izquierda-derecha y seguridad en 4 pilares.
   - `gcp-finops-business-case`: casos TCO/ROI, CUDs, BigQuery FinOps y tablas/barras planas.
   - `gcp-slide-auditor-qa`: auditoría 5 segundos y reescritura de decks existentes.

---

## 5. Solución a errores de carga manual

| Síntoma o fallo | Causa real | Solución exacta |
| :--- | :--- | :--- |
| Error con `Ctrl+A` en **Images** o **Icons** | Entró un `.md`, `.txt` o `.json` | Selecciona solo dentro de **`02_Images/`** (21 fotos) y **`03_Icons_PNG/`** (45 PNG), 100 % libres de textos. |
| Falla **Icons** con `.svg` de producto GCP | Los `.svg` exportados por Illustrator usan `<style>` internos rechazados | Usa **`03_Icons_PNG/`** (45 PNG GCP 2026) y, opcionalmente, **`03_Icons_UI_SVG/`** (97 Material Symbols con `fill="#5F6368"` inline). |
| Falla **Fonts** (`FontFamilyNameValidation`) | Se subió un archivo `VariableFont` con tabla `fvar` | Sube con `Ctrl+A` los **8 `.ttf` estáticos de `05_Fonts/`** (ya descargados y validados sin `fvar`) o elige `Roboto`/`Aptos` integrado. |
| Copilot muestra `2 templates` | Se cargó `.pptx` y `.potx` o quedó duplicado | Deja solo **`01_Templates/plantilla-gcp-copilot.pptx`**. |
| Error en **Skills** | Se intentó subir un `.md` plano o ZIP sin carpeta interna | Sube los `.zip` dentro de **`07_Skills/`** (`gcp-*.zip`). |
| No aparece botón **Official** | Cuenta sin rol de *Brand Manager* corporativo | Publica (**Publish**) y comparte (**Share**) como Brand Kit Personal. |

---

## 6. Solo Administradores TI: SharePoint OAL y Copilot Studio (Opcional)

1. **SharePoint Organization Asset Library (OAL):** sube `01_Templates/plantilla-gcp-copilot.pptx`, `03_Icons_PNG/` y `02_Images/` a una biblioteca SharePoint y regístrala con:
   ```powershell
   Add-SPOOrgAssetsLibrary -LibraryUrl "https://<tu-tenant>.sharepoint.com/sites/BrandAssets/GCP" -OrgAssetType ImageDocumentLibrary
   ```
2. **Agente declarativo en Microsoft Copilot Studio:** pega [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md) en **Instrucciones** y adjunta [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf), [`brand-tokens.json`](brand-tokens.json), [`assets/icons/catalog.json`](../assets/icons/catalog.json) y [`CREDITS.md`](../CREDITS.md) en **Conocimiento**.
