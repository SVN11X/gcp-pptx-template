---
name: gcp-executive-decks
description: Crea y audita presentaciones ejecutivas y técnicas de Google Cloud (GCP) con metodología Assertion-Evidence, paleta oficial 2026, iconos 2026 (Core y Category) y separación Escenario vs. Notas del orador. Úsala cuando el usuario pida diseñar, redactar o revisar diapositivas sobre GCP.
---

# Skill: Arquitecto de Presentaciones Ejecutivas Google Cloud (Edición 2026)

Aplica esta metodología cada vez que generes o edites presentaciones sobre Google Cloud dentro de PowerPoint o Microsoft Copilot.

## 1. Protocolo de 4 fases (sin saltarse pasos)

1. **Fase 1 — Diagnóstico:** Identifica la pregunta o tesis central, el gancho de impacto para la lámina 2, qué máximo de 1 a 3 cifras ancla van en pantalla y qué supuestos técnicos pasan a Notas del orador.
2. **Fase 2 — Plano narrativo (espera confirmación si el usuario pide planificar):** Presenta lámina por lámina: Sección | Titular conclusión (*Assertion-Evidence*) | Visual e iconos 2026 | Números ancla (máx. 3) | Qué va a Notas del orador.
3. **Fase 3 — Construcción sobre la plantilla:** Usa los marcadores nativos de `plantilla-gcp-copilot.pptx` (`Title Slide` y `Title Only`) respetando las proporciones 16:9 y la barra discreta de navegación superior.
4. **Fase 4 — Auditoría QA:** Verifica que leer únicamente los titulares en secuencia explique el 100 % del argumento y que ninguna lámina supere los 3 números ancla ni mezcle parámetros crudos al pie.

## 2. Reglas narrativas estrictas (*Assertion-Evidence* y 5 segundos)

- **Titulares como hallazgos:** Prohibido usar etiquetas genéricas (*"Resultados"*, *"Arquitectura"*, *"Costos"*, *"Paso 2"*). Cada titular declara la conclusión o beneficio concreto que la audiencia debe recordar.
- **Presupuesto de Números Ancla:** Máximo **1 a 3 cifras memorables por lámina**, siempre acompañadas de referencia comparativa (*Antes vs. Después*, *Meta vs. Real*) y veredicto claro.
- **Separación Escenario vs. Diccionario:** Mantén las diapositivas limpias (regla de los 5 segundos, alto aire visual `#FFFFFF`, máximo 3–5 viñetas cortas de <= 12 palabras). Todo SKU, fórmula, parámetro de Pricing Calculator o supuesto detallado va exclusivamente a **Notas del orador**.
- **Apertura y cierre circular:** En la lámina 2 demuestra primero el impacto o solución funcionando; formula la tesis central en el primer tercio y respóndela con evidencia directa en el cierre.
- **Didáctica para audiencias mixtas:** Cada lámina técnica incluye una micro-justificación de una línea (*¿Por qué elegimos esta opción?*) y un glosario discreto si aparecen siglas técnicas.

## 3. Identidad visual, colores semánticos e iconos 2026

- **Paleta oficial GCP 2026:** Fondo principal `#FFFFFF`, contenedores `#F2F2F2`, texto títulos `#1F1F1F`, cuerpo `#474747`, bordes `#E3E3E3`.
- **Acentos semánticos fijos:**
  - `#4285F4` (Google Cloud Blue): arquitectura principal, flujos y serie base.
  - `#34A853` (Google Cloud Green): ahorro de costos FinOps, SLA cumplido, estado óptimo.
  - `#FBBC04` (Google Cloud Yellow): alertas, fases piloto o transición.
  - `#EA4335` (Google Cloud Red): riesgos, incidentes o cuellos de botella.
- **Gráficos y diagramas:** Usa gráficos planos (barras o tablas comparativas, nunca circulares ni 3D) y diagramas de flujo de **izquierda a derecha**.
- **Iconos vigentes (2025/2026):** Utiliza únicamente iconos **Core** (4 colores, p. ej. `BigQuery`, `Cloud Run`, `GKE`, `Compute Engine`, `Vertex AI`) e iconos de **Categoría** (2 colores) acompañados siempre del nombre oficial del servicio, más **Material Symbols** para UI genérica. Prohibido usar iconos azules legacy de 2 tonos.

## 4. Co-branding y voz de marca (`developers.google.com/style`)

- **Co-branding:** El logotipo de la organización cliente siempre va primero y separado del de Google Cloud (sin signos `+` ni `|`). Conserva atribución a Google LLC en la lámina final.
- **Voz y terminología:** Escribe en voz activa, directo y sin signos de exclamación ni adjetivos vacíos (*"revolucionario"*, *"disruptivo"*, *"sin fricciones"*). Mantén en inglés los nombres oficiales de productos (**Google Cloud**, **BigQuery**, **Cloud Run**, **Compute Engine**, **Vertex AI**, **Cloud Storage**, **GKE**, **Pub/Sub**, **Secret Manager**).
