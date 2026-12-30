[Lee esta página en español](README.md)

# PowerPoint template for Google Cloud

A presentation template about Google Cloud, with layouts, icons and fonts ready to use.

> This is a community template. **It is not an official Google LLC product and Google does not endorse it.** The Google Cloud brands belong to Google LLC ([credits](CREDITS.md)).

![Three ways to use the template: by hand in PowerPoint, with an AI assistant or with a program that reads a file.](docs/images/three-ways.en.svg)

## The idea in one minute

On Friday you propose to your managers to move a system to Google Cloud. You have the ideas, but each slide takes time: finding icons, aligning boxes and picking colors.

With this template:

1. **📂 Open** the file in PowerPoint.
2. **🧩 Choose** one of its 12 layouts, such as the cover, the architecture or the plan over time.
3. **✍️ Write** your content and add the Google Cloud icons it includes.
4. **✅ Check** the result before you send it.

## Words you will find

| Word | What it means |
| --- | --- |
| Template | A file with the design done, where you add the content. |
| Google Cloud | The Google service that lends computers and programs over the internet. |
| AI assistant | A program that writes from what you ask, such as Copilot or Claude. |
| JSON | A text file with ordered data that a program can read. |
| Terminal | The window where you give the computer written orders. |

## Quick start

**Without programming.** On the [downloads page](https://github.com/SVN11X/gcp-pptx-template/releases), get the file `gcp-pptx-humano` of the newest version and unzip it. Install the fonts inside and open `plantilla-gcp-2026.pptx`: it has 24 sample slides to copy and change.

**With a program.** You need [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.11 or later. Type this in a terminal:

```bash
git clone https://github.com/SVN11X/gcp-pptx-template
cd gcp-pptx-template
python -m pip install python-pptx lxml pypdf fonttools pillow jsonschema
python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output dist/estudio-gcp.pptx
```

The program answers in Spanish with the path of the new file:

```text
Presentacion generada: ...estudio-gcp.pptx (45 diapositivas)
```

## One step further: what happens inside

![You write the content in a file, a program builds the deck and another program checks it.](docs/images/how-it-works.en.svg)

You write the content in a JSON file and a program builds the slides with the layouts of the template. Another program checks things such as contrast, amount of text and icons:

```bash
python scripts/ux_lint.py templates/plantilla-gcp-2026.pptx
```

The repository also has instructions for AI assistants and an MCP server. MCP is a standard way for an assistant to use tools on your computer.

## Go deeper

The documents are in Spanish.

| If you want to | Read |
| --- | --- |
| See the downloads, layouts, colors, Copilot and every command | [Reference](docs/reference.md) |
| Use the template step by step | [User guide](docs/guia-usuario.md) |
| Choose an icon | [Icon catalog](docs/catalogo-iconos-2026.md) |
| Connect an AI assistant | [MCP integrations](docs/mcp-integraciones.md) |

## Contributing

Open a task in the Issues tab of the repository. The rules for changes are in [AGENTS.md](AGENTS.md).

## License

The code and the template use the [MIT](LICENSE) license, which allows using and changing them. The fonts, icons and images of others have their own terms, described in the [credits](CREDITS.md).
