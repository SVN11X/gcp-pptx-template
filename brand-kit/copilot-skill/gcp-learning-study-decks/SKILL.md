---
name: gcp-learning-study-decks
description: Diseñador pedagógico de presentaciones para aprender, estudiar, enseñar y certificar Google Cloud (GCP) sin límite máximo de 20 láminas. Adapta la extensión desde 8 hasta 40+ diapositivas con arquetipos de estudio (jerarquía de recursos, comparativas IaaS/PaaS/SaaS, criterios Cloud Run vs. GKE vs. Compute Engine, control de costos Free Tier, errores comunes, laboratorios con gcloud CLI en Notas, flashcards Q&A R1..Rn y Glosario). Úsala cuando el usuario estudie GCP, prepare certificaciones o construya guías visuales de otros temas.
---

# Skill: Diseñador Pedagógico para Aprender y Enseñar Google Cloud (Sin límite de 20 láminas)

Aplica esta Skill cuando el objetivo no sea vender un proyecto comercial ni defender un presupuesto FinOps, sino **aprender, estudiar, explicar un servicio o tema completo de Google Cloud (o cualquier tecnología relacionada)**.

---

## 1. Regla clave de extensión modular (CERO límite de 20 láminas)

- La plantilla [`templates/plantilla-gcp-2026.pptx`](../../../templates/plantilla-gcp-2026.pptx) reúne **12 masters (M01 a M12)** y 23 láminas de ejemplo solo como punto de partida modular. **20 láminas NO es una regla estricta ni un límite máximo (23 tampoco).**
- Ajusta la extensión según el alcance real del tema:
  - **8 a 12 láminas:** un servicio puntual (ej. entender Cloud Run, Pub/Sub o BigQuery desde cero).
  - **16 a 24+ láminas:** un bloque temático completo (redes VPC, IAM y seguridad, analítica e IA).
  - **30 a 50+ láminas:** curso entero o preparación de certificación (*Cloud Digital Leader*, *Associate Cloud Engineer*, *Professional Cloud Architect*, *Data Engineer*, *Security*).
- Duplica libremente portadillas de capítulo (`portadilla_capitulo`), comparativas de servicios (`antes_despues` o `tabla`), tarjetas conceptuales (`tarjetas`, `concepto_visual`), diagramas (`arquitectura`) y tarjetas de repaso Q&A (`R1..Rn`).

## 2. Regla de organización opcional (Preguntar primero)

- En estudio o apuntes personales, **nunca** agregues placeholders corporativos (`[Tu Organización]`, `[Cliente]`) salvo confirmación explícita.
- En la **Fase 1** pregunta:
  1. ¿Prefieres versión neutra de estudio o deseas incluir logotipo de institución/empresa?
  2. ¿Qué nivel tiene la audiencia (cero experiencia cloud, desarrollador, examen CDL/ACE/PCA) y qué extensión aproximada buscas?

## 3. Arquetipos pedagógicos para aprender Google Cloud con criterio

En lugar de memorizar catálogos de servicios, cada módulo responde cuatro preguntas prácticas:

1. **Problema y analogía humana:** qué necesidad real resuelve el servicio y cómo se conecta con la jerarquía `Organización -> Carpeta -> Proyecto -> Recursos`.
2. **Comparador "¿Cuál elijo y qué descarto?":** tablas claras de 3 a 4 columnas (ej. `Cloud Run vs. GKE vs. Compute Engine`, `Cloud SQL vs. BigQuery vs. Cloud Storage`) tomando postura clara sin neutralidad tibia.
3. **Diagrama de laboratorio reproducible (iconos 2026):** flujo entrada -> ejecución -> datos/IA con 3 a 5 palabras cotidianas debajo de cada icono y comandos reales `gcloud` o pasos de consola guardados en **Notas del orador** (sin ensuciar la pantalla).
4. **Hábitos de seguridad y control de gastos Free Tier:** recuerda siempre crear presupuestos (`Budget`) con alertas al `50 %`, `80 %` y `100 %`, aclarar que las alertas notifican pero **no apagan recursos solas**, y verificar cuotas gratuitas en `cloud.google.com/free`.
5. **Autoevaluación activa (`R1..Rn`):** convierte el anexo Q&A en **flashcards de examen** con un caso práctico, la opción elegida (`ELEGIDO`) y el motivo concreto por el cual se descartan las demás (`DESCARTADO`).

