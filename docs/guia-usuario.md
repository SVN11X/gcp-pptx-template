# Guía de usuario: cómo usar la plantilla y el Kit de marcas

Esta guía explica cómo usar el repositorio sin conocimientos técnicos de programación, tanto en **PowerPoint** como al configurar **Microsoft Copilot**, **Gemini** o **Claude**.

---

## 1. Preparar tu equipo en 5 minutos

1. **Instala las tipografías oficiales gratuitas (`Roboto` y `Roboto Mono`):**
   - Sigue las instrucciones de [`assets/fonts/README.md`](../assets/fonts/README.md).
   - Instala los archivos `.ttf` ubicados dentro de la carpeta `static/` de cada descarga de Google Fonts.
   - Si otras personas abrirán el archivo en PowerPoint Web sin fuentes instaladas, el diseño funciona con `Aptos` o `Segoe UI` como respaldo.
2. **Elige la plantilla `.pptx` adecuada en [`templates/`](../templates/README.md):**
   - [`plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx): Para editar manualmente. Incluye 8 diapositivas de negocio/arquitectura + 1 hoja de recursos editables (diapositiva 9 con zonas e iconos 2026 listos para copiar y pegar) + 1 portada oscura alternativa con créditos (diapositiva 10).
   - [`plantilla-gcp-copilot.pptx`](../templates/plantilla-gcp-copilot.pptx): Para subir directamente al **Kit de marcas de Microsoft Copilot** (solo las 8 diapositivas estructurales con *Note steering*).

---

## 2. Cómo elegir el icono correcto (Regla 2026)

Google Cloud renovó su sistema de iconos (vigente en 2025/2026):

1. **Primero busca el servicio en [`docs/catalogo-iconos-2026.md`](catalogo-iconos-2026.md):**
   - Si aparece como **Core (4 colores)** (ej. `BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `AlloyDB`, `Cloud SQL`, `Cloud Storage`, `Looker`, `Vertex AI`), usa el archivo de `assets/icons/core/<servicio>/`.
   - Si aparece como **Categoría (2 colores)** (ej. `Pub/Sub`, `Dataflow`, `Cloud Functions`, `Firestore`, `VPC`, `Cloud Armor`, `Cloud IAM`, `Secret Manager`, `Cloud Monitoring`), usa el icono de `assets/icons/category/<categoria>/` **y escribe siempre el nombre oficial del servicio debajo o al lado**.
2. **Conceptos genéricos (usuario, candado, alerta, reloj, servidor on-prem):**
   - Ya cuentas con **52 iconos SVG de Material Symbols Outlined** listos en [`assets/icons/material-symbols/svg/`](../assets/icons/material-symbols/svg) (ver guía en [`catalogo-material-symbols.md`](catalogo-material-symbols.md)).
   - Si necesitas más símbolos del índice completo de 4,304 entradas disponibles, consulta [fonts.google.com/icons](https://fonts.google.com/icons) o extráelos con `scripts/import_material_symbols.py`.
3. **Qué evitar:**
   - No uses los iconos azules de 2 tonos de `assets/icons/legacy/` en presentaciones nuevas (Google los marcó como deprecados desde 2026).

---

## 3. Cómo editar un diagrama de arquitectura en PowerPoint

1. Abre la diapositiva **9 (Kit de diagramación GCP 2026)** de `plantilla-gcp-2026.pptx`.
2. Copia el bloque de zona oficial que necesites (por ejemplo, `Subred / VPC #EDE7F6` o `Clúster GKE #FCE4EC`) y pégalo en la diapositiva **3 (Arquitectura de referencia)**.
3. Inserta los iconos `.png` (compatibilidad universal) o `.svg` (vectorial) manteniendo su proporción 1:1 y con su etiqueta oficial debajo.
4. Dibuja el flujo de **izquierda a derecha** (Usuario -> Borde/Red -> Cómputo -> Datos/IA). Consulta todos los detalles visuales en [`docs/guia-diagramas-arquitectura.md`](guia-diagramas-arquitectura.md).
5. Elimina las diapositivas 9 y 10 (o mueve los créditos a tu cierre) antes de enviar la presentación final al cliente.

---

## 4. Cómo configurar Microsoft Copilot Brand Kit paso a paso

1. Exporta [`brand-kit/manual-de-marca-gcp.html`](../brand-kit/manual-de-marca-gcp.html) a PDF desde tu navegador (**Imprimir -> Guardar como PDF**).
2. En el administrador del Kit de marcas de Copilot:
   - Carga [`templates/plantilla-gcp-copilot.pptx`](../templates/plantilla-gcp-copilot.pptx).
   - Carga el PDF del manual en *Brand Guidelines PDF*.
   - Ingresa los 12 códigos HEX de [`brand-kit/01-colores.md`](../brand-kit/01-colores.md).
   - Sube las fuentes de `Roboto` y `Roboto Mono`.
   - Sube **tu logotipo primero** siguiendo [`brand-kit/03-logotipos.md`](../brand-kit/03-logotipos.md).
   - Sube los iconos de [`brand-kit/copilot-upload/04_Iconos/`](../brand-kit/copilot-upload/04_Iconos).
   - Copia las reglas de [`brand-kit/04-estilo-visual-iconos.md`](../brand-kit/04-estilo-visual-iconos.md) y [`brand-kit/05-voz-y-terminologia.md`](../brand-kit/05-voz-y-terminologia.md).

---

## 5. Reglas rápidas de marca y créditos

- **Tu marca siempre va primero:** Si presentas una solución de tu empresa sobre GCP, coloca tu logotipo antes que el de Google Cloud y no impliques respaldo oficial.
- **No alteres iconos ni logotipos:** Sin deformaciones, sin sombras paralelas ni cambios de color.
- **Conserva los créditos:** Mantén la atribución de iconos, Material Symbols, Roboto y fuentes de fotografía según [`CREDITS.md`](../CREDITS.md).
