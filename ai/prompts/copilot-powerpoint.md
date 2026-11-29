# Flujo y prompts listos para Microsoft Copilot en PowerPoint

Esta guía explica cómo combinar el **Brand Kit de Google Cloud 2026** y las **6 Skills nativas** (`07_Skills/`) dentro de **Copilot en PowerPoint** para generar, refinar y auditar presentaciones de cualquier extensión (sin límite estricto de láminas, la plantilla base tiene 23), tanto para propuestas ejecutivas como para **aprender Google Cloud**, certificaciones o temas abiertos.

---

## Cómo activar el Brand Kit y las Skills en PowerPoint

1. Configura tu Brand Kit siguiendo la sección **Microsoft Copilot Brand Kit** del [README principal](../../README.md) usando las carpetas limpias de `brand-kit/copilot-upload/` (`01_Templates/`, `02_Images/`, `03_Icons_PNG/`, `05_Fonts/`, `07_Skills/`).
2. Haz clic en **Publish** dentro de tu Brand Kit.
3. En **PowerPoint**, abre el panel de **Copilot**:
   - Pulsa **`+` -> Select brand** y elige tu Brand Kit **GCP**.
   - Pulsa **`+` -> Choose skills** y selecciona la Skill según tu objetivo:
     - `gcp-executive-decks`: construir una presentación completa de extensión adaptable (6 a 40+ láminas, preguntando primero si lleva organización y su enfoque).
     - `gcp-learning-study-decks`: crear guías de estudio, apuntes visuales, preparación de certificaciones (*CDL/ACE/PCA*) y laboratorios GCP sin tope de láminas.
     - `gcp-architecture-review`: diagramas, redes VPC, seguridad en 4 pilares y comparativas `1 vs. 1` o `1 vs. 2`.
     - `gcp-finops-business-case`: análisis de costos, TCO, ROI, CUDs y BigQuery FinOps.
     - `gcp-slide-auditor-qa`: purga de meta-texto, auditoría 5 segundos y reescritura de decks existentes.
     - `gcp-visual-assets-guide`: guía **"Cuándo usar"** para los 45 iconos 2026, 132 Material Symbols, `TensorFlow`, `Transfer Appliance`, `Gemini`, GCP ecológico, mapas e imágenes (`02_Images/`).

---

## Los 12 masters reales de la plantilla (elige el layout por nombre)

Copilot construye las láminas con los layouts de la plantilla (Inicio -> Nueva diapositiva). Elige siempre el master que corresponde al contenido y no inventes cajas fuera de él:

| Master | Úsalo para |
|---|---|
| `M01_Cover_Dark` | Portada oscura `#202124` con título grande, subtítulo de una línea y píldora "Edición 2026" |
| `M02_Section_Break` | Portadilla de capítulo: usa el color del capítulo como fondo, con número, título, resumen e icono grande |
| `M03_Executive_KPI_Hero` | Titular bicolor, pregunta central y 3 números héroe con evidencia |
| `M04_Agenda_Pills` | Agenda con píldoras numeradas, una por capítulo |
| `M05_Architecture_Flow` | Arquitectura en 3 columnas con flechas e iconos oficiales |
| `M06_Before_After_Split` | Situación actual en gris arriba y propuesta con deltas abajo |
| `M07_Layered_Stack_Detail` | Pila de 4 capas con tarjeta de detalle, concepto visual y matriz IaaS/PaaS/SaaS |
| `M08_Financial_Chart` | Barras actual vs. propuesta, inversión inicial explícita, payback y 3 palancas FinOps |
| `M09_Phased_Pillars` | 3 columnas con insignia HOY, ESCALAMIENTO, EVOLUCIÓN o ELEGIDO, DESCARTADO, MEJORA FUTURA |
| `M10_Risk_Cards_Grid` | Tarjetas 2x2, riesgos, quiz, índice Q&A y quiz |
| `M11_Timeline_Roadmap` | Hoja de ruta con eje continuo, hitos y entregables |
| `M12_Decision_Closure` | Conclusión de 2 líneas y 3 tarjetas de decisión con responsable y semana |

Reglas comunes a todos los masters:

