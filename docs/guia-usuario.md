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
4. **Revisa la calidad con el linter UX:** `python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx` (también acepta un `.json`, que se renderiza primero). Comprueba capítulos y agenda, notas al pie (R2), siglas explicadas (R3), densidad, iconos, enlaces, payback con inversión inicial, contraste WCAG AA, créditos, animaciones y pasos de aprendizaje (R12). `python scripts/validate_repo.py` lo ejecuta sobre la plantilla y los dos ejemplos.
5. **Reglas de datos que el renderizador exige:** payback o ROI solo con la **inversión inicial visible** (payback = inversión inicial / ahorro mensual) y las columnas numéricas con cifras reales.
6. **Modo aprendizaje GCP:** `python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx` genera un deck de 40 láminas con `modo_uso` `aprendizaje_gcp`. El contenido aparece **una idea por clic**, las láminas `concepto_visual` combinan una foto (su crédito va a las notas del orador y a `CREDITS.md`), una terminal `gcloud`, un archivo de código (`visual.codigo` con `visual.archivo`, sin el prompt `$`) o un flujo corto de arriba abajo (`visual.flujo`, de 2 a 4 nodos con `texto`, `icono` y una `nota` opcional) con 2 a 4 pasos, las láminas `pilares` aceptan una `nota` de una línea bajo las columnas, hay llamadas **"Concepto clave"**, términos definidos en notas al pie y láminas **"Repaso rápido"** cuyas respuestas aparecen al clic. Está pensado para personas con dificultades de atención.
   - **Quiz tipo examen (`quiz`):** copia `pregunta` y `alternativas` tal como en la fuente (pueden ir en inglés, como en el examen) y escribe `explicacion` en español. Marca cada alternativa correcta con `"correcta": true`. Con `referencias` (hasta 2 `id` de otras láminas) aparece el botón **"Repasa lámina N"** con el titular de esa lámina. Si la fuente marcaba otra letra, ponla en `respuesta_fuente` y la lámina lo avisa en ámbar. Para quien estudia con poco inglés, `resumen` agrega una línea en español ("En corto") sobre el enunciado y `claves` (hasta 3 frases copiadas del enunciado) las muestra en azul y subrayadas. Las alternativas entran solas, el clic 1 marca la correcta en verde y atenúa las demás, y el clic 2 muestra la explicación. Si todo no cabe a 12 pt, el render agrega una lámina de respuesta con el botón "◂ Ver pregunta". `pregunta` también acepta una lista que mezcla texto y `{"imagen": ruta}` para dejar cada imagen en su lugar, y cada alternativa acepta `imagen`. Cuando las alternativas son imágenes grandes, el render usa tres láminas: enunciado, alternativas en dos columnas y respuesta. Con más de 5 capítulos la agenda pasa a dos columnas. El texto de la fuente queda fuera de las reglas de densidad, siglas y puntuación, porque se conserva tal cual.
   - **Por qué se descartan las otras (`motivo`):** cada alternativa incorrecta puede llevar `motivo`, una frase en español (unas 25 palabras como máximo) con la razón por la que falla. Si una alternativa lo lleva, toda incorrecta lo lleva y la correcta no, o el render da error con la lámina. La pregunta y las alternativas nunca lo muestran. En la lámina de respuesta, si las alternativas con sus motivos caben en la columna derecha (modo con la pregunta a la izquierda), cada motivo sale bajo su alternativa atenuada, en rojo y con una cruz, y el panel izquierdo conserva la explicación de la correcta. Si no caben, o el quiz usa los modos `largo` o `rejilla`, aparece una lámina extra justo después de la respuesta, titulada "¿Por qué no las otras?" y con el subtema más " | Descartes". Muestra cada alternativa incorrecta atenuada con su motivo, una por clic, y su enlace "Ver pregunta" lleva a la pregunta. Si las filas no caben en una lámina (4,68 pulgadas de alto), se reparten en las láminas que hagan falta, en el orden de las alternativas, tituladas "¿Por qué no las otras? (1 de 2)", "(2 de 2)" y así. Una alternativa con imagen conserva la imagen solo si todo cabe en una lámina. Si no, la imagen se cambia por una etiqueta como "Opción B (imagen)" junto al motivo. Un solo motivo que no cabe solo en una lámina da error. El linter cuenta los motivos dentro del límite de 130 palabras de un quiz.
   - **Color e icono por capítulo:** en `capitulos` cada capítulo recibe color en orden (1 azul `#1A73E8`, 2 verde `#188038`, 3 amarillo `#FBBC04` con texto oscuro, 4 rojo `#C5221F`; `color` lo cambia), un `icono` (id de Material Symbols, recoloreado según el fondo) y un `resumen` de una línea. El color pinta la portadilla, la píldora de contexto y las palabras `[[...]]`.
   - **Términos al pie:** no hay lámina de glosario. Define siglas y conceptos en inglés en la clave `terminos` (`{termino, definicion}`, usa `A / B` para variantes). Cada uno se explica una sola vez al pie de la lámina donde aparece (máx. 3 por lámina, nunca en portada ni cierre). Si un término no aparece o hay más de 3 nuevos en una lámina, el render falla. Los `glosario` antiguos se convierten solos.
   - **Fotos reales:** las láminas `concepto_visual` llevan foto con autor y licencia. Para más imágenes abiertas usa `scripts/fetch_gcp_images.py`, siempre con créditos.
   - **Capturas de pantalla:** `visual.ajuste` vale `cubrir` (por defecto, la foto se recorta para llenar la caja) o `contener`, que muestra la imagen entera sin recortar, centrada sobre una tarjeta clara con borde fino y esquinas redondeadas. Usa `contener` con capturas de consolas para que no se corten. El crédito va a las notas igual en los dos casos.
   - **Herramientas que ahorran tokens:** `python scripts/inspect_deck.py archivo.pptx` (o `.json`) imprime una línea por lámina con master, color, título, notas al pie, iconos, fotos, transición, animaciones y palabras. `python scripts/preview_deck.py archivo.pptx` genera hojas de contacto PNG en `dist/preview` (Windows con PowerPoint). `python scripts/snap_slideshow.py archivo.pptx --slides 8,36` corre la presentación real en una ventana y captura cada lámina antes del primer clic y después de cada clic, para ver lo que ve el público (respuestas que se adelantan, pasos que esperan un clic). `python scripts/pdf_text.py archivo.pptx --slides 46,55 --grep "source"` exporta a PDF con PowerPoint e imprime lo que un lector de PDF encuentra en esas láminas, para comprobar en una llamada un error que alguien reportó leyendo un PDF.
7. **Para aprender o enseñar Google Cloud:** aprovecha comparativas (`Compute Engine vs. GKE vs. Cloud Run`, `Cloud SQL vs. BigQuery`), diagramas con [`docs/catalogo-imagenes.md`](catalogo-imagenes.md) (34 fotos), comandos `gcloud` y flashcards en `R1..Rn`.
8. **Flujo visual en diagramas:** dibuja de **izquierda a derecha** (Usuario -> Borde/Red -> Servidores y Apps -> Datos/IA). Consulta detalles en [`docs/guia-diagramas-arquitectura.md`](guia-diagramas-arquitectura.md).

