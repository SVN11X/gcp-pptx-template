# Manual de Marca: Presentaciones Técnicas y Ejecutivas sobre Google Cloud (Edición 2026)

> **Aviso de independencia y uso de marca:** Este manual define un sistema visual comunitario compatible con Microsoft PowerPoint, Microsoft Copilot, Gemini y Claude para documentar soluciones construidas sobre **Google Cloud**. No es un documento oficial ni cuenta con respaldo de Google LLC. Si la presentación pertenece a tu empresa o proyecto, **tu logotipo va primero** y Google Cloud actúa como lenguaje técnico de arquitectura.

---

## 1. Propósito y principios de diseño

- **Estética luminosa y modular:** Inspirada en Material Design. Base blanca (`#FFFFFF`), zonas de arquitectura (`#F8F9FA`), bordes finos de 1 pt (`#DADCE0`) y al menos 30 % de espacio en blanco (50 % en portada y separadores).
- **Color con intención semántica:** Azul (`#4285F4`) para arquitectura principal y datos primarios; Verde (`#34A853`) para ahorro y cumplimiento; Amarillo (`#FBBC04`) para alertas y transiciones; Rojo (`#EA4335`) para riesgos e incidentes.
- **Actualidad visual 2026:** Se adopta obligatoriamente el sistema vigente de Google Cloud (19 iconos *Core* a 4 colores y 26 iconos de *Categoría* a 2 colores). Los iconos azules legacy de consola están deprecados desde 2026 y quedan solo como respaldo opcional.

---

## 2. Paleta oficial de 12 espacios (PowerPoint / Copilot)

| Espacio PowerPoint | Nombre | HEX | Uso |
| :--- | :--- | :--- | :--- |
| Fondo claro 1 (`lt1`) | Blanco puro | `#FFFFFF` | Fondo principal de diapositivas y diagramas |
| Texto oscuro 1 (`dk1`) | Carbón Google | `#202124` | Texto principal y portada oscura |
| Fondo claro 2 (`lt2`) | Gris arquitectura | `#F8F9FA` | Zonas de arquitectura y paneles suaves |
| Texto oscuro 2 (`dk2`) | Gris secundario | `#5F6368` | Texto secundario, evidencia y pie |
| Acento 1 (`accent1`) | Google Cloud Blue | `#4285F4` | Arquitectura principal, CTAs y serie 1 |
| Acento 2 (`accent2`) | Google Cloud Green | `#34A853` | Ahorro, SLA, seguridad activa y serie 2 |
| Acento 3 (`accent3`) | Google Cloud Yellow | `#FBBC04` | Alertas, advertencias y fases en curso |
| Acento 4 (`accent4`) | Google Cloud Red | `#EA4335` | Riesgos, cuellos de botella e incidentes |
| Acento 5 (`accent5`) | Gris borde | `#DADCE0` | Bordes finos de 1 pt y líneas punteadas |
| Acento 6 (`accent6`) | Azul claro degradado | `#8AB4F8` | Final del degradado azul y énfasis sobre fondo oscuro |
| Hipervínculo (`hlink`) | Azul enlace | `#1A73E8` | Enlaces a consola o documentación |
| Hipervínculo visitado (`folHlink`) | Gris oscuro | `#5F6368` | Enlaces secundarios ya consultados |

---

## 3. Tipografía

- **Familia principal:** `Plus Jakarta Sans` (SIL OFL 1.1). Respaldo: `Roboto`.
- **Portada:** 52 a 60 pt Medium (máximo 2 líneas). **Separador:** 48 a 56 pt. **Titular de acción:** 26 a 30 pt Medium, máximo 14 palabras, con 2 o 3 palabras clave en azul o verde.
- **Cifra héroe:** 64 a 84 pt. **Cuerpo:** 13 a 14 pt (nunca menos de 12 pt). **Píldoras:** 10 a 11 pt. **Pie:** 9 a 10 pt en `#5F6368`.
- **Cifras tabulares y comandos `gcloud`:** `Roboto Mono`.
- **Compatibilidad Web:** Usa `Aptos` o `Segoe UI` como respaldo en PowerPoint Web cuando no sea posible instalar fuentes `.ttf` personalizadas (`Consolas` para código).
- **Nota legal:** No distribuir ni embeber `Google Sans` en plantillas editables para terceros.

---

## 4. Logotipos y co-branding

1. Coloca **tu logotipo primero** y el de Google Cloud después, con peso visual equilibrado y sin separadores gráficos (`+` o `|`).
2. Usa la versión a todo color únicamente sobre fondo `#FFFFFF`; sobre fondo oscuro `#202124` usa exclusivamente la versión blanca invertida.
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

1. **Portada:** `M01_Cover_Dark` sobre `#202124`, título de 2 líneas como máximo, subtítulo de 1 línea y arcos originales con degradado.

> **Masters disponibles:** M01_Cover_Dark, M02_Section_Break, M03_Executive_KPI_Hero, M04_Agenda_Pills, M05_Architecture_Flow, M06_Before_After_Split, M07_Layered_Stack_Detail, M08_Financial_Chart, M09_Phased_Pillars, M10_Risk_Cards_Grid, M11_Timeline_Roadmap y M12_Decision_Closure.
2. **Gancho inmediato y Tesis central:** Impacto visible antes que teoría, pregunta/tesis central destacada y máximo 3 números ancla comparados.
3. **Arquitectura de referencia:** Titular conclusión + flujo izquierda a derecha + 3 puntos + micro-justificación y siglas explicadas en notas al pie.
4. **Comparativa (Actual vs. GCP):** Titular conclusión + 2 columnas (4 filas) con veredicto claro.
5. **Seguridad y Gobernanza:** Titular conclusión + 4 bloques (`IAM`, `VPC`, `KMS`, `Observabilidad`), viñetas <= 12 palabras + notas al pie en la primera mención.
6. **Costos y FinOps:** Titular de ahorro/retorno + gráfico de barras o tabla (nunca pie/3D), costo `#4285F4`, ahorro `#34A853`, supuestos finos en notas.
7. **Hoja de ruta de implementación:** Titular conclusión + stepper horizontal (`Descubrimiento -> Piloto -> Migración -> Operación`).
8. **Cierre circular y Próximos pasos:** Respuesta directa a la Tesis central + 3 decisiones con responsable, fecha objetivo y créditos.
9. **Módulos ampliados en `plantilla-gcp-2026.pptx`:** agenda sincronizada con los capítulos, alcance y riesgos en láminas separadas, portadillas de color por capítulo (azul, verde, amarillo y rojo) con Morph desde la agenda, índice Q&A en cuadrícula 2x3 y respaldos con enlaces explícitos *"◂ Índice Q&A"* y *"◂ Cierre"*.

---

## 8. Créditos

Iconos y guías de arquitectura: Google LLC ([cloud.google.com/icons](https://cloud.google.com/icons), [docs.cloud.google.com/architecture](https://docs.cloud.google.com/architecture)). Iconos UI: *Material Symbols* ([github.com/google/material-design-icons](https://github.com/google/material-design-icons), Apache 2.0). Fuentes: *Plus Jakarta Sans*, *Roboto* y *Roboto Mono* (SIL OFL 1.1). Arcos y degradados decorativos: originales, generados en código bajo licencia MIT. Ver detalles completos en [CREDITS.md](../CREDITS.md).
