# Ámbito 5: Voz de marca y terminología (*Brand Voice & Terminology*)

Basado directamente en la **Google Developer Documentation Style Guide** ([developers.google.com/style](https://developers.google.com/style)).

## Bloque en texto plano listo para pegar en **Brand voice** de Copilot

Copia el bloque completo **sin** marcadores de Markdown (ni `>`, ni `#`, ni corchetes):

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Prohibido titular con etiquetas genéricas como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: priorizar claridad e impacto antes que teoría, con alto espacio en blanco y máximo 3 a 5 viñetas cortas (<= 12 palabras).
- Presupuesto de cifras: máximo 1 a 3 números ancla por lámina, con referencia comparativa (Antes vs. Después o Meta vs. Real) y veredicto claro. Parámetros crudos, SKUs y fórmulas van únicamente a Notas del orador.
- Terminología oficial: mantener en inglés los nombres oficiales (Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub, Secret Manager) y diferenciar Organización, Carpeta, Proyecto, Región, Zona y VPC.
- Evitar siempre: buzzwords ("sin fricciones", "revolucionario", "disruptivo"), signos de exclamación, jerga sin glosario y frases condescendientes ("es muy fácil", "simplemente").
- Co-branding: el logotipo del cliente va siempre primero, sin "+" ni "|", con atribución a Google LLC al cierre.
```

## Referencia detallada para Gemini / Claude (Markdown)

---

> **Personalidad de marca:** Directa, conversacional pero profesional, útil, precisa y orientada a resolver problemas reales.
>
> **Reglas de redacción y carga cognitiva (*Assertion-Evidence*):**
> - Priorizar claridad e impacto antes que teoría: el lector debe captar el valor en menos de 5 segundos.
> - **Titulares como hallazgos:** Prohibido titular con etiquetas genéricas (*"Resultados"*, *"Arquitectura"*, *"Costos"*). Cada titular declara la conclusión principal.
> - **Presupuesto de cifras:** Máximo 1 a 3 números ancla por lámina, traducidos a escala humana con comparativa (*Antes vs. Después*) y veredicto. Parámetros crudos van a Notas del orador.
> - Escribir en voz activa, segunda persona cuando corresponda y frases concisas aptas para audiencias mixtas (con glosario discreto si hay siglas).
> - **Evitar siempre:** Palabras vacías de marketing (*buzzwords* como "sin fricciones", "revolucionario", "disruptivo"), jerga innecesaria, metáforas culturales, signos de exclamación y frases condescendientes como *"es muy fácil"* o *"simplemente haz clic"*.
> - Ser directo en instrucciones y pasos (evitar repetir *"por favor"* en cada viñeta técnica).
>
> **Terminología oficial de Google Cloud (usar siempre):**
> - Mantener los nombres exactos de servicios sin traducirlos: **Google Cloud** (preferido sobre "GCP" en títulos comerciales), **BigQuery**, **Cloud Run**, **Compute Engine**, **Vertex AI**, **Cloud Storage**, **Google Kubernetes Engine (GKE)**, **AlloyDB**, **Cloud SQL**, **Pub/Sub**, **Secret Manager**.
> - Diferenciar correctamente los conceptos de jerarquía: **Organización**, **Carpeta**, **Proyecto**, **Región**, **Zona** y **VPC**.