---

## 3 bis. Tipos de aprendizaje activo

Ocho tipos de lámina y dos campos pensados para estudiar con práctica de recuperación y bloques cortos. Todos usan `modo_uso` `aprendizaje_gcp`, necesitan `notas` y `capitulo` como cualquier lámina, y el ejemplo completo está en [`ai/ejemplo-estudio-gcp.json`](../ai/ejemplo-estudio-gcp.json). Si un texto no cabe, el render se detiene con un error en español que nombra la lámina.

| Tipo | Para qué sirve | Master |
|---|---|---|
| `prediccion` | La persona responde en voz alta antes de ver la respuesta | M10 |
| `pausa` | Descanso corto entre bloques | M03 |
| `mapa_progreso` | Abre un bloque y muestra dónde vas | M11 |
| `codigo_paso` | Recorre un código resaltando un bloque por clic | M07 |
| `flujo_eventos` | Un evento viaja de servicio en servicio con su registro | M05 |
| `arbol_decision` | Un árbol de sí o no que abre una pregunta por clic | M09 |
| `origen` | Quién creó un concepto, cuándo, qué problema resolvió y casos reales | M07 |
| `maqueta` | Un dibujo de una consola o app hecho con formas, sin captura real | M07 |
| `caza_error` | Código con un error escondido: una pista, luego la falla y la corrección | M07 |
| `terminal_paso` | Una sesión de terminal: cada clic escribe un comando y su salida | M07 |
| `linea_instancias` | Instancias en el tiempo: arranque en frío, reutilización y escalado | M07 |
| `anatomia_pregunta` | Un enunciado tipo examen con las frases que deciden la respuesta | M07 |
| `completa_comando` | Un comando real con un hueco: eliges la pieza que falta | M07 |
| `matriz_permisos` | Quién puede llamar a qué: cada clic destapa una celda con su motivo | M07 |
| `ordena_pasos` | Pasos mezclados: cada clic pone el número de orden de uno | M07 |
| `mito_realidad` | Frases que un principiante cree: cada clic dice si es mito o realidad | M07 |
| `capas_imagen` | Capas de un `Dockerfile`: cada clic revela una capa con caché y peso | M07 |
| `pipeline_cicd` | Etapas de CI/CD en línea: cada clic avanza el artefacto o frena un fallo | M07 |
| `duelo_plataformas` | Escenario de examen contra 2 o 3 plataformas: descarta y corona la ganadora | M07 |
| `ciclo_contenedor` | Estados del ciclo de vida de un contenedor con su cobro y transición | M07 |
| `cascada_iam` | Jerarquía de recursos y herencia de políticas IAM de arriba hacia abajo | M07 |
| `divisor_trafico` | Revisiones inmutables y migración porcentual de tráfico paso a paso | M07 |
| `bucle_reconciliacion` | Estado deseado contra estado real con el bucle observar, comparar y actuar | M07 |
| `selector_etiquetas` | Un Service elige sus Pods por etiquetas, un selector por clic | M07 |
| `rollout_en_vivo` | Actualización gradual de Pods en una línea de tiempo que crece, con parada por readiness | M07 |
| `detective_sintomas` | Diagnóstico: de un síntoma a la causa con un comando por pista | M07 |
| `reto_pistas` | Reto de laboratorio con pistas, una por clic, y la solución en su propia lámina | M07 |
| `laboratorio_prompt` | Entrada multimodal a la izquierda y salidas por configuración paso a paso | M07 |
| `selector_modelo` | Escenario de carga frente a 3 o 4 modelos: veredicto y costo paso a paso | M07 |
| `anatomia_agente` | Ciclo de un agente de IA en 4 o 5 piezas con capa y conectores por clic | M07 |

### `prediccion`

- **Campos:** `titular`, `opciones` (2 a 4, cada una `{texto, correcta, motivo}` y al menos una correcta, `motivo` opcional), `explicacion` y `consigna` (opcional, por defecto "Responde en voz alta antes del clic").
- **Qué aparece:** la consigna y las opciones entran solas. El clic 1 marca la correcta en verde y atenúa las demás. El clic 2 muestra "Por qué".
- **Límites:** hasta 4 opciones, y la explicación debe caber bajo ellas. `motivo` es una frase de hasta unas 16 palabras que explica por qué una opción es incorrecta. Se dibuja bajo su tarjeta, con un icono de cruz y en rojo, solo en la lámina de respuesta, y la pregunta nunca lo muestra. Si una opción lo lleva, toda opción incorrecta lo lleva y la correcta no (error con el número de lámina). La fila de tarjetas baja lo que ocupe el motivo más largo (2 a 3 líneas con 3 opciones), así que la explicación debe seguir cabiendo.

```json
{"tipo": "prediccion", "capitulo": 2, "titular": "Antes del clic: ¿cuántas instancias quedan sin tráfico?",
 "opciones": [{"texto": "Una siempre encendida"}, {"texto": "Cero hasta la siguiente solicitud", "correcta": true}],
 "explicacion": "Cloud Run escala a cero cuando no hay tráfico.", "notas": "..."}
```

### `pausa`

- **Campos:** `titular`, `minutos` (entero de 1 a 15), `acciones` (2 o 3, cada una `{texto, icono}` con un id de Material Symbols) y `al_volver`.
- **Qué aparece:** todo entra solo, sin clics: el anillo con los minutos, cada acción y la frase "Al volver".
- **Límites:** cada acción cabe en una fila de 0,75 pulgadas.

```json
{"tipo": "pausa", "capitulo": 2, "titular": "Descansa cinco minutos", "minutos": 5,
 "acciones": [{"texto": "Camina lejos de la pantalla", "icono": "directions_walk"}, {"texto": "Toma agua", "icono": "local_cafe"}],
 "al_volver": "responde de memoria qué plataforma elegirías", "notas": "..."}
```

### `mapa_progreso`

- **Campos:** `titular`, `bloques` (2 a 8, cada uno `{titulo, icono opcional}`), `actual` (entero desde 1) y `meta` (objetivo del bloque actual).
- **Qué aparece:** todo entra solo. Los bloques hechos van en verde con una marca, el actual crece con la insignia "Ahora" y los pendientes muestran su número.
- **Límites:** cada título ocupa como máximo 2 líneas. Si los títulos no caben en una sola fila, se alternan arriba y abajo del eje y la insignia "Ahora" pasa al lado opuesto del título actual. Con 8 bloques, los títulos de los extremos son los más estrechos, así que consérvalos cortos.

```json
{"tipo": "mapa_progreso", "capitulo": 2, "titular": "Vas en el bloque 1 de 4",
 "bloques": [{"titulo": "Ejecución"}, {"titulo": "Datos"}, {"titulo": "Eventos"}, {"titulo": "Práctica"}],
 "actual": 1, "meta": "elegir la plataforma de ejecución", "notas": "..."}
```

