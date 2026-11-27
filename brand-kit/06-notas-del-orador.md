# Ámbito 6: Notas del orador (*Note steering* + Diccionario técnico)

Las Notas del orador cumplen una doble función en este repositorio:

1. **Note steering para Microsoft Copilot:** Indican qué estructura visual debe mantener cada lámina.
2. **Separación Escenario vs. Diccionario:** Guardan los parámetros finos, supuestos de cálculo, regiones y SKUs fuera de la pantalla para mantener cada lámina debajo de 3 cifras ancla y legible en 5 segundos.

Ambas plantillas ([`templates/plantilla-gcp-copilot.pptx`](../templates/plantilla-gcp-copilot.pptx) y [`templates/plantilla-gcp-2026.pptx`](../templates/plantilla-gcp-2026.pptx)) ya traen estas instrucciones integradas.

| Diapositiva | Instrucción exacta para Copilot en las Notas del orador |
| :--- | :--- |
| **1. Portada** | *"Incluir siempre al inicio. Fondo blanco limpio o carbón `#1F1F1F`. Tu logotipo primero, sin alterar proporciones. Título de máximo 8 palabras orientado al resultado en Google Cloud."* |
| **2. Gancho inmediato y Tesis central** | *"Titular Assertion-Evidence. Mostrar impacto antes que teoría, recuadro con la Pregunta/Tesis central y máximo 3 números ancla comparados (Antes vs. Después / Meta vs. Real). Guardar parámetros detallados en el Diccionario de notas del orador."* |
| **3. Arquitectura de referencia** | *"Titular como conclusión. Flujo izquierda a derecha con iconos 2026 (nunca legacy) dentro de zonas GCP, máximo 3 puntos breves a la derecha, micro-justificación de por qué se eligieron los servicios y glosario discreto de siglas (VPC, GKE, LB)."* |
| **4. Comparativa (Actual vs. GCP)** | *"Titular como conclusión. Estructura de 2 columnas con máximo 4 filas concisas aplicando Dato -> Significado -> Impacto y veredicto claro por fila."* |
| **5. Seguridad y Gobernanza** | *"Titular como conclusión. Organizar en 3 o 4 bloques (Identidad/IAM, Red/VPC, Cifrado/KMS, Observabilidad) con viñetas de máximo 12 palabras y franja discreta de glosario de siglas al pie."* |
| **6. Costos y FinOps** | *"Titular declarando ahorro y retorno. Usar gráfico de barras o tabla limpia, nunca circulares ni 3D. Costo en `#4285F4` y ahorro en `#34A853`. Incluir fecha y micro-justificación FinOps al pie; dejar supuestos de SKUs y regiones en Notas del orador."* |
| **7. Hoja de ruta de implementación** | *"Titular como conclusión. Stepper horizontal con 3 o 4 fases secuenciales (Descubrimiento, Piloto, Migración, Operación) de izquierda a derecha y entregables concretos sin sobrecargar texto."* |
| **8. Cierre circular y Próximos pasos** | *"Incluir siempre al final. Responder directamente la Tesis central de la lámina 2 (cierre circular) y listar 3 decisiones inmediatas con responsable y fecha objetivo más créditos oficiales."* |
