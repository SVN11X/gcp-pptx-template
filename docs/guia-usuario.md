# Guía de usuario: cómo usar la plantilla y el Kit de marcas

Esta guía explica cómo usar el repositorio sin conocimientos técnicos de programación, tanto en **PowerPoint** como al configurar **Microsoft Copilot**, **Gemini** o **Claude**.

---

## 1. Preparar tu equipo en 5 minutos

1. **Instala las tipografías oficiales gratuitas (`Plus Jakarta Sans`, `Roboto` y `Roboto Mono`):**
   - Ya están dentro del repositorio en [`assets/fonts/plus-jakarta-sans/`](../assets/fonts/plus-jakarta-sans), [`assets/fonts/roboto/`](../assets/fonts/roboto) y [`assets/fonts/roboto-mono/`](../assets/fonts/roboto-mono) (12 archivos `.ttf` estáticos, todos con licencia SIL OFL 1.1). Selecciona los `.ttf`, clic derecho -> **Instalar**.
   - Si no puedes instalar `Plus Jakarta Sans`, usa `Roboto` como respaldo al renderizar desde JSON (ver sección 3).
   - Si otras personas abren el archivo en PowerPoint Web sin fuentes instaladas, el diseño funciona con `Aptos` o `Segoe UI` como respaldo.
2. **Abre la plantilla maestra unificada en [`templates/`](../templates):**
   - [`plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx) (y su versión `.potx`): sistema visual **"Google Cloud Executive"** con **12 masters reales** (`M01_Cover_Dark`, `M02_Section_Break`, `M03_Executive_KPI_Hero`, `M04_Agenda_Pills`, `M05_Architecture_Flow`, `M06_Before_After_Split`, `M07_Layered_Stack_Detail`, `M08_Financial_Chart`, `M09_Phased_Pillars`, `M10_Risk_Cards_Grid`, `M11_Timeline_Roadmap`, `M12_Decision_Closure`). El ejemplo tiene 24 láminas en 4 capítulos (se construye desde `ai/ejemplo-plantilla-ejecutiva.json`) y el ejemplo clásico tiene 18.
   - **Cómo usar los masters en PowerPoint:** ve a **Inicio -> Nueva diapositiva** y elige el master que necesitas. Cada uno ya trae píldora de contexto, icono del capítulo y pie mínimo. No hay botón `Glosario`: las siglas se explican en una nota al pie la primera vez que aparecen.
   - **Sin límite estricto de láminas:** puedes reducir a 6 o 10 láminas para un servicio puntual o duplicar masters hasta 40+ diapositivas en cursos, estudio de certificaciones GCP (`ai/ejemplo-estudio-gcp.json`) o cualquier tema abierto.
   - Revisa [`metodologia-presentaciones-ejecutivas.md`](metodologia-presentaciones-ejecutivas.md) para aprovechar el arco narrativo completo y los respaldos Q&A.

---

## 2. Cómo elegir el icono correcto (Regla 2026)

Google Cloud renovó su sistema de iconos (vigente en 2025/2026):

1. **Primero busca el servicio en [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md):**
   - Si aparece como **Core (4 colores)** (ej. `BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `AlloyDB`, `Cloud SQL`, `Cloud Storage`, `Looker`, `Vertex AI`), usa el archivo de `assets/icons/core/<servicio>/`.
   - Si aparece como **Categoría (2 colores)** (ej. `Pub/Sub`, `Dataflow`, `Cloud Functions`, `Firestore`, `VPC`, `Cloud Armor`, `Cloud IAM`, `Secret Manager`, `Cloud Monitoring`), usa el icono de `assets/icons/category/<categoria>/` **y escribe siempre el nombre oficial del servicio debajo o al lado**.