### `codigo_paso`

- **Campos:** `titular`, `archivo` (nombre en la cabecera), `lineas` (3 a 18, con su sangría) y `focos` (2 a 5, cada uno `{desde, hasta, titulo, detalle}` con números de línea desde 1).
- **Qué aparece:** la tarjeta de código entra sola. Cada clic resalta un foco y explica qué hace. Al pasar al siguiente, el resalte anterior se desvanece, así que siempre hay uno solo visible. Las líneas que empiezan con `#` se atenúan.
- **Límites:** el código se reduce de 13 a 10 pt hasta caber en ancho y alto. Si ni así cabe, o la explicación pasa del límite inferior, el render se detiene.

```json
{"tipo": "codigo_paso", "capitulo": 2, "titular": "Una API mínima para Cloud Run", "archivo": "main.py",
 "lineas": ["import os", "from flask import Flask", "app = Flask(__name__)"],
 "focos": [{"desde": 3, "hasta": 3, "titulo": "La aplicación", "detalle": "Flask atiende cada solicitud."},
           {"desde": 1, "hasta": 2, "titulo": "Las importaciones", "detalle": "Traen el entorno y Flask."}], "notas": "..."}
```

### `flujo_eventos`

- **Campos:** `titular`, `disposicion` (`fila` por defecto, o `estrella`), `nodos` (3 a 6, cada uno `{id, titulo, detalle opcional, icono o icon_type e icon_id}`) y `eventos` (2 a 5, cada uno `{desde, hasta, evento, detalle}` con los `id` de los nodos).
- **Qué aparece:** los nodos y el registro de eventos entran solos. Cada clic dibuja una flecha, escribe una línea en el registro y hace pulsar el nodo de destino.
- **Flecha, número y color:** cada salto es una línea fina con una punta triangular pequeña, a 0.1 in de cada tarjeta. El número va aparte, en un círculo con anillo blanco: al centro de la línea si la flecha mide 0.9 in o más, y encima de ella si es más corta, como pasa con 5 o 6 nodos. Cada evento usa un color propio, en orden azul, verde, amarillo y rojo, y a partir del quinto vuelve al azul. El color es el mismo en la flecha, el círculo y el número del registro. Si dos eventos van en sentidos opuestos entre los mismos nodos, sus flechas corren en dos carriles separados. En `estrella` el primer nodo es una tarjeta alta con una columna de servicios a cada lado y una flecha recta hacia cada uno, de modo que se vea la dirección.
- **Límites:** `desde` y `hasta` deben ser nodos distintos. En `estrella` el primer nodo va al centro y todos los eventos deben tocarlo. Cada título de nodo cabe en su caja y el registro cabe sobre el borde inferior.

```json
{"tipo": "flujo_eventos", "capitulo": 2, "titular": "Un archivo viaja de Cloud Storage a BigQuery",
 "nodos": [{"id": "gcs", "titulo": "Cloud Storage", "icono": "cloud_upload"}, {"id": "run", "titulo": "Cloud Run", "icono": "rocket_launch"}, {"id": "bq", "titulo": "BigQuery", "icono": "database"}],
 "eventos": [{"desde": "gcs", "hasta": "run", "evento": "object.finalized", "detalle": "termina la subida"},
             {"desde": "run", "hasta": "bq", "evento": "insert rows", "detalle": "guarda las filas"}], "notas": "..."}
```

### `arbol_decision`

- **Campos:** `titular` y `arbol`. Una pregunta es `{pregunta, si, no, etiqueta_si, etiqueta_no}` y sus ramas `si` y `no` son otra pregunta o una respuesta `{respuesta, detalle, icono}`. Las etiquetas valen "Sí" y "No" por defecto.
- **Qué aparece:** la pregunta raíz entra sola. Cada clic abre una pregunta: dibuja sus dos flechas con etiqueta y hace entrar a sus dos hijos.
- **Límites:** como máximo 3 preguntas en un camino y de 2 a 5 respuestas. Cada pregunta ocupa 2 líneas y cada respuesta, con su detalle, 2 líneas en total.
- **Escalera:** cuando cada pregunta tiene una respuesta de un lado, el árbol es una cadena y se dibuja solo como escalera, sin ningún campo extra. Cada pregunta ocupa una fila, la respuesta va a la derecha y la rama que sigue baja a la pregunta siguiente. Un árbol equilibrado se dibuja como antes y deja al menos 0.12 in entre cada etiqueta y las cajas.

```json
{"tipo": "arbol_decision", "capitulo": 2, "titular": "Dos preguntas para elegir dónde ejecutar",
 "arbol": {"pregunta": "¿Es un contenedor sin estado?",
           "si": {"respuesta": "Cloud Run", "detalle": "Escala a cero", "icono": "rocket_launch"},
           "no": {"respuesta": "Compute Engine", "detalle": "Máquina virtual", "icono": "host"}}, "notas": "..."}
```

### Celdas con semáforo en `tabla`

Una celda de `filas` puede ser un texto o un objeto `{semaforo, texto}`. El `semaforo` vale `verde`, `amarillo` o `rojo`. Se dibuja un semáforo de tres luces con solo la del valor encendida y el `texto` a su lado, así la intensidad se lee de un vistazo y no depende solo del color. Otro valor o un `texto` vacío es un error. Las celdas de texto siguen igual.

```json
{"tipo": "tabla", "capitulo": 2, "titular": "Empezar es fácil en Cloud Run y difícil en GKE",
 "encabezados": ["Servicio", "Para empezar", "Por qué"],
 "filas": [["Cloud Run", {"semaforo": "verde", "texto": "Fácil"}, "Sube un contenedor"],
           ["GKE", {"semaforo": "rojo", "texto": "Difícil"}, "Hay clústeres que aprender"]], "notas": "..."}
```

### Iconos opcionales de tipos existentes

Cada campo `icono` es el id de un Material Symbol de `assets/icons/material-symbols/svg` y es opcional. Sin él, la lámina se dibuja igual que antes.

- **`antes_despues`:** `icono` en cada `criterios[]`. Se dibuja en el color de `delta_color`, antes del nombre del criterio en la tarjeta de arriba y antes del delta en la tarjeta de abajo. Límites: el texto del criterio y el delta pierden 0,38 pulgadas de ancho, así que los criterios largos pueden ocupar una línea más.
- **`mito_realidad`:** `icono` en cada `frases[]`. Se dibuja en un círculo en lugar de la insignia con el número de la frase, en rojo si el veredicto es `mito` y en verde si es `realidad`. Las frases sin `icono` conservan su número. Límites: ninguno nuevo, el círculo mide lo mismo que la insignia.
- **`repaso`:** el tipo se expande en dos láminas. La de preguntas muestra solo cada `pregunta`. La siguiente, con "◂ Ver preguntas", agrega cada `respuesta` y la `idea_clave`, para que un PDF no junte pregunta y respuesta. `icono` y `color` en cada `preguntas[]`. Cada tarjeta usa su propio icono y color (`azul`, `verde`, `amarillo` o `rojo`) en lugar del signo de pregunta y del color por orden. Se puede dar solo uno de los dos. Límites: ninguno nuevo, el icono ocupa el mismo lugar que el signo de pregunta.
- **`kpi_heroe`:** `icono` en cada `kpis[]`. Se dibuja encima del valor, alineado a su borde izquierdo y en el color del KPI. Límites: con algún icono el valor llega a 66 pt como máximo (sin iconos, 80 pt), para dejarle sitio.
- **`cierre`:** `icono` en cada `decisiones[]`. Se dibuja en el lugar de la insignia con el número, en el color de la tarjeta. Las decisiones sin `icono` conservan su número. Límites: ninguno nuevo.

