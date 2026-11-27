---
name: gcp-slide-auditor-qa
description: Auditor estricto de calidad ejecutiva para presentaciones de Google Cloud (GCP). Detecta y purga meta-texto o instrucciones filtradas en pantalla, placeholders de organización no solicitados, sobrecarga >3 cifras ancla, muros de bullets, criterios repetitivos en hojas de ruta, iconos legacy o etiquetas de librería y enlaces rotos entre cuerpo principal, Respaldos R1..R6 y Glosario.
---

# Skill: Auditor QA de Presentaciones Google Cloud

Aplica esta auditoría cada vez que revises una presentación existente, un borrador o el resultado recién generado antes de entregarlo al usuario (Fase 4).

## 1. Lista de verificación en 8 criterios críticos (100 puntos)

1. **Purga absoluta de meta-texto en pantalla (20 pts — Bloqueante):**
   - Marca como **FALLO CRÍTICO** cualquier frase que mencione reglas de presentación en diapositivas visibles (*"Título máximo 8 palabras"*, *"Impacto demostrado antes que teoría"*, *"Regla de 3 Números Ancla"*, *"Dato -> Significado -> Impacto"*, *"Stepper secuencial"*, *"CIERRE CIRCULAR"*, *"Tarjeta autocontenida"*).
   - Marca como **FALLO CRÍTICO** avisos tipo *"viven en Notas del orador"*, *"SKUs exactos en Notas"* o *"[Duplica slide...]"*.
   - Marca como **FALLO CRÍTICO** etiquetas de catálogo bajo iconos (*"Core (4 colores)"*, *"Categoría: Networking"*, *"Iconografía GCP 2026"*) o reglas de diseño en titulares (*"izquierda a derecha"*).
2. **Regla de organización opcional y cero placeholders forzados (15 pts — Bloqueante):**
   - Verifica que se respetó la decisión del usuario sobre incluir o no organización. Marca como **FALLO** cualquier `[Tu Organización]`, `[Tu Logotipo Primero]` o `[DD/MM/2026]` sin haber sido pedido.
3. **Titulares *Assertion-Evidence* en secuencia (15 pts):**
   - Leer únicamente los titulares del cuerpo principal (`01..10`) debe narrar el 100 % de la historia; cero títulos genéricos (*"Agenda"*, *"Arquitectura"*, *"Costos"*, *"Seguridad"*).
4. **Regla de los 5 segundos y máx. 3 cifras ancla (15 pts):**
   - Revisa que ninguna lámina mezcle 8–10 números entre párrafo, bullets y tarjetas KPI, ni tenga muros de texto (> 5 viñetas o > 12 palabras por viñeta). En Seguridad principal, exige **4 pilares limpios con 1 idea clara por pilar (<= 2 líneas)**.
5. **Madurez ejecutiva y entregables verificables (10 pts):**
   - Verifica presencia de **Alcance, Riesgos y Mitigaciones** y que la lámina de Plan/Fases tenga **entregables verificables distintos por cada fase** (nunca texto repetido tipo *"Aprobación de fase X"*).
6. **Iconografía 2026, funciones cotidianas y gráficos planos (10 pts):**
   - Bajo cada icono de arquitectura debe figurar su **función real en 3–5 palabras cotidianas**. Prohibido iconos azules legacy de 2 tonos y gráficos circulares (*pie/donut*) o 3D.
7. **Ecosistema interactivo completo y numeración limpia (10 pts):**
   - Verifica botones navegables reales: **`Respaldo ▸`** en cierre, **`ÍNDICE`** con enlaces reales a **`R1..Rn`**, **`◂ Volver al índice`**, **`Glosario`** y **`◂ Volver`** funcional. Comparativas en respaldos enfocadas (`1 vs. 1` o `1 vs. 2`). Numeración `XX / YY` **solo** en el cuerpo principal.
8. **Separación Escenario vs. Notas del orador (5 pts):**
   - El 100 % de las diapositivas tiene Notas con contexto, supuestos y respuestas técnicas fuera de pantalla.

## 2. Formato obligatorio del reporte QA

Entrega siempre:
1. **Resumen de veredicto:** puntaje `/100`, estado de meta-texto (`0` frases filtradas vs. hallazgos) y estado de organización/enlaces.
2. **Test secuencial de titulares:** lista exacta de títulos leídos en secuencia y corrección de cualquier titular genérico.
3. **Tabla de correcciones accionables:** `Lámina | Problema detectado | Qué mover a Notas / Respaldo | Texto o cambio exacto propuesto`.
