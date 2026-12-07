#!/usr/bin/env python3
"""Empaqueta los bundles ZIP de Release, el PowerPoint todo-en-uno y RELEASE_NOTES.md en español."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_all_in_one_pptx import build_all_in_one_pptx  # noqa: E402

ROOT = SCRIPT_DIR.parent
OUT_DIR = ROOT / "dist" / "releases"


def repo_asset_counts() -> dict[str, int]:
    """Lee las cantidades vigentes de activos directamente desde los catálogos del repositorio."""
    catalog = json.loads((ROOT / "assets" / "icons" / "catalog.json").read_text(encoding="utf-8"))
    ms_catalog = json.loads((ROOT / "assets" / "icons" / "material-symbols" / "catalog.json").read_text(encoding="utf-8"))
    manifest = json.loads((ROOT / "assets" / "photos" / "manifest.json").read_text(encoding="utf-8"))
    tpl_spec = json.loads((ROOT / "ai" / "ejemplo-plantilla-ejecutiva.json").read_text(encoding="utf-8"))
    fonts_n = sum(
        len(list((ROOT / "assets" / "fonts" / sub).glob("*.ttf")))
        for sub in ("plus-jakarta-sans", "roboto", "roboto-mono")
    )
    skills_n = len([p for p in (ROOT / "brand-kit" / "copilot-skill").iterdir() if p.is_dir()])
    photos_n = sum(
        len(manifest.get(group, []))
        for group in ("editorial_backgrounds", "unsplash_reference", "collected_open_web")
    )
    legacy_all = len([p for p in (ROOT / "assets" / "icons" / "legacy").rglob("*.png")])
    return {
        "core": len(catalog["core_icons"]),
        "category": len(catalog["category_icons"]),
        "gcp_2026": len(catalog["core_icons"]) + len(catalog["category_icons"]),
        "legacy_semantic": len(catalog["legacy_semantic"]["icons"]),
        "legacy_all": legacy_all,
        "community": len(catalog.get("community_icons", {}).get("icons", [])),
        "material_symbols": len(ms_catalog["bundled_icons"]),
        "material_symbols_total": int(ms_catalog.get("total_available_symbols", 4304)),
        "photos": photos_n,
        "fonts": fonts_n,
        "skills": skills_n,
        "template_slides": len(tpl_spec.get("laminas", [])),
    }


def palette_table() -> str:
    """Markdown table of the 12 theme colors, generated from brand-kit/brand-tokens.json."""
    tokens = json.loads((ROOT / "brand-kit" / "brand-tokens.json").read_text(encoding="utf-8"))
    rows = ["| Color name | Código HEX | Referencia y uso en presentaciones GCP |", "| :--- | :--- | :--- |"]
    for meta in tokens["powerpoint_theme_colors"].values():
        rows.append(f"| `{meta['slot']}` | `{meta['hex']}` | {meta['name']} ({meta['usage']}) |")
    return "\n".join(rows)


PALETTE_TABLE = palette_table()


def add_path(zf: zipfile.ZipFile, rel_path: str) -> int:
    src = ROOT / rel_path
    if not src.exists():
        raise FileNotFoundError(f"Ruta faltante para bundle de Release: {rel_path}")
    if src.is_file():
        zf.write(src, arcname=Path(rel_path).as_posix())
        return 1
    added = 0
    for item in sorted(src.rglob("*")):
        if item.is_file():
            zf.write(item, arcname=item.relative_to(ROOT).as_posix())
            added += 1
    return added


def write_root_readme(zf: zipfile.ZipFile, content: str) -> None:
    info = zipfile.ZipInfo("README.md", date_time=(2026, 1, 1, 0, 0, 0))
    info.external_attr = (0o644 & 0xFFFF) << 16
    zf.writestr(info, content.encode("utf-8"))


def build_bundle(out_dir: Path, zip_name: str, paths: list[str], root_readme: str) -> tuple[Path, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / zip_name
    count = 0
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        write_root_readme(zf, root_readme)
        count += 1
        for rel in paths:
            count += add_path(zf, rel)
    return out_path, count


def build_root_readmes(ver: str, counts: dict[str, int]) -> dict[str, str]:
    return {
        f"gcp-pptx-humano-{ver}.zip": f"""# Pack PowerPoint Google Cloud (Edición 2026 — {ver})

