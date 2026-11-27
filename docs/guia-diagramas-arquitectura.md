# Guía de diagramas de arquitectura en Google Cloud

Basada en la referencia oficial **Google Cloud Official Icons and Solution Architectures** y en el **Cloud Architecture Center** ([docs.cloud.google.com/architecture](https://docs.cloud.google.com/architecture)).

---

## 1. Regla de oro del diseño

Organiza todo diagrama de arquitectura siguiendo un flujo lógico de **izquierda a derecha**:

`Origen / Usuario  ->  Red y Seguridad (VPC / Borde)  ->  Servidores y Apps / Integración  ->  Datos, Analítica e IA`

---

## 2. Anatomía oficial de componentes

### A. Actores y dispositivos (Material Symbols)
- Tamaño de referencia: cuadrado limpio de 48–72 px sin distorsión.
- Color neutro: gris carbón al 54% de opacidad (equivalente `#757575` sobre fondo `#FFFFFF`).
- Etiquetar siempre el rol o canal (por ejemplo: *Usuario final*, *Aplicación móvil*, *Sistema ERP*).

### B. Tarjetas de producto y servicio
- **Tarjeta de producto estándar:** Icono oficial 2026 + nombre exacto del servicio debajo o a la derecha + breve rol técnico opcional (1 línea).
- **Estilo:** Fondo blanco `#FFFFFF`, borde sutil `1 pt` en `#E3E3E3`, esquinas ligeramente redondeadas (`2 px` / radio `0.04`), **sin sombras paralelas**.
- **Regla de categoría (2026):** Cuando uses un icono de Categoría (2 colores), es obligatorio indicar el nombre exacto del servicio (ej. `Pub/Sub`, `Dataflow`, `Cloud Armor`) para evitar ambigüedad.

### C. Zonas lógicas y de red (Colores Material oficiales)

| Zona / Agrupación | Código HEX de fondo | Borde sugerido | Uso en diagramas GCP |
| :--- | :--- | :--- | :--- |
| **Proyecto / Google Cloud** | `#F6F6F6` | `#E3E3E3` | Contenedor externo principal del proyecto o entorno cloud |
| **Agrupación lógica** | `#E3F2FD` | `#BBDEFB` | Agrupación funcional (Capa API, Capa de Datos, Analítica) |
| **Zona de disponibilidad** | `#FFF3E0` | `#FFE0B2` | Alta disponibilidad multi-zona (`zone-a`, `zone-b`) |
| **Subred / VPC** | `#EDE7F6` | `#D1C4E9` | Virtual Private Cloud, subredes privadas o Shared VPC |
| **Clúster Kubernetes (GKE)** | `#FCE4EC` | `#F8BBD0` | Contenedor del plano de control y node pools de GKE |
| **Pod / Instancia / Datos** | `#E8F5E9` | `#C8E6C9` | Pods, réplicas activas o capa de persistencia/IA |
| **Región** | `#ECEFF1` | `#CFD8DC` | Contenedor regional (`us-central1`, `southamerica-east1`) |
| **Firewall / Cloud Armor** | `#FBE9E7` | `#FFCCBC` | Políticas de firewall, Cloud Armor y controles perimetrales |
| **On-premises / Otra nube** | `#EFEBE9` | `#D7CCC8` | Centro de datos local o nube externa antes de la ingesta |

### D. Conectores y líneas de flujo

| Tipo de conector | HEX | Grosor | Trazo | Significado |
| :--- | :--- | :--- | :--- | :--- |
| **Flujo principal** | `#4284F3` | `2 pt` | Sólido | Ruta principal de datos, peticiones o eventos |
| **Flujo secundario** | `#9E9E9E` | `1.5 pt` | Sólido | Dependencias de control, metadatos o administración |
| **Flujo opcional / asíncrono** | `#757575` | `1.5 pt` | Discontinuo | Reintentos, batch diferido o rutas de respaldo |
| **Tráfico aprobado / éxito** | `#34A853` | `2 pt` | Sólido | Validación exitosa o ruta saludable |
| **Tráfico bloqueado / fallo** | `#EA4335` | `2 pt` | Sólido | Ruta de error, dead-letter o tráfico bloqueado por seguridad |

---

## 3. Herramientas externas recomendadas

- **draw.io / Diagrams.net** ([app.diagrams.net](https://app.diagrams.net)): Activa `Más formas > Redes > Google Cloud Platform` para construir diagramas complejos y exportarlos en SVG o PNG de alta resolución para pegarlos en la diapositiva 3.
