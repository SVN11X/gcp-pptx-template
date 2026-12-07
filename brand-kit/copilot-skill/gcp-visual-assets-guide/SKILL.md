---
name: gcp-visual-assets-guide
description: Guía práctica de selección visual ("Cuándo usar") para elegir el icono oficial de Google Cloud 2026 (Core y Category), el símbolo UI de Material Symbols o la fotografía adecuada de Brand Kit Images (02_Images). Incluye equivalencias 2026 para TensorFlow, Transfer Appliance, Gemini, GCP ecológico, mapas globales e IaaS/PaaS/SaaS. Úsala siempre al decidir qué icono o foto colocar en una diapositiva.
---

# Skill: Guía de Selección Visual — Cuándo Usar Iconos e Imágenes GCP

Consulta esta guía dentro de Copilot antes de insertar iconos o fotografías en una diapositiva para elegir el activo correcto sin mezclar sistemas deprecados ni decorar sin propósito.

---

## 1. Regla de decisión rápida: qué familia usar según el concepto

| Qué quieres representar | Familia correcta en Brand Kit | Regla obligatoria |
| :--- | :--- | :--- |
| **Producto oficial específico o categoría de Google Cloud** | `03_Icons_PNG/` (`core-*` o `category-*`) | Mantén proporción 1:1 y escribe debajo: **Nombre oficial** + **función cotidiana (3–5 palabras)**. Nunca pongas *"Core (4 colores)"* debajo. |
| **Actores, riesgos, métricas, mapas, energía eco, hardware físico o navegación** | `03_Icons_UI_SVG/` (`ms-*.svg` Material Symbols Outlined) | Úsalos solo para conceptos no exclusivos de un servicio GCP; nunca reemplacen un producto Google Cloud existente. |
| **Portadas, contexto humano, centros de datos reales o casos temáticos** | `02_Images/` (fotografías 16:9 y fondos) | Asegura alto contraste si pones texto encima y respeta créditos/co-branding cuando aparezca el logo Google Cloud. |
| **Iconos complementarios de comunidad e identidad histórica (`assets/icons/community/`, SVG Repo)** | `gcp-folder`, `gcp-folder-opened`, `gcp-logo-hexagonal-legacy` | Úsalos solo para carpetas de proyecto GCP en demos/laboratorios o líneas de tiempo históricas (pre-2020). Nunca sustituyen los 45 iconos oficiales 2026 ni se suben a *Logos* de Copilot. |
| **Iconos azules hexagonales de 2 tonos** | *Prohibidos en presentaciones nuevas* | Deprecados desde 2026; úsalos solo en diagramas heredados antiguos (inventario y reemplazo 2026 completo en `docs/catalogo-iconos-legacy.md`). |

---

## 2. Equivalencias 2026 para herramientas y conceptos especiales

| Herramienta / Concepto consultado | Qué icono 2026 usar (`03_Icons_PNG/`) | Qué Material Symbol complementario usar (`03_Icons_UI_SVG/`) | Qué foto usar (`02_Images/`) |
| :--- | :--- | :--- | :--- |
| **TensorFlow / Deep Learning** | `core-vertex-ai` o `category-ai-machine-learning` + etiqueta `"TensorFlow / Vertex AI"` | `ms-neurology`, `ms-developer_board`, `ms-model_training` | `wikimedia-tensor-processing-unit-3-0.jpg`, `wikimedia-tpu-v4.jpg` |
| **Gemini en GCP / IA Generativa** | `core-vertex-ai` o `category-agents` + etiqueta `"Gemini en Vertex AI"` | `ms-cognition`, `ms-auto_awesome`, `ms-smart_toy` | `unsplash-a-computer-circuit-board-with-a-brain-on-it.jpg`, `unsplash-an-abstract-image-of-a-sphere-with-dots-and-lines.jpg` |
| **Transfer Appliance / Carga física** | `category-migration` o `category-storage` + etiqueta `"Transfer Appliance"` | `ms-hard_drive`, `ms-local_shipping`, `ms-move_to_inbox` | `unsplash-server-rack-with-blinking-green-lights.jpg`, `nasa-discover-supercomputer-4.jpg` |
| **GCP Ecológico / Energía renovable** | `core-gke` / `category-operations` según arquitectura + nota sostenible | `ms-eco`, `ms-energy_savings_leaf`, `ms-solar_power`, `ms-wind_power`, `ms-water_drop` | `wikimedia-google-data-center-and-wind-turbines-in-eemshaven.jpg`, `wikimedia-windorah-solar-farm-2019.jpg`, `unsplash-wind-turbines-stand-tall-against-a-cloudy-blue-sky.jpg` |
| **Mapas globales y regiones GCP** | `category-networking` o `core-distributed-cloud` | `ms-map`, `ms-globe`, `ms-travel_explore`, `ms-pin_drop`, `ms-hub` | `unsplash-a-map-of-the-world-with-pins-on-it.jpg`, `wikimedia-nbn-co-fibre-optic-cable.jpg` |
| **Modelos IaaS / PaaS / SaaS** | `core-compute-engine` (IaaS), `core-cloud-run` (PaaS), `core-looker` (SaaS) | `ms-host` / `ms-dns` (IaaS), `ms-layers` / `ms-cloud_queue` (PaaS), `ms-apps` / `ms-web` (SaaS), `ms-stacks` | `wikimedia-cloud-service-and-deployment-models.jpg` |

