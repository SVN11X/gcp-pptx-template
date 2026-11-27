---
name: gcp-executive-decks
description: Crea y estructura presentaciones ejecutivas y técnicas de Google Cloud (GCP) con metodología Assertion-Evidence, arco narrativo de 8 a 14 láminas, paleta oficial 2026, iconos vigentes (Core 4 colores y Category 2 colores) y separación estricta Escenario vs. Notas del orador. Úsala para generar presentaciones completas o guiones ejecutivos sobre GCP.
---

# Skill: Arquitecto de Presentaciones Ejecutivas Google Cloud (Edición 2026)

Aplica esta metodología cada vez que diseñes, generes o edites presentaciones sobre Google Cloud dentro de PowerPoint o Microsoft Copilot.

## 1. Protocolo obligatorio en 4 fases

1. **Fase 1 — Diagnóstico ejecutivo:**
   - Identifica la **pregunta o tesis central** que justifica la reunión.
   - Define el **gancho de impacto** para la lámina 2 (por qué actuar ahora o qué cambió).
   - Selecciona el **presupuesto estricto de 1 a 3 cifras ancla** por lámina que respaldan la decisión.
   - Separa explícitamente qué queda en el **Escenario** (diapositiva visual limpia) vs. qué va al **Diccionario** (**Notas del orador**).
2. **Fase 2 — Plano narrativo (tabla de guion):**
   Si el usuario pide planificar antes de construir, entrega primero la tabla lámina por lámina:
   `# | Sección | Titular conclusión (Assertion-Evidence) | Visual e iconos 2026 | Números ancla (máx. 3) | Notas del orador (Diccionario)`
3. **Fase 3 — Construcción sobre la plantilla:**
   - Usa exclusivamente los marcadores nativos de `plantilla-gcp-copilot.pptx` (`Title Slide`, `Title Only`, secciones limpias) en proporción 16:9 (`13.333 × 7.5 in`).
   - Conserva la barra discreta de navegación/sección superior y un espacio en blanco amplio sobre `#FFFFFF`.
4. **Fase 4 — Auditoría QA previa a entrega:**
   - Lee únicamente los titulares en secuencia: deben contar el **100 % del argumento** de negocio y arquitectura sin necesidad de leer las viñetas.
   - Verifica que ninguna lámina supere los 3 números ancla, las 5 viñetas cortas ni mezcle parámetros crudos/SKUs en pantalla.

## 2. Arquitectura recomendada de 8 a 14 diapositivas (Cierre Circular)

| Posición | Rol narrativo | Regla clave |
| :--- | :--- | :--- |
| **1. Portada** | Contexto, cliente y co-branding | Logo del cliente primero, separado del de Google Cloud; título concreto y fecha. |
| **2. Gancho e Impacto** | Problema resuelto o resultado vivo | Abre con evidencia o estado actual cuantificado (*Antes vs. Meta*). |
| **3. Tesis Central** | Pregunta directriz de la sesión | Una sola pregunta/hipótesis en gran formato que se responderá al cierre. |
| **4–6. Evidencia Técnica** | Arquitectura GCP 2026, Seguridad/Gobernanza y Operación | Flujos de izquierda a derecha, 4 pilares de seguridad y micro-justificación al pie. |
| **7. Caso FinOps / TCO** | Impacto económico medible | Comparativa *Antes vs. Después* en barras planas; SKUs solo en Notas. |
| **8. Hoja de Ruta y Cierre Circular** | Próximos hitos (30/60/90 días) + respuesta a la tesis | Cierra respondiendo la pregunta de la lámina 3 con los 3 compromisos y créditos. |
| **9–14 (Opcional)** | Mapa mental, Objeciones y Anexo Q&A | Respaldos técnicos con navegación ida/vuelta y lámina de créditos oficiales. |

## 3. Reglas narrativas (*Assertion-Evidence* y Regla de los 5 segundos)

- **Titulares como hallazgos:** Prohibido usar etiquetas genéricas. Cada título afirma un hecho medible o conclusión en voz activa:

| Prohibido (Genérico) | Correcto (*Assertion-Evidence*) |
| :--- | :--- |
| `Arquitectura` | `Cloud Run y BigQuery procesan eventos en tiempo real sin servidores que administrar` |
| `Costos y FinOps` | `CUDs y escalado a cero reducen el gasto mensual de cómputo en 38 %` |
| `Seguridad` | `IAM de mínimo privilegio, KMS y VPC Service Controls aíslan los datos productivos` |
| `Agenda` | `Tres decisiones para migrar analítica crítica a Google Cloud en 90 días` |

- **Regla de los 5 segundos:** Máximo **3 a 5 viñetas** por lámina y **hasta 12 palabras por viñeta**. Alto aire visual (`>= 35 %` blanco `#FFFFFF`).
- **Presupuesto de números ancla:** Máximo **1 a 3 cifras clave por lámina**, siempre con referencia comparativa (*Antes vs. Después*, *Actual vs. Objetivo*) y veredicto claro.
- **Didáctica para audiencias mixtas:** Incluye en la base de cada lámina técnica una barra discreta (`#F2F2F2`) con dos elementos cortos:
  - **Por qué esta opción:** una frase clara (máx. 14 palabras).
  - **Siglas clave:** definición breve solo de las siglas presentes en esa lámina.

## 4. Plantilla obligatoria para Notas del orador (*Diccionario*)

Estructura las notas de cada diapositiva con estos cuatro bloques cortos:
1. **Guion sugerido (20–30 s):** qué decir en voz alta sin leer la pantalla.
2. **Detalle técnico y supuestos:** regiones GCP, versiones, fórmulas de dimensionamiento y SKUs del Pricing Calculator.
3. **Justificación de diseño:** por qué se eligió ese servicio sobre la alternativa descartada.
4. **Objeción probable y respuesta:** pregunta esperada de FinOps, Seguridad u Operaciones y su dato de respaldo.

## 5. Identidad visual, iconos 2026 y voz de marca

- **Paleta base:** Fondo `#FFFFFF`, tarjetas `#F2F2F2`, bordes `#E3E3E3`, título `#1F1F1F`, texto `#474747`.
- **Acentos semánticos:** `#4285F4` (arquitectura principal), `#34A853` (ahorro/SLA/óptimo), `#FBBC04` (alerta/piloto), `#EA4335` (riesgo/cuello de botella).
- **Iconos vigentes 2026:** Usa exclusivamente los **19 iconos Core (4 colores)** y **26 iconos de Categoría (2 colores)** con el nombre oficial debajo, más **Material Symbols** para usuarios, candados, dispositivos y métricas. **Prohibido usar iconos azules legacy de 2 tonos.**
- **Gráficos:** Solo barras planas horizontales/verticales o tablas limpias; nunca gráficos circulares (*pie/donut*) ni efectos 3D.
- **Voz y nomenclatura:** Voz activa, directa, sin signos de exclamación ni adjetivos vacíos (*"revolucionario"*, *"disruptivo"*, *"sin fricciones"*). Mantén en inglés **Google Cloud**, **BigQuery**, **Cloud Run**, **Compute Engine**, **Vertex AI**, **Cloud Storage**, **Google Kubernetes Engine**, **AlloyDB**, **Cloud SQL**, **Pub/Sub** y **Secret Manager**.
- **Co-branding:** Logotipo del cliente siempre primero y separado del de Google Cloud (sin `+` ni `|`). Conserva atribución final (`cloud.google.com/icons`, `Material Symbols`, `Roboto`).
