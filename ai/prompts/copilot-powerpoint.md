# Prompts para Microsoft Copilot en PowerPoint

## Configuración previa en el Kit de marcas

1. Sube [`templates/plantilla-gcp-copilot.pptx`](../../templates/plantilla-gcp-copilot.pptx).
2. Sube el PDF generado desde [`brand-kit/manual-de-marca-gcp.html`](../../brand-kit/manual-de-marca-gcp.html).
3. Carga los colores de [`brand-kit/01-colores.md`](../../brand-kit/01-colores.md), las fuentes de [`brand-kit/02-tipografias.md`](../../brand-kit/02-tipografias.md) y los iconos de [`brand-kit/copilot-upload/04_Iconos/`](../../brand-kit/copilot-upload/04_Iconos).

---

## Prompt 1: Crear presentación completa de arquitectura GCP

> Crea una presentación de 8 diapositivas usando nuestro **Kit de marcas de Google Cloud 2026** para proponer a **[Nombre del Cliente]** una arquitectura de **[caso de uso: ej. plataforma de datos en tiempo real con Pub/Sub, Dataflow y BigQuery]**.  
> Redacta todos los titulares como hallazgos concretos (*Assertion-Evidence*, nunca títulos genéricos como "Arquitectura" o "Costos"), formula una pregunta/tesis central en la lámina 2 y respóndela en el cierre, limita cada lámina a máximo 3 cifras clave con comparativa (*Antes vs. Después*) y envía supuestos o tablas extensas únicamente a las Notas del orador. Mantén gráficos de barras para FinOps e incluye créditos oficiales al cierre (`cloud.google.com/icons`, `Material Symbols`, `Roboto`).

## Prompt 2: Agregar diapositiva técnica de seguridad

> Agrega una diapositiva siguiendo el formato de **Seguridad y Gobernanza** (4 bloques: Identidad/IAM, Red/VPC, Cifrado/KMS y Observabilidad) con un titular que declare el beneficio principal, viñetas de máximo 12 palabras en voz activa, una franja discreta de glosario de siglas al pie y sin signos de exclamación.