Paquete completo y autosuficiente para crear presentaciones ejecutivas y técnicas de **Google Cloud (GCP)** en PowerPoint.

## Inicio rápido en 4 pasos

1. **Instala las fuentes ya incluidas:** abre `assets/fonts/plus-jakarta-sans/` (principal), `assets/fonts/roboto/` (respaldo) y `assets/fonts/roboto-mono/` (cifras y código), selecciona todos los `.ttf`, clic derecho -> **Instalar**.
2. **Abre la plantilla maestra:** `templates/plantilla-gcp-2026.pptx` trae **12 masters Google Cloud Executive** (`M01_Cover_Dark` a `M12_Decision_Closure`) en *Inicio -> Nueva diapositiva* y {counts['template_slides']} láminas de ejemplo en 4 capítulos con color e icono propio. El total de {counts['template_slides']} láminas **NO es una regla estricta**: duplica o borra según tu caso (propuestas, aprendizaje GCP o temas abiertos), con secciones nativas, *Morph*, animaciones, Índice Q&A y `R1..Rn`. Las siglas se explican al pie la primera vez que aparecen.
3. **Usa los iconos, símbolos y fotos con guía de uso ("Cuándo usar"):**
   - `assets/icons/core/` (**{counts['core']}** iconos Core a 4 colores).
   - `assets/icons/category/` (**{counts['category']}** iconos de Categoría a 2 colores).
   - `assets/icons/community/` (**{counts['community']}** iconos complementarios de SVG Repo: carpetas de proyecto GCP y logo histórico).
   - `assets/icons/material-symbols/svg/` (**{counts['material_symbols']}** símbolos UI Outlined curados, ampliables con `python scripts/fetch_material_symbols.py <nombre>`; para la colección completa de {counts['material_symbols_total']:,} descarga `gcp-material-symbols-completo-{ver}.zip`).
   - `assets/photos/` (**{counts['photos']}** imágenes con columna *Cuándo usar* en `docs/catalogo-imagenes.md`).
4. **Guías incluidas:** `brand-kit/manual-de-marca-gcp.pdf`, `brand-kit/01-colores.md`, `docs/fuentes-oficiales-gcp.md` (documentación, precios/calculadora, aprendizaje/certificaciones, arquitectura y SLAs), `docs/guia-usuario.md`, `docs/metodologia-presentaciones-ejecutivas.md`, `docs/guia-diagramas-arquitectura.md`, `docs/catalogo-iconos-2026.md` (qué es y cuándo usar cada icono vigente y comunitario), `docs/catalogo-iconos-legacy.md` (los {counts['legacy_all']} iconos heredados con su descripción y reemplazo 2026), `docs/catalogo-material-symbols.md` y `docs/catalogo-imagenes.md`.

## Paleta oficial de colores (`Color name` y `Código HEX`)

Los 12 colores del tema XML (`brand-kit/01-colores.md`, generados desde `brand-kit/brand-tokens.json`) son:

{PALETTE_TABLE}

## Dónde consultar información oficial de Google Cloud

- Documentación y productos: `https://cloud.google.com/docs` y `https://cloud.google.com/products`
- Precios, Calculadora FinOps y Free Tier: `https://cloud.google.com/pricing`, `https://cloud.google.com/products/calculator` y `https://cloud.google.com/free`
- Aprendizaje y certificaciones: `https://www.cloudskillsboost.google/` y `https://cloud.google.com/learn/certification`
- Arquitectura, cumplimiento y SLAs: `https://cloud.google.com/architecture`, `https://cloud.google.com/security/compliance` y `https://cloud.google.com/terms/sla`

> **Aviso de marca y créditos:** Plantilla comunitaria independiente (no oficial de Google LLC). Conserva `CREDITS.md`.
""",
        f"gcp-copilot-brand-kit-{ver}.zip": f"""# Pack Microsoft Copilot Brand Kit — Google Cloud ({ver})

