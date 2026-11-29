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
- Color neutro: gris carbón al 54% de opacidad (equivalente `#5F6368` sobre fondo `#FFFFFF`).
- Etiquetar siempre el rol o canal (por ejemplo: *Usuario final*, *Aplicación móvil*, *Sistema ERP*).

### B. Tarjetas de producto y servicio
- **Tarjeta de producto estándar:** Icono oficial 2026 + nombre exacto del servicio debajo o a la derecha + breve rol técnico opcional (1 línea).
- **Estilo:** Fondo blanco `#FFFFFF`, borde sutil `1 pt` en `#DADCE0`, esquinas ligeramente redondeadas (`2 px` / radio `0.04`), **sin sombras paralelas**.
- **Regla de categoría (2026):** Cuando uses un icono de Categoría (2 colores), es obligatorio indicar el nombre exacto del servicio (ej. `Pub/Sub`, `Dataflow`, `Cloud Armor`) para evitar ambigüedad.
- **Política de iconos:** sistema 2026 por defecto. Un icono legacy solo si está en `legacy_semantic` de `assets/icons/catalog.json` y ningún icono 2026 expresa la función, aplicado a todo el grupo de tarjetas. **Nunca mezcles core (4 colores) con legacy (azul mono) en un mismo grupo** (R5). Los conceptos genéricos usan Material Symbols dibujados como vectores nativos.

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

---

## 4. Cómo se aplican estas reglas en los masters

- **`M05_Architecture_Flow`:** 3 columnas `#F8F9FA` (por ejemplo Entrada, Ejecución, Datos e IA) con flechas, iconos oficiales con su función cotidiana de 3 a 5 palabras debajo y un resumen de una línea. Enlace `Ver R4–R6 ▸` a los respaldos de ejecución de apps.
- **`M07_Layered_Stack_Detail`:** pila de 4 capas al 38 % (torre de seguridad o matriz IaaS/PaaS/SaaS) y tarjeta de detalle al 62 %. Enlace `Ver R1 ▸` desde Seguridad.
- **`M06_Before_After_Split`:** situación actual en gris `#F1F3F4` sobre una línea punteada `#DADCE0` y la propuesta debajo con deltas numéricos.
- **`M08_Financial_Chart`:** barras redondeadas (actual en gris, propuesta con `grad.gcp.blue`), inversión inicial explícita y payback = inversión inicial / ahorro mensual (USD 36,000 / USD 4,350 = 8.3 meses). Una columna numérica siempre lleva cifras. Enlace `Ver R2 ▸`.
- **`M11_Timeline_Roadmap` y `M12_Decision_Closure`:** hoja de ruta con entregables alternados (`Ver R3 ▸`) y cierre con 3 decisiones. No hay lámina de glosario: cada sigla se explica una vez en una nota al pie de la lámina donde aparece por primera vez (máx. 3 por lámina), y una tarjeta con el servicio y su función cuenta como explicación en el lugar. Los enlaces de regreso son `◂ Índice Q&A` y `◂ Cierre`.
- **Densidad y contraste:** máx. 4 tarjetas por fila, 1 tema por lámina, texto pequeño en `#1A73E8`, `#188038`, `#9A6700` o `#C5221F` y nunca `#FBBC04` sobre blanco. Valida con `python scripts/ux_lint.py`.
- **Portadillas y píldora:** `M02_Section_Break` usa el color del capítulo (azul, verde, amarillo o rojo), el número, el título, el resumen y el icono grande, que viaja con Morph desde la agenda hasta la píldora de contexto. Los iconos de capítulo son Material Symbols recoloreados. Los iconos GCP de productos mantienen sus colores oficiales.