### `origen`

- **Campos:** `titular`, `año`, `nombre`, `rol`, `organizacion`, `problema`, `casos` (de 1 a 3 textos cortos) `imagen` (opcional, una foto registrada en `assets/photos/manifest.json`, cuyo crédito va a las notas), `retrato` (opcional, otra foto registrada que se dibuja recortada en círculo en lugar de las iniciales, con su crédito en las notas), `retrato_foco` (opcional, `{x, y}` con fracciones de 0 a 1 de la foto para el centro del recorte, por defecto 0.5 y 0.4) y `retrato_pie` (opcional, un pie corto bajo el círculo, por ejemplo "Foto: TNW 2015") e `imagen_pie` (opcional, un pie bajo la `imagen` de la derecha, por ejemplo "Charla de Kubernetes, Google Cloud Summit 2017", útil para aclarar que quien habla en la foto no es la persona de la lámina).
- **Qué aparece:** la tarjeta del retrato con las iniciales (salen de `nombre`), el nombre, el rol, la organización y el año, y el problema entran solos. Cada caso real entra con un clic. Con `imagen`, la foto queda a la derecha. Sin ella la lámina se dibuja igual.
- **Límites:** el problema ocupa 3 líneas como máximo, cada caso 2, y 0 casos o más de 3 es un error. `retrato` e `imagen` pueden usarse en la misma lámina. En una foto horizontal el círculo muestra todo el alto y `retrato_foco.x` mueve el recorte a los lados. En una foto vertical `retrato_foco.y` lo mueve arriba o abajo. `retrato_pie` cabe en una línea (unos 30 caracteres) y, con él, el nombre, el rol y la organización deben ocupar 1 línea cada uno. `imagen_pie` exige `imagen` y ocupa hasta 2 líneas bajo la foto, que se acorta lo necesario. Nunca pongas el nombre de una persona sin identificar en un pie.

```json
{"tipo": "origen", "capitulo": 2, "titular": "Los microservicios nacieron para cambiar una parte sin tocar todo",
 "año": 2014, "nombre": "Martin Fowler", "rol": "Autor y ingeniero de software", "organizacion": "ThoughtWorks",
 "problema": "Un monolito crece tanto que un cambio pequeño obliga a desplegar todo.",
 "casos": ["Netflix migró a servicios en la nube desde 2009"], "notas": "..."}
```

### `maqueta`

- **Campos:** `titular`, `ventana` (el título de la barra), `menu` (de 2 a 6 opciones de la barra lateral, la primera activa) y `paneles` (de 2 a 4, cada uno `{titulo, icono, detalle opcional}` con un id de Material Symbols).
- **Qué aparece:** la ventana con su barra de título y la barra lateral entran solas y cada panel entra con un clic. Está hecha solo con formas e iconos registrados, sin archivo de imagen. Úsala cuando no hay una captura real, por ejemplo para mostrar un monolito como un script y una base de datos en la misma ventana.
- **Límites:** un título o detalle largo se corta con puntos suspensivos dentro de su panel y todo queda dentro de la lámina.

```json
{"tipo": "maqueta", "capitulo": 2, "titular": "Un monolito es un script y una base de datos en una ventana",
 "ventana": "Tienda en línea, un solo programa", "menu": ["Inicio", "Pedidos", "Pagos"],
 "paneles": [{"titulo": "Un solo script", "icono": "code"}, {"titulo": "Una sola base de datos", "icono": "database"}], "notas": "..."}
```

### `caza_error`

- **Campos:** `titular`, `archivo`, `lineas` (3 a 16), `pista` opcional, `error` (`{desde, hasta, titulo, detalle}`) y `arreglo` (`{lineas, titulo, detalle}` con 1 a 5 líneas corregidas).
- **Qué aparece:** el código y la pista entran solos, para que la persona busque el error antes de ver nada. El primer clic marca en rojo las líneas con la falla y la explica. El segundo muestra las líneas corregidas en una tarjeta con borde verde.
- **Límites:** el código se reduce de 15 a 10 pt y la corrección de 13 a 10 pt. Si no caben, o el panel pasa del límite inferior, el render se detiene.

```json
{"tipo": "caza_error", "capitulo": 1, "titular": "La función responde 200 aunque falte un dato", "archivo": "main.py",
 "pista": "Mira qué pasa después del error 400.",
 "lineas": ["@functions_framework.http", "def precio(request):", "    zona = request.args.get(\"zona\")", "    if zona is None:", "        resp = (\"Falta la zona\", 400)", "    return f\"Zona {zona}\""],
 "error": {"desde": 4, "hasta": 5, "titulo": "El 400 no sale", "detalle": "Arma el error, pero la función sigue y responde 200."},
 "arreglo": {"lineas": ["    if zona is None:", "        return (\"Falta la zona\", 400)"], "titulo": "Devuelve el error", "detalle": "Con return la función termina ahí."}, "notas": "..."}
```

### `terminal_paso`

- **Campos:** `titular`, `titulo` opcional de la terminal (por defecto Cloud Shell), `nota_salida` opcional bajo la terminal y `pasos` (2 a 4, cada uno `{comando, salida, titulo, detalle}`). `comando` es un texto o una lista de hasta 6 líneas para comandos con `\`. `salida` es opcional, con hasta 6 líneas.
- **Qué aparece:** la terminal vacía entra sola. Cada clic escribe un comando con su explicación al lado, y la salida aparece sola después. La salida es texto de máquina: el linter no la revisa como siglas.
- **Límites:** el texto baja de 13 a 10 pt hasta caber. Usa solo salidas reales, por ejemplo de la documentación oficial, y márcalas con `nota_salida` si las recortas.

```json
{"tipo": "terminal_paso", "capitulo": 1, "titular": "Dos comandos despliegan y describen una función",
 "nota_salida": "Salida resumida de la documentación oficial",
 "pasos": [{"comando": ["gcloud functions deploy vender \\", "  --gen2 --region=us-central1 --trigger-http"], "titulo": "Desplegar", "detalle": "Sube el código y crea la función."},
           {"comando": "gcloud functions describe vender --region=us-central1", "salida": ["state: ACTIVE"], "titulo": "Revisar", "detalle": "Muestra el estado y la URL."}], "notas": "..."}
