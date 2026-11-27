#!/usr/bin/env python3
"""Extrae selectivamente Material Symbols Outlined 48px, codepoints y licencia desde el ZIP oficial."""

from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MS_DIR = ROOT / "assets" / "icons" / "material-symbols"
SVG_DIR = MS_DIR / "svg"
COPILOT_ICONS_DIR = ROOT / "brand-kit" / "copilot-upload" / "04_Iconos"

ZIP_PREFIX = "material-design-icons-master"
CODEPOINTS_MEMBER = f"{ZIP_PREFIX}/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"
LICENSE_MEMBER = f"{ZIP_PREFIX}/LICENSE"

CURATED_ICONS: list[tuple[str, str, str]] = [
    # Actores y usuarios (6)
    ("person", "Actores y usuarios", "Usuario individual, cliente final o consumidor de aplicación"),
    ("group", "Actores y usuarios", "Equipo técnico, área de negocio o múltiples usuarios"),
    ("manage_accounts", "Actores y usuarios", "Administración de identidades, perfiles y permisos"),
    ("admin_panel_settings", "Actores y usuarios", "Administrador de plataforma o gobierno de Organización"),
    ("support_agent", "Actores y usuarios", "Mesa de ayuda, SRE o soporte operativo"),
    ("engineering", "Actores y usuarios", "Equipo de ingeniería, DevOps o arquitectura"),
    # Dispositivos y conectividad (8)
    ("laptop_mac", "Dispositivos y conectividad", "Estación de trabajo, navegador o desarrollador"),
    ("smartphone", "Dispositivos y conectividad", "Aplicación móvil iOS/Android"),
    ("devices", "Dispositivos y conectividad", "Clientes multidispositivo web y móviles"),
    ("dns", "Dispositivos y conectividad", "Servidores físicos, on-premises o resolución DNS"),
    ("router", "Dispositivos y conectividad", "Enrutamiento de red, Cloud Router o gateway"),
    ("hub", "Dispositivos y conectividad", "Topología hub-and-spoke, interconexión o malla"),
    ("terminal", "Dispositivos y conectividad", "CLI gcloud, Cloud Shell o automatización"),
    ("language", "Dispositivos y conectividad", "Tráfico público de Internet o alcance global"),
    # Seguridad y gobernanza (7)
    ("lock", "Seguridad y gobernanza", "Cifrado en tránsito/reposo, HTTPS o acceso restringido"),
    ("shield", "Seguridad y gobernanza", "Protección perimetral, WAF o defensa de cargas"),
    ("verified_user", "Seguridad y gobernanza", "Identidad verificada, cumplimiento y auditoría"),
    ("key", "Seguridad y gobernanza", "Llaves de cifrado, CMEK o rotación de credenciales"),
    ("vpn_key", "Seguridad y gobernanza", "Túnel VPN, autenticación o credenciales de servicio"),
    ("security", "Seguridad y gobernanza", "Postura general de seguridad y gobierno"),
    ("policy", "Seguridad y gobernanza", "Políticas organizacionales, cumplimiento y normativas"),
    # Infraestructura, datos e IA (12)
    ("cloud", "Infraestructura, datos e IA", "Nube externa, entorno híbrido o SaaS de terceros"),
    ("cloud_upload", "Infraestructura, datos e IA", "Ingesta, carga de archivos o migración hacia la nube"),
    ("cloud_download", "Infraestructura, datos e IA", "Descarga, distribución de contenido o respaldo"),
    ("storage", "Infraestructura, datos e IA", "Almacenamiento genérico, volúmenes o archivos locales"),
    ("database", "Infraestructura, datos e IA", "Base de datos externa o origen transaccional"),
    ("api", "Infraestructura, datos e IA", "Interfaz REST/gRPC, webhooks o contratos de servicio"),
    ("code", "Infraestructura, datos e IA", "Código fuente, IaC Terraform o lógica de aplicación"),
    ("deployed_code", "Infraestructura, datos e IA", "Contenedor, artefacto empaquetado o despliegue"),
    ("auto_awesome", "Infraestructura, datos e IA", "Capacidades de IA generativa o automatización inteligente"),
    ("memory", "Infraestructura, datos e IA", "Cómputo, GPU/TPU o procesamiento en memoria"),
    ("schema", "Infraestructura, datos e IA", "Modelo de datos, pipeline o esquema analítico"),
    ("account_tree", "Infraestructura, datos e IA", "Jerarquía Organización -> Carpeta -> Proyecto o DAG"),
    # Métricas, FinOps y planificación (9)
    ("monitoring", "Métricas, FinOps y planificación", "Telemetría, métricas operativas o paneles"),
    ("analytics", "Métricas, FinOps y planificación", "Indicadores de negocio, KPIs o reportes ejecutivos"),
    ("attach_money", "Métricas, FinOps y planificación", "Costos mensuales, presupuesto o facturación"),
    ("savings", "Métricas, FinOps y planificación", "Ahorro FinOps, CUDs y optimización de gasto"),
    ("schedule", "Métricas, FinOps y planificación", "Latencia, tiempos de ejecución o ventanas de mantenimiento"),
    ("speed", "Métricas, FinOps y planificación", "Rendimiento, SLA o capacidad de respuesta"),
    ("trending_up", "Métricas, FinOps y planificación", "Crecimiento, escalabilidad o mejora de métricas"),
    ("timeline", "Métricas, FinOps y planificación", "Hoja de ruta, hitos secuenciales o fases"),
    ("checklist", "Métricas, FinOps y planificación", "Entregables, criterios de aceptación o próximos pasos"),
    # Alertas, estados y conectores (10)
    ("warning", "Alertas, estados y conectores", "Advertencia técnica, riesgo medio o punto de atención"),
    ("error", "Alertas, estados y conectores", "Fallo, cuello de botella o bloqueo crítico"),
    ("check_circle", "Alertas, estados y conectores", "Control cumplido, validación exitosa o estado saludable"),
    ("info", "Alertas, estados y conectores", "Nota aclaratoria o metadato informativo"),
    ("notifications", "Alertas, estados y conectores", "Alertas, incidentes o eventos operativos"),
    ("arrow_forward", "Alertas, estados y conectores", "Dirección principal de flujo izquierda a derecha"),
    ("sync", "Alertas, estados y conectores", "Replicación continua o sincronización bidireccional"),
    ("swap_horiz", "Alertas, estados y conectores", "Integración o intercambio de datos entre sistemas"),
    ("bolt", "Alertas, estados y conectores", "Procesamiento en tiempo real o baja latencia"),
    ("rocket_launch", "Alertas, estados y conectores", "Paso a producción, lanzamiento o fase de adopción"),
]