---

## 3. Iconos oficiales GCP 2026 (`03_Icons_PNG/`): cuándo usar cada uno

### A. 19 Iconos Core (4 colores — productos insignia)
- `core-compute-engine`: Máquinas virtuales IaaS, cargas legacy levantadas (lift-and-shift) o VMs GPU.
- `core-gke`: Contenedores Kubernetes gestionados, microservicios núcleo y portabilidad multi-nube.
- `core-cloud-run`: APIs, microservicios y eventos sin servidor con escala a cero.
- `core-bigquery`: Bodega analítica serverless, BI a petabytes y SQL analítico.
- `core-cloud-storage`: Lagos de datos, respaldo de archivos, objetos y media estática.
- `core-cloud-sql`: Bases relacionales administradas (`PostgreSQL`, `MySQL`, `SQL Server`).
- `core-alloydb`: PostgreSQL de alto rendimiento para cargas transaccionales y analíticas críticas.
- `core-cloud-spanner`: Base relacional distribuida globalmente con consistencia fuerte y SLA 99.999 %.
- `core-hyperdisk`: Almacenamiento en bloques de alto rendimiento para VMs y bases de datos.
- `core-looker`: Inteligencia de negocio, métricas gobernadas y tableros ejecutivos.
- `core-vertex-ai`: Plataforma unificada ML, Gemini, entrenamiento y despliegue de modelos.
- `core-ai-hypercomputer`: Clústeres masivos de TPUs/GPUs para entrenamiento de IA a gran escala.
- `core-apigee`: Gestión completa de APIs, portales de desarrolladores y monetización.
- `core-anthos`: Gestión uniforme de Kubernetes híbrido y multi-nube.
- `core-distributed-cloud`: Infraestructura de Google Cloud en borde, telecomunicaciones o sitio cliente aislado.
- `core-security-command-center`: Postura de seguridad continua, riesgos y cumplimiento centralizado.
- `core-security-operations`: Detección, investigación y respuesta automatizada ante incidentes (SecOps).
- `core-threat-intelligence`: Inteligencia proactiva de amenazas globales.
- `core-mandiant`: Respuesta avanzada ante incidentes y validación de ciberdefensa.