- **Estructura:** 4 capítulos ejecutivos (Impacto, Arquitectura y Seguridad, FinOps y Alcance, Plan y Decisiones). La agenda y las portadillas deben coincidir 1 a 1 con esos capítulos. Los riesgos van en su propia lámina (`M10_Risk_Cards_Grid`).
- **Texto:** titular de acción de máximo 14 palabras con 2 o 3 palabras clave en azul o verde, cuerpo de máximo 65 palabras (85 en respaldos), máximo 4 tarjetas por fila.
- **Navegación:** una sola píldora de contexto (Sección | Subtema) arriba a la izquierda sin botón Glosario. Atajos simétricos a respaldos ("Ver R1 ▸") y regreso con "◂ Índice Q&A" y "◂ Cierre", nunca "Volver". Siglas y conceptos en inglés en `terminos` (primer nivel), explicados una sola vez como nota al pie en su primera aparición (máximo 3 por lámina, nunca en portada ni cierre), sin lámina de glosario ni botón `Glosario`.
- **Datos:** todo payback o ROI muestra la inversión inicial en pantalla. Las columnas numéricas usan cifras o rangos reales (CUD: 0 %, 28 a 37 % a 1 año, 46 a 55 % a 3 años).
- **Iconos:** iconos 2026 por defecto, `legacy_semantic` aprobado (Cloud Armor, Cloud KMS, IAM, Secret Manager, Cloud Monitoring, Cloud Audit Logs, Security Command Center, IAP) solo si ninguno 2026 expresa la función y para el grupo completo. Nunca mezcles Core de 4 colores con legacy azul en un grupo. Para conceptos y para el `icono` de cada capítulo usa Material Symbols genéricos elegidos por su significado. Los iconos GCP se reservan para productos. La identidad del capítulo la dan `M02_Section_Break`, que usa el color del capítulo, y la píldora de contexto. Usa láminas de concepto visual con fotos reales registradas (o terminal `gcloud`) para mostrar ejemplos, también en decks ejecutivos.
- **Estudio de GCP:** una idea por clic, `M07_Layered_Stack_Detail` para conceptos visuales (foto registrada o terminal `gcloud`, 2 a 4 pasos, "Concepto clave") y láminas de "Repaso rápido" con la respuesta al clic en `M10_Risk_Cards_Grid`.
- **Contraste y tipografía:** cuerpo de 13 a 14 pt (nunca menos de 12 pt), titular de 26 a 30 pt, portada de 52 a 60 pt y pie de 9 a 10 pt. Prohibido texto amarillo `#FBBC04` sobre blanco. Texto pequeño en `#1A73E8`, `#188038`, `#9A6700` o `#C5221F`. Fuente principal Plus Jakarta Sans y respaldo Roboto.

---

## Prompt 1: Crear presentación completa adaptable (Skill: `gcp-executive-decks`)

> Crea una presentación de **[N diapositivas, ej. 12, 18, 24 o el largo necesario sin tope]** usando nuestro **Brand Kit de Google Cloud 2026** y la Skill **`gcp-executive-decks`** para presentar a **[Audiencia]** sobre **[Tema, proyecto o caso de uso]**. Pregunta primero si lleva organización o versión neutra.
>
> Reglas obligatorias para cada diapositiva:
> 1. **Titulares Assertion-Evidence:** cada título debe expresar una conclusión concreta en voz activa (nunca títulos genéricos como "Agenda", "Arquitectura", "Costos" o "Conclusiones").
> 2. **Cierre circular:** formula una pregunta/tesis central en la lámina `M03_Executive_KPI_Hero` y respóndela explícitamente con evidencia en la lámina `M12_Decision_Closure`.
> 3. **Regla de los 5 segundos:** deja abundante espacio en blanco sobre fondo `#FFFFFF` (al menos 30 % libre) y usa máximo 4 tarjetas por fila, cuerpo de máximo 65 palabras y titulares de máximo 14 palabras con 2 o 3 palabras clave en azul o verde.
> 4. **Presupuesto de cifras y cero alucinaciones:** muestra máximo 1 a 3 números ancla reales del cliente comparados (*Antes vs. Después* o *Actual vs. Meta*). Nunca inventes cifras, fechas, leyes ni SLAs si no aparecen en las fuentes entregadas (márcalos como pendientes). Mueve tablas extensas, SKUs y parámetros crudos únicamente a las **Notas del orador**.
> 5. **Puntuación estricta, cifras exactas, criterio claro y legibilidad proyectada:** en pantalla usa cero `;`, `—`, `•`, `·`, `~`, cero comillas simples `'` y **jamás uses la palabra "cómputo"** (usa "servidores", "procesamiento" o "ejecución de aplicaciones"). Usa siempre **números exactos** (`"5 lecciones"`, nunca `"~5 lecciones"`), comillas dobles `"` y párrafos/tarjetas limpias, cuerpo de 13 a 14 pt (nunca menos de 12 pt), cero amarillo `#FBBC04` sobre blanco, una sola píldora de contexto y sin pestañas duplicadas, título en español con nombre oficial en inglés en subtítulo, evita el tono neutro de "enciclopedia amable", toma postura fundamentada y pide o usa casos operativos reales. Usa iconos 2026 (`core-*` / `category-*`) + función cotidiana debajo + nombres oficiales en inglés (legacy solo del subconjunto aprobado y para grupos completos), reservando créditos oficiales al cierre (`cloud.google.com/icons`, `Material Symbols`, tipografías y fotos realmente usadas).