COPILOT_UI_ICONS = [
    "person",
    "group",
    "devices",
    "lock",
    "shield",
    "schedule",
    "warning",
    "check_circle",
    "arrow_forward",
    "attach_money",
    "dns",
    "cloud",
]


def member_svg_path(icon_name: str) -> str:
    return f"{ZIP_PREFIX}/symbols/web/{icon_name}/materialsymbolsoutlined/{icon_name}_48px.svg"


def extract_svg(archive: zipfile.ZipFile, icon_name: str, out_dir: Path) -> Path:
    member = member_svg_path(icon_name)
    try:
        data = archive.read(member)
    except KeyError as exc:
        raise FileNotFoundError(f"No se encontro {member} dentro del ZIP oficial.") from exc
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{icon_name}.svg"
    target.write_bytes(data)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extrae selectivamente Material Symbols Outlined (48px SVG), codepoints y licencia Apache 2.0."
    )
    parser.add_argument(
        "--zip",
        type=Path,
        required=True,
        help="Ruta al archivo material-design-icons-master.zip.",
    )
    parser.add_argument(
        "--icons",
        nargs="*",
        default=[],
        help="Nombres adicionales de Material Symbols a extraer bajo demanda hacia svg/.",
    )
    args = parser.parse_args()

    zip_path: Path = args.zip
    if not zip_path.exists():
        raise FileNotFoundError(f"No existe el archivo ZIP: {zip_path}")

    MS_DIR.mkdir(parents=True, exist_ok=True)
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as archive:
        if args.icons:
            for extra in args.icons:
                out = extract_svg(archive, extra, SVG_DIR)
                print(f"Extraido bajo demanda: {out.relative_to(ROOT)}")
            return 0

        # Limpiar SVGs previos curados para mantener lista determinista
        for old_svg in SVG_DIR.glob("*.svg"):
            old_svg.unlink()

        bundled: list[dict[str, str]] = []
        for icon_id, domain, usage_es in CURATED_ICONS:
            out_svg = extract_svg(archive, icon_id, SVG_DIR)
            bundled.append(
                {
                    "id": icon_id,
                    "domain": domain,
                    "usage_es": usage_es,
                    "svg": out_svg.relative_to(ROOT).as_posix(),
                }
            )

        codepoints_bytes = archive.read(CODEPOINTS_MEMBER)
        codepoints_path = MS_DIR / "material-symbols-outlined.codepoints"
        codepoints_path.write_bytes(codepoints_bytes)
        total_symbols = len(
            [line for line in codepoints_bytes.decode("utf-8").splitlines() if line.strip()]
        )

        license_bytes = archive.read(LICENSE_MEMBER)
        license_path = MS_DIR / "LICENSE-APACHE-2.0.txt"
        license_path.write_bytes(license_bytes)

    # Copiar los 12 iconos UI más usados a brand-kit/copilot-upload/04_Iconos/
    COPILOT_ICONS_DIR.mkdir(parents=True, exist_ok=True)
    for old_ms in COPILOT_ICONS_DIR.glob("ms-*.svg"):
        old_ms.unlink()
    for icon_id in COPILOT_UI_ICONS:
        shutil.copy2(SVG_DIR / f"{icon_id}.svg", COPILOT_ICONS_DIR / f"ms-{icon_id}.svg")

    catalog = {
        "schema_version": "1.0.0",
        "source": "google/material-design-icons (Material Symbols Outlined 48px)",
        "source_url": "https://github.com/google/material-design-icons",
        "browse_url": "https://fonts.google.com/icons",
        "license": "Apache-2.0",
        "license_file": "assets/icons/material-symbols/LICENSE-APACHE-2.0.txt",
        "codepoints_file": "assets/icons/material-symbols/material-symbols-outlined.codepoints",
        "total_available_symbols": total_symbols,
        "policy": {
            "current_set": "Material Symbols Outlined (vigente, abril 2022+)",
            "legacy_set": "Material Icons clásico (deprecado / sin actualizaciones nuevas)",
            "usage_rule": "Usar exclusivamente para actores, dispositivos, seguridad genérica, alertas y flujos; nunca reemplaza un icono oficial de producto Google Cloud."
        },
        "bundled_icons": bundled,
    }
    catalog_path = MS_DIR / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        f"Material Symbols importados: bundled_svg={len(bundled)}, "
        f"copilot_ms_svg={len(COPILOT_UI_ICONS)}, total_codepoints={total_symbols}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
