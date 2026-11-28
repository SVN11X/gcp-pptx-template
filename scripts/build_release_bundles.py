#!/usr/bin/env python3
"""Empaqueta los bundles ZIP de Release con un unico README.md raiz autosuficiente en cada paquete."""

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

1. **Instala las fuentes ya incluidas:** abre `assets/fonts/roboto/` y `assets/fonts/roboto-mono/`, selecciona todos los `.ttf`, clic derecho -> **Instalar**.
2. **Abre la plantilla maestra unificada:** `templates/plantilla-gcp-2026.pptx` (20 arquetipos modulares reutilizables de base —**20 láminas NO es un límite estricto**—: adáptala desde 6 hasta 40+ diapositivas para propuestas, estudio/aprendizaje GCP o temas abiertos, con capítulos, subsecciones, secciones nativas, *Morph*, animaciones, `ÍNDICE` Q&A, `R1..Rn` y `GLOSARIO`).
3. **Usa los iconos, símbolos y fotos con guía de uso ("Cuándo usar"):**
   - `assets/icons/core/` (**19** iconos Core a 4 colores).
   - `assets/icons/category/` (**26** iconos de Categoría a 2 colores).
   - `assets/icons/material-symbols/svg/` (**132** símbolos UI Outlined curados; para la colección completa de 4,304 descarga `gcp-material-symbols-completo-{ver}.zip`).
   - `assets/photos/` (**34** imágenes 16:9 con columna *Cuándo usar* en `docs/catalogo-imagenes.md`).
4. **Guías incluidas:** `brand-kit/manual-de-marca-gcp.pdf`, `brand-kit/01-colores.md`, `docs/fuentes-oficiales-gcp.md` (documentación, precios/calculadora, aprendizaje/certificaciones, arquitectura y SLAs), `docs/guia-usuario.md`, `docs/metodologia-presentaciones-ejecutivas.md`, `docs/guia-diagramas-arquitectura.md`, `docs/catalogo-iconos-2026.md`, `docs/catalogo-material-symbols.md` y `docs/catalogo-imagenes.md`.

## Paleta oficial de colores (`Color name` y `Código HEX`)

Los 12 colores oficiales del tema XML (`brand-kit/01-colores.md`, sin cambios respecto a versiones previas) son:

| Color name | Código HEX | Referencia y uso en presentaciones GCP |
| :--- | :--- | :--- |
| `Fondo claro 1` | `#FFFFFF` | Blanco puro (base principal de diapositivas y diagramas) |
| `Texto oscuro 1` | `#1F1F1F` | Carbón Google (títulos principales y portadas oscuras) |
| `Fondo claro 2` | `#F2F2F2` | Gris nube suave (tarjetas, glosario y fondos secundarios) |
| `Texto oscuro 2` | `#474747` | Gris medio (subtítulos, cuerpo de texto y pies de página) |
| `Acento 1 (Primario)` | `#4285F4` | Google Cloud Blue (arquitectura principal, botones y serie 1) |
| `Acento 2 (Éxito / Datos)` | `#34A853` | Google Cloud Green (ahorro FinOps, SLA cumplido y serie 2) |
| `Acento 3 (Alerta / Foco)` | `#FBBC04` | Google Cloud Yellow (alertas, pilotos y fases en curso) |
| `Acento 4 (Crítico)` | `#EA4335` | Google Cloud Red (riesgos, incidentes y cuellos de botella) |
| `Acento 5 (Neutro UI)` | `#E3E3E3` | Gris borde (líneas divisorias y bordes de tablas) |
| `Acento 6 (Soporte)` | `#757575` | Gris técnico (ejes de gráficos, anotaciones y metadatos) |
| `Hipervínculo` | `#1A73E8` | Azul enlace (enlaces a documentación o consola) |
| `Hipervínculo visitado` | `#5F6368` | Gris oscuro (referencias secundarias) |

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
   *(Plantilla maestra unificada con 20 arquetipos base —**20 diapositivas NO es una regla estricta ni un tope máximo**—: puedes generar decks de 6, 15, 24 o 40+ láminas para estudio GCP, arquitectura, propuestas o temas abiertos, con capítulos, subsecciones, *Morph*, animaciones, `ÍNDICE` Q&A, `R1..Rn` y `GLOSARIO`).*