Este paquete contiene **un único `README.md`** (este archivo) y carpetas limpias bajo `brand-kit/copilot-upload/` **sin `.md`, `.txt` ni `.json` mezclados**, listas para seleccionar todo con **`Ctrl+A`** en `https://m365.cloud.microsoft/create/brandkit`.

> **Kit Personal vs. Oficial:** si tu cuenta no pertenece al grupo corporativo de *Brand Managers*, puedes crear, compartir (**Share**) y publicar (**Publish**) tu Brand Kit como **Personal** sin permisos TI ni PowerShell.

---

## Mapa 1 a 1 con las 8 tarjetas de `Overview` en Copilot Brand Kit

1. **Templates:** borra duplicados previos y sube **solo 1 archivo**:
   `brand-kit/copilot-upload/01_Templates/plantilla-gcp-2026.pptx`
   *(Plantilla con **12 masters Google Cloud Executive** (`M01_Cover_Dark` a `M12_Decision_Closure`) y {counts['template_slides']} láminas de ejemplo. El total de {counts['template_slides']} láminas **NO es una regla estricta ni un tope máximo**: Copilot puede generar decks de 6 a 40+ láminas para estudio GCP, arquitectura, propuestas o temas abiertos).*
2. **Images:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/02_Images/` *(**{counts['photos']} imágenes**: 4 fondos editoriales, las 3 fotos GCP `ref-*.jpg` y fotos abiertas de infraestructura, consolas GCP, seguridad, contenedores, redes, hardware, IA y equipos DevOps)*.
3. **Icons:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/03_Icons_PNG/` *(**{counts['gcp_2026']} iconos PNG oficiales GCP 2026**: {counts['core']} `core-*` + {counts['category']} `category-*`)*.
   *(Opcional UI: `brand-kit/copilot-upload/03_Icons_UI_SVG/` trae **{counts['material_symbols']} Material Symbols UI SVG** curados con `fill="#5F6368"` inline; para los {counts['material_symbols_total']:,} SVG completos sin rebasar el tope de 4,000 activos de Copilot, descarga `gcp-material-symbols-completo-{ver}.zip` del Release).*
4. **Logos (opcional):** súbelo únicamente si tu presentación requiere logotipo corporativo/cliente; de lo contrario déjalo vacío. No subas el logotipo aislado de Google Cloud aquí.
5. **Colors:** ingresa manualmente cada **`Color name`** y **`Hex code`** en el formulario de **Colors** (referencia completa en `brand-kit/01-colores.md`). Son los 12 espacios XML del tema de PowerPoint:

{PALETTE_TABLE}

6. **Fonts:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/05_Fonts/` *(**{counts['fonts']} archivos `.ttf` estáticos**: `Plus Jakarta Sans` principal (SIL OFL 1.1), `Roboto` de respaldo y `Roboto Mono` para cifras, todos validados sin tabla `fvar`)*.
7. **Brand voice:** copia y pega este bloque en texto plano (sin sintaxis Markdown):

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Organización opcional (preguntar primero): nunca agregues nombres de organización ni placeholders tipo "[Tu Organización]" sin confirmación previa del usuario.
- Cero meta-texto en pantalla: nunca imprimas reglas internas de diseño ni etiquetas de librería ("Core 4 colores", "viven en Notas del orador") en las diapositivas visibles.
- Puntuación estricta en diapositivas: nunca uses ";", "—", "•", "·", "~" ni comillas simples (') en el contenido visible. Usa siempre comillas dobles ("), números exactos ("5 lecciones", nunca "~5 lecciones") y separa ideas con párrafos cortos, listas numeradas o tarjetas limpias.
- Lenguaje claro sin tecnicismos confusos: jamás uses la palabra "cómputo"; reemplázala por "servidores", "procesamiento" o "ejecución de aplicaciones" (manteniendo el nombre oficial Compute Engine).
- Criterio claro y casos reales: evita la neutralidad excesiva de "enciclopedia amable". Toma postura técnica y comercial fundamentada y usa ejemplos concretos de operación real en lugar de ejemplos genéricos.
- Cero alucinaciones o datos inventados: nunca inventes cifras, fechas, leyes, normativas, SLAs ni biografías. Si falta un dato verificado, indícalo como pendiente de confirmar.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 puntos cortos (hasta 12 palabras por punto).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real). Cálculos crudos y SKUs van silenciosamente a Notas del orador.
- Terminología oficial: mantén en inglés Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub y Secret Manager.
- Extensión flexible (24 láminas NO es límite): adapta libremente la cantidad de diapositivas (6 a 40+) para propuestas, aprendizaje/estudio GCP, certificaciones o temas abiertos definidos por el usuario.
- Legibilidad proyectada y contraste: cuerpo de 13 a 14 pt (nunca menos de 12 pt), titular de acción de 26 a 30 pt con 2 o 3 palabras clave en azul o verde, portada de 52 a 60 pt y pie de 9 a 10 pt. Contraste WCAG AA: prohibido texto amarillo #FBBC04 sobre blanco #FFFFFF. Una sola píldora de contexto (Sección | Subtema) arriba a la izquierda, Glosario arriba a la derecha y diagramas visuales (1 tema por lámina).
- Evita siempre: adjetivos vacíos ("sin fricciones", "revolucionario", "disruptivo") y signos de exclamación.
```