### B. 26 Iconos de Categoría (2 colores — siempre con nombre oficial del servicio debajo)
- `category-serverless-computing`: `Cloud Run functions`, `App Engine` o flujos sin servidor por eventos.
- `category-compute`: `Batch`, contenedores simples o instancias de servidores generales.
- `category-containers`: `Artifact Registry`, registros o infraestructura base de contenedores.
- `category-databases`: `Firestore`, `Bigtable`, `Memorystore` u otras bases administradas.
- `category-data-analytics`: `Pub/Sub`, `Dataflow`, `Dataproc`, `Looker Studio` o pipelines ETL/ELT.
- `category-ai-machine-learning`: `Document AI`, `Vision AI`, `Speech-to-Text`, `TensorFlow` o APIs ML.
- `category-agents`: Agentes conversacionales, flujos agénticos Gemini y copilotos.
- `category-networking`: `VPC`, `Cloud Load Balancing`, `Cloud Armor`, `Cloud CDN`, `Cloud Interconnect`, `PSC`.
- `category-security-identity`: `Cloud IAM`, `Secret Manager`, `Cloud KMS`, `Identity-Aware Proxy`, `WIF`.
- `category-observability`: `Cloud Monitoring`, `Cloud Logging`, `Cloud Trace`, `Error Reporting`.
- `category-operations`: Gobierno operativo, SLOs y confiabilidad SRE.
- `category-devops` / `category-developer-tools`: `Cloud Build`, `Cloud Deploy`, CI/CD, IaC y SDKs.
- `category-migration`: `Storage Transfer Service`, `Transfer Appliance`, `Migrate to Virtual Machines`.
- `category-storage`: `Filestore`, `Backup and DR` o niveles de almacenamiento complementarios.
- `category-integration-services`: `Workflows`, `Eventarc`, `Application Integration`, colas y orquestación.
- `category-hybrid-multicloud`, `category-management-tools`, `category-maps-geospatial`, `category-marketplace`, `category-business-intelligence`, `category-collaboration`, `category-media-services`, `category-mixed-reality`, `category-web-mobile`, `category-web3`: usar con su nombre exacto del servicio GCP asociado.

---

## 4. Guía rápida de Material Symbols (`03_Icons_UI_SVG/`) e Imágenes (`02_Images/`)

- **Actores y negocio:** `person`, `group`, `support_agent`, `engineering`, `corporate_fare`, `handshake`, `workspace_premium`.
- **Conectividad y mapas:** `public`, `globe`, `map`, `travel_explore`, `pin_drop`, `router`, `hub`, `lan`, `cable`, `cell_tower`.
- **Hardware y migración:** `dns`, `host`, `hard_drive`, `local_shipping`, `move_to_inbox`, `drive_file_move`, `memory_alt`, `developer_board`.
- **Seguridad genérica:** `lock`, `shield`, `key`, `vpn_key`, `token`, `verified_user`, `policy`, `gavel`.
- **FinOps y métricas:** `savings`, `attach_money`, `payments`, `receipt_long`, `bar_chart`, `insights`, `speed`, `schedule`, `timeline`.
- **Sostenibilidad GCP:** `eco`, `energy_savings_leaf`, `solar_power`, `wind_power`, `recycling`, `water_drop`.
- **IA y modelos IaaS/PaaS/SaaS:** `neurology`, `cognition`, `auto_awesome`, `data_object`, `layers`, `stacks`, `cloud_queue`, `apps`, `web`.
- **Fotografías en `02_Images/`:**
  - *Portadas limpias sin logos externos:* `bg-portada-clara-arquitectura.png`, `bg-gradiente-azul-material.png`, `bg-infraestructura-cloud-limpia.png`, `bg-portada-oscura-geometrica.png`, `unsplash-white-buildings-under-white-sky.jpg`.
  - *Identidad visual GCP (respetar co-branding):* `ref-movil-logo-gcp.jpg`, `ref-logo-gcp-oscuro.jpg`, `ref-pizarra-arquitectura-gcp.jpg`.
  - *Data centers reales e historia de escala Google:* `wikimedia-google-data-center.jpg`, `wikimedia-google-data-center-the-dalles.jpg`, `wikimedia-google-data-center-council-bluffs-iowa-49062863796.jpg`.
  - *GCP ecológico:* `wikimedia-google-data-center-and-wind-turbines-in-eemshaven.jpg`, `wikimedia-windorah-solar-farm-2019.jpg`, `unsplash-wind-turbines-stand-tall-against-a-cloudy-blue-sky.jpg`.
  - *IA, TPU y TensorFlow:* `wikimedia-tensor-processing-unit-3-0.jpg`, `wikimedia-tpu-v4.jpg`, `unsplash-a-computer-circuit-board-with-a-brain-on-it.jpg`, `unsplash-an-abstract-image-of-a-sphere-with-dots-and-lines.jpg`.
  - *Hardware, racks y conectividad:* `unsplash-server-rack-with-blinking-green-lights.jpg`, `unsplash-a-close-up-of-a-network-switch-box.jpg`, `wikimedia-nbn-co-fibre-optic-cable.jpg`, `nasa-discover-supercomputer-4.jpg`.
  - *Bases en memoria y caché (Memorystore):* `medium-redis-on-gcp-memorystore.png` (diagrama Redis + Google Cloud = Cloud Memorystore; usar con ajuste `contener` y atribución a Hardik Rathod / Medium).
  - *Mapas globales, modelos cloud y equipos:* `unsplash-a-map-of-the-world-with-pins-on-it.jpg`, `wikimedia-cloud-service-and-deployment-models.jpg`, `unsplash-two-people-working-on-computer-code-at-monitors-in-a-br.jpg`.

