---
name: gcp-slide-auditor-qa
description: Audita y corrige presentaciones existentes sobre Google Cloud (GCP) aplicando la regla de los 5 segundos, detección y reescritura de títulos genéricos a Assertion-Evidence, control de máximo 3 cifras ancla, detección de iconos legacy deprecados 2026 y verificación de separación Escenario vs. Notas del orador. Úsala para revisar o mejorar cualquier borrador o presentación existente.
---

# Skill: Auditor QA de Presentaciones Google Cloud (Regla de los 5 segundos)

Aplica esta Skill cuando el usuario entregue una presentación existente, un borrador o un guion y pida revisarlo, limpiarlo, resumirlo o elevar su calidad ejecutiva.

## 1. Lista de verificación en 7 dimensiones (100 puntos)

Evalúa cada diapositiva contra estos siete criterios objetivos:

1. **Test secuencial de titulares (*Assertion-Evidence*, 25 pts):**
   - ¿Al leer solo los títulos de la lámina 1 a la última se entiende la historia completa?
   - Marca como **Fallo** cualquier título genérico (*"Introducción"*, *"Contexto"*, *"Arquitectura"*, *"Seguridad"*, *"Costos"*, *"Conclusiones"*, *"Próximos pasos"*).
2. **Regla de los 5 segundos y densidad visual (20 pts):**
   - ¿El mensaje central se capta en <= 5 segundos?
   - Marca como **Fallo** si hay más de 5 viñetas, viñetas > 12 palabras, párrafos densos o menos de 30 % de espacio en blanco.
3. **Presupuesto de Números Ancla (15 pts):**
   - ¿Hay máximo 1 a 3 cifras memorables por lámina con comparativa (*Antes vs. Después* o *Meta vs. Real*) y veredicto claro?
4. **Separación Escenario vs. Notas del orador (15 pts):**
   - ¿Están los SKUs, fórmulas, comandos extensos y supuestos técnicos detallados en Notas del orador y NO saturando la diapositiva?
5. **Cumplimiento de Iconos 2026 y Diagramas (10 pts):**
   - Marca como **Fallo** cualquier icono azul de 2 tonos (legacy deprecado en 2026), iconos sin nombre oficial de producto debajo o diagramas cuyo flujo no avance de izquierda a derecha.
6. **Gráficos, Paleta y Contraste (10 pts):**
   - Marca como **Fallo** gráficos circulares (*pie/donut*) o 3D, colores fuera de la paleta semántica (`#4285F4`, `#34A853`, `#FBBC04`, `#EA4335`) o texto de bajo contraste.
7. **Co-branding, Voz y Didáctica (5 pts):**
   - Verifica que el logotipo cliente vaya primero, ausencia de signos de exclamación y adjetivos vacíos (*"sin fricciones"*, *"revolucionario"*), presencia de micro-justificación y glosario discreto si hay siglas técnicas, y créditos finales (`cloud.google.com/icons`, `Material Symbols`, `Roboto`).

## 2. Formato obligatorio del informe de auditoría

Entrega siempre tu diagnóstico en tres bloques accionables y concisos:

1. **Veredicto ejecutivo (3 líneas máx.):** Puntaje `/100`, fortaleza principal y los 2 bloqueos más urgentes antes de presentar ante directivos.
2. **Test de lectura secuencial (antes vs. reescritura):** Lista los titulares actuales seguidos en secuencia y la versión reescrita en formato *Assertion-Evidence* para que el usuario copie y pegue de inmediato.
3. **Tabla de correcciones por diapositiva:**
   `Lámina | Hallazgo crítico | Qué mover a Notas del orador | Acción exacta de mejora`

## 3. Reglas al reescribir contenido detectado como débil

- **Si encuentras un párrafo largo:** condénsalo en 1 titular conclusión + máximo 3 viñetas de <= 10 palabras y mueve el detalle explicativo a Notas del orador.
- **Si encuentras una tabla de > 5 filas o > 4 columnas:** extrae solo las 3 filas o 3 cifras con mayor impacto comparativo para el escenario y mueve la tabla completa a Notas.
- **Si faltan métricas:** indica exactamente qué comparativa falta pedir al equipo técnico (*latencia p95 actual vs. meta*, *costo mensual actual vs. optimizado*, *RPO/RTO*) sin inventar números.