8. **Plugins -> Skills:** sube una a una las **{counts['skills']} Skills nativas** dentro de `brand-kit/copilot-upload/07_Skills/`:
   - `gcp-executive-decks.zip` *(decks ejecutivos o técnicos escalables sin límite de 20 láminas + `R1..Rn` + notas al pie de siglas en su primera aparición, preguntando primero si lleva organización)*
   - `gcp-learning-study-decks.zip` *(estudio, aprendizaje paso a paso, certificaciones GCP CDL/ACE/PCA y laboratorios con Free Tier)*
   - `gcp-architecture-review.zip` *(diagramas con zonas HEX oficiales, funciones cotidianas bajo iconos y 4 pilares de seguridad)*
   - `gcp-finops-business-case.zip` *(casos TCO/ROI, CUDs, BigQuery FinOps y barras planas)*
   - `gcp-slide-auditor-qa.zip` *(purga de meta-texto, auditoría 5 segundos y verificación de hipervínculos)*
   - `gcp-visual-assets-guide.zip` *(guía completa "Cuándo usar" cada icono 2026, Material Symbol y fotografía de `02_Images/`, más equivalencias para TensorFlow, Transfer Appliance, Gemini e IaaS/PaaS/SaaS)*

---

## Activar en PowerPoint y solucionar errores rápidos

1. Pulsa **Publish** arriba a la derecha en tu Brand Kit.
2. En **PowerPoint**, abre **Copilot**, pulsa **`+` -> Select brand** (elige **GCP**) y **`+` -> Choose skills** (activa las Skills que necesites, incluyendo **`gcp-visual-assets-guide`** para elegir mejores iconos y fotos).
3. Si importas `brand-kit/manual-de-marca-gcp.pdf`, hazlo **antes** de ajustar **Colors** y **Brand voice**.
4. En **Icons**, usa `03_Icons_PNG/` (`{counts['gcp_2026']}` PNG); en **Fonts**, nunca subas `VariableFont`. Consulta licencias en `CREDITS.md` y `assets/fonts/*/LICENSE.txt`.

## Fuentes oficiales de Google Cloud (datos reales sin inventar)

- Documentación: `https://cloud.google.com/docs` | Arquitectura: `https://cloud.google.com/architecture`
- Precios, Calculadora y Free Tier: `https://cloud.google.com/pricing`, `https://cloud.google.com/products/calculator` y `https://cloud.google.com/free`
- Aprendizaje y certificaciones: `https://www.cloudskillsboost.google/` y `https://cloud.google.com/learn/certification`
- Cumplimiento y SLAs: `https://cloud.google.com/security/compliance` y `https://cloud.google.com/terms/sla`
""",
        f"gcp-ia-pack-gemini-claude-{ver}.zip": f"""# Pack IA para Gemini, Claude y ChatGPT — Presentaciones GCP ({ver})