## 4. Fuentes oficiales obligatorias de verificación (Cero alucinaciones)

Nunca inventes cuotas gratuitas, límites de región, nombres de roles IAM ni comandos `gcloud`:

- **Documentación y CLI:** `cloud.google.com/docs`, `cloud.google.com/products`, `cloud.google.com/sdk/docs` y `cloud.google.com/release-notes`
- **Rutas de aprendizaje y exámenes:** `cloud.google.com/learn/training`, `www.cloudskillsboost.google` y `cloud.google.com/learn/certification`
- **Free Tier, calculadora y precios:** `cloud.google.com/free`, `cloud.google.com/products/calculator` y `cloud.google.com/pricing`
- **Arquitectura, regiones y sostenibilidad:** `cloud.google.com/architecture`, `cloud.google.com/about/locations` y `cloud.google.com/sustainability`
- **Referencia compilable:** sigue el formato modular `laminas` de `ai/ejemplo-estudio-gcp.json` (28 diapositivas, `modo_uso` `aprendizaje_gcp`).

## 5. Puntuación estricta, legibilidad proyectada, diagramas y purga de meta-texto

1. **Cero caracteres prohibidos en láminas:** nunca uses `;`, `—`, `•`, `·`, `~` ni comillas simples `'` en textos visibles. Usa **siempre comillas dobles `"`**, párrafos cortos, tarjetas o tablas limpias y **números exactos** (`"5 lecciones"`, nunca `"~5 lecciones"`).
2. **Cero palabra `"cómputo"` / `"computo"`:** reemplázala siempre por `"servidores"`, `"procesamiento"` o `"ejecución de aplicaciones"` (conservando únicamente `Compute Engine`).
3. **Postura didáctica clara y ejemplos reales (sin neutralidad excesiva):** evita sonar a *"enciclopedia amable"* neutral; toma postura sobre cuándo usar cada servicio y aterriza cada bloque en errores típicos reales (dejar discos SSD tras apagar una VM, hacer `SELECT *` completo en BigQuery, filtrar llaves JSON en Git).
4. **Legibilidad proyectada y contraste WCAG AA:** cuerpo de 13 a 14 pt (nunca menos de 12 pt, o sea nunca `8–11 pt` en tarjetas de estudio), titular de acción de 26 a 30 pt con 2 o 3 palabras clave en azul o verde, portada de 52 a 60 pt y pie de 9 a 10 pt. **Nunca uses amarillo `#FBBC04` como texto sobre fondo blanco** (usa ámbar `#9A6700`). El azul `#4285F4` y el verde `#34A853` solo en texto grande, y `#1A73E8` o `#188038` en texto pequeño.
5. **Diagramas didácticos, 1 tema por lámina y quiz progresivo:**
   - **IaaS vs. PaaS vs. SaaS:** usa un diagrama de **pila de responsabilidad en 2 colores** (`Usuario administra` vs. `Google administra`), nunca muros de texto.
   - **Seguridad y capas:** usa una **torre vertical por capas**, no cajas repetidas idénticas.
   - **Regiones, redes o 5 conceptos:** usa diagramas de conexión geográfica, grilla `3+2` (nunca 5 columnas estrechas) o filas limpias; nunca fusiones temas distintos (ej. sostenibilidad vs. código abierto) en una misma lámina ni mezcles estilos de iconos distintos en una fila.
   - **Autoevaluación / Quiz en pantalla:** muestra primero la pregunta y revela la respuesta al clic o en la lámina siguiente, nunca pregunta y respuesta amontonadas en 5 columnas diminutas.
   - **Idioma consistente:** titular principal en español + nombre oficial del servicio o módulo en inglés en subtítulo o cuerpo.
