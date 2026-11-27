---
name: gcp-architecture-review
description: Diseña y revisa diapositivas de arquitectura técnica de Google Cloud (GCP) siguiendo el Google Cloud Architecture Center 2026: zonas con códigos HEX oficiales, flujos de izquierda a derecha, iconos Core vs. Category vigentes y 4 pilares de seguridad y trade-offs. Úsala para diagramas, topologías de red, migraciones o revisiones técnicas de arquitectura GCP.
---

# Skill: Revisor y Arquitecto de Diagramas Google Cloud (Estándar 2026)

Aplica esta guía siempre que crees o audites diapositivas con topologías, flujos de datos, seguridad perimetral o decisiones técnicas en Google Cloud.

## 1. Colores oficiales de zonas (Architecture Center)

Agrupa los componentes dentro de contenedores rectos o suavemente redondeados usando únicamente esta paleta de zonas sobre fondo `#FFFFFF`:

| Zona / Agrupación lógica | Color de fondo HEX | Uso recomendado |
| :--- | :--- | :--- |
| **Organización / Proyecto / On-Premises** | `#F6F6F6` | Contenedor externo neutral, centros de datos locales o límites administrativos. |
| **Región / Zona de disponibilidad GCP** | `#F3F6FA` | Agrupación de una región (`us-central1`, `southamerica-east1`) o múltiples zonas. |
| **Cómputo y Contenedores** | `#E8F0FE` | `GKE`, `Cloud Run`, `Compute Engine`, `Batch`. |
| **Datos, Analítica e IA** | `#E6F4EA` | `BigQuery`, `Cloud Storage`, `AlloyDB`, `Cloud SQL`, `Vertex AI`. |
| **Mensajería, Eventos y Orquestación** | `#FEF7E0` | `Pub/Sub`, `Dataflow`, `Workflows`, `Eventarc`. |
| **Seguridad, Identidad y Cumplimiento** | `#FCE8E6` | `Cloud IAM`, `Secret Manager`, `Cloud KMS`, `Cloud Armor`, `VPC Service Controls`. |
| **Redes y Conectividad** | `#F3E8FD` | `VPC`, subredes privadas, `Cloud Load Balancing`, `Cloud Interconnect`, `Cloud VPN`. |
| **Sistemas externos o SaaS de terceros** | `#EFEBE9` | Clientes legacy, ERPs, nubes externas o socios B2B. |

## 2. Reglas de flujo y diagramación (Regla de los 5 segundos)

1. **Dirección única de lectura:** Organiza el diagrama estrictamente de **izquierda a derecha** en 4 etapas claras:
   `1. Usuarios / Origen -> 2. Borde y Red -> 3. Cómputo / Procesamiento -> 4. Datos / IA y Observabilidad`.
2. **Densidad máxima por lámina:** Máximo **6 a 9 nodos** principales por diagrama. Si la topología supera 10 componentes, divide en vista **Lógica (escenario)** y detalle de **Subredes / Políticas (Anexo Q&A o Notas)**.
3. **Conectores limpios:** Líneas ortogonales o rectas en `#5F6368` (flujo principal en `#4285F4`, ruta de alerta/failover en `#FBBC04`). Etiqueta el protocolo solo cuando agregue decisión (`HTTPS`, `gRPC`, `Private Service Connect`).
4. **Titular *Assertion-Evidence*:** Nunca titules *"Arquitectura de referencia"*; afirma qué logra el diseño (ej. *"Arquitectura serverless desacopla picos de tráfico sin exponer bases de datos a Internet"*).

## 3. Selección de iconos oficiales 2026 (Regla estricta)

- **Iconos Core (19 a 4 colores):** Úsalos sin alteración ni sombra cuando representes productos insignia como `Compute Engine`, `GKE`, `Cloud Run`, `BigQuery`, `Cloud Storage`, `Cloud SQL`, `AlloyDB`, `Looker`, `Vertex AI`, `Apigee`, `Spanner` o `Cloud Armor` (según catálogo Core 2026).
- **Iconos de Categoría (26 a 2 colores):** Úsalos para servicios agrupados (`Pub/Sub`, `Dataflow`, `Cloud Functions`, `Firestore`, `VPC`, `Cloud IAM`, `Secret Manager`, `Cloud KMS`, `Cloud Monitoring`, `Cloud Build`) y **escribe siempre el nombre oficial exacto del servicio en inglés debajo del icono**.
- **Material Symbols UI:** Úsalos únicamente para conceptos no exclusivos de GCP (usuario, laptop, candado, firewall, reloj, alerta).
- **Prohibición absoluta:** Nunca insertes iconos azules hexagonales/legacy de 2 tonos en arquitecturas nuevas.

## 4. Bloques obligatorios para Seguridad y Gobernanza

Cuando resumas la postura de seguridad de la arquitectura, organiza exactamente **4 bloques equilibrados**:
1. **Identidad y Acceso (`Cloud IAM` / `Workload Identity`):** mínimo privilegio sin llaves estáticas.
2. **Perímetro y Red (`VPC` / `Cloud Armor` / `VPC Service Controls`):** tráfico privado sin IPs públicas en cargas críticas.
3. **Datos y Cifrado (`Cloud KMS` / `Secret Manager`):** cifrado en tránsito y reposo con llaves administradas por el cliente (CMEK) cuando aplique.
4. **Observabilidad y Auditoría (`Cloud Logging` / `Cloud Monitoring`):** trazabilidad inmutable y alertas por SLO.

## 5. Tarjetas de Trade-offs Técnicos y Notas del orador

- **En pantalla:** Muestra en máximo 2 líneas por qué se eligió cada servicio clave (*micro-justificación*), p. ej. *"Cloud Run sobre GKE: menor sobrecarga operativa para microservicios sin estado"*.
- **En Notas del orador (*Diccionario*):** Registra CIDR de subredes, regiones concretas, límites de cuota, políticas de failover (RPO/RTO) y alternativas descartadas con su justificación técnica.