```

### `linea_instancias`

- **Campos:** `titular`, `eje` opcional (por defecto Tiempo), `carriles` (1 a 4, cada uno `{id, titulo}`) y `tramos` (2 a 6, cada uno `{carril, desde, hasta, estado, etiqueta, detalle}`). `estado` es `frio`, `atiende`, `ociosa` o `apagada`. `desde` y `hasta` son unidades relativas, sin cifras de tiempo inventadas.
- **Qué aparece:** la leyenda de estados usados, los carriles vacíos y el eje entran solos. Cada clic dibuja un tramo numerado con el color de su estado, y su narración (etiqueta y detalle) se suma bajo el eje, en una grilla numerada de hasta 3 columnas. Las narraciones no se tapan, así un PDF las muestra en orden.
- **Límites:** dos tramos del mismo carril no se superponen, un tramo mide al menos 0.45 in y cada detalle ocupa hasta 2 líneas.

```json
{"tipo": "linea_instancias", "capitulo": 1, "titular": "La primera petición espera el arranque y la segunda no",
 "carriles": [{"id": "a", "titulo": "Instancia 1"}],
 "tramos": [{"carril": "a", "desde": 0, "hasta": 2, "estado": "frio", "etiqueta": "Arranque en frío", "detalle": "Sin instancias, la primera petición espera."},
            {"carril": "a", "desde": 2, "hasta": 4, "estado": "atiende", "etiqueta": "Atiende", "detalle": "La instancia responde."}], "notas": "..."}
```

### `anatomia_pregunta`

- **Campos:** `titular`, `fuente` (por ejemplo Práctica propia o el número del banco de preguntas), `enunciado` (hasta 80 palabras, en su idioma original), `pistas` (2 a 4, cada una `{frase, nota}` con `frase` copiada tal cual del enunciado), `opciones` (2 a 4, cada una `{letra, texto}`), `respuesta` (una letra) y `por_que`.
- **Qué aparece:** el enunciado y las opciones entran solos. Cada clic resalta una frase con su color y explica qué pide. El último clic marca en verde la opción correcta y muestra el porqué.
- **Límites:** el enunciado baja de 15 a 12 pt hasta caber con las opciones. Dos pistas no marcan el mismo texto. El enunciado y las opciones siguen las reglas del texto de examen: el linter no les aplica densidad ni siglas.

```json
{"tipo": "anatomia_pregunta", "capitulo": 1, "titular": "Dos frases del enunciado deciden la respuesta", "fuente": "Práctica propia",
 "enunciado": "A function sees slow responses only for the first buyers after a quiet period. You need to fix it with minimal code changes. What should you do?",
 "pistas": [{"frase": "only for the first buyers", "nota": "Lentitud solo al inicio: arranque en frío."}, {"frase": "minimal code changes", "nota": "La solución es de configuración."}],
 "opciones": [{"letra": "A", "texto": "Rewrite the function in Go."}, {"letra": "B", "texto": "Set a minimum number of instances."}],
 "respuesta": "B", "por_que": "Las instancias mínimas quedan calientes sin tocar el código.", "notas": "..."}
```

### `completa_comando`

- **Campos:** `titular`, `titulo` opcional de la terminal (Cloud Shell por defecto), `lineas` (1 a 8 líneas de un comando real con un solo hueco `____`, sin el prompt `$`), `pista` opcional, `opciones` (2 a 4, cada una `{letra, texto}`), `respuesta` (una letra) y `por_que`.
- **Qué aparece:** el tipo se expande en dos láminas, como `quiz`. La lámina de la pregunta muestra el comando con el hueco vacío, la pista y las opciones, sin la respuesta. La lámina siguiente, con el botón "◂ Ver pregunta", escribe la respuesta en el hueco, marca en verde la opción correcta y muestra el porqué. Así un PDF nunca junta pregunta y respuesta.
- **Límites:** cada línea con la respuesta escrita cabe en la tarjeta, de 14 a 10 pt. Cada palabra de una opción cabe en el panel sin cortarse. El código y las opciones son texto literal: el linter no les aplica las reglas de prosa.

```json
{"tipo": "completa_comando", "capitulo": 2, "titular": "Una bandera elige qué evento del bucket despierta la función",
 "lineas": ["gcloud functions deploy crear-entrada \\", "  --trigger-event-filters=\"type=____\""],
 "opciones": [{"letra": "A", "texto": "google.cloud.storage.object.v1.finalized"}, {"letra": "B", "texto": "google.cloud.storage.object.v1.deleted"}],
 "respuesta": "A", "por_que": "finalized llega cuando un objeto nuevo termina de escribirse.", "notas": "..."}
```

### `matriz_permisos`

- **Campos:** `titular`, `identidades` (2 o 3 filas), `destinos` (2 o 3 columnas, 6 celdas como máximo) y `celdas` (una por cada identidad y destino, cada una `{identidad, destino, valor, motivo}` con `valor` `si` o `no`), en el orden en que se destapan.
- **Qué aparece:** la grilla vacía entra sola. Cada clic llena una celda con Sí en verde o No en rojo y suma su motivo numerado bajo la grilla. En un PDF se ve la grilla completa con todos los motivos en orden.
- **Límites:** cada motivo cabe en 2 líneas.

```json
{"tipo": "matriz_permisos", "capitulo": 3, "titular": "Solo quien tiene el rol de invocador llama a cada función",
 "identidades": ["allUsers", "Cuenta del lector"], "destinos": ["vender", "validar-puerta"],
 "celdas": [{"identidad": "allUsers", "destino": "vender", "valor": "si", "motivo": "vender acepta llamadas sin autenticar."}, "..."], "notas": "..."}
```

### `ordena_pasos`

- **Campos:** `titular`, `consigna` opcional, `pasos` (3 a 5 `{titulo, detalle opcional, icono opcional}` escritos en el orden correcto) y `desorden` (el número de paso que va en cada posición, de izquierda a derecha, distinto del orden correcto).
- **Qué aparece:** las tarjetas entran mezcladas bajo el aviso del reto. Cada clic de la lámina de solución pone el número 1, luego el 2 y así, sobre su tarjeta, con un borde de color. La solución lleva su propio rótulo "Orden correcto" y no repite la consigna del reto. Las tarjetas miden lo que pide su texto y se centran en el cuerpo.
- **Límites:** los textos caben en la altura disponible.

```json
{"tipo": "ordena_pasos", "capitulo": 4, "titular": "Una función remota de BigQuery se arma en tres pasos",
 "pasos": [{"titulo": "Crear la conexión"}, {"titulo": "Dar el rol de invocador"}, {"titulo": "Crear la función"}], "desorden": [2, 3, 1], "notas": "..."}