Este paquete reúne el protocolo narrativo en 4 fases, regla de organización opcional, purga de meta-texto, prompts detallados, esquema JSON, catálogos 2026 y el compilador automático `.json -> .pptx`.

## Cómo usarlo en 3 pasos

1. **Carga el contexto en tu modelo de IA:** adjunta `brand-kit/brand-tokens.json`, `assets/icons/catalog.json`, `assets/icons/material-symbols/catalog.json` y `ai/esquema-presentacion.json` (soporta modo clásico y **modo modular `laminas` sin tope de 20**).
2. **Usa los prompts listos:** copia `ai/prompt-arquitecto-narrativo.md` (o `ai/instrucciones-sistema.md`) y los prompts ampliados en `ai/prompts/claude.md`, `ai/prompts/gemini.md` y `ai/prompts/copilot-powerpoint.md` (incluye aprendizaje GCP).
3. **Compila a PowerPoint real (sin límite de láminas, requiere `python-pptx` y `lxml`):**

```bash
python scripts/render_from_json.py --input ai/ejemplo-estudio-gcp.json --output estudio-gcp.pptx
python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output presentacion.pptx
```

Consulta la guía metodológica en `docs/metodologia-presentaciones-ejecutivas.md`.
""",
        f"gcp-mcp-server-{ver}.zip": f"""# Servidor MCP stdio para Presentaciones Google Cloud ({ver})

Servidor **Model Context Protocol (MCP)** en Python puro (sin dependencias externas) con **9 herramientas** para consultar tokens de marca, catálogo de iconos 2026, {counts['material_symbols_total']:,} Material Symbols, fotos con campo *Cuándo usar*, fuentes oficiales de Google Cloud (`get_official_gcp_resources`), esquema JSON y presentación ejemplo.

## Arranque rápido

1. Copia el ejemplo de configuración `mcp/mcp-config.example.json` en tu cliente MCP (Claude Desktop, Claude Code, Cursor, Gemini CLI o Copilot) ajustando la ruta absoluta a `mcp/server.py`.
2. Prueba el servidor localmente:

```bash
python mcp/server.py
```

3. Consulta la documentación completa de las 9 herramientas y el colector de imágenes (`scripts/fetch_gcp_images.py`) en `docs/mcp-integraciones.md`.
""",
        f"gcp-icons-legacy-opcional-{ver}.zip": f"""# Iconos Legacy de Google Cloud — Respaldo Opcional ({ver})

> **Aviso importante (Política 2026):** los **{counts['legacy_all']} iconos azules de 2 tonos** incluidos en `assets/icons/legacy/` están **deprecados desde 2026**. Úsalos únicamente para mantener diagramas antiguos existentes (incluye `docs/catalogo-iconos-legacy.md` y `assets/icons/catalog.json` con la descripción de qué es cada uno, para qué sirve y su reemplazo 2026 recomendado).

## Qué usar para presentaciones nuevas

Descarga los paquetes principales del Release **{ver}**:
- `gcp-kit-completo-{ver}.pptx` (todo en un único `.pptx` para Claude para PowerPoint o herramientas sin `.zip`).
- `gcp-pptx-humano-{ver}.zip` o `gcp-copilot-brand-kit-{ver}.zip`, con los **{counts['core']} iconos Core a 4 colores**, **{counts['category']} iconos de Categoría a 2 colores** y las equivalencias 2026 documentadas en `gcp-visual-assets-guide`.
""",
    }


def build_release_notes(
    ver: str,
    counts: dict[str, int],
    all_in_one_meta: dict[str, Any],
    bundle_sizes: dict[str, str],
) -> str:
    """Genera las notas de GitHub Release en español explicando cada archivo descargable."""
    aio_name = f"gcp-kit-completo-{ver}.pptx"
    humano_name = f"gcp-pptx-humano-{ver}.zip"
    copilot_name = f"gcp-copilot-brand-kit-{ver}.zip"
    ia_name = f"gcp-ia-pack-gemini-claude-{ver}.zip"
    mcp_name = f"gcp-mcp-server-{ver}.zip"
    ms_name = f"gcp-material-symbols-completo-{ver}.zip"
    legacy_name = f"gcp-icons-legacy-opcional-{ver}.zip"

    return f"""# Guía de descargas — Google Cloud PowerPoint & Brand Kit ({ver})