2. **Conceptos genéricos (usuario, candado, alerta, reloj, servidor on-prem):**
   - Ya cuentas con **155 iconos SVG de Material Symbols Outlined** listos en [`assets/icons/material-symbols/svg/`](../assets/icons/material-symbols/svg) (ver guía *Cuándo usar* en [`catalogo-material-symbols.md`](catalogo-material-symbols.md)).
   - Si necesitas más símbolos del índice completo de 4,304 entradas disponibles, consulta [fonts.google.com/icons](https://fonts.google.com/icons), descarga `gcp-material-symbols-completo-<ver>.zip` en Releases o extráelos con `scripts/import_material_symbols.py`. Para bajar más por nombre usa `python scripts/fetch_material_symbols.py` (desde `github.com/google/material-design-icons`, Apache 2.0), que los registra en el catálogo.
3. **Qué evitar:**
   - No uses los iconos azules de 2 tonos de `assets/icons/legacy/` salvo el subconjunto `legacy_semantic` de `assets/icons/catalog.json` (Cloud Armor, Cloud KMS y similares), y solo cuando ningún icono 2026 exprese la función. Si lo usas, aplícalo a todo el grupo de tarjetas: **nunca mezcles core (4 colores) con legacy en un mismo grupo**.

---

## 3. Cómo generar presentaciones desde JSON, escalar y estudiar GCP

1. **Compila la plantilla y los ejemplos:**
   - `python scripts/build_template.py` reconstruye `templates/plantilla-gcp-2026.pptx` y `.potx` desde `ai/ejemplo-plantilla-ejecutiva.json`.
   - `python scripts/render_from_json.py --input mi-deck.json --output dist/mi-deck.pptx` convierte tu JSON en presentación. El esquema v3 (`ai/esquema-presentacion.json`) acepta el modo modular `"laminas"` (recomendado) y el clásico `"diapositivas"`.
2. **Tipografía de respaldo:** si no tienes `Plus Jakarta Sans`, añade `--tipografia roboto` al comando (o `"tipografia": "roboto"` en el JSON).
3. **Titulares bicolor:** dentro del título del JSON marca 2 o 3 palabras clave con `[[azul]]` o `{{verde}}`.
4. **Revisa la calidad con el linter UX:** `python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx` (también acepta un `.json`, que se renderiza primero). Comprueba capítulos y agenda, notas al pie (R2), siglas explicadas (R3), densidad, iconos, enlaces, payback con inversión inicial, contraste WCAG AA y créditos. `python scripts/validate_repo.py` lo ejecuta sobre la plantilla y los dos ejemplos.
5. **Reglas de datos que el renderizador exige:** payback o ROI solo con la **inversión inicial visible** (payback = inversión inicial / ahorro mensual) y las columnas numéricas con cifras reales.
6. **Modo aprendizaje GCP:** `python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx` genera un deck de 30 láminas con `modo_uso` `aprendizaje_gcp`. El contenido aparece **una idea por clic**, las láminas `concepto_visual` combinan una foto (su crédito va a las notas del orador y a `CREDITS.md`) o una terminal `gcloud` con 2 a 4 pasos, hay llamadas **"Concepto clave"**, términos definidos en notas al pie y láminas **"Repaso rápido"** cuyas respuestas aparecen al clic. Está pensado para personas con dificultades de atención.
   - **Quiz tipo examen (`quiz`):** copia `pregunta` y `alternativas` tal como en la fuente (pueden ir en inglés, como en el examen) y escribe `explicacion` en español. Marca cada alternativa correcta con `"correcta": true`. Con `referencias` (hasta 2 `id` de otras láminas) aparece el botón **"Repasa lámina N"** con el titular de esa lámina. Si la fuente marcaba otra letra, ponla en `respuesta_fuente` y la lámina lo avisa en ámbar. Las alternativas entran solas, el clic 1 marca la correcta en verde y atenúa las demás, y el clic 2 muestra la explicación. Si todo no cabe a 12 pt, el render agrega una lámina de respuesta con el botón "◂ Ver pregunta". `pregunta` también acepta una lista que mezcla texto y `{"imagen": ruta}` para dejar cada imagen en su lugar, y cada alternativa acepta `imagen`. Cuando las alternativas son imágenes grandes, el render usa tres láminas: enunciado, alternativas en dos columnas y respuesta. Con más de 5 capítulos la agenda pasa a dos columnas. El texto de la fuente queda fuera de las reglas de densidad, siglas y puntuación, porque se conserva tal cual.
   - **Color e icono por capítulo:** en `capitulos` cada capítulo recibe color en orden (1 azul `#1A73E8`, 2 verde `#188038`, 3 amarillo `#FBBC04` con texto oscuro, 4 rojo `#C5221F`; `color` lo cambia), un `icono` (id de Material Symbols, recoloreado según el fondo) y un `resumen` de una línea. El color pinta la portadilla, la píldora de contexto y las palabras `[[...]]`.
   - **Términos al pie:** no hay lámina de glosario. Define siglas y conceptos en inglés en la clave `terminos` (`{termino, definicion}`, usa `A / B` para variantes). Cada uno se explica una sola vez al pie de la lámina donde aparece (máx. 3 por lámina, nunca en portada ni cierre). Si un término no aparece o hay más de 3 nuevos en una lámina, el render falla. Los `glosario` antiguos se convierten solos.
   - **Fotos reales:** las láminas `concepto_visual` llevan foto con autor y licencia. Para más imágenes abiertas usa `scripts/fetch_gcp_images.py`, siempre con créditos.
   - **Herramientas que ahorran tokens:** `python scripts/inspect_deck.py archivo.pptx` (o `.json`) imprime una línea por lámina con master, color, título, notas al pie, iconos, fotos, transición, animaciones y palabras. `python scripts/preview_deck.py archivo.pptx` genera hojas de contacto PNG en `dist/preview` (Windows con PowerPoint). `python scripts/snap_slideshow.py archivo.pptx --slides 8,36` corre la presentación real en una ventana y captura cada lámina antes del primer clic y después de cada clic, para ver lo que ve el público (respuestas que se adelantan, pasos que esperan un clic).
7. **Para aprender o enseñar Google Cloud:** aprovecha comparativas (`Compute Engine vs. GKE vs. Cloud Run`, `Cloud SQL vs. BigQuery`), diagramas con [`docs/catalogo-imagenes.md`](catalogo-imagenes.md) (34 fotos), comandos `gcloud` y flashcards en `R1..Rn`.
8. **Flujo visual en diagramas:** dibuja de **izquierda a derecha** (Usuario -> Borde/Red -> Servidores y Apps -> Datos/IA). Consulta detalles en [`docs/guia-diagramas-arquitectura.md`](guia-diagramas-arquitectura.md).

---

## 4. Cómo configurar Microsoft Copilot Brand Kit paso a paso

1. Exporta [`brand-kit/manual-de-marca-gcp.html`](../brand-kit/manual-de-marca-gcp.html) a PDF desde tu navegador (**Imprimir -> Guardar como PDF**), o usa el PDF ya compilado `brand-kit/manual-de-marca-gcp.pdf`.
2. En el administrador del Kit de marcas de Copilot:
   - Carga [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx).
   - Ingresa los 12 colores con **`Color name` + `Código HEX`** de [`brand-kit/01-colores.md`](../brand-kit/01-colores.md).
   - Sube las 12 fuentes estáticas `.ttf` (4 Plus Jakarta Sans, 5 Roboto y 3 Roboto Mono) de `brand-kit/copilot-upload/05_Fonts/`.
   - Sube **tu logotipo únicamente si aplica** siguiendo [`brand-kit/03-logotipos.md`](../brand-kit/03-logotipos.md).
   - Sube los iconos de [`brand-kit/copilot-upload/03_Icons_PNG/`](../brand-kit/copilot-upload/03_Icons_PNG) (45 PNG 2026) y [`03_Icons_UI_SVG/`](../brand-kit/copilot-upload/03_Icons_UI_SVG) (155 Material Symbols).
   - Sube las **6 Skills `.zip`** de [`brand-kit/copilot-upload/07_Skills/`](../brand-kit/copilot-upload/07_Skills) (incluyendo **`gcp-learning-study-decks.zip`** para estudio/aprendizaje).
   - Copia las reglas de [`brand-kit/04-estilo-visual-iconos.md`](../brand-kit/04-estilo-visual-iconos.md) y [`brand-kit/05-voz-y-terminologia.md`](../brand-kit/05-voz-y-terminologia.md).

---

## 5. Reglas rápidas de marca y créditos

- **Tu marca siempre va primero:** Si presentas una solución de tu empresa sobre GCP, coloca tu logotipo antes que el de Google Cloud y no impliques respaldo oficial.
- **No alteres iconos ni logotipos:** Sin deformaciones, sin sombras paralelas ni cambios de color.
- **Conserva los créditos:** Mantén la atribución de iconos, Material Symbols, Plus Jakarta Sans, Roboto y fuentes de fotografía según [`CREDITS.md`](../CREDITS.md).
- **Arcos y degradados originales:** las formas decorativas se generan en código bajo la licencia MIT del repositorio, sin copiar imágenes de terceros. Google Cloud, BigQuery, Vertex AI, Cloud Run, GKE y los logotipos relacionados son marcas de Google LLC. Este repositorio es una plantilla comunitaria independiente, sin afiliación ni respaldo de Google.
