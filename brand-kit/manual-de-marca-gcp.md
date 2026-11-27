# Manual de Marca: Presentaciones Técnicas y Ejecutivas sobre Google Cloud (Edición 2026)

> **Aviso de independencia y uso de marca:** Este manual define un sistema visual comunitario compatible con Microsoft PowerPoint, Microsoft Copilot, Gemini y Claude para documentar soluciones construidas sobre **Google Cloud**. No es un documento oficial ni cuenta con respaldo de Google LLC. Si la presentación pertenece a tu empresa o proyecto, **tu logotipo va primero** y Google Cloud actúa como lenguaje técnico de arquitectura.

---

## 1. Propósito y principios de diseño

- **Estética luminosa y modular:** Inspirada en Material Design. Base blanca (`#FFFFFF`), contenedores sutiles (`#F2F2F2`), bordes limpios (`#E3E3E3`) y alto porcentaje de espacio en blanco.
- **Color con intención semántica:** Azul (`#4285F4`) para arquitectura principal y datos primarios; Verde (`#34A853`) para ahorro y cumplimiento; Amarillo (`#FBBC04`) para alertas y transiciones; Rojo (`#EA4335`) para riesgos e incidentes.
- **Actualidad visual 2026:** Se adopta obligatoriamente el sistema vigente de Google Cloud (19 iconos *Core* a 4 colores y 26 iconos de *Categoría* a 2 colores). Los iconos azules legacy de consola están deprecados desde 2026 y quedan solo como respaldo opcional.

---

## 2. Paleta oficial de 12 espacios (PowerPoint / Copilot)

| Espacio PowerPoint | Nombre | HEX | Uso |
| :--- | :--- | :--- | :--- |
| Fondo claro 1 (`lt1`) | Blanco puro | `#FFFFFF` | Fondo principal de diapositivas y diagramas |
| Texto oscuro 1 (`dk1`) | Carbón Google | `#1F1F1F` | Títulos principales y portadas oscuras |
| Fondo claro 2 (`lt2`) | Gris nube suave | `#F2F2F2` | Contenedores, tarjetas y cajas de contexto |
| Texto oscuro 2 (`dk2`) | Gris medio | `#474747` | Subtítulos, cuerpos de texto y pies |
| Acento 1 (`accent1`) | Google Cloud Blue | `#4285F4` | Arquitectura principal, CTAs y serie 1 |
| Acento 2 (`accent2`) | Google Cloud Green | `#34A853` | Ahorro, SLA, seguridad activa y serie 2 |
| Acento 3 (`accent3`) | Google Cloud Yellow | `#FBBC04` | Alertas, advertencias y fases en curso |
| Acento 4 (`accent4`) | Google Cloud Red | `#EA4335` | Riesgos, cuellos de botella e incidentes |
| Acento 5 (`accent5`) | Gris borde | `#E3E3E3` | Divisores, bordes de tablas y conectores secundarios |
| Acento 6 (`accent6`) | Gris técnico | `#757575` | Ejes de gráficos, anotaciones y metadatos |
| Hipervínculo (`hlink`) | Azul enlace | `#1A73E8` | Enlaces a consola o documentación |
| Hipervínculo visitado (`folHlink`) | Gris oscuro | `#5F6368` | Enlaces secundarios ya consultados |

---

## 3. Tipografía

- **Títulos principales:** `Roboto` Bold o Medium, 28 a 36 pt.
- **Cuerpo, viñetas y tarjetas:** `Roboto` Regular o Medium, 14 a 16 pt.
- **Código, comandos `gcloud`, APIs y recursos:** `Roboto Mono` Regular, 12 a 14 pt.
- **Compatibilidad Web:** Usa `Aptos` o `Segoe UI` como respaldo en PowerPoint Web cuando no sea posible instalar fuentes `.ttf` personalizadas (`Consolas` para código).
- **Nota legal:** No distribuir ni embeber `Google Sans` en plantillas editables para terceros.

---

## 4. Logotipos y co-branding

1. Coloca **tu logotipo primero** y el de Google Cloud después, con peso visual equilibrado y sin separadores gráficos (`+` o `|`).
2. Usa la versión a todo color únicamente sobre fondo `#FFFFFF`; sobre fondo oscuro `#1F1F1F` usa exclusivamente la versión blanca invertida.
3. No deformes proporciones, no apliques sombras paralelas ni uses el símbolo de la nube (*Super Cloud*) aislado como sustituto del logotipo completo.

---

## 5. Arquitectura e iconografía 2026

