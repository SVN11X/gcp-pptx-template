# Guía complementaria: Microsoft 365 Copilot Brand Kit (`m365.cloud.microsoft`)

Microsoft 365 Copilot **no** lee repositorios de GitHub ni carpetas locales por URL. Carga los activos en las **8 tarjetas** de `Overview` en `https://m365.cloud.microsoft/create/brandkit` (resumido también en el [`README.md`](../README.md) principal).

---

## 0. Kit Personal vs. Kit Oficial

- **Brand Kit Personal (`Personal`):** cualquier usuario con Microsoft 365 Copilot puede crearlo, editarlo, compartirlo (**Share**) y publicarlo (**Publish**) sin permisos de administrador TI ni PowerShell.
- **Kit Oficial (`Official`):** reservado para cuentas dentro del grupo de *Brand Managers* designado por TI.

---

## 1. Mapa exacto con las 8 tarjetas de `Overview` (`Ctrl+A` seguro)

Las subcarpetas de `brand-kit/copilot-upload/` contienen **únicamente archivos compatibles** (cero `.md`, `.txt` o `.json` mezclados):

| Tarjeta en pantalla | Qué carpeta o archivo usar | Contenido y regla clave |
| :--- | :--- | :--- |
| **1. Templates** | [`copilot-upload/01_Templates/plantilla-gcp-2026.pptx`](copilot-upload/01_Templates/plantilla-gcp-2026.pptx) | Sube **solo 1 archivo** (`.pptx`, 20 diapositivas unificadas con capítulos, subsecciones, *Morph*/*Fade*, animaciones progresivas y secciones nativas). Borra plantillas previas si ves duplicados. |
| **2. Images** | [`copilot-upload/02_Images/`](copilot-upload/02_Images) (`Ctrl+A`) | **34 imágenes 16:9** (`< 1.3 MB`): 4 fondos editoriales, **las 3 fotos GCP (`ref-*.jpg`)** y **27 fotos abiertas** (eco/solar/eólico, TPU v3/v4, mapas globales, modelos IaaS/PaaS/SaaS, fibra óptica, racks, IA y DevOps). |
| **3. Icons** | [`copilot-upload/03_Icons_PNG/`](copilot-upload/03_Icons_PNG) (`Ctrl+A`) | **45 PNG oficiales GCP 2026** (`19` `core-*` + `26` `category-*`). *(Opcional UI: [`03_Icons_UI_SVG/`](copilot-upload/03_Icons_UI_SVG) incluye **132 Material Symbols SVG** curados con `fill="#5F6368"` inline; Copilot limita a 4,000 activos por kit, por lo que los 4,300+ completos van en `gcp-material-symbols-completo-<ver>.zip`)*. |
| **4. Logos** | Logotipo propio (`.png` transparente, `< 10 MB`) | Opcional: súbelo únicamente si tu presentación requiere marca corporativa. No subas el símbolo aislado de Google Cloud aquí. |
| **5. Colors** | Ingreso manual de los 9 HEX (Sección 2 o [`01-colores.md`](01-colores.md)) | Copilot solicita códigos HEX en el formulario de **Colors**. |
| **6. Fonts** | [`copilot-upload/05_Fonts/`](copilot-upload/05_Fonts) (`Ctrl+A`) | **8 archivos `.ttf` estáticos ya descargados** (`Roboto` y `Roboto Mono`), verificados sin tabla `fvar` (**nunca** `VariableFont`). |
| **7. Brand voice** | Copiar y pegar el bloque en texto plano de la Sección 3 | Pega texto plano sin sintaxis Markdown. |
| **8. Plugins -> Skills** | [`copilot-upload/07_Skills/`](copilot-upload/07_Skills) | **5 Skills `.zip` listas para subir:** `gcp-executive-decks.zip`, `gcp-architecture-review.zip`, `gcp-finops-business-case.zip`, `gcp-slide-auditor-qa.zip` y `gcp-visual-assets-guide.zip`. |

> **Nota sobre importar `manual-de-marca-gcp.pdf`:** si subes [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf) en *Brand Guidelines PDF*, hazlo **antes** de ajustar **Colors** y **Brand voice** para no sobrescribirlos.

---

## 2. Paleta lista para copiar en **Colors**

```text
#4285F4   (Primary / Google Cloud Blue — arquitectura y acento principal)
#1F1F1F   (Primary Dark — títulos principales y alto contraste)
#FFFFFF   (Background — fondo base limpio)
#34A853   (Accent Green — ahorro FinOps, SLA y éxito)
#FBBC04   (Accent Yellow — alertas y pilotos)
#EA4335   (Accent Red — riesgos y bloqueos)
#F2F2F2   (Surface Light — tarjetas y zonas neutras)
#474747   (Secondary Text — subtítulos y etiquetas)
#E3E3E3   (Border — líneas divisorias sutiles)
```

---

## 3. Texto plano listo para copiar en **Brand voice**

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Organización opcional (preguntar primero): nunca agregues nombres de organización ni placeholders tipo "[Tu Organización]" sin confirmación previa del usuario.
- Cero meta-texto en pantalla: nunca imprimas reglas internas ni etiquetas de librería ("Core 4 colores", "viven en Notas del orador") dentro de diapositivas visibles.
- Puntuación estricta en diapositivas: nunca uses ";", "—", "•", "·" ni comillas simples (') en el contenido visible. Usa siempre comillas dobles (") y separa ideas con párrafos cortos, listas numeradas o tarjetas limpias.
- Lenguaje claro sin tecnicismos confusos: jamás uses la palabra "cómputo"; reemplázala por "servidores", "procesamiento" o "ejecución de aplicaciones" (manteniendo el nombre oficial Compute Engine).
- Criterio claro y casos reales: evita la neutralidad excesiva de "enciclopedia amable". Toma postura técnica y comercial fundamentada y usa ejemplos concretos de operación real en lugar de ejemplos genéricos.
- Cero alucinaciones o datos inventados: nunca inventes cifras, fechas, leyes, normativas, SLAs ni biografías. Si falta un dato verificado, indícalo como pendiente de confirmar.
- Titulares como hallazgos (Assertion-Evidence): cada título de diapositiva declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 puntos cortos (hasta 12 palabras por punto).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real). Cálculos crudos y SKUs van únicamente a Notas del orador.
- Terminología oficial: mantén en inglés los nombres de productos (Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub, Secret Manager).
- Evita siempre: adjetivos vacíos de marketing ("revolucionario", "disruptivo", "sin fricciones") y signos de exclamación.
```

---

## 4. Publicar el Brand Kit y activar las 5 Skills en PowerPoint

1. Haz clic en **Publish** (esquina superior derecha del Brand Kit).
2. En **PowerPoint**, abre **Copilot**, pulsa **`+` -> Select brand** y selecciona tu Brand Kit **GCP**.
3. Pulsa **`+` -> Choose skills** y activa las Skills según tu objetivo:
   - `gcp-executive-decks`: diseño completo de 10 láminas + Anexo Q&A `R1..R6` + Glosario (preguntando primero si lleva organización).
   - `gcp-architecture-review`: diagramas con zonas HEX oficiales, funciones cotidianas bajo iconos y 4 pilares de seguridad.
   - `gcp-finops-business-case`: casos TCO/ROI, CUDs, BigQuery FinOps y barras planas.
   - `gcp-slide-auditor-qa`: purga de meta-texto, auditoría 5 segundos y validación de hipervínculos.
   - `gcp-visual-assets-guide`: guía **"Cuándo usar"** para elegir entre 45 iconos 2026, 132 Material Symbols, equivalencias (`TensorFlow`, `Transfer Appliance`, `Gemini`, `IaaS/PaaS/SaaS`) y las 34 fotos de `02_Images/`.
