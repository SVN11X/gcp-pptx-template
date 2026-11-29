---
name: gcp-architecture-review
description: Diseña y revisa diapositivas de arquitectura técnica de Google Cloud (GCP) siguiendo el Cloud Architecture Center 2026, zonas HEX oficiales, funciones cotidianas bajo cada icono (sin etiquetas de catálogo ni meta-texto), seguridad en 4 pilares ejecutivos y comparativas enfocadas 1 vs. 1 o 1 vs. 2 en respaldos. Úsala para diagramas, redes, migraciones o revisiones técnicas GCP.
---

# Skill: Arquitecto y Revisor de Diagramas Google Cloud (Estándar 2026)

Aplica esta guía siempre que diseñes o audites diagramas técnicos, capas de seguridad, conectividad híbrida o decisiones de servicios en Google Cloud.

## 1. Purga obligatoria en diagramas (CERO etiquetas de librería)

- **Titular de negocio/ingeniería:** redacta el beneficio o resultado medible (*"Una plataforma gestionada reduce 70 % la carga operativa"*). **Prohibido** escribir *"izquierda a derecha"* dentro del titular o subtítulo visible.
- **Debajo de cada icono 2026:** escribe el **nombre oficial del servicio** y, en una segunda línea corta de **3 a 5 palabras comprensibles para no técnicos**, qué hace realmente:
  - Ejemplo correcto: `Cloud Run` -> `APIs sin servidor` | `BigQuery` -> `Bodega analítica` | `Cloud Armor` -> `Escudo web y balanceo`.
  - **Prohibido:** `"Core (4 colores)"`, `"Categoría: Networking"`, `"Iconografía GCP 2026"` o `"viven en Notas"`.

## 2. Colores oficiales de zonas (`Architecture Center`)

Organiza el flujo visual de entrada -> ejecución -> datos e IA usando contenedores suaves sobre fondo `#FFFFFF`:

| Zona / Agrupación lógica | Color HEX | Uso recomendado |
| :--- | :---: | :--- |
| **Organización / Proyecto / On-Premises** | `#F6F6F6` | Contenedor base de proyecto o infraestructura origen. |
| **Región o Zona de disponibilidad GCP** | `#F3F6FA` | Límite regional o multi-zona. |
| **Servidores y Contenedores** | `#E8F0FE` | `Cloud Run`, `GKE`, `Compute Engine`. |
| **Datos, Analítica e IA** | `#E6F4EA` | `BigQuery`, `Cloud Storage`, `Cloud SQL`, `AlloyDB`, `Vertex AI`. |
| **Mensajería y Eventos** | `#FEF7E0` | `Pub/Sub`, `Dataflow`, `Workflows`. |
| **Seguridad e Identidad** | `#FCE8E6` | `Cloud IAM`, `Secret Manager`, `Cloud KMS`, `Cloud Armor`, `SCC`. |
| **Redes y Borde** | `#F3E8FD` | `VPC`, `Cloud Load Balancing`, `Cloud Interconnect`, `Cloud VPN`. |
| **Sistemas externos o legado** | `#EFEBE9` | ERPs antiguos, centros de datos propios o terceros. |

## 3. Reglas de densidad, 4 pilares de seguridad y respaldos

- **Diagrama principal y selección visual:** máximo 6 a 8 nodos para pasar la regla de los 5 segundos; subredes CIDR, puertos y comandos `gcloud` van en Notas del orador y al Anexo Q&A. Incluye botón discreto **`Glosario`**, subrayado deslizante de subsecciones (`!!Sub active`) y revelación progresiva sobria (`Fade` por zona + `wipe_right` en flechas conectoras).
- **Prioriza diagramas reales sobre cajas repetidas:** usa **pila de responsabilidad en 2 colores** para IaaS/PaaS/SaaS (`Usuario administra` vs. `Google administra`), **torre vertical por capas** para seguridad (`1. Identidad`, `2. Red`, `3. Cifrado`, `4. Auditoría`), y **flujos geográficos** para regiones y acceso remoto en lugar de repetir tarjetas idénticas.
- **Legibilidad proyectada e idioma:** cuerpo de 13 a 14 pt (nunca menos de 12 pt, etiquetas bajo icono de 10 a 11 pt), **título en español + nombre oficial en inglés en subtítulo o cuerpo**, y cero amarillo `#FBBC04` como texto sobre blanco `#FFFFFF` (contraste WCAG AA, usa `#1A73E8`, `#188038`, `#9A6700` o `#C5221F` en texto pequeño).
- **Muros de siglas fuera de la lámina principal:** traslada los nombres técnicos avanzados (`WIF`, `IAP`, `Private Service Connect`, `VPC Service Controls`, `CMEK`, `Security Command Center`) al respaldo **R1** y a Notas del orador.
- **Comparativas de alternativas (`R4..R6`):** nunca amontones 4 tecnologías en una sola lámina; usa comparaciones enfocadas **`1 vs. 1`** o **`1 vs. 2`** con badges **`ELEGIDO` / `DESCARTADO` / `MEJORA FUTURA`** y 1 criterio decisivo claro.

