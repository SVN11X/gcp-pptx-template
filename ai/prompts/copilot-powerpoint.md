# Prompts para Microsoft Copilot en PowerPoint

## Configuración previa en el Kit de marcas

1. Sube [`templates/plantilla-gcp-copilot.pptx`](../../templates/plantilla-gcp-copilot.pptx).
2. Sube el PDF generado desde [`brand-kit/manual-de-marca-gcp.html`](../../brand-kit/manual-de-marca-gcp.html).
3. Carga los colores de [`brand-kit/01-colores.md`](../../brand-kit/01-colores.md), las fuentes de [`brand-kit/02-tipografias.md`](../../brand-kit/02-tipografias.md) y los iconos de [`brand-kit/copilot-upload/04_Iconos/`](../../brand-kit/copilot-upload/04_Iconos).

---

## Prompt 1: Crear presentación completa de arquitectura GCP

> Crea una presentación de 8 diapositivas usando nuestro **Kit de marcas de Google Cloud 2026** para proponer a **[Nombre del Cliente]** una arquitectura de **[caso de uso: ej. plataforma de datos en tiempo real con Pub/Sub, Dataflow y BigQuery]**.  
> Respeta las instrucciones de *Note steering* de cada diapositiva, mantén los nombres oficiales de servicios en inglés, usa gráficos de barras para FinOps (nunca circulares ni 3D) e incluye al cierre los créditos oficiales (`cloud.google.com/icons` y `Material Symbols`).

## Prompt 2: Agregar diapositiva técnica de seguridad

> Agrega una diapositiva siguiendo el formato de **Seguridad y Gobernanza** (4 bloques: Identidad/IAM, Red/VPC, Cifrado/KMS y Observabilidad) con viñetas de máximo 12 palabras en voz activa y sin signos de exclamación.
