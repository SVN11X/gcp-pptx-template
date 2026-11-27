#!/usr/bin/env python3
"""Empaqueta los 5 bundles ZIP de Release con un unico README.md raiz autosuficiente en cada paquete."""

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


def build_root_readmes(ver: str) -> dict[str, str]:
    return {
        f"gcp-pptx-humano-{ver}.zip": f"""# Pack PowerPoint Google Cloud (Edición 2026 — {ver})

Paquete completo y autosuficiente para crear presentaciones ejecutivas y técnicas de **Google Cloud (GCP)** en PowerPoint.

## Inicio rápido en 4 pasos

1. **Instala las fuentes ya incluidas:** abre `assets/fonts/roboto/` y `assets/fonts/roboto-mono/`, selecciona todos los `.ttf`, clic derecho -> **Instalar** (no necesitas descargar fuentes externas).
2. **Abre la plantilla principal:** `templates/plantilla-gcp-2026.pptx` (14 diapositivas con metodología *Assertion-Evidence*, mapa mental, alcance/objeciones, anexo Q&A interactivo, kit de diagramación y portada oscura con créditos).
3. **Usa los iconos y fondos vigentes 2026:**
   - `assets/icons/core/` (**19** iconos Core a 4 colores).
   - `assets/icons/category/` (**26** iconos de Categoría a 2 colores).
   - `assets/icons/material-symbols/svg/` (**97** símbolos UI Outlined).
   - `assets/photos/` (**21** imágenes: 4 fondos editoriales, 3 fotos GCP y 14 fotos abiertas).
4. **Guías incluidas:** `brand-kit/manual-de-marca-gcp.pdf`, `docs/guia-usuario.md`, `docs/metodologia-presentaciones-ejecutivas.md`, `docs/guia-diagramas-arquitectura.md`, `docs/catalogo-iconos-2026.md` y `docs/catalogo-imagenes.md`.

> **Aviso de marca y créditos:** Plantilla comunitaria independiente (no oficial de Google LLC). Coloca siempre tu logotipo primero; conserva `CREDITS.md`.
""",
        f"gcp-copilot-brand-kit-{ver}.zip": f"""# Pack Microsoft Copilot Brand Kit — Google Cloud ({ver})

Este paquete contiene **un único `README.md`** (este archivo) y carpetas limpias bajo `brand-kit/copilot-upload/` **sin `.md`, `.txt` ni `.json` mezclados**, listas para seleccionar todo con **`Ctrl+A`** en `https://m365.cloud.microsoft/create/brandkit`.

> **Kit Personal vs. Oficial:** si tu cuenta no pertenece al grupo corporativo de *Brand Managers*, puedes crear, compartir (**Share**) y publicar (**Publish**) tu Brand Kit como **Personal** sin necesitar permisos TI ni PowerShell.

---

## Mapa 1 a 1 con las 8 tarjetas de `Overview` en Copilot Brand Kit

1. **Templates:** borra duplicados previos y sube **solo 1 archivo**:
   `brand-kit/copilot-upload/01_Templates/plantilla-gcp-copilot.pptx`
2. **Images:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/02_Images/` *(**21 imágenes 16:9 < 1.3 MB**: 4 fondos limpios, las 3 fotos GCP `ref-*.jpg` y 14 fotos abiertas)*.
3. **Icons:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/03_Icons_PNG/` *(**45 iconos PNG oficiales GCP 2026**: 19 `core-*` + 26 `category-*`)*.
   *(Opcional para iconos UI genéricos: `brand-kit/copilot-upload/03_Icons_UI_SVG/` incluye **97 iconos Material Symbols SVG** con `fill="#5F6368"` inline).*
4. **Logos (opcional):** sube tu logotipo corporativo en `.png` con fondo transparente (`< 10 MB`). No subas el logotipo aislado de Google Cloud aquí.
5. **Colors:** ingresa manualmente esta paleta en el formulario de **Colors**:
   `#4285F4`, `#1F1F1F`, `#FFFFFF`, `#34A853`, `#FBBC04`, `#EA4335`, `#F2F2F2`, `#474747`, `#E3E3E3`
6. **Fonts:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/05_Fonts/` *(contiene **8 archivos `.ttf` estáticos ya descargados** de `Roboto` y `Roboto Mono`, validados sin tabla `fvar`)*. También puedes usar `Roboto` o `Aptos` integrado en Office.
7. **Brand voice:** copia y pega este bloque en texto plano (sin sintaxis Markdown):

```text
Tono y voz de marca (Google Cloud - Estilo ejecutivo y técnico):
- Personalidad: directa, profesional, útil, precisa y enfocada en resolver problemas reales de negocio y arquitectura.
- Titulares como hallazgos (Assertion-Evidence): cada título declara la conclusión o beneficio concreto en voz activa. Nunca uses títulos genéricos como "Resultados", "Arquitectura", "Costos" o "Agenda".
- Regla de los 5 segundos: alto espacio en blanco y máximo 3 a 5 viñetas cortas (hasta 12 palabras por viñeta).
- Presupuesto de números ancla: máximo 1 a 3 cifras clave por lámina, con comparativa (Antes vs. Después o Meta vs. Real) y veredicto claro. Cálculos detallados, SKUs y supuestos técnicos van únicamente a Notas del orador.
- Terminología oficial: mantén en inglés Google Cloud, BigQuery, Cloud Run, Compute Engine, Vertex AI, Cloud Storage, Google Kubernetes Engine, AlloyDB, Cloud SQL, Pub/Sub y Secret Manager.
- Evita siempre: adjetivos vacíos ("sin fricciones", "revolucionario", "disruptivo") y signos de exclamación.
- Co-branding: coloca el logotipo del cliente primero y conserva atribución final a Google LLC.
```

8. **Plugins -> Skills:** sube una a una las **4 Skills nativas** dentro de `brand-kit/copilot-upload/07_Skills/`:
   - `gcp-executive-decks.zip` *(presentaciones ejecutivas completas de 8 a 14 láminas)*
   - `gcp-architecture-review.zip` *(diagramas con zonas HEX oficiales, flujos izquierda-derecha y 4 pilares de seguridad)*
   - `gcp-finops-business-case.zip` *(casos FinOps/TCO, CUDs, BigQuery FinOps y tablas/barras planas)*
   - `gcp-slide-auditor-qa.zip` *(auditoría 5 segundos y reescritura de presentaciones existentes)*

---

## Activar en PowerPoint y solucionar errores rápidos

1. Pulsa **Publish** arriba a la derecha en tu Brand Kit.
2. En **PowerPoint**, abre **Copilot**, pulsa **`+` -> Select brand** (elige **GCP**) y **`+` -> Choose skills** (activa la Skill que necesites).
3. Si tu interfaz permite importar PDF de marca (`brand-kit/manual-de-marca-gcp.pdf`), súbelo **antes** de ajustar **Colors** y **Brand voice** para no sobrescribirlos.
4. En **Icons**, usa siempre `03_Icons_PNG/` (`45` PNG) para productos GCP; **nunca** subas `VariableFont` en **Fonts** ni sueltes archivos `.md` dentro de carpetas de carga.
5. Licencia de fuentes incluida en `assets/fonts/roboto/LICENSE.txt` y `assets/fonts/roboto-mono/LICENSE.txt`; atribución en `CREDITS.md`.
""",
        f"gcp-ia-pack-gemini-claude-{ver}.zip": f"""# Pack IA para Gemini, Claude y ChatGPT — Presentaciones GCP ({ver})

Este paquete reúne el protocolo narrativo en 4 fases, prompts detallados por plataforma, esquema JSON, catálogos 2026 y el compilador automático `.json -> .pptx`.

## Cómo usarlo en 3 pasos

1. **Carga el contexto en tu modelo de IA:** adjunta `brand-kit/brand-tokens.json`, `assets/icons/catalog.json`, `assets/icons/material-symbols/catalog.json` y `ai/esquema-presentacion.json`.
2. **Usa los prompts listos:** copia el protocolo completo de `ai/prompt-arquitecto-narrativo.md` (o `ai/instrucciones-sistema.md`) y los prompts ampliados en `ai/prompts/claude.md`, `ai/prompts/gemini.md` y `ai/prompts/copilot-powerpoint.md`.
3. **Compila a PowerPoint real (opcional, requiere `python-pptx` y `lxml`):**

```bash
python scripts/render_from_json.py --input ai/ejemplo-presentacion.json --output presentacion.pptx
```

Consulta la guía metodológica en `docs/metodologia-presentaciones-ejecutivas.md`.
""",
        f"gcp-mcp-server-{ver}.zip": f"""# Servidor MCP stdio para Presentaciones Google Cloud ({ver})

Servidor **Model Context Protocol (MCP)** en Python puro (sin dependencias externas) con **8 herramientas** para consultar tokens de marca, catálogo de iconos 2026, 4,304 Material Symbols, fotos con atribución, estructura del esquema JSON y presentación ejemplo.

## Arranque rápido

1. Copia el ejemplo de configuración `mcp/mcp-config.example.json` en tu cliente MCP (Claude Desktop, Claude Code, Cursor, Gemini CLI o Copilot) ajustando la ruta absoluta a `mcp/server.py`.
2. Prueba el servidor localmente por entrada/salida estándar:

```bash
python mcp/server.py
```

3. Consulta la documentación completa de las 8 herramientas y el colector de imágenes (`scripts/fetch_gcp_images.py`) en `docs/mcp-integraciones.md`.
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
            "assets/fonts/roboto",
            "assets/fonts/roboto-mono",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-copilot-brand-kit-{ver}.zip": [
            "brand-kit/manual-de-marca-gcp.pdf",
            "brand-kit/brand-tokens.json",
            "brand-kit/copilot-upload/01_Templates",
            "brand-kit/copilot-upload/02_Images",
            "brand-kit/copilot-upload/03_Icons_PNG",
            "brand-kit/copilot-upload/03_Icons_UI_SVG",
            "brand-kit/copilot-upload/05_Fonts",
            "brand-kit/copilot-upload/07_Skills",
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