No necesitas descargar todos los archivos. Elige **únicamente** el paquete que corresponde a tu herramienta:

## ¿Qué archivo descargar según tu herramienta?

1. **Plugin de Claude para PowerPoint o chats que no admiten `.zip`** -> descarga **`{aio_name}`** (`{all_in_one_meta['size_mb']} MB`, `{all_in_one_meta['slides']}` láminas).
2. **Editores directos en Microsoft PowerPoint (personas)** -> descarga **`{humano_name}`** ({bundle_sizes.get(humano_name, '')}).
3. **Microsoft 365 Copilot Brand Kit (`m365.cloud.microsoft/create/brandkit`)** -> descarga **`{copilot_name}`** ({bundle_sizes.get(copilot_name, '')}).
4. **Gemini, Claude o ChatGPT con compilador Python `.json -> .pptx`** -> descarga **`{ia_name}`** ({bundle_sizes.get(ia_name, '')}).
5. **Claude Desktop / Claude Code / Cursor / Gemini CLI con MCP** -> descarga **`{mcp_name}`** ({bundle_sizes.get(mcp_name, '')}).
6. **Diseñadores que necesitan el banco completo de {counts['material_symbols_total']:,} Material Symbols** -> descarga **`{ms_name}`**.
7. **Mantenimiento de diagramas heredados (deprecados desde 2026)** -> descarga **`{legacy_name}`** ({bundle_sizes.get(legacy_name, '')}).

---

## Qué incluye exactamente cada archivo descargable

| Archivo en el Release | Formato | Para quién es | Qué incluye exactamente |
| :--- | :---: | :--- | :--- |
| **`{aio_name}`** | `.pptx` | **Claude para PowerPoint**, plugins y chats que no aceptan `.zip` | **Archivo único todo-en-uno** con los **12 Slide Masters reales** (`M01_Cover_Dark` a `M12_Decision_Closure`), tema XML de 12 colores, tipografía y escala, zonas y conectores de arquitectura, degradados originales, gráfica de columnas y tabla FinOps editables, **{counts['core']} iconos Core**, **{counts['category']} Categoría**, **{counts['legacy_semantic']} Legacy aprobados**, **{counts['community']} complementarios SVG Repo**, **{counts['material_symbols']} Material Symbols vectoriales recoloreables**, **{counts['photos']} imágenes con relación de aspecto y contexto** y las **{counts['template_slides']} láminas vivas** de la plantilla ejecutiva. |
| **`{humano_name}`** | `.zip` | Personas que editan directamente en PowerPoint | `plantilla-gcp-2026.pptx` + `.potx` (12 masters M01 a M12, {counts['template_slides']} láminas de ejemplo), {counts['fonts']} fuentes `.ttf` listas para instalar (`Plus Jakarta Sans`, `Roboto`, `Roboto Mono`), {counts['core']} Core + {counts['category']} Categoría + {counts['community']} comunidad SVG Repo (PNG y SVG), {counts['material_symbols']} Material Symbols, {counts['photos']} imágenes y catálogos con descripción y uso (`catalogo-iconos-2026.md` + `catalogo-iconos-legacy.md`). |
| **`{copilot_name}`** | `.zip` | Microsoft Copilot Brand Kit | Carpetas limpias sin `.md`/`.json` mezclados (`01_Templates`, `02_Images`, `03_Icons_PNG`, `03_Icons_UI_SVG`, `05_Fonts`, `07_Skills` con {counts['skills']} Skills `.zip`) listas para subir con `Ctrl+A`. |
| **`{ia_name}`** | `.zip` | Gemini, Claude Projects y ChatGPT | Protocolo narrativo en 4 fases, esquema JSON v3 sin límite de láminas, 3 ejemplos JSON (ejecutivo, estudio GCP y clásico), prompts por herramienta, compilador `render_from_json.py`, linter UX `ux_lint.py` y catálogos con qué es y uso de cada icono (`catalog.json`, `catalogo-iconos-2026.md`, `catalogo-iconos-legacy.md`). |
| **`{mcp_name}`** | `.zip` | Clientes MCP (Claude Desktop/Code, Cursor, Gemini CLI, Copilot) | Servidor MCP Python stdio (`mcp/server.py`, 9 tools incluyendo fuentes oficiales GCP, búsqueda con descripción/uso de iconos 2026, SVG Repo y 216 legacy, y buscador de imágenes), ejemplo `.mcp.json` y catálogos. |
| **`{ms_name}`** | `.zip` | Diseñadores / bancos completos de UI | Colección completa de **{counts['material_symbols_total']:,}+ iconos Material Symbols Outlined (48px SVG)** bajo licencia Apache 2.0 e índice `codepoints`. |
| **`{legacy_name}`** | `.zip` | Solo diagramas heredados | Los {counts['legacy_all']} iconos antiguos de 2 tonos azul (**deprecados desde 2026**) con catálogo descriptivo (`docs/catalogo-iconos-legacy.md`) indicando qué es cada uno y su reemplazo 2026. |

