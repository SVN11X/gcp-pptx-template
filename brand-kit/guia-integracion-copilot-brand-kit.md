# Cómo configurar este repositorio en Microsoft 365 Copilot Brand Kit (`m365.cloud.microsoft`)

Microsoft 365 Copilot **no** lee repositorios de GitHub ni carpetas locales por URL. Para usarlo dentro de Copilot PowerPoint y Microsoft 365 Create, debes cargar cada activo en la tarjeta exacta de la pantalla **`Overview`** del Brand Kit (`https://m365.cloud.microsoft/create/brandkit`).

---

## 0. Kit Personal vs. Kit Oficial (por qué no te deja publicar como Oficial)

En la esquina superior derecha de tu Brand Kit verás la barra de progreso **`Build -> Share -> Publish -> Official`**:

- **Brand Kit Personal (`Personal`):** cualquier usuario con licencia de Microsoft 365 Copilot puede crearlo, editarlo, compartirlo (**Share**) y publicarlo (**Publish**) para uso propio y de personas con las que lo comparta, **sin requerir permisos de administrador TI ni PowerShell**.
- **Kit Oficial (`Official`):** solo los usuarios incluidos en el grupo corporativo asignado a *Brand Managers* pueden marcar un kit como oficial para toda la organización. Si tu cuenta no pertenece a ese grupo, trabaja sin problema con tu Brand Kit personal publicado (**Publish**).

---

## 1. Mapa exacto: qué subir en cada tarjeta de Copilot Brand Kit (`Overview`)

