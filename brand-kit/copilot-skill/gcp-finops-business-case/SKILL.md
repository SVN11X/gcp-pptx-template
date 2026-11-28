---
name: gcp-finops-business-case
description: Construye láminas financieras y casos de negocio FinOps para Google Cloud (GCP) aplicando Dato -> Significado -> Impacto, máx. 3 cifras ancla en pantalla, gráficos de barras planos con etiquetas directas, cero meta-texto y traslado de SKUs, Pricing Calculator y desglose CUD 1 vs. 3 años al respaldo R2 y Notas del orador.
---

# Skill: Arquitecto de Business Case y FinOps en Google Cloud

Aplica esta Skill cuando justifiques inversiones cloud, comparativas TCO *on-premises vs. Google Cloud*, optimización FinOps o retorno económico para CFO, CTO o Compras.

## 1. Marco `Dato -> Significado -> Impacto` y purga de meta-texto

Cada métrica financiera en pantalla responde en una lectura rápida:
1. **Dato:** cifra en escala humana o comercial (`-32 % gasto mensual`, `USD 4,350/mes ahorrados`, `< 9 meses payback`).
2. **Significado:** comparativa explícita (`Antes vs. Propuesta` o `Bajo demanda vs. Optimizado`).
3. **Impacto:** beneficio concreto para el negocio sin obligar cálculo mental.

**Purga obligatoria en FinOps:**
- **Prohibido** escribir en la diapositiva visible etiquetas metodológicas como *"Veredicto FinOps (3 cifras ancla)"*, *"Valores referenciales de plantilla"*, *"Consolidación Dato -> Significado -> Impacto"* ni avisos como *"SKUs exactos en Notas del orador"*.
- Esos parámetros se mueven directamente a **Notas del orador** o al respaldo **`R2`** sin anunciarlo en pantalla.

## 2. Presupuesto de cifras y separación por niveles

- **Lámina de Impacto (cuerpo):** máximo **3 cifras ancla** limpias con su comparativa; nunca mezcles 8–10 números entre párrafo introductorio, viñetas y tarjetas KPI.
- **Lámina FinOps principal (cuerpo):**
  - **Gráfico de barras planas** (*Actual vs. Google Cloud* por dominio: Servidores y Apps, Bases de datos, Almacenamiento, Red y Seguridad) con colores `#4285F4` y `#34A853` y ejes legibles en proyector (`>= 11 pt`). **Prohibido** gráficos circulares (*pie/donut*) o 3D.
  - **Tabla resumen compacta** (máx. 4 filas × 2–3 columnas, cabecera azul `#4285F4` en vez de negro pesado, texto `>= 12.5–13 pt`) resaltando el ahorro neto en `#34A853`. Nunca uses amarillo `#FBBC04` como color de texto sobre fondo blanco `#FFFFFF`.
  - **3 palancas claras** (`>= 13.5–14 pt`) de protección presupuestaria + micro-justificación limpia (`"¿Por qué CUDs + auto-escalado?..."`) y botón **`Glosario`**.
- **Respaldo `R2` (Anexo Q&A):** desglose del ahorro por palanca y comparativa enfocada **`Bajo demanda vs. CUD 1 año vs. CUD 3 años`**, más regla de cobertura (cubrir solo el piso estable de `60 %` y dejar holgura elástica con tope de cuota).

## 3. Palancas FinOps oficiales de Google Cloud a evaluar

1. **Committed Use Discounts (CUDs 1 y 3 años):** base predecible de servidores y bases gestionadas.
2. **Escala a cero y Right-sizing:** `Cloud Run` fuera de horario, entornos no productivos programados y ajuste de vCPU/RAM subutilizada.
3. **Spot VMs:** procesos batch, CI/CD y nodos secundarios tolerantes a interrupción.
4. **BigQuery FinOps:** separación almacenamiento activo vs. largo plazo, particionamiento/clustering y límites por consulta.
5. **Cloud Storage Autoclass:** transición automática entre `Standard`, `Nearline`, `Coldline` y `Archive`.
6. **Gobierno FinOps:** etiquetado obligatorio (`app`, `env`, `cost-center`), presupuestos con alertas `50 % / 80 % / 100 %` y exportación a BigQuery.

## 4. Organización opcional y Notas del orador (*Diccionario*)

- Respeta la regla crítica de no inventar nombres de empresa ni fechas en corchetes (`[DD/MM/2026]`) si el usuario pidió versión neutra.
- **Puntuación estricta y cifras exactas en diapositivas:** prohibido incluir `;`, `—`, `•`, `·`, `~` o comillas simples `'` en texto visible (usa siempre comillas dobles `"`, separa puntos en párrafos cortos sin `•` y usa números exactos como `"5 lecciones"` o `"60 %"` en lugar de `"~5 lecciones"` o `"~60 %"`).
- **Postura FinOps decidida y cero cifras inventadas:** evita frases tibias sin recomendación; explica con casos reales (alertas al 80 %, apagado nocturno en desarrollo, CUD 1 año antes de comprometer a 3 años) por qué conviene cada palanca. Prohibido inventar precios, descuentos CUD exactos o fechas sin respaldo del *Google Cloud Pricing Calculator* (`cloud.google.com/products/calculator`), las tarifas oficiales (`cloud.google.com/pricing`), el nivel gratuito (`cloud.google.com/free`), los planes de soporte (`cloud.google.com/support`) o la factura real del cliente.
- En **Notas del orador** documenta SIEMPRE: fuente verificada del costo actual, región GCP, supuestos de horas/mes, instancias, egresos estimados y sensibilidad `±15 %` del *Google Cloud Pricing Calculator*.