---

## Cómo usar `{aio_name}` en Claude para PowerPoint (sin `.zip`)

1. Descarga **`{aio_name}`** y ábrelo en PowerPoint (o adjúntalo directamente en la conversación de tu plugin de Claude para PowerPoint).
2. Pídele a Claude que genere tu presentación usando los **12 Slide Masters del archivo**, la **paleta del tema**, los **componentes nativos** y los **iconos, Material Symbols vectoriales y fotografías** de las secciones **`Kit: ...`**.
3. Al finalizar, elimina las secciones **`Kit: ...`** del archivo resultante y conserva únicamente tus láminas junto con los créditos en las Notas del orador.

> **Aviso de marca y créditos:** Este repositorio es una plantilla comunitaria independiente y **no es un producto oficial ni cuenta con respaldo de Google LLC**. Conserva las atribuciones descritas en `CREDITS.md` y en las Notas del orador.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera los ZIPs, el PPTX todo-en-uno y RELEASE_NOTES.md para GitHub Releases.")
    parser.add_argument("--version", default="v3.1.0", help="Etiqueta de version (ej. v3.1.0).")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="Directorio destino para los artefactos generados.")
    args = parser.parse_args()
    ver = args.version
    out_dir = Path(args.out_dir)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    counts = repo_asset_counts()
    root_readmes = build_root_readmes(ver, counts)

    all_in_one_path = out_dir / f"gcp-kit-completo-{ver}.pptx"
    all_in_one_meta = build_all_in_one_pptx(all_in_one_path, version=ver)
    print(
        f"Kit PPTX generado: {all_in_one_path.name} "
        f"({all_in_one_meta['slides']} laminas, {all_in_one_meta['size_mb']} MB)"
    )

    bundles: dict[str, list[str]] = {
        f"gcp-pptx-humano-{ver}.zip": [
            "templates/plantilla-gcp-2026.pptx",
            "templates/plantilla-gcp-2026.potx",
            "brand-kit/01-colores.md",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "docs/fuentes-oficiales-gcp.md",
            "docs/guia-usuario.md",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "docs/guia-diagramas-arquitectura.md",
            "docs/catalogo-iconos-2026.md",
            "docs/catalogo-iconos-legacy.md",
            "docs/catalogo-material-symbols.md",
            "docs/catalogo-imagenes.md",
            "docs/guia-captura-imagenes-apis.md",
            "assets/icons/core",
            "assets/icons/category",
            "assets/icons/community",
            "assets/icons/material-symbols/svg",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos",
            "assets/fonts/plus-jakarta-sans",
            "assets/fonts/roboto",
            "assets/fonts/roboto-mono",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-copilot-brand-kit-{ver}.zip": [
            "brand-kit/01-colores.md",
            "brand-kit/manual-de-marca-gcp.pdf",
            "brand-kit/brand-tokens.json",
            "brand-kit/copilot-upload/01_Templates",
            "brand-kit/copilot-upload/02_Images",
            "brand-kit/copilot-upload/03_Icons_PNG",
            "brand-kit/copilot-upload/03_Icons_UI_SVG",
            "brand-kit/copilot-upload/05_Fonts",
            "brand-kit/copilot-upload/07_Skills",
            "assets/fonts/plus-jakarta-sans/LICENSE.txt",
            "assets/fonts/roboto/LICENSE.txt",
            "assets/fonts/roboto-mono/LICENSE.txt",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-ia-pack-gemini-claude-{ver}.zip": [
            "ai/prompt-arquitecto-narrativo.md",
            "ai/instrucciones-sistema.md",
            "ai/esquema-presentacion.json",
            "ai/ejemplo-presentacion.json",
            "ai/ejemplo-estudio-gcp.json",
            "ai/ejemplo-plantilla-ejecutiva.json",
            "ai/prompts",
            "scripts/render_from_json.py",
            "scripts/build_template.py",
            "scripts/pptx_motion.py",
            "scripts/gcp_design.py",
            "scripts/gcp_layouts.py",
            "scripts/svg_icons.py",
            "scripts/ux_lint.py",
            "scripts/inspect_deck.py",
            "scripts/preview_deck.py",
            "scripts/fetch_material_symbols.py",
            "brand-kit/brand-tokens.json",
            "assets/fonts",
            "assets/photos",
            "assets/icons/core",
            "assets/icons/category",
            "assets/icons/community",
            "assets/icons/legacy/cloud_armor",
            "assets/icons/legacy/identity_and_access_management",
            "assets/icons/legacy/key_management_service",
            "assets/icons/legacy/secret_manager",
            "assets/icons/legacy/cloud_monitoring",
            "assets/icons/legacy/cloud_audit_logs",
            "assets/icons/legacy/security_command_center",
            "assets/icons/legacy/identity_aware_proxy",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/svg",
            "assets/icons/material-symbols/material-symbols-outlined.codepoints",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/icons/material-symbols/catalog.json",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "docs/fuentes-oficiales-gcp.md",
            "docs/catalogo-iconos-2026.md",
            "docs/catalogo-iconos-legacy.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-mcp-server-{ver}.zip": [
            "mcp/server.py",
            "mcp/mcp-config.example.json",
            "scripts/fetch_gcp_images.py",
            "docs/mcp-integraciones.md",
            "docs/fuentes-oficiales-gcp.md",
            "docs/catalogo-iconos-2026.md",
            "docs/catalogo-iconos-legacy.md",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "assets/icons/material-symbols/material-symbols-outlined.codepoints",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos/manifest.json",
            "ai/prompt-arquitecto-narrativo.md",
            "ai/ejemplo-presentacion.json",
            "ai/ejemplo-estudio-gcp.json",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-icons-legacy-opcional-{ver}.zip": [
            "assets/icons/legacy",
            "assets/icons/catalog.json",
            "docs/catalogo-iconos-legacy.md",
            "CREDITS.md",
            "LICENSE",
        ],
    }

    bundle_sizes: dict[str, str] = {}
    for name, paths in bundles.items():
        out, total = build_bundle(out_dir, name, paths, root_readmes[name])
        size_mb = out.stat().st_size / (1024 * 1024)
        size_label = f"{size_mb:.2f} MB" if size_mb >= 1.0 else f"{round(out.stat().st_size / 1024, 1)} KB"
        bundle_sizes[name] = size_label
        print(f"Bundle generado: {out.name} ({total} archivos, {size_label})")

    notes_path = out_dir / "RELEASE_NOTES.md"
    notes_text = build_release_notes(ver, counts, all_in_one_meta, bundle_sizes)
    notes_path.write_bytes(notes_text.replace("\r\n", "\n").encode("utf-8"))
    print(f"Notas de Release generadas: {notes_path.name}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