```

### `mito_realidad`

- **Campos:** `titular` y `frases` (3 o 4, cada una `{frase, veredicto, motivo}` con `veredicto` `mito` o `realidad`, y al menos una de cada).
- **Qué aparece:** las frases entran solas. Cada clic pone la etiqueta Mito en rojo o Realidad en verde a la derecha de una frase, con su motivo.
- **Límites:** las frases y sus motivos caben en la altura disponible.

```json
{"tipo": "mito_realidad", "capitulo": 5, "titular": "Tres ideas sobre funciones que conviene revisar",
 "frases": [{"frase": "Una variable global se pierde en cada llamada.", "veredicto": "mito", "motivo": "Vive mientras la instancia sigue activa."}, "..."], "notas": "..."}
```

### `capas_imagen`

- **Campos:** `titular`, `capas_imagen` (3 a 6 `{instruccion, detalle, tamano, estado}` con `estado` `cache`, `nueva` o `descartada`) y `resumen` opcional.
- **Qué aparece:** los huecos de las capas entran solos. Cada clic revela una capa con su instrucción, tamaño y etiqueta de caché. Al final aparece el `resumen` inferior si existe.
- **Límites:** cada `instruccion` y cada `detalle` caben en una línea.

```json
{"tipo": "capas_imagen", "capitulo": 1, "titular": "Poner lo que cambia al final aprovecha la caché",
 "capas_imagen": [{"instruccion": "FROM python:3.12-slim", "detalle": "Base ligera de Python.", "tamano": "45 MB", "estado": "cache"}, "..."],
 "resumen": "Cambiar el código solo reconstruye las capas finales.", "notas": "..."}
```

### `pipeline_cicd`

- **Campos:** `titular`, `etapas` (3 a 5 `{titulo, salida, servicio opcional, entrada opcional, icono opcional, estado opcional}` con `estado` `ok` o `bloqueo`) y `nota_pipeline` opcional.
- **Qué aparece:** cada clic revela una etapa y la flecha que la conecta con la anterior. Una etapa con `estado` `bloqueo` se marca en rojo.
- **Límites:** los textos de cada etapa caben en el alto disponible.

```json
{"tipo": "pipeline_cicd", "capitulo": 1, "titular": "Cloud Build convierte código fuente en una imagen firmada",
 "etapas": [{"titulo": "Código", "salida": "Commit en main"}, {"titulo": "Compila", "servicio": "Cloud Build", "salida": "Imagen Docker"}, {"titulo": "Guarda", "servicio": "Artifact Registry", "salida": "v1.4 lista"}], "notas": "..."}
```

### `duelo_plataformas`

- **Campos:** `titular`, `escenario`, `candidatos` (2 o 3 `{nombre, gana, motivo, icono opcional}` con exactamente un `gana: true`) y `regla`.
- **Qué aparece:** el escenario y las tarjetas de candidatos entran solos. El clic 1 descarta los perdedores con su motivo. El clic 2 marca el ganador en verde y muestra la `regla` inferior.
- **Límites:** los motivos caben dentro de cada tarjeta.

```json
{"tipo": "duelo_plataformas", "capitulo": 2, "titular": "Cuando no quieres gestionar clústeres, gana Cloud Run",
 "escenario": "API HTTP sin estado que escala a cero.",
 "candidatos": [{"nombre": "GKE", "gana": false, "motivo": "Exige administrar clúster y nodos."}, {"nombre": "Cloud Run", "gana": true, "motivo": "Ejecuta contenedores sin clúster."}],
 "regla": "Sin requisitos de Kubernetes, elige Cloud Run.", "notas": "..."}
```

### `ciclo_contenedor`

- **Campos:** `titular`, `estados` (3 a 5 `{nombre, detalle, cobro, senal opcional}` con `cobro` `cobra`, `sin_cobro` o `opcional`) y `nota_ciclo` opcional.
- **Qué aparece:** las ranuras entran solas. Cada clic revela un estado del ciclo de vida con su etiqueta de cobro, señal técnica y flecha de transición. Al final aparece `nota_ciclo`.
- **Límites:** cada `senal` cabe en una línea y los textos de cada estado caben en la altura disponible.

### `cascada_iam`

- **Campos:** `titular`, `niveles` (3 o 4 `{nivel, recurso, politica, efecto, icono opcional}` con `efecto` `permite`, `hereda` o `bloquea`) y `nota_iam` opcional.
- **Qué aparece:** las ranuras escalonadas entran solas. Cada clic revela un nivel de la jerarquía con su conector desde el padre y su efecto efectivo.
- **Límites:** el encabezado `nivel: recurso` cabe en una línea.

### `divisor_trafico`

- **Campos:** `titular`, `escenario`, `pasos_trafico` (2 a 4 `{etiqueta, nota, revisiones}` donde cada revisión lleva `{nombre, porcentaje, estado, tag opcional}` con suma 100 por paso) y `regla` opcional.
- **Qué aparece:** el escenario y las ranuras entran solos. Cada clic revela una etapa de tráfico con la barra proporcional, etiquetas de revisión en `0%` y nota explicativa.
- **Límites:** las sumas por paso deben ser `100` y las notas caben en su fila.

### `bucle_reconciliacion`

- **Campos:** `titular`, `objeto` (por ejemplo `Pod`, hasta 12 caracteres), `deseado` (`{texto, cantidad}` con `cantidad` de 1 a 6), `eventos` (1 a 3 `{accion, real, reaccion, final opcional}` donde `real` es cuántos objetos existen justo después del evento y `final` cuántos quedan tras la reacción, por defecto `deseado.cantidad`) y `concepto_clave` opcional (unas 20 palabras, banda inferior). Cada evento admite `icono` (opcional, un Material Symbol como `delete`, `cloud_off` o `add_circle`), que se dibuja al inicio de la tarjeta del evento.
- **Qué aparece:** los paneles "Estado deseado" y "Estado real" con el mismo número de fichas, el bucle Observar, Comparar, Actuar y las filas de eventos vacías entran solos. Cada evento usa dos clics: el primero muestra qué se rompe y el panel real cambia (hueco rojo punteado si falta, ficha amarilla con aviso si sobra). El segundo muestra la reacción y el panel vuelve al número final (fichas nuevas en verde con la etiqueta "nuevo").
- **Límites:** hasta 6 fichas por panel. Con un `objeto` de hasta 4 caracteres (por ejemplo `Pod`) las fichas van en una sola fila por panel. Con un nombre más largo (por ejemplo `Service`) van en filas de 3 y la lámina puede no caber con 3 eventos. Cada texto de evento y de reacción ocupa hasta 2 líneas, unos 47 caracteres por línea, y el `concepto_clave` cabe en una o dos líneas. En la vista estática (PDF o impresión) el panel real muestra el estado final y las filas listan cada evento y su reacción en orden. Los textos de eventos y reacciones y el `concepto_clave` cuentan para el límite de 65 palabras de la lámina (R4): con 3 eventos y una banda de 15 palabras caben unas 7 palabras por frase. Con 1 o 2 eventos el alto libre se reparte: las fichas llegan a 1,0 pulgada de alto (con 3 eventos, 0,7), el texto de los eventos pasa de 12,5 a 14 pt, los nombres de ficha a 14 pt si caben y el bloque queda centrado en vertical. El icono resta 0,42 pulgadas al texto del evento, que sigue limitado a 2 líneas.

```json
{"tipo": "bucle_reconciliacion", "capitulo": 2, "titular": "Kubernetes compara lo deseado con lo real y actúa hasta que coincidan",
 "objeto": "Pod", "deseado": {"texto": "replicas: 3", "cantidad": 3},
 "eventos": [{"accion": "Se cae un Pod por un error del nodo.", "real": 2, "reaccion": "El controlador crea un Pod nuevo.", "final": 3}],
 "concepto_clave": "El controlador observa, compara y actúa hasta igualar lo deseado.", "notas": "..."}