---

## Prompt 2: Diseñar láminas de arquitectura GCP y zonas oficiales (Skill: `gcp-architecture-review`)

> Agrega **2 diapositivas técnicas** aplicando la Skill **`gcp-architecture-review`**:
> - **Diapositiva A (Flujo de arquitectura):** organiza los componentes estrictamente de izquierda a derecha (`Usuarios / Origen -> Borde y Red VPC -> Ejecución Serverless/GKE -> Datos e IA -> Observabilidad`) usando contenedores suaves según zonas oficiales (Red `#F3E8FD`, Servidores y Apps `#E8F0FE`, Datos `#E6F4EA`, Seguridad `#FCE8E6`), máximo 8 nodos y nombres oficiales exactos en inglés debajo de cada icono 2026.
> - **Diapositiva B (Trade-offs y Seguridad en 4 pilares):** incluye los 4 pilares (`Identidad/IAM`, `Perímetro/VPC`, `Cifrado KMS/Secret Manager` y `Observabilidad`) y una tabla breve comparando la arquitectura elegida frente a la alternativa descartada.
>
> Envía CIDR de subredes, regiones específicas, RPO/RTO y comandos `gcloud` únicamente a las **Notas del orador**.

---

## Prompt 3: Construir Business Case FinOps y TCO (Skill: `gcp-finops-business-case`)

> Genera **2 diapositivas de impacto financiero FinOps** aplicando la Skill **`gcp-finops-business-case`** para comparar nuestro escenario actual (**USD [monto actual]/mes** en **[infraestructura actual]**) frente a Google Cloud optimizado para **[horizonte: ej. 36 meses]**:
> 1. **Comparativa TCO Antes vs. Después** (`M08_Financial_Chart`): usa gráfico de barras planas o tabla de máximo 4 filas y 4 columnas (prohibido gráficos circulares o 3D). Muestra la **inversión inicial** en pantalla y calcula el payback como inversión inicial / ahorro mensual. Aplica el marco **Dato -> Significado -> Impacto** y resalta el ahorro neto en verde `#34A853`.
> 2. **Palancas de optimización y Payback:** explica cómo **CUDs (1/3 años)**, **Cloud Run scale-to-zero**, **BigQuery Editions/particionamiento** y **Cloud Storage Autoclass** reducen el gasto, mostrando un máximo de **3 números ancla** en pantalla (`% ahorro`, `ahorro neto mensual`, `meses de payback`).
>
> Mueve los SKUs del *Google Cloud Pricing Calculator*, supuestos de consumo y análisis de sensibilidad exclusivamente a las **Notas del orador**.

---

## Prompt 4: Auditar y mejorar una presentación existente (Skill: `gcp-slide-auditor-qa`)

