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

ZIP_PREFIX = "material-design-icons-master"
CODEPOINTS_MEMBER = f"{ZIP_PREFIX}/variablefont/MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].codepoints"
LICENSE_MEMBER = f"{ZIP_PREFIX}/LICENSE"

CURATED_ICONS: list[tuple[str, str, str]] = [
    # Actores, negocio y organización (10)
    ("person", "Actores y negocio", "Usuario individual, cliente final o consumidor de aplicación"),
    ("group", "Actores y negocio", "Equipo técnico, área de negocio o múltiples usuarios"),
    ("manage_accounts", "Actores y negocio", "Administración de identidades, perfiles y permisos"),
    ("admin_panel_settings", "Actores y negocio", "Administrador de plataforma o gobierno de Organización"),
    ("support_agent", "Actores y negocio", "Mesa de ayuda, SRE o soporte operativo"),
    ("engineering", "Actores y negocio", "Equipo de ingeniería, DevOps o arquitectura"),
    ("handshake", "Actores y negocio", "Acuerdo ejecutivo, alianza comercial o cierre de proyecto"),
    ("corporate_fare", "Actores y negocio", "Organización, sede corporativa o unidad de negocio"),
    ("domain", "Actores y negocio", "Dominio empresarial, sucursal o entorno corporativo"),
    ("workspace_premium", "Actores y negocio", "SLA garantizado, certificación o estándar de calidad"),
    # Dispositivos, red y conectividad (12)
    ("laptop_mac", "Dispositivos y conectividad", "Estación de trabajo, navegador o desarrollador"),
    ("smartphone", "Dispositivos y conectividad", "Aplicación móvil iOS/Android"),
    ("devices", "Dispositivos y conectividad", "Clientes multidispositivo web y móviles"),
    ("dns", "Dispositivos y conectividad", "Servidores físicos, on-premises o resolución DNS"),
    ("router", "Dispositivos y conectividad", "Enrutamiento de red, Cloud Router o gateway"),
    ("hub", "Dispositivos y conectividad", "Topología hub-and-spoke, interconexión o malla"),
    ("lan", "Dispositivos y conectividad", "Red local, subredes VPC o segmentación interna"),
    ("public", "Dispositivos y conectividad", "Cobertura global, multi-región o usuarios en Internet"),
    ("terminal", "Dispositivos y conectividad", "CLI gcloud, Cloud Shell o automatización"),
    ("language", "Dispositivos y conectividad", "Tráfico público HTTP(S) o alcance internacional"),
    ("webhook", "Dispositivos y conectividad", "Eventos en tiempo real, callbacks e integraciones"),
    ("integration_instructions", "Dispositivos y conectividad", "Documentación técnica, SDK o guías de integración"),
    # Seguridad, cumplimiento y gobernanza (11)
    ("lock", "Seguridad y gobernanza", "Cifrado en tránsito/reposo, HTTPS o acceso restringido"),
    ("shield", "Seguridad y gobernanza", "Protección perimetral, WAF o defensa de cargas"),
    ("verified_user", "Seguridad y gobernanza", "Identidad verificada, cumplimiento y auditoría"),
    ("verified", "Seguridad y gobernanza", "Control validado, requisito aprobado o verificación formal"),
    ("key", "Seguridad y gobernanza", "Llaves de cifrado, CMEK o rotación de credenciales"),
    ("vpn_key", "Seguridad y gobernanza", "Túnel VPN, autenticación o credenciales de servicio"),
    ("token", "Seguridad y gobernanza", "Tokens OAuth/OIDC, Workload Identity o llaves API"),
    ("security", "Seguridad y gobernanza", "Postura general de seguridad y gobierno"),
    ("policy", "Seguridad y gobernanza", "Políticas organizacionales, cumplimiento y normativas"),
    ("gavel", "Seguridad y gobernanza", "Cumplimiento legal, auditoría regulatoria o gobernanza"),
    ("rule", "Seguridad y gobernanza", "Reglas de firewall, políticas IAM o validaciones"),
    # Infraestructura, arquitectura, datos e IA (23)
    ("architecture", "Arquitectura, datos e IA", "Diseño de arquitectura de solución y planos técnicos"),
    ("cloud", "Arquitectura, datos e IA", "Nube externa, entorno híbrido o SaaS de terceros"),
    ("cloud_upload", "Arquitectura, datos e IA", "Ingesta, carga de archivos o migración hacia la nube"),
    ("cloud_download", "Arquitectura, datos e IA", "Descarga, distribución de contenido o respaldo"),
    ("storage", "Arquitectura, datos e IA", "Almacenamiento genérico, volúmenes o archivos locales"),
    ("database", "Arquitectura, datos e IA", "Base de datos externa o origen transaccional"),
    ("dataset", "Arquitectura, datos e IA", "Conjunto de datos, tablas en BigQuery o lotes"),
    ("api", "Arquitectura, datos e IA", "Interfaz REST/gRPC, webhooks o contratos de servicio"),
    ("code", "Arquitectura, datos e IA", "Código fuente, IaC Terraform o lógica de aplicación"),
    ("deployed_code", "Arquitectura, datos e IA", "Contenedor, artefacto empaquetado o despliegue"),
    ("layers", "Arquitectura, datos e IA", "Capas de arquitectura (red, servidores, datos, seguridad)"),
    ("widgets", "Arquitectura, datos e IA", "Componentes modulares, microservicios o extensiones"),
    ("extension", "Arquitectura, datos e IA", "Conectores, plugins o capacidades extensibles"),
    ("tune", "Arquitectura, datos e IA", "Ajuste de configuración, escalado o parámetros"),
    ("build", "Arquitectura, datos e IA", "Construcción CI/CD, automatización o mantenimiento"),
    ("auto_awesome", "Arquitectura, datos e IA", "Capacidades de IA generativa o automatización inteligente"),
    ("smart_toy", "Arquitectura, datos e IA", "Agentes de IA, asistentes Copilot/Gemini o bots"),
    ("psychology", "Arquitectura, datos e IA", "Machine Learning, razonamiento o modelos analíticos"),
    ("model_training", "Arquitectura, datos e IA", "Entrenamiento de modelos, MLOps o Vertex AI"),
    ("memory", "Arquitectura, datos e IA", "Procesamiento, GPU/TPU o ejecución en memoria"),
    ("schema", "Arquitectura, datos e IA", "Modelo de datos, pipeline o esquema analítico"),
    ("account_tree", "Arquitectura, datos e IA", "Jerarquía Organización -> Carpeta -> Proyecto o DAG"),
    ("backup", "Arquitectura, datos e IA", "Respaldos automáticos, snapshots y recuperación"),
    # Métricas, FinOps y planificación (17)
    ("monitoring", "Métricas, FinOps y planificación", "Telemetría, métricas operativas o paneles"),
    ("analytics", "Métricas, FinOps y planificación", "Indicadores de negocio, KPIs o reportes ejecutivos"),
    ("query_stats", "Métricas, FinOps y planificación", "Análisis de consultas, rendimiento o métricas FinOps"),
    ("bar_chart", "Métricas, FinOps y planificación", "Comparativa financiera o gráfico de barras"),
    ("insights", "Métricas, FinOps y planificación", "Hallazgos clave, conclusiones o impacto ejecutivo"),
    ("dashboard", "Métricas, FinOps y planificación", "Vista consolidada ejecutiva o tablero de control"),
    ("attach_money", "Métricas, FinOps y planificación", "Costos mensuales, presupuesto o facturación"),
    ("payments", "Métricas, FinOps y planificación", "Flujo de pago, inversión inicial o ahorro monetario"),
    ("receipt_long", "Métricas, FinOps y planificación", "Detalle de consumo, factura cloud o desglose FinOps"),
    ("savings", "Métricas, FinOps y planificación", "Ahorro FinOps, CUDs y optimización de gasto"),
    ("balance", "Métricas, FinOps y planificación", "Equilibrio costo-rendimiento o comparativa de opciones"),
    ("schedule", "Métricas, FinOps y planificación", "Latencia, tiempos de ejecución o ventanas de mantenimiento"),
    ("speed", "Métricas, FinOps y planificación", "Rendimiento, SLA o capacidad de respuesta"),
    ("trending_up", "Métricas, FinOps y planificación", "Crecimiento, escalabilidad o mejora de métricas"),
    ("timeline", "Métricas, FinOps y planificación", "Hoja de ruta, hitos secuenciales o fases"),
    ("checklist", "Métricas, FinOps y planificación", "Entregables, criterios de aceptación o próximos pasos"),
    ("fact_check", "Métricas, FinOps y planificación", "Auditoría QA, verificación de criterios y cumplimiento"),
    # Alertas, operación y navegación Q&A (24)
    ("warning", "Alertas, operación y Q&A", "Advertencia técnica, riesgo medio o punto de atención"),
    ("error", "Alertas, operación y Q&A", "Fallo, cuello de botella o bloqueo crítico"),
    ("bug_report", "Alertas, operación y Q&A", "Incidencia técnica, diagnóstico o remediación"),
    ("check_circle", "Alertas, operación y Q&A", "Control cumplido, validación exitosa o estado saludable"),
    ("info", "Alertas, operación y Q&A", "Nota aclaratoria, glosario o metadato informativo"),
    ("notifications", "Alertas, operación y Q&A", "Alertas, incidentes o eventos operativos"),
    ("settings_backup_restore", "Alertas, operación y Q&A", "Recuperación ante fallos (DRP) o rollback controlado"),
    ("history", "Alertas, operación y Q&A", "Trazabilidad histórica, auditoría o versión previa"),
    ("update", "Alertas, operación y Q&A", "Actualización continua, parches o modernización"),
    ("arrow_forward", "Alertas, operación y Q&A", "Dirección principal de flujo izquierda a derecha"),
    ("arrow_back", "Alertas, operación y Q&A", "Botón 'Volver al índice Q&A' en tarjetas de respaldo"),
    ("home", "Alertas, operación y Q&A", "Retorno al índice principal o portada"),
    ("compare_arrows", "Alertas, operación y Q&A", "Comparativa Antes vs. Después o migración"),
    ("alt_route", "Alertas, operación y Q&A", "Rutas alternativas, failover o plan de contingencia"),
    ("sync", "Alertas, operación y Q&A", "Replicación continua o sincronización bidireccional"),
    ("swap_horiz", "Alertas, operación y Q&A", "Integración o intercambio de datos entre sistemas"),
    ("bolt", "Alertas, operación y Q&A", "Procesamiento en tiempo real o baja latencia"),
    ("rocket_launch", "Alertas, operación y Q&A", "Paso a producción, lanzamiento o fase de adopción"),
    ("target", "Alertas, operación y Q&A", "Objetivo de negocio, meta KPI o tesis central"),
    ("flag", "Alertas, operación y Q&A", "Hito de fase, meta alcanzada o cierre de etapa"),
    ("lightbulb", "Alertas, operación y Q&A", "Recomendación clave, idea diferencial o micro-justificación"),
    ("menu_book", "Alertas, operación y Q&A", "Manual, glosario de siglas o documentación de apoyo"),
    ("help", "Alertas, operación y Q&A", "Pregunta frecuente o duda de comité"),
    ("quiz", "Alertas, operación y Q&A", "Anexo Q&A, ronda de preguntas y respuestas"),
    # Sostenibilidad y GCP ecológico (6)
    ("eco", "Sostenibilidad y GCP ecológico", "Eficiencia energética, huella de carbono cero y cloud verde"),
    ("energy_savings_leaf", "Sostenibilidad y GCP ecológico", "Centros de datos sostenibles y optimización energética FinOps"),
    ("solar_power", "Sostenibilidad y GCP ecológico", "Energía solar renovable en regiones de Google Cloud"),
    ("wind_power", "Sostenibilidad y GCP ecológico", "Energía eólica 24/7 libre de carbono en centros de datos"),
    ("recycling", "Sostenibilidad y GCP ecológico", "Economía circular de hardware y reducción de desperdicio"),
    ("water_drop", "Sostenibilidad y GCP ecológico", "Gestión eficiente de enfriamiento hídrico en data centers"),
    # Mapas globales, regiones y conectividad extendida (6)
    ("map", "Mapas globales y regiones", "Mapa de regiones GCP, zonas de disponibilidad y cobertura"),
    ("globe", "Mapas globales y regiones", "Red global de fibra óptica y alcance internacional"),
    ("travel_explore", "Mapas globales y regiones", "Exploración multi-región o selección geográfica de datos"),
    ("pin_drop", "Mapas globales y regiones", "Ubicación exacta de región, zona o residencia de datos"),
    ("cell_tower", "Mapas globales y regiones", "Borde de red, telecomunicaciones y conectividad 5G/Edge"),
    ("satellite_alt", "Mapas globales y regiones", "Telemetría global, geolocalización o enlaces remotos"),
    # Hardware, migración física y Transfer Appliance (8)
    ("hard_drive", "Hardware y migración física", "Transfer Appliance, discos físicos o almacenamiento local"),
    ("cable", "Hardware y migración física", "Cloud Interconnect, fibra dedicada o cableado físico"),
    ("local_shipping", "Hardware y migración física", "Envío físico de datos (Transfer Appliance) desde on-premises"),
    ("move_to_inbox", "Hardware y migración física", "Ingesta masiva hacia Cloud Storage o BigQuery"),
    ("drive_file_move", "Hardware y migración física", "Migración de archivos, volúmenes o Storage Transfer Service"),
    ("memory_alt", "Hardware y migración física", "Memoria dedicada, hosts sole-tenant o procesamiento intensivo"),
    ("developer_board", "Hardware y migración física", "Aceleradores TPU/GPU, hardware especializado o Edge TPU"),
    ("host", "Hardware y migración física", "Servidor bare-metal, hipervisor o host on-premises"),
    # IA, TensorFlow, Gemini y automatización avanzada (6)
    ("neurology", "IA, TensorFlow y Gemini", "Redes neuronales, TensorFlow y modelos de Deep Learning"),
    ("cognition", "IA, TensorFlow y Gemini", "Razonamiento con Gemini, IA generativa y agentes"),
    ("data_object", "IA, TensorFlow y Gemini", "Prompts estructurados, JSON, embeddings y APIs de IA"),
    ("data_thresholding", "IA, TensorFlow y Gemini", "Detección de anomalías, umbrales ML y evaluación"),
    ("precision_manufacturing", "IA, TensorFlow y Gemini", "Pipelines MLOps automatizados y fábrica de modelos"),
    ("psychology_alt", "IA, TensorFlow y Gemini", "Asistentes inteligentes y copilotos empresariales"),
    # Modelos de servicio IaaS / PaaS / SaaS y composición cloud (9)
    ("cloud_queue", "Modelos cloud (IaaS/PaaS/SaaS)", "Servicios administrados PaaS y colas elásticas"),
    ("stacks", "Modelos cloud (IaaS/PaaS/SaaS)", "Capas comparativas IaaS, PaaS y SaaS"),
    ("apps", "Modelos cloud (IaaS/PaaS/SaaS)", "Aplicaciones SaaS listas para usar o catálogo de servicios"),
    ("view_in_ar", "Modelos cloud (IaaS/PaaS/SaaS)", "Contenedores aislados, entornos virtuales y abstracción"),
    ("web", "Modelos cloud (IaaS/PaaS/SaaS)", "Interfaces SaaS web, portales y consolas de usuario"),
    ("storefront", "Modelos cloud (IaaS/PaaS/SaaS)", "Cloud Marketplace y soluciones SaaS de terceros"),
    ("view_agenda", "Modelos cloud (IaaS/PaaS/SaaS)", "Bloques de nivel de servicio y matriz de responsabilidades"),
    ("table_chart", "Modelos cloud (IaaS/PaaS/SaaS)", "Comparativa estructurada IaaS vs. PaaS vs. SaaS"),
    ("workspaces", "Modelos cloud (IaaS/PaaS/SaaS)", "Entornos colaborativos, proyectos y espacios aislados"),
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
    "arrow_back",
    "attach_money",
    "payments",
    "dns",
    "cloud",
    "architecture",
    "insights",
    "verified",
    "fact_check",
    "smart_toy",
    "quiz",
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

    catalog = {
        "schema_version": "1.1.0",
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
            "usage_rule": "Usar exclusivamente para actores, dispositivos, seguridad genérica, FinOps, alertas y navegación; nunca reemplaza un icono oficial de producto Google Cloud."
        },
        "bundled_icons": bundled,
    }
    catalog_path = MS_DIR / "catalog.json"
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(
        f"Material Symbols importados: bundled_svg={len(bundled)}, "
        f"total_codepoints={total_symbols}. Ejecuta scripts/prepare_copilot_upload.py para sincronizar Copilot."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