```

### `selector_etiquetas`

- **Campos:** `titular`, `pods` (3 a 6 `{nombre, etiquetas}` con 1 a 3 pares clave: valor), `selectores` (1 a 3 `{servicio, selector, explicacion, sin_coincidencias opcional}` con 1 a 2 pares en `selector`) y `concepto_clave` opcional. Cada clave y cada valor tiene hasta 18 caracteres.
- **Qué aparece:** las fichas de Pods con sus etiquetas como pegatinas y las filas vacías de selectores entran solas. Cada clic aplica un selector: su fila muestra el Service, el selector literal, la explicación y los nombres de los Pods que coinciden, y esos Pods reciben un borde con el color y el número del selector. Las coincidencias se calculan de las etiquetas: deben estar todos los pares del selector.
- **Límites:** con 1 a 4 Pods van en una fila y con 5 o 6 en dos filas de 3. Un `nombre` de Pod admite unos 17 caracteres en la fila de 4 y unos 27 en las filas de 3 con 3 selectores. Cada etiqueta `clave: valor` admite unos 25 caracteres en la fila de 4 y unos 35 en las filas de 3, y se ve en una pegatina. Una clave o un valor admite 18 caracteres. Un selector sin coincidencias es un error salvo con `"sin_coincidencias": true` (caso didáctico válido, que entonces no puede coincidir con ningún Pod). La explicación con los Pods que coinciden ocupa hasta 2 líneas y cuenta, con el `concepto_clave`, para el límite de 65 palabras de la lámina (R4). Un texto con una opción como `--type=LoadBalancer` nunca se parte después de los guiones. En la vista estática cada fila nombra sus Pods, así que no depende de los bordes apilados.

```json
{"tipo": "selector_etiquetas", "capitulo": 3, "titular": "Un Service encuentra sus Pods por etiquetas y no por nombre",
 "pods": [{"nombre": "web-a1", "etiquetas": {"app": "web", "tier": "front"}}, {"nombre": "api-c3", "etiquetas": {"app": "api"}}, {"nombre": "web-b2", "etiquetas": {"app": "web"}}],
 "selectores": [{"servicio": "web-svc", "selector": {"app": "web"}, "explicacion": "Elige cada Pod con app web."}],
 "concepto_clave": "El Service busca por etiquetas, nunca por nombre.", "notas": "..."}
```

### `rollout_en_vivo`

- **Campos:** `titular`, `version_actual`, `version_nueva`, `replicas` (2 a 6), `max_surge` y `max_unavailable` (enteros), `pasos` (2 a 6 `{texto, pods}` donde `pods` lista el estado de cada Pod en ese momento: `actual`, `nueva`, `creando`, `terminando` o `falla`) y `concepto_clave` opcional.
- **Qué aparece:** el encabezado con las dos insignias `maxSurge` y `maxUnavailable` y la fila inicial con todos los Pods en la versión actual entran solos. Cada clic agrega la siguiente fila hacia abajo con sus fichas de color y su etiqueta de texto, y la frase del paso a la derecha. `falla` dibuja la ficha con borde rojo y "readiness ✗", y la fila marca "Detenido".
- **Límites:** cada fila tiene como máximo `replicas + max_surge` fichas. Toda fila tiene al menos `replicas - max_unavailable` Pods en `actual` o `nueva`, salvo la última si lleva `falla`. `falla` solo va en la última fila. En la vista estática se ven todas las filas en orden, como una línea de tiempo.

```json
{"tipo": "rollout_en_vivo", "capitulo": 5, "titular": "Una actualización gradual cambia Pods de uno en uno y se detiene si falla",
 "version_actual": "v1", "version_nueva": "v2", "replicas": 3, "max_surge": 1, "max_unavailable": 0,
 "pasos": [{"texto": "Crea un Pod v2 extra.", "pods": ["actual", "actual", "actual", "creando"]}, {"texto": "El Pod v2 queda listo y recibe tráfico.", "pods": ["actual", "actual", "actual", "nueva"]}],
 "concepto_clave": "Solo los Pods listos reciben tráfico.", "notas": "..."}
```

### `detective_sintomas`

- **Campos:** `titular`, `sintoma` (`{titulo, evidencia opcional}`), `pistas` (2 o 3 `{comando, salida, lectura}` con `salida` de 1 a 3 líneas), `causa` (una frase), `solucion` (una frase o un comando) y `concepto_clave` opcional.
- **Qué aparece:** la tarjeta del síntoma con su lupa y los huecos de pistas y veredicto entran solos. Cada clic revela una pista como tarjeta de terminal (comando y salida) con su lectura debajo. El último clic revela la causa y el arreglo en la tarjeta de veredicto.
- **Límites:** cada línea de comando y de salida admite hasta 78 caracteres a 11 pt y 86 a 10 pt, sin partirse. La lectura de cada pista va debajo de su terminal, de 1 a 2 líneas. Las lecturas, el síntoma, la causa, el arreglo en prosa y el `concepto_clave` cuentan para el límite de 65 palabras de la lámina (R4). Un texto con una opción como `--type=LoadBalancer` nunca se parte después de los guiones. Los comandos y las salidas son código literal, no se revisan como prosa. Una `solucion` que empieza por `kubectl`, `helm`, `gcloud`, `docker` o `curl` se dibuja como código. En la vista estática las pistas van apiladas en orden y el veredicto a la izquierda.

```json
{"tipo": "detective_sintomas", "capitulo": 1, "titular": "Ante un Pod que no arranca, cada comando acerca a la causa",
 "sintoma": {"titulo": "La app no responde y el Pod reinicia sin parar.", "evidencia": "STATUS: CrashLoopBackOff"},
 "pistas": [{"comando": "kubectl describe pod web-1", "salida": ["Last State: Terminated", "Reason: OOMKilled"], "lectura": "El contenedor murió por falta de memoria."}, {"comando": "kubectl logs web-1 --previous", "salida": ["Killed"], "lectura": "No hay error de código."}],
 "causa": "El límite de memoria es menor que lo que usa la app.", "solucion": "kubectl set resources deploy/web --limits=memory=512Mi", "notas": "..."}