## 4. Selección de iconos 2026 y equivalencias (`TensorFlow`, `Transfer Appliance`, `Gemini`)

- Usa los **19 iconos Core** (4 colores) y **26 iconos de Categoría** (2 colores) como sistema por defecto, y Material Symbols dibujados como vectores nativos para conceptos. Los iconos legacy solo salen de `legacy_semantic` (`cloud_armor`, `key_management_service`, etc.) cuando ningún icono 2026 expresa la función, y siempre para todo el grupo de tarjetas: **nunca mezcles core con legacy en un mismo grupo**.
- **Equivalencias rápidas 2026** (consulta la tabla completa en la Skill `gcp-visual-assets-guide`):
  - **TensorFlow:** `core/vertex-ai` o `category/ai-machine-learning` + símbolo UI `neurology` / `developer_board`, con etiqueta `"TensorFlow / Vertex AI"`.
  - **Transfer Appliance:** `category/migration` o `category/storage` + símbolos UI `hard_drive` / `local_shipping`, con etiqueta `"Transfer Appliance"`.
  - **Gemini en GCP:** `core/vertex-ai` o `category/agents` + símbolos UI `cognition` / `auto_awesome`, con etiqueta `"Gemini en Vertex AI"`.
  - **IaaS / PaaS / SaaS:** símbolos UI `dns` / `host` (IaaS), `layers` / `cloud_queue` (PaaS), `apps` / `web` (SaaS) o `stacks`.
  - **GCP ecológico:** símbolos `eco`, `energy_savings_leaf`, `solar_power`, `wind_power`.

## 5. Puntuación limpia y postura técnica (Anti-texto genérico de IA)

- **Cero caracteres prohibidos en láminas:** nunca uses `;`, `—`, `•`, `·`, `~` ni comillas simples `'` en textos visibles (usa siempre comillas dobles `"`, párrafos o tarjetas limpias y números exactos como `"5 lecciones"` en vez de `"~5 lecciones"`).
- **Postura clara y casos reales:** justifica abiertamente qué arquitectura se elige y qué se descarta frente a fallos reales (ej. picos de cierre de mes o convivencia con ERP legado), evitando la neutralidad tibia de "enciclopedia amable".
- **Cero datos inventados:** nunca inventes latencias, SLAs ni normas de cumplimiento; valida arquitectura, ubicaciones, sostenibilidad, cumplimiento y SLAs en fuentes oficiales (`cloud.google.com/architecture`, `cloud.google.com/docs`, `cloud.google.com/about/locations`, `cloud.google.com/sustainability`, `cloud.google.com/security/compliance`, `cloud.google.com/terms/sla`) y marca en Notas del orador cualquier supuesto pendiente de medir.

## 6. Diagramas en masters M05 y M07

- **M05_Architecture_Flow:** 3 columnas `#F8F9FA` con flechas, iconos oficiales y un resumen de una línea. Cada riesgo de ejecución de apps (R4: *"Ejecución de apps (Cloud Run/GKE vs. VMs)"*) se enlaza con `Ver R4–R6 ▸`.
- **M07_Layered_Stack_Detail:** pila de 4 capas al 38 % y tarjeta de detalle al 62 % para seguridad en capas o la matriz IaaS/PaaS/SaaS.
- Máx. 4 tarjetas por fila, 1 tema por lámina y enlaces simétricos `Ver R1 ▸` (Seguridad) con retorno explícito `◂ Índice Q&A`.
