# Guía de usuario: cómo usar la plantilla y el Kit de marcas

Esta guía explica cómo usar el repositorio sin conocimientos técnicos de programación, tanto en **PowerPoint** como al configurar **Microsoft Copilot**, **Gemini** o **Claude**.

---

## 1. Preparar tu equipo en 5 minutos

1. **Instala las tipografías oficiales gratuitas (`Roboto` y `Roboto Mono`):**
   - Ya están descargadas dentro del repositorio en [`assets/fonts/roboto/`](../assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](../assets/fonts/roboto-mono) (8 archivos `.ttf` estáticos, sin necesidad de descarga externa). Selecciona los `.ttf`, clic derecho -> **Instalar**.
   - Si otras personas abrirán el archivo en PowerPoint Web sin fuentes instaladas, el diseño funciona con `Aptos` o `Segoe UI` como respaldo.
2. **Abre la plantilla maestra unificada en [`templates/`](../templates):**
   - [`plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx): Plantilla maestra modular con **20 arquetipos reutilizables** (portada, impacto, mapa mental, portadillas de capítulo con subsecciones, arquitectura 2026, comparativa, seguridad, FinOps, riesgos, ruta, cierre, `ÍNDICE` Q&A interactivo, respaldos `R1..R6` y `GLOSARIO` dedicado).
   - **Sin límite estricto de 20 láminas:** puedes reducir la presentación a 6–10 láminas para un servicio puntual o duplicar portadillas, tarjetas y respaldos `R1..Rn` para llegar a 24, 40+ diapositivas en cursos, estudio de certificaciones GCP (`ai/ejemplo-estudio-gcp.json`) o cualquier tema abierto.
   - Revisa [`metodologia-presentaciones-ejecutivas.md`](metodologia-presentaciones-ejecutivas.md) para aprovechar el arco narrativo completo y los respaldos Q&A.

---

## 2. Cómo elegir el icono correcto (Regla 2026)

Google Cloud renovó su sistema de iconos (vigente en 2025/2026):

1. **Primero busca el servicio en [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md):**
   - Si aparece como **Core (4 colores)** (ej. `BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `AlloyDB`, `Cloud SQL`, `Cloud Storage`, `Looker`, `Vertex AI`), usa el archivo de `assets/icons/core/<servicio>/`.
   - Si aparece como **Categoría (2 colores)** (ej. `Pub/Sub`, `Dataflow`, `Cloud Functions`, `Firestore`, `VPC`, `Cloud Armor`, `Cloud IAM`, `Secret Manager`, `Cloud Monitoring`), usa el icono de `assets/icons/category/<categoria>/` **y escribe siempre el nombre oficial del servicio debajo o al lado**.
2. **Conceptos genéricos (usuario, candado, alerta, reloj, servidor on-prem):**
   - Ya cuentas con **132 iconos SVG de Material Symbols Outlined** listos en [`assets/icons/material-symbols/svg/`](../assets/icons/material-symbols/svg) (ver guía *Cuándo usar* en [`catalogo-material-symbols.md`](catalogo-material-symbols.md)).
   - Si necesitas más símbolos del índice completo de 4,304 entradas disponibles, consulta [fonts.google.com/icons](https://fonts.google.com/icons), descarga `gcp-material-symbols-completo-<ver>.zip` en Releases o extráelos con `scripts/import_material_symbols.py`.
3. **Qué evitar:**
   - No uses los iconos azules de 2 tonos de `assets/icons/legacy/` en presentaciones nuevas (Google los marcó como deprecados desde 2026).

---

## 3. Cómo escalar la plantilla (6 a 40+ láminas) y usarla para estudiar GCP u otros temas

1. **No estás limitado a 20 diapositivas:** usa `plantilla-gcp-2026.pptx` como banco modular de diseños. En PowerPoint normal puedes duplicar portadillas (`04`, `08`), láminas de contenido (`05..07`, `09..11`) o respaldos (`R1..R6`), eliminando lo que no necesites. En Python/JSON, usa el modo modular `"laminas"` de [`ai/ejemplo-estudio-gcp.json`](../ai/ejemplo-estudio-gcp.json) (24 diapositivas) para compilar cualquier extensión.
2. **Para aprender o enseñar Google Cloud:** aprovecha comparativas (`Compute Engine vs. GKE vs. Cloud Run`, `Cloud SQL vs. BigQuery`), diagramas de laboratorio con [`docs/catalogo-imagenes.md`](catalogo-imagenes.md) (34 fotos), comandos `gcloud` en Notas del orador y flashcards en `R1..Rn`.
3. **Flujo visual en diagramas:** dibuja de **izquierda a derecha** (Usuario -> Borde/Red -> Servidores y Apps -> Datos/IA). Consulta detalles en [`docs/guia-diagramas-arquitectura.md`](guia-diagramas-arquitectura.md).

---

## 4. Cómo configurar Microsoft Copilot Brand Kit paso a paso

1. Exporta [`brand-kit/manual-de-marca-gcp.html`](../brand-kit/manual-de-marca-gcp.html) a PDF desde tu navegador (**Imprimir -> Guardar como PDF**), o usa el PDF ya compilado `brand-kit/manual-de-marca-gcp.pdf`.
2. En el administrador del Kit de marcas de Copilot:
   - Carga [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx).
   - Ingresa los 12 colores con **`Color name` + `Código HEX`** de [`brand-kit/01-colores.md`](../brand-kit/01-colores.md).
   - Sube las 8 fuentes estáticas `.ttf` de `brand-kit/copilot-upload/05_Fonts/`.
   - Sube **tu logotipo únicamente si aplica** siguiendo [`brand-kit/03-logotipos.md`](../brand-kit/03-logotipos.md).
   - Sube los iconos de [`brand-kit/copilot-upload/03_Icons_PNG/`](../brand-kit/copilot-upload/03_Icons_PNG) (45 PNG 2026) y [`03_Icons_UI_SVG/`](../brand-kit/copilot-upload/03_Icons_UI_SVG) (132 Material Symbols).
   - Sube las **6 Skills `.zip`** de [`brand-kit/copilot-upload/07_Skills/`](../brand-kit/copilot-upload/07_Skills) (incluyendo **`gcp-learning-study-decks.zip`** para estudio/aprendizaje).
   - Copia las reglas de [`brand-kit/04-estilo-visual-iconos.md`](../brand-kit/04-estilo-visual-iconos.md) y [`brand-kit/05-voz-y-terminologia.md`](../brand-kit/05-voz-y-terminologia.md).

---

## 5. Reglas rápidas de marca y créditos

- **Tu marca siempre va primero:** Si presentas una solución de tu empresa sobre GCP, coloca tu logotipo antes que el de Google Cloud y no impliques respaldo oficial.
- **No alteres iconos ni logotipos:** Sin deformaciones, sin sombras paralelas ni cambios de color.
- **Conserva los créditos:** Mantén la atribución de iconos, Material Symbols, Roboto y fuentes de fotografía según [`CREDITS.md`](../CREDITS.md).