Si descargas [`gcp-copilot-brand-kit-<version>.zip`](https://github.com/SVN11X/gcp-pptx-template/releases) (o clonas el repositorio), las subcarpetas de [`brand-kit/copilot-upload/`](copilot-upload/README.md) ya vienen separadas y limpias **sin archivos `.md` ni `.json` mezclados** para que puedas seleccionar todo con **`Ctrl+A`** sin que la carga falle.

| Tarjeta en pantalla (`Overview`) | Qué carpeta o archivo usar | Regla clave para que no falle |
| :--- | :--- | :--- |
| **1. Templates** | [`copilot-upload/01_Templates/plantilla-gcp-copilot.pptx`](copilot-upload/01_Templates/plantilla-gcp-copilot.pptx) | Sube **solo 1 archivo** (`.pptx`). Si ya ves `2 templates`, borra los anteriores para evitar plantillas duplicadas con distinto idioma o versión. |
| **2. Images** | Toda la carpeta `brand-kit/copilot-upload/02_Images/` (`Ctrl+A`) | Incluye 10 fondos limpios 16:9 (`.png` / `.jpg`, todos < 1.3 MB, sin `.md` ni `.json`). |
| **3. Icons** | Toda la carpeta `brand-kit/copilot-upload/03_Icons_PNG/` (`Ctrl+A`) | Usa los **18 `.png` oficiales GCP 2026** (`core-*` y `category-*`). Los `.svg` complejos exportados por Illustrator suelen fallar en carga manual web. *(Opcional: `03_Icons_UI_SVG/` contiene 20 iconos Material Symbols UI SVG ligeros con `fill="#5F6368"`).* |
| **4. Logos** | Tu logotipo corporativo propio (`.png` con fondo transparente, < 10 MB) | Opcional. Sube la versión a color (sobre blanco) y, si tienes, la versión blanca (sobre carbón `#1F1F1F`). No agregues el logo aislado de Google Cloud aquí. |
| **5. Colors** | Ingreso manual de los códigos HEX de abajo (o [`01-colores.md`](01-colores.md)) | Copilot pide los HEX directamente en el formulario de **Colors**; no acepta archivos `.md` ni `.json`. |
| **6. Fonts** | Selector integrado de Office (`Roboto` / `Aptos` / `Segoe UI`) o `static/*.ttf` | **No subas** `Roboto-VariableFont_wdth,wght.ttf`. Si el selector de fuentes integradas ya ofrece `Roboto` o `Aptos`, elígelo directo; si cargas archivo manual, usa solo los `.ttf` de `static/`. |
| **7. Brand voice** | Copiar y pegar el **bloque de texto plano** de la Sección 3 de esta guía | Pega texto plano sin sintaxis Markdown (`>`, `#`, enlaces `[...]`). |
| **8. Plugins -> Skills** | [`copilot-upload/07_Skills/gcp-executive-decks.zip`](copilot-upload/07_Skills/gcp-executive-decks.zip) (o `SKILL.md` en la misma carpeta) | Contiene la estructura válida `gcp-executive-decks/SKILL.md` con frontmatter YAML para activar la metodología *Assertion-Evidence* en Copilot. |

> **Nota sobre importar `manual-de-marca-gcp.pdf`:** Si tu interfaz muestra un botón para importar un PDF de lineamientos (*Brand Guidelines PDF*), puedes subir [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf). Ten presente que importar un PDF puede sobrescribir paletas o textos de *Brand voice* cargados manualmente; si lo usas, súbelo **antes** de ajustar **Colors** y **Brand voice**.

---

## 2. Paleta lista para copiar en **Colors**

Crea la paleta principal en la tarjeta **Colors** con estos códigos HEX en orden de prioridad:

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

Copia y pega este bloque completo dentro del campo de **Brand voice** (sin prefijos `>` de cita):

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

## 4. Publicar el Brand Kit y usarlo en PowerPoint

1. Cuando las tarjetas clave (**Templates**, **Images**, **Icons**, **Colors**, **Fonts**, **Brand voice** y **Skills**) tengan elementos cargados, haz clic en **Publish** arriba a la derecha (en tu kit personal o compartido).
2. Abre **PowerPoint** (escritorio o web) y abre el panel de **Copilot**.
3. En la caja del prompt haz clic en **`+`** -> **Select brand** -> elige tu Brand Kit **GCP**.
4. Haz clic otra vez en **`+`** -> **Choose skills** -> selecciona **`gcp-executive-decks`** para que Copilot aplique automáticamente titulares *Assertion-Evidence*, máximo 3 cifras ancla y separación hacia Notas del orador.

---

## 5. Por qué falla la carga manual y cómo solucionarlo

| Síntoma o fallo al cargar | Causa real | Solución exacta |
| :--- | :--- | :--- |
| Error al subir iconos o imágenes con `Ctrl+A` | Entró un archivo `.md` (`README.md`) o `.json` dentro de la carpeta seleccionada | Usa **`02_Images/`**, **`03_Icons_PNG/`** y **`01_Templates/`**, que contienen **únicamente** archivos aceptados (cero `.md` / `.json`). |
| Falla la carga en **Icons** con archivos `.svg` de GCP | Los SVG oficiales de `cloud.google.com/icons` usan bloques internos `<style>` de Illustrator que algunas validaciones web rechazan | Sube los **18 `.png` de `03_Icons_PNG/`** para servicios GCP y, si quieres vectores UI adicionales, prueba por separado **`03_Icons_UI_SVG/`** (ya llevan `fill="#5F6368"` inline). |
| Falla la carga manual en **Fonts** | Se subió `Roboto-VariableFont_wdth,wght.ttf` (fuente variable) o un archivo > 10 MB | Elige **`Roboto`** / **`Aptos`** desde la lista integrada de Office, o descarga Google Fonts y sube **solo** los archivos de la subcarpeta **`static/`** (`Roboto-Regular.ttf`, `Roboto-Medium.ttf`, `Roboto-Bold.ttf`). |
| Copilot ignora cambios o muestra `2 templates` | Se subió `.pptx` y `.potx` juntos, o quedó una versión antigua | Deja **únicamente** [`plantilla-gcp-copilot.pptx`](copilot-upload/01_Templates/plantilla-gcp-copilot.pptx) en **Templates**. |
| Error al subir un prompt o `.md` en **Skills** | Copilot exige frontmatter YAML (`name:` igual al nombre de carpeta y `description:`) dentro de `SKILL.md` | Sube directamente [`07_Skills/gcp-executive-decks.zip`](copilot-upload/07_Skills/gcp-executive-decks.zip) (o `07_Skills/SKILL.md`), ya empaquetado con la estructura oficial. |
| El botón **Publish** no pasa a **Official** | La cuenta actual no pertenece al grupo de *Brand Managers* configurado por TI en SharePoint Brand Center | No bloquea tu trabajo: publica como Brand Kit personal (**Publish**) y compártelo con **Share**, o pide a TI que te habilite / use SharePoint OAL. |

---

## 6. Solo Administradores TI: SharePoint OAL y Copilot Studio (Opcional)

Si administras el tenant de Microsoft 365 y quieres distribuir el kit de forma centralizada:

1. **SharePoint Organization Asset Library (OAL):**
   - Crea una biblioteca de documentos en SharePoint y sube allí `01_Templates/plantilla-gcp-copilot.pptx`, los iconos de `03_Icons_PNG/` y los fondos de `02_Images/`.
   - Registra la biblioteca una vez desde *SharePoint Online Management Shell*:
     ```powershell
     Add-SPOOrgAssetsLibrary -LibraryUrl "https://<tu-tenant>.sharepoint.com/sites/BrandAssets/GCP" -OrgAssetType ImageDocumentLibrary
     ```
2. **Agente declarativo en Microsoft Copilot Studio (si quieres el protocolo completo de 4 fases con JSON y catálogos):**
   - Pega [`ai/prompt-arquitecto-narrativo.md`](../ai/prompt-arquitecto-narrativo.md) en **Instrucciones**.
   - Adjunta [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf), [`brand-tokens.json`](brand-tokens.json), [`assets/icons/catalog.json`](../assets/icons/catalog.json) y [`CREDITS.md`](../CREDITS.md) en **Conocimiento (Knowledge)**.
