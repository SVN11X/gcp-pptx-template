#!/usr/bin/env python3
"""Empaqueta los 5 bundles ZIP de Release con README raiz de instrucciones para humanos, Copilot, IA, MCP y Legacy."""

from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "dist" / "releases"


def add_path(zf: zipfile.ZipFile, rel_path: str) -> int:
    src = ROOT / rel_path
    if not src.exists():
        raise FileNotFoundError(f"Ruta faltante para bundle de Release: {rel_path}")
    added = 0
    if src.is_file():
        zf.write(src, arcname=Path(rel_path).as_posix())
        return 1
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


def build_root_readmes(ver: str) -> dict[str, str]:
    return {
        f"gcp-pptx-humano-{ver}.zip": f"""# Pack PowerPoint Google Cloud (Edición 2026 — {ver})

Este paquete contiene todo lo necesario para crear presentaciones ejecutivas y técnicas de **Google Cloud (GCP)** directamente en PowerPoint.

## Inicio rápido en 4 pasos

1. **Instala las tipografías:** revisa `assets/fonts/README.md` e instala `Roboto` y `Roboto Mono` (usa los `.ttf` de la carpeta `static/`).
2. **Abre la plantilla principal:** `templates/plantilla-gcp-2026.pptx` (14 diapositivas con metodología *Assertion-Evidence*, mapa mental, hoja de ruta, defensa proactiva, anexo Q&A interactivo y kit de diagramación).
3. **Usa los iconos vigentes 2026:**
   - `assets/icons/core/` (19 iconos Core a 4 colores).
   - `assets/icons/category/` (26 iconos de Categoría a 2 colores).
   - `assets/icons/material-symbols/svg/` (97 símbolos UI Outlined).
4. **Consulta las guías incluidas:**
   - `brand-kit/manual-de-marca-gcp.pdf` (resumen visual en 2 páginas A4).
   - `docs/guia-usuario.md` y `docs/metodologia-presentaciones-ejecutivas.md`.
   - `docs/guia-diagramas-arquitectura.md`, `docs/catalogo-iconos-2026.md` y `docs/catalogo-imagenes.md`.

> **Aviso de marca y créditos:** Plantilla comunitaria independiente (no oficial de Google LLC). Coloca siempre tu logotipo primero; conserva la atribución descrita en `CREDITS.md`.
""",
        f"gcp-copilot-brand-kit-{ver}.zip": f"""# Pack Microsoft Copilot Brand Kit — Google Cloud ({ver})

Este ZIP ya trae las subcarpetas limpias bajo `brand-kit/copilot-upload/` (sin `.md` ni `.json` dentro) listas para seleccionar con **`Ctrl+A`** sin que falle la carga manual en `https://m365.cloud.microsoft/create/brandkit`.

> **Kit Personal vs. Oficial:** si tu cuenta no pertenece al grupo corporativo de *Brand Managers*, puedes crear, compartir (**Share**) y publicar (**Publish**) tu Brand Kit como **Personal** sin necesitar permisos de administrador TI ni PowerShell.

## Mapa 1 a 1 con las 8 tarjetas de `Overview` en Copilot Brand Kit

1. **Templates:** borra duplicados previos y sube **solo 1 archivo**:
   `brand-kit/copilot-upload/01_Templates/plantilla-gcp-copilot.pptx`
2. **Images:** selecciona todo con `Ctrl+A` dentro de:
   `brand-kit/copilot-upload/02_Images/` *(10 fondos 16:9 < 1.3 MB)*.
3. **Icons:** selecciona todo con `Ctrl+A` dentro de:
   `brand-kit/copilot-upload/03_Icons_PNG/` *(18 PNG oficiales GCP 2026)*.
   *(Opcional: `brand-kit/copilot-upload/03_Icons_UI_SVG/` trae 20 iconos Material Symbols SVG ligeros con `fill="#5F6368"` inline).*
4. **Logos (opcional):** sube tu logotipo corporativo en `.png` con fondo transparente (< 10 MB). No agregues el símbolo aislado de Google Cloud aquí.
5. **Colors:** ingresa manualmente esta paleta base en el formulario de Copilot:
   `#4285F4`, `#1F1F1F`, `#FFFFFF`, `#34A853`, `#FBBC04`, `#EA4335`, `#F2F2F2`, `#474747`, `#E3E3E3`
6. **Fonts:** elige `Roboto` o `Aptos` integrado en Office. Si subes archivos manuales desde Google Fonts, usa **únicamente** los `.ttf` de la subcarpeta `static/` (`Roboto-Regular.ttf`, `Roboto-Medium.ttf`, `Roboto-Bold.ttf`); **nunca** subas `Roboto-VariableFont_wdth,wght.ttf`.
7. **Brand voice:** pega este bloque en texto plano (sin sintaxis Markdown):

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 viñetas cortas (hasta 12 palabras).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después) y veredicto claro. Cálculos crudos y SKUs van solo a Notas del orador.
- Terminología oficial: mantén en inglés Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub y Secret Manager.
- Evita siempre: adjetivos vacíos ("sin fricciones", "revolucionario", "disruptivo") y signos de exclamación.
```

8. **Plugins -> Skills:** sube:
   `brand-kit/copilot-upload/07_Skills/gcp-executive-decks.zip` *(o `SKILL.md` en la misma carpeta)*.

## Activar en PowerPoint

1. Haz clic en **Publish** (esquina superior derecha del Brand Kit).
2. En **PowerPoint**, abre el panel de **Copilot**, pulsa **`+` -> Select brand** y elige tu kit **GCP**.
3. Pulsa **`+` -> Choose skills** y activa **`gcp-executive-decks`**.

Consulta la guía completa y resolución de errores en `brand-kit/guia-integracion-copilot-brand-kit.md` y el manual visual en `brand-kit/manual-de-marca-gcp.pdf`.
""",
        f"gcp-ia-pack-gemini-claude-{ver}.zip": f"""# Pack IA para Gemini, Claude y ChatGPT — Presentaciones GCP ({ver})

Este paquete reúne prompts, esquema JSON, catálogos 2026 y el compilador automático `.json -> .pptx`.

## Cómo usarlo en 3 pasos

1. **Carga el contexto en tu modelo de IA:** adjunta `brand-kit/brand-tokens.json`, `assets/icons/catalog.json`, `assets/icons/material-symbols/catalog.json` y `ai/esquema-presentacion.json`.
2. **Usa el prompt en 4 fases:** copia `ai/prompt-arquitecto-narrativo.md` (o `ai/instrucciones-sistema.md`) y sigue el flujo: Diagnóstico -> Plano narrativo con tu aprobación -> JSON final -> Auditoría QA.
3. **Compila a PowerPoint real (opcional, requiere `python-pptx` y `lxml`):**

```bash
python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output presentacion.pptx
```

Revisa más detalles y prompts auxiliares en `ai/README.md` y `docs/metodologia-presentaciones-ejecutivas.md`.
""",
        f"gcp-mcp-server-{ver}.zip": f"""# Servidor MCP stdio para Presentaciones Google Cloud ({ver})

Servidor **Model Context Protocol (MCP)** en Python puro (sin dependencias externas) con **8 herramientas** para consultar tokens de marca, catálogo de iconos 2026, 4,304 Material Symbols, fotos con atribución, estructura del esquema JSON y presentación ejemplo.

## Arranque rápido

1. Copia el ejemplo de configuración `mcp/mcp-config.example.json` en tu cliente MCP (Claude Desktop, Claude Code, Cursor, Gemini CLI o Copilot) ajustando la ruta absoluta a `mcp/server.py`.
2. Prueba el servidor localmente por entrada/salida estándar:

```bash
python mcp/server.py
```

3. Consulta la documentación completa de las 8 herramientas y el colector de imágenes (`scripts/fetch_gcp_images.py`) en `mcp/README.md` y `docs/mcp-integraciones.md`.
""",
        f"gcp-icons-legacy-opcional-{ver}.zip": f"""# Iconos Legacy de Google Cloud — Respaldo Opcional ({ver})

> **Aviso importante (Política 2026):** los **216 iconos azules de 2 tonos** incluidos en `assets/icons/legacy/` están **deprecados desde 2026**. Úsalos únicamente para mantener diagramas antiguos existentes.

## Qué usar para presentaciones nuevas

Descarga los paquetes principales del Release **{ver}**:
- `gcp-pptx-humano-{ver}.zip` (usuarios de PowerPoint) o `gcp-copilot-brand-kit-{ver}.zip` (Microsoft Copilot), que incluyen los **19 iconos Core a 4 colores** y los **26 iconos de Categoría a 2 colores**.

Consulta licencias y atribución en `CREDITS.md` y `LICENSE`.
""",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera los ZIPs de distribucion para GitHub Releases.")
    parser.add_argument("--version", default="v1.0.0", help="Etiqueta de version (ej. v1.0.0).")
    parser.add_argument("--out-dir", default=str(OUT_DIR), help="Directorio destino para los ZIPs generados.")
    args = parser.parse_args()
    ver = args.version
    out_dir = Path(args.out_dir)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    root_readmes = build_root_readmes(ver)

    bundles: dict[str, list[str]] = {
        f"gcp-pptx-humano-{ver}.zip": [
            "templates/plantilla-gcp-2026.pptx",
            "templates/README.md",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "docs/guia-usuario.md",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "docs/guia-diagramas-arquitectura.md",
            "docs/catalogo-iconos-2026.md",
            "docs/catalogo-material-symbols.md",
            "docs/catalogo-imagenes.md",
            "docs/guia-captura-imagenes-apis.md",
            "assets/icons/core",
            "assets/icons/category",
            "assets/icons/material-symbols/svg",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos",
            "assets/fonts/README.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-copilot-brand-kit-{ver}.zip": [
            "templates/plantilla-gcp-copilot.pptx",
            "templates/plantilla-gcp-copilot.potx",
            "brand-kit/README.md",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "brand-kit/manual-de-marca-gcp.md",
            "brand-kit/guia-integracion-copilot-brand-kit.md",
            "brand-kit/01-colores.md",
            "brand-kit/02-tipografias.md",
            "brand-kit/03-logotipos.md",
            "brand-kit/04-estilo-visual-iconos.md",
            "brand-kit/05-voz-y-terminologia.md",
            "brand-kit/06-notas-del-orador.md",
            "brand-kit/brand-tokens.json",
            "brand-kit/copilot-skill",
            "brand-kit/copilot-upload",
            "assets/photos/bg-portada-clara-arquitectura.png",
            "assets/photos/bg-gradiente-azul-material.png",
            "assets/photos/bg-infraestructura-cloud-limpia.png",
            "assets/photos/bg-portada-oscura-geometrica.png",
            "assets/fonts/README.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-ia-pack-gemini-claude-{ver}.zip": [
            "ai/README.md",
            "ai/prompt-arquitecto-narrativo.md",
            "ai/instrucciones-sistema.md",
            "ai/esquema-presentacion.json",
            "ai/ejemplo-presentacion.json",
            "ai/prompts",
            "scripts/render_from_json.py",
            "scripts/build_template.py",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-mcp-server-{ver}.zip": [
            "mcp/README.md",
            "mcp/server.py",
            "mcp/mcp-config.example.json",
            "scripts/fetch_gcp_images.py",
            "docs/mcp-integraciones.md",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "assets/icons/material-symbols/material-symbols-outlined.codepoints",
            "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
            "assets/photos/manifest.json",
            "ai/prompt-arquitecto-narrativo.md",
            "ai/ejemplo-presentacion.json",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-icons-legacy-opcional-{ver}.zip": [
            "assets/icons/legacy",
            "CREDITS.md",
            "LICENSE",
        ],
    }

    for name, paths in bundles.items():
        out, total = build_bundle(out_dir, name, paths, root_readmes[name])
        size_kb = round(out.stat().st_size / 1024, 1)
        print(f"Bundle generado: {out.name} ({total} archivos, {size_kb} KB)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