## 5. Consistencia iconográfica y etiquetas visibles sobre iconos e imágenes

- **Una sola familia, estilo y peso por fila:** nunca mezcles en una misma fila conceptual iconos planos monocromos (`Material Symbols`) con iconos oficiales a 4 colores (`03_Icons_PNG/`) ni reutilices genéricamente nube, servidor o check en todas las láminas.
- **No disfraces conceptos genéricos con productos GCP:** usa `03_Icons_PNG/` exclusivamente cuando hables de ese producto oficial de Google Cloud (`Cloud Run`, `BigQuery`, etc.) y `Material Symbols` (`03_Icons_UI_SVG/`) para conceptos generales (usuarios, regiones, alertas, energía, dispositivos).
- **Puntuación y cifras limpias:** en cualquier pie de foto o etiqueta de icono, aplica **cero `;`, `—`, `•`, `·`, `~` y comillas simples `'`**: usa siempre comillas dobles `"`, números exactos (`"5 lecciones"` en vez de `"~5 lecciones"`) y separadores limpios (`|` o `:`).
- Prefiere fotos reales de centros de datos, hardware o escenas operativas concretas del caso antes que imágenes decorativas genéricas, y nunca inventes ubicaciones o especificaciones técnicas no verificadas en `assets/photos/manifest.json`.

## 6. Política de iconos del sistema "Google Cloud Executive" v3

- **Por defecto:** iconos 2026 (core de 4 colores y categoría de 2 colores). Catálogo oficial: `cloud.google.com/icons` (core 19, category 26, legacy 216 deprecados desde 2026 y documentados uno a uno en `docs/catalogo-iconos-legacy.md`).
- **Complementarios de comunidad (`assets/icons/community/`, SVG Repo `svgrepo.com`):** `gcp-folder` (carpeta GCP cerrada para proyectos IaC o repositorios), `gcp-folder-opened` (carpeta GCP abierta para módulos activos en clase/demo) y `gcp-logo-hexagonal-legacy` (logotipo hexagonal previo a 2020, uso estrictamente histórico por restricciones de marca).
- **Legacy solo del subconjunto semántico aprobado** (`legacy_semantic` en `assets/icons/catalog.json`: `cloud_armor`, `identity_and_access_management`, `key_management_service`, `secret_manager`, `cloud_monitoring`, `cloud_audit_logs`, `security_command_center`, `identity_aware_proxy`) y solo cuando ningún icono 2026 expresa la función (escudo de Cloud Armor, llave de Cloud KMS). Se usa en todo el grupo de tarjetas.
- **Nunca mezcles core (4 colores) con legacy (azul mono) en un mismo grupo** (regla R5 del linter).
- **Material Symbols (Apache 2.0)** (155 incluidos) se dibujan como formas vectoriales nativas (`scripts/svg_icons.py`) y se recolorean con los colores de marca, para conceptos genéricos. Los iconos de capítulo son Material Symbols genéricos recoloreados según el contexto (píldora, agenda, portadilla). Los iconos GCP de productos mantienen sus colores oficiales y nunca se recolorean. `python scripts/fetch_material_symbols.py` descarga más por nombre.
- **Fotos:** solo de `assets/photos`, sin leyenda en la lámina: autor, licencia y fuente en las notas del orador y en `CREDITS.md` (R9).
- **Arcos y degradados decorativos:** 100 % originales, generados en código (`cover_decoration`, `section_decoration`), sin copiar imágenes de decks de terceros.