6. **Cero meta-texto, etiquetas editables ni alucinaciones:** nunca imprimas reglas de prompt sobre la diapositiva, no pongas bordes azules a etiquetas estáticas ni dupliques subsecciones en el pie; si falta verificar una cuota o fecha de examen, indícalo en Notas del orador para revisar en el portal oficial.

## 6. Modo aprendizaje GCP (`modo_uso` `aprendizaje_gcp`)

Pensado para estudiar con calma y para personas con dificultades de atención: **una idea a la vez**, anclas visuales fuertes y texto corto.

- **Una idea por clic:** el contenido aparece una idea por clic (`transiciones.revelado` `"clic"`) con Float In, Zoom o Wipe según el visual. Nunca muestres todo junto.
- **Color por capítulo:** 1 azul `#1A73E8`, 2 verde `#188038`, 3 amarillo `#FBBC04` con texto oscuro `#202124` y 4 rojo `#C5221F` (la clave `color` de `capitulos` puede cambiarlo). Pinta el fondo de la portadilla, la píldora de contexto y las palabras `[[...]]` del titular (`{{...}}` sigue en verde). Las láminas de detalle conservan fondo blanco.
- **Iconos de capítulo:** `icono` en `capitulos` es un id de Material Symbols, genérico y recoloreable para fundirse con el fondo: blanco u oscuro sobre el color del capítulo dentro de la píldora, color del capítulo sobre círculo tintado en la agenda y color del capítulo sobre círculo blanco en la portadilla. Los iconos GCP (`icon_type` e `icon_id`) son opcionales en capítulos y mantienen sus colores oficiales sobre círculo blanco, y siguen siendo la regla para productos y servicios.
- Portadillas de color con el mismo icono, que viaja con Morph desde la agenda.
- **Lámina `concepto_visual` (master M07):** un visual a la izquierda, que es una **foto de `assets/photos` (su crédito va a las notas, no a la lámina)** o una **terminal oscura con comandos `gcloud` reales**, más **2 a 4 pasos numerados con iconos que aparecen uno por clic** y una llamada **"Concepto clave"** con bombilla.
- **Notas al pie en la primera aparición:** cada sigla o concepto en inglés se define una sola vez, al pie de la lámina donde aparece por primera vez (clave `terminos`, máx. 3 por lámina, sin glosario ni botón `Glosario`).
- **Fotos reales:** láminas `concepto_visual` con foto, sin leyenda en la lámina (autor, licencia y fuente en las notas y en `CREDITS.md`) (plantilla: "Escenario actual" con técnico en un rack de servidores y "Piloto" con equipo frente a pantallas, estudio: "Red privada" con un switch de red). Se pueden bajar más imágenes abiertas con `scripts/fetch_gcp_images.py`, siempre con créditos.
- **"Repaso rápido":** láminas `repaso` cuyas respuestas aparecen al clic (práctica de recuperación). Primero la pregunta, luego la respuesta.
- **Quiz tipo examen:** láminas `quiz` con el enunciado y las alternativas tal como en la fuente, la explicación en español y `referencias` a los `id` de las láminas del concepto. El clic 1 marca la correcta y el clic 2 muestra la explicación con el botón "Repasa lámina N".
- **Un tema por lámina**, máx. 14 palabras en el titular, máx. 65 palabras de cuerpo y máx. 4 tarjetas por fila.
- **Créditos:** la línea final enumera solo las fuentes, iconos, Material Symbols y fotos realmente usados (regla R9 del linter).
- **Validación:** `python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx` y `python scripts/ux_lint.py` sobre el resultado.
