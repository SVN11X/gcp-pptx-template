# Flujo y prompts listos para Microsoft Copilot en PowerPoint

Esta guía explica cómo combinar el **Brand Kit de Google Cloud 2026** y las **5 Skills nativas** (`07_Skills/`) dentro de **Copilot en PowerPoint** para generar, refinar y auditar presentaciones de nivel ejecutivo.

---

## Cómo activar el Brand Kit y las Skills en PowerPoint

1. Configura tu Brand Kit siguiendo la sección **Microsoft Copilot Brand Kit** del [README principal](../../README.md) usando las carpetas limpias de `brand-kit/copilot-upload/` (`01_Templates/`, `02_Images/`, `03_Icons_PNG/`, `05_Fonts/`, `07_Skills/`).
2. Haz clic en **Publish** dentro de tu Brand Kit.
3. En **PowerPoint**, abre el panel de **Copilot**:
   - Pulsa **`+` -> Select brand** y elige tu Brand Kit **GCP**.
   - Pulsa **`+` -> Choose skills** y selecciona la Skill según tu objetivo:
     - `gcp-executive-decks`: construir una presentación completa de 10 láminas + Anexo Q&A `R1..R6` y Glosario (preguntando primero si lleva organización).
     - `gcp-architecture-review`: diagramas, redes VPC, seguridad en 4 pilares y comparativas `1 vs. 1` o `1 vs. 2`.
     - `gcp-finops-business-case`: análisis de costos, TCO, ROI, CUDs y BigQuery FinOps.
     - `gcp-slide-auditor-qa`: purga de meta-texto, auditoría 5 segundos y reescritura de decks existentes.
     - `gcp-visual-assets-guide`: guía **"Cuándo usar"** para los 45 iconos 2026, 132 Material Symbols, `TensorFlow`, `Transfer Appliance`, `Gemini`, GCP ecológico, mapas e imágenes (`02_Images/`).

---

## Prompt 1: Crear presentación ejecutiva completa (Skill: `gcp-executive-decks`)

> Crea una presentación de **10 diapositivas** usando nuestro **Brand Kit de Google Cloud 2026** y la Skill **`gcp-executive-decks`** para presentar a **[Cargo de la audiencia, ej. Comité Directivo y CTO de Cliente]** una propuesta sobre **[caso de uso: ej. plataforma de analítica en tiempo real con Pub/Sub, Dataflow y BigQuery]**.
>
> Reglas obligatorias para cada diapositiva:
> 1. **Titulares Assertion-Evidence:** cada título debe expresar una conclusión concreta en voz activa (nunca títulos genéricos como "Agenda", "Arquitectura", "Costos" o "Conclusiones").
> 2. **Cierre circular:** formula una pregunta/tesis central en la lámina 3 y respóndela explícitamente con evidencia en la lámina de cierre.
> 3. **Regla de los 5 segundos:** deja abundante espacio en blanco sobre fondo `#FFFFFF` y usa máximo 3 a 5 viñetas de hasta 12 palabras por lámina.
> 4. **Presupuesto de cifras y cero alucinaciones:** muestra máximo 1 a 3 números ancla reales del cliente comparados (*Antes vs. Después* o *Actual vs. Meta*). Nunca inventes cifras, fechas, leyes ni SLAs si no aparecen en las fuentes entregadas (márcalos como pendientes). Mueve tablas extensas, SKUs y parámetros crudos únicamente a las **Notas del orador**.
> 5. **Puntuación estricta, criterio claro y marca:** en pantalla usa cero `;`, `—`, `•`, `·`, cero comillas simples `'` y **jamás uses la palabra "cómputo"** (usa "servidores", "procesamiento" o "ejecución de aplicaciones"). Emplea siempre comillas dobles `"` y párrafos/tarjetas limpias, evita el tono neutro de "enciclopedia amable", toma postura fundamentada y pide o usa casos operativos reales. Usa solo iconos 2026 (`core-*` / `category-*`) + función cotidiana debajo + nombres oficiales en inglés, reservando créditos oficiales al cierre (`cloud.google.com/icons`, `Material Symbols`, `Roboto`).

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
> 1. **Comparativa TCO Antes vs. Después:** usa gráfico de barras planas o tabla de máximo 4 filas y 4 columnas (prohibido gráficos circulares o 3D). Aplica el marco **Dato -> Significado -> Impacto** y resalta el ahorro neto en verde `#34A853`.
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

> Agrega al final de la presentación **1 diapositiva de índice Q&A ("Preguntas frecuentes para el comité")** y **2 láminas de respaldo ocultas/anexo** cubriendo las 4 objeciones principales: **1) Costos imprevistos / egress**, **2) Seguridad, residencia de datos y KMS**, **3) Dependencia de proveedor (*lock-in*)** y **4) Capacitación del equipo operativo**.
> Mantén en pantalla respuestas de 2 líneas basadas en evidencia y mueve las especificaciones detalladas a las Notas del orador.
