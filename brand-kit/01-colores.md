# Ámbito 1: Paleta de colores (*Colors*)

Copia estos colores en la sección **Colors** de tu **Kit de marcas de Microsoft Copilot** o en el tema XML de PowerPoint (`ppt/theme/theme1.xml`). Corresponden al sistema visual **"Google Cloud Executive"** (tokens en [`brand-tokens.json`](brand-tokens.json)).

## Copia rápida para la tarjeta **Colors** de Copilot (`Color name` + `Código HEX`)

Si ingresas la paleta manualmente en `m365.cloud.microsoft` -> **Colors**, completa los dos campos (**`Color name`** y **`Hex code`**) con los valores de la primera y cuarta columna de la tabla de abajo: `Fondo claro 1` `#FFFFFF`, `Texto oscuro 1` `#202124`, `Fondo claro 2` `#F8F9FA`, `Texto oscuro 2` `#5F6368`, `Acento 1 (Primario)` `#4285F4`, `Acento 2 (Éxito / Datos)` `#34A853`, `Acento 3 (Alerta / Foco)` `#FBBC04`, `Acento 4 (Crítico)` `#EA4335`, `Acento 5 (Neutro UI)` `#DADCE0`, `Acento 6 (Soporte)` `#8AB4F8`, `Hipervínculo` `#1A73E8` e `Hipervínculo visitado` `#5F6368`.

---

## Tabla completa de 12 espacios XML (`Color name` para Copilot y PowerPoint)

| Color name | Slot XML | Nombre de referencia | Código HEX | Uso recomendado en presentaciones GCP |
| :--- | :--- | :--- | :--- | :--- |
| **Fondo claro 1** | `lt1` | Blanco puro | `#FFFFFF` | Base principal de diapositivas y diagramas (máxima limpieza) |
| **Texto oscuro 1** | `dk1` | Carbón Google | `#202124` | Títulos principales y portadas oscuras |
| **Fondo claro 2** | `lt2` | Gris nube suave | `#F8F9FA` | Columnas, tarjetas y fondos secundarios |
| **Texto oscuro 2** | `dk2` | Gris medio | `#5F6368` | Subtítulos, etiquetas técnicas y pies de página |
| **Acento 1 (Primario)** | `accent1` | Google Cloud Blue | `#4285F4` | Color protagonista: arquitectura principal, botones y serie 1 |
| **Acento 2 (Éxito / Datos)** | `accent2` | Google Cloud Green | `#34A853` | Ahorro de costos, SLAs cumplidos, seguridad activa y serie 2 |
| **Acento 3 (Alerta / Foco)** | `accent3` | Google Cloud Yellow | `#FBBC04` | Advertencias, fases en curso y rellenos de foco (nunca como texto sobre blanco) |
| **Acento 4 (Crítico)** | `accent4` | Google Cloud Red | `#EA4335` | Riesgos, cuellos de botella, incidentes o depreciaciones |
| **Acento 5 (Neutro UI)** | `accent5` | Gris borde | `#DADCE0` | Líneas divisorias, bordes de tablas y conectores secundarios |
| **Acento 6 (Soporte)** | `accent6` | Azul claro de soporte | `#8AB4F8` | Finales de degradado azul, capas activas y series de apoyo |
| **Hipervínculo** | `hlink` | Azul enlace | `#1A73E8` | Enlaces a documentación o consola |
| **Hipervínculo visitado** | `folHlink` | Gris oscuro | `#5F6368` | Referencias secundarias |

## Tokens adicionales

| Token | HEX | Uso |
| :--- | :---: | :--- |
| Situación actual o descartado | `#F1F3F4` | Barras de "situación actual", opciones `DESCARTADO` y rellenos neutros |
| Inicio del degradado cálido | `#FF7AF5` | Primer color del degradado `grad.next.warm` |

## Degradados originales (generados en código)

| Degradado | Colores | Uso |
| :--- | :--- | :--- |
| `grad.gcp.blue` | `#4285F4` a `#8AB4F8` | Barras destacadas y capas activas |
| `grad.gcp.border` | `#34A853` a `#4285F4` | Bordes de 1.75 a 2 pt de tarjetas destacadas |
| `grad.next.warm` | `#FF7AF5` a `#FBBC04` a `#EA4335` | Arcos que sangran por el borde derecho en portada y portadillas |

Los degradados y arcos son 100 % originales, generados en `scripts/gcp_design.py` y cubiertos por la licencia MIT del repositorio.

## Regla de contraste WCAG AA para texto

`#4285F4` y `#34A853` solo se usan en **texto grande** (18 pt o más, o 14 pt en negrita). En texto pequeño usa los tonos accesibles:

| Color | Texto pequeño sobre blanco |
| :--- | :---: |
| Azul | `#1A73E8` |
| Verde | `#188038` |
| Ámbar | `#9A6700` |
| Rojo | `#C5221F` |

**Prohibido** texto `#FBBC04` sobre blanco `#FFFFFF`. Para amarillo usa un relleno `#FBBC04` con texto `#202124`.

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

## Colores de capítulo

Cada capítulo del deck tiene su color, en este orden. La clave `color` en `capitulos` puede cambiarlo.

| Capítulo | Color | HEX | Texto sobre el color |
| :---: | :--- | :---: | :--- |
| 1 | Azul | `#1A73E8` | Blanco |
| 2 | Verde | `#188038` | Blanco |
| 3 | Amarillo | `#FBBC04` | Oscuro `#202124` |
| 4 | Rojo | `#C5221F` | Blanco |

Dónde se aplica: fondo de la portadilla de capítulo, píldora de contexto de las láminas de detalle (nombre e icono del capítulo) y palabras clave `[[...]]` del titular (`{{...}}` sigue en verde). Las láminas de detalle conservan fondo blanco.
