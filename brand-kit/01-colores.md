# Ámbito 1: Paleta de colores (*Colors*)

Copia estos colores en la sección **Colors** de tu **Kit de marcas de Microsoft Copilot** o en el tema XML de PowerPoint (`ppt/theme/theme1.xml`).

## Copia rápida para la tarjeta **Colors** de Copilot (9 colores clave)

Si ingresas la paleta manualmente en `m365.cloud.microsoft`, carga primero estos códigos HEX:

- **Primario y bases:** `#4285F4` (Google Cloud Blue), `#1F1F1F` (Carbón títulos), `#FFFFFF` (Fondo claro), `#F2F2F2` (Tarjetas/contenedores), `#474747` (Subtítulos), `#E3E3E3` (Bordes UI)
- **Acentos semánticos:** `#34A853` (Verde éxito/ahorro FinOps), `#FBBC04` (Amarillo alerta/piloto), `#EA4335` (Rojo riesgo/crítico)

---

## Tabla completa de 12 espacios XML (PowerPoint)

| Espacio en PowerPoint / Kit | Slot XML | Nombre | Código HEX | Uso recomendado en presentaciones GCP |
| :--- | :--- | :--- | :--- | :--- |
| **Fondo claro 1** | `lt1` | Blanco puro | `#FFFFFF` | Base principal de diapositivas y diagramas (máxima limpieza) |
| **Texto oscuro 1** | `dk1` | Carbón Google | `#1F1F1F` | Títulos principales y portadas oscuras |
| **Fondo claro 2** | `lt2` | Gris nube suave | `#F2F2F2` | Contenedores de zonas VPC, tarjetas y fondos secundarios |
| **Texto oscuro 2** | `dk2` | Gris medio | `#474747` | Subtítulos, etiquetas técnicas y pies de página |
| **Acento 1 (Primario)** | `accent1` | Google Cloud Blue | `#4285F4` | Color protagonista: arquitectura principal, botones y serie 1 |
| **Acento 2 (Éxito / Datos)** | `accent2` | Google Cloud Green | `#34A853` | Ahorro de costos, SLAs cumplidos, seguridad activa y serie 2 |
| **Acento 3 (Alerta / Foco)** | `accent3` | Google Cloud Yellow | `#FBBC04` | Advertencias, fases en curso, alertas de arquitectura |
| **Acento 4 (Crítico)** | `accent4` | Google Cloud Red | `#EA4335` | Riesgos, cuellos de botella, incidentes o depreciaciones |
| **Acento 5 (Neutro UI)** | `accent5` | Gris borde | `#E3E3E3` | Líneas divisorias, bordes de tablas y conectores secundarios |
| **Acento 6 (Soporte)** | `accent6` | Gris técnico | `#757575` | Ejes de gráficos, anotaciones de diagramas y metadatos |
| **Hipervínculo** | `hlink` | Azul enlace | `#1A73E8` | Enlaces a documentación o consola |
| **Hipervínculo visitado** | `folHlink` | Gris oscuro | `#5F6368` | Referencias secundarias |

## Colores adicionales para zonas de diagramas GCP

- **Proyecto / Nube:** `#F6F6F6` (borde `#E3E3E3`)
- **Agrupación lógica:** `#E3F2FD`
- **Zona de disponibilidad:** `#FFF3E0`
- **Subred / VPC:** `#EDE7F6`
- **Clúster Kubernetes (GKE):** `#FCE4EC`
- **Pod / Instancia:** `#E8F5E9`
- **Región:** `#ECEFF1`
- **Firewall:** `#FBE9E7`
- **On-premises / Otra nube:** `#EFEBE9`