- **Iconos Core (4 colores):** Productos insignia (`BigQuery`, `Cloud Run`, `Compute Engine`, `GKE`, `Cloud Storage`, `Cloud SQL`, `AlloyDB`, `Spanner`, `Looker`, `Vertex AI`, `Apigee`, `Anthos`, `Hyperdisk`, `Mandiant`, `Security Command Center`, `Google Security Operations`, `Google Threat Intelligence`, `Google Distributed Cloud`, `AI Hypercomputer`).
- **Iconos de Categoría (2 colores):** Resto de productos (por ejemplo: `Pub/Sub` -> *Data Analytics*, `Cloud Functions` -> *Serverless Computing*, `VPC` -> *Networking*, `Cloud IAM` y `Secret Manager` -> *Security & Identity*). Acompaña siempre cada icono con el nombre oficial exacto del servicio.
- **Material Symbols:** Actores y dispositivos genéricos (usuario, administrador, candado, alerta, reloj, servidor on-premises).
- **Zonas y conectores de arquitectura (flujo izquierda a derecha):**
  - Zonas: Proyecto `#F6F6F6`, Agrupación lógica `#E3F2FD`, Zona `#FFF3E0`, Subred/VPC `#EDE7F6`, GKE `#FCE4EC`, Pod `#E8F5E9`, Región `#ECEFF1`, Firewall `#FBE9E7`, On-premises `#EFEBE9`.
  - Conectores: Primario `#4284F3` (2 pt sólido), Secundario `#9E9E9E` (1.5 pt sólido), Opcional `#757575` (discontinuo), Éxito `#34A853`, Fallo `#EA4335`.

---

## 6. Voz de marca, narrativa ejecutiva y terminología

Basada en la *Google Developer Documentation Style Guide* y en principios de comunicación ejecutiva (*Assertion-Evidence* y *Making Numbers Count*):
- **Regla de los 5 segundos:** Espacio en blanco amplio; cualquier perfil debe captar el valor leyendo solo el titular y el visual principal.
- **Titulares como hallazgos:** Prohibido usar encabezados genéricos (*"Resultados"*, *"Arquitectura"*, *"Costos"*). Cada titular expresa la conclusión principal.
- **Presupuesto de cifras (máximo 1 a 3 números ancla):** Traduce números a escala humana con comparativa (*Antes vs. Después*) y veredicto (*Dato -> Significado -> Impacto*).
- **Escenario vs. Diccionario:** Todo parámetro crudo, SKU o cálculo detallado va a **Notas del orador**; añade micro-franjas discretas para siglas y *"¿Por qué elegimos esta opción?"*.
- **Voz:** Directa, voz activa, sin signos de exclamación, sin muletillas comerciales ni frases condescendientes. Conserva nombres oficiales en inglés (**Google Cloud**, **BigQuery**, **Cloud Run**, **GKE**, **Vertex AI**) y la jerarquía **Organización -> Carpeta -> Proyecto -> Región -> Zona -> VPC**.

---

## 7. Estructura base (8 láminas Copilot + módulos ampliados)

1. **Portada:** Fondo `#FFFFFF` o `#1F1F1F`, título <= 8 palabras orientado a resultado, co-branding correcto.
2. **Gancho inmediato y Tesis central:** Impacto visible antes que teoría, pregunta/tesis central destacada y máximo 3 números ancla comparados.
3. **Arquitectura de referencia:** Titular conclusión + flujo izquierda a derecha + 3 puntos + micro-justificación y glosario de siglas.
4. **Comparativa (Actual vs. GCP):** Titular conclusión + 2 columnas (4 filas) con veredicto claro.
5. **Seguridad y Gobernanza:** Titular conclusión + 4 bloques (`IAM`, `VPC`, `KMS`, `Observabilidad`), viñetas <= 12 palabras + glosario.
6. **Costos y FinOps:** Titular de ahorro/retorno + gráfico de barras o tabla (nunca pie/3D), costo `#4285F4`, ahorro `#34A853`, supuestos finos en notas.
7. **Hoja de ruta de implementación:** Titular conclusión + stepper horizontal (`Descubrimiento -> Piloto -> Migración -> Operación`).
8. **Cierre circular y Próximos pasos:** Respuesta directa a la Tesis central + 3 decisiones con responsable, fecha objetivo y créditos.
9. **Módulos ampliados en `plantilla-gcp-2026.pptx`:** Mapa mental en lenguaje humano, Honestidad estratégica (alcance + 2 objeciones anticipadas) e Índice/Tarjetas de respaldo Q&A con botón fijo *"Volver al índice"*.

---

## 8. Créditos

Iconos y guías de arquitectura: Google LLC ([cloud.google.com/icons](https://cloud.google.com/icons), [docs.cloud.google.com/architecture](https://docs.cloud.google.com/architecture)). Iconos UI: *Material Symbols* ([github.com/google/material-design-icons](https://github.com/google/material-design-icons), Apache 2.0). Fuentes: *Roboto* y *Roboto Mono* (Google Fonts). Ver detalles completos en [CREDITS.md](../CREDITS.md).
