# Ámbito 4: Estilo visual e iconografía (*Visual Styles & Icons*)

Texto listo para cargar en la sección **Visual Styles & Icons** del **Kit de marcas de Microsoft Copilot**:

---

> - **Estética general:** Limpia, luminosa y modular (inspirada en Material Design). Abundante espacio en blanco (`#FFFFFF`), bordes sutiles (`#E3E3E3`) y acentos de color usados con intención semántica, no decorativa.
> - **Sistema de iconos vigente (2025/2026):** Usa por defecto los **19 iconos Core (4 colores)** y los **26 iconos de Categoría (2 colores)** descargados de [cloud.google.com/icons](https://cloud.google.com/icons), sin deformarlos ni recolorearlos. Acompaña siempre cada icono con el nombre oficial del servicio debajo o al lado.
> - **Iconos complementarios:** Utiliza **Material Symbols** ([`google/material-design-icons`](https://github.com/google/material-design-icons)) para usuarios, dispositivos, alertas, candados y flujos genéricos.
> - **Iconos Legacy:** Los iconos azules de dos tonos anteriores están deprecados desde 2026 y quedan estrictamente opcionales para diagramas heredados.
> - **Diagramas de arquitectura:** Organiza los flujos de izquierda a derecha (origen/usuario -> ingesta/red -> cómputo/procesamiento -> datos/IA). Agrupa los recursos dentro de cajas suaves (`#F2F2F2` o tintes Material oficiales) etiquetadas por Proyecto, VPC, Región o Zona.

---

## Paquete inicial incluido en `copilot-upload/04_Iconos/`

La carpeta [`copilot-upload/04_Iconos/`](copilot-upload/04_Iconos) contiene los archivos PNG y SVG oficiales del sistema **2026** listos para subir al Kit de marcas y cubrir los 25+ servicios iniciales:

- **Core (4 colores):** `compute-engine`, `gke`, `cloud-run`, `bigquery`, `cloud-storage`, `cloud-sql`, `alloydb`, `looker`, `vertex-ai`.
- **Categoría (2 colores):** `serverless-computing` (Cloud Functions), `databases` (Firestore), `data-analytics` (Pub/Sub, Dataflow, Dataproc), `ai-machine-learning` (Document AI), `agents` (AI Agents), `networking` (VPC, Load Balancing, Cloud Armor, Cloud CDN), `security-identity` (Cloud IAM, Secret Manager, Cloud KMS), `observability` (Cloud Monitoring, Cloud Logging) y `devops` (Cloud Build, Artifact Registry).

Consulta el mapeo completo de servicios en [docs/catalogo-iconos-2026.md](../docs/catalogo-iconos-2026.md).