> Audita todas las diapositivas de esta presentación usando la Skill **`gcp-slide-auditor-qa`** y entrégame primero el diagnóstico antes de modificar el archivo:
> 1. Evalúa si leer **únicamente los titulares en orden** explica el argumento completo y reescribe en formato *Assertion-Evidence* todos los títulos genéricos detectados.
> 2. Señala qué diapositivas violan la regla de los 5 segundos (> 5 viñetas, viñetas > 12 palabras o paredes de texto), superan 3 números ancla o usan gráficos circulares/3D.
> 3. Indica qué texto técnico, tablas de SKUs o fórmulas deberían moverse del escenario a las **Notas del orador**.
> 4. Detecta iconos legacy antiguos o siglas sin aclarar y propón el plan exacto de reescritura lámina por lámina.

---

## Prompt 5: Transformar una lámina densa en resumen ejecutivo limpio

> Reescribe únicamente la diapositiva actual manteniendo su información verificada, pero reduciendo su carga visual para cumplir la **regla de los 5 segundos**:
> - Convierte el título en una afirmación medible de una sola línea.
> - Resume el cuerpo en máximo 3 tarjetas o 4 viñetas de hasta 10 palabras en voz activa.
> - Conserva solo los 2 o 3 datos numéricos más importantes con su comparativa (*Antes vs. Después*).
> - Traslada todo el texto restante, definiciones extensas y detalles de implementación a las **Notas del orador** de esta misma lámina, organizados como guion de 30 segundos y respaldo para preguntas.

---

## Prompt 6: Anexo interactivo Q&A y manejo de objeciones técnicas

> Agrega al final de la presentación **1 diapositiva de índice Q&A ("Preguntas frecuentes para el comité", cuadrícula simétrica 2x3 en `M10_Risk_Cards_Grid`)** y **2 láminas de respaldo ocultas/anexo** con los enlaces "◂ Índice Q&A" y "◂ Cierre" (nunca "Volver") cubriendo las 4 objeciones principales: **1) Costos imprevistos / egress**, **2) Seguridad, residencia de datos y KMS**, **3) Dependencia de proveedor (*lock-in*)** y **4) Capacitación del equipo operativo**.
> Mantén en pantalla respuestas de 2 líneas basadas en evidencia y mueve las especificaciones detalladas a las Notas del orador.

---

## Prompt 7: Guía de aprendizaje o certificación GCP sin límite de láminas (Skill: `gcp-learning-study-decks`)

> Diseña una guía visual de estudio de **[N diapositivas, ej. 24, 30 o las que necesite el temario]** aplicando la Skill **`gcp-learning-study-decks`** junto al **Brand Kit GCP 2026** sobre **[tema: ej. Fundamentos de GCP y preparación Associate Cloud Engineer]**, en versión neutra sin organización salvo confirmación previa.
>
> Modo aprendizaje: una idea por clic, íconos de capítulo junto a los títulos, conceptos con `M07_Layered_Stack_Detail` (foto de `02_Images/` con su autor y licencia, o terminal oscura con `gcloud`), siglas definidas al pie y láminas "Repaso rápido" cuya respuesta aparece al clic.
>
> Incluye en el recorrido:
> 1. **Jerarquía y modelos cloud:** `Organización -> Carpeta -> Proyecto`, `IaaS vs. PaaS vs. SaaS` y regiones/zonas con energía renovable.
> 2. **Comparadores de decisión (sin tono tibio):** tablas limpias comparando `Cloud Run vs. GKE vs. Compute Engine` y `Cloud Storage vs. Cloud SQL vs. BigQuery`.
> 3. **Diagrama de laboratorio con iconos 2026** y comandos `gcloud CLI` verificados únicamente en **Notas del orador** (nunca en pantalla).
> 4. **Seguridad y control de gastos Free Tier:** alertas al `50 % / 80 % / 100 %`, aclarar que las alertas no apagan servidores automáticamente, y fuentes oficiales (`cloud.google.com/free`, `cloud.google.com/docs`, `cloudskillsboost.google`, `cloud.google.com/learn/certification`).
> 5. **Anexo de autoevaluación (`R1..Rn`) y notas al pie:** flashcards tipo examen con opción `ELEGIDO` y descartes fundamentados, con cada sigla explicada una sola vez como nota al pie (sin lámina de glosario), cumpliendo cero `;`, `—`, `•`, `·`, `~` (números exactos como `"5 lecciones"`, nunca `"~5 lecciones"`), cero `'` (solo `"`) y prohibiendo la palabra `"cómputo"`.
