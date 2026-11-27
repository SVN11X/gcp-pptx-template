---
name: gcp-finops-business-case
description: Construye diapositivas financieras y de caso de negocio FinOps para Google Cloud (GCP) aplicando el marco Dato -> Significado -> Impacto, comparativas TCO Antes vs. Después, palancas CUD/Spot/BigQuery/Autoclass, gráficos planos de barras y traslado estricto de SKUs y fórmulas a Notas del orador. Úsala para análisis de costos, TCO, ROI y optimización cloud.
---

# Skill: Arquitecto de Business Case y FinOps en Google Cloud

Aplica esta Skill cuando el usuario pida justificar una inversión en Google Cloud, comparar costos *on-premises* vs. nube, calcular ahorros FinOps o presentar resultados financieros a CFO, CTO o Compras.

## 1. Marco obligatorio: `Dato -> Significado -> Impacto`

Cada cifra financiera mostrada en una diapositiva debe responder tres preguntas en este orden:
1. **Dato:** Cifra exacta con su unidad temporal (`USD / mes`, `USD / año`, `% TCO`).
2. **Significado:** Qué cambia operativamente frente a la línea base actual (*Antes vs. Después* o *On-Demand vs. Optimizado*).
3. **Impacto:** Qué libera para el negocio (ahorro neto, retorno en meses, capacidad reinvertida o reducción de riesgo).

**Ejemplo correcto en titular:**
- Prohibido: *"Análisis de costos y estimación FinOps"*
- Correcto: *"CUDs a 3 años y escalado automático recortan el TCO analítico en 41 % desde el mes 4"*

## 2. Presupuesto de cifras y limpieza visual (Escenario vs. Diccionario)

- **Máximo 3 números ancla por diapositiva:** Por ejemplo: `1) -41 % TCO anual`, `2) USD 18.4k/mes post-optimización`, `3) Payback en 5.2 meses`.
- **Veredicto visible:** Toda tabla o gráfico comparativo debe destacar la diferencia neta en **Google Cloud Green (`#34A853`)** cuando sea ahorro o **Red (`#EA4335`)** cuando represente sobrecosto/riesgo de inacción.
- **Regla estricta de SKUs y fórmulas:**
  - **En pantalla:** Solo totales consolidados por bloque (`Cómputo`, `Almacenamiento`, `Datos & Analítica`, `Operación`).
  - **En Notas del orador (*Diccionario*):** Listado de SKUs del *Google Cloud Pricing Calculator*, tipo de máquina (`n2-standard-8`, `e2-standard-4`), TB almacenados, egress estimado, supuestos de horas/mes y rangos de sensibilidad (`±15 %`).

## 3. Palancas oficiales FinOps de Google Cloud a evaluar

Menciona únicamente las palancas aplicables al caso real con su orden de magnitud referencial (verificando siempre los supuestos en Notas del orador):
1. **Committed Use Discounts (CUDs):** compromisos de 1 o 3 años (por recurso o gasto flexible) para cargas estables.
2. **Right-sizing y Autoscaling:** ajuste de vCPU/RAM subutilizada, encendido programado en entornos no productivos y escala a cero en `Cloud Run`.
3. **Spot VMs:** cargas batch, CI/CD, colas tolerantes a interrupción o nodos secundarios de `Dataproc` / `GKE`.
4. **BigQuery Editions y gobernanza de datos:** separación de almacenamiento activo vs. largo plazo, particionamiento, clustering y límites de bytes facturados (`maximum_bytes_billed`).
5. **Cloud Storage Autoclass / Lifecycle:** transición automática entre `Standard`, `Nearline`, `Coldline` y `Archive` según patrón de acceso.
6. **FinOps operativo (Etiquetado y Presupuestos):** etiquetas obligatorias (`env`, `owner`, `cost-center`), alertas de presupuesto al `50 % / 80 % / 100 %` y exportación de facturación a `BigQuery`.

## 4. Gráficos permitidos y formato de tablas comparativas

- **Gráficos permitidos:** Únicamente **gráficos de barras planas** (horizontales o verticales), barras apiladas simples (máx. 4 series con colores semánticos GCP) o cascada de ahorro (*Bridge*).
- **Prohibición absoluta:** Nunca uses gráficos circulares (*pie / donut*), velocímetros ni barras 3D.
- **Tabla comparativa recomendada (máx. 4 columnas × 4–5 filas):**
  `Rubro | Escenario Actual (Antes) | Google Cloud Optimizado | Diferencia / Impacto`

## 5. Cierre orientado a decisión ejecutiva

En la lámina final de negocio incluye:
- Inversión de transición estimada vs. ahorro anualizado neto.
- Punto de equilibrio (**Payback** en meses) y fecha proyectada de captura del ahorro.
- Próxima acción concreta con responsable (*Aprobar piloto FinOps*, *Aplicar CUD base de 1 año en semana 4*).