```

### `reto_pistas`

- **Campos:** `titular`, `tarea` (1 o 2 frases), `criterio` (cómo lo comprueba el lab, una frase), `pistas` (2 o 3 frases cortas, de lo general a lo específico), `solucion` (`{lineas, explicacion}` con 1 a 8 líneas de comando o código), `minutos` opcional (insignia pequeña) y `concepto_clave` opcional.
- **Qué aparece:** como `ordena_pasos` y `quiz`, el tipo se expande en dos láminas. En la lámina del reto entran solas la tarjeta de tarea con su criterio y los huecos "Pista 1", "Pista 2" (y "Pista 3") con un candado. Cada clic da vuelta una pista. La lámina siguiente, con el botón "◂ Ver reto", muestra las líneas de la solución en una tarjeta de código y la explicación, y al final el `concepto_clave`.
- **Límites:** hasta 8 líneas de solución, de hasta 108 caracteres a 12 pt (118 a 11 pt y 130 a 10 pt), con la explicación y el `concepto_clave` en la misma lámina. Las líneas con continuación `\` son válidas. Las tarjetas de pista miden lo que pide su texto (unas 3 líneas) y el bloque de tarea y pistas va centrado en la lámina. Ninguna opción que empieza por `--` se parte después de los guiones. La solución nunca aparece en la lámina del reto, así el PDF no la revela.

```json
{"tipo": "reto_pistas", "capitulo": 4, "titular": "Reto: publica un Deployment y exponlo con un Service",
 "tarea": "Crea un Deployment llamado web con 2 réplicas y exponlo en el puerto 80.", "criterio": "El lab comprueba 2 Pods listos y un Service con puerto 80.",
 "pistas": ["Un Deployment mantiene el número de Pods que pides.", "Para exponerlo usa kubectl expose."],
 "solucion": {"lineas": ["kubectl create deployment web --image=nginx --replicas=2", "kubectl expose deployment web --port=80"], "explicacion": "El Deployment crea los Pods y el Service les da una dirección estable."},
 "minutos": 10, "concepto_clave": "Primero el Deployment, después el Service.", "notas": "..."}
```

### `laboratorio_prompt`

- **Campos:** `titular`, `prompt_entrada` (`{texto, adjuntos opcional}` con hasta 3 adjuntos), `parametros` opcional (hasta 4 `{clave, valor}`), `escenarios` (2 o 3 `{etiqueta, config, salida, efecto}` con `efecto` `preciso`, `creativo`, `bloqueado` o `estructurado`) y `regla` opcional.
- **Qué aparece:** el panel de entrada entra solo. Cada clic revela un escenario en la columna derecha con su configuración y resultado.
- **Límites:** cada parámetro y línea `config` cabe en una línea.

### `selector_modelo`

- **Campos:** `titular`, `escenario`, `modelos` (3 o 4 `{nombre, familia, contexto, fortaleza, costo, recomendado, razon, icono opcional}` con `costo` `bajo`, `medio` o `alto` y al menos uno recomendado) y `regla` opcional.
- **Qué aparece:** las tarjetas base entran solas con su ficha técnica y costo. Cada clic destapa el veredicto de un modelo y resalta el recomendado.
- **Límites:** `fortaleza` y `razon` caben dentro de su tarjeta.

### `anatomia_agente`

- **Campos:** `titular`, `piezas` (4 o 5 `{rol, componente, detalle, capa, icono opcional}` con `capa` `entrada`, `razonamiento`, `herramienta`, `gobernanza` u `operacion`; `rol` distinto de la etiqueta de capa), `capa_transversal` opcional (`{etiqueta, componentes, detalle opcional, icono opcional, color opcional}`) y `nota_agente` opcional.
- **Qué aparece:** las ranuras y línea superior de progreso entran solas. Cada clic ilumina una pieza del ciclo del agente, la flecha que la conecta y al final la capa transversal continua inferior si existe.
- **Límites:** los textos de cada pieza caben en la altura disponible.

También `concepto_visual` admite `visual.tokens` (`oracion`, `chips`, `capacidad`) y `visual.mapa_vectorial` (`cercanos`, `lejano`), y `tabla` admite una banda inferior `nota`.

### Campo `progreso` (cualquier lámina de contenido)

`"progreso": {"actual": 2, "total": 4}` dibuja en el pie la barra de bloques con el texto "Bloque 2 de 4". Los bloques hechos van en verde, el actual en el color del capítulo y los pendientes en gris. Se cumple `1 <= actual <= total <= 8`. No se dibuja en portada, agenda ni portadilla de capítulo.

### Campo `insignias` (cualquier lámina de contenido)

`"insignias": [{"texto": "Cloud Shell", "icono": "terminal", "color": "yellow"}]` pone hasta 2 insignias a la derecha de la fila de píldoras, junto a los botones. `icono` y `color` son opcionales y el color por defecto es amarillo.

### Linter y efectos

- **R13 marcadores de paso:** una flecha de `flujo_eventos` debe ser más larga que su marcador y el marcador no puede tapar más de la mitad de ella. El número va en un círculo propio, nunca dentro de la punta, y cada punta queda a 0.06 in o más de la tarjeta a la que llega.
- **R14 conexiones:** dos flechas de eventos o aristas de árbol de pasos distintos no se tocan ni se cruzan.
- **R15 etiquetas del árbol:** una etiqueta de `arbol_decision` queda a 0.08 in o más de cualquier caja.
- **R16 vista estática:** dos textos nunca se tapan cuando todas las formas se ven a la vez, como en un PDF o una impresión. Mide cada línea pintada, así una ficha junto a una línea corta de código no cuenta.
- **R17 geometría de tarjetas:** ninguna barra recta delgada puede sobresalir sobre la esquina redondeada de una tarjeta y ninguna tarjeta puede repetir etiquetas idénticas.
- **R18 texto tapado:** ninguna línea pintada de texto queda bajo una forma opaca (relleno sólido sin transparencia o imagen) dibujada después, porque un PDF o una impresión la esconde.
- **R12 pasos de aprendizaje:** el linter marca como error que dos resaltados de código se vean a la vez, que uno aparezca antes del primer clic, o que un paso de `flujo_eventos`, una arista de `arbol_decision`, un paso de `caza_error`, un comando de `terminal_paso`, un tramo de `linea_instancias`, una pista de `anatomia_pregunta`, una celda de `matriz_permisos`, un número de `ordena_pasos`, una etiqueta de `mito_realidad`, una capa de `capas_imagen`, una etapa de `pipeline_cicd`, un paso de `duelo_plataformas`, un estado de `ciclo_contenedor`, un nivel de `cascada_iam`, un paso de `divisor_trafico`, un escenario de `laboratorio_prompt`, un modelo de `selector_modelo`, una pieza de `anatomia_agente`, un evento de `bucle_reconciliacion`, un selector de `selector_etiquetas`, una fila de `rollout_en_vivo`, una pista de `detective_sintomas` o una pista de `reto_pistas` no espere su propio clic en orden.
- **`fade_out`:** efecto de salida del módulo `scripts/pptx_motion.py` que usa `codigo_paso` para retirar el resalte anterior. Se pide con `_after(deck, slide, formas, "fade_out")` en el código de los tipos.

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
