[Read this page in English](README.en.md)

# Plantilla PowerPoint para Google Cloud

Una plantilla de presentaciones sobre Google Cloud, con diseños, iconos y letras listos para usar.

> Es una plantilla de la comunidad. **No es un producto oficial de Google LLC ni cuenta con su respaldo.** Las marcas de Google Cloud pertenecen a Google LLC ([créditos](CREDITS.md)).

![Tres formas de usar la plantilla: a mano en PowerPoint, con un asistente de IA o con un programa que lee un archivo.](docs/images/three-ways.es.svg)

## La idea en un minuto

El viernes propones a tu jefatura mover un sistema a Google Cloud. Tienes las ideas, pero cada lámina te toma tiempo: buscar iconos, alinear cajas y elegir colores.

Con esta plantilla:

1. **📂 Abre** el archivo en PowerPoint.
2. **🧩 Elige** uno de sus 12 diseños, como la portada, la arquitectura o el plan en el tiempo.
3. **✍️ Escribe** tu contenido y agrega los iconos de Google Cloud que incluye.
4. **✅ Revisa** el resultado antes de enviarlo.

## Palabras que vas a encontrar

| Palabra | Qué significa |
| --- | --- |
| Plantilla | Un archivo con el diseño hecho, donde tú pones el contenido. |
| Google Cloud | El servicio de Google que presta computadores y programas por internet. |
| Asistente de IA | Un programa que escribe a partir de lo que le pides, como Copilot o Claude. |
| JSON | Un archivo de texto con datos ordenados, que un programa puede leer. |
| Terminal | La ventana donde se dan órdenes escritas al computador. |

## Inicio rápido

**Sin programar.** En la [página de descargas](https://github.com/SVN11X/gcp-pptx-template/releases), baja el archivo `gcp-pptx-humano` de la versión más nueva y descomprímelo. Instala las letras que trae y abre `plantilla-gcp-2026.pptx`: tiene 24 láminas de ejemplo para copiar y cambiar.

**Con un programa.** Necesitas [Git](https://git-scm.com/downloads) y [Python](https://www.python.org/downloads/) 3.11 o superior. Escribe esto en una terminal:

```bash
git clone https://github.com/SVN11X/gcp-pptx-template
cd gcp-pptx-template
python -m pip install python-pptx lxml pypdf fonttools pillow jsonschema
python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx
```

El programa responde con la ruta del archivo creado:

```text
Presentacion generada: ...estudio-gcp.pptx (45 diapositivas)
```

## Un paso más: qué pasa por dentro

![Escribes el contenido en un archivo, un programa arma la presentación y otro programa la revisa.](docs/images/how-it-works.es.svg)

Escribes el contenido en un archivo JSON y un programa arma las láminas con los diseños de la plantilla. Otro programa revisa cosas como el contraste, la cantidad de texto y los iconos:

```bash
python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx
```

El repositorio también trae instrucciones para asistentes de IA y un servidor MCP. MCP es una forma estándar de que un asistente use herramientas de tu equipo.

## Para profundizar

| Si quieres | Lee |
| --- | --- |
| Ver las descargas, los diseños, los colores, Copilot y todos los comandos | [Referencia](docs/reference.md) |
| Usar la plantilla paso a paso | [Guía de usuario](docs/guia-usuario.md) |
| Elegir un icono | [Catálogo de iconos](docs/catalogo-iconos-2026.md) |
| Conectar un asistente de IA | [Integraciones MCP](docs/mcp-integraciones.md) |

## Contribuir

Abre una tarea en la pestaña Issues del repositorio. Las reglas para los cambios están en [AGENTS.md](AGENTS.md).

## Licencia

El código y la plantilla usan la licencia [MIT](LICENSE), que permite usarlos y modificarlos. Las letras, los iconos y las imágenes de terceros tienen sus propias condiciones, descritas en los [créditos](CREDITS.md).
