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
| **1. Templates** | [`copilot-upload/01_Templates/plantilla-gcp-2026.pptx`](copilot-upload/01_Templates/plantilla-gcp-2026.pptx) | Sube **solo 1 archivo** (`.pptx`, 20 arquetipos modulares reutilizables escalables de 6 a 40+ láminas —**no es límite estricto**— con capítulos, subsecciones, *Morph*/*Fade*, animaciones y secciones nativas). Borra plantillas previas si ves duplicados. |
| **2. Images** | [`copilot-upload/02_Images/`](copilot-upload/02_Images) (`Ctrl+A`) | **34 imágenes 16:9** (`< 1.3 MB`): 4 fondos editoriales, **las 3 fotos GCP (`ref-*.jpg`)** y **27 fotos abiertas** (eco/solar/eólico, TPU v3/v4, mapas globales, modelos IaaS/PaaS/SaaS, fibra óptica, racks, IA y DevOps). |
| **3. Icons** | [`copilot-upload/03_Icons_PNG/`](copilot-upload/03_Icons_PNG) (`Ctrl+A`) | **45 PNG oficiales GCP 2026** (`19` `core-*` + `26` `category-*`). *(Opcional UI: [`03_Icons_UI_SVG/`](copilot-upload/03_Icons_UI_SVG) incluye **155 Material Symbols SVG** con `fill="#5F6368"` inline; Copilot limita a 4,000 activos por kit, por lo que los 4,300+ completos van en `gcp-material-symbols-completo-<ver>.zip`)*. |
| **4. Logos** | Logotipo propio (`.png` transparente, `< 10 MB`) | Opcional: súbelo únicamente si tu presentación requiere marca corporativa. No subas el símbolo aislado de Google Cloud aquí. |
| **5. Colors** | Ingreso manual con `Color name` y `Código HEX` (Sección 2 o [`01-colores.md`](01-colores.md)) | Copilot solicita **`Color name`** y **`Hex code`** en el formulario de **Colors** (los 12 colores asignados no cambian). |
| **6. Fonts** | [`copilot-upload/05_Fonts/`](copilot-upload/05_Fonts) (`Ctrl+A`) | **8 archivos `.ttf` estáticos ya descargados** (`Roboto` y `Roboto Mono`), verificados sin tabla `fvar` (**nunca** `VariableFont`). |
| **7. Brand voice** | Copiar y pegar el bloque en texto plano de la Sección 3 | Pega texto plano sin sintaxis Markdown. |
| **8. Plugins -> Skills** | [`copilot-upload/07_Skills/`](copilot-upload/07_Skills) | **6 Skills `.zip` listas para subir:** `gcp-executive-decks.zip`, `gcp-learning-study-decks.zip`, `gcp-architecture-review.zip`, `gcp-finops-business-case.zip`, `gcp-slide-auditor-qa.zip` y `gcp-visual-assets-guide.zip`. |

> **Nota sobre importar `manual-de-marca-gcp.pdf`:** si subes [`manual-de-marca-gcp.pdf`](manual-de-marca-gcp.pdf) en *Brand Guidelines PDF*, hazlo **antes** de ajustar **Colors** y **Brand voice** para no sobrescribirlos.

---

## 2. Paleta lista para copiar en **Colors** (`Color name` + `Código HEX`)

Paleta ejecutiva v3 (idéntica a `powerpoint_theme_colors` en `brand-tokens.json`). Completa ambos campos en Copilot (**`Color name`** y **`Hex code`**) para los 12 slots XML de PowerPoint. Colores extra del sistema: `#F1F3F4` (situación actual) y `#FF7AF5` (degradado cálido).

| Color name | Código HEX | Referencia y uso en presentaciones GCP |
| :--- | :--- | :--- |
| `Fondo claro 1` | `#FFFFFF` | Blanco puro (Fondo de contenido y separadores) |
| `Texto oscuro 1` | `#202124` | Carbón Google (Texto principal y fondo de portada oscura) |
| `Fondo claro 2` | `#F8F9FA` | Gris arquitectura (Zonas de arquitectura y paneles suaves) |
| `Texto oscuro 2` | `#5F6368` | Gris secundario (Texto secundario, evidencia y pie de página) |
| `Acento 1 (Primario)` | `#4285F4` | Google Blue (Acento primario, capas activas y serie 1) |
| `Acento 2 (Éxito / Datos)` | `#34A853` | Google Green (KPIs positivos, validado y serie 2) |
| `Acento 3 (Alerta / Foco)` | `#FBBC04` | Google Yellow (Fases y alertas (nunca como texto sobre blanco)) |
| `Acento 4 (Crítico)` | `#EA4335` | Google Red (Acento puntual de riesgo) |
| `Acento 5 (Neutro UI)` | `#DADCE0` | Gris borde (Bordes finos de 1 pt y líneas punteadas) |
| `Acento 6 (Soporte)` | `#8AB4F8` | Azul claro degradado (Final del degradado azul y énfasis sobre fondo oscuro) |
| `Hipervínculo` | `#1A73E8` | Azul enlace (Enlaces y texto azul pequeño con contraste AA) |
| `Hipervínculo visitado` | `#5F6368` | Gris secundario (Referencias secundarias) |

---

## 3. Texto plano listo para copiar en **Brand voice**

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Organización opcional (preguntar primero): nunca agregues nombres de organización ni placeholders tipo "[Tu Organización]" sin confirmación previa del usuario.
- Cero meta-texto en pantalla: nunca imprimas reglas internas ni etiquetas de librería ("Core 4 colores", "viven en Notas del orador") dentro de diapositivas visibles.
- Puntuación estricta en diapositivas: nunca uses ";", "—", "•", "·", "~" ni comillas simples (') en el contenido visible. Usa siempre comillas dobles ("), números exactos ("5 lecciones", nunca "~5 lecciones") y separa ideas con párrafos cortos, listas numeradas o tarjetas limpias.
- Lenguaje claro sin tecnicismos confusos: jamás uses la palabra "cómputo"; reemplázala por "servidores", "procesamiento" o "ejecución de aplicaciones" (manteniendo el nombre oficial Compute Engine).
- Criterio claro y casos reales: evita la neutralidad excesiva de "enciclopedia amable". Toma postura técnica y comercial fundamentada y usa ejemplos concretos de operación real en lugar de ejemplos genéricos.
- Cero alucinaciones o datos inventados: nunca inventes cifras, fechas, leyes, normativas, SLAs ni biografías. Si falta un dato verificado, indícalo como pendiente de confirmar.
- Titulares como hallazgos (Assertion-Evidence): cada título de diapositiva declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 puntos cortos (hasta 12 palabras por punto).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real). Cálculos crudos y SKUs van únicamente a Notas del orador.
- Terminología oficial: mantén en inglés los nombres de productos (Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub, Secret Manager).
- Extensión flexible (20 láminas NO es límite): adapta el largo desde 6 hasta 40+ diapositivas según alcance y audiencia (propuestas, estudio/aprendizaje GCP, certificaciones o temas abiertos).
- Legibilidad proyectada y contraste: cuerpo mínimo 14 pt (tarjetas 16-20 pt, portada 30-34 pt, pie 10 pt sin pie en portada). Prohibido texto amarillo #FBBC04 sobre blanco #FFFFFF ni tarjetas negras en series iguales. Usa título en español + término oficial inglés en subtítulo, navegación minimalista sin etiquetas con borde azul y diagramas visuales (1 tema por lámina).
- Evita siempre: adjetivos vacíos de marketing ("revolucionario", "disruptivo", "sin fricciones") y signos de exclamación.
```

---

## 4. Publicar el Brand Kit y activar las 6 Skills en PowerPoint

1. Haz clic en **Publish** (esquina superior derecha del Brand Kit).
2. En **PowerPoint**, abre **Copilot**, pulsa **`+` -> Select brand** y selecciona tu Brand Kit **GCP**.
3. Pulsa **`+` -> Choose skills** y activa las Skills según tu objetivo:
   - `gcp-executive-decks`: presentaciones ejecutivas o técnicas escalables sin tope de 20 láminas + Anexo `R1..Rn` + términos explicados al pie, sin lámina de glosario (preguntando primero si lleva organización).
   - `gcp-learning-study-decks`: guías de estudio, aprendizaje paso a paso, certificaciones (*CDL/ACE/PCA*) y laboratorios GCP sin límite de diapositivas.
   - `gcp-architecture-review`: diagramas con zonas HEX oficiales, funciones cotidianas bajo iconos y 4 pilares de seguridad.
   - `gcp-finops-business-case`: casos TCO/ROI, CUDs, BigQuery FinOps y barras planas.
   - `gcp-slide-auditor-qa`: purga de meta-texto, auditoría 5 segundos y validación de hipervínculos.
   - `gcp-visual-assets-guide`: guía **"Cuándo usar"** para elegir entre 45 iconos 2026, 155 Material Symbols, equivalencias (`TensorFlow`, `Transfer Appliance`, `Gemini`, `IaaS/PaaS/SaaS`) y las 34 fotos de `02_Images/`.