2. **Images:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/02_Images/` *(**34 imágenes 16:9**: 4 fondos editoriales, las 3 fotos GCP `ref-*.jpg` y 27 fotos abiertas de centros de datos verdes/solar/eólico, TPUs, mapas globales, modelos cloud IaaS/PaaS/SaaS, fibra óptica, racks e ingeniería)*.
3. **Icons:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/03_Icons_PNG/` *(**45 iconos PNG oficiales GCP 2026**: 19 `core-*` + 26 `category-*`)*.
   *(Opcional UI: `brand-kit/copilot-upload/03_Icons_UI_SVG/` trae **132 Material Symbols UI SVG** curados con `fill="#5F6368"` inline; para los 4,300+ SVG completos sin rebasar el tope de 4,000 activos de Copilot, descarga `gcp-material-symbols-completo-{ver}.zip` del Release).*
4. **Logos (opcional):** súbelo únicamente si tu presentación requiere logotipo corporativo/cliente; de lo contrario déjalo vacío. No subas el logotipo aislado de Google Cloud aquí.
5. **Colors:** ingresa manualmente cada **`Color name`** y **`Hex code`** en el formulario de **Colors** (referencia completa también en `brand-kit/01-colores.md`; los 12 colores asignados no cambian). Los primeros 9 cubren toda la paleta base/UI de diapositivas y los 3 últimos completan los 12 espacios XML de PowerPoint:

| Color name | Código HEX | Referencia y uso en presentaciones GCP |
| :--- | :--- | :--- |
| `Fondo claro 1` | `#FFFFFF` | Blanco puro (base principal de diapositivas y diagramas) |
| `Texto oscuro 1` | `#1F1F1F` | Carbón Google (títulos principales y portadas oscuras) |
| `Fondo claro 2` | `#F2F2F2` | Gris nube suave (tarjetas, glosario y fondos secundarios) |
| `Texto oscuro 2` | `#474747` | Gris medio (subtítulos, cuerpo de texto y pies de página) |
| `Acento 1 (Primario)` | `#4285F4` | Google Cloud Blue (arquitectura principal, botones y serie 1) |
| `Acento 2 (Éxito / Datos)` | `#34A853` | Google Cloud Green (ahorro FinOps, SLA cumplido y serie 2) |
| `Acento 3 (Alerta / Foco)` | `#FBBC04` | Google Cloud Yellow (alertas, pilotos y fases en curso) |
| `Acento 4 (Crítico)` | `#EA4335` | Google Cloud Red (riesgos, incidentes y cuellos de botella) |
| `Acento 5 (Neutro UI)` | `#E3E3E3` | Gris borde (líneas divisorias y bordes de tablas) |
| `Acento 6 (Soporte)` | `#757575` | Gris técnico (ejes de gráficos, anotaciones y metadatos) |
| `Hipervínculo` | `#1A73E8` | Azul enlace (enlaces a documentación o consola) |
| `Hipervínculo visitado` | `#5F6368` | Gris oscuro (referencias secundarias) |

6. **Fonts:** selecciona todo con **`Ctrl+A`** dentro de:
   `brand-kit/copilot-upload/05_Fonts/` *(**8 archivos `.ttf` estáticos ya descargados** de `Roboto` y `Roboto Mono`, validados sin tabla `fvar`)*. También puedes usar `Roboto` o `Aptos` integrado en Office.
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
- Extensión flexible (20 láminas NO es límite): adapta libremente la cantidad de diapositivas (6 a 40+) para propuestas, aprendizaje/estudio GCP, certificaciones o temas abiertos definidos por el usuario.
- Legibilidad proyectada y contraste: cuerpo mínimo 14 pt (tarjetas 16-20 pt, portada 30-34 pt, pie 10 pt sin pie en portada). Prohibido texto amarillo #FBBC04 sobre blanco #FFFFFF o tarjetas negras en series iguales. Título en español + nombre oficial inglés en subtítulo, navegación minimalista sin etiquetas con borde azul y diagramas visuales (1 tema por lámina).
- Evita siempre: adjetivos vacíos ("sin fricciones", "revolucionario", "disruptivo") y signos de exclamación.
```

8. **Plugins -> Skills:** sube una a una las **6 Skills nativas** dentro de `brand-kit/copilot-upload/07_Skills/`:
   - `gcp-executive-decks.zip` *(decks ejecutivos o técnicos escalables sin límite de 20 láminas + `R1..Rn` + Glosario, preguntando primero si lleva organización)*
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
4. En **Icons**, usa `03_Icons_PNG/` (`45` PNG); en **Fonts**, nunca subas `VariableFont`. Consulta licencias en `CREDITS.md` y `assets/fonts/*/LICENSE.txt`.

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

Servidor **Model Context Protocol (MCP)** en Python puro (sin dependencias externas) con **9 herramientas** para consultar tokens de marca, catálogo de iconos 2026, 4,304 Material Symbols, fotos con campo *Cuándo usar*, fuentes oficiales de Google Cloud (`get_official_gcp_resources`), esquema JSON y presentación ejemplo.

## Arranque rápido

1. Copia el ejemplo de configuración `mcp/mcp-config.example.json` en tu cliente MCP (Claude Desktop, Claude Code, Cursor, Gemini CLI o Copilot) ajustando la ruta absoluta a `mcp/server.py`.
2. Prueba el servidor localmente:

```bash
python mcp/server.py
```

3. Consulta la documentación completa de las 9 herramientas y el colector de imágenes (`scripts/fetch_gcp_images.py`) en `docs/mcp-integraciones.md`.
""",
        f"gcp-icons-legacy-opcional-{ver}.zip": f"""# Iconos Legacy de Google Cloud — Respaldo Opcional ({ver})

> **Aviso importante (Política 2026):** los **216 iconos azules de 2 tonos** incluidos en `assets/icons/legacy/` están **deprecados desde 2026**. Úsalos únicamente para mantener diagramas antiguos existentes (incluye iconos históricos individuales como `tensorflow_enterprise` o `transfer_appliance`).

## Qué usar para presentaciones nuevas

Descarga los paquetes principales del Release **{ver}**:
- `gcp-pptx-humano-{ver}.zip` o `gcp-copilot-brand-kit-{ver}.zip`, con los **19 iconos Core a 4 colores**, **26 iconos de Categoría a 2 colores** y las equivalencias 2026 documentadas en `gcp-visual-assets-guide`.
""",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera los ZIPs de distribucion para GitHub Releases.")
    parser.add_argument("--version", default="v2.3.0", help="Etiqueta de version (ej. v2.3.0).")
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
            "templates/plantilla-gcp-2026.potx",
            "brand-kit/01-colores.md",
            "brand-kit/manual-de-marca-gcp.html",
            "brand-kit/manual-de-marca-gcp.pdf",
            "docs/fuentes-oficiales-gcp.md",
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
            "brand-kit/01-colores.md",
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
            "ai/ejemplo-estudio-gcp.json",
            "ai/prompts",
            "scripts/render_from_json.py",
            "scripts/build_template.py",
            "scripts/pptx_motion.py",
            "brand-kit/brand-tokens.json",
            "assets/icons/catalog.json",
            "assets/icons/material-symbols/catalog.json",
            "docs/metodologia-presentaciones-ejecutivas.md",
            "docs/fuentes-oficiales-gcp.md",
            "CREDITS.md",
            "LICENSE",
        ],
        f"gcp-mcp-server-{ver}.zip": [
            "mcp/server.py",
            "mcp/mcp-config.example.json",
            "scripts/fetch_gcp_images.py",
            "docs/mcp-integraciones.md",
            "docs/fuentes-oficiales-gcp.md",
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
